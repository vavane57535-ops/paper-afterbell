# Persos en 3D

Le modèle fourni par l'utilisateur est dans `modeles/<cle>/<cle>.fbx`. Les images sont calculées **à l'avance** (Blender, paquet Python `bpy`), l'appli ne fait que les afficher.

1. `python3 atelier3d/ouvre.py evan` : lit le FBX, écrit `evan.npz` (points, triangles, UV, 30 formes de bouche, os) et les textures.
2. `corps3d.py` : squelette refait (le fichier d'origine a des os mais aucun lien avec la peau) ; les mains mélangent les deux poses d'origine, doigt par doigt.
3. `joue3d.py` : gestes (ressorts de `atelier/anim.py`), paupières, regard, bouches, souffle, cri.
   `python3 joue3d.py evan rendu LISTE DOSSIER L H ECH part/parts` (LISTE = lignes « scene image yeux bouche », variable `FILS` = fils par processus).
4. `target/release/examples/apercu assets/persos/evan.grv SON.wav liste` : la suite d'images que le vrai détecteur de voix demande.
5. `demo3d.py LISTE DOSSIER SON.wav sortie.mp4` : vidéo d'essai.
