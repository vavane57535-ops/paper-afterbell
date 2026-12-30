# Tests de la version 0.2.0

Version de la cassette 01 refaite d'après `BRIEF-REFONTE-01.md`. Tout ce qui est coché a été réellement exécuté. Ce qui n'a pas pu l'être est écrit à la fin.

## Comment lire le relevé

- **En jeu** : un robot joue dans le vrai jeu, avec les vraies touches. Il marche, vise, agit et répond comme un joueur. Le temps est accéléré.
- **En jeu, situation forcée** : pareil, mais le test place un personnage ou provoque un événement à un instant précis, parce que le hasard ne le ferait pas.
- **Appli** : joué dans l'application installée, à vitesse normale pour les menus.

Aucun cas n'a encore été vérifié par une personne.

## Les vingt cas du cahier

| Cas | Essai | Résultat réel | Comment |
| --- | --- | --- | --- |
| 01 | Ignorer Daniel, le repas, le volet et la lampe | Daniel part seul, le prénom est dit pendant que ça craque dehors, bruit de clé, appel accessible jusqu'au bout | en jeu |
| 02 | Verrouiller tout avant le départ | les quatre portes tiennent, aucun passage au travers, fini par « De l'autre côté » | en jeu |
| 03 | Ouvrir la porte dès les premiers bruits | Simon garde ses distances, aucune capture, la conversation se joue au seuil | en jeu |
| 04 | Écouter l'ancien message au combiné, puis dans la pièce | au combiné il n'entend rien, dans la pièce il s'approche | en jeu |
| 05 | Ignorer le téléphone | C10 et C11 enregistrés, pas de faux direct, pas de sonnerie sans fin | en jeu |
| 06 | Répondre, puis consulter le répondeur | la bande ne contient que l'ancien message | en jeu |
| 07 | Rester caché plus de quatre minutes | Daniel attend dehors, rien ne se termine tout seul, une sortie est proposée | en jeu |
| 08 | Laisser parler Daniel sans avoir trouvé la photo | clé rendue, assiette sous le porche, retour au lecteur | en jeu |
| 09 | Couper le haut-parleur après F12 | pas de F13 à distance, Simon reprend, partie finissable | en jeu |
| 10 | L'ancien message entendu par Simon, avec puis sans l'appel enregistré | cinq messages, puis trois ; dernier bip atteint ; « Une place vide » | en jeu |
| 11 | Faire signe à Daniel sans lampe ni photo, courant coupé | accepté par la vitre, et accepté au combiné ; « De l'autre côté » | en jeu |
| 12 | Attirer Simon dedans, lancer la télé, changer de pièce | il va vérifier la télé, la cachette tient | en jeu |
| 13 | Parler et montrer la photo à travers un mur | rien ne se passe ; devant une vitre dégagée, reconnue | en jeu, situation forcée |
| 14 | Montrer la photo, la baisser, la relever | rien tant qu'elle est baissée, puis il repart | en jeu |
| 15 | Se faire prendre deux fois, puis reprendre | il lâche la première fois, la bande saute la seconde, reprise loin de lui, un seul Simon, aucune conversation en double | en jeu, seconde poursuite forcée |
| 16 | Pause sous la menace, éjection pendant l'appel, reprise après la panne | tout est suspendu, aucun son au menu, état retrouvé | en jeu |
| 17 | Le bonus, puis trois réécoutes | un seul bonus, une seule fin | en jeu |
| 18 | Voix à zéro, aides sonores | chaque réplique est écrite, chaque bruit utile a un texte et un lieu | en jeu |
| 19 | Daniel arrive exactement quand Simon rend la clé | une seule conclusion, un seul retour de voiture | en jeu, situation forcée |
| 20 | Version PC dans un nouveau dossier, hors ligne | menu, chargement, fin complète, sauvegarde, relance, reprise : 18 contrôles sur 18 | appli **Linux** |

Les cas 01 à 19 ont été joués avec trois tirages au sort différents.

## Des joueurs qui font n'importe quoi

`node test/joueurs.mjs touche` lance un robot qui touche à tout ce qu'il trouve, court, se cache, reste dehors, ferme tout, colle Simon ou ne fait rien. Il signale deux répliques à la fois, Simon sans but, coincé ou qui saute d'un endroit à l'autre, 46 secondes sans aucun signe de lui, un joueur dehors près de lui et ignoré, un joueur figé ou hors du décor, un téléphone ou une conversation sans fin, un événement hostile après la fin, une erreur du programme.

Dernière série, onze minutes de jeu par partie, 22 parties. Une faute y a été trouvée puis corrigée : un joueur sorti dans la rue juste après le départ de Daniel n'entendait plus rien pendant 46 secondes. La partie en cause et cinq nouvelles parties, surtout dehors, passent depuis sans faute.

Corrigé aussi pendant ces parties :

- Simon croyait parfois son chemin fermé quand il se tenait dans l'arc d'une porte ouverte ;
- quatre interrupteurs de chambre étaient cachés derrière la porte une fois ouverte.

Quelques parties n'atteignent pas de fin dans le temps donné. C'est normal : le jeu ne choisit jamais à la place du joueur.

## Image

Vérifié sur captures, pièce par pièce, à côté des seize images de référence. Vérifié aussi : Simon à la vitre, dans les trois éclairs, sous les phares, à la lampe, vu depuis chaque cachette ; la maison après la panne ; Daniel qui attend devant.

## Son

Enregistré en temps réel dans le navigateur et mesuré. Daniel parle autour de 120 Hz, l'ancien Simon de 96 Hz, Simon aujourd'hui de 80 Hz. Aucune saturation. Je n'ai pas d'oreilles : le confort et la peur que donnent ces sons restent à juger au casque.

## Performances

| | Mesuré | Objectif |
| --- | --- | --- |
| Calcul du jeu par image | 0,3 à 0,4 ms | moins de 4 ms |
| Objets dessinés par image, en marchant | 233 au milieu, 734 au pire | |
| Triangles par image, ombres comprises, en marchant | 1,1 million au milieu, moins de 2,4 millions neuf fois sur dix, 3,6 au pire | |
| Images par seconde sur une carte graphique | **non mesuré** | 60 en 1080p, qualité Normal |

La machine d'essai n'a pas de carte graphique. La maison est bien plus chargée que l'ancienne ferme : sur un petit PC, commencer par la qualité « Léger ».

## Pas vérifié

- Le fichier Windows n'a pas été lancé sous Windows. Il est fait des mêmes fichiers que la version Linux testée.
- Aucune personne n'a joué la bande en entier. La durée de 12 à 18 minutes est celle visée, pas mesurée.
- La peur, le rythme et la difficulté sont réglés sur des images et des mesures.
