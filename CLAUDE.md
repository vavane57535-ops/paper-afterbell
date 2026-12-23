# Remake du « Grand Raid » — projet de film en sprites (dépôt de travail)

Ce dépôt sert à fabriquer le remake du film **« Le Grand Raid »** (~30 min, sprites 2D, vraie vidéo MP4).
Le brief complet de l'utilisateur est dans `pack/CLAUDE.md` et ses exigences mot pour mot dans
`pack/docs/01_demandes_mot_pour_mot.md` (c'est ce fichier qui fait foi). Les autres docs : `pack/docs/02…09`.

L'utilisateur parle **français** : tout ce qui est à l'écran, les dialogues et les messages sont en français.

## Règles non négociables (résumé — détail dans pack/docs/03 et 07)
- Persos = les photos de profil Discord des membres du serveur. **Noms du serveur à l'écran uniquement** :
  Evan (Sonic), Ink (Silver ; Raven = Ink, même personne), Ashura (Shadow), Luna (Blaze), Erzo (Knuckles),
  Hanane (Surge), Sasaki (Tails), Darky (Eggman), Metallix (le hacker). Jamais les noms des persos d'origine.
- Hiérarchie Discord = force : propriétaire (Evan) > fondateur (Ink) > staff (Ashura, Luna) > membres
  (Erzo ancien staff, Hanane ancienne fondatrice/créatrice — force cachée ; Sasaki, Darky).
- **La bonne animation au bon moment** (jamais une chute/mort pour autre chose), jamais de perso à l'envers,
  perso immobile = image fixe, coups joués une seule fois (pas d'effet GIF).
- Les coups touchent vraiment (contact au pixel) ; effets dans le bon sens ; chacun ses capacités
  (homing attack = Evan seulement ; Erzo = force ; pas de vol ni de kamehameha pour Evan et Erzo).
- Caméra de cinéma fluide, gros plans pour les dialogues, profondeur dans le décor, lisibilité (pas de longues
  scènes toutes rouges/noires), textes jamais rognés.
- Son : **aucun son synthétisé par nous** ; uniquement de vrais enregistrements libres de droits crédités
  (OpenGameArt, BigSoundBank, Soundimage…) ; petites voix de ses vidéos au début de chaque réplique.
- Sous-titres « Nom: texte », gros, une couleur par perso, contour (couleurs dans pack/docs/02).
- Rien de Paper Afterbell (pas de Simon), même si le dépôt s'appelle paper-afterbell.

## Organisation du dépôt
```
pack/                 le pack de l'utilisateur (docs, sprites, voix, musiques, anciennes versions, outils)
                      (les .mp4 sont ignorés par git mais présents en local : pack/references/videos/…)
tools/slice_sheet.py  découpe une planche -> assets/sprites/<clé>/{sheet_rgba.png, boxes.json, contact_pNN.png}
tools/render_catalog.py  catalogue -> planches de relecture (analysis/catalogue_review/)
assets/sprites/<clé>/ planches découpées (clés : evan, erzo, ashura, luna, ink, hanane, sasaki, darky, metallix)
catalogue/<clé>.json  catalogue vérifié des animations de chaque perso (format ci-dessous)
assets/sfx/           bruitages (sous-dossiers par catégorie, chacun avec catalog.json) ; assets/sfx/CREDITS-SONS.txt
assets/music/         musiques (+ cartes des temps forts)
assets/fonts/         polices (Montserrat, OFL)
analysis/             analyses des références (textes + images clés)
story/                synopsis, découpage, dialogues
engine/               moteur de rendu (Python + numpy + OpenCV, chaque image = fonction du numéro d'image)
scenes/               une scène par fichier
scenes3/              film 3 ; scenes3/s29_combat.py + s29c/{base,ab,c,d,e,f,gh}.py = combat Erzo contre Tango (un décorateur = un plan)
engine/compo*.py      film 3 : combats composés plan par plan (compo = dessin, compo_plans = recettes, compo_film = montage calé sur les temps, son, rendu)
                      `python3 -I scenes3/s29_combat.py liste | planche DEBUT FIN PAS SORTIE | png DOSSIER F1 F2… | rendu HAUTEUR`
assets/decors3/       décors peints du film 3 (tools/peint_decors3.py)
assets/sprites/tangoc/ coups de Tango redessinés avec son look final (mêmes ids que tango0)
assets/sprites/{erzon,tangon}/ poses dessinées pour ce combat (Erzo regarde à gauche, Tango à droite) ; planches FABRIQUÉES : ne pas les retoucher
tools/atelier.py + tools/atelier_poses/  la source de ces poses, au pixel (lire atelier_poses/LISEZMOI.md) ;
                      `python3 -I tools/atelier.py controle | montre F.jpg NOM… | assemble`
out/                  rendus (ignoré par git)
```
Python : lancer avec `python3 -I` les scripts qui lisent des fichiers du pack. Dépendances installées :
numpy, scipy, opencv-python-headless, Pillow, librosa, soundfile, pyloudnorm, fonttools ; ffmpeg.

## Format d'un catalogue (`catalogue/<clé>.json`)
```json
{
  "perso": "Evan", "key": "evan", "planche": "pack/references/sprites/Evan_Sonic_SonicAdvance3.png",
  "dossier_sprites": "assets/sprites/evan",
  "regarde_par_defaut": "G",
  "hauteur_debout_px": 33,
  "style": "Sonic Advance 3 (GBA), contour noir",
  "animations": [
    {"nom": "idle", "categorie": "idle", "images": ["r0_0", "r0_1"], "regarde": "G",
     "boucle": "propre|cassee|non", "impact": null, "ancre": "pieds|centre", "fps_conseille": 8,
     "description": "ce que les images montrent vraiment",
     "usage": "quand l'utiliser", "interdit": "ne pas l'utiliser pour …"}
  ],
  "poses_fixes": [{"nom": "bras_croises", "image": "r12_3", "regarde": "G", "ancre": "pieds",
                   "description": "…", "usage": "dialogue : agacé, sûr de lui"}],
  "effets": [{"nom": "boule_spin_dash", "images": ["…"], "description": "…"}],
  "a_eviter": [{"image": "r5_3", "raison": "boule qui ressemble à un perso tête en bas"}],
  "manque": ["marche", "…"],
  "meilleure_pose_dialogue": "r0_0",
  "notes": "…"
}
```
- `images` = ids de `assets/sprites/<clé>/boxes.json` (`r<ligne>_<k>`), dans l'ordre de lecture.
- `regarde` = vers où le perso regarde **sur la planche** (G = gauche, D = droite). Le moteur retourne en miroir si besoin.
- `impact` = index (dans `images`) de l'image où le coup touche, pour les attaques.
- Catégories : idle, parole, deplacement, saut, attaque, defense, degat, ko, mort, emotion, special, transition, effet.
- Vocabulaire conseillé : idle, marche, court, sprint, derape, saute, tombe, atterrit, boule, spin_dash, garde,
  bloque, coup_de_poing, coup_de_pied, uppercut, combo, chope, projete, touche, a_terre, se_releve, mort, sonne,
  charge, forme_super, coups spéciaux par leur nom, poses d'émotion (bras_croises, pouce_leve, rire, colere,
  surprise, peur, tristesse, reflexion, haussement_epaules, facepalm, pointe_du_doigt…). ~60 % du film est du dialogue :
  les poses d'émotion sont aussi importantes que les coups.
