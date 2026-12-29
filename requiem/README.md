# Paper Requiem

Jeu d'horreur en vue subjective, seul ou jusqu'à six en ligne. Une seule nuit, dans la vallée autour de la Paper School : le collier d'Alice s'est brisé, ses six morceaux sont dehors, et tant qu'ils y sont, elle marche.

Pas de combat. On se cache, on retient son souffle, on court. Version PC Windows (zip), sans rien à installer.

## La nuit

1. **L'école** : sortir, alors que sa porte est ouverte.
2. **La vallée** : monde ouvert de nuit, avec une route qui en fait le tour. Une camionnette pour six, une voiture, deux quads, des vélos silencieux. Une vingtaine d'évènements à découvrir, quatre abris où sauvegarder. Alice y rôde, et plus on ramasse de morceaux, plus elle est proche.
3. **Six lieux, dans l'ordre qu'on veut**, chacun gardé par quelque chose qui a ses propres règles :

| Lieu | Ce qui garde le fragment |
| --- | --- |
| L'hôpital | Des patients qui n'avancent que si personne ne les regarde |
| La ferme | Le Bélier Noir : il suit les traces que tu laisses |
| La forêt profonde | L'Entité : elle prend la voix de tes amis, et ne supporte pas la flamme |
| La montagne | Un loup à qui il ne faut pas tourner le dos, puis Le Sourire, dans le chalet |
| Le bunker | Quelque chose qui ne bouge que dans le noir |
| Le vieux puits | Les Abysses : ne bouge pas quand les yeux s'ouvrent |

4. **Sa chambre** : rapporter le collier.

La première fois qu'on t'attrape, tu t'en sors en sang. La deuxième, non. À plusieurs, un ami a 45 secondes pour te relever.

## Jouer à plusieurs

Une personne ouvre la nuit et donne le code à cinq caractères. Les joueurs se relient directement entre eux (WebRTC) ; le service public PeerJS ne sert qu'à se trouver.

- Si le réseau d'un joueur coupe, le jeu le reconnecte tout seul. Si l'hôte disparaît, un autre prend le relais.
- **Chat vocal de proximité** : la voix vient de la position du personnage. Volume des voix, puissance du micro, seuil et « appuyer pour parler » se règlent.
- **Les monstres entendent ton micro** (désactivable dans les réglages, onglet Voix).

La partie est gardée sur l'ordinateur de chaque joueur. « Reprendre la nuit » repart du dernier abri.

## Commandes

| Touche | Action |
| --- | --- |
| ZQSD (ou WASD), souris | Se déplacer, regarder |
| Maj, Ctrl | Courir (on t'entend de loin), s'accroupir |
| Espace | Retenir son souffle ; frein à main en véhicule |
| E | Agir, ouvrir, se cacher, relever un ami |
| F, clic droit, R | Lampe, resserrer le faisceau, changer la pile |
| A (Q en QWERTY) | Le don de ton personnage ; klaxon en véhicule |
| G, H | Jeter une fusée, se soigner |
| Tab | La carte et le sac |
| V, virgule (M en QWERTY) | Parler (si « appuyer pour parler » est réglé), couper le micro |
| Échap, F11 | Pause et réglages, plein écran |

La qualité d'image ne change que si on la change soi-même.

## Fabriquer

Il faut Node 22.

```sh
npm install --no-save && node pc/build.mjs Paper-Requiem-PC.zip
```

## Fichiers

- `js/nuit/` : la nuit, un fichier par lieu, plus `alice.js` (celle qui rôde) et `outils.js`
- `js/peur.js` : ce qui fait peur entre deux monstres ; `js/monstres.js`, `js/ia.js` : ce qui chasse
- `js/joueur.js`, `js/bras.js` : vue subjective, cachettes, blessures ; `js/vehicules.js` : conduite
- `js/jeu.js`, `js/scene.js` : partie, étapes, sauvegarde
- `js/reseau.js`, `js/voix.js` : liaison entre joueurs, chat vocal de proximité
- `js/encre.js`, `js/rendu.js`, `js/monde.js`, `js/traces.js` : trait d'encre, lumière, décors, sang
- `js/son.js`, `outils/sons*.py` : sons et musiques, avec leurs sources ; crédits dans `js/credits.js`
- `outils/*.py` : personnages, animations et décors, fabriqués dans Blender
- `pc/` : application Windows (Electron)
