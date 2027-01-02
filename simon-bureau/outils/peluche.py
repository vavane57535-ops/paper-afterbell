"""Les peluches de Simon : de vrais jouets cousus, pièce par pièce. Écrit res/simon.peluche ou res/militaire.peluche.
   python outils/peluche.py simon|militaire [sortie]
Unité : 1 = un centième de l'image d'origine (la peluche debout en fait environ 13). Y vers le haut, Z vers celui qui regarde, +X à sa droite.
Chaque pièce est un tube de tranches (superellipses) ou un petit coussin plat ; les os ont tous la même orientation au repos."""
import struct, sys, os
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
A = np.array; ici = os.path.dirname(os.path.abspath(__file__)); SKIN = sys.argv[1] if len(sys.argv) > 1 else 'simon'; MIL = SKIN == 'militaire'

HX, TY = 605., 6.28                                   # l'image : milieu ; la tête commence à cette hauteur
NOIR, GRIS, GRISF, CHEV, PEAU, PANT, BLANC, ORANGE, LIGNE = [(36, 34, 42), (200, 192, 191), (120, 114, 120), (45, 32, 46), (244, 227, 215), (74, 69, 78), (226, 220, 220), (240, 118, 28), (22, 20, 26)]
UNI, UNIF, SANGLE, BOUCLE, GRIFFE, BOTTE, SEMELLE = [(84, 81, 76), (58, 56, 54), (36, 35, 39), (176, 174, 170), (24, 23, 25), (34, 33, 37), (58, 56, 61)]   # la tenue militaire
if MIL: CHEV, PEAU, NOIR, GRIS, PANT = (30, 29, 33), (207, 197, 193), UNI, UNI, UNI

# ── le squelette : nom, parent, place
OS = [('racine', None, (0, 0, 0)), ('bassin', 'racine', (0, 3.3, 0)), ('ventre', 'bassin', (0, 4.2, 0)), ('torse', 'ventre', (0, 5.2, 0)), ('tete', 'torse', (0, 6.3, 0))]
for s, x in (('G', 1), ('D', -1)):
    OS += [('bras_' + s, 'torse', (x * 1.38, 5.95, 0)), ('avant_' + s, 'bras_' + s, (x * 2.16, 5.28, .05)), ('main_' + s, 'avant_' + s, (x * 2.94, 4.61, .10)),
           ('cuisse_' + s, 'bassin', (x * .84, 3.1, 0)), ('jambe_' + s, 'cuisse_' + s, (x * .92, 1.95, .04)), ('pied_' + s, 'jambe_' + s, (x * .98, .80, 0))]
place = {n: A(p, float) for n, _, p in OS}
def os_(n, parent, p): OS.append((n, parent, tuple(np.round(p, 4).tolist()))); place[n] = A(p, float)

P = []                                                # les pièces : sommets, faces, couleur, poils, poids
def piece(V, F, c, poids, poil=1., visage=0., lustre=0.):
    V = np.asarray(V, float); n = len(V); C = np.broadcast_to(A(c, float), (n, 3)) if np.ndim(c) < 2 else A(c, float)
    w = poids(V) if callable(poids) else {poids: np.ones(n)}
    P.append(dict(V=V, F=np.asarray(F, int), C=np.array(C), W=w, poil=np.broadcast_to(poil, n).astype(float), vis=np.broadcast_to(visage, n).astype(float), lus=np.broadcast_to(lustre, n).astype(float)))

def lisse(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def courbe(pts, n):                                   # Catmull-Rom, pas régulier
    p = A(pts, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i + 4]; t = np.linspace(0, 1, 24, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [p[-1:]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; return A([np.interp(np.linspace(0, l[-1], n), l, o[:, k]) for k in range(o.shape[1])]).T
def profil(v, n): t = np.linspace(0, 1, n); return np.interp(t, np.linspace(0, 1, len(v)), v) if len(v) < 3 else courbe(np.c_[np.linspace(0, 1, len(v)), v], n)[:, 1]
def norme(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def tube(C, U, W, a, b, m=16, e=2., lentille=0., bouts=(1, 1), ferme=False):
    """anneaux : centre C, axes U (largeur) et W (épaisseur), demi-tailles a et b ; rend sommets, faces, (t, angle)"""
    n = len(C); th = np.arange(m) / m * 2 * np.pi; c, s = np.cos(th), np.sin(th); f = lambda x: np.sign(x) * np.abs(x) ** (2 / e); u, w = f(c), f(s) * np.abs(s) ** lentille
    V = C[:, None] + U[:, None] * (np.reshape(a, (n, -1)) * u)[..., None] + W[:, None] * (np.reshape(b, (n, -1)) * w)[..., None]; V = V.reshape(-1, 3); F = []
    for i in range(n if ferme else n - 1):
        j = (i + 1) % n
        for k in range(m): q = (k + 1) % m; F += [(i * m + k, i * m + q, j * m + q), (i * m + k, j * m + q, j * m + k)]
    V = list(V)
    if not ferme:
        for cote, i in ((0, 0), (1, n - 1)):
            if not bouts[cote]: continue
            V.append(C[i]); z = len(V) - 1
            for k in range(m): q = (k + 1) % m; F.append((z, i * m + q, i * m + k) if cote == 0 else (z, i * m + k, i * m + q))
    V, F = A(V), A(F); v0, v1, v2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]                                  # le volume doit être positif
    if np.einsum('ij,ij->', v0 - V.mean(0), np.cross(v1 - V.mean(0), v2 - V.mean(0))) < 0: F = F[:, ::-1]
    return V, F
def reperes(C, dehors):                               # largeur et épaisseur d'une mèche, « dehors » = le côté que l'on voit
    T = norme(np.gradient(C, axis=0)); D = norme(dehors - T * np.sum(dehors * T, 1, keepdims=True)); return norme(np.cross(T, D)), D

# ── la tête, en coordonnées de l'image
def t(px, py): return A([(px - HX) / 100, (660 - py) / 100])
CC, CR = (A([0, 2.62, -.05]), A([2.84, 2.96, 2.44])) if MIL else (A([0, 2.42, -.05]), A([2.74, 2.52, 2.40]))     # le crâne avec ses cheveux
def devant(x, y, plus=0.): q = 1 - (x / CR[0]) ** 2 - ((y - CC[1]) / CR[1]) ** 2; return CC[2] + CR[2] * np.sqrt(np.maximum(q, .0)) + plus
def rigide(n): return n
def chaine(noms, k0=.25):                             # mèche souple : le bout suit, la racine tient
    def f(V, T=None): return None
    f.noms = noms; f.k0 = k0; return f

NM = 0
def meche(pts, larg, ep, dehors=None, plus=None, z=None, n=15, m=10, souple=1, c=CHEV, nom=None, bouts=(1, 1), k0=.30):
    """pts : points de l'image ; larg : largeurs (px) ; plus : hauteur au-dessus du crâne, ou z : profondeur donnée"""
    global NM; p = A([t(*q) for q in pts]); h = len(p)
    if z is None: pl = A(plus if np.ndim(plus) else [plus] * h, float); zz = devant(p[:, 0], p[:, 1]) + pl
    else: zz = A(z if np.ndim(z) else [z] * h, float)
    C = courbe(np.c_[p, zz], n); a = np.maximum(profil(larg, n) / 200, .012); b = np.maximum(ep * (a / a.max()) ** .75, .010)
    D = norme((C - CC) / CR ** 2) if dehors is None else np.broadcast_to(norme(A(dehors, float)), C.shape); U, W = reperes(C, D); V, F = tube(C + [0, TY, 0], U, W, a, b, m, 2., .30, bouts); tt = np.r_[np.repeat(np.linspace(0, 1, n), m), [0] * bouts[0], [1] * bouts[1]]
    if souple:
        nm = nom or f'm{NM}'; NM += 1; i = [int(n * k) for k in np.linspace(k0, .92, souple + 1)[:-1]] + [n - 1]; par = 'tete'; noms = []
        for j, q in enumerate(i): os_(f'{nm}_{j}', par, C[q] + [0, TY, 0]); par = f'{nm}_{j}'; noms.append(par)
        g = A(i) / (n - 1)
        def w(_):
            o = {'tete': np.ones(len(tt))}
            for j in range(souple): k = lisse((tt - (g[j] - .22)) / (.44 if j == 0 else .30)); av = o['tete' if j == 0 else noms[j - 1]]; o[noms[j]] = av * k; o['tete' if j == 0 else noms[j - 1]] = av * (1 - k)
            return o
        piece(V, F, c, w)
    else: piece(V, F, c, 'tete')
    return C

def sphere(c, r, nu=40, nv=26, f=None):
    th = np.linspace(0, np.pi, nv + 1)[1:-1]; ph = np.arange(nu) / nu * 2 * np.pi; T, H = np.meshgrid(th, ph, indexing='ij'); d = np.stack([np.sin(T) * np.sin(H), np.cos(T), np.sin(T) * np.cos(H)], -1).reshape(-1, 3); d = np.vstack([d, [0, 1, 0], [0, -1, 0]])
    V = A(c, float) + d * A(r, float); V = f(V, d) if f else V; F = []; L = nv - 1
    for i in range(L - 1):
        for k in range(nu): q = (k + 1) % nu; F += [(i * nu + k, (i + 1) * nu + k, (i + 1) * nu + q), (i * nu + k, (i + 1) * nu + q, i * nu + q)]
    for k in range(nu): q = (k + 1) % nu; F += [(L * nu, k, q), (L * nu + 1, (L - 1) * nu + q, (L - 1) * nu + k)]
    return V, A(F)

def visage(V, d):                                     # des joues basses et pleines, un menton presque plat, le devant aplani pour la broderie
    y = V[:, 1] - TY; j = np.exp(-((y - 1.0) / 1.1) ** 2); V = V.copy(); V[:, 0] *= 1 + .075 * j; f = d[:, 2] > 0; V[f, 2] = np.where(True, V[f, 2], 0) ; z = V[:, 2]; V[:, 2] = np.where(z > 0, 2.06 * np.tanh(z / 2.06 * 1.16) / np.tanh(1.16), z); return V
V, F = sphere((0, TY + 2.12, 0), (2.46, 2.14, 2.06), 48, 32, visage); piece(V, F, PEAU, 'tete', .55, 1.)
for s in (() if MIL else (1, -1)): V, F = sphere((s * 2.66, TY + 1.16, -.05), (.44, .47, .24), 18, 12); piece(V, F, PEAU, 'tete', .55)

# la calotte : elle couvre le dessus et l'arrière, et rentre sous les mèches devant
def calotte():
    nu, nv = 44, 17; V = []; ph = np.arange(nu) / nu * 2 * np.pi
    bas = np.interp(np.abs((ph + np.pi) % (2 * np.pi) - np.pi), [0, .6, .85, 1.1, 1.45, 1.9, np.pi], [1.06, 1.14, 1.40, 1.86, 2.02, 2.45, 2.62])  # jusqu'où descendent les cheveux, selon le côté
    for i in range(nv):
        for k in range(nu):
            q = (i + 1) / nv; th = bas[k] * q; d = A([np.sin(th) * np.sin(ph[k]), np.cos(th), np.sin(th) * np.cos(ph[k])]); g = 1 - .15 * lisse((q - .86) / .14); ar = max(0., -d[2]); V.append([0, TY + CC[1], CC[2]] + d * (CR * A([.99, 1., .985]) + [0, 0, .34 * ar]) * g)
    V.append([0, TY + CC[1] + CR[1], CC[2]]); F = []
    for i in range(nv - 1):
        for k in range(nu): q = (k + 1) % nu; F += [(i * nu + k, (i + 1) * nu + k, (i + 1) * nu + q), (i * nu + k, (i + 1) * nu + q, i * nu + q)]
    for k in range(nu): F.append((nv * nu, k, (k + 1) % nu))
    piece(V, F, CHEV, 'tete')
calotte()
AV = (0, 0, 1)
if not MIL:
    # l'épi, puis les pointes de derrière
    meche([(500, 222), (446, 178), (418, 112), (446, 46), (516, 20), (594, 62)], [50, 92, 88, 78, 58, 3], .30, AV, z=[.55, .45, .40, .40, .45, .55], n=22, souple=3, nom='epi', k0=.16)
    meche([(500, 240), (620, 172), (750, 142), (852, 140), (930, 156)], [170, 232, 188, 104, 3], .78, (0, .25, 1), z=[-.3, -.5, -.60, -.64, -.66], souple=2)
    meche([(620, 300), (770, 262), (902, 306), (1000, 384), (1055, 472)], [300, 352, 300, 170, 3], .95, (0, .1, 1), z=[-.3, -.40, -.50, -.58, -.62], souple=2)
    meche([(800, 420), (905, 470), (962, 545), (972, 608), (946, 660)], [190, 214, 166, 90, 3], .62, AV, z=[-.35, -.55, -.70, -.78, -.82], souple=2)
    meche([(820, 540), (878, 600), (888, 680), (852, 754)], [150, 140, 88, 3], .46, AV, z=[-.45, -.6, -.7, -.75], souple=2)
    meche([(490, 262), (410, 244), (360, 222), (331, 198)], [150, 120, 66, 3], .46, AV, z=[-.1, -.35, -.45, -.5], souple=1)
    meche([(430, 330), (350, 420), (292, 505), (245, 573)], [190, 180, 118, 3], .52, AV, z=[-.05, -.25, -.40, -.48], souple=2)
    meche([(400, 500), (345, 590), (326, 650), (317, 708)], [130, 100, 62, 3], .36, AV, z=[-.15, -.3, -.38, -.42], souple=2)
    # derrière la nuque : on la voit quand elle se tourne
    for x, l in ((-1.7, .2), (-.9, -.25), (0., -.35), (.9, -.25), (1.7, .2)):
        px = HX + x * 100; meche([(px * .9 + HX * .1, 300), (px, 440), (px + x * 14, 580), (px + x * 26, 700 - l * 60)], [150, 210, 160, 3], .46, (x * .5, 0, -1), z=[-1.95 + abs(x) * .45, -2.34 + abs(x) * .45, -2.34 + abs(x) * .5, -2.25 + abs(x) * .5], souple=2)
    # la frange, du fond vers le dessus
    meche([(560, 182), (496, 240), (446, 300), (392, 388), (300, 446)], [50, 140, 168, 128, 3], .30, plus=[-.06, .04, .10, .14, .36])                  # la grande à gauche, dessous
    meche([(580, 180), (500, 214), (424, 264), (330, 336), (209, 398)], [50, 130, 178, 156, 3], .36, plus=[-.06, .10, .26, .42, .75], souple=1)            # la grande à gauche, dessus
    meche([(690, 190), (752, 240), (804, 310), (836, 380), (846, 452)], [50, 120, 150, 112, 3], .30, plus=[-.06, .06, .12, .18, .22])                     # à droite, contre la tempe
    meche([(634, 180), (682, 232), (724, 294), (764, 366), (778, 436)], [50, 150, 196, 142, 3], .32, plus=[-.06, .09, .17, .22, .22])                     # à droite, dessus
    meche([(606, 177), (598, 236), (593, 320), (600, 430), (628, 557)], [70, 172, 232, 186, 3], .36, plus=[-.05, .14, .26, .30, .34])                     # celle du milieu, jusqu'au nez
    # les mèches devant les oreilles
    meche([(402, 380), (390, 480), (408, 564), (470, 590)], [60, 104, 76, 3], .30, AV, z=[1.05, 1.46, 1.62, 1.80])
    meche([(384, 430), (382, 566), (408, 636), (462, 664)], [60, 96, 64, 3], .28, AV, z=[.60, 1.16, 1.34, 1.46])
    meche([(380, 540), (392, 630), (408, 696)], [50, 56, 3], .20, AV, z=[.80, 1.05, 1.16])
    meche([(822, 380), (834, 480), (812, 566), (744, 592)], [60, 104, 76, 3], .30, AV, z=[1.05, 1.46, 1.62, 1.80])
    meche([(838, 430), (838, 558), (800, 626), (719, 631)], [60, 98, 68, 3], .28, AV, z=[.60, 1.16, 1.36, 1.52])
    meche([(852, 490), (850, 620), (822, 684), (764, 711)], [60, 90, 62, 3], .26, AV, z=[.30, .86, 1.02, 1.12])
    # le serre-tête, posé sur la frange, et sa plaque
    def devant_de(x, y):                                  # la hauteur de ce qui est déjà cousu, vu de face
        sc = rs.EmbreeScene(); [TriangleMesh(sc, p['V'][p['F']].astype('f4')) for p in P]; n = len(x); h = sc.run(np.c_[x, y + TY, np.full(n, 9.)].astype('f4'), np.tile([0, 0, -1.], (n, 1)).astype('f4'), np.full(n, 99, 'f4'), query='DISTANCE'); return 9. - h
    p = courbe(A([t(*q) for q in [(478, 236), (560, 212), (650, 218), (740, 262), (800, 318), (834, 372)]]), 40); w_ = profil([2, 15, 18, 18, 16, 3], 40) / 100; nn = norme(np.c_[-np.gradient(p[:, 1]), np.gradient(p[:, 0])]); z = np.max([devant_de(*(p + nn * (w_ * k)[:, None]).T) for k in (-1, -.5, 0, .5, 1)], 0); z = np.array([z[max(0, i - 4):i + 5].max() for i in range(40)]); g_ = np.exp(-.5 * (np.arange(-6, 7) / 2.6) ** 2); z = np.convolve(np.pad(z, 6, 'edge'), g_ / g_.sum(), 'valid') - .16 * np.linspace(0, 1, 40) ** 12
    C = np.c_[p, z + .015]; U, W = reperes(C, norme((C - CC) / CR ** 2)); V, F = tube(C + [0, TY, 0], U, W, np.maximum(w_, .012), np.full(40, .060), 10, 2.6); piece(V, F, GRIS, 'tete', .5)
    p = A([t(*q) for q in [(862, 356), (872, 404), (876, 462)]]); C = courbe(np.c_[p, [.95, .92, .80]], 8); U, W = reperes(C, np.broadcast_to(A([.9, .1, .55]), C.shape)); V, F = tube(C + [0, TY, 0], U, W, profil([.24, .30, .20], 8), np.full(8, .07), 12, 4.); piece(V, F, GRIS, 'tete', .4)
    p = A([t(*q) for q in [(866, 376), (873, 408), (876, 440)]]); C = courbe(np.c_[p, [1.05, 1.02, .93]], 6); U, W = reperes(C, np.broadcast_to(A([.9, .1, .55]), C.shape)); V, F = tube(C + [0, TY, 0] + norme(A([.9, .1, .55])) * .03, U, W, profil([.12, .15, .10], 6), np.full(6, .05), 10, 4.); piece(V, F, BLANC, 'tete', .4)

else:
    def mm(pts, larg, *a, **k): return meche([(605 + (x - 634) / .925, 660 + (y - 712) / .925) for x, y in pts], [max(3, l / .925) for l in larg], *a, **k)   # relevé sur l'image militaire
    mm([(615, 262), (618, 176), (655, 104), (705, 52), (776, 20)], [330, 318, 226, 118, 3], .62, AV, z=[.35, .30, .28, .30, .34], n=22, m=14, souple=3, nom='epi', k0=.26)
    mm([(706, 262), (735, 180), (758, 118), (757, 60)], [150, 130, 84, 3], .40, AV, z=[.25, .10, .05, .05], souple=1)
    for s, ps in ((-1, ([(430, 330), (330, 270), (250, 190), (203, 98)], [(470, 290), (380, 230), (316, 170), (273, 96)], [(420, 370), (310, 306), (230, 244), (175, 163)], [(520, 262), (446, 220), (395, 172), (357, 111)], [(520, 230), (475, 178), (442, 138), (414, 94)], [(400, 486), (290, 490), (193, 405), (150, 279)], [(380, 524), (300, 548), (240, 560), (184, 546)], [(400, 470), (310, 540), (265, 595), (234, 653)], [(420, 500), (350, 560), (310, 615), (288, 672)], [(420, 520), (380, 610), (355, 690), (340, 753)], [(456, 540), (424, 630), (405, 700), (393, 757)])),
                  (1, ([(838, 330), (938, 270), (1003, 185), (1033, 86)], [(800, 290), (884, 235), (938, 170), (969, 92)], [(848, 370), (950, 306), (1022, 238), (1071, 142)], [(744, 262), (800, 222), (836, 174), (867, 122)], [(752, 232), (790, 196), (815, 172), (836, 140)], [(868, 486), (972, 490), (1052, 396), (1062, 253)], [(888, 530), (980, 540), (1045, 512), (1091, 460)], [(868, 470), (950, 530), (1000, 585), (1036, 634)], [(848, 500), (912, 560), (957, 625), (986, 683)], [(848, 520), (874, 610), (891, 690), (902, 758)], [(806, 540), (817, 640), (823, 712), (825, 776)]))):
        for q, l, e, z, so in zip(ps, ([250, 226, 140, 3], [210, 176, 108, 3], [240, 200, 118, 3], [160, 146, 92, 3], [100, 84, 52, 3], [270, 262, 156, 3], [130, 116, 72, 3], [190, 156, 94, 3], [160, 130, 82, 3], [170, 138, 84, 3], [160, 126, 80, 3]), (.80, .62, .74, .40, .28, .84, .44, .50, .40, .46, .44), ([-.45, -.62, -.78, -.86], [-.15, -.30, -.42, -.48], [-.55, -.72, -.86, -.92], [.55, .50, .46, .42], [.20, .12, .06, .02], [-.35, -.50, -.62, -.70], [.10, .0, -.06, -.1], [-.15, -.3, -.4, -.44], [.20, .05, -.02, -.08], [-.10, -.3, -.4, -.46], [-.5, -.66, -.74, -.8]), (2, 2, 2, 1, 1, 2, 1, 2, 1, 2, 2)): mm(q, l, e, (s * .12, .1, 1), z=z, souple=so)
    for x, l in ((-1.8, .1), (-1., -.35), (0., -.5), (1., -.35), (1.8, .1)):                                                             # la nuque, en grandes pointes
        px = HX + x * 100; meche([(px * .9 + HX * .1, 260), (px, 420), (px + x * 14, 590), (px + x * 30, 730 - l * 60)], [150, 230, 180, 3], .50, (x * .5, 0, -1), z=[-2.0 + abs(x) * .45, -2.42 + abs(x) * .45, -2.44 + abs(x) * .5, -2.42 + abs(x) * .5], souple=2)
    for x, yy, l in ((-1.6, 250, 1), (-.6, 190, .8), (.5, 200, .9), (1.5, 260, 1)): px = HX + x * 100; meche([(px * .8 + HX * .2, yy + 70), (px + x * 22, yy), (px + x * 62, yy - 90 * l)], [230, 170, 3], .52, (x * .4, .5, -1), z=[-1.1, -1.9, -2.5], souple=1)   # des pointes derrière aussi
    # la frange : longue, et deux fines mèches qui passent devant les yeux
    mm([(574, 186), (436, 288), (352, 470), (389, 698)], [60, 214, 196, 3], .30, plus=[-.08, .05, .12, .10])
    mm([(690, 186), (830, 290), (906, 470), (873, 668)], [60, 214, 200, 3], .30, plus=[-.08, .05, .12, .10])
    mm([(560, 210), (440, 320), (330, 420), (231, 447)], [60, 170, 126, 3], .30, plus=[-.05, .14, .30, .46], souple=1)
    mm([(710, 210), (850, 340), (932, 480), (1017, 537)], [60, 166, 126, 3], .30, plus=[-.05, .14, .30, .46], souple=1)
    mm([(600, 182), (496, 262), (424, 400), (414, 636)], [60, 214, 176, 3], .30, plus=[-.08, .12, .20, .20])
    mm([(664, 182), (770, 262), (838, 400), (852, 560)], [60, 214, 176, 3], .30, plus=[-.08, .12, .20, .20])
    mm([(628, 180), (584, 280), (530, 430), (496, 606)], [70, 206, 156, 3], .32, plus=[-.06, .18, .28, .30])
    mm([(644, 180), (690, 280), (738, 430), (786, 602)], [70, 206, 156, 3], .32, plus=[-.06, .18, .28, .30])

# ── le corps
def w_torse(V): y = V[:, 1]; a = lisse((y - 3.6) / 1.2); b = lisse((y - 4.5) / 1.2); return {'bassin': 1 - a, 'ventre': a * (1 - b), 'torse': a * b}
Y = A([3.72, 3.95, 4.3, 4.8, 5.3, 5.75, 6.15, 6.45, 6.72]); AA = A([1.50, 1.60, 1.66, 1.64, 1.56, 1.42, 1.18, .86, .55]); BB = A([1.10, 1.20, 1.27, 1.26, 1.18, 1.05, .88, .68, .48]); ETO = 2.35
def demi(y): return np.interp(y, Y, AA), np.interp(y, Y, BB)
def face(x, y, plus=0.): a, b = demi(y); return b * np.maximum(1 - np.abs(x / a) ** ETO, .0) ** (1 / ETO) + plus
y = courbe(np.c_[Y, Y], 17)[:, 0]; a, b = [courbe(np.c_[Y, q], 17)[:, 1] for q in (AA, BB)]; n = len(y); V, F = tube(np.c_[0 * y, y, 0 * y], np.tile([1., 0, 0], (n, 1)), np.tile([0, 0, 1.], (n, 1)), a, b, 32, ETO); piece(V, F, NOIR, w_torse, .8)
if not MIL:
    # la ceinture en côtes : un bord-côte clair, rainuré
    m = 34 * 4; th = np.arange(m) / m * 2 * np.pi; yy = A([3.60, 3.66, 3.80, 3.95, 4.08, 4.14]); g = np.abs(np.cos(th * 17)) ** .7; V = []; CO = []
    for j, v in enumerate(yy):
        r = [.90, 1.02, 1.065, 1.065, 1.03, .93][j]; c, s = np.cos(th), np.sin(th); k = r + (.022 * g if 0 < j < 5 else 0); V += list(np.c_[1.60 * k * np.sign(c) * np.abs(c) ** (2 / ETO), np.full(m, v), 1.20 * k * np.sign(s) * np.abs(s) ** (2 / ETO)]); q = lisse((g - .12) / .3)[:, None]; CO += list(A(GRISF) * (1 - q) * .55 + A(GRIS) * q)
    F = [f for i in range(5) for k in range(m) for f in ((i * m + k, (i + 1) * m + k, (i + 1) * m + (k + 1) % m), (i * m + k, (i + 1) * m + (k + 1) % m, i * m + (k + 1) % m))]; piece(V, F, A(CO), w_torse, .5)

def coussin(poly, centre, ep, c, plus=.0, n=56, poids=w_torse, surf=face, poil=.35, lustre=0.):
    """un écusson cousu à plat sur le devant : contour (étoilé autour du centre), bombé"""
    q = np.vstack([poly, poly[:1]]).astype(float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.linspace(0, l[-1], n, endpoint=False); s = np.unique(np.r_[s, l[:-1]]); n = len(s); B = np.c_[np.interp(s, l, q[:, 0]), np.interp(s, l, q[:, 1])]; centre = A(centre, float); V = []; k_ = [(1., -.05), (1., ep * .55), (.94, ep), (.72, ep * 1.06), (.40, ep * 1.08)]
    for k, z in k_: X = centre + (B - centre) * k; V += list(np.c_[X, surf(X[:, 0], X[:, 1]) + plus + z])
    V.append([*centre, surf(centre[0], centre[1]) + plus + ep * 1.08]); F = [f for i in range(len(k_) - 1) for k in range(n) for f in ((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n), (i * n + k, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))] + [((len(k_) - 1) * n + k, (len(k_) - 1) * n + (k + 1) % n, len(V) - 1) for k in range(n)]
    V, F = A(V), A(F); d = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2].sum(); piece(V, F if d > 0 else F[:, ::-1], c, poids, poil, 0., lustre)
def b(px, py): return A([(px - HX) / 100 * 1.06, 3.93 + (932 - py) / 100 * .88])          # du gilet de l'image au gilet de la peluche
rect = lambda cx, cy, w, h: A([[cx - w, cy - h], [cx + w, cy - h], [cx + w, cy + h], [cx - w, cy + h]])
def anneau(pts, r, c, m=12, n=32, e=2., poids='torse', poil=1.):
    C = courbe(pts, n); D = norme(np.c_[C[:, 0], 0 * C[:, 0] + .9, C[:, 2]]); U, W = reperes(C, D); q = profil(r, n); V, F = tube(C, U, W, q * 1.15, q, m, e); piece(V, F, c, poids, poil)
if not MIL:
    # fermeture éclair : une bande sombre, et ses crans gris
    coussin(rect(.0, 5.02, .155, .94), (.0, 5.02), .05, GRISF, 0., 60)
    for k in range(13): yy = 4.17 + k * .140; coussin(rect(.0, yy, .098, .046), (.0, yy), .05, GRIS, .055, 16)
    coussin(rect(.0, 5.98, .060, .11), (.0, 5.98), .05, BLANC, .07, 16)
    # le triangle, et sa fente
    tr = A([b(534, 752), b(588, 710), b(592, 756)]); coussin(tr + (tr - tr.mean(0)) * .16, tr.mean(0), .04, LIGNE, 0., 50); coussin(tr, tr.mean(0), .05, GRIS, .03, 50); f = A([b(562, 748), b(574, 737), b(585, 737), b(583, 748)]); coussin(f, f.mean(0), .03, LIGNE, .082, 30)
    # le shuriken
    c0 = b(687, 754); et = []
    for px, py in ((642, 711), (690, 735), (736, 708), (707, 756), (733, 802), (685, 776), (643, 796), (667, 752)): et.append(b(px, py))
    et = A(et); coussin(c0 + (et - c0) * 1.17, c0, .05, LIGNE, 0., 120); coussin(et, c0, .06, (240, 238, 240), .035, 120)
    cer = lambda r: c0 + r * np.c_[np.cos(np.arange(20) / 20 * 2 * np.pi), np.sin(np.arange(20) / 20 * 2 * np.pi)]
    coussin(cer(.155), c0, .03, LIGNE, .098, 20); coussin(cer(.085), c0, .03, GRISF, .128, 20)
    # les deux poches, un liseré autour d'une fente
    for s in (-1, 1):
        q = A([b(HX + s * dx, py) for dx, py in ((60, 824), (82, 818), (122, 882), (100, 894))]); k = q.mean(0); coussin(k + (q - k) * 1.18, k, .035, (62, 58, 68), 0., 40); coussin(k + (q - k) * .82, k, .03, LIGNE, .018, 40)

    # le col noir, puis la capuche qui descend en V vers la fermeture


    anneau([(-.10, 5.94, 1.10), (-.52, 6.14, 1.02), (-.98, 6.44, .56), (-1.12, 6.66, -.10), (-.72, 6.74, -.86), (0, 6.76, -1.06), (.72, 6.74, -.86), (1.12, 6.66, -.10), (.98, 6.44, .56), (.52, 6.14, 1.02), (.10, 5.94, 1.10)], [.10, .22, .26, .26, .26, .26, .26, .26, .26, .22, .10], NOIR)
    anneau([(-.10, 5.98, 1.24), (-.60, 6.26, 1.32), (-1.26, 6.44, .90), (-1.56, 6.42, .05), (-1.18, 6.34, -1.02), (0, 6.16, -1.52), (1.18, 6.34, -1.02), (1.56, 6.42, .05), (1.26, 6.44, .90), (.60, 6.26, 1.32), (.10, 5.98, 1.24)], [.08, .18, .30, .42, .56, .66, .56, .42, .30, .18, .08], GRIS)
    V, F = sphere((0, 5.72, -1.38), (1.06, .72, .50), 20, 12); piece(V, F, GRIS, 'torse')                       # le fond de la capuche, dans le dos

else:
    def sangle(y0, k, large, c, plus=.03, ep=.055, n=72, poil=.35):                                                                       # une bande qui fait tout le tour du buste, en biais
        th = np.arange(n) / n * 2 * np.pi; yy = np.full(n, float(y0))
        for _ in range(12): a_, b_ = demi(yy); xx = a_ * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** (2 / ETO); yy = .5 * yy + .5 * (y0 + k * xx)
        a_, b_ = demi(yy); C = np.c_[xx, yy, b_ * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** (2 / ETO)]; D = norme(np.c_[C[:, 0] / a_ ** 2, 0 * yy, C[:, 2] / b_ ** 2]); T = norme(np.roll(C, -1, 0) - np.roll(C, 1, 0)); D = norme(D - T * np.sum(D * T, 1, keepdims=True)); V, F = tube(C + D * plus, norme(np.cross(T, D)), D, np.full(n, large), np.full(n, ep), 8, 4., ferme=True); piece(V, F, c, w_torse, poil)
    sangle(5.02, -.60, .185, SANGLE, .02); sangle(5.02, .60, .185, SANGLE, .055)
    sangle(3.90, 0, .205, SANGLE, .035, .075); rb = rect(0, 3.90, .345, .255); coussin(rb, (0, 3.90), .07, GRIFFE, .10, 40); coussin(rect(0, 3.90, .305, .215), (0, 3.90), .05, BOUCLE, .135, 40, poil=.3)
    def trait_(x0, y0, x1, y1, e, c, plus, courb=0.): d = norme(A([x1 - x0, y1 - y0])); nn = A([-d[1], d[0]]); m_ = A([x0 + x1, y0 + y1]) / 2 + nn * courb; coussin(A([A([x0, y0]), m_ + nn * e, A([x1, y1]), m_ - nn * e]), m_, .022, c, plus, 26, poil=.2)
    for a_, b_ in ((-1, -1), (-1, 1)): trait_(-.27, 3.90 + a_ * b_ * .18, .27, 3.90 - a_ * b_ * .18, .016, (96, 94, 94), .188)
    for s in (-1, 1): coussin(rect(s * .86, 3.90, .115, .30), (s * .86, 3.90), .05, UNIF, .11, 30)
    # le tissu lacéré : des griffures brodées, un fil clair à côté de quelques-unes
    for x0, y0, x1, y1, cl in ((-.28, 5.62, .30, 5.98, 0), (-1.08, 5.18, -.66, 5.42, 1), (-1.16, 4.86, -.78, 4.98, 0), (-.34, 4.62, .12, 4.72, 1), (.02, 4.86, .40, 4.46, 0), (.10, 4.92, .52, 4.60, 1), (.74, 5.30, 1.14, 5.12, 0), (.82, 5.02, 1.18, 4.90, 1), (-.62, 4.36, -.20, 4.44, 0), (.56, 4.28, .98, 4.42, 0), (-.16, 5.36, .22, 5.52, 0)):
        trait_(x0, y0, x1, y1, .035, GRIFFE, .0, .03); cl and trait_(x0 + .06, y0 - .09, x1 - .05, y1 - .08, .014, (150, 146, 140), .0, .02)
    def anneau2(pts, r, c, e=2.): anneau(pts, r, c, 14, 40, e)
    col = lambda h, g: [(.0, 5.98 + h, 1.06 * g), (-.66, 6.06 + h, .90 * g), (-1.16 * g, 6.20 + h, .16), (-.80, 6.24 + h, -.80 * g), (0, 6.24 + h, -1.06 * g), (.80, 6.24 + h, -.80 * g), (1.16 * g, 6.20 + h, .16), (.66, 6.06 + h, .90 * g), (.0, 5.98 + h, 1.06 * g)]
    anneau2(col(0, 1.), [.27] * 9, UNI); anneau2(col(.26, .97), [.24] * 9, UNIF)                                                            # le col roulé, en deux plis

# ── les membres : des boudins mous, les poids glissent tout du long
def boudin(a, b_, c, ra, n, m=18, cou=None, extra=(0, 0), c2=None):
    a, b_, c = place[a], place[b_], place[c]; l1, l2 = np.linalg.norm(b_ - a), np.linalg.norm(c - b_); d1, d2 = (b_ - a) / l1, (c - b_) / l2; C = courbe([a - d1 * extra[0], a, b_, c, c + d2 * extra[1]] if extra[1] else [a - d1 * extra[0], a, b_, c], n); T = norme(np.gradient(C, axis=0)); ref = np.tile([0, 0, 1.], (n, 1)); U = norme(np.cross(T, ref)); W = norme(np.cross(U, T)); r = profil(ra, n) if len(ra) != n else A(ra); s = np.sum((C - a) * d1, 1); return C, U, W, r, s, l1, l2
def poids_membre(noms, haut, l1, l2):
    def f(V, h=noms):
        A0, B0, C0 = [place[x] for x in h]; d1 = (B0 - A0) / l1; d2 = (C0 - B0) / l2; s = np.sum((V - A0) * d1, 1) * .5 + .5 * (l1 + np.sum((V - B0) * d2, 1)); k0 = lisse((s + .28) / .62) if haut else np.ones(len(V)); k1 = lisse((s - l1 + .60) / 1.20); k2 = lisse((s - l1 - l2 + .18) / .40); o = {h[0]: k0 * (1 - k1), h[1]: k0 * k1 * (1 - k2), h[2]: k0 * k1 * k2}
        if haut: o[haut] = 1 - k0
        return o
    return f
def cap(r, k=.35): return A([.02, .60, .86] + list(r) + [.86 * r[-1] / r[-1]]) if False else r
def lacere(C, U, W, r, pw, L_, x):
    for i, a_, lg in L_:
        dv = lambda j, q: norme(W[j] * np.sign(W[j][2]) * np.cos(q) + U[j] * np.sign(U[j][0]) * np.sin(q)); K_, DD = [], []
        for k in np.linspace(-1, 1, 7): j = i + k * .9; j0 = int(np.clip(np.floor(j), 0, len(C) - 2)); f = j - j0; q = x * (a_ + k * lg * .55); d = norme(dv(j0, q) * (1 - f) + dv(j0 + 1, q) * f); K_.append(C[j0] * (1 - f) + C[j0 + 1] * f + d * ((r[j0] * (1 - f) + r[j0 + 1] * f) * .985 + .018)); DD.append(d)
        K_, DD = A(K_), A(DD); T_ = norme(np.gradient(K_, axis=0)); DD = norme(DD - T_ * np.sum(DD * T_, 1, keepdims=True)); V, F = tube(K_, norme(np.cross(T_, DD)), DD, A([.006, .03, .044, .046, .040, .026, .006]), np.full(7, .028), 6); piece(V, F, GRIFFE, pw, .2)
for s, x in (('G', 1), ('D', -1)):
    N = [q + s for q in ('bras_', 'avant_', 'main_')]; C, U, W, r, _, l1, l2 = boudin(*N, [.30, .56, .66, .70, .76, .78, .70, .52], 18, extra=(.34, 0)); pw = poids_membre(N, 'torse', l1, l2); V, F = tube(C, U, W, r, r * .96, 18); piece(V, F, GRIS, pw)
    d = norme(C[-1] - C[-3]); a_ = np.arange(22) / 22 * 2 * np.pi; q = C[-1] - d * .02 + .575 * (np.cos(a_)[:, None] * U[-1] + np.sin(a_)[:, None] * W[-1]); V, F = tube(q - d * (.10 if MIL else 0), norme(q - C[-1]), np.tile(d, (22, 1)), np.full(22, .075 if MIL else .062), np.full(22, .20 if MIL else .075), 6, 3.6 if MIL else 2., ferme=True); piece(V, F, SANGLE if MIL else (74, 68, 76), N[2], .4)
    if MIL: lacere(C, U, W, r, pw, ((4, -.9, .5), (6, .1, .55), (9, -.5, .6), (11, .5, .5), (13, -.9, .5), (8, 1.6, .5), (12, 2.4, .5), (5, 3.3, .5)), x)   # l'ourlet
    d = norme(C[-1] - C[-3]); V, F = sphere(C[-1] + d * .34, (.60, .60, .58), 18, 12); piece(V, F, PEAU, N[2], .55)
    N = [q + s for q in ('cuisse_', 'jambe_', 'pied_')]; n = 26; C, U, W, r, _, l1, l2 = boudin(*N, [.55, .92, 1.0, .98, .95, .93, .92, .90], n, extra=(.55, 0)); tt = np.linspace(0, 1, n); r = r * (1 + .050 * np.sin(np.clip(tt - .46, 0, 1) * 2 * np.pi * 5.2) * lisse((tt - .44) / .16)); pw = poids_membre(N, 'bassin', l1, l2); r[-5:-3] *= A([1.02, .90]); q = n - 3; V, F = tube(C[:q], U[:q], W[:q], r[:q], r[:q] * .97, 20); piece(V, F, PANT, pw)
    if MIL:
        lacere(C, U, W, r, pw, ((5, .5, .7), (7, -.3, .6), (8, .9, .6), (15, .2, .7), (17, -.6, .7), (18, .8, .6), (16, 2.5, .6), (10, 3.2, .6)), x)
        i = 11; c_ = [i - 1, i, i + 1]; V, F = tube(C[i - 1:i + 2], U[i - 1:i + 2], W[i - 1:i + 2], r[i - 1:i + 2] + .045, r[i - 1:i + 2] * .97 + .045, 24, 2.); piece(V, F, SANGLE, pw, .35)              # la sangle de cuisse, et sa languette
        dv = lambda j, a_: norme(W[j] * np.sign(W[j][2]) * np.cos(a_) + U[j] * np.sign(U[j][0]) * np.sin(a_)); K_ = A([C[j] + dv(j, -x * .15) * (r[j] + .07) for j in range(7, 14)]); DD = A([dv(j, -x * .15) for j in range(7, 14)]); T_ = norme(np.gradient(K_, axis=0)); DD = norme(DD - T_ * np.sum(DD * T_, 1, keepdims=True)); V, F = tube(K_, norme(np.cross(T_, DD)), DD, np.full(7, .17), np.full(7, .045), 8, 4.); piece(V, F, SANGLE, pw, .35)
        K_ = A([C[j] + dv(j, x * 1.45) * (r[j] + .05) for j in range(8, 14)]); DD = A([dv(j, x * 1.45) for j in range(8, 14)]); T_ = norme(np.gradient(K_, axis=0)); DD = norme(DD - T_ * np.sum(DD * T_, 1, keepdims=True)); V, F = tube(K_, norme(np.cross(T_, DD)), DD, np.full(6, .44), np.full(6, .17), 12, 4.); piece(V, F, UNIF, pw, .8)        # la poche sur le côté
        continue
    # la bande blanche sur le côté
    TB = .55; sz = 1 if W[10][2] > 0 else -1; i0, i1 = 3, n - 4; th = np.linspace(-.24, .24, 5); V, F = [], []; c0 = 1 if np.dot(U[10], [x, 0, 0]) > 0 else -1
    for i in range(i0, i1):
        for q in th: V.append(C[i] + U[i] * c0 * np.cos(q + TB * c0 * sz) * (r[i] + (.035 if abs(q) < .2 else -.01)) + W[i] * c0 * np.sin(q * c0 + TB * sz) * (r[i] * .97 + .03))
    for i in range(i1 - i0 - 1):
        for k in range(4): g = i * 5 + k; F += [(g, g + 1, g + 6), (g, g + 6, g + 5)]
    V, F = A(V), A(F); nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).sum(0); piece(V, F if nn[0] * x > 0 else F[:, ::-1], BLANC, pw, .5)
V, F = sphere((0, 3.20, -.02), (1.62, 1.14, 1.18), 28, 14); piece(V, F, PANT, 'bassin')
# l'étiquette cousue dans la couture, sur la hanche
if not MIL:
    C = courbe([(1.50, 3.46, .28), (1.78, 3.36, .34), (2.02, 3.18, .38)], 6); U, W = reperes(C, np.tile([.35, .8, .2], (6, 1))); V, F = tube(C, U, W, np.full(6, .17), np.full(6, .018), 8, 5.); piece(V, F, (238, 232, 220), 'bassin', .1)

# ── les baskets
for s, x in (('G', 1), ('D', -1)):
    bn = 'pied_' + s; cx = place[bn][0]; zz = A([-1.02, -.94, -.70, -.25, .25, .75, 1.25, 1.70, 2.02, 2.14]); la = A([.16, .56, .84, .92, .94, .98, 1.02, .97, .70, .22]); ha = A([.36, 1.00, 1.42, 1.66, 1.68, 1.58, 1.38, 1.20, .88, .36]); ba = A([.44, .10, .0, .0, .0, .0, .0, .02, .10, .38])
    k = 22; Z = np.linspace(0, 1, k); I = np.linspace(0, 1, len(zz)); z, l, h, lo = [courbe(np.c_[I, q], k)[:, 1] for q in (zz, la, ha, ba)]; l = np.maximum(l, .03)
    def semelle(plus, sel, m=22, e=2.3): C = np.c_[np.full(k, cx), lo + h * .5, z][sel]; return tube(C, np.tile([1., 0, 0], (len(C), 1)), np.tile([0, 1., 0], (len(C), 1)), (l + plus)[sel], (h * .5 + plus)[sel], m, e)
    if MIL: l = l * 1.07; h = h * 1.05
    V, F = semelle(0., slice(0, k)); piece(V, F, BOTTE if MIL else NOIR, bn, .8)
    i = int(np.searchsorted(z, 1.30)); V, F = semelle(.045, slice(i, k)); V[:, 2] += .03; piece(V, F, BOTTE if MIL else GRIS, bn, .8)                                                                              # le bout rond
    # la bande de la semelle, sur tout le tour
    C = []; 
    for a_ in np.linspace(0, 2 * np.pi, 36, endpoint=False): q = np.sin(a_); zc = .14 - 1.14 * np.cos(a_); C.append([cx + np.interp(zc, z, l) * .83 * np.sign(q) * abs(q) ** .5, .19, zc])
    C = A(C); T = norme(np.roll(C, -1, 0) - np.roll(C, 1, 0)); W = np.tile([0, 1., 0], (36, 1)); U = norme(np.cross(T, W)); V, F = tube(C, U, W, np.full(36, .10), np.full(36, .19), 6, 3.4, ferme=True); V[:, 1] = np.maximum(V[:, 1], 0.); piece(V, F, SEMELLE if MIL else GRIS, bn, .5)
    if MIL:                                                                                                                                                                                    # les crans de la semelle, tout autour et dessous
        for a_ in np.linspace(0, 2 * np.pi, 15, endpoint=False):
            j = a_ / (2 * np.pi) * 36; c_ = C[int(round(j)) % 36]; d = norme(A([c_[0] - cx, 0, (c_[2] - .14)])); t2 = norme(np.cross(d, [0, 1., 0])); K_ = A([c_ + d * .09 + A([0, q, 0]) for q in (-.15, 0., .15)]); V, F = tube(K_, np.tile(t2, (3, 1)), np.tile(d, (3, 1)), np.full(3, .155), np.full(3, .065), 8, 4.); V[:, 1] = np.maximum(V[:, 1], -.01); piece(V, F, BOTTE, bn, .2)
        for zq in (-.55, -.1, .35, .8, 1.25): K_ = A([[cx + q * np.interp(zq, z, l) * .62, .01, zq] for q in (-1, 0, 1)]); V, F = tube(K_, np.tile([0, 0, 1.], (3, 1)), np.tile([0, 1., 0], (3, 1)), np.full(3, .15), np.full(3, .05), 8, 4.); piece(V, F, SEMELLE, bn, .2)
        continue
    haut = lambda zq: np.interp(zq, z, lo + h); cote = lambda zq: np.interp(zq, z, l)
    def dessus(u, zq, plus): c_ = cote(zq); hh = np.interp(zq, z, h) * .5; yc = np.interp(zq, z, lo) + hh; return A([cx + u * c_, yc + (hh + plus) * max(1 - abs(u) ** 2.3, 0) ** (1 / 2.3), zq])
    LA = [.56, .80, 1.04, 1.26]
    for j, zq in enumerate(LA):
        for sg in ((1, -1) if j < 3 else (1,)):
            z2 = LA[j + 1] if j < 3 else zq; pts = [dessus(sg * u, zq + (z2 - zq) * (u + .46) / .92, .05 + .05 * (1 - (u / .46) ** 2) + (.03 if sg > 0 else 0)) for u in np.linspace(-.46, .46, 7)]; C = courbe(pts, 9); U, W = reperes(C, np.tile([0, 1., 0], (9, 1))); V, F = tube(C, U, W, np.full(9, .075), np.full(9, .050), 6); piece(V, F, GRIS, bn, .25)
    for sg in (-1, 1):                                                                                                                                                                         # les œillets : orange du côté que l'on voit
        for zq in LA[:3]:
            c_ = dessus(sg * .56, zq + .04, .02); nn = norme(c_ - A([cx, np.interp(zq, z, lo) + np.interp(zq, z, h) * .42, zq])); u_ = norme(np.cross(nn, [0, 0, 1.])); v_ = np.cross(nn, u_); a_ = np.arange(12) / 12 * 2 * np.pi; C = c_ + .088 * (np.cos(a_)[:, None] * u_ + np.sin(a_)[:, None] * v_); U = norme(C - c_); V, F = tube(C, U, np.tile(nn, (12, 1)), np.full(12, .036), np.full(12, .036), 5, ferme=True); piece(V, F, ORANGE, bn, .1)

# ── tout assembler : normales, creux, poids
noms = [o[0] for o in OS]; idx = {n: i for i, n in enumerate(noms)}; V = np.vstack([p['V'] for p in P]); nb = np.cumsum([0] + [len(p['V']) for p in P]); F = np.vstack([p['F'] + b0 for p, b0 in zip(P, nb)]); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
N = np.zeros_like(V); [np.add.at(N, F[:, k], fn) for k in range(3)]; N = norme(N); N[np.linalg.norm(N, axis=1) < .5] = [0, 0, 1]
def creux(V, N, portee=2.6, n=96):
    sc = rs.EmbreeScene(); TriangleMesh(sc, V[F].astype('f4')); r = np.random.default_rng(3); i = np.arange(n) + .5; z = np.sqrt(1 - i / n); ph = i * 2.399963; d = np.c_[np.sqrt(1 - z ** 2) * np.cos(ph), np.sqrt(1 - z ** 2) * np.sin(ph), z]; t_ = norme(np.cross(N, np.where(np.abs(N[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]))); b2 = np.cross(N, t_); o = np.zeros(len(V))
    for q in d: D = t_ * q[0] + b2 * q[1] + N * q[2]; h = sc.run((V + N * .035).astype('f4'), D.astype('f4'), np.full(len(V), portee, 'f4'), query='DISTANCE'); o += np.where(h < portee, 1 - (h / portee) ** .6, 0)
    return 1 - o / n
ao = creux(V, N); W = np.zeros((len(V), len(OS)))
for p, b0 in zip(P, nb):
    for n, w in p['W'].items(): W[b0:b0 + len(p['V']), idx[n]] += w
ordre = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, ordre, 1); w4 /= w4.sum(1, keepdims=True); wi = np.round(w4 * 255).astype(int); wi[:, 0] += 255 - wi.sum(1)
C = np.vstack([p['C'] for p in P]); poil, vis, lus = [np.concatenate([p[k] for p in P]) for k in ('poil', 'vis', 'lus')]; assert len(V) < 65536 and np.isfinite(V).all() and np.isfinite(ao).all()
poilu = poil[F].min(1) > .45; F = np.vstack([F[poilu], F[~poilu]])
sortie = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ici, '..', 'res', SKIN + '.peluche')
from visage import visage as brode
img = np.asarray(brode(SKIN)); assert img.shape == (480, 640, 4)
o = b'SIMP' + struct.pack('<4I', len(OS), len(V), F.size, int(poilu.sum()) * 3) + b''.join(n.encode().ljust(16, b'\0') + struct.pack('<i3f', idx[p] if p else -1, *place[n]) for n, p, _ in OS)
som = np.zeros(len(V), dtype=[('p', '<f4', 3), ('n', 'i1', 4), ('c', 'u1', 4), ('m', 'u1', 4), ('o', 'u1', 4), ('w', 'u1', 4)])
som['p'] = V; som['n'] = np.c_[np.round(N * 127), np.zeros(len(V))]; som['c'] = np.c_[C, np.round(ao * 255)].clip(0, 255); som['m'] = np.c_[poil * 255, vis * 255, lus * 255, 0 * poil].clip(0, 255); som['o'] = ordre; som['w'] = wi
o += som.tobytes() + F.astype('<u2').tobytes() + img.tobytes(); open(sortie, 'wb').write(o)
print(SKIN, len(P), 'pièces', int(poilu.sum()), 'triangles à poils,', len(V), 'sommets', len(F), 'triangles', len(OS), 'os', len(o) // 1024, 'Ko ; creux', ao.min().round(2), ao.mean().round(2), 'boîte', V.min(0).round(2), V.max(0).round(2))
