# 06 — Méthode conseillée pour le remake

Ce qui suit vient de ce qui a marché (Evan & Erzo vs Metallix) et de ce qui a échoué (le reste). Tu peux faire autrement
si tu as mieux, mais garde les principes.

---

## Étape 0 — Préparer les persos (le plus important, ne pas bâcler)

1. **Découper chaque planche** de `references/sprites/` : détourage qui garde les blancs entourés (gants, yeux), exclusion des
   textes/logos/crédits, regroupement en animations. Le code de découpage de SpriteRush est dans
   `outils/spriterush_1.5_source/app/js/slicer.js` (fond, composantes, regroupement par lignes, protection des blancs) : réutilisable.
2. **Faire le catalogue** de chaque perso (`catalogue/<perso>.json`) :
   ```json
   {"perso": "Erzo", "planche": "Erzo_Knuckles_SonicAdvance3.png", "regarde": "G",
    "animations": [
      {"nom": "idle", "images": [[x,y,w,h], ...], "boucle": "propre|cassée|non", "regarde": "G",
       "description": "debout, respire"},
      {"nom": "coup_de_poing", "images": [...], "impact": 2, "description": "direct du droit, bras tendu à l'image 2"}
    ],
    "manque": ["marche_vers_camera", "..."],
    "meilleure_pose_dialogue": [x,y,w,h]}
   ```
   Vocabulaire conseillé : idle, parle, marche, court, sprint, dérape, saute, tombe, atterrit, boule, spin_dash, garde,
   bloque, coup_de_poing, coup_de_pied, uppercut, combo, chope, projeté, touché, à_terre, se_relève, **mort (seulement pour
   la mort)**, sonné, charge, forme_super, coups spéciaux par leur nom, et toutes les **poses d'émotion** (bras croisés,
   pouce levé, rire, colère, surprise, peur, tristesse, réflexion, haussement d'épaules, facepalm) : ~60 % du film est du dialogue.
3. **Vérifier visuellement** chaque animation (planches agrandies ×3-4, une ligne par animation, numéros d'images).
   Faire relire par un second agent avec la consigne : « cette image montre-t-elle vraiment ce que dit son nom ? ».
4. Choisir **une taille de pixel commune** (échelle entière, rendu au plus proche voisin, jamais flou) et noter l'échelle de chaque planche.

## Étape 1 — Écrire l'histoire

1. Synopsis d'une page → **le faire valider par l'utilisateur** (10 lignes max, en français simple).
2. Découpage : ~15-25 scènes avec durée, lieu, persos, but de la scène, musique, moment fort.
3. Dialogues dans son style (doc 02 et 04), répliques courtes, chaque perso utile.
4. Vérifier : drama + action + humour + tristesse + rage ; enjeux réels ; tout le monde se connaît ; chacun a son moment ;
   final collectif ; ~30 min **sans remplissage**.

## Étape 2 — Le moteur de rendu

Point de départ conseillé : `anciennes_versions/evan_erzo_vs_metallix/code_reconstitue/engine/` (moteur de la meilleure version).
Principes :
- 1920×1080, 30 i/s (les références sont en 30 i/s). Chaque image = **fonction pure du numéro d'image** (accès direct, rendu parallèle par morceaux).
- Pistes par perso : position, échelle, sens, animation + image, effets attachés ; pistes d'effets à graine fixe ; **caméra**
  (x, y, zoom, rotation, tremblement) avec courbes d'accélération.
- Décors en couches (parallaxe), sol en perspective, flou de profondeur, premier plan flou ; variantes de lumière par scène
  (jour, coucher de soleil, nuit, alerte) **en gardant le contraste des persos**.
- Rendu des sprites au plus proche voisin, contour ou lumière de contre-jour quand le fond est chargé.
- Effets à prévoir (voir doc 04) : flash d'impact derrière les persos, éclats directionnels, arcs de mouvement colorés par
  perso, arrêt sur image, tremblement, images d'impact noir/blanc, ondes de choc, poussière pixel art, fissures, cratères,
  lignes de vitesse (radiales, horizontales, diagonales), flou directionnel, auras (couleur par perso), éclairs, explosions,
  rayons, écran partagé, reflet dans l'œil, vue rouge du scanner de Metallix, interface Discord (notifications, rôles,
  commandes, compteur de membres, compte à rebours), neige de télé, filtre vieux film pour les flashbacks.
- Sous-titres dans son style (doc 02), toujours dans la zone de sécurité, jamais rognés.
- Sortie : un MP4 par morceau (même codec, même réglage), assemblage `ffmpeg -f concat -c copy`, son ajouté avec `-c:v copy`.

## Étape 3 — La chorégraphie (avec des garde-fous automatiques)

Écrire chaque scène comme un **découpage plan par plan** (valeur de plan, mouvement de caméra, action, son). Garde-fous à coder :
- **Contact** : à l'image d'impact, recouvrement du masque de l'attaquant et de la cible de quelques pixels.
- **Sens** : l'attaquant regarde sa cible ; projectiles/éclats/traînées dans le bon sens.
- **Boucles** : pas plus de N répétitions visibles d'une animation de coup ; idle en boucle seulement si `boucle: propre`.
- **Continuité** : pas de téléportation involontaire (saut de position entre deux images), pas de perso qui sort du cadre sans raison.
- **Lisibilité** : contraste perso/décor minimum, pas plus de quelques secondes de quasi-noir, textes dans la zone de sécurité.
- **Échelle** : même taille de pixel pour tous les persos d'un plan.

## Étape 4 — Le son

- Bruitages : vrais enregistrements **CC0** (OpenGameArt, BigSoundBank, Freesound filtré CC0) ou CC-BY crédité. **Rien de synthétisé.**
  Tenir `CREDITS-SONS.txt` à jour (modèle : `anciennes_versions/evan_erzo_vs_metallix/CREDITS-SONS.txt`).
- Petites voix : `references/son/petites_voix/` au début de chaque réplique (choisir le bon fichier par perso, varier).
- Musique : la sienne si possible (fournie : la musique de 3 min 32 ; deux autres morceaux dans `references/son/musiques_donnees/`,
  à n'utiliser que s'il est d'accord ; jamais les musiques de son jeu Paper Afterbell). Sinon libre de droits, créditée.
  Il n'existe pas de musiques Sonic officielles libres de droit : le lui dire si besoin.
- Mesurer la musique (tempo, temps forts) et **caler les impacts et les coupes sur les temps forts**.
- Mixage : baisser la musique sous les voix, -14 à -16 LUFS, crête réelle < -1 dBTP **après** l'encodage AAC (`outils/verif_son.sh`).

## Étape 5 — Vérifier comme un spectateur exigeant

- Après chaque scène : planche-contact toutes les 1-2 s (`outils/planche_contact.py`) + rafales d'images consécutives sur
  chaque coup (`outils/rafale.sh`). Regarder vraiment chaque image : pose logique ? sens ? contact ? lisible ? beau ?
- Passer la checklist du doc 07. Faire relire par un agent séparé qui n'a pas fabriqué la scène.
- Écouter (ou au moins vérifier le spectrogramme et les niveaux) : pas de son « pixel », pas de saturation, voix au bon moment.

## Étape 6 — Montrer tôt, livrer proprement

1. **Scène d'essai** (30-60 s, style final, avec son) à envoyer à l'utilisateur avant de produire le reste.
2. Puis acte par acte. Chaque livraison : 1080p H.264 (CRF ~18-20, `-tune animation`), AAC 192-256 k, `+faststart`.
3. Fichiers **< 380 Mio** (limite d'envoi constatée ~400 Mio) : couper aux changements de scène avec `outils/decoupe_livraison.sh`.
4. Livrer aussi les **sources** du projet (code, catalogues, décors, crédits) pour pouvoir retoucher plus tard.

---

## Outils fournis dans `outils/`

| Outil | Usage |
|---|---|
| `planche_contact.py <video> <sortie.jpg> <t0> <t1> <pas> [colonnes] [largeur]` | Une image tous les `pas` secondes, avec minutage |
| `rafale.sh <video> <t> <n> <sortie.jpg> [colonnes]` | `n` images consécutives à partir de `t` (vérifier un coup) |
| `rythme_coupes.py <video> [seuil]` | Coupes + flashs par minute, longueur des plans |
| `verif_son.sh <fichier>` | Volume intégré et crête réelle |
| `images_cles_ffprobe.sh <video> <t0> <t1>` | Images clés (pour couper sans réencoder) |
| `decoupe_livraison.sh <film.mp4> <max_Mio> <t1> <t2>…` | Découpe en parties sans réencodage |
| `outils/spriterush_1.5_source/` | Source de SpriteRush (appli Electron) : découpeur de planches, rendu, effets, export vidéo |

Dépendances utiles : ffmpeg, Python 3 (numpy, opencv-python, Pillow, scipy), polices Montserrat (OFL).
