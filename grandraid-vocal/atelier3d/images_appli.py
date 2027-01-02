"""Images d'un perso pour l'appli : images_appli.py CLE DOSSIER LARGEUR HAUTEUR ECH part/parts
Pour chaque image de chaque mouvement : SCENE_I.png (bouche fermée, yeux ouverts), puis seulement le morceau qui change
pour chaque bouche (SCENE_I_b1..b3_X_Y.png) et chaque clignement (SCENE_I_y1..y2_X_Y.png). X, Y = coin haut gauche du morceau."""
import sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
cle, dos, l, h, ech, part = sys.argv[1:7]; l, h = int(l), int(h); a, b = map(int, part.split('/')); os.makedirs(dos, exist_ok=True)
if cle == 'evan': import joue3d; pl = joue3d.Plateau(cle, l, h, int(ech)); pts = lambda *q: pl.j.image(*q)[0]
else: import joue_os; pl = joue_os.Plateau(cle, l, h, int(ech)); pts = lambda *q: pl.j.image(*q)[0]
import bpy; sc = pl.st.sc; r = sc.render; cam = sc.camera; bpy.context.view_layer.update(); M = np.array(cam.matrix_world.inverted()); f = cam.data.lens / cam.data.sensor_width * max(l, h); FIXE = ('crie', 'crie_debut', 'souffle', 'souffle_debut')
def ecran(W): q = W @ M[:3, :3].T + M[:3, 3]; return np.stack([l / 2 + q[:, 0] / -q[:, 2] * f, h / 2 - q[:, 1] / -q[:, 2] * f], 1)
L = [(n, i) for n, R in pl.j.S.items() if not n.startswith('souffle') for i in range(len(R['pen']))]; seul = os.environ.get('SEUL'); L = [x for x in L if not seul or x[0] in seul.split(',')]
for n, i in L[a::b]:
    fin = f'{dos}/{n}_{i:03}.ok'
    if os.path.exists(fin): continue
    r.use_border = False; pl.rend(n, i, 0, 0, f'{dos}/{n}_{i:03}.png')
    if n not in FIXE:
        W0 = pts(n, i, 0, 0)
        for c, (y, bo) in dict(b1=(0, 1), b2=(0, 2), b3=(0, 3), y1=(1, 0), y2=(2, 0)).items():
            W = pts(n, i, y, bo); m = np.abs(W - W0).max(1) > .002
            if not m.any(): continue
            q = np.vstack([ecran(W[m]), ecran(W0[m])]); g = 6; x0, y0 = np.maximum(np.floor(q.min(0)) - g, 0).astype(int); x1, y1 = np.minimum(np.ceil(q.max(0)) + g, (l, h)).astype(int)
            if x1 - x0 < 4 or y1 - y0 < 4: continue
            r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / l, x1 / l, 1 - y1 / h, 1 - y0 / h; pl.rend(n, i, y, bo, f'{dos}/{n}_{i:03}_{c}_{x0}_{y0}.png')
    open(fin, 'w').close()
