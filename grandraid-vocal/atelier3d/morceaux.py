"""Calcule les images d'un perso et, pour chacune, seulement les petits morceaux qui changent (bouches b1..b4, clignements y1..y2)."""
import os, glob, cv2, numpy as np
def calcule(pl, l, h, L, dos, a, points, ecran, fixes):
    """L = [(scène, image)] ; points(n, i, yeux, bouche) = tous les points du perso ; ecran(points) = où ils tombent ; fixes = scènes sans bouches ni clignements."""
    r = pl.st.sc.render
    for n, i in L:
        b = f'{dos}/{n}_{i:03}'
        if os.path.exists(b + '.ok5'): continue
        if not os.path.exists(b + '.ok'): r.use_border = False; pl.rend(n, i, 0, 0, b + '.png'); open(b + '.ok', 'w').close()
        for v in glob.glob(f'{b}_[by][0-9]_*.png'): os.remove(v)
        if n not in fixes:
            # une bouche et un clignement dans le même calcul, séparés ensuite au pixel (chaque pixel va au point changé le plus proche)
            W0 = points(n, i, 0, 0); base = cv2.imread(b + '.png', -1)
            for c, d, y, bo in (('b1', 'y1', 1, 1), ('b2', 'y2', 2, 2), ('b3', None, 0, 3), ('b4', None, 0, 4)):
                E = {}
                for q, arg in ((c, (0, bo)), (d, (y, 0))):
                    if q is None: continue
                    W = points(n, i, *arg); m = np.abs(W - W0).max(1) > .002
                    if m.any(): E[q] = np.vstack([ecran(W[m]), ecran(W0[m])])
                if not E: continue
                q = np.vstack(list(E.values())); g = 6; x0, y0 = np.maximum(np.floor(q.min(0)) - g, 0).astype(int); x1, y1 = np.minimum(np.ceil(q.max(0)) + g, (l, h)).astype(int)
                r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (x0 + .3) / l, (x1 + .3) / l, (h - y1 + .3) / h, (h - y0 + .3) / h; tmp = f'{dos}/tmp_{a}.png'; pl.rend(n, i, y, bo, tmp); im = cv2.imread(tmp, -1); x1, y1 = x0 + im.shape[1], y0 + im.shape[0]; D = {}
                for k, v in E.items(): v = np.round(v - (x0, y0)).astype(int); z = np.full(im.shape[:2], 255, np.uint8); z[np.clip(v[:, 1], 0, z.shape[0] - 1), np.clip(v[:, 0], 0, z.shape[1] - 1)] = 0; D[k] = cv2.distanceTransform(z, cv2.DIST_L2, 5)
                for k in E:
                    v = D[k] <= np.minimum.reduce([D[o] + (.01 if o > k else 0) for o in E]); o = np.where(v[..., None], im, base[y0:y1, x0:x1]); p0 = np.maximum(np.floor(E[k].min(0)) - g - (x0, y0), 0).astype(int); p1 = np.ceil(E[k].max(0)).astype(int) + g - (x0, y0); o = o[p0[1]:p1[1], p0[0]:p1[0]]
                    if min(o.shape[:2]) >= 4: cv2.imwrite(f'{b}_{k}_{x0 + p0[0]}_{y0 + p0[1]}.png', o)
        open(b + '.ok5', 'w').close()
