# Persos en 3D

Le modèle fourni par l'utilisateur est dans `modeles/<cle>/<cle>.fbx`. Les images sont calculées **à l'avance** (Blender, paquet Python `bpy`), l'appli ne fait que les afficher.

1. `python3 atelier3d/ouvre.py evan` : lit le FBX, écrit `evan.npz` (points, triangles, UV, 30 formes de bouche, os) et les textures.
2. `corps3d.py` : squelette refait (le fichier d'origine a des os mais aucun lien avec la peau) ; les doigts se plient articulation par articulation (`main`).
3. `anim3d.py` : les mouvements, à 30 images/s. Le bras est donné par deux directions (haut du bras, avant-bras), la main ne s'écarte jamais de plus de 34° de l'avant-bras et la manchette suit le poignet. Chaque partie a son retard et son ressort.
4. `joue3d.py` : bouches (`TERREUR` = le cri), sourcils, regard, souffle, gouttes, studio.
   `python3 joue3d.py evan rendu LISTE DOSSIER L H ECH part/parts` (LISTE = lignes « scene image yeux bouche », variable `FILS` = fils par processus).
   `python3 joue3d.py evan fiche ../modeles/evan/fiche.json` : durées et tables de passage (où entrer dans un mouvement pour que rien ne saute). À refaire après chaque retouche de `anim3d.py`.
5. `python3 croquis.py evan sortie.png COLONNES scene:debut:fin:pas …` : aperçu instantané sans Blender, pour régler un mouvement.
6. `target/release/examples/apercu modeles/evan/fiche.json SON.wav liste3d [graine]` : la suite d'images que le vrai détecteur de voix demande (SON en mono 16 kHz).
7. `python3 demo3d.py LISTE DOSSIER SON.wav sortie.mp4 [hauteur]` : vidéo d'essai.
8. `target/release/examples/cout DOSSIER_IMAGES LISTE FICHE SON.wav HAUTEUR` : ce que coûte un perso pendant le jeu (processeur, mémoire).
