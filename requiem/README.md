# Paper Requiem

Jeu d'horreur et d'action en 3D, jouable seul ou jusqu'à six en ligne. Il rejoue les grandes scènes du RP : chaque joueur contrôle un des personnages présents ce jour-là, avec ses capacités à lui. Personnages au trait d'encre, aplats de couleur et ombres nettes, comme dans les dessins.

Deux versions qui jouent ensemble avec le même code de salon : un zip pour PC Windows et une application Android.

## Les chapitres

| Chapitre | Date dans l'histoire | Ce qu'on y fait |
| --- | --- | --- |
| La porte est restée ouverte | 13 juillet 2024 | Se cacher d'Alice dans une école plongée dans le noir |
| Lysia piratée | 26 au 28 octobre 2024 | Filature, message à déchiffrer, poursuite, piratage |
| Le bal d'Halloween | 30 et 31 octobre 2024 | Fête, cachettes, puis repousser Alice couloir après couloir |
| Voyage au ski | Décembre 2024 | Descente, tempête, chalet assiégé |
| La frontière de couleur | 7 au 9 février 2025 | Silhouettes qui avancent quand on ne les regarde pas, duel, piège |
| L'exil | 18 au 22 février 2025 | Tenir la nuit, reconnaître les fausses voix, contrer des commandes |
| Lune de sang | 27 au 30 mars 2025 | Deux nuits : barricades, couvre-feu, combat du Bélier Noir |
| Retenir Alice | Nuit du 10 au 11 mai 2025 | Simon et Lysia seuls contre Alice, sans la vaincre |
| Le Sourire | Mai à août 2025 | L'hôpital, une chose qui entend et voit tout |
| La chute d'Alice | Octobre 2025 à janvier 2026 | Le jardin, la ville en ruine, le Titan |
| Partenaires | Avril 2026 | Le cabaret de l'Underground, dos à dos |
| Les Abysses | Avril et mai 2026 | Les quatre domaines, puis Yiero |
| La ferme | Juillet à septembre 2026 | Une ville vide, une fuite de nuit, un duel à l'oreille dans le noir, puis les au revoir |

Chaque chapitre a ses propres règles, ses cinématiques et ses points de reprise. Les personnages que personne ne prend sont joués par l'ordinateur ; au-delà de l'effectif de la scène, des renforts deviennent disponibles.

## Jouer à plusieurs

Une personne crée un salon et donne le code à cinq caractères. Les joueurs se relient directement entre eux (WebRTC) ; le service public PeerJS ne sert qu'à se trouver.

- Si le réseau d'un joueur coupe (passage du wifi à la 4G, écran verrouillé), le jeu le reconnecte tout seul et il reprend son personnage.
- Si l'hôte disparaît, un autre joueur prend le relais et la partie continue.
- **Chat vocal de proximité** : la voix vient de la position du personnage et reste compréhensible jusqu'au bout de sa portée. On coupe ou on rouvre son micro avec `,` (`M` sur un clavier QWERTY). Volume des voix, gain du micro, seuil et « appuyer pour parler » se règlent.

La progression est gardée sur l'appareil de chaque joueur. « Continuer » reprend au dernier point atteint, seul ou en rouvrant un salon.

## Commandes

| PC | Action |
| --- | --- |
| ZQSD (ou WASD), souris | Se déplacer, regarder |
| Maj, Ctrl ou C, Espace | Courir, s'accroupir, esquiver |
| E | Agir, ouvrir, relever un ami |
| Clic gauche, clic droit | Frapper, viser |
| A (Q en QWERTY), R, X | Les trois capacités (affichées à l'écran) |
| F | Lampe |
| V, virgule | Parler (si « appuyer pour parler » est réglé), couper le micro |

Au téléphone : pouce gauche pour avancer (à fond pour courir), pouce droit pour regarder, boutons à droite. Sensibilité, champ de vision, taille des boutons, mode gaucher et vibrations sont dans les réglages. La qualité d'image ne change que si on la change soi-même.

## Fabriquer

Il faut Node 22. Les deux versions partagent le même jeu, assemblé par `assemble.mjs`.

```sh
npm install --no-save && node pc/build.mjs Paper-Requiem-PC.zip
```

Pour Android : le SDK (`platforms;android-35`, `build-tools;35.0.0`), un JDK et une clé de signature, qui n'est pas dans le dépôt et ne doit pas y être.

```sh
ANDROID_HOME=/chemin/sdk CLE=/chemin/cle.jks CLE_PASSE=motdepasse CODE=1 VERSION=1.0 sh android/build.sh
```

Android n'accepte une mise à jour que si elle est signée avec la même clé et si `CODE` augmente.

## Fichiers

- `js/jeu.js`, `js/scene.js`, `js/cine.js` : partie, étapes et objectifs, cinématiques
- `js/chapitres/` : un ou plusieurs fichiers par chapitre
- `js/reseau.js`, `js/voix.js` : liaison entre joueurs, chat vocal de proximité
- `js/heros.js`, `js/joueur.js`, `js/ia.js`, `js/etres.js` : capacités, commandes, alliés et ennemis
- `js/encre.js`, `js/rendu.js`, `js/monde.js`, `js/effets.js` : trait d'encre, lumière, décors
- `js/son.js`, `outils/sons*.py` : sons et musiques, avec leurs sources ; crédits dans `js/credits.js`
- `outils/*.py` : personnages, animations et décors, fabriqués dans Blender (`outils/fabrique.py`, `outils/cuisson.py`)
- `pc/`, `android/` : application Windows (Electron), application Android
