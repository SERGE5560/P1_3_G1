# be:bi' — le babyphone avec deux micro:bit



*Projet P1\_3 — LSINC1001, UCLouvain*



## C'est quoi ?



**be:bi'** est un petit babyphone fait avec **deux cartes BBC micro:bit V2** (des mini-ordinateurs avec un écran de LED). Les deux cartes se parlent par radio :

* la carte **Enfant** reste près du bébé ;
* la carte **Parent** reste avec toi.

Elles te servent à :

* savoir quand le bébé s'agite ou qu'il tombe ;
* savoir si la chambre est trop chaude ou trop froide ;
* avoir un billet de confirmation de son état d'éveil via l'ambiansse sonore ;
* noter combien de lait il a bu dans la journée.

Les deux cartes sont **déjà programmées** : il n'y a rien à installer. Tu les branches, et c'est parti.

\---

## 1\. Ce qu'il te faut



* Les **2 cartes micro:bit V2**  (la carte **Enfant** et la carte **Parent**)
* **2 câbles USB** (branchés à un chargeur ou une batterie externe) ou **2 blocs piles** pour les alimenter

> Pour les reconnaître : quand tu les allumes, la carte Enfant affiche une animation en forme de \*\*fantôme\*\* et la carte Parent une animation en forme de \*\*Pac-Man\*\*. Tu peux aussi coller une étiquette « Enfant » / « Parent » dessus pour ne pas les mélanger.

\---

## 2\. Mise en place



1. Attacher la carte **Enfant** sur le vêtement du bébé. Elle sent ses propres mouvements : ce qu'elle détecte, c'est le bébé qui bouge, le bébé qui fait du bruit(pleures). Garde-la **hors de portée du bébé**.
2. Pose la carte **Parent** là où tu es (salon, cuisine...), pas trop loin de l'autre.
3. Alimente **les deux cartes** (câble USB ou piles). Elles démarrent toutes seules.
4. Attends quelques secondes : elles se connectent **toutes seules** aussi.

\---

## 3\. Les commandes



| Commande                                             | À quoi ça sert                                |
| ---------------------------------------------------- | --------------------------------------------- |
| **Bouton A**                                         | Allumer la carte / passer à l'option suivante |
| **Bouton B**                                         | Choisir l'option affichée                     |
| **Logo tactile** (le logo doré au-dessus de l'écran) | Revenir en arrière / validerla dose de lait   |

> Pour le logo tactile, pas besoin d'appuyer : il suffit de le \*\*toucher\*\* du bout du doigt.

\---

## 4\. Allumer et se balader dans le menu



*(Le menu est à une différence près le même sur la carte Enfant et sur la carte Parent.)*

1. Au début, l'écran est éteint. Appuie sur **A** pour l'allumer : une petite animation apparaît, puis le menu.
2. Quand les cartes sont connectées, un **✔** s'affiche un court instant.
3. Appuie sur **A** pour passer d'une option à l'autre, et sur **B** pour choisir celle qui est affichée.

| Ce qui s'affiche | Ce que ça fait                                                                          |
| ---------------- | --------------------------------------------------------------------------------------- |
| **Off**          | Éteint l'écran                                                                          |
| **T**            | Montre la température de la chambre (en °C)                                             |
| **S**            | Montre l'ambiance sonnore autour du bébé (disponible uniquement sur le microbit parent) |
| **L**            | Gère le lait (ou consulter la quantité de lait sur le microbit parent)                  |

Pour **revenir au menu** quand tu es dans une option : touche le **logo**.

**La température (T)** : appuie sur **B** pour la mettre à jour. Sur la carte Parent, tu peux voir **« ?C »** pendant les premières secondes. C'est normal, la température arrive toutes les 10 secondes.

Il en est de même pour **l'ambiance sonore**.

\---

## 5\. Noter le lait du bébé



Le total du jour est en **mL** (millilitres) et il est partagé entre les deux cartes.

### Sur la carte Enfant

Choisis **L** : le total de lait s'affiche.

### Sur la carte Parent

Choisis **L** : un petit menu apparaît. **A** change d'option, **B** choisit.

|Ce qui s'affiche|Ce que ça fait|
|-|-|
|**CL**|**C**onsulter le total (touche le logo pour revenir)|
|**ML**|**M**odifier : ajouter du lait|
|**RL**|**R**emettre le total à zéro|

**Pour ajouter du lait (exemple : 70 mL)**

1. Choisis **ML**.
2. Choisis la taille du pas : **1mL**, **10mL** ou **25mL** (**A** pour changer, **B** pour choisir). Pour 70 mL, prends par exemple 10mL.
3. L'écran affiche **0**. Ensuite :

   * **A** : ajoute un pas (7 fois **A** avec 10mL = 70) ;
   * **A + B** en même temps : enlève un pas ;
   * **B** : remet à 0 pour recommencer.
4. Touche le **logo** pour **valider**. Le total est mis à jour et envoyé à la carte Enfant.

\---

## 6\. Les alertes



La carte **Parent** se rallume **toute seule** pour te prévenir. Voilà ce que ça veut dire :

|Ce que tu vois et entends sur le Parent|Ce que ça veut dire|
|-|-|
|Visage endormi|Le bébé dort tranquillement|
|Visage surpris + petit « ding »|Le bébé s'agite|
|Visage triste + **sonnerie en boucle**|Le bébé est très agité, ou la carte est tombée|
|Écran qui s'allume + son|Il fait **moins de 17 °C** ou **plus de 21 °C** dans la chambre (rappel toutes les 2 minutes au maximum)|

**Pour arrêter la sonnerie** : appuie sur **A** ou **B**, ou touche le **logo**.

Sur la carte **Enfant**, quand le bébé s'agite, un cœur s'affiche et une petite mélodie se joue.

\---

## 7\. Ça ne marche pas ?



| Problème                                                     | Que faire                                                                                             |
| ------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------- |
| Rien ne s'affiche                                            | Appuie sur **A** : la carte est peut-être juste éteinte                                               |
| Pas de ✔, pas d'alertes                                      | Attends quelques secondes. Sinon, **appuyer sur le bouton à l'arriere pour reinitialiser l'appareil** |
| Une carte a redémarré                                        | Redémarre **aussi** l'autre                                                                           |
| Le lait est revenu à 0                                       | C'est normal : le total s'efface quand on coupe l'alimentation des cartes                             |
| Si un élément a été scrollé et qu'il n'y a plus rien affiché | Rentrer d'une fois en arriere et revenir dans le menu souhaité                                        |

\---

