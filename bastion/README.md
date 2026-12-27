# Paper Bastion

Jeu de cartes roguelike en 2D papier, seul ou en coopération en ligne jusqu'à quatre. Il reprend le principe de *Breach the Bastion* (Roblox) : 3 mana par tour, un deck qu'on construit de combat en combat, des reliques, des potions, une carte à embranchements et un boss au bout de chaque acte.

Page statique, sans étape de construction : tout est dessiné et sonorisé par le code.

## Les huit personnages

| Personnage | Mécanique |
| --- | --- |
| Simon | Élan : chaque carte jouée nourrit ses gros coups. Doute : un ennemi qui doute assez abandonne. |
| Lun | Goudron : un poison qui ignore le Blocage, souvent payé en PV. |
| Usayuko | Rage et Épines : encaisser rend plus fort. |
| Ashura | Drones : ils agissent seuls à la fin du tour. |
| Silva | Étoiles et gadgets : cailloux et pétards à 0 mana. |
| Lysia | Batterie : le mana non dépensé se garde, pour des décharges et des boucliers d'équipe. |
| Miles | Viseur et Douleur : coups critiques, et dégâts payés plus tard. |
| Daniel | Cultures : on sème, on protège, on récolte. |

## Jouer à plusieurs

Une personne crée un salon et envoie le lien (ou le code à 5 caractères). L'hôte fait tourner la partie ; les autres envoient leurs actions. Un joueur déconnecté est joué automatiquement jusqu'à son retour, et l'hôte peut recharger sa page puis « Continuer » : le salon rouvre avec le même code.

Deux façons d'héberger, choisies automatiquement :

- **Hébergement statique en https** (GitHub Pages par exemple) : connexion directe entre navigateurs avec PeerJS. Certains réseaux très fermés (entreprise, école) peuvent la bloquer.
- **Serveur Node** : `npm install && npm start`, puis `http://localhost:8080`. Tout passe par ce serveur, donc aucun problème de réseau entre joueurs. Le port se règle avec `PORT`.

## Application Android

`android/paper-bastion.apk` s'installe sur Android 7 ou plus récent. Le jeu est embarqué : le mode solo marche sans connexion. À plusieurs, l'application passe par PeerJS, comme la version hébergée en statique : on peut donc jouer ensemble depuis l'une et l'autre, avec le code du salon.

Pour la refabriquer, il faut le SDK Android (`platforms;android-35`, `build-tools;35.0.0`), un JDK et une clé de signature :

```sh
ANDROID_HOME=/chemin/sdk CLE=/chemin/cle.jks CLE_PASSE=motdepasse CODE=3 VERSION=1.2 sh android/build.sh
```

Android n'accepte une mise à jour que si elle est signée avec la même clé et si `CODE` augmente. La clé n'est pas dans le dépôt, et ne doit pas y être.

## Fichiers

- `js/engine.js` : règles (sans affichage, état en JSON, hasard reproductible)
- `js/cards.js`, `js/world.js` : cartes, héros, reliques, potions, ennemis, événements
- `js/rig.js`, `js/heroes.js`, `js/monsters.js`, `js/icons.js`, `js/art.js` : dessins
- `js/scene.js`, `js/cine.js`, `js/audio.js` : scène de combat, cinématiques, sons et musique
- `js/net.js`, `server.js` : réseau
- `js/main.js` : écrans et commandes
- `android/` : application Android (une WebView plein écran), icône et script de fabrication

## Tests

- `node test/bot.mjs 20 simon+lun` : parties simulées, pour l'équilibrage (`sh test/sims.sh 20` pour tous les groupes)
- `node test/e2e.mjs` : partie en ligne à trois navigateurs, avec déconnexions
- `node test/tour.mjs <dossier> 1440 810 ashura`, `node test/tailles.mjs <dossier>`, `node test/play.mjs <dossier>` : captures d'écran
- `node test/pages.mjs` : arrivée par le lien depuis un hébergement statique et le service public PeerJS
- `node test/cartes.mjs 412 892` : vérifie que le texte de chaque carte tient dans son cadre
- `node test/geste.mjs` : cartes jouées d'un geste sec, quand un téléphone lent rate des mouvements
- `PEERJS=<chemin de peerjs> node test/veille.mjs` : version téléphone, bouton Retour, appli mise en veille pendant une partie en ligne
- `node test/marathon.mjs` : parties entières accélérées dans le navigateur, pour trouver les erreurs tardives

Tous sauf le premier demandent Playwright.

## Crédits

Polices Lilita One et Grandstander (OFL), PeerJS (MIT) : licences dans `vendor/`.
