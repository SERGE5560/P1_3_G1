from microbit import *
import radio
import random
import music


#=======================
#  Connection Radio
#========================
radio.on()
radio.config(group=1)

#============================================
#            Variables Menu
#============================================


options = ["1=OFf", "2=T", "3=H" ,"4=L"]  # Menu principal : OFF, Température, Cœur, Lait
sous_option4 = ["1=CL", "2=ML", "3=RL"]           # Sous-menu du lait : Consulter / Modifier
index = 0                # Position dans le menu principal (options)
sous_index = 0           # Position dans le sous-menu du lait (sous_option4)
allume = False           # True = écran allumé ; False = éteint (attend un appui sur A)
en_app = False           # True = on est dans une application du menu principal
en_sousapp = False       # True = on est dans une sous-application du lait
app_courante = ""        # Option du menu principal en cours ("2=T", "4=L", ...)
sous_app_courante = ""   # Option du sous-menu en cours ("1=CL" ou "2=ML")



#===================================================
#            Variables Pour envoyer des messages
#===================================================
radio.on()
connexion_established = False
key = "KEYWORD"
instance_key = None
connexion_key = None
nonce_emis = set()
nonce_list = set()
baby_state = 0
doses_lait = 0           # Nombre de doses de lait
l_crt = 0

#====================================================
#                Fonctions Menu
#====================================================

def allumer_progressif():
    """
    pre: _
    post: simule un allumage progressif des LEDs (luminosité de 0 à 9)
    """
    for lum in range(0, 10):
        ligne = str(lum) * 5                          # une ligne de 5 LEDs à la luminosité 'lum'
        display.show(Image(":".join([ligne] * 5)))    # 5 lignes identiques = toute la matrice
        sleep(80)


def eteindre_progressif():
    """
    pre: _
    post: simule une extinction progressive des LEDs (luminosité de 9 à 0)
    """
    for lum in range(9, -1, -1):
        ligne = str(lum) * 5
        display.show(Image(":".join([ligne] * 5)))
        sleep(80)
    display.clear()


def allumer():
    """
    pre: _
    post: allume le micro:bit, remet les drapeaux à zéro et affiche le menu principal
    """
    global allume, index, en_app, en_sousapp
    allume = True
    en_app = False
    en_sousapp = False
    index = 0
    display.on()
    allumer_progressif()
    sleep(1000)
    display.show(Image.HAPPY)
    sleep(2000)
    afficher_menu(options)


def eteindre():
    """
    pre: _
    post: éteint le micro:bit (extinction progressive si il était allumé)
          et remet les drapeaux à zéro
    """
    global allume, en_app, en_sousapp
    if allume:
        eteindre_progressif()
    allume = False
    en_app = False
    en_sousapp = False
    display.off()


def afficher_menu(menu):
    """
    pre: menu est la liste 'options' (menu principal) ou 'sous_option4' (sous-menu du lait)
    post: affiche l'option courante du menu donné
          (menu principal : texte fixe ; sous-menu : texte défilant)
    """
    if menu == options :
        display.clear()
        display.show(menu[index])
    elif menu == sous_option4 :
        display.clear()
        display.scroll(menu[sous_index])


def option_suivante(menu):
    """
    pre: menu est 'options' ou 'sous_option4'
    post: passe à l'option suivante du menu (retour au début après la dernière)
          et l'affiche
    """
    global index, sous_index
    if menu == options :
        index = (index + 1) % len(menu)
        afficher_menu(menu)
    elif menu == sous_option4 :
        sous_index = (sous_index + 1) % len(menu)
        afficher_menu(menu)


def lancer_option(menu):
    """
    pre: menu est 'options' ou 'sous_option4'
    post: lance l'option courante du menu donné
          - menu principal : "1=OFf" éteint, "2=T" affiche la température,
            "3=H" affiche un cœur, "4=L" ouvre le sous-menu du lait
          - sous-menu : "1=CL" affiche les doses, "2=ML" permet de les modifier
            (la modification se fait dans main() avec gerer_lait)
    """
    global en_app, app_courante, en_sousapp, sous_app_courante, doses_lait
    if menu == options :
        choix = options[index]
        app_courante = choix                 # mémorise l'application lancée
        if choix == "1=OFf":
            eteindre()
        elif choix == "2=T":
            en_app = True
            display.clear()
            display.scroll(str(temperature()) + "C", wait=False, delay=120)
        elif choix == "3=H":
            en_app = True
            display.clear()
            display.show(Image.HEART)
        elif choix == "4=L":
            en_app = True                    # on entre dans l'appli lait...
            display.clear()
            afficher_menu(sous_option4)      # ...et on affiche son sous-menu
    elif menu == sous_option4 :
        sous_choix = sous_option4[sous_index]
        sous_app_courante = sous_choix       # variable séparée pour ne pas écraser app_courante
        en_sousapp = True
        display.clear()
        if sous_choix == "1=CL" :
            display.scroll(str(doses_lait) + "mL")
        elif sous_choix == "2=ML" :
            display.show(str(doses_lait))
        elif sous_choix == "3=RL" :
            doses_lait = 0
            # Synchronisation radio (0x04) : envoie la remise à zéro au micro:bit bébé
            # pour que la quantité de lait soit consultable sur les deux cartes 
            if connexion_established:
                send_packet(connexion_key,"0x04" , doses_lait)
            display.scroll("clean")
            retour_menu(sous_option4)


def retour_menu(menu):
    """
    pre: menu est 'options' ou 'sous_option4'
    post: revient au niveau indiqué
          - options      : quitte l'application, retour au menu principal
          - sous_option4 : quitte la sous-application, retour au sous-menu du lait
    """
    global en_app, en_sousapp
    if menu == options :
        en_app = False
        afficher_menu(options)
    elif menu == sous_option4 :
        en_sousapp = False
        afficher_menu(sous_option4)

#====================================================
#                Gestion du lait
#====================================================
def gerer_lait(doses_lait):
    global l_crt
    if button_a.is_pressed() and button_b.is_pressed():
        if l_crt > 0:
            l_crt -= 1
        display.show(str(l_crt))
        button_a.was_pressed()
        button_b.was_pressed()
        sleep(500)
    elif button_a.was_pressed():
        l_crt += 1
        display.show(str(l_crt))
    elif button_b.was_pressed():
        l_crt = 0
        display.show(str(l_crt))
    elif pin_logo.is_touched() :
        retour_menu(sous_option4)
        doses_lait += l_crt
        l_crt = 0
        # Envoie la nouvelle quantité totale de lait au micro:bit bébé (paquet chiffré 0x04)
        if connexion_established:
            send_packet(connexion_key, "0x04" ,doses_lait)
    return doses_lait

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
        nonce = content[0]
        
        
        if len(data[2]) == data[1] and nonce not in nonce_list :
            nonce_list.add(nonce)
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

#Respond to a connexion request by sending the hash value of the number received
def respond_to_connexion_request(key):
    """
    Réponse au challenge initial de connection avec l'autre micro:bit
    Si il y a une erreur, la valeur de retour est vide

    :param (str) key:                   Clé de chiffrement
	:return (srt) challenge_response:   Réponse au challenge
    """
    try:
        encripted_packet= radio.receive()
        new_packet = receive_packet(encripted_packet,key)
        new_packet[2]
        challenge = new_packet[2]
    
        if new_packet[0] == "0x01":
            challenge_response = calculate_challenge_response(challenge)
            new_hash = hashing(challenge_response)
            send_packet(key, "0x01", new_hash)
            return challenge_response
    except:
        return ""
    
    return ""

#=================================================
#                Code principal
#=================================================


def main():
    global allume, en_app, en_sousapp, app_courante, doses_lait, connexion_established, connexion_key, baby_state

    # Démarre éteint (en attente d'un appui sur A)
    while True:
        # 1. Connexion initiale ou réception des états du bébé
        if not connexion_established:
            challenge_response = respond_to_connexion_request(key)
            if challenge_response != "":
                connexion_key = key + challenge_response
                connexion_established = True
                if allume:
                    display.show(Image.YES)
                    sleep(500)
                    afficher_menu(options)
        else:
            packet = radio.receive()
            if packet is not None:
                typ, length, message = receive_packet(packet, connexion_key)
                if typ == "0x03":
                    baby_state = message
                    if message in ("AGITE", "1"):
                        allume = True
                        display.on()
                        display.show(Image.SURPRISED)
                        music.play(music.BA_DING, wait=False)
                    elif message in ("TRES_AGITE", "2"):
                        allume = True
                        display.on()
                        display.show(Image.SAD)
                        music.play(music.RINGTONE, wait=False)
                    elif message in ("ENDORMI", "0"):
                        music.stop()
                        # pour indiquer visuellement aux parents que le bébé s'est calmé
                        display.show(Image.ASLEEP)

        # 2. Mini OS 
        if not allume:
            if button_a.was_pressed():
                allumer()

        elif en_app:
            if app_courante == "4=L":
                if en_sousapp:
                    if sous_app_courante == "2=ML":
                        doses_lait = gerer_lait(doses_lait)
                    if accelerometer.was_gesture("shake"):
                        retour_menu(sous_option4)
                        sleep(200)
                else:
                    if button_a.was_pressed():
                        option_suivante(sous_option4)
                    elif button_b.was_pressed():
                        lancer_option(sous_option4)
                    elif accelerometer.was_gesture("shake"):
                        retour_menu(options)
                        sleep(200)
            else:
                if accelerometer.was_gesture("shake"):
                    retour_menu(options)
                    sleep(200)
        else:
            if button_a.was_pressed():
                option_suivante(options)
            elif button_b.was_pressed():
                lancer_option(options)

        sleep(50)
main()