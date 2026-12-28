# Paper Bastion

Jeu de cartes roguelike en 2D papier, seul ou en coopération en ligne jusqu'à quatre. Il reprend le principe de *Breach the Bastion* (Roblox) : 3 mana par tour, un deck qu'on construit de combat en combat, des reliques, des potions, une carte à embranchements et un boss au bout de chaque acte.

Page statique, sans étape de construction : tout est dessiné et sonorisé par le code.

## Les huit personnages

| Personnage | Mécanique |
| --- | --- |
| Simon | Deux faces : chaque carte a un recto (Simon, qui parle et gagne la Conviction des ennemis jusqu'à en faire des Amis) et un verso (Shoda, qui cogne). |
| Lun | Encre : pas de mana, les cartes coûtent des PV. L'encre versée forme des flaques qu'on réabsorbe ou qu'on fait jaillir. |
| Usayuko | Garde et renvoi : trois zones, des attaques annoncées, des parades, et une Charge rendue d'un seul DROPKICK. |
| Ashura | Circuit de pièges : cinq emplacements, une réaction en chaîne, l'ordre des pièces change tout. |
| Silva | Constellations : pas de mana, chaque carte allume des étoiles sur un ciel de 3 × 3, et les figures font l'effet. |
| Lysia | Programme en boucle : les instructions restent installées et tournent à chaque tour, sans dépasser la chaleur. |
| Miles | Viseur : un curseur à arrêter au bon moment, et des dégâts payés plus tard en Douleur. |
| Daniel | Ferme et cuisine : quatre parcelles, un garde-manger, 21 recettes à marier. |

Plus de 500 cartes, 71 reliques, 16 potions, 26 événements, 39 ennemis (les élites et les boss ont chacun leur règle), quatre actes, trois niveaux de difficulté.

Mana : 3 par tour, perdu s'il n'est pas dépensé, jamais plus de 6 d'un coup, et une seule relique à mana par joueur.

## Jouer à plusieurs

Une personne crée un salon et envoie le lien (ou le code à 5 caractères). L'hôte fait tourner la partie ; les autres envoient leurs actions. Un joueur déconnecté est joué automatiquement jusqu'à son retour, et l'hôte peut recharger sa page puis « Continuer » : le salon rouvre avec le même code.

Tant que tout le monde n'a pas validé, on peut annuler sa fin de tour (ou son « prêt » entre deux combats).

Deux façons d'héberger, choisies automatiquement :

- **Hébergement statique en https** (GitHub Pages par exemple) : connexion directe entre navigateurs avec PeerJS. Certains réseaux très fermés (entreprise, école) peuvent la bloquer.
- **Serveur Node** : `npm install && npm start`, puis `http://localhost:8080`. Tout passe par ce serveur, donc aucun problème de réseau entre joueurs. Le port se règle avec `PORT`.

## Version PC

Un zip pour Windows 10 et 11 (64 bits) : on l'extrait, on lance `Paper Bastion.exe`. Le jeu s'ouvre dans sa propre fenêtre, sans navigateur ni installation, et joue avec l'application Android grâce au code du salon. F11 met en plein écran. Réduite, la fenêtre de l'hôte continue de faire tourner la partie.

Le zip dépasse la taille permise par GitHub pour un fichier, il n'est donc pas dans le dépôt. Pour le fabriquer (Node 22, `zip` et `unzip`) :

```sh
npm install --no-save esbuild resedit && node pc/build.mjs Paper-Bastion-PC.zip
```

Les deux côtés doivent avoir une version compatible du jeu ; sinon l'hôte refuse l'entrée et le dit.

## Application Android

`android/paper-bastion.apk` s'installe sur Android 7 ou plus récent. Le jeu est embarqué : le mode solo marche sans connexion. À plusieurs, l'application passe par PeerJS, comme la version hébergée en statique : on peut donc jouer ensemble depuis l'une et l'autre, avec le code du salon.

Pour la refabriquer, il faut le SDK Android (`platforms;android-35`, `build-tools;35.0.0`), un JDK et une clé de signature :

```sh
ANDROID_HOME=/chemin/sdk CLE=/chemin/cle.jks CLE_PASSE=motdepasse CODE=6 VERSION=2.3 sh android/build.sh
```

Android n'accepte une mise à jour que si elle est signée avec la même clé et si `CODE` augmente. La clé n'est pas dans le dépôt, et ne doit pas y être.

## Fichiers

- `js/engine.js` : règles (sans affichage, état en JSON, hasard reproductible)
- `js/cards.js`, `js/heros/` : cartes et mécanique propre à chaque personnage
- `js/world.js`, `js/foes.js`, `js/statuts.js` : reliques, potions, événements, ennemis, actes, effets
- `js/rig.js`, `js/heroes.js`, `js/bestiaire.js`, `js/decors.js`, `js/icons.js`, `js/art.js` : dessins
- `js/scene.js`, `js/cine.js`, `js/audio.js` : scène de combat, cinématiques, sons et musique
- `js/plateaux.js` : panneaux propres à chaque personnage
- `js/net.js`, `server.js` : réseau
- `js/main.js` : écrans et commandes
- `pc/`, `android/` : application Windows (Electron), application Android

## Tests

- `node test/verif.mjs` : toutes les données et les règles de mana
- `node test/bot.mjs simon 20 0` : parties simulées, pour l'équilibrage (`sh test/sims.sh 20 0` pour tout le monde)
- `node test/partie.mjs simon,lun` : parties entières dans le vrai affichage (`AMIS=silva,miles` pour plusieurs joueurs)
- `node test/panneaux.mjs` : gestes de chaque personnage, à la souris et au doigt
- `node test/e2e.mjs` : partie en ligne à trois navigateurs, avec annulations et déconnexions
- `node test/qualite.mjs` : la qualité ne baisse jamais toute seule
- `SYSTEME=linux node pc/build.mjs /tmp/pb && xvfb-run -a node test/croise.mjs /tmp/pb/paper-bastion` : application PC et version téléphone dans la même partie
- `node test/pages.mjs` : arrivée par le lien depuis un hébergement statique et le service public PeerJS
- `node test/cartes.mjs 412 892` : le texte de chaque carte tient dans son cadre
- `node test/geste.mjs` : cartes jouées d'un geste sec, quand un téléphone lent rate des mouvements
- `PEERJS=<chemin de peerjs> node test/veille.mjs` : bouton Retour, appli mise en veille pendant une partie en ligne
- `node test/vues.mjs <dossier> pc simon combat,shop` : captures d'écran
