"""Princesse Alice, d'après le dessin : cheveux courts brun-roux en pointes, longue mèche en arc, diadème fin, nœud noir, bandeau sombre à œil rouge,
cape gris-mauve à col montant, empiècement clair, pendentif triangle, robe noire droite évasée au sol (pan central au losange, pans latéraux, long manteau), énormes mains griffues.
Fabrique : python tapes/outils/perso/alice.py [sortie.glb]   (ateliers communs lus dans requiem/outils)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'))
import trait
from patrons import *
from trait import _cub
# poids écrits à la main : att = ('libre', f) avec f(v) -> {os: poids}
_poids = trait.poids
def poids(s, v, f, noms, *a, **k):
    if not callable(noms): return _poids(s, v, f, noms, *a, **k)
    W = np.zeros((len(v), len(s.n)))
    for o, w in noms(np.asarray(v, float)).items(): W[:, s.i(o)] += w
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
trait.poids = poids
# couleurs relevées sur le dessin ; le moteur rend un aplat à 68 % de sa valeur en pleine lumière, CLARTE compense une partie de cette perte
CLARTE = 1.45
CHEV, CHEV2, PEAU, BANDEAU, OEIL, DIAD, NOEUD = '#6c3e3a', '#432c2c', '#c4877a', '#2d1e21', '#a8505c', '#b08b89', '#2d1d20'
CAPE, COLIN, CLAIR, OMBRE, BUSTE = '#513e42', '#372b2d', '#a58985', '#806462', '#32292a'
PAN, COTE, DESSOUS, MANTEAU, FENTE, RUBAN, FIL, FIL2 = '#2f2628', '#2e2526', '#362b2d', '#33292a', '#64534f', '#261d1e', '#684549', '#534144'; FENTE2 = '#4a383b'; OEILP = '#7d4a50'
BRAS, GRIFFE, GRIFFE2 = '#33292a', '#4f3f43', '#443337'; ENCRE = '#1b1314'
chaud = lambda c: '#%02x%02x%02x' % tuple(int(round(int(c[i:i + 2], 16) * k)) for i, k in ((1, 1.04), (3, 1.0), (5, .965)))  # l'ombre du moteur tire vers le violet
_c = lambda *l: [nuance(x, CLARTE) for x in l]
BUSTE = PAN; CHEV, CHEV2, PEAU, BANDEAU, OEIL, DIAD, NOEUD = _c(CHEV, CHEV2, PEAU, BANDEAU, OEIL, DIAD, NOEUD); CAPE, COLIN, CLAIR, OMBRE, BUSTE = _c(CAPE, COLIN, CLAIR, OMBRE, BUSTE); PAN, COTE, DESSOUS, MANTEAU, BUSTE = [chaud(x) for x in (PAN, COTE, DESSOUS, MANTEAU, BUSTE)]; PAN, COTE, DESSOUS, MANTEAU, FENTE, RUBAN, FIL, FIL2 = _c(PAN, COTE, DESSOUS, MANTEAU, FENTE, RUBAN, FIL, FIL2); FENTE2, OEILP = _c(FENTE2, OEILP); BRAS, GRIFFE, GRIFFE2 = [chaud(x) for x in (BRAS, GRIFFE, GRIFFE2)]; BRAS, GRIFFE, GRIFFE2 = _c(BRAS, GRIFFE, GRIFFE2)
k_ = .00381; CX0 = 172  # un pixel du dessin, en mètres ; axe du corps sur le dessin
Y_ = lambda py: (820 - np.asarray(py, float)) * k_
X_ = lambda px: (np.asarray(px, float) - CX0) * k_
h = lambda px, py, z=0.: V3(X_(px), Y_(py), z)  # calque : un point du dessin

def gonfle(nom, poly, ep, place, col, att, pas=.016, dos=.8, vif=1., **k):
    """Lame tranchante calquée : contour 2D (m), bords à épaisseur nulle, arête au milieu ; place(x, y, e) -> points 3D."""
    from scipy.spatial import Delaunay
    p = np.asarray(poly, float); q = np.roll(p, -1, 0); B = np.concatenate([a + (b - a) * np.linspace(0, 1, max(1, int(round(np.linalg.norm(b - a) / pas))), endpoint=False)[:, None] for a, b in zip(p, q)])
    def dist(P): d = q - p; u = np.clip(((P[:, None] - p) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1); return np.linalg.norm(P[:, None] - p - d * u[..., None], axis=-1).min(1)
    def dans(P): x, y = P[:, :1], P[:, 1:]; c = ((p[:, 1] > y) != (q[:, 1] > y)) & (x < (q[:, 0] - p[:, 0]) * (y - p[:, 1]) / np.where(q[:, 1] == p[:, 1], 1e-12, q[:, 1] - p[:, 1]) + p[:, 0]); return c.sum(1) % 2 == 1
    lo, hi = p.min(0), p.max(0); gy = np.arange(lo[1] + pas * .4, hi[1], pas * .87); G = np.array([(x + (i % 2) * pas / 2, y) for i, y in enumerate(gy) for x in np.arange(lo[0] + pas * .3, hi[0], pas)]); G = G[dans(G)] if len(G) else np.zeros((0, 2)); G = G[dist(G) > pas * .42] if len(G) else G
    A = np.concatenate([B, G]); f = Delaunay(A).simplices; c = A[f].mean(1); e1, e2 = A[f[:, 1]] - A[f[:, 0]], A[f[:, 2]] - A[f[:, 0]]; ar = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; g = dans(c) & (np.abs(ar) > 1e-8); f = np.where(ar[:, None] < 0, f[:, ::-1], f)[g]
    d = dist(A); d[:len(B)] = 0; e = ep * (d / max(d.max(), 1e-9)) ** vif; n = len(A); v = np.concatenate([place(A[:, 0], A[:, 1], e), place(A[:, 0], A[:, 1], -e * dos)]); v = np.asarray(v, float); F = np.concatenate([f, f[:, ::-1] + n]); m = Morceau(nom, v, F, None, None, None, col, att, **k); m = oriente(m); m.n = norm_l(m.v, m.f, soude=False); return m

def fabrique():
    s = rig(H=2.235, tete=.323, epaule=.125, hanche=.080, jambe=.500, bras=.480, avant=.425, main=.130, pied=.20, cou=.200); M = []; ny, hy, sy = s.ny, s.hy, s.sy; ch = []; so = {}
    # ── tête inclinée comme sur le dessin : tout est calqué penché, le bandeau descend vers sa droite ──
    R = V3(.150, .168, .150); Hc = V3(X_(176), Y_(275.5), 0); PEN = .235
    tete = boule('tete', Hc, R, PEAU, 'tete', n=24, m=16, deforme=lambda d: np.stack([1 + .03 * np.exp(-((d[:, 1] + .35) / .4) ** 2), np.ones(len(d)), 1 - .04 * np.maximum(d[:, 2], 0) ** 4], 1), plume=.6); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    M.append(boule('oreille', h(216, 285, .066), (.036, .055, .016), PEAU, 'tete', n=14, m=10, rot=rotz(-.20) @ roty(.45), plume=.6, ao=1.4))
    tetebas = ss(Y_(292), Y_(304), tete.v[:, 1]) * (tete.v[:, 2] > -.02); tete.n = nz(tete.n * (1 - tetebas[:, None]) + nz(tete.n + V3(.3, .9, 1.1)) * tetebas[:, None]); tete.ao = 1 + .9 * tetebas
    yb0, yb1 = Y_(252), Y_(299.5); ys = np.linspace(yb0, yb1, 7); q = np.sqrt(np.maximum(1 - ((ys - Hc[1]) / R[1]) ** 2, 0)); kb = [((yb0 - y) / (yb0 - yb1), R[0] * a * 1.04 + .008, R[2] * a * 1.0 + .007) for y, a in zip(ys, q)]
    b = tuyau('bandeau', [(Hc[0], yb0, 0), (Hc[0], yb1, 0)], kb, BANDEAU, 'tete', n=36, anneaux=7, bouts=(False, False), plume=.4); b.v[:, 1] += (b.v[:, 0] - Hc[0]) * PEN; b.face = tete.face; M.append(b)
    # ── cheveux : une calotte lisse, une grande pièce de devant calquée sur le dessin, et des pointes pleines, étagées, qui piquent vers l'extérieur ──
    Pc = V3(X_(173), Y_(272), -.004); RX, RY, RZ = .200, .192, .186; px = lambda *P: [(X_(x), Y_(y)) for x, y in P]
    def zp(x, y): dx, dy = (x - Pc[0]) / RX, (y - Pc[1]) / RY; dy = np.where(dy < 0, dy * .35, dy); r = np.hypot(dx, dy); s_ = np.maximum(r - .8, 0); return Pc[2] + RZ * np.where(r < .8, np.sqrt(np.maximum(1 - np.minimum(r, .8) ** 2, 0)), .6 - 1.1 * .35 * (1 - np.exp(-s_ / .35)) - .23 * s_)
    def sur(x, y, e, dz=0.): q = .002; gx, gy = (zp(x + q, y) - zp(x - q, y)) / 2 / q, (zp(x, y + q) - zp(x, y - q)) / 2 / q; n = nz(np.stack([-gx, -gy, np.ones_like(gx)], -1)); return np.stack([x, y, zp(x, y) + dz], -1) + n * np.asarray(e)[..., None]
    def os_pl(nom, P, n, reg): l = chaine_os(s, nom, 'tete', P, n); ch.append(l); so[l[0]] = dict(raide=reg[0], amorti=reg[1], max=reg[2], poids=reg[3]); return l
    surp = lambda *P: [sur(np.array(X_(x)), np.array(Y_(y)), 0.) for x, y in P]
    ME = [(os_pl('large', surp((112, 284), (100, 303), (87, 321)), 2, (130, 8, .30, .5)), (112, 284), (87, 321), 26), (os_pl('tempe', surp((199, 290), (196, 316), (190, 343)), 2, (120, 8, .30, .5)), (199, 290), (190, 343), 14), (os_pl('aile', surp((226, 252), (257, 253.5)), 1, (150, 9, .26, .5)), (226, 252), (257, 253.5), 16), (os_pl('aile2', surp((226, 278), (250, 299)), 1, (150, 9, .26, .5)), (226, 278), (250, 299), 16)]
    lf = os_pl('fine', [h(108, 243, .045), h(93, 260, .035), h(73, 287, .03)], 2, (130, 8, .30, .4))
    def wch(v):
        x, y = v[:, 0] / k_ + CX0, 820 - v[:, 1] / k_; W = {'tete': np.ones(len(v))}
        for l, r_, t_, lat in ME:
            r_, t_ = np.array(r_, float), np.array(t_, float); d_ = t_ - r_; D = np.hypot(*d_); d_ /= D; u = ((x - r_[0]) * d_[0] + (y - r_[1]) * d_[1]) / D; e = np.abs((x - r_[0]) * d_[1] - (y - r_[1]) * d_[0]); b = ss(-.1, .8, u) * ss(lat * 1.6, lat, e); W['tete'] = W['tete'] - b; z = np.clip(u * len(l) - .5, 0, len(l) - 1)
            for j, o in enumerate(l): W[o] = b * np.clip(1 - np.abs(z - j), 0, 1)
        g = (x < 116) & (y < 262 + (113 - x) * .75); b, z = ss(116, 98, x) * g, ss(100, 82, x); W = {o: w * (1 - g) for o, w in W.items()}; W['tete'] = np.maximum(W['tete'], 0) + g * (1 - b); W[lf[0]], W[lf[1]] = b * (1 - z), b * z; return W
    DEVANT = [(155, 221), (168, 221.5), (180, 223), (193, 226), (205, 230), (214, 236), (224, 243), (235, 248), (246, 251), (258, 253.5), (247, 260), (237, 267), (242, 277), (247, 288), (250.5, 300), (240, 297), (228.5, 297), (222, 285), (218.5, 271), (214.5, 271.5), (211, 284), (209, 297), (207, 312), (199.5, 330), (190, 344), (191, 316), (191.5, 283), (182, 282.5), (173, 284.5), (165, 281.5), (156, 276.5), (149, 270), (143, 277), (136, 284), (136, 298), (121, 307), (106, 314.5), (87, 321.5), (95, 303), (102, 285), (107, 269), (114, 257), (104, 262), (93, 270), (72.5, 287), (84, 270), (95, 257.5), (106, 248), (118, 239), (128, 233), (134, 227.5)]
    M.append(gonfle('cheveux', px(*DEVANT), .017, lambda x, y, e: sur(x, y, e, .004), CHEV, ('libre', wch), pas=.0205, dos=.5, vif=.6, plume=.6, ao=1.25))
    # la mèche fine qui se détache au-dessus du grand pan, séparée de lui par un jour clair
    def wfi(v): x = v[:, 0] / k_ + CX0; b = ss(116, 98, x); z = ss(100, 82, x); return {'tete': 1 - b, lf[0]: b * (1 - z), lf[1]: b * z}
    M.append(gonfle('fine', px((144, 222), (128, 228.5), (113, 237), (101, 247.5), (91, 259), (80, 275), (89, 266), (96, 255), (106, 245.5), (118, 237), (130, 231)), .011, lambda x, y, e: sur(x, y, e, -.006), CHEV, ('libre', wfi), pas=.02, vif=.7, plume=.45, ao=1.3))
    # calotte : un dôme lisse, coupé au-dessus de la frange et des oreilles, plus bas derrière
    AK = [0, 40, 70, 100, 130, 180]; HK = [262, 264, 262, 272, 298, 304]
    def calot(R3, bas, k=1.): 
        def f(A, T): a = np.radians(A); y1 = Y_(bas(np.abs((A + 180) % 360 - 180))); e1 = np.arcsin(np.clip((y1 - Pc[1]) / R3[1], -.98, .98)); e = np.pi / 2 + (e1 - np.pi / 2) * T; rz_ = np.where(np.cos(a) > 0, R3[2], R3[3]); return Pc + np.stack([np.sin(a) * np.cos(e) * R3[0], np.sin(e) * R3[1], np.cos(a) * np.cos(e) * rz_], -1)
        return f
    M += nappe('calotte', calot((.193, .188, .174, .196), lambda a: np.interp(a, AK, HK)), 0, 360, 26, 8, .010, CHEV, 'tete', CHEV2, ferme=True, plume=.45, ao=1.2)
    M += nappe('nuque', calot((.160, .184, .150, .166), lambda a: np.interp(a, [70, 100, 180], [285, 312, 318])), 78, 282, 14, 5, .008, CHEV2, 'tete', plume=.2)
    # pointes de côté et de derrière : (azimut, hauteur de racine, azimut et hauteur de la pointe, portée, demi-largeur, os)
    def pique(az, y0, a1, y1, po, w_, col=CHEV, os_=None, ep=.40, bo=1.10):
        def pt(a, py, f): a = math.radians(a); y = Y_(py); q = math.sqrt(max(1 - ((y - Pc[1]) / .19) ** 2, .10)); rz_ = .174 if math.cos(a) > 0 else .196; return V3(Pc[0] + math.sin(a) * .193 * q * f, y, Pc[2] + math.cos(a) * rz_ * q * f)
        A_ = pt(az, y0, .93); m1 = pt(az + (a1 - az) * .25, y0 + (y1 - y0) * .35, bo); y = Y_(y1); a = math.radians(a1); B_ = V3(Pc[0] + math.sin(a) * .193 * po, y, Pc[2] + math.cos(a) * .196 * po); att = 'tete'
        if os_: l = os_pl(os_, [A_ * .5 + m1 * .5, B_], 1, (170, 11, .18, .5)); att = ('chaine', ['tete', *l])
        M.append(lame('pointe', [A_, m1, m1 * .42 + B_ * .58 + V3(0, .004, 0), B_], [w_ * .8, w_, w_ * .62, 0], ep, ('c', Pc), col, att, n=8, net=.15, c=6, plume=.5, ao=1.25))
    for q in [(112, 246, 118, 268, 1.48, .054), (134, 240, 146, 258, 1.58, .058), (160, 240, 152, 276, 1.52, .060), (184, 238, 198, 262, 1.56, .062), (212, 240, 203, 278, 1.50, .060), (232, 242, 244, 262, 1.62, .058), (256, 246, 264, 268, 1.58, .054),
              (76, 258, 72, 314, .78, .030), (102, 266, 108, 302, 1.36, .050), (124, 268, 134, 300, 1.50, .058, CHEV, 'dos3_'), (148, 270, 158, 318, 1.36, .060, CHEV, 'dos4_'), (172, 270, 170, 306, 1.46, .058, CHEV, 'dos0_'), (194, 270, 186, 326, 1.28, .056), (214, 270, 222, 308, 1.50, .060, CHEV, 'dos1_'), (238, 268, 230, 320, 1.38, .056, CHEV, 'dos2_'), (260, 266, 256, 300, 1.52, .052),
              (128, 294, 136, 326, 1.12, .040, CHEV2), (158, 296, 152, 336, .92, .044, CHEV2), (184, 296, 190, 342, .90, .044, CHEV2), (212, 296, 206, 330, 1.02, .044, CHEV2), (236, 294, 240, 334, 1.06, .040, CHEV2)]: pique(*q)
    # les quelques petites pointes sombres du dessous, calquées
    for P, zz in ([(108, 298), (124, 292), (137, 286), (139, 305), (150, 318), (143, 331), (138, 347.5), (133, 328), (121, 341), (119, 322), (121, 306)], .030), ([(206, 286), (222, 282), (232, 294), (228, 300), (229.5, 313), (233, 328.5), (222, 320), (211, 312.5), (206, 301)], -.020): M.append(gonfle('sombre', px(*P), .016, (lambda zz: lambda x, y, e: np.stack([x, y, zz - .25 * np.abs(x) + e], -1))(zz), CHEV2, 'tete', pas=.02, vif=.7, plume=.5, ao=1.2))
    # l'immense mèche en arc, presque à l'horizontale, finie en pointe très fine
    AR = [(155, 226), (149, 216), (138, 206.5), (122, 199.5), (104, 197), (82, 199.3), (60, 208), (44, 221), (33, 235.5)]; PA = [h(x, y, .012 * i / 8) for i, (x, y) in enumerate(AR)]; la = os_pl('arc', [PA[0], PA[2], PA[4], PA[5], PA[7], PA[8]], 5, (210, 10, .20, .2))
    M.append(lame('arc', PA, [.010, .013, .021, .027, .0275, .021, .0125, .006, 0], .50, (0, 0, 1), CHEV, ('chaine', ['tete', *la]), n=26, net=0, c=8, dos=.9, plume=.6))
    # projection le long de z sur des pièces déjà faites
    def sonde(cibles, z0=.8):
        sc = rs.EmbreeScene(); [TriangleMesh(sc, m.v[m.f].astype('f4')) for m in cibles]
        def Z(x, y, vide=np.nan): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); O = np.stack([x.ravel(), y.ravel(), np.full(x.size, z0)], 1).astype('f4'); d = sc.run(O, np.tile(np.array([0, 0, -1], 'f4'), (x.size, 1)), query='DISTANCE'); return np.where(d < 5, z0 - d, vide).reshape(x.shape)
        return Z
    Zc = sonde([m for m in M if m.nom == 'cheveux'])
    # deux fins traits plats au-dessus de l'œil
    def pinceau(P, l): C = spline(np.array([(*p, 0) for p in P]), 9)[:, :2]; T = nz(np.gradient(C, axis=0)); n = np.stack([-T[:, 1], T[:, 0]], 1); w = l * np.sin(np.linspace(.12, 3.02, 9))[:, None]; return px(*np.concatenate([C + n * w, (C - n * w)[::-1]]))
    for P in ([(166.5, 271), (169.5, 276.5), (176, 281)], [(173.5, 274), (180, 278), (188, 277)]): M.append(decalque('cil', pinceau(P, .85), [m for m in M if m.nom == 'cheveux'], BANDEAU, 'tete', leve=.0015, fin=1))
    # son œil est peint par le visage animé ; la fente qui le coupe et la paupière lourde sont posées sur le bandeau
    for P in ([(173.4, 279), (175.0, 279), (177.3, 299), (175.7, 299)], [(161, 297), (167.5, 292), (174.8, 287.6), (174.6, 279), (160, 284)]): M.append(decalque('fente_oeil', px(*P), [m for m in M if m.nom == 'bandeau'], BANDEAU, 'tete', leve=.0014, fin=2, ao=1.))
    # ── diadème : filigrane fin posé bas sur la chevelure, volutes, petite pointe barrée ──
    def fil(P, r=.0052, n=None, fin=.8):
        P = np.array(P, float); P = spline(np.c_[P, np.zeros(len(P))], len(P) * 2 + 1)[:, :2] if len(P) > 2 else P; x, y = X_(P[:, 0]), Y_(P[:, 1]); by = Y_(np.interp(P[:, 0], [122, 132, 152, 170, 192, 204], [270, 256, 247.5, 244.5, 246, 252])); z = Zc(x, np.minimum(y, by) - .004); z = np.where(np.isnan(z), .1, z) + .005 - .42 * np.maximum(y - by, 0)
        M.append(tuyau('diademe', np.stack([x, y, z], 1), [(0, r * fin, r * fin), (.5, r, r), (1, r * fin, r * fin)], DIAD, 'tete', n=4, anneaux=max(len(P), 3), lisse_chemin=1, net=0, plume=.12, brille=0., devant=(0, .3, 1), ao=1.5))
    fil([(122, 271), (125, 262.5), (132, 255.5), (142, 250.5), (152, 247.3), (170, 244.7), (182, 244.6), (193, 246.2), (204, 252.5)], .0072, 18, .6)
    fil([(149.3, 215.5), (147.8, 225), (146, 235)], n=3); fil([(149.3, 215.5), (153.5, 226), (157.5, 236)], n=3)
    for a, b_ in (((144.5, 223.5), (156.5, 221.5)), ((144.8, 228), (158.5, 225.2)), ((145.5, 232.3), (158.5, 230))): fil([a, b_], .0042, 2, .9)
    fil([(142, 236), (143.5, 233), (147, 233.5), (148.5, 238), (150.5, 243), (153, 247)], .0048, 9); fil([(165, 231), (162, 228.8), (158.5, 230.5), (157.5, 235), (159, 239.5), (164, 241), (169, 237.5), (173, 233.5), (177.5, 232), (181.5, 235), (185, 241), (188, 245)], .0050, 17)
    fil([(153, 247), (155, 240), (158, 236)], .0046, 4); fil([(180.5, 234.5), (180, 244)], .0042, 2); fil([(151, 243), (145, 244), (139, 241.3), (134, 241.8), (131, 246), (131.5, 254)], .0050, 10); fil([(134, 243), (128.5, 246), (126, 251), (127.5, 257)], .0046, 7)
    fil([(187, 243.5), (193, 242), (198, 238.5), (199.3, 235), (197, 233.4), (194.5, 235)], .0048, 9); fil([(199.3, 236), (201, 244), (204, 252.5)], .0046, 4); fil([(122, 271), (121.7, 263), (120.3, 256.5)], .0048, 4); fil([(121.8, 262.5), (124.5, 259.5), (126.8, 254.5)], .0042, 4)
    # ── nœud noir, posé contre la mèche ──
    zn = float(Zc(X_(203), Y_(264))); Xn = nz(V3(1, 0, -.42))
    for P in ([(191.5, 255), (193.5, 268), (200, 282.5), (208.5, 262)], [(206.5, 261.5), (215.5, 246.5), (222.5, 271)]): q = (np.array(px(*P)) - [X_(207), Y_(262)]) * [1.08, 1]; m = extrude('noeud', q, .012, .0005, (V3(X_(207), Y_(262), zn + .011), Xn, (0, 1, 0)), NOEUD, 'tete', plume=.12, ao=1.6); M.append(m)
    # ── buste : losange clair étroit boutonné, corsage noir à deux pointes ──
    ya, yz = 1.815, 1.10; tb = lambda py: (ya - Y_(py)) / (ya - yz); BK = [(0, .052, .050), (tb(351), .098, .066), (tb(362), .124, .084), (tb(384), .136, .104), (tb(410), .132, .102), (tb(450), .124, .088), (tb(482), .142, .096), (tb(515), .160, .114), (1, .168, .126)]
    def surb(x, y): # un point du dessin -> (angle, t) sur le buste
        t = float(tb(y)); K = np.array([q[:3] for q in BK]); rx = np.interp(t, K[:, 0], K[:, 1]); A = np.radians(np.linspace(-90, 90, 181)); q = (np.abs(np.cos(A)) ** 2.1 + np.abs(np.sin(A)) ** 2.1) ** (-1 / 2.1); return float(np.interp(X_(x), np.sin(A) * q * rx, np.degrees(A))), t
    def pb(c):
        c.fond(CLAIR); c.forme([(-200, tb(376)), (-90, tb(376)), surb(127, 377), *[surb(*p) for p in ((133, 383), (142, 390.5), (151, 397), (160, 390.5), (169, 384.5), (174, 381), (179, 379), (184, 381.5), (188, 386), (193, 392), (197.5, 398.5), (199, 392), (201, 388))], (95, tb(392)), (200, tb(392)), (200, 1.1), (-200, 1.1)], BUSTE)
        c.trait([surb(167.5, 351), surb(168, 363), surb(166, 374)], 3.4, OMBRE, (1, .8, .3)); c.forme(cercle(*surb(161, 361), 6.6, 14, .018), OMBRE, True); c.forme(cercle(*surb(154.5, 381.5), 6.6, 14, .018), OMBRE, True)
    M.append(tuyau('buste', [(0, ya, -.010), (0, 1.60, .0), (0, yz, 0)], BK, pb, ['bassin', 'colonne', 'torse'], n=24, anneaux=14, sq=2.1, net=.3, dur=.05, plume=.5))
    M.append(tuyau('tunique', [(0, 1.56, -.012), (0, 1.08, -.012)], [(0, .120, .060), (.4, .172, .066), (1, .20, .10)], MANTEAU, ['bassin', 'colonne', 'torse'], n=16, anneaux=4, plume=0.))
    # ── bras au repos : tout ce qui touche l'épaule est dessiné bras pendants, comme sur le dessin, puis ramené à la pose d'atelier ──
    TH = math.radians(79); ae = s.P['bras_G']; dd = V3(math.cos(TH), -math.sin(TH), 0); Lb = np.linalg.norm(s.P['avant_G'] - ae); ROT = rotz(ANG - TH)  # atelier -> dessin
    if (ROT @ s.d - dd) @ (ROT @ s.d - dd) > 1e-4: ROT = ROT.T
    for g, q in ((1, 'G'), (-1, 'D')): s.os('drape_' + q, 'bras_' + q, ae * [g, 1, 1], ae * [g, 1, 1] + s.d * [g, 1, 1] * .3)
    def ramene(L, wf):
        for m in L:
            W = wf(m.v); T_ = sum(W.values()); A = np.zeros((len(m.v), 3, 3)); t = np.zeros((len(m.v), 3))
            for o, w in W.items():
                w = w / T_; g = -1 if o.endswith('_D') else 1
                if o[:4] in ('drap', 'avan'): S_ = np.diag([g, 1, 1.]); Q = S_ @ ROT @ S_; p0 = ae * [g, 1, 1]; A += w[:, None, None] * Q; t += w[:, None] * (p0 - Q @ p0)
                else: A += w[:, None, None] * np.eye(3)
            m.v = np.linalg.solve(A, (m.v - t)[..., None])[..., 0]; m.att = ('libre', lambda v, W=W: W); m.n = norm_l(m.v, m.f)
        return L
    # ── col ajusté montant jusqu'au menton, et cape à pans droits qui le prolonge ──
    def capew(v):
        x = np.abs(v[:, 0]); y = v[:, 1]; u = ((np.stack([x, y, v[:, 2]], 1) - ae) @ dd) / .425; k = ss(.055, .165, x) * ss(1.83, 1.73, y); f_ = ss(-.12, .20, u); e = k * (1 - f_) * .8; b_ = k - e; c = ss(1.815, 1.88, y) * .8; r = np.maximum(1 - b_ - e - c, 0); G = v[:, 0] > 0; return {'drape_G': b_ * G, 'drape_D': b_ * ~G, 'epaule_G': e * G, 'epaule_D': e * ~G, 'cou': c, 'torse': r}
    CY = Y_([318, 336, 343, 350, 366, 400, 440, 480, 520]); CX = X_([0, 0, 0, 0, 0, 0, 0, 0, 0]) * 0 + np.array([.071, .074, .088, .150, .186, .242, .300, .326, .340]); CZ = np.array([.070, .074, .082, .104, .130, .150, .160, .168, .176]); ordre = lambda y, C: np.interp(-y, -CY, C)
    OA, OY, OY2 = [0, 10, 30, 62, 84, 100, 122, 146, 164, 180], [345, 351, 379, 434, 444, 445, 470, 462, 484, 500], [345, 351, 376, 420, 440, 446, 470, 462, 484, 500]
    def ourlet(A): a = (A + 180) % 360 - 180; return Y_(np.where(a > 0, np.interp(np.abs(a), OA, OY), np.interp(np.abs(a), OA, OY2)))
    AZ = np.array([-180, -172, -164, -155, -146, -134, -122, -111, -100, -92, -84, -73, -62, -51, -40, -30, -20, -10, 0, 10, 20, 30, 40, 51, 62, 73, 84, 92, 100, 111, 122, 134, 146, 155, 164, 172, 180.])
    def cape(I, T): A = np.interp(I, np.arange(len(AZ)), AZ); t = np.radians(A); y0 = Y_(341.); y = y0 + (ourlet(A) - y0) * T; c, sn = np.cos(t), np.sin(t); q = (np.abs(c) ** 2.5 + np.abs(sn) ** 2.5) ** (-1 / 2.5); pl = 1 + .035 * tri((A + 180) / 33.) * ss(.25, 1, T) * (np.abs(A) > 90); return np.stack([sn * q * ordre(y, CX) * pl, y, c * q * ordre(y, CZ) * pl - .006], -1)
    def pca(c): c.fond(CAPE); [c.trait([(i, .30), (i, .7), (i + g * .1, 1.02)], 4.5, nuance(CAPE, .78), (.05, .7, 1)) for i, g in ((2, 1), (34, -1), (6, 0), (30, 0))]
    CAPE_ = nappe('cape', cape, 0, len(AZ) - 1, len(AZ) - 1, 9, .007, pca, 0, nuance(CAPE, .74), ferme=True, plume=.5); SUPPORT = [Morceau(m.nom, m.v.copy(), m.f.copy()) for m in CAPE_]; M += ramene(CAPE_, capew)  # SUPPORT : la cape bras pendants, pour y poser les cordons
    def pcol(c): c.fond(CAPE); c.forme([(-46, -.05), (46, -.05), (-6, .72)], COLIN)
    M.append(tuyau('col', [(X_(172), Y_(321), .0), (X_(172), Y_(331), -.004), (0, Y_(343.5), -.006)], [(0, .066, .066), (.45, .069, .068), (.8, .075, .074), (1, .090, .084)], pcol, ('libre', capew), n=22, anneaux=6, plume=.5, bouts=(True, False)))
    M.append(tuyau('cou', [(0, ny + .05, -.004), (0, sy - .02, -.010)], [(0, .050, .050), (1, .056, .052)], COLIN, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=0.))
    # ── pendentif : cordons qui partent du col, passent sur la cape ; triangle noir, losange rouge fendu ──
    def tissu(ms): # la cape redressée sert de support aux cordons : au ras du cou elle ne bouge pas
        return sonde(ms)
    PX = X_(159); Zb = tissu(SUPPORT + [m for m in M if m.nom in ('buste', 'col')]); pp = V3(PX, Y_(393), 0); pp[2] = float(Zb(pp[0], pp[1])) + .007
    for Q in ([(196.5, 344), (195, 347), (189, 354), (177, 368), (166, 383), (159, 392.5)], [(147, 344), (146, 347), (146, 357), (149, 372), (154, 385), (159, 392.5)]): # ils sortent de derrière le col
        Q = spline(np.array([(*q, 0) for q in Q], float), 15, .6); P = [V3(X_(x), Y_(y), 0) for x, y, _ in Q]; zz = np.nan_to_num(Zb([p[0] for p in P], [p[1] for p in P]), nan=.03); zz[2:] = np.max([zz, np.r_[zz[1:], zz[-1]], np.r_[zz[0], zz[:-1]]], 0)[2:]; P = [p + [0, 0, z + .005] for p, z in zip(P, zz)]; P[0][2] = P[1][2] - .05; M.append(tuyau('cordon', [*P, pp], [(0, .0021, .0021), (1, .0021, .0021)], RUBAN, 'torse', n=4, anneaux=16, plume=.15)); ramene(M[-1:], capew)
    s.os('pendentif', 'torse', pp, pp + [0, -.105, .004]); ch.append(['pendentif']); so['pendentif'] = dict(raide=95, amorti=5, max=.5, poids=1.5)
    def ppen(c): c.fond(RUBAN); c.forme([(.5, .46), (.77, .69), (.5, .92), (.23, .69)], OEILP); c.trait([(.5, .42), (.505, .68), (.5, .96)], 6, RUBAN, (.5, 1, .5))
    M.append(extrude('pendentif', [(0, 0), (-.046, -.103), (.046, -.103)], .012, .004, (pp + [0, .004, .010], (1, 0, 0), (0, 1, .03)), ppen, 'pendentif', plume=.4, ao=1.4))
    # ── manches claires : un pan net, une seule pointe ──
    ex = V3(math.sin(TH), math.cos(TH), 0); ez = V3(0, 0, 1)
    for g, S_ in ((1, 'G'), (-1, 'D')):
        mi = V3(g, 1, 1)
        def manche(A, T): t = np.radians(A); l1 = np.interp(A, [-180, -120, -70, -38, 0, 50, 100, 150, 180], [.42, .42, .455, .505, .455, .42, .41, .42, .42]); l = .055 + (l1 - .055) * T; r = np.interp(l, [0, .10, .30, .55], [.036, .046, .061, .070]); q = (np.abs(np.cos(t)) ** 2.6 + np.abs(np.sin(t)) ** 2.6) ** (-1 / 2.6); return (ae + dd * l[..., None] + ex * (np.sin(t) * r * q)[..., None] + ez * (np.cos(t) * r * q * 1.02)[..., None]) * mi
        def mw(v, mi=mi, S_=S_): u = (v * mi - ae) @ dd / Lb; f_ = .04 * ss(.80, 1.10, u); e = ss(.22, -.10, u) * .8; return {'epaule_' + S_: e, 'drape_' + S_: 1 - e - f_, 'avant_' + S_: f_}
        def pm(c, g=g):
            c.fond(CLAIR if g > 0 else OMBRE)
            if g > 0: c.forme([(-190, -.1), (190, -.1), (190, .4), (70, .42), (30, .52), (-30, .80), (-60, .86), (-190, .6)], OMBRE); c.forme([(16, .80), (27, .74), (30, .82), (22, .93), (14, 1.0), (12, .9)], OMBRE, True)
        M += ramene(nappe('manche_' + S_, manche, -180, 180, 24, 6, .006, pm, 0, OMBRE, ferme=True, plume=.4, ao=1.5), mw)
    # ── avant-bras : minces au coude, évasés jusqu'à la main ; la main continue la manche ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; no = V3(-math.sin(ANG), -math.cos(ANG), 0); La = .480 - .08; tt = lambda l: (l + La) / (La + .500)
    bras = tuyau('bras_G', [a + d * .08, b - d * .03, b + d * .03, w, b + d * .50], [(0, .042, .042), (tt(-.12), .050, .052), (tt(0), .046, .054), (tt(.10), .053, .076), (tt(.28), .054, .096), (tt(.40), .044, .100), (1, .020, .096)], BRAS, ['bras_G', 'avant_G', 'main_G'], n=14, anneaux=18, net=1., dur=.03, plume=.5, sq=2.4); bras.plume = .5 * ss(.34, .16, (bras.v - b) @ d); bras.ao = 1.25; br = reflet(bras); M += [bras, br]
    # griffes calquées : une main par dessin (D levée, G pendante) ; plan (le long du bras, vers le pouce)
    def main(cote, coude, dire, pouce, G):
        mi = V3(1 if cote == 'G' else -1, 1, 1); dire, pouce = nz(np.array(dire, float)), np.array(pouce, float); pouce = nz(pouce - dire * (pouce @ dire))
        for nom, os_, col, z0, arque, ep, P in G:
            q = np.array(P, float) - coude; U = q @ dire * k_; W = q @ pouce * k_
            def place(x, y, e, z0=z0, arque=arque): n_ = z0 * ss(.52, .60, x) + arque * np.maximum(x - .50, 0) ** 1.6; return (b + d * x[:, None] + ez * y[:, None] + no * (n_ + e)[:, None]) * mi
            pal = nom == 'paume'; m = gonfle(nom + '_' + cote, np.stack([U, W], 1), ep, place, col, ['avant_' + cote, 'main_' + cote] if pal else os_ + '_' + cote, pas=.026 if pal else .022, dos=1., vif=.48 if pal else .85, plume=.5, ao=1.35 if pal else 1.7)
            if not pal: # contour qui s'amincit avec la griffe : elle garde sa couleur jusqu'au bout
                e_ = np.linalg.norm(m.v - np.roll(m.v, len(m.v) // 2, 0), axis=1) / 2; lo = np.array([e_[i].max() for i in cKDTree(m.v).query_ball_point(m.v, .035)]); m.plume = .55 * np.clip(lo / (ep * .75), .12, 1)
            else: m.plume = .5 * ss(.46, .54, (m.v * mi - b) @ d)
            M.append(m)
    main('D', (107, 480), (-60, -138), (-90, 40), [
        ('paume', '', BRAS, 0., -.6, .040, [(74, 412), (78, 385), (74.5, 360), (76, 354), (87, 345), (75, 342), (66, 345), (62.5, 342), (61, 333), (54, 339), (48.5, 349), (42.5, 336), (38, 345), (32.5, 335), (21, 351), (23, 367), (31, 388), (46, 408), (62, 426)]),
        ('griffe0', 'doigts', GRIFFE, .008, -.55, .026, [(15.5, 360), (8, 350), (5, 338), (5, 322), (9, 308), (15, 295), (24, 281), (36, 267), (31.5, 285), (29.5, 300), (31, 318), (38, 331), (31, 337), (21, 349)]),
        ('griffe1', 'doigts', GRIFFE, -.004, -.75, .026, [(48.5, 349), (43, 336), (40, 320), (42.5, 311), (57, 302), (76, 295), (103, 289), (90, 299), (79, 312), (71, 325), (62, 334), (55, 341)]),
        ('griffe2', 'doigts', GRIFFE, .004, -.55, .022, [(63.5, 345), (68, 333), (78, 328.5), (90, 324.5), (103, 337), (117.5, 353), (105, 349), (89, 345), (76, 344)]),
        ('pouce', 'pouce', GRIFFE2, .010, -.5, .022, [(6.5, 353), (15, 361.5), (24, 369), (33, 386), (41, 408), (28, 398), (15, 387), (10, 371)])])
    main('G', (232, 474), (6, 138), (138, -6), [
        ('paume', '', BRAS, 0., .2, .040, [(232, 534), (250, 562), (270, 606), (275, 622), (262, 628), (257, 638), (249, 650), (241, 640), (231, 632), (226, 646), (217, 652), (210, 642), (203, 622), (212, 575)]),
        ('griffe0', 'doigts', GRIFFE, .020, .20, .022, [(196.5, 619), (205, 637), (214, 653), (217.5, 664), (223, 676), (232, 691), (243, 706), (226, 694), (212, 682), (200, 669), (197.5, 648)]),
        ('griffe1', 'doigts', GRIFFE2, .013, .20, .024, [(229, 630), (240, 639), (251, 650), (256.5, 662), (265, 679), (283, 703), (264, 694), (245, 684.5), (231, 676), (222.5, 666), (225, 648)]),
        ('griffe2', 'doigts', GRIFFE2, -.024, .10, .022, [(208, 624), (218, 634), (226, 648), (232, 662), (240, 678), (252, 696), (234, 686), (220, 676), (209, 664), (205, 648)]),
        ('pouce', 'pouce', GRIFFE, .008, .20, .022, [(252, 627), (266, 623.5), (281, 620.5), (287, 624), (295.5, 628), (299, 620), (301, 607), (303.5, 614), (304.5, 630), (304.5, 646.5), (288, 648.5), (271, 647), (262, 638)])])
    # ── robe : un anneau de chaînes commun à toutes les couches ; colonne droite jusqu'aux genoux, évasée au sol, traîne pointue à sa gauche ──
    SY = np.array([1.30, 1.15, .95, .75, .58, .42, .28, .14, -.02]); SX = np.array([.152, .188, .216, .236, .268, .322, .385, .445, .492]); ray = lambda y, e=0.: np.interp(-y, -SY, SX) + e; PZ = .80
    AD_, AG_ = np.array([(1.5, 0), (1.30, .070), (.99, .068), (.60, .050), (.47, .050), (.30, .022), (.11, -.020), (-.02, -.036)]).T, np.array([(1.5, 0), (1.30, .015), (.99, .025), (.60, .085), (.47, .100), (.30, .105), (.11, .090), (-.02, .075)]).T
    def cone(A, y, e=0., tr=0., coin=0.):
        t = np.radians(A); r = ray(y, e); f = np.clip(-np.cos(t), 0, 1); q = np.clip((.62 - y) / .62, 0, 1) ** 1.7; r = r + coin * q * np.clip(1 - np.abs(((A + 180) % 360 - 180) - 97) / 34., 0, 1); sn = np.sin(t); aj = np.where(sn < 0, np.interp(-y, -AD_[0], AD_[1]), np.interp(-y, -AG_[0], AG_[1])); return np.stack([sn * r + np.sign(sn) * aj * ss(.42, 1., np.abs(sn)), np.broadcast_to(y, sn.shape), np.cos(t) * r * PZ - tr * f * q], -1)
    GA = np.linspace(-89, 89, 119)
    def ang(px_, py, e=.014): # un point du dessin, en angle sur la robe
        x, y, e = np.broadcast_arrays(np.asarray(X_(px_), float), np.asarray(Y_(py), float), np.asarray(e, float)); return np.array([np.interp(q, cone(GA, np.full(len(GA), w_), e_)[:, 0], GA) for q, w_, e_ in zip(x.ravel(), y.ravel(), e.ravel())]).reshape(x.shape)
    N = 8; ang_ = (np.arange(N) + .5) * 360 / N; YO = np.array([1.00, .70, .38, .075]); noj = []
    for i, q in enumerate(ang_):
        g = 'G' if q < 180 else 'D'; pere = 'bassin'; l = chaine_os(s, f'ju{i}', pere, [cone(np.array(q), np.array(y), .008, .10) for y in YO], 3, '_' + g); noj.append(l); ch.append(l); so[l[0]] = dict(raide=78, amorti=8, max=.46, poids=1.4)
    def rw(v):
        y = v[:, 1]; A = np.degrees(np.arctan2(v[:, 0], v[:, 2] / PZ)) % 360; u = A / (360 / N) - .5; i0 = np.floor(u).astype(int); f = u - i0; f = f * f * (3 - 2 * f); W = {}; ha = ss(1.08, .90, y); to = ss(1.46, 1.62, y); co = ss(1.18, 1.36, y) * (1 - to); W['torse'] = to; W['colonne'] = co; W['bassin'] = (1 - to - co) * (1 - ha); lv = np.interp(-y, -np.array([.85, .54, .22]), [0, 1, 2]); l0 = np.minimum(np.floor(lv), 1).astype(int); fl = lv - l0
        for i in range(N):
            wi = (1 - f) * (i0 % N == i) + f * ((i0 + 1) % N == i)
            for j in range(3): W[noj[i][j]] = ha * wi * ((1 - fl) * (l0 == j) + fl * (l0 + 1 == j))
        return W
    lib = ('libre', rw)
    def dess(A, T): return cone(A, 1.16 + (.024 - 1.16) * T, -.004, .10)
    M += nappe('dessous', dess, 0, 360, 40, 9, 0, lambda c: c.fond(DESSOUS), lib, ferme=True, plume=.4, dens=.4)
    # la robe : deux grands pans d'un seul tenant, du dessous de la cape jusqu'au sol, coupés droit avec des encoches ; tout ce que le dessin y pose (fente claire, pans sombres, lignes brisées) est peint dessus
    fd = lambda y, k=1.: k * 17 * ss(.98, .30, y) - 1.
    def corps_(a_, y, e, tr, coin):
        b_ = cone(a_, np.minimum(y, 1.30), e, tr, coin); t = np.radians(a_); u = ss(1.06, 1.36, y); hx, hz = np.interp(-y, [-1.62, -1.45, -1.30], [.118, .180, .240]), np.interp(-y, [-1.62, -1.45, -1.30], [.076, .088, .108]); H_ = np.stack([np.sin(t) * hx, y, np.cos(t) * hz], -1); r = b_ * (1 - u[..., None]) + H_ * u[..., None]; r[..., 1] = y; return r
    BD = np.array([(440, 146), (484, 146), (560, 139), (590, 135), (640, 130), (690, 122), (735, 113), (775, 110), (800, 115), (826, 122)], float); BG = np.array([(440, 205), (560, 208), (600, 212), (690, 224), (730, 240), (762, 249), (775, 248), (798, 236), (826, 219)], float); SOL = -.004
    def bords(g, y): BO = BG if g > 0 else BD; py = 820 - np.asarray(y, float) / k_; ab = np.abs(ang(np.interp(py, BO[:, 0], BO[:, 1]), py)); ab = np.where(y > 1.31, ab + (78 - ab) * ss(1.31, 1.44, y), ab); return ab, 180 - fd(y, 1. if g > 0 else .8)
    def uang(g, a_, y): ab, fi = bords(g, y); return (a_ - ab) / (fi - ab) * 100
    def upx(g, x, py): return uang(g, np.abs(ang(x, py)), Y_(py))
    def pan_robe(g, U, hem, peindre):
        U = np.array(sorted(U), float); I = np.arange(len(U)); hem = np.array(hem, float)
        def f(A, T): u = np.interp(A, I, U); y = 1.62 + (SOL - 1.62) * T + (np.interp(u, hem[:, 0], hem[:, 1]) - SOL) * ss(.93, 1., T); ab, fi = bords(g, y); return corps_(g * (ab + (fi - ab) * u / 100), y, .013 + .008 * np.clip(u / 20, 0, 1), .17, .150 if g > 0 else 0.)
        ip = lambda u: float(np.interp(u, U, I)); tp_ = lambda py: float((1.62 - Y_(py)) / (1.62 - SOL)); pt = lambda x, py: (ip(float(upx(g, x, py))), tp_(py)); pa = lambda a_, py: (ip(float(uang(g, a_, Y_(py)))), tp_(py)); return nappe('robe_' + 'GD'[g < 0], f, 0, len(U) - 1, len(U) - 1, 17, .008, lambda c: peindre(c, pt, pa, tp_), lib, COTE, plume=.45, dens=.75, ao=1.12)
    def dens_(P, n=6): return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for (x0, y0), (x1, y1) in zip(P, P[1:]) for i in range(n)] + [P[-1]]
    ZG = [(104.5, 606), (103.5, 654), (97.5, 664), (99, 670), (95.5, 674), (87, 680), (82, 700), (71, 745), (61, 788), (58, 797), (64, 803), (61, 811), (62.5, 822)]; ZD = [(256, 672), (266, 700), (276, 735), (281, 765), (278.5, 772), (289, 779), (286, 786), (291, 796), (292, 822)]
    def ppD(c, pt, pa, tp_):
        c.fond(MANTEAU); c.forme([pt(*p) for p in dens_([(143, 484), (135, 503), (126, 530), (119, 562), (113, 592), (122, 586), (128, 576), (136, 572), (141, 520), (143, 484)])], FENTE); c.forme([pt(*p) for p in dens_([(121.5, 550), (125, 548), (138.5, 566), (137, 575), (128, 578), (122, 588), (112.5, 594), (117, 572), (121.5, 550)])], FENTE2)
        c.forme([(-1, tp_(571)), pt(136, 573), pt(128, 578), pt(113.5, 591), pt(104.5, 604), pt(103.5, 654), pt(97, 666), pt(86, 676), pa(84, 678), pa(92, 684), pa(97, 700), pa(104, 740), pa(107, 830), (-1, 1.05)], COTE); c.ligne([pt(*p) for p in dens_(ZG, 4)], 5.5, FIL2); c.ligne([pt(104.5, 606), pt(113.5, 592), pt(127, 579)], 3, FIL2)
        c.ligne([pa(88, 676), pa(95, 684), pa(100, 700), pa(108, 744), pa(105, 752), pa(112, 758), pa(111, 800), pa(113, 830)], 5.5, FIL2)
        for q, r_ in ((128, 136), (150, 158)): c.trait([pa(q, 520), pa(q + 1, 650), pa(r_, 830)], 6, COTE, (.05, .6, 1))
        c.ligne([(len(UD) - 2.0, tp_(560)), (len(UD) - 2.1, tp_(690)), (len(UD) - 2.5, tp_(698)), (len(UD) - 2.15, tp_(706)), (len(UD) - 2.4, tp_(830))], 5, FIL2)
    def ppG(c, pt, pa, tp_):
        c.fond(MANTEAU); c.forme([(-1, tp_(598)), pt(214, 600), pt(236, 606), pt(262, 650), pt(276, 690), pt(290, 735), pt(297, 775), pt(299, 830), (-1, 1.05)], COTE); c.ligne([pt(*p) for p in dens_(ZD, 4)], 5.5, FIL2)
        for q, r_ in ((98, 104), (122, 132), (148, 156)): c.trait([pa(q, 560), pa(q + 1, 680), pa(r_, 830)], 6, COTE, (.05, .6, 1))
        c.ligne([(len(UG) - 2.0, tp_(560)), (len(UG) - 2.1, tp_(710)), (len(UG) - 2.5, tp_(718)), (len(UG) - 2.15, tp_(726)), (len(UG) - 2.4, tp_(830))], 5, FIL2)
    n1, n2 = float(upx(1, 294.5, 818)), float(upx(1, 309, 818)); UD = [0, 3, 8, 14, 20, 26, 32, 37, 42, 47, 51.5, 51.8, 53.2, 53.5, 59, 65, 71, 77, 83, 88, 92, 96, 100]; UG = [0, n1 * .2, n1 * .4, n1 * .6, n1 * .8, n1 - .9, n1 - .7, n1 + .7, n1 + .9, n2, n2 + .2, n2 + 4, n2 + 9, n2 + 15, n2 + 21, n2 + 27, n2 + 33, 74, 74.3, 75.8, 76.1, 83, 88, 92, 96, 100]; UG = sorted(set(UG))
    M += pan_robe(-1, UD, [(0, SOL), (51.5, SOL), (51.8, .060), (53.2, .060), (53.5, .004), (86, .016), (100, .10)], ppD); M += pan_robe(1, UG, [(0, SOL), (n1 - .9, SOL), (n1 - .7, .055), (n1 + .7, .055), (n1 + .9, SOL), (n2, SOL), (n2 + .2, .022), (74, .012), (74.3, .06), (75.8, .06), (76.1, .010), (86, .016), (100, .10)], ppG)
    # dans le dos, sous la fente : une langue sombre en pointe, au losange, réponse du pan de devant
    def lan(A, T): py = 545 + (782 - 545) * T; l = np.interp(T, [0, .55, .8, 1], [.05, .125, .115, .003]); return cone(180 + np.degrees(np.arcsin(np.clip(A * l / ray(Y_(py), .012), -.9, .9))), Y_(py), .010, .135)
    def plan(c): c.fond(PAN); c.ligne([(0, .46), (-.42, .66), (0, .86), (.42, .66), (0, .46)], 6, FIL); c.ligne([(-.42, .66), (.42, .66)], 6, FIL); c.ligne([(-.86, .60), (-.86, .78), (0, .955), (.86, .78), (.86, .60)], 6, FIL)
    M += nappe('langue', lan, -1, 1, 8, 9, 0, plan, lib, plume=.4, dens=.8)
    # pan central : pointe basse, losange élancé et double trait en V
    ZB = sonde([m for m in M if m.nom == 'buste']); LY, LL = Y_([440, 482, 560, 620, 668, 748]), np.array([.098, .118, .146, .162, .170, .003]); XC = X_(175)
    larg = lambda y: np.interp(-y, -LY, LL)
    def pan(A, T): y = 1.36 + (Y_(748) - 1.36) * T; e = .008 + .018 * ss(1.34, 1.05, y); x = np.interp(y, [.3, .9, 1.36], [XC, XC * .7, 0]) + A * larg(y); P = cone(ang(x / k_ + CX0, 820 - y / k_, e), y, e); k = ss(1.14, 1.32, y); P[..., 2] = P[..., 2] * (1 - k) + (np.nan_to_num(ZB(x, y), nan=.07) + .004) * k; return P
    def ppa(c):
        tpan = lambda y: float((1.36 - Y_(y)) / (1.36 - Y_(748))); c.fond(PAN); cv_ = lambda x, y: ((X_(x) - np.interp(Y_(y), [.3, .9, 1.36], [XC, XC * .7, 0])) / float(larg(Y_(y))), (1.36 - Y_(y)) / (1.36 - Y_(748)))
        L_ = lambda *P: c.ligne([cv_(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * i / 8) for (x0, y0), (x1, y1) in zip(P, P[1:]) for i in range(9)], 7.2, FIL)
        L_((125.5, 634), (149, 676), (172, 715), (206, 670)); L_((171, 585), (146.5, 645), (173, 695), (193, 639), (171, 585)); L_((146.5, 645), (193, 639)); c.trait([(.93, tpan(488)), (.945, tpan(520)), (.95, tpan(560)), (.955, tpan(612))], 5, FENTE, (.2, 1, .8, .1))
    M += nappe('pan', pan, -1, 1, 12, 15, .006, ppa, lib, COTE, plume=.5, dens=1.1)
    # court pan sombre qui sort sous la main
    def rub(A, T): u = A * .5 + .5; hx = 210 + 20 * u; hyy = 680 + 14 * u; bx = 189 + 22 * u; by = 725 + 16 * u; return cone(ang(hx + (bx - hx) * T, hyy + (by - hyy) * T), Y_(hyy + (by - hyy) * T), .030 + .006 * T)
    M += nappe('ruban', rub, -1, 1, 3, 4, .006, RUBAN, lib, plume=.5)
    for m in M:
        if m.nom.split('_')[0] in ('pan', 'dessous', 'robe') and not m.nom.endswith('_dbl'): y0 = m.v[:, 1].max(); m.plume = m.plume * ss(y0 - .02, y0 - .22, m.v[:, 1])
        if m.nom in ('robe_G', 'robe_D'): m.plume = m.plume * (1 - ss(.80, 1.0, m.v[:, 1]) * (m.v[:, 2] > 0) * (np.abs(m.v[:, 0]) < .19))
    # ceinture : chevron clair et mince
    BZ = sonde([m for m in M if m.nom in ('buste', 'pan', 'robe_G', 'robe_D')]); sch = lambda x, y: np.stack([x, y, np.nan_to_num(BZ(x, y), nan=.10) + .012], -1); cv = [(-.092, Y_(458)), (-.062, Y_(455)), (0, Y_(479)), (.074, Y_(452)), (.098, Y_(461)), (0, Y_(497))]; cv = [(-.088, Y_(460)), (-.074, Y_(452)), (.004, Y_(479)), (.080, Y_(450)), (.098, Y_(459)), (0, Y_(497))]
    va, fa = [], []
    for A0, A1, B1, B0 in ((0, 5, 2, 1), (5, 4, 3, 2)):
        for i in range(6): t = i / 5; p0 = np.array(cv[A0]) * (1 - t) + np.array(cv[A1]) * t; p1 = np.array(cv[B0]) * (1 - t) + np.array(cv[B1]) * t; va += [sch(*p0), sch(*p1)]
        k0 = len(va) - 12; fa += [q for i in range(5) for q in ((k0 + 2 * i, k0 + 2 * i + 2, k0 + 2 * i + 3), (k0 + 2 * i, k0 + 2 * i + 3, k0 + 2 * i + 1))]
    va = np.array(va); fa = np.array(fa); nn = norm_l(va, fa); fa = fa if nn[:, 2].sum() > 0 else fa[:, ::-1]; M.append(Morceau('chevron', va, fa, norm_l(va, fa), None, None, CLAIR, lib, 0.))
    # pas de jambes ni de souliers : le dessin n'en montre pas, la robe va jusqu'au sol (les os restent, la danse s'en sert)
    # ── visage : un seul œil, rouge, mince et las, ouvert dans le bandeau ; pas de bouche ──
    V_ = dict(trait=OEIL, peau=PEAU, oeil=dict(x=.053, y=.684, l=.155, h=.082, t=.0022, rot=-.46, blanc=OEIL, iris=OEIL, pupille=BANDEAU, forme='fente', rx=.05, ry=.05, repos=.37, queue=.0, inc=.0, vers=.0, iy=-.1, pli=0, ombre=0), oeilD=dict(non=1), base=dict(bas=.60), bouche=dict(x=0, y=.86, l=.05, t=.008, non=1), marques=[])
    return s, M, dict(nom='Alice', visage=V_, chaines=ch, souples=so, encre=ENCRE)

if __name__ == '__main__':
    s, M, x = fabrique(); d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'res', 'perso', 'alice.glb')
    if os.environ.get('TRIS'): import collections; c = collections.Counter(); [c.update({m.nom.rstrip('0123456789'): len(m.f)}) for m in M]; print(c.most_common(40))
    assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, d, 2048, ENCRE)
