"""Range les images d'un perso dans un seul petit fichier pour l'appli : paquet.py CLE DOSSIER_IMAGES SORTIE.grv
Par mouvement : une vidéo « corps » (couleur au-dessus, transparence en dessous) et une vidéo « visage » (4 bouches + 2 paupières qui suivent la
tête : couleur, transparence, et masque des points qui changent). L'appli lit ça avec src/film.rs."""
import sys, os, json, glob, re, struct, subprocess, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); cle, dos, sortie = sys.argv[1:4]; SORTES = ('b1', 'b2', 'b3', 'b4', 'y1', 'y2'); CRF = os.environ.get('CRF', '19')
INFO = dict(evan=('Evan', '#3f8cff'), ink=('Ink', '#3fe0e0'), luna=('Luna', '#b06bff'), erzo=('Erzo', '#ff4b4b'))
plan = json.load(open(f'{ICI}/../modeles/{cle}/fiche.json')); S = {n: s for n, s in plan['scenes'].items() if not n.startswith('souffle')}
if os.environ.get('SEUL'): S = {n: s for n, s in S.items() if n in os.environ['SEUL'].split(',')}
P = {a: {b: v for b, v in q.items() if not b.startswith('souffle')} for a, q in plan['passages'].items() if a in S}
manque = [f'{n}_{i:03}' for n, s in S.items() for i in range(s['images']) if not os.path.exists(f'{dos}/{n}_{i:03}.ok5')]
if manque:
    if not os.environ.get('PARTIEL'): sys.exit(f'{len(manque)} images manquent : {manque[:5]}')
    trop = {m[:-4] for m in manque}; S = {n: s for n, s in S.items() if n not in trop}; P = {a: {b: v for b, v in q.items() if b in S or b == 'fin'} for a, q in P.items() if a in S}; print('sans', trop)
lis = lambda f: cv2.imread(f, -1)
def remplit(c, a):
    """La couleur déborde sous la transparence : pas de liseré sombre après compression."""
    w = (a.astype(np.float32) / 255)[..., None]; w = np.where(w > .02, w, 0); o = c.astype(np.float32); p, q = o * w, w
    for k in (5, 15, 41):
        b, d = cv2.blur(p, (k, k)), cv2.blur(q, (k, k)).reshape(w.shape); t = (w[..., 0] < .02) & (d[..., 0] > 1e-4) & (q[..., 0] < 1e-4); p, q = p.copy(), q.copy(); p[t] = b[t] / d[t]; q[t] = 1.
    return np.where(w > .02, o, np.where(q > .5, p, 96)).clip(0, 255).astype(np.uint8)
def video(images, l, h):
    f = subprocess.Popen(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{l}x{h}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int', '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'main', '-bf', '0', '-refs', '3', '-g', '600', '-sc_threshold', '0', '-x264-params', 'weightp=0:sliced-threads=0:threads=1', '-crf', CRF, '-f', 'h264', '-'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    from threading import Thread; t = Thread(target=lambda: ([f.stdin.write(i.tobytes()) for i in images], f.stdin.close())); t.start(); o = f.stdout.read(); t.join(); assert f.wait() == 0; return o
def boite(f): a = lis(f)[..., 3] > 6; y, x = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]; return x[0], y[0], x[-1] + 1, y[-1] + 1
toutes = [f'{dos}/{n}_{i:03}.png' for n, s in S.items() for i in range(s['images'])]
with ThreadPoolExecutor(4) as E: B = np.array(list(E.map(boite, toutes)))
X0, Y0 = B[:, :2].min(0) // 2 * 2; X1, Y1 = X0 + (B[:, 2].max() - X0 + 1) // 2 * 2, Y0 + (B[:, 3].max() - Y0 + 1) // 2 * 2; L, H = int(X1 - X0), int(Y1 - Y0)
DEC = []; VIG = {}; RANGE = []
def scene(n):
    N = S[n]['images']; M = {}
    for f in glob.glob(f'{dos}/{n}_[0-9][0-9][0-9]_*.png'):
        m = re.fullmatch(re.escape(n) + r'_(\d+)_([by]\d)_(\d+)_(\d+)\.png', os.path.basename(f))
        if m: M[int(m[1]), m[2]] = (f, int(m[3]) - X0, int(m[4]) - Y0)
    base = [lis(f'{dos}/{n}_{i:03}.png')[Y0:Y1, X0:X1] for i in range(N)]
    r = dict(corps=video((np.vstack([remplit(b[..., :3], b[..., 3]), np.repeat(b[..., 3:], 3, 2)]) for b in base), L, 2 * H))
    if not M: return n, r, None
    im = {k: lis(v[0]) for k, v in M.items()}; G = {}
    for i in range(N):                                                             # certains morceaux ont été calculés un pixel à côté (arrondi du cadre) : on les recale
        for paire in (('b1', 'y1'), ('b2', 'y2'), ('b3',), ('b4',)):
            Q = []; B0 = cv2.copyMakeBorder(base[i], 2, 2, 2, 2, cv2.BORDER_CONSTANT).astype(np.int16)
            for k in paire:
                if (i, k) not in M: continue
                f, x, y = M[i, k]; q = im[i, k].astype(np.int16); ax, ay = max(0, -x), max(0, -y); q = q[ay:, ax:]; x, y = x + ax, y + ay; q = q[:H - y, :L - x]; im[i, k] = q.astype(np.uint8); M[i, k] = f, x, y; Q.append((k, x, y, q, (q != base[i][y:y + q.shape[0], x:x + q.shape[1]]).any(2)))
            if not Q: continue
            e = {(dx, dy): sum(np.minimum(np.abs(q - B0[y + 2 + dy:y + 2 + dy + q.shape[0], x + 2 + dx:x + 2 + dx + q.shape[1]]).max(2), 24)[n].sum() for _, x, y, q, n in Q) for dx in (0, 1, -1) for dy in (0, 1, -1)}; d = min(e, key=e.get)
            if d == (0, 0) or e[d] > .9 * e[0, 0]: continue
            DEC.append((n, i, paire[0], *d))
            for k, x, y, q, c in Q:                                                # seuls les points vraiment recalculés bougent
                x2, y2 = x + min(d[0], 0), y + min(d[1], 0); hh, ww = q.shape[0] + abs(d[1]), q.shape[1] + abs(d[0]); o = B0[y2 + 2:y2 + 2 + hh, x2 + 2:x2 + 2 + ww].copy(); yy, xx = np.nonzero(c); o[yy + max(d[1], 0), xx + max(d[0], 0)] = q[yy, xx]; ox, oy = max(0, -x2), max(0, -y2); o = o[oy:, ox:]; M[i, k] = M[i, k][0], x2 + ox, y2 + oy; im[i, k] = o.clip(0, 255).astype(np.uint8)
    for i in range(N):                                                             # bouche et paupières calculées ensemble : un bout de paupière rangé avec la bouche (ou l'inverse) retourne à sa place
        if (i, 'b3') not in M: continue
        def plein(k):
            _, x, y = M[i, k]; q = im[i, k]; ax, ay = max(0, -x), max(0, -y); q = q[ay:, ax:]; x, y = x + ax, y + ay; q = q[3:H - y - 3, 3:L - x - 3][:-3, :-3]; x += 3; y += 3; c = base[i].copy(); c[y:y + q.shape[0], x:x + q.shape[1]] = q; return c      # sans le bord du morceau, moins net
        ecart = lambda c: np.where(np.maximum(c[..., 3], base[i][..., 3]) > 6, np.abs(c.astype(int) - base[i].astype(int)).max(2), 0)
        seule = cv2.morphologyEx((ecart(plein('b3')) > 8).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); nb, lab, st, _ = cv2.connectedComponentsWithStats(seule, connectivity=8)
        if nb < 2: continue
        bouche = cv2.dilate((st[lab][..., 4] * (lab > 0) >= 25).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0                # b3 est calculée seule : là où elle change quelque chose, c'est la bouche
        pres = cv2.dilate((st[lab][..., 4] * (lab > 0) >= 25).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; zone = np.zeros_like(seule)
        for k in ('y1', 'y2'):
            if (i, k) in M: zone |= cv2.morphologyEx((ecart(plein(k)) > 8).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        zone = cv2.morphologyEx(zone, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0             # les yeux, trous bouchés
        def teinte(cb, cy, p):
            """Points tout près d'une paupière et de sa couleur : c'en est un bout, même au ras du museau."""
            if p.sum() < 25: return p & False
            d, l = cv2.distanceTransformWithLabels((~p).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); c = np.zeros((l.max() + 1, 3)); c[l[p]] = cv2.blur(cy, (3, 3))[p][:, :3]; f = cb[..., :3].astype(float)
            e = np.abs(f - c[l]).max(2); r = (d <= 9) & (e < 95) & (e < .9 * np.abs(f - base[i][..., :3]).max(2)) & (np.abs(f - np.median(cy[p][:, :3], 0)).max(2) < 80)      # la couleur de la peau de la paupière, pas celle des cils
            nb, q = cv2.connectedComponents((r | p).astype(np.uint8), connectivity=8); ok = np.zeros(nb, bool); ok[np.unique(q[cv2.erode(p.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0])] = True; ok[0] = False; return r & ok[q]      # et qui la touche
        for kb, ky in (('b1', 'y1'), ('b2', 'y2')):
            if (i, kb) not in M or (i, ky) not in M: continue
            cb, cy = plein(kb), plein(ky); mb, my_ = ecart(cb) > 8, ecart(cy) > 8; vers = mb & ~my_ & (~pres & zone | teinte(cb, cy, my_))                          # bouts de paupière partis avec la bouche
            oeil = cv2.morphologyEx(my_.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); nb, lab, st, _ = cv2.connectedComponentsWithStats(oeil, connectivity=8); retour = np.zeros_like(mb)
            for j in range(1, nb):                                                 # bouts de bouche partis avec la paupière : îlots entièrement dans la bouche et entourés par elle
                z = lab == j
                if st[j, 4] < .3 * st[1:, 4].max() and bouche[z].all():
                    tour = (cv2.dilate(z.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~z
                    if (ecart(cb)[tour] > 8).mean() > .6: retour |= z
            RANGE.append((n, i, kb, int(vers.sum()), int(retour.sum())))
            o1, o2 = cb.copy(), cy.copy(); o2[vers] = cb[vers]; o1[vers] = base[i][vers]; o1[retour] = cy[retour]; o2[retour] = base[i][retour]
            for k, o in ((kb, o1), (ky, o2)):
                y_, x_ = np.nonzero((o != base[i]).any(2))
                if not len(y_): continue
                x0, y0, x1, y1 = max(0, x_.min() - 6), max(0, y_.min() - 6), min(L, x_.max() + 7), min(H, y_.max() + 7); M[i, k] = M[i, k][0], int(x0), int(y0); im[i, k] = o[y0:y1, x0:x1]
    for g in 'by':                                                                 # une fenêtre de taille fixe par groupe, qui suit la tête
        R = np.full((N, 4), np.nan)
        for (i, k), (_, x, y) in M.items():
            if k[0] == g: q = im[i, k].shape; a = R[i]; R[i] = (np.nanmin([a[0], x]), np.nanmin([a[1], y]), np.nanmax([a[2], x + q[1]]), np.nanmax([a[3], y + q[0]]))
        v = ~np.isnan(R[:, 0]); R = np.stack([np.interp(np.arange(N), np.nonzero(v)[0], R[v, c]) for c in range(4)], 1); w, h = [int((np.ceil((R[:, 2 + c] - R[:, c]).max()) + 1) // 2 * 2) for c in (0, 1)]; w, h = min(w, L), min(h, H)
        pos = np.round((R[:, :2] + R[:, 2:]) / 2 - (w / 2, h / 2)).astype(int); pos = np.clip(pos, 0, (L - w, H - h)); G[g] = (w, h, pos)
    if n == 'repos': VIG.update({k: (*M[0, k][1:], im[0, k]) for k in SORTES})
    hv = max(G['b'][1], G['y'][1]); lv = 4 * G['b'][0] + 2 * G['y'][0]
    def visages():
        for i in range(N):
            o = np.zeros((3 * hv, lv, 3), np.uint8); o[:hv] = 96; x = 0
            for k in SORTES:
                w, h, pos = G[k[0]]; px, py = pos[i]; b = base[i]; c = b.copy()
                if (i, k) in M: _, mx, my = M[i, k]; q = im[i, k]; ax, ay = max(0, -mx), max(0, -my); q = q[ay:, ax:]; mx, my = mx + ax, my + ay; q = q[:H - my, :L - mx]; c[my:my + q.shape[0], mx:mx + q.shape[1]] = q
                d = np.abs(c.astype(int) - b.astype(int)).max(2); d = np.where(np.maximum(c[..., 3], b[..., 3]) > 6, d, 0); m = cv2.morphologyEx((d > 8).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
                if (i, k) in M: z = np.zeros_like(m); z[my + 3:my + q.shape[0] - 3, mx + 3:mx + q.shape[1] - 3] = 1; m *= z       # le bord du morceau calculé est moins net
                nb, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); m = np.where(np.r_[0, st[1:, 4] >= 25][lab], 1, 0).astype(np.uint8)          # grains isolés
                m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((3, 3), np.uint8)) * 255
                c, m = c[py:py + h, px:px + w], m[py:py + h, px:px + w]; o[:h, x:x + w] = remplit(c[..., :3], c[..., 3]); o[hv:hv + h, x:x + w] = c[..., 3:]; o[2 * hv:2 * hv + h, x:x + w] = m[..., None]; x += w
            yield o
    r['visage'] = video(visages(), lv, 3 * hv); return n, r, dict(h=hv, b=[*G['b'][:2]], y=[*G['y'][:2]], ou=[[int(v) for v in (*p, *q)] for p, q in zip(G['b'][2], G['y'][2])])
noms = sorted(S, key=lambda n: (n != 'repos', n)); data = b''; idx = {}; t = {}
with ThreadPoolExecutor(3) as E:
    for n, r, v in E.map(scene, noms):
        q = dict(images=S[n]['images'], boucle=S[n]['boucle'])
        for k, o in r.items(): q[k] = [len(data), len(o)]; data += o; t[k] = t.get(k, 0) + len(o)
        if v: q['fenetre'] = v
        idx[n] = q
b0 = lis(f'{dos}/repos_000.png')[Y0:Y1, X0:X1, 3] > 200; nb, lab, st, _ = cv2.connectedComponentsWithStats(b0.astype(np.uint8)); k = 1 + st[1:, 4].argmax(); c = [int(st[k, 0]), int(st[k, 1]), int(st[k, 0] + st[k, 2]), int(st[k, 1] + st[k, 3])]     # le corps = le plus gros morceau (sans les objets qui flottent)
yx = [f for f in glob.glob(f'{dos}/repos_*_y2_*.png')]; ex = np.median([[int(v) for v in f[:-4].split('_')[-2:]] + [*lis(f).shape[1::-1]] for f in yx], 0); cx, cy = ex[0] + ex[2] / 2 - X0, ex[1] + ex[3] / 2 - Y0; hc = c[3] - c[1]
carre = lambda x0, y0, x1, y1: [int(max(0, x0)), int(max(0, y0)), int(min(L, x1)), int(min(H, y1))]
tete = carre(cx - .36 * hc, c[1] - .03 * hc, cx + .36 * hc, cy + .27 * hc); buste = carre(cx - .46 * hc, c[1] - .03 * hc, cx + .46 * hc, cy + .46 * hc)
fiche = dict(cle=cle, nom=INFO[cle][0], couleur=INFO[cle][1], l=L, h=H, corps=c, tete=tete, buste=buste, ips=plan['ips'], gestes=plan['gestes'], scenes=idx, passages=P); j = json.dumps(fiche, ensure_ascii=False, separators=(',', ':')).encode()
import zlib; z = zlib.compress(j, 9); open(sortie, 'wb').write(b'GRV4' + struct.pack('<III', len(z), len(j), zlib.crc32(data)) + z + data)
print(len(RANGE), 'visages triés, points de paupière rendus :', sum(r[3] for r in RANGE), ', points de bouche rendus :', sum(r[4] for r in RANGE)); print(len(DEC), 'morceaux recalés', {k: [d[3:] for d in DEC].count(k) for k in {d[3:] for d in DEC}}); print(cle, f'{L}×{H}', 'corps', c, 'tête', tete, 'buste', buste, {k: f'{v / 1e6:.2f} Mo' for k, v in t.items()}, f'total {os.path.getsize(sortie) / 1e6:.2f} Mo, {len(toutes)} images')
# vignettes pour la page des réglages
d = os.path.splitext(sortie)[0]; os.makedirs(d, exist_ok=True); x0, y0, x1, y1 = [v + o for v, o in zip(tete, (X0, Y0, X0, Y0))]
def colle(k): b = lis(f'{dos}/repos_000.png'); x, y, q = VIG[k]; x, y = x + X0, y + Y0; b[y:y + q.shape[0], x:x + q.shape[1]] = q; return b
V = dict(repos=lis(f'{dos}/repos_000.png'), petite=colle('b2'), grande=colle('b3'), rond=colle('b4'), clin=colle('y2')); 
if 'crie' in S: V['cri'] = lis(f'{dos}/crie_004.png')
for k, v in V.items():
    q = v[y0:y1, x0:x1].astype(np.float32); q[..., :3] *= q[..., 3:] / 255; e = 168 / q.shape[0]; q = cv2.resize(q, (round(q.shape[1] * e), 168), interpolation=cv2.INTER_AREA); q[..., :3] /= np.maximum(q[..., 3:], 1) / 255; cv2.imwrite(f'{d}/{k}.png', q.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
