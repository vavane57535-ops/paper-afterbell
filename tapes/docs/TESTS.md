# Tests de la version 1.1.1

La 1.1.1 ne touche qu'à la peluche du local et à sa musique. Les quinze cassettes et l'acte final sont ceux de la 1.1.0 : leurs essais, ci-dessous, datent de cette version.

Tout ce qui est noté ici a été réellement exécuté. Ce qui n'a pas pu l'être est écrit à la fin.

Un robot joue dans le vrai jeu, avec les vraies touches. Il marche, vise, agit et se sauve comme un joueur, en temps accéléré. **Aucune personne n'a encore joué cette version en entier.**

## L'introduction (`node test/intro.mjs`)

| Cas | Résultat |
| --- | --- |
| Premier lancement, jouée en entier, puis deuxième lancement | elle commence toute seule, mène au local, et ne se rejoue pas la fois d'après ; on peut la revoir depuis le menu |
| Mourir partout où l'on peut mourir | reprise au même endroit en moins de trois secondes, puis jouée jusqu'au bout |
| La passer depuis la pause | local, aucun son ne reste |
| Quitter au milieu, relancer | on reprend au même endroit, lampe en main |
| Ne rien faire pendant deux minutes et demie à chaque étape de l'école | rien ne se bloque |

## L'image sur une vraie carte graphique (`node test/carte.mjs`)

La 0.3.0 devenait blanche dès le début de l'introduction sur un PC Windows. Des branches des arbres n'avaient pas de normale : le calcul sans carte des essais le pardonnait, une vraie carte en fait des pixels invalides, et la lueur les étalait en blanc sur tout l'écran.

L'essai réécrit chaque programme d'image avec les règles de Direct3D et compte les pixels invalides. La 0.3.0 y échoue (978 à 4 023 valeurs invalides dans la forêt) ; les versions suivantes n'en ont aucune, de la forêt à la porte, dans le local, dans la maison, face à Simon, au bal, dans la neige de la cassette 03 (12 étapes) et au laboratoire (22 vues). C'est une imitation : elle ne remplace pas un essai sur un vrai PC.

## La cassette 01 (`node test/scenarios.mjs`)

| Cas | Essai | Résultat |
| --- | --- | --- |
| 01 | Suivre l'objectif affiché, du départ de Daniel à la voiture | finie |
| 02 | Tout faire avant qu'on le demande | l'histoire saute ce qui est déjà fait, finie |
| 03 | Passer la soirée dehors | l'histoire continue |
| 04 | Ne rien faire pendant six minutes, le soir | rien ne se bloque |
| 05 | Rester immobile en pleine chasse | il trouve et il tue en 64 à 86 secondes |
| 06 | Se cacher sans être vue, puis sous ses yeux | la première tient, la deuxième non |
| 07 | S'échapper par l'entrée, par la porte rouge, par la porte de derrière | les trois marchent |
| 08 | Mourir à chaque étape de la nuit, puis finir | reprise à l'objectif en cours, loin de lui, objets gardés, sursauts déjà vus non rejoués |
| 09 | Porte verrouillée | il la défonce, on a le temps de sortir de l'autre côté, elle reste défoncée |
| 10 | Répondeur débranché | l'autre fin |
| 11 | Raccrocher au nez du téléphone, deux fois | l'histoire continue |
| 12 | Remettre le courant pendant la chasse | il vient le couper |
| 13 | Mourir dans la voiture, puis démarrer | finie |
| 14 | Éjecter en pleine chasse, puis reprendre | même objectif, objets gardés, aucun son au local |
| 15 | Mode Histoire, joueur peu adroit | finie |
| 16 | Bruits écrits à l'écran | jamais, sauf si on le demande |
| 17 à 24 | Tourner autour des meubles, meubles cassés, glissade, hache lancée et reprise, anciennes sauvegardes | il répond à chaque fois, on n'est jamais enfermé |

## La cassette 02

| Essai | Résultat |
| --- | --- |
| `bal_partie.mjs` : un robot joue la cassette entière, avec la vraie Alice, en suivant ses règles ou en abusant du flash | finie dans les deux styles, vers les deux fins, en 10 à 26 minutes de jeu et une à six morts selon le tirage |
| `scenarios_bal.mjs` : l'histoire, dans l'ordre et dans le désordre, mourir à chaque étape, se jeter sur Alice pendant l'attaque, toutes les issues, les textes | tout passe |
| `bal_alice.mjs` : compte, rires, course, flashs répétés, cachettes répétées, tourner en rond | elle répond à chaque abus ; le cas « monter sur scène pendant qu'elle compte » a raté une fois sur trois (elle n'a pas réagi) |
| `bal_gestes.mjs`, `bal_decor.mjs`, `bal_socle.mjs` : portes, porter, cachettes, soins, papiers, objets cassés, son manquant | tout passe |
| `carte.mjs bal` | aucun pixel invalide |

Rejoué pour la 1.1.0 avec les nouveaux mouvements : `scenarios_bal.mjs` passe, sauf une fois sur onze le cas « dans le désordre », où le robot, attrapé en portant Usayuko, n'a pas su revenir à l'infirmerie. Les neuf essais suivants de ce cas passent.

Un robot qui suivait bien les règles est resté une fois sur plusieurs devant l'infirmerie sans finir de poser Usayuko ; l'endroit où l'on peut le poser a été élargi depuis.

## La cassette 03 (`node test/ski_partie.mjs`, `node test/ski_erre.mjs`)

Refaite pour la 0.7.0 : tout a été rejoué.

- Partie entière jusqu'à la fin « hiver » : 16 minutes de jeu, sept morts. L'autre fin est atteinte six fois sur six en partant du bois d'∆iden.
- Le bois d'∆iden est le passage le plus dur : 2 à 8 minutes et une à cinq morts selon le tirage pour un robot prudent. Une partie entière y était encore au bout de onze minutes, la limite de l'essai, après y être mort cinq fois : elle n'a pas été menée à terme.
- Rejoué pour la 1.1.0 : partie entière jusqu'à la fin « hiver », quatre morts.
- Un joueur qui erre au hasard dans le bus, la forêt et le bois : jamais hors du décor ni sous le sol.

## La cassette 04 (`node test/labo_partie.mjs`, `node test/labo_erre.mjs`)

| Essai | Résultat |
| --- | --- |
| Parties entières au clavier, ennemis réels : prudent, qui fonce, qui oublie de changer de vision, mode histoire | les trois fins sont atteintes ; 6 à 12 minutes de jeu et une à six morts |
| Un joueur qui erre au hasard, trois passages sur chacune des sept étapes | jamais hors du décor, jamais bloqué |
| Hyuto t'attrape pile au moment où tu entres dans le bloc | la partie reprend normalement |
| Un chariot lancé devant le lecteur de bandes | bloquait la partie (trouvé par un robot) ; il repart à sa place et on ne peut plus en lancer à ce moment-là |
| Au retour, le bouton « Renommer » et sa réponse | vérifié, une seule fois |

Rejoué pour la 1.1.0 : trois parties entières, une par fin, en 8 à 9 minutes de jeu.

## Les cassettes 05 à 15 et l'acte final (`node test/bandes.mjs NN`, `node test/final.mjs`)

Refaites pour la 1.1.0 : tout a été rejoué. Un robot suit l'objectif affiché, avec les vraies touches et les vrais ennemis, du début de la cassette jusqu'à la fin demandée. Il connaît le chemin : une personne mettra plus longtemps.

| Cassette | Une fin | L'autre fin |
| --- | --- | --- |
| 05 | la vraie : 6 min 50, 1 mort | la fausse : 7 min 40, 1 mort |
| 06 | treize : 6 min, 0 mort | quinze : 5 min 10, 0 mort |
| 07 | dehors : 12 min 30, 4 morts | au téléphone : 10 min 50, 5 morts |
| 08 | la main tenue : 4 min 40, 0 mort | la main lâchée : 4 min 50, 1 mort |
| 09 | porte ouverte : 5 min 20, 2 morts | éteinte : 6 min 30, 2 morts |
| 10 | le message : 7 min 40, 2 morts | raccrocher : 6 min 30, 0 mort |
| 11 | yeux ouverts : 5 min, 0 mort | yeux fermés : 5 min 20, 1 mort |
| 12 | dehors : 8 min, 0 mort | le fusible rouge : 7 min 50, 0 mort |
| 13 | à deux : 4 min 10, 0 mort | seul : 4 min 10, 0 mort |
| 14 | tirer : 6 min, 1 mort | baisser l'arme : 6 min, 1 mort |
| 15 | passer : 4 min 40, 0 mort | rester : 5 min, 0 mort |
| Acte final | le matin : 5 min, 0 mort | la seizième : 3 min 50, 0 mort |

Trouvé en rejouant : dans la 06, les zones des élèves se chevauchaient et l'on pouvait laisser le mauvais en visant le bon. La file est plus espacée ; neuf parties sur neuf prennent ensuite l'élève visé.

`final.mjs` vérifie le local : rien avant la 15, l'acte final qui part tout seul quand les quinze sont vues, quitter, reprendre, les deux fins, « Revenir au dernier choix », la peluche qui danse, et une sauvegarde de la 1.0.0 qui reçoit bien le nouvel acte final. Il suit aussi les mains, les pieds et la tête de la peluche pendant mille images de danse : aucun à-coup.

`peluche_app.mjs` ouvre la vraie application avec un morceau dans « Musique de la peluche » : morceau livré avec le jeu qui joue dès le premier clic, dossier vide, morceau ajouté pendant la partie, tempo trouvé, boucle sur des mesures entières, danse calée au début et huit secondes plus tard, fichier illisible. 13 sur 13, avec un fichier ogg comme avec le son d'une vidéo mp4. Écart entre la danse et le son : moins d'un centième de battement.

`carte.mjs` : aucun programme d'image refusé dans ces cassettes ni dans l'acte final.

## Les mouvements

Simon, Werewolf, Alice, Yiero, Fen, Lysia et Miller filmés image par image, avant et après : départ, virage, course, demi-tour sur place, attente, marches. Aucun corps cassé. Les pieds s'enfoncent moins dans les marches (Simon : 8 cm avant, 4 cm après). Toutes les cassettes ont été rejouées avec ces mouvements.

## Trous et murs invisibles (`node test/murs.mjs`)

Un regard est lancé dans toutes les directions depuis chaque point où l'on peut marcher, et comparé aux obstacles réels.

| Lieu | Points | Murs à l'envers, trous, obstacles invisibles |
| --- | --- | --- |
| École de l'introduction, portes fermées puis ouvertes | 373 | aucun |
| Cour | 507 | aucun |
| Forêt | 815 | aucun |
| École du bal | 2181 | aucun |
| Maison de Daniel | toute la maison | un signalé : l'échelle du cagibi, visible, mais ajourée |

L'essai saute quelques zones de l'école de l'introduction (bibliothèque, patio, une partie des couloirs).

## La difficulté (nuit seule, des clés à la voiture)

Mesuré sur la 0.3 ; pas refait en entier depuis que Simon répond quand on tourne autour des meubles.

Le robot connaît la maison : une vraie personne mettra plus longtemps.

| Joueur | Parties | Durée | Morts | Finies |
| --- | --- | --- | --- | --- |
| se sauve et se cache | 26 | 2,8 à 5,8 min | 0 à 2 | toutes |
| ne se sauve jamais | 7 | | 0 à 6 | toutes |
| court tout le temps | 7 | | 0 | toutes |

## Des joueurs qui font n'importe quoi (`node test/joueurs.mjs`)

Toucher à tout, courir partout, vivre dehors, tout fermer, se cacher sans fin, ne rien faire, coller à Simon, de jour comme en pleine chasse. Le robot signale deux répliques à la fois, un bruit écrit, un Simon figé ou qui saute d'un endroit à l'autre, une mort sans signe avant, un joueur bloqué, une erreur du programme. Dix-neuf parties de cinq à huit minutes, aucune faute à la fin.

Corrigé grâce à ces parties : on pouvait passer à travers Simon ; il ne voyait pas quelqu'un debout à deux mètres sur son côté, et s'il l'apercevait en se tournant il l'oubliait aussitôt (il s'arrête maintenant et vient voir) ; une étape se validait toute seule après une reprise ; la mort dans la voiture arrivait sans prévenir.

## Image et son

- Vérifié sur captures : chaque étape de l'introduction, les apparitions du soir, Simon qui marche, court, frappe, défonce une porte, fouille, la voiture, les fins, les quinze jaquettes.
- Son enregistré en temps réel et mesuré : la poursuite monte d'environ 15 décibels au-dessus de la maison calme, sans saturer.
- Voix : 8654 contrôles automatiques (hauteur, durée, une seule réplique à la fois).

## Application

Version Linux, copiée dans un dossier neuf et lancée hors ligne : 27 contrôles sur 27 (introduction au premier lancement, cassette 01 jouée jusqu'à la fin, fermeture et relance, reprise en cours de partie, aucune demande vers Internet). Un premier passage s'était arrêté au générique : la capture d'écran de l'essai avait dépassé son délai sur cette machine sans carte graphique ; le deuxième est allé au bout. Les cassettes 02 à 15 et l'acte final ont été joués en entier hors de l'application, pas dedans.

## Pas vérifié

- Les essais « murs invisibles », « difficulté » et « joueurs qui font n'importe quoi » de la cassette 01 datent des versions précédentes : son décor et Simon n'ont pas changé.
- Les sons ont été mesurés, jamais écoutés par quelqu'un.
- Le fichier Windows n'a pas été lancé sous Windows. Il est fait des mêmes fichiers que la version Linux testée.
- Les images par seconde sur une vraie carte graphique. La machine d'essai n'en a pas.
- La peur elle-même. Elle est réglée sur des images, des sons mesurés et des parties de robot ; seule une vraie partie dira si ça marche.
