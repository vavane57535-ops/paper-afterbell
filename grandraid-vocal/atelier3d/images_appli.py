"""Images d'un perso pour l'appli : images_appli.py CLE DOSSIER LARGEUR HAUTEUR ECH part/parts
Pour chaque image de chaque mouvement : SCENE_I.png (bouche fermée, yeux ouverts), puis seulement le morceau qui change
pour chaque bouche (SCENE_I_b1..b4_X_Y.png) et chaque clignement (SCENE_I_y1..y2_X_Y.png). X, Y = coin haut gauche du morceau."""
import sys, os, glob, cv2, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
cle, dos, l, h, ech, part = sys.argv[1:7]; l, h = int(l), int(h); a, b = map(int, part.split('/')); os.makedirs(dos, exist_ok=True)
if cle == 'evan': import joue3d; pl = joue3d.Plateau(cle, l, h, int(ech)); pts = lambda *q: pl.j.image(*q)[0]
else: import joue_os; pl = joue_os.Plateau(cle, l, h, int(ech)); pts = lambda *q: pl.j.image(*q)[0]
import bpy; sc = pl.st.sc; r = sc.render; cam = sc.camera; bpy.context.view_layer.update(); M = np.array(cam.matrix_world.inverted()); f = cam.data.lens / cam.data.sensor_width * max(l, h); FIXE = ('crie', 'crie_debut', 'souffle', 'souffle_debut')
def ecran(W): q = W @ M[:3, :3].T + M[:3, 3]; return np.stack([l / 2 + q[:, 0] / -q[:, 2] * f, h / 2 - q[:, 1] / -q[:, 2] * f], 1)
L = [(n, i) for n, R in pl.j.S.items() if not n.startswith('souffle') for i in range(len(R['pen']))]; seul = os.environ.get('SEUL'); L = [x for x in L if not seul or x[0] in seul.split(',')]
for n, i in L[a::b]:
    fin = f'{dos}/{n}_{i:03}.ok5'; corps = f'{dos}/{n}_{i:03}.ok'            # .ok : le corps est fait ; .ok5 : les cinq bouches aussi
    if os.path.exists(fin): continue
    if not os.path.exists(corps) or n in ('crie_debut', 'crie_fin'): r.use_border = False; pl.rend(n, i, 0, 0, f'{dos}/{n}_{i:03}.png'); open(corps, 'w').close()
    for v in glob.glob(f'{dos}/{n}_{i:03}_[by][0-9]_*.png'): os.remove(v)
    if n not in FIXE:
        # une bouche et un clignement dans le même calcul, séparés ensuite au pixel (chaque pixel va au point changé le plus proche)
        W0 = pts(n, i, 0, 0); base = cv2.imread(f'{dos}/{n}_{i:03}.png', -1)
        for c, d, y, bo in (('b1', 'y1', 1, 1), ('b2', 'y2', 2, 2), ('b3', None, 0, 3), ('b4', None, 0, 4)):
            E = {}
            for q, arg in ((c, (0, bo)), (d, (y, 0))):
                if q is None: continue
                W = pts(n, i, *arg); m = np.abs(W - W0).max(1) > .002
                if m.any(): E[q] = np.vstack([ecran(W[m]), ecran(W0[m])])
            if not E: continue
            q = np.vstack(list(E.values())); g = 6; x0, y0 = np.maximum(np.floor(q.min(0)) - g, 0).astype(int); x1, y1 = np.minimum(np.ceil(q.max(0)) + g, (l, h)).astype(int)
            r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 + .3) / l, (x1 + .3) / l, (h - y1 + .3) / h, (h - y0 + .3) / h; tmp = f'{dos}/tmp_{a}.png'; pl.rend(n, i, y, bo, tmp); im = cv2.imread(tmp, -1); x1, y1 = x0 + im.shape[1], y0 + im.shape[0]; D = {}
            for k, v in E.items(): v = np.round(v - (x0, y0)).astype(int); z = np.full(im.shape[:2], 255, np.uint8); z[np.clip(v[:, 1], 0, z.shape[0] - 1), np.clip(v[:, 0], 0, z.shape[1] - 1)] = 0; D[k] = cv2.distanceTransform(z, cv2.DIST_L2, 5)
            for k in E:
                v = D[k] <= np.minimum.reduce([D[o] + (.01 if o > k else 0) for o in E]); o = np.where(v[..., None], im, base[y0:y1, x0:x1]); p0 = np.maximum(np.floor(E[k].min(0)) - g - (x0, y0), 0).astype(int); p1 = np.ceil(E[k].max(0)).astype(int) + g - (x0, y0); o = o[p0[1]:p1[1], p0[0]:p1[0]]
                if min(o.shape[:2]) >= 4: cv2.imwrite(f'{dos}/{n}_{i:03}_{k}_{x0 + p0[0]}_{y0 + p0[1]}.png', o)
    open(fin, 'w').close()
