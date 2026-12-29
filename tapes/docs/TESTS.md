# Tests de la version 0.1.2

Tout ce qui suit a été réellement exécuté. Ce qui n'a pas pu l'être est écrit à la fin.

## Parties complètes jouées par un robot

`node test/scenarios.mjs` ouvre le jeu dans Chromium, joue du générique du début jusqu'à une fin, et signale toute faute : deux Simon, Simon qui saute d'un endroit à l'autre, événement hostile après la fin, capture avant le premier avertissement, téléphone qui sonne sans fin, tâche perdue, photo à deux endroits, joueur hors du décor, erreur du programme.

| Partie | Résultat |
| --- | --- |
| Photo prise très tôt, tout est dit | fin « La deuxième assiette » |
| Ouvrir immédiatement | fin « Une place vide » |
| Appels ignorés | fin « De l'autre côté » |
| Tout est déjà fermé | fin « De l'autre côté » |
| Tout est fermé, mode Histoire | fin « De l'autre côté » |
| Rien de fermé, jamais de courant, on fuit | fin « Une place vide » |
| Caché sous le lit | fin « Une place vide » |
| Caché dans le placard, porte fermée | fin « Une place vide » |
| Capture puis reprise | fin « La deuxième assiette » |
| Photo levée au dernier moment | fin « La deuxième assiette » |
| Bonus du répondeur, courant rétabli | « De l'autre côté » et « Hors champ » |
| Appel à Daniel, bruit de télévision | fin « Une place vide » |
| La télévision attire Simon | il s'en approche, fin atteinte |
| Photo montrée dans la maison, sans vitre | fin « La deuxième assiette » |
| Pause pendant l'appel | rien n'avance pendant la pause, le message est gardé |
| Éjection pendant la panne, puis reprise | tâches, photo, lampe et message retrouvés |
| Capture en mode Histoire | reprise au début de la visite, fin atteinte |
| Rembobiner pendant la visite | la partie repart de zéro, sans reste de la précédente |

18 sur 18 sans faute.

## Simon, plus sombre et plus inquiétant (nouveau dans la 0.1.2)

- Photos dans le jeu : immobile au fond du jardin, tête baissée derrière la vitre puis tête relevée, dans une porte, hésitation, poursuite, capture seconde par seconde, vu de sous le lit, visage de près en pleine lumière. Le visage reste visible dans toutes les poses, même de très près.
- Les deux regards : pupilles énormes au repos, réduites à un point quand il a trouvé le joueur.
- Les 18 parties ci-dessus ont été rejouées après ces changements, avec les mêmes fins qu'avant. Sa vitesse, sa vue et son ouïe n'ont pas changé.
- Les lampes qui baissent, les accrocs de bande, le choc sonore et le zoom suivent les réglages « Clignotements », « Secousses » et « Intensité des sursauts ». La même capture a été jouée avec ces réglages actifs, puis tous coupés : plus aucun accroc ni secousse, zoom réduit, choc sonore presque muet.

## Local et lecteur

- Prendre une boîte, la retourner, insérer, entrer dans la bande, éjecter, reprendre, rembobiner, générique et retour devant le téléviseur.
- Les cinq touches du magnétoscope au survol et au clic. L'introduction et le film d'insertion se passent avec une touche.
- Écrans 16/9, 4/3, très large et fenêtre étroite.
- Les bandes 02 à 15 n'ont pas de bouton de lecture et ne chargent aucune ressource absente.

## Application

La version Linux, fabriquée avec les mêmes fichiers que la version Windows, a été lancée et utilisée au clavier et à la souris : allumage, liste, lecture de la bande, déplacement, pause, éjection, retour au local, « Quitter ». Aucune erreur. Toute demande vers Internet est bloquée par l'application.

## Son

L'appel et la visite ont été enregistrés en temps réel et mesurés de nouveau. Les pas de Simon dehors ressortent en général de 6 à 20 dB au-dessus de la pluie et de la nouvelle nappe grave, sa voix de 14 à 24 dB. Une voix toute proche saturait : corrigé, plus aucun dépassement.

## Performances

| | Mesuré | Objectif |
| --- | --- | --- |
| Calcul du jeu par image | 0,3 à 0,4 ms | moins de 4 ms |
| Objets dessinés par image | 130 à 235 | moins de 400 |
| Triangles par image, ombres comprises | 0,3 à 1,1 million | moins de 2 millions |
| Images par seconde sur une carte graphique | **non mesuré** | 60 en 1080p, qualité Normal |

La machine d'essai n'a pas de carte graphique : tout y est dessiné par le processeur, à 2 ou 3 images par seconde. Ce chiffre ne dit rien d'un vrai PC.

## Pas vérifié

- Le fichier Windows n'a pas été lancé sous Windows.
- Aucune personne n'a encore joué la bande en entier : la durée annoncée sur la boîte (15 à 20 minutes) est celle du brief. Le robot, qui ne cherche rien, met 5 à 10 minutes.
- La peur, le rythme et la difficulté n'ont été réglés que sur des mesures et des images.
