# 02 — Le lore, les persos, leurs planches, leurs voix

## Le principe

Chaque perso du film est **la photo de profil Discord (PP) d'un membre de son serveur**. Le perso porte le prénom du
membre, jamais le nom du perso d'origine (ni dans les sous-titres, ni dans les bulles, ni dans les textes à l'écran).

Le serveur est un serveur de **RP sur le thème FPE / école en papier** (l'univers « paperafterbell »), mais **rien à voir
avec son jeu Paper Afterbell** : pas de Simon, aucun perso ni décor du jeu. Dans l'ancienne version, j'avais appelé le
serveur « FPE RP » (1 024 membres) : c'était une invention, pas une info de l'utilisateur.

## La hiérarchie = la force

La force de chacun dépend de son **rôle Discord** : propriétaire > fondateur > staff > membre.
Les **anciens** fondateurs et **anciens** staff ont une **force cachée** qui peut ressurgir s'ils se concentrent.

## Le casting

| Nom (à l'écran) | PP = perso | Rôle sur le serveur | Planche dans `references/sprites/` | Capacités à respecter (celles du perso d'origine) |
|---|---|---|---|---|
| **Evan** | Sonic | **Propriétaire** + fondateur (avec Ink). Le plus fort. | `Evan_Sonic_SonicAdvance3.png` (utilisée), `Evan_Sonic_planche_sonichedge707.png` | Vitesse, spin dash, **homing attack (c'est SON truc, ne la donner à personne d'autre)**, forme dorée possible |
| **Ink** (alias Raven, **même personne**) | Silver | Fondateur | `Ink_Silver.png` | Psychokinésie (soulever, figer, projeter) |
| **Ashura** | Shadow | Staff | `Ashura_Shadow_SonicBattle.png` (pas d'animation de marche) | Chaos spear, chaos control (téléportation), vitesse |
| **Luna** | Blaze | Staff | `Luna_Blaze.png` | Feu (tornade de feu, dash enflammé) |
| **Erzo** | Knuckles | Membre, **ancien staff** (force cachée) | `Erzo_Knuckles_SonicAdvance3.png` (utilisée), `Erzo_Knuckles_planche_nettoyee_par_Claude.png`, `Erzo_Knuckles_planche_originale.webp` | **La force** : poings, coups au sol, planer, creuser |
| **Hanane** | Surge | Membre, **ancienne fondatrice** : c'est elle qui a **créé** le serveur et l'a passé à Evan (force cachée) | `Hanane_Surge.png` (fond à enlever) | Électricité |
| **Sasaki** | Tails | Membre | `Sasaki_Tails_SonicAdvance3.png` | Voler avec ses queues, bricoler, intelligent |
| **Darky** | Eggman | Membre | `Darky_Eggman.png` | Machines, génie, râleur |
| **Metallix** | Metallix | Le grand méchant : **un hacker qui veut détruire leurs serveurs** | `Metallix.png` (planche modulaire : seules certaines images sont complètes) | Scan et copie des capacités, propulseurs, lasers |
| PNJ | — | Les autres membres du serveur | (recolorations) | — |

Règles venues de ses retours :
- **Tout le monde se connaît** (dans une ancienne version, Ashura « ne connaissait pas » Ink : il l'a relevé).
- **Personne ne sert à rien** : chaque perso doit avoir un vrai rôle dans l'histoire et dans les combats.
- **Les capacités doivent bien se distinguer** d'un perso à l'autre (pas les mêmes coups pour tous).
- **Raven et Ink sont la même personne** : un seul perso (choisir un nom, Ink de préférence ; dans sa vidéo 0605, « Raven » avait un skin de Metal Sonic, c'est un running gag).
- Le combat final ne doit pas être qu'Evan : **les autres l'aident**.
- Pour les combats Evan/Erzo (combats « type DBZ » mais au sol) : **pas de vol, pas de gros Kamehameha**. Sonic = vitesse, Knuckles = force.

## Les sous-titres de ses vidéos (à reprendre)

Format **« Nom: texte »**, police grasse type Montserrat, **une couleur par perso** avec contour, en haut ou en bas, 1 à 2 lignes centrées, en GROS.
Couleurs relevées dans ses vidéos :

| Perso | Remplissage | Contour |
|---|---|---|
| Evan | `#003ce4` (bleu) | noir |
| Ashura | `#f01818` (rouge) | noir |
| Erzo | `#f01800` (rouge-orange) | noir |
| Hanane | `#00a800` (vert) | noir |
| Luna | lavande ~`#e2b6f0` | `#783054` |
| Darky | `#e41818` (rouge-orange) | `#fcd800` (jaune) |
| Raven / Ink | `#788490` (gris) | `#d8d8d8` |
| Sasaki, Metallix | pas de couleur dans ses vidéos (ils n'y parlent pas) : en choisir une bien distincte | |

La police exacte n'est pas connue : Montserrat Bold/ExtraBold est très proche (licence OFL).

## Les petites voix (dans `references/son/petites_voix/`)

Dans ses vidéos, **quand un perso commence une réplique, on entend un petit bruit de voix du perso**. Il veut **exactement
les mêmes**. Je les ai découpés dans ses deux vidéos (bruit de fond retiré, niveau égalisé) :

| Fichier | Perso | Pris dans | Certitude |
|---|---|---|---|
| `evan_1.wav`, `evan_2.wav` | Evan | 0605 à 7,52 s et 39,13 s | sûr (confirmé par les sous-titres) |
| `erzo_1.wav` | Erzo | 0605 à 5,06 s | sûr |
| `hanane_1.wav` | Hanane | 0605 à 1,86 s | sûr |
| `luna_1.wav` | Luna | 0605 à 28,68 s | sûr |
| `ashura_1.wav` | Ashura | 0605 à 36,36 s | sûr |
| `raven_1.wav` | Raven = Ink | 0605 à 25,78 s | sûr |
| `darky_1.wav` | Darky | 0605 à 46,22 s (= 0603 à 1,3 s) | sûr |
| `darky_0603_1/2/3.wav` | Darky | 0603 à ~1,3 s, ~3,15 s, ~5,05 s (3 répliques) | sûr |
| `ink_1.wav` | Ink (cri d'attaque ?) | 0605 à 21,96 s | **pas sûr** |
| `luna_2.wav`, `darky_4.wav` | ? | 0605 | **pas sûr**, à vérifier à l'oreille |

Sasaki et Metallix ne parlent pas dans ses vidéos : dans l'ancienne version j'avais pris sur internet une voix d'enfant
pour Sasaki et une voix de robot pour Metallix. À refaire avec de vrais sons libres de droits.

## Les running gags de ses vidéos

- Darky : « ON PEUT PAS REGARDER UN BEST OF TRANQUILLE ! », « BORDEL SASAKI !!! », « Sasaki, règle ce problème »
- Erzo : « je ne suis pas assez dans la vidéo ! »
- Evan : « et comment ? Monsieur je sais tout faire. »
- Hanane : « tout ça pour ça »
- Luna : « la vidéo était très bien je trouve »
- Raven : « mais pourquoi je suis Metal Sonic dans la vidéo ? »
- Ashura : « pourquoi t'as mis dans l'intro que j'aimais les latino ? » / Evan : « T'aime pas les kiki brésilien ? »
- Fin de vidéo : carton « merci d'avoir regardé! » sur un fond bleu/vert à vagues, avec un petit Sonic.

## Notes techniques sur les planches (apprises en les utilisant)

- **Tailles différentes selon les planches** : sur les planches Sonic Advance 3, Sonic fait ~33 px de haut et Knuckles ~34 px ;
  Metallix ~54 px ; les planches « custom » (Blaze, Silver, Surge, Eggman) et Sonic Battle (Shadow) n'ont pas la même
  échelle ni le même style. Dans l'ancienne version j'avais mis un facteur ×1,333 sur certaines : le résultat restait
  incohérent à l'écran. Il faut **décider une taille de pixel commune** et s'y tenir (ou assumer des gros plans « gros pixels » comme MunkyBoi).
- **Sens des planches** : Sonic SA3 et Knuckles SA3 regardent surtout vers la **gauche** ; Metallix vers la **droite**.
  Une course dessinée vers la gauche doit être retournée en miroir. Plusieurs erreurs « Sonic à l'envers » venaient de là.
- **Fonds** : la planche Sonic SA3 est une PNG à palette (index transparent + panneaux blanc pur), et le blanc des gants
  est presque blanc (248) : un détourage naïf efface les gants, les yeux et le bout des queues. Garder les pixels
  « blancs » entièrement entourés par le sprite. La planche Knuckles `.webp` est compressée avec un fond blanc : utiliser
  la version nettoyée. Surge a un fond à enlever.
- **Textes et logos** dans les planches (titres, crédits, « Idle », noms d'animations) : à exclure, ce ne sont pas des sprites.
- Il manque des animations sur certaines planches (ex. Ashura n'a pas de marche). Dans l'ancienne version, Ashura se
  téléportait au lieu de marcher et c'est devenu un gag : prévoir ces trous dès l'écriture.
