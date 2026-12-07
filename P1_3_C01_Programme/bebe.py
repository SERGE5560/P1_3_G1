from microbit import *
import radio
import random
import music



compteur = 0
chute_ticks = 0  # Compte le nombre de cycles consécutifs (50 ms) en apesanteur pour valider une vraie chute
ancien_etat = ""

#=======================
#Connection Radio
#========================

radio.on()
radio.config(group=1)


#===================================================
#            Variables Pour envoyer des messages
#===================================================

connexion_established = False
key = "KEYWORD"
connexion_key = None
nonce_emis = set()
nonce_list = set()
baby_state = 0
doses_lait = 0
set_volume(100)

dernier_envoi_temp = -10000   # permet l'envoi immédiat dès que la connexion est établie
dernier_envoi_son = -10000    # permet l'envoi immédiat dès que la connexion est établie


##		MINI OS

#============================================
#            Variables Menu
#============================================

options = ["Off", "T", "S", "L"]            # Off, Température, Son, Lait
index = 0
allume = False
en_app = False
app_courante = ""




def allumer_progressif():
    """
    pre: _
    post: s'occupe de simuler un allumage à intensité progressive de LEDs du microbit
    """
    for x in range(0, 10):                                                          # Affichage progressif(fantome)
        ligne1 = str(x)*5
        ligne2 = str(x) + '0' + str(x) + '0' + str(x)
        ligne3 = str(x)*5
        ligne4 = str(x)*5
        ligne5 = str(x) + '0' + str(x) + '0' + str(x)
        display.show(Image(":".join([ligne1, ligne2, ligne3, ligne4, ligne5])))     # lignes = toute l'image fantôme
        sleep(80)


def eteindre_progressif():
    """
    pre: _
    post: s'occupe de simuler une instinstion à intensité dégressive de LEDs du microbit
    """
    for lum in range(9, -1, -1):
        ligne = str(lum) * 5
        display.show(Image(":".join([ligne] * 5)))
        sleep(80)
    display.clear()


def allumer():
    """
    pre: il set les drapeaux liés à l'allumage et au menu   
    post: s'occupe de l'allumage complet des LEDs du micobit et de l'affichage du menu
    """
    global allume, index, en_app
    allume = True
    en_app = False
    index = 0
    display.on()
    allumer_progressif()
    sleep(1000)
    afficher_menu()


def eteindre():
    """
    pre: il set les drapeaux liés à l'allumage et au menu   
    post: s'occupe de l'instinction complet des LEDs du micobit
    """
    global allume, en_app
    if allume:
        eteindre_progressif()
    allume = False
    en_app = False
    display.off()


def afficher_menu():
    """
    pre: prend le options qui sont dans la liste "option"  
    post: s'occupe de l'affichage de ces option
    """
    display.clear()
    display.show(options[index])


def option_suivante():
    """
    pre: _   
    post: s'occupe du passage d'une option à une autre
    """
    global index
    index = (index + 1) % len(options)
    afficher_menu()


def lancer_option():
    """
    pre: _   
    post: il permet de lanncer l'option courant
    """
    global en_app, app_courante
    choix = options[index]
    app_courante = choix
    if choix == "Off":
        eteindre()
    elif choix == "T":
        en_app = True
        display.clear()
        display.scroll(str(temperature()) + "C", wait=False, delay=120)
    elif choix == "S":
        en_app = True
        display.clear()
        display.scroll(str(microphone.sound_level()), wait=False, delay=120)
    elif choix == "L":
        # Affiche la quantité de lait synchronisée avec le micro:bit parent
        en_app = True
        display.clear()
        display.scroll(str(doses_lait) + "mL", wait=False, delay=120)


def retour_menu():
    """
    pre: _   
    post: il permet de quitter de l'interieur d'une option vers le menu
    """
    global en_app
    en_app = False
    afficher_menu()

#============================================
#            surveiller_bebe
#============================================

def surveiller_bebe(compteur, ancien_etat):
    global chute_ticks
    x = accelerometer.get_x()
    y = accelerometer.get_y()
    z = accelerometer.get_z()
    norme = (x**2 + y**2 + z**2) ** 0.5
    ampleur = abs(norme - 1000)

    # 1. Détection de chute réaliste (apesanteur >= 100ms ou geste matériel freefall)
    if norme < 450:
        chute_ticks += 1
    else:
        chute_ticks = 0

    chute_detectee = accelerometer.was_gesture("freefall") or chute_ticks >= 2

    # 2. Filtrage des mouvements (ignore les petits déplacements normaux)
    if ampleur>1100:
        compteur += 2
    elif ampleur> 450:
        compteur += 1
    elif compteur > 0:
        compteur -= 1

    if compteur > 60:
        compteur = 60

    if chute_detectee:
        compteur = 60
        etat = "TRES_AGITE"
    elif compteur >= 45:
        etat = "TRES_AGITE"
    elif compteur >= 20:
        etat ="AGITE"
    elif compteur <= 5 :
        etat ="ENDORMI"
    else:
        if ancien_etat != "":
            etat = ancien_etat
        else:
            etat = "ENDORMI"


    if etat != ancien_etat:
        if etat == "ENDORMI":
            music.stop()
            # Réaffiche le menu si l'écran est allumé au lieu de laisser l'écran vide
            if allume:
                retour_menu()
            else:
                display.clear()
        elif etat == "AGITE":
            display.show(Image.HEART)
            music.play(["C4:4", "E4:4", "G4:4", "E4:4"], wait=False)
        elif etat == "TRES_AGITE":
            display.show(Image.HAPPY)
            music.play(music.ODE, wait=False)

        if connexion_established:
            send_packet(connexion_key, "0x03", etat)
        ancien_etat = etat

    return compteur, ancien_etat

#====================================================
#               Fonctionalité additionelle
#====================================================

def surveiller_temperature():
    global dernier_envoi_temp
    # Envoie la température toutes les 10 secondes
    if connexion_established:
        maintenant = running_time()
        if maintenant - dernier_envoi_temp >= 10000:
            dernier_envoi_temp = maintenant
            send_packet(connexion_key, "0x02", str(temperature()))

def surveiller_son():
    """
    pre: _
    post: toutes les 10 s (sans bloquer le programme), relève le niveau sonore
          ambiant (0 à 255) et l'envoie au parent dans un paquet chiffré 0x05
    """
    global dernier_envoi_son
    if connexion_established:
        maintenant = running_time()
        if maintenant - dernier_envoi_son >= 10000:
            dernier_envoi_son = maintenant
            niv = microphone.sound_level()
            if niv <= 149 :
                send_packet(connexion_key, "0x05", "calme")
            elif niv > 150 :
                send_packet(connexion_key, "0x05", "bruits")
                
#==================================================
#            Code pour la Cripto
#==================================================

def hashing(string):
	"""
	Hachage d'une chaîne de caractères fournie en paramètre.
	Le résultat est une chaîne de caractères.
	Attention : cette technique de hachage n'est pas suffisante (hachage dit cryptographique) pour une utilisation en dehors du cours.

	:param (str) string: la chaîne de caractères à hacher
	:return (str): le résultat du hachage
	"""
	def to_32(value):
		"""
		Fonction interne utilisée par hashing.
		Convertit une valeur en un entier signé de 32 bits.
		Si 'value' est un entier plus grand que 2 ** 31, il sera tronqué.

		:param (int) value: valeur du caractère transformé par la valeur de hachage de cette itération
		:return (int): entier signé de 32 bits représentant 'value'
		"""
		value = value % (2 ** 32)
		if value >= 2**31:
			value = value - 2 ** 32
		value = int(value)
		return value

	if string:
		x = ord(string[0]) << 7
		m = 1000003
		for c in string:
			x = to_32((x*m) ^ ord(c))
		x ^= len(string)
		if x == -1:
			x = -2
		return str(x)
	return ""
    
def vigenere(message, key, decryption=False):
    text = ""
    key_length = len(key)
    key_as_int = [ord(k) for k in key]

    for i, char in enumerate(str(message)):
        #Letters encryption/decryption
        if char.isalpha():
            key_index = i % key_length
            if decryption:
                modified_char = chr((ord(char.upper()) - key_as_int[key_index] + 26) % 26 + ord('A'))
            else : 
                modified_char = chr((ord(char.upper()) + key_as_int[key_index] - 26) % 26 + ord('A'))
            #Put back in lower case if it was
            if char.islower():
                modified_char = modified_char.lower()
            text += modified_char
        #Digits encryption/decryption
        elif char.isdigit():
            key_index = i % key_length
            if decryption:
                modified_char = str((int(char) - key_as_int[key_index]) % 10)
            else:  
                modified_char = str((int(char) + key_as_int[key_index]) % 10)
            text += modified_char
        else:
            text += char
    return text

def formatting(T,V):
    """
    pre: fonction format
    post: fonction lire le type et retourner le message
    """
    return str(T) + "|" + str(len(str(V))) + "|" + str(V)

def fmt_packet(lst) :
    """
        pre : prend en paramètre la liste 'lst'.
        post : Reconstruit le message sous le format de base.
    """
    msg = ""
    for i in range(len(lst)-1) :
        msg += str(lst[i]) + "|"  
    msg += str(lst[len(lst) - 1])
    
    return msg


def fmt_read(fmt) :
    """
        pre : prend le format sous forme de chaine de carractère
        post :retourne une liste contenant les details du format(type, longeur, contenu) dans l'odre
        dans le quel est venu le format
    """
    lst = []
    crt = ""
    fmt1 = str(fmt) + "|"
    for i in fmt1 :
        if i != "|" :
            crt = crt + i
        else :
            lst.append(crt)
            crt = ""
    return lst


def fmt_write(lst) :
    """
        pre : prend en paramètre la liste 'lst'.
        post : Reconstruit le message sous le format de base.
    """
    msg = ""
    for i in range(len(lst) - 1) :
        msg += str(lst[i]) + "|"  
    msg += str(lst[len(lst) - 1])
    
    return msg

def nouveau_nonce():
    """
    
    """
    
    n = str(random.randint(10000, 99999)) 
    while n in nonce_emis:
        n = str(random.randint(10000, 99999))
    nonce_emis.add(n)
    
    return n

def send_packet(key, type, content):
    """
    Envoi de données fournies en paramètres
    Cette fonction permet de construire, de chiffrer puis d'envoyer un paquet via l'interface radio du micro:bit

    :param (str) key:       Clé de chiffrement
           (str) type:      Type du paquet à envoyer
           (str) content:   Données à envoyer
	:return none
    """
    
    nonce = nouveau_nonce()
    
    contentWithNonce = nonce + ":" + str(content)
    lst = [str(type), len(contentWithNonce), contentWithNonce]
    message = fmt_packet(lst)
    
    
    encrypted_packet = vigenere(message, key)
    
    radio.send(encrypted_packet)
    


def unpack_data(encrypted_packet, key):
    """
    Déballe et déchiffre les paquets reçus via l'interface radio du micro:bit
    Cette fonction renvoit les différents champs du message passé en paramètre

    :param (str) encrypted_packet: Paquet reçu
           (str) key:              Clé de chiffrement
	:return (srt)type:             Type de paquet
            (int)length:           Longueur de la donnée en caractères
            (str) message:         Données reçue
    """
    packet = vigenere(encrypted_packet, key, True)
    packet_split = packet.split("|")
    
    typ = packet_split[0]
    length = packet_split[1]
    message = packet_split[2]
    
    return typ, int(length), message

def receive_packet(packet_received, key):
    """
    Traite les paquets reçus via l'interface radio du micro:bit
    Cette fonction utilise la fonction unpack_data pour renvoyer les différents champs du message passé en paramètre
    Si une erreur survient, les 3 champs sont retournés vides

    :param (str) packet_received: Paquet reçue
           (str) key:              Clé de chiffrement
	:return (srt)type:             Type de paquet
            (int)lenght:           Longueur de la donnée en caractère
            (str) message:         Données reçue
    """
    try:
        data = unpack_data(packet_received, key)
        content = data[2].split(":")
        node = content[0]
        
        if len(data[2]) == data[1] and node not in nonce_list :
            nonce_list.add(node)
            return data[0], data[1], content[1]
        else :
            return None,None,None    
    except:
        return None,None,None


#Calculate the challenge response
def calculate_challenge_response(challenge):
    """
    Calcule la réponse au challenge initial de connection envoyé par l'autre micro:bit

    :param (str) challenge:            Challenge reçu
	:return (srt)challenge_response:   Réponse au challenge
    """
    try:
        random.seed(int(challenge))
        challenge_response = str(random.randint(10000, 99999))
        random.seed(running_time())
        return challenge_response
    except:
        return ""
    



def establish_connexion(key):
    """
    Etablissement de la connexion avec l'autre micro:bit
    Si il y a une erreur, la valeur de retour est vide

    :param (str) key:                  Clé de chiffrement
	:return (srt)challenge_response:   Réponse au challenge
    """
    challenge = random.randint(10000, 99999)
    typ = "0x01"
    send_packet(key, typ, challenge)
    
    challenge_reponse = calculate_challenge_response(challenge)
    
    challenge_reponse_hash = hashing(challenge_reponse)
    
    sleep(2000)
    
    new_packet = radio.receive()
    decrypted_packet = receive_packet(new_packet, key)
    
    
    if typ == decrypted_packet[0] and decrypted_packet[2] == challenge_reponse_hash:
        return challenge_reponse
    
    return ""

    
    
    

def main():
    global allume, en_app, compteur, ancien_etat, connexion_established, connexion_key ,doses_lait

    while True:
        # 1. Etablir la connexion securisee avec le parent (0x01)
        if not connexion_established:
            challenge_response = establish_connexion(key)
            if challenge_response != "":
                connexion_key = key + challenge_response
                connexion_established = True
                if allume:
                    display.show(Image.YES)
                    sleep(1000)
                    afficher_menu()
        # Une fois connecté, écoute les mises à jour de la quantité de lait (paquet 0x04)
        else:
            packet = radio.receive()
            if packet is not None:
                typ, length, message = receive_packet(packet, connexion_key)
                if typ == "0x04" and message is not None:
                    doses_lait = int(message)
        # 2. Mini OS (Menu du groupe)
        if not allume:
            if button_a.was_pressed():
                allumer()

        elif en_app:
            if pin_logo.is_touched():
                retour_menu()
                sleep(200)
                
            elif app_courante == "T":
                if button_b.was_pressed():
                    display.scroll(str(temperature()) + "C", wait=False, delay=120)
                if pin_logo.is_touched():
                    retour_menu()
                    sleep(200)

            elif app_courante == "S":
                # B = rafraîchit le niveau sonore mesuré à l'instant (le logo est géré plus haut)
                if button_b.was_pressed():
                    display.scroll(str(microphone.sound_level()), wait=False, delay=120)

            elif app_courante == "L":
                if button_b.was_pressed():
                    display.scroll(str(doses_lait) + "mL", wait=False, delay=120)

            
        else:
            if button_a.was_pressed():
                option_suivante()
            elif button_b.was_pressed():
                lancer_option()
        # 3. Surveillance des mouvements du bebe, de la temperature du bebe, et de l'ambiance sonore
        compteur, ancien_etat = surveiller_bebe(compteur, ancien_etat)
        surveiller_temperature()
        surveiller_son()


        sleep(50)


main()