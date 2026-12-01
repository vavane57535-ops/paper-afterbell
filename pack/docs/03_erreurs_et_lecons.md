# 03 — Toutes les erreurs faites, et ce qu'il faut en retenir

Écrit par le Claude qui a fait les versions précédentes. Rien n'est enjolivé : ce sont les défauts réels, relevés par
l'utilisateur ou retrouvés en revoyant les vidéos. Chaque erreur est suivie de la règle à appliquer dans le remake.

---

## 0. L'historique des versions (pour situer)

| # | Version | Durée | Ce qu'il en a dit / ce qui n'allait pas |
|---|---|---|---|
| 1 | « Sonic vitesse max » | 12 s | « Sonic au début il commence à courir en étant à l'envers ». Pas de son. |
| 2 | Combat Sonic vs Knuckles v1 | 32 s | Course « à l'envers » (mauvais sens), coups qui ne touchent pas, sons fabriqués par moi. |
| 3 | v2 « Le choc » | 44 s | Encore des passages « à l'envers », caméra pas assez fluide, chorégraphie à moitié originale, **vol et gros rayons en trop**. |
| 4 | v3 « Vitesse contre force » | 31 s | Animations en boucle qui **répètent les coups** (effet GIF), énergie qui part **du mauvais côté**, Knuckles qui « charge » avec son animation de **chute**. |
| 5 | v4 « Trois terrains » (pantin, membres découpés) | 41 s | Rejeté : « on ressent pas assez la puissance des coups… on dirait pas un vrai combat ». |
| 6 | v5 « Le vrai combat » (décor 3D, plusieurs plans) | 40 s | Pas de retour. Avec le recul : look GBA plat, persos petits, caméra trop sage. |
| 7 | **Le Grand Raid** | 30 min 09 (2 parties) | « Le scénario je le trouve pas fou, trop basé sur l'humour. » « Les animations, ils ont rien à faire là, c'est un peu bizarre. » Raven et Ink en double. |
| 8 | **Evan & Erzo vs Metallix** | 3 min 32 | **La meilleure** : « celle-là a été un peu bien ». Moteur dédié, calée sur la musique. |
| 9 | « Le Film » joué dans son jeu (17 nov.) | ~1 min | Rejeté : il veut **une vraie vidéo**, pas une animation jouée par un moteur de jeu. |

---

## 1. Les sprites et la logique des animations (son reproche n°1)

**Erreurs**
- **La mauvaise image pour l'action.** Knuckles qui « recharge son poing » avec son animation de chute / de mort. Dans
  Le Grand Raid, il trouve encore que « les animations, ils ont rien à faire là ». La cause : des animations identifiées
  à la va-vite (par des heuristiques et des sous-agents), sans que personne ne vérifie ce que chaque image *montre*.
- **Sonic « à l'envers ».** Deux causes : une image de la boule de spin dash qui ressemble à un Sonic tête en bas, et une
  course dessinée vers la gauche sur la planche, jouée sans miroir.
- **Effet GIF.** Des animations de coups jouées en boucle : le même coup se répète, ça se voit tout de suite. Et des idles
  en boucle avec un mouvement bizarre (« pourquoi Evan bouge son bras bizarre »).
- **Les coups ne se touchent pas** (versions 1-2), puis les **effets partent du mauvais côté** (l'énergie va à gauche alors que la cible est à droite).
- **Échelles incohérentes** entre persos venant de planches différentes (Eggman énorme à côté d'un Tails minuscule, persos
  Sonic Advance agrandis ×1,333, etc.).
- **Découpage raté** : gants blancs effacés sur les planches à fond blanc, textes des planches pris pour des sprites,
  animations mélangées quand plusieurs sont collées sur la même ligne.
- **Animations manquantes** non anticipées (Ashura sans marche → téléportation improvisée).

**Règles pour le remake**
1. Avant d'écrire une seule scène, faire **le catalogue de chaque planche** : chaque animation nommée par ce qu'elle
   montre vraiment (idle, marche, course, coup de poing, chute, KO, mort, victoire, émotion…), avec son sens (gauche/droite),
   l'image d'impact pour les coups, et si la boucle est propre ou non. **Vérifier visuellement chaque animation** (planche
   agrandie ×3-4) : ne jamais se fier à un découpage automatique. Faire relire le catalogue par un second agent.
2. Interdits : une animation de mort/chute/dégât utilisée pour autre chose ; une image ambiguë (boule qui ressemble à un perso à l'envers).
3. **Un perso immobile = une image fixe**, sauf si l'idle boucle parfaitement (et même là, avec parcimonie). Les coups se jouent **une seule fois**.
4. **Le sens est vérifié automatiquement** pour chaque plan : le perso regarde sa cible, les projectiles, traînées,
   éclats et poussières partent dans le bon sens.
5. **Contact au pixel** : à l'image d'impact, le poing/pied recouvre le corps de la cible de quelques pixels (vérifié par script sur les masques alpha).
6. **Une taille de pixel commune** pour tous les persos dans un même plan.
7. Lister les animations manquantes de chaque perso **avant** d'écrire, et écrire autour (hors champ, coupe, image fixe, glissé).

---

## 2. La caméra et la mise en scène

**Erreurs**
- Caméra **pas assez fluide**, qui **ne suit pas bien les coups** (ses mots, plusieurs fois).
- Le Grand Raid est filmé presque tout le temps **de côté, en plan large**, avec 5 à 8 persos **minuscules alignés** face
  caméra pendant les dialogues. Ses propres vidéos font l'inverse : **persos en très gros plan** qui remplissent l'écran.
- Peu de variété d'angles ; la « 3D dans l'environnement » qu'il demandait est restée timide.
- Scènes **teintées en rouge** (attaque de Metallix) ou **presque noires** (toit, suppression des salons) : les persos se
  confondent avec le décor, on ne lit plus rien. Ex. : partie 1 de 6:30 à 9:40, partie 2 à 4:10 et 10:40.
- Persos **coupés par le bord de l'image** ; textes à l'écran **parfois masqués** par les effets de glitch (le compte à
  rebours « SUPPRESSION DU SERVEUR » de la partie 2 disparaît à moitié par moments dans le final).
- Un bug avait centré toutes les notifications au lieu de les mettre en haut à droite (corrigé en cours de route, mais à surveiller).
- Pour le combat v4, je suis parti sur des **membres découpés** parce qu'il l'avait proposé : ça a tué l'impact des coups.
  Quand une idée technique dégrade le résultat, le dire tout de suite.

**Règles pour le remake**
1. Caméra virtuelle continue (position, zoom, rotation, tremblement) avec des **courbes douces**, qui **anticipe** l'action
   (elle s'ouvre avant un saut, se resserre avant un impact), plus des **coupes franches** entre plans. Jamais de mouvement qui donne la nausée.
2. **Varier les valeurs de plan** comme dans les références : plan large ↔ plan à deux ↔ très gros plan (le visage remplit l'écran).
   Les dialogues se filment en **gros plans / champ-contrechamp**, pas en ligne de persos.
3. Profondeur : décors en couches (parallaxe), sols en perspective, flou de profondeur, éléments au premier plan. Sprites toujours en 2D.
4. **Lisibilité d'abord** : contraste perso/décor contrôlé (contour, assombrir ou flouter le fond, lumière de contre-jour),
   jamais de scène longue entièrement rouge ou noire. Zone de sécurité pour tous les textes.
5. Vérifier chaque plan sur planche-contact (une image toutes les 1-2 s) et sur les passages d'action image par image.

---

## 3. Les combats et la chorégraphie

**Erreurs**
- « On ressent pas assez la puissance des coups », « on dirait pas un vrai combat », « faut pas que ça fasse jeu vidéo ».
- Chorégraphies **en partie copiées / pas assez originales**.
- Trop de DBZ au début (vol, rayons géants) alors que Sonic et Knuckles gardent leurs vraies capacités.
- Dans Le Grand Raid, les « combats » sont souvent **des persos debout + un effet qui apparaît** ; les rayons sont des
  aplats orange un peu grossiers ; Metallix reste en vol stationnaire dans un coin pendant de longs moments.

**Règles pour le remake**
1. Chaque gros coup = **anticipation → impact → conséquence** : pause d'anticipation, image d'impact (1-2 images noir/blanc
   ou flash), arrêt sur image de quelques images, tremblement, éclats dans le sens du coup, onde de choc, poussière,
   la cible qui recule/glisse/s'envole, la caméra qui claque sur l'impact puis respire.
2. Rythme des références : **rafales de 0,3 à 0,6 s** d'échanges, puis **0,3 à 0,8 s de pause** (garde, poussière qui retombe).
3. Coups **propres à chaque perso** (voir doc 02) ; pas de vol/kamehameha pour Evan et Erzo ; les pouvoirs spéciaux (feu,
   psychokinésie, chaos, électricité) seulement pour ceux qui les ont.
4. Écrire la chorégraphie comme un **découpage plan par plan** avec une intention (qui domine, pourquoi, retournement), pas une liste de coups.

---

## 4. L'histoire et les dialogues

**Erreurs**
- Le Grand Raid : **« trop basé sur l'humour »**. Puis, pour le jeu, je suis allé trop loin dans l'autre sens : **« trop sérieux »**.
  Ce qu'il veut depuis le début : « un vrai film **semi humour et action**, épique », « **drama, action, humour, tristesse, rage** ».
- **Raven inventé comme perso séparé** alors que Raven = Ink.
- Incohérences de relations (« Ashura qui connaît pas Ink » dans le jeu) ; persos secondaires **qui ne servent à rien**.
- Beaucoup de minutes de **dialogue statique** pour atteindre 30 min (il avait fallu rallonger de ~8 min en fin de production : ça se sent).

**Règles pour le remake**
1. Écrire **toute l'histoire avant la production** : synopsis, puis découpage en scènes avec durées, puis dialogues.
   Faire valider le synopsis par l'utilisateur (court, en 10 lignes) avant de lancer la fabrication.
2. Équilibre : l'humour vient des persos (leurs gags à eux, leur façon de parler, « vulgaire comme sur les vidéos »),
   mais **les enjeux sont réels** (le serveur peut vraiment mourir, quelqu'un peut vraiment tomber) et les moments tristes
   ou de rage ne sont **pas cassés par une blague**.
3. **Chaque perso a un arc ou au moins un moment à lui** et une action décisive dans le final.
4. Les 30 minutes doivent venir de l'histoire (scènes d'action longues, bien filmées), pas de dialogues étirés.

---

## 5. Le son

**Erreurs**
- Au début, **sons fabriqués par moi** : rejetés (« ça fait trop pixel »). Règle permanente : **aucun son synthétisé**.
- Il croyait qu'il existe des **musiques de Sonic libres de droit** : ce n'est pas le cas (elles appartiennent à SEGA,
  même celles marquées « no copyright » sur YouTube). J'ai pris des musiques libres « dans la même énergie » : à lui dire
  clairement et à lui proposer ses propres musiques (il en a fourni : voir `references/son/`).
- Petits pics de saturation après la compression AAC (le limiteur à -1,5 dBFS ne suffisait pas).

**Règles pour le remake**
1. Bruitages : uniquement de **vrais enregistrements libres de droits** (CC0 de préférence : OpenGameArt, BigSoundBank,
   Freesound CC0 ; CC-BY accepté avec crédits). Tenir un fichier de crédits.
2. Petites voix : **celles de ses vidéos** (`references/son/petites_voix/`), au début de chaque réplique.
3. Musique : la sienne quand il en donne (la musique de 3 min 32 d'Evan & Erzo vs Metallix est fournie), sinon libre de droits
   et créditée. **Caler les temps forts de l'action sur la musique** (il l'a demandé : « coordonné avec la musique »).
4. Mixage : musique baissée sous les dialogues, -14 à -16 LUFS intégré, crête réelle sous -1 dBTP **mesurée après l'encodage AAC**.

---

## 6. La technique et la livraison

**Erreurs**
- Le Grand Raid a été fabriqué en **pilotant SpriteRush (mon appli de bureau) par une API** : chaque plan passait par une
  appli faite pour la souris. Itérer était lent, et une partie des réglages vivait dans l'appli.
- Rendu des 30 min d'un coup, à la fin : les défauts se découvrent trop tard.
- Fichier final de **649 Mo** : trop gros pour l'envoi (limite constatée : **400 Mio par fichier** dans l'appli Claude).
  Il a fallu réencoder puis couper en 2 parties.
- Mixage par lot **tué par manque de mémoire** ; deux instances de rendu en parallèle qui se marchaient dessus.
- Générique superposé au carton de fin ; texte du générique minuscule.
- **Tout le projet a été perdu** quand l'environnement de travail a été remplacé (code, catalogues de sprites, décors,
  bruitages téléchargés). Ce dossier contient ce qui a pu être reconstitué.

**Règles pour le remake**
1. Un **moteur de rendu dédié, piloté par du code** (comme celui d'Evan & Erzo vs Metallix) : chaque image est une fonction
   du numéro d'image, rendu par morceaux en parallèle, assemblage ffmpeg sans réencodage.
2. **Montrer tôt** : une scène d'essai de 30-60 s au style final avant de tout produire, puis livrer acte par acte.
3. Garder le projet dans un dépôt (git) et **livrer aussi les sources** avec la vidéo.
4. Livraison : 1080p, H.264, découpé en parties **< 380 Mio** aux changements de scène, plus une version légère pour téléphone.
5. Générique lisible, sur son propre fond, après le carton de fin.

---

## 7. Ce qui a marché (à garder)

- Les **sous-titres dans son style** (« Nom: texte », couleurs par perso, gros et contourés).
- Les **petites voix de ses vidéos** au début des répliques.
- Les **vrais bruitages libres de droits** avec un fichier de crédits.
- L'**interface Discord** comme langage visuel : notifications (« X a été expulsé », « banni », transfert de propriété),
  compteur de membres, commandes (`/ban Metallix` → « PERMISSION REFUSÉE »), compte à rebours de suppression du serveur.
- Le **scan rouge de Metallix** (« MENACE : NÉGLIGEABLE », « [DONNÉES COPIÉES] ») inspiré de MunkyBoi.
- Les idées d'histoire qui collent au lore : Sasaki qui clique sur un faux lien « nitro gratuit », Erzo et Hanane impossibles
  à scanner parce qu'ils n'ont plus de rôle, Hanane qui récupère la propriété du serveur et la rend à Evan, le flashback de la
  création du serveur, la corbeille où l'on récupère les bannis.
- Les **images d'impact** noir et blanc, les flashs, les arrêts sur image.
- **Evan & Erzo vs Metallix** dans son ensemble : moteur dédié, décors peints avec flou de profondeur, caméra toujours en
  mouvement, très gros plans, calage précis sur la musique, scène d'arrivée de Metallix (fumée → silhouette → yeux rouges
  → vue rouge du scanner → souffle des propulseurs). **C'est le niveau de départ du remake, pas le plafond.**
