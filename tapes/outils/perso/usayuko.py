"""Usayuko, d'après son dessin : tentacules prune anguleux à revers blanc, bandeau kaki, un seul grand œil en biais, l'autre barré de cicatrices, col roulé jusqu'au menton, carrure large, mains bandées, rubans ocre, énormes baskets.
Fabrique : python tapes/outils/perso/usayuko.py [sortie.glb]"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_quatre import *
from outils_quatre import chaine_os as _chaine
from lysia import plateforme  # requiem
def chaine_os(s, nom, pts, pere='tete'): return _chaine(s, nom, pere, pts, len(pts) - 1)
ENCRE = '#1a1130'; TENT, TENT2, REVERS, PEAU, KAKI, ROUGE, COTE, CHEM, CHEM2, TROU, CEINT, PANT, OCRE, ORANGE, METAL, BLANC, VERT, BRUN = '#702b7c', '#4a1d5e', '#f4eafc', '#ab8ae4', '#66795a', '#7e2a3a', '#8c303c', '#a282dc', '#8078cc', '#6f5fb4', '#3c3365', '#4d3f60', '#f0bd63', '#d8622f', '#9285ad', '#efe9fb', '#458044', '#a33d33'
def bandage(fond='#e4dcf4', enc='#2a2146'):
    """Paume : bandes larges croisées. Doigts : tours serrés en chevrons."""
    def p(c):
        c.fond(fond)
        for i in range(5): u = -.05 + i * .24; c.ligne([(-180, u), (-60, u + .16), (60, u - .02), (180, u + .14)], 4, enc)
        for i in range(3): u = .10 + i * .30; c.ligne([(-180, u + .16), (0, u - .06), (180, u + .10)], 3.4, enc)
    def d(c):
        c.fond(fond)
        for i in range(8): u = .06 + i * .13; [c.ligne([(a - 45, u), (a, u + .055), (a + 45, u)], 3., enc) for a in range(-180, 181, 90)]
    return p, d
def ruban(nom, Q, U, w, N, peint, att, ep=.010, div=3, biais=.6, plume=.9, feuille='ruban'):
    """Ruban plié : la largeur garde sa direction U, chaque pli est une cassure franche ; bout coupé en biais."""
    Q = np.asarray(Q, float); U, N = nz(U), nz(N); m = len(Q); us = np.linspace(0, m - 1, (m - 1) * div + 1); C = np.stack([np.interp(us, np.arange(m), Q[:, i]) for i in range(3)], 1); W = np.interp(us, np.arange(m), w); T = nz(Q[-1] - Q[-2]); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; D /= D[-1]; v, uv = [], []
    for i in range(len(us)):
        k = max(0, us[i] - (m - 2)) ; b = T * biais * W[i] * k
        for x, z, a in ((1, .5, 0), (1, -.5, 0), (-1, -.5, 1), (-1, .5, 1)): v.append(C[i] + U * x * W[i] + N * z * ep + b * x); uv.append((a, D[i]))
    f = []
    for i in range(len(us) - 1):
        for j in range(4): a, b, c, d = i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4; f += [(a, b, c), (a, c, d)]
    e = (len(us) - 1) * 4; f += [(0, 1, 2), (0, 2, 3), (e, e + 2, e + 1), (e, e + 3, e + 2)]; L = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); v = np.array(v); f = np.array(f); tri = v[f]; M = Morceau(nom, tri.reshape(-1, 3), np.arange(len(f) * 3), None, np.array(uv)[f].reshape(-1, 2), (max(w) * 2, L), peint, att, a=(0, 1), feuille=feuille, plume=plume); oriente(M); M.n = np.repeat(nz(np.cross(M.v[M.f[:, 1]] - M.v[M.f[:, 0]], M.v[M.f[:, 2]] - M.v[M.f[:, 0]])), 3, 0) if (M.f == np.arange(len(f) * 3).reshape(-1, 3)).all() else norm_l(M.v, M.f, False); return M
def fabrique():
    s = rig(H=2.06, tete=.322, epaule=.232, hanche=.110, jambe=.535, bras=.305, avant=.270, main=.122, pied=.27, cou=.070); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .160, .004); R = V3(.162, .160, .156); chs = []; sou = {}
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    # ── tête flottante ──
    TT = tete_ronde(Hc, R, PEAU, .55, .02, pointu=.40, bas=1.16); M.append(TT)
    # ── bandeau ──
    bd = [(y, float(np.sqrt(max(0, 1 - ((y - Hc[1]) / (R[1] * 1.17)) ** 2)))) for y in np.linspace(Hc[1] + .158, Hc[1] + .082, 6)]
    m = tuyau('bandeau', [(0, bd[0][0], Hc[2]), (0, bd[-1][0], Hc[2])], [((bd[0][0] - y) / (bd[0][0] - bd[-1][0]), k * R[0] + .004, k * R[2] + .004) for y, k in bd], lambda c: (c.fond(KAKI), c.ligne([(-180, .955), (180, .955)], 6), c.trait([(-40, .3), (-12, .22), (14, .28)], 3)), 'tete', n=28, anneaux=6, net=1); m.v = (m.v - Hc) @ rotz(math.radians(6)).T + Hc; m.n = norm_l(m.v, m.f); M.append(m)
    # ── tentacules ──
    def pt(c):
        c.fond(TENT); c.degrade(.45, 1., TENT2, 0., 1.)
        c.forme([(180, -.05), (366, -.05), (366, 1.05), (180, 1.05)], '#3d1850'); W_ = [(366, .40), (338, .46), (330, .56), (342, .68), (334, .78), (366, .92)]; c.forme(W_, REVERS); c.ligne(W_, 5)
        c.trait([(118, .10), (112, .40), (104, .62)], 5, ENCRE, (.1, 1, .1)); c.trait([(250, .1), (240, .8)], 4)
    uni = lambda c: (c.fond(TENT), c.trait([(70, .15), (84, .5), (78, .85)], 4, ENCRE, (.1, 1, .1)))
    def tent(nom, P, w, i0=None, n=12, ep=.44, net=.55, fin=None, **k):
        att = 'tete'
        if i0 is not None: a = chaine_os(s, 'tt_' + nom, P[i0:]); chs.append(a); sou[a[0]] = dict(raide=80, amorti=6, max=.5, poids=.6); att = ('chaine', ['tete', *a])
        M.append(lame('tent_' + nom, P, w, ep, ('c', Hc - [0, .02, .02]) if fin is None else fin, uni if nom.startswith('sommet') else pt, att, n=n, net=net, feuille='sommet' if nom.startswith('sommet') else 'tentacule', **k))
    M.append(boule('calotte', Hc + [0, .014, -.012], R * [1.07, 1.10, 1.10], TENT, 'tete', n=20, m=12, deforme=lambda d: 1 - .20 * ss(.0, .16, d[:, 2] - .10 - .80 * np.maximum(d[:, 1], 0) ** 1.5 + .35 * np.maximum(-d[:, 1], 0))))
    for az, w in ((105, .085), (-105, .085), (180, .090)): tent('sommet%d' % az, [tp(az, 90, 1.16), tp(az, 72, 1.36), tp(az, 56, 1.40 - .16 * (abs(az) < 60)), tp(az, 48 + 14 * (abs(az) < 60), 1.28)], [.040, w, w * .95, .014], n=8, net=.8)
    # tour du visage, relevé sur le dessin (tête agrandie deux fois, redressée de 7 degrés)
    K = .00072; D0 = releve(462, 420, K, Hc); ca, sa = math.cos(math.radians(-7)), math.sin(math.radians(-7)); D = lambda P: (D0(P) - Hc[:2]) @ np.array([[ca, sa], [-sa, ca]]) + Hc[:2]
    dev = casque(Hc, R[0] * 1.24, R[1] * 1.30, R[2] * 1.24)
    def pan(nom, px, z0, T, blancs=(), traits=(), os_=None, **k_):
        blancs = [amincit(b, .72) for b in blancs]; P = D(px); q = plan(P, D); att = 'tete'
        if os_: a = chaine_os(s, 'tt_' + nom, [V3(*p, float(z0(np.array([p[0]]), np.array([p[1]]))[0])) for p in D(os_)]); chs.append(a); sou[a[0]] = dict(raide=130, amorti=8, max=.45, poids=.3); att = ('chaine', ['tete', *a])
        M.append(galbe('pan_' + nom, P, z0, T, lambda c: (c.fond(TENT), [(c.forme(q(b), REVERS), c.ligne([*q(b), q(b)[0]], 3.6)) for b in blancs], [c.trait(q(t), 5, ENCRE, (1, .9, .2)) for t in traits]), att, **{**dict(pas=.0185, larg=.030, lisse=True, vif=26, plume=1.2, arete=.0, plat=.55), **k_}))
    pan('crete', [(150, 196), (212, 112), (250, 106), (302, 62), (345, 76), (432, 42), (505, 40), (640, 62), (610, 170), (560, 200), (500, 196), (430, 190), (392, 200), (330, 212), (286, 226), (210, 240)], lambda x, y: dev(x, y) * .92 + .004, 0.034, (), [[(214, 114), (262, 140), (288, 198)], [(346, 78), (382, 120), (390, 180)], [(560, 62), (440, 110), (400, 172)]])
    pan('g3', [(150, 190), (108, 190), (88, 420), (110, 640), (152, 800), (235, 770), (320, 742), (290, 640), (230, 420)], lambda x, y: .020 - .10 * np.clip(Hc[1] - y - .1, 0, 1), .030, (), [[(190, 420), (205, 600), (238, 760)]], [(130, 400), (150, 600), (190, 770)])
    pan('g2', [(215, 185), (128, 186), (106, 300), (138, 430), (186, 600), (302, 690), (312, 640), (282, 560), (232, 500), (222, 420)], lambda x, y: dev(x, y) * .75 + .034, .018, [[(206, 440), (204, 545), (246, 610), (298, 684), (306, 640), (278, 566), (226, 500)]], (), [(170, 430), (200, 560), (300, 680)])
    pan('g1', [(210, 190), (190, 290), (194, 380), (212, 442), (288, 480), (326, 480), (276, 418), (254, 340), (246, 240), (286, 196)], lambda x, y: dev(x, y) + .026, .010, [[(240, 206), (224, 330), (244, 424), (288, 482), (330, 484), (280, 418), (260, 340), (252, 250)]])
    pan('d4', [(560, 70), (655, 64), (762, 200), (916, 540), (918, 646), (850, 616), (770, 400), (680, 240)], lambda x, y: .010 - .08 * np.clip(Hc[1] - y, 0, 1), .034, (), (), [(740, 300), (830, 500), (900, 640)])
    pan('d2', [(590, 130), (640, 160), (700, 260), (764, 380), (716, 500), (634, 562), (650, 500), (712, 424), (664, 330), (620, 240)], lambda x, y: dev(x, y) * .85 + .016, .026, [[(650, 316), (656, 400), (626, 566), (700, 512), (732, 424)]])
    pan('d1', [(388, 176), (420, 130), (500, 82), (584, 128), (640, 196), (700, 290), (648, 362), (626, 354), (630, 310), (560, 232), (474, 156), (420, 160)], lambda x, y: dev(x, y) + .014, .013, [[(460, 146), (520, 176), (584, 236), (654, 306), (648, 362), (628, 353), (616, 296), (536, 244)]])
    # la longue lanière de devant : tempe, épaule, poitrine, bout en crochet
    LG = [(690, 330), (766, 370), (782, 500), (812, 610), (768, 760), (706, 900), (676, 1040), (694, 1160), (738, 1270), (786, 1310), (836, 1270), (832, 1330), (772, 1384), (694, 1350), (632, 1250), (590, 1130), (572, 1000), (602, 870), (662, 740), (702, 620), (700, 516), (706, 440)]
    pan('long', LG, lambda x, y: np.interp(Hc[1] - y, [-.05, .10, .20, .32, .42, .70], [.055, .050, .105, .172, .176, .172]), .026, [[(664, 1044), (646, 1090), (700, 1250), (746, 1338), (780, 1328), (742, 1286), (700, 1160)]], [[(742, 620), (650, 820), (590, 960)]], [(740, 420), (770, 600), (650, 860), (610, 1030), (660, 1240), (760, 1345)])
    Q = lambda x, y, z: V3(x * 1.16, ny + (y - 1.5) * 1.02, z * 1.06)
    tent('devD', [tp(-70, 66, 1.10), tp(-84, 40, 1.36), tp(-86, 6, 1.46), Q(-.225, 1.50, .000), Q(-.235, 1.38, .070), Q(-.180, 1.24, .140), Q(-.205, 1.12, .165)], [.040, .058, .060, .058, .054, .040, 0], 3, n=15, net=.2, fin=('c', Hc - [0, .20, .10]))
    for g, S in ((1, 'G'), (-1, 'D')):
        tent('c1' + S, [tp(98 * g, 74, 1.02), tp(98 * g, 46, 1.35), tp(98 * g, 8, 1.50), Q(.232 * g, 1.52, -.075), Q(.246 * g, 1.36, -.160), Q(.255 * g, 1.16, -.205), Q(.285 * g, 1.00, -.215), Q(.330 * g, .90, -.190)], [.044, .068, .072, .070, .066, .058, .042, 0], 3, n=16, net=.1, fin=('c', V3(0, 1.4, .05)))
    LL = [(66, -.02, 1.10), (78, -.40, 1.36), (92, -.24, 1.42), (106, -.74, 1.86), (122, -.46, 1.62), (137, -.96, 1.92), (152, -.60, 1.62), (167, -1.10, 1.78), (181, -.66, 1.60), (196, -1.02, 1.80), (210, -.60, 1.62), (225, -.90, 1.94), (239, -.46, 1.62), (254, -.80, 1.86), (268, -.24, 1.42), (282, -.44, 1.36), (294, -.02, 1.10)]
    K_ = dict(k0=1.11, k=1.34, haut=5., nt=13, creux=.19, tuck=.0, ep=.022, sup=1.3, plume=1.1, dens=.42); _, f_ = chevelure('dos', Hc, R, LL, TENT, 'tete', **K_); a_ = ['tete', 'torse']
    for i in (3, 5, 7, 9, 11, 13): l = chaine_os(s, f'tt_dos{i}_', [f_(2 * i, u) for u in (.50, .67, .84, 1)], 'torse'); chs.append(l); sou[l[0]] = dict(raide=120, amorti=8, max=.22, poids=.15); a_ += l
    def pdo(c): chev_peint(TENT, 9, ENCRE, 15, .20)(c); c.degrade(.55, 1., TENT2, 0., .85); [c.trait([(i * 4 + 2 + o, .30), (i * 4 + 2 - o * .5, .62), (i * 4 + 2 + o * .2, .9)], 9, ENCRE, (.1, 1, .1)) for i, o in enumerate((.6, -.5, .5, -.4, .5, -.6, .4, -.5))]
    M += chevelure('dos', Hc, R, LL, pdo, ('chaine', a_), **K_)[0]
    # ── col roulé ──
    def pc(c):
        c.fond(COTE); c.bande(-.1, .07, '#3d1526')
        for i in range(13): a = -180 + i * 360 / 13; c.ligne([(a, .08), (a + 3, .94)], 8)
        c.ligne([(-180, .97), (180, .97)], 7)
    M.append(tuyau('col', [(0, ny + .052, .004), (0, sy - .040, -.008)], [(0, .100, .104), (.08, .117, .120), (.55, .126, .122), (1, .128, .114)], pc, ['cou', 'torse'], n=26, anneaux=5, net=1, dur=.02, bouts=(False, False)))
    def pr(c):
        c.fond(ROUGE); c.trait([(-44, .375), (-30, .355), (4, .350), (20, .365)], 9, plein=(1, .7, .6, .15)); c.trait([(-34, .56), (-6, .60)], 5); c.trait([(-58, .46), (-46, .62), (-52, .74)], 5); c.trait([(62, .40), (50, .56), (54, .70)], 5); c.trait([(-30, .92), (4, .86), (34, .90)], 5); c.trait([(-14, .13), (-4, .20)], 5); c.trait([(28, .74), (48, .66)], 4.4)
        for g in (1, -1): c.trait([(g * 96, .22), (g * 92, .6), (g * 95, 1)], 5); c.trait([(g * 176, .30), (g * 140, .36)], 5); c.trait([(g * 172, .72), (g * 144, .64)], 5)
        c.trait([(150, .5), (180, .54)], 5); c.trait([(-180, .54), (-160, .52)], 4)
    M.append(tuyau('pull', [(0, sy - .022, -.012), (0, hy + .050, 0)], [(0, .122, .100), (.035, .212, .118), (.085, .256, .132), (.27, .238, .152), (.36, .216, .144), (.66, .162, .120), (1, .150, .114)], pr, ['bassin', 'colonne', 'torse'], n=26, anneaux=14, sq=2.5, net=.6, dur=.055, bouts=(False, True)))
    # ── manches de chemise déchirées ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; P = [a - d * .030 + [0, -.006, 0], a + [0, -.004, 0], b, w - d * .006]
    def etoile(c, x, y, rx, ry, col, k=7, ph=.3, trait=3.6): c.forme([(x + math.cos(ph + i * math.pi / k) * rx * (1 if i % 2 == 0 else .45), y + math.sin(ph + i * math.pi / k) * ry * (1 if i % 2 == 0 else .45)) for i in range(2 * k)], col, trait=trait)
    def pm(c, col=CHEM):
        c.fond(col); c.degrade(.55, 1., nuance(col, .84), 0., .9)
        for A in (0, 180, -180):
            c.trait([(A - 20, .10), (A - 34, .26), (A - 30, .38)], 4.6, TROU); c.trait([(A + 36, .12), (A + 10, .34)], 4.6, TROU); c.trait([(A - 6, .20), (A - 12, .40)], 4.2, TROU)
            for i in range(4): c.trait([(A - 44 + i * 9, .62 + i * .07), (A - 4 + i * 8, .58 + i * .07), (A + 14 + i * 6, .54 + i * .075)], 4.4, TROU, (.1, 1, .1))
            c.trait([(A + 44, .47), (A + 14, .52), (A + 2, .60)], 5.4)
        def dechire(x, y, k=1.): c.forme([(x - 44 * k, y + .060 * k), (x - 20 * k, y + .006 * k), (x - 12 * k, y + .012 * k), (x + 4 * k, y - .034 * k), (x + 12 * k, y - .024 * k), (x + 42 * k, y - .070 * k), (x + 26 * k, y - .006 * k), (x + 14 * k, y + .002 * k), (x + 2 * k, y + .044 * k), (x - 8 * k, y + .030 * k)], TROU, trait=5); c.trait([(x - 20 * k, y + .02 * k), (x + 6 * k, y - .03 * k)], 5, '#4a4080')
        dechire(40, .55, 1.15); dechire(-120, .72, .8); c.forme([(-22, .215), (-12, .205), (-6, .222), (-14, .240), (-24, .234)], '#3c3270', trait=4); c.trait([(60, .16), (30, .20), (22, .27)], 8, ENCRE, (.3, 1, .4)); c.trait([(4, .345), (16, .33)], 7, ENCRE, (.6, 1, .4))
        c.trait([(86, .18), (94, .30), (88, .40)], 5)
    m = tuyau('manche_G', P, [(0, .066, .074), (.06, .100, .102), (.15, .108, .106), (.24, .092, .090), (.34, .106, .100), (.42, .098, .092), (.49, .070, .072), (.54, .082, .078), (.63, .104, .096), (.72, .098, .088), (.84, .070, .068), (.95, .058, .056), (1, .050, .049)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=19, net=.85, dur=.022); plis3d(m, [(-40, .20, 50, .27, .012, .022), (140, .20, 220, .27, .012, .022), (-20, .44, 60, .50, .014, .020), (110, .50, 230, .47, .014, .020), (30, .58, 70, .74, .010, .020), (-60, .56, -20, .72, .010, .020)]); q = m.uv[:, 0]; m.v += d * ((m.uv[:, 1] > .97) * .010 * np.sign(np.sin(q * 2 * np.pi * 6)))[:, None]; m.n = norm_l(m.v, m.f); m2 = reflet(m, 'manche_D'); m.peint = lambda c: pm(c, CHEM2); M += [m, m2]
    M += mains_dessin(s, *bandage(), larg=1.22, gros=1.55, long=.86, courbe=1.18, pointe=.95, ecart=.2, pouce=.9)
    m = tuyau('bandes_G', [w - d * .040, w + d * .040], [(0, .046, .046), (.5, .050, .048), (1, .046, .048)], lambda c: (c.fond('#dcd4ee'), [c.ligne([(-200 + i * 60, -.05), (-130 + i * 60, 1.05)], 2.6, '#2a2146') for i in range(7)], [c.ligne([(-170 + i * 90, 1.05), (-120 + i * 90, -.05)], 2.2, '#2a2146') for i in range(4)]), ['avant_G', 'main_G'], n=14, anneaux=4, net=1, plume=.7); M += [m, reflet(m)]
    # bracelet clouté (poignet gauche)
    o = w - d * .020; M.append(tuyau('bracelet', [o - d * .034, o + d * .034], [(0, .062, .062), (.1, .071, .071), (.9, .071, .071), (1, .060, .060)], lambda c: (c.fond(BRUN), c.bande(.26, .74, VERT), c.bande(.42, .58, OCRE), c.ligne([(-180, .26), (180, .26)], 2.4), c.ligne([(-180, .74), (180, .74)], 2.4)), 'avant_G', n=18, anneaux=4, net=1))
    ex = nz(np.cross((0, 0, 1), d))
    for i in range(8):
        q = i / 8 * 2 * math.pi + .2; r = ex * math.cos(q) + V3(0, 0, 1) * math.sin(q)
        if i % 2: M.append(boule('clou', o + r * .071, .0170, BLANC, 'avant_G', n=8, m=5, plume=.6, brille=.9)); M.append(boule('clou2', o + r * .0840, .0070, ENCRE, 'avant_G', n=6, m=4, plume=0))
        else: M.append(tuyau('pique', [o + r * .066, o + r * .086, o + r * .128], [(0, .020, .020), (.36, .018, .018), (1, .001, .001)], BLANC, 'avant_G', n=8, anneaux=3, net=1, plume=.6, brille=.9))
    # ── ceintures ──
    M.append(tuyau('ceinture', [(0, hy + .092, .002), (0, hy + .030, .004)], [(0, .172, .132), (.14, .182, .142), (.86, .187, .147), (1, .178, .138)], lambda c: (c.fond(CEINT), [c.forme([(q - 4.5, -.1), (q + 4.5, -.1), (q + 4.5, 1.1), (q - 4.5, 1.1)], '#574b85', trait=4.4) for q in (-150, -84, -48, 48, 84, 150, 180, -180)]), ['bassin', 'colonne'], n=26, anneaux=4, sq=2.5, net=1))
    M.append(extrude('boucle', [(-.058, .042), (.050, .044), (.062, .034), (.062, -.034), (.050, -.044), (-.058, -.042)], .020, .006, ((-.012, hy + .062, .150), (1, 0, -.05), (0, 1, 0)), lambda c: (c.fond(METAL), c.ligne([(.80, 0), (.80, 1)], 4), c.trait([(.12, .3), (.5, .24)], 3, '#b3a8c8')), 'bassin', brille=.8))
    def lani(nom, P, g, w=.027): M.append(lame(nom, P, [w, w, w, w], .22, ('c', V3(.02 * g, hy - .02, 0)), lambda c: (c.fond(CEINT), c.ligne([(20, 0), (20, 1)], 3, '#574b85'), c.ligne([(160, 0), (160, 1)], 3, '#574b85')), 'bassin', n=15, c=6, dos=1., feuille='laniere'))
    lani('sangle', [V3(.046, hy + .050, .150), V3(.126, hy - .040, .152), V3(.216, hy - .150, .105), V3(.258, hy - .190, .010), V3(.234, hy - .115, -.083), V3(.170, hy + .050, -.118)], 1)
    lani('sangle2', [V3(-.092, hy + .050, .144), V3(-.172, hy - .030, .134), V3(-.236, hy - .070, .030), V3(-.224, hy - .020, -.068), V3(-.170, hy + .050, -.112)], -1, .022)
    # ── pantalon ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pp(gauche):
        def f(c):
            c.fond(PANT); c.degrade(.45, 1., '#352c4c', 0., .9)
            c.trait([(66, .05), (34, .10), (-20, .125)], 7, plein=(.9, 1, .1)); c.trait([(50, .135), (22, .17)], 5.4); c.trait([(-34, .40), (-4, .455), (30, .43)], 6, lisse=False); c.trait([(8, .50), (-12, .54)], 5); c.trait([(38, .52), (16, .72)], 6)
            c.trait([(-52, .94), (-30, .825), (-2, .800), (14, .845), (20, .95)], 7.4, plein=(.15, 1, .9, .7, .15), lisse=False); c.trait([(-10, .86), (6, .95)], 6); c.trait([(34, .80), (50, .93)], 6); c.trait([(-58, .60), (-34, .76)], 6)
            c.trait([(150, .12), (178, .17)], 6); c.trait([(-176, .18), (-140, .10)], 6); c.trait([(140, .50), (176, .45)], 6); c.trait([(-170, .56), (-130, .50)], 6); c.trait([(130, .94), (158, .80), (178, .78)], 7, lisse=False); c.trait([(-160, .92), (-140, .80)], 6); c.trait([(-104, .3), (-96, .5), (-104, .7)], 5)
            if gauche:  # zigzag orange du genou à l'ourlet
                z = [(26, .33), (52, .47), (22, .545), (58, .70), (34, .78), (62, .88), (44, 1.05)]; e = [11, 13, 8, 14, 10, 14, 12]; c.forme([(x - q, t) for (x, t), q in zip(z, e)] + [(x + q, t + .02) for (x, t), q in zip(z[::-1], e[::-1])], ORANGE, trait=6); c.forme([(56, .50), (72, .58), (66, .64), (48, .57)], '#a8452a', trait=5)
        return f
    C = [(0, .084, .120), (.09, .116, .136), (.28, .108, .120), (.42, .098, .110, 0, .006), (.48, .112, .126, .004, .012), (.58, .102, .114, .004, 0), (.72, .122, .138, .010, .004), (.80, .134, .154, .014, .006), (.90, .176, .204, .024, .014), (1, .214, .250, .034, .022)]
    for S in 'GD':
        m = tuyau('jambe_G' if S == 'G' else 'jambe_D', [h + [-.012, .040, 0], h + [.006, -.06, .002], k + [.026, 0, .020], an + [.034, .062, .012]], C, pp(S == 'G'), ['bassin', 'cuisse_G', 'jambe_G'], n=26, anneaux=18, sq=2.5, net=.85, dur=.032, bouts=(True, False), feuille='jambe' + S); plis3d(m, [(-60, .44, 40, .47, .016, .030), (60, .10, -30, .16, .012, .028), (-60, .92, -10, .74, .022, .036), (-10, .74, 34, .92, .018, .032), (130, .48, 215, .44, .014, .028), (120, .90, 200, .78, .018, .034), (70, .55, 110, .66, .012, .028)] if S == 'G' else [(-50, .47, 50, .43, .016, .030), (60, .12, -20, .17, .012, .028), (-50, .90, 0, .76, .022, .036), (0, .76, 50, .94, .018, .032), (130, .50, 215, .46, .014, .028), (130, .92, 210, .80, .018, .034)])
        q = np.radians(m.uv[:, 0] * 360 - 180); t = m.uv[:, 1]; m.v[:, 1] += t ** 9 * (.070 * np.abs(((q * 5 / np.pi + .3) % 2) - 1) - .030 + .110 * np.maximum(np.cos(q - .35), 0) ** 2); m.v += np.stack([np.sin(q), 0 * q, np.cos(q)], 1) * (.014 * np.exp(-((t - .84) / .10) ** 2) * np.sign(np.sin(q * 4 + t * 14)))[:, None]; m.v[:, 0] = np.maximum(m.v[:, 0], .006); m.n = norm_l(m.v, m.f)
        if S == 'D': fe = m.feuille; m = reflet(m); m.feuille = fe
        M.append(m)
    M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .070, 0)], [(0, .166, .128), (.45, .180, .138), (.8, .158, .122), (1, .06, .07)], lambda c: (c.fond(PANT), c.trait([(14, .1), (16, .5), (2, .74)], 5)), 'bassin', n=22, anneaux=5, sq=2.4, net=.6))
    # sangle de cuisse, pattes métalliques et rubans flottants (jambe gauche)
    cu = lambda ang, y, r: V3(h[0] + .010 + math.sin(math.radians(ang)) * r * .96, y, .004 + math.cos(math.radians(ang)) * r)
    M.append(tuyau('tour_cuisse', [(h[0] + .008, hy - .205, .003), (h[0] + .010, hy - .250, .003)], [(0, .121, .130), (.15, .127, .137), (.85, .127, .137), (1, .121, .130)], lambda c: (c.fond(OCRE), c.forme([(-100, -.1), (24, -.1), (30, 1.1), (-100, 1.1)], ORANGE), c.ligne([(24, 0), (30, 1)], 4), c.ligne([(-180, .04), (180, .04)], 4), c.ligne([(-180, .96), (180, .96)], 4)), 'cuisse_G', n=22, anneaux=4, sq=2.3, net=1))
    lisse_ = lambda Q: list(spline(np.array(Q), 7, .35))
    def po(c): c.fond(OCRE); c.degrade(.30, 1., '#b0542c', 0., 1.); c.trait([(.30, .36), (.44, .46), (.42, .82)], 5.5, ENCRE, (.1, .8, 1)); c.ligne([(-.1, .333), (1.1, .333)], 3.4)
    for i, (ang, y, r, os_, P, wd) in enumerate(((34, hy - .160, .152, 'cuisse_G', [V3(0, -.026, .0), V3(.030, -.150, .040), V3(.105, -.225, .036), V3(.215, -.310, .010)], .064), (84, hy - .235, .144, 'cuisse_G', [V3(.0, -.026, 0), V3(.050, -.120, -.050), V3(.090, -.215, -.080), V3(.150, -.370, -.100)], .052), (50, hy - .440, .134, 'jambe_G', [V3(0, -.026, .0), V3(.050, -.105, .030), V3(.105, -.200, .030), V3(.165, -.390, .010)], .066))):
        o = cu(ang, y, r); X = V3(math.cos(math.radians(ang)), 0, -math.sin(math.radians(ang))); M.append(extrude('patte', [(-.062, .054), (.062, .064), (.066, -.046), (-.056, -.056)], .036, .007, (o + [0, .004, 0], X, (0, 1, 0)), lambda c: (c.fond(METAL), c.ligne([(0, .74), (1, .70)], 4), c.trait([(.2, .22), (.7, .18)], 3, '#b3a8c8')), os_, brille=.7)); Q = [o + p for p in P]; a_ = chaine_os(s, f'ruban{i}_', Q[1:], os_); Q = lisse_(Q); chs.append(a_); sou[a_[0]] = dict(raide=70, amorti=5, max=.6, poids=.4); U = nz(X + [0, .30, .25]); M.append(ruban(f'ruban{i}', Q, U, [wd * .9, wd, wd * 1.05, wd * 1.1, wd * 1.1, wd * 1.05, wd * .95], np.cross(U, nz(Q[-1] - Q[0])), po, ('chaine', [os_, *a_]), div=2))
    # ── baskets géantes : semelle haute, rabat vert, panneau brique à œillets dorés ──
    F = Pied(s, .600, .146, .040, 22, .25); SB = '#4a4068'
    def ps(c):
        c.fond(BLANC)
        for g in (1, -1):
            a = lambda z: F.a(z, g); c.forme([(a(.86), 1.1), (a(.80), .56), (a(.42), .56), (a(.34), 1.1)], BRUN, trait=6)
            c.forme([(a(.24), -.1), (a(.17), .5), (a(.13), 1.1), (g * 186, 1.1), (g * 186, -.1)], VERT, trait=6); c.forme([(a(.15), .34), (a(.11), .40), (a(.08), 1.1), (g * 186, 1.1), (g * 186, .22)], BRUN, trait=5)
    SM = F.semelle([0, .12, .35, .55, .74, .9, 1], [.84, .88, .84, .92, 1., .98, .92], [(0, .100), (.3, .088), (.6, .084), (.85, .094), (1, .094)], [(0, .008), (.1, 0), (.85, 0), (1, .012)], [(0, .95), (.10, 1.01), (.9, 1.02), (1, .97)], ps, lambda c: (c.fond(BLANC), c.forme([(-.1, .3), (1.1, .3), (1.1, .62), (-.1, .62)], BRUN, trait=5), [c.ligne([(.05, .06 + i * .09), (.95, .06 + i * .09)], 6) for i in range(11)]), n=30)
    ZL = [.44, .505, .57, .635, .70]
    def pd(c):
        c.fond(BLANC); X = lambda z: (z - .02) / .94
        for g in (0, 1):
            y = lambda q: 1 - q if g else q
            c.forme([(X(.08), y(-.05)), (X(.20), y(.36)), (X(.27), y(.36)), (X(.25), y(.12)), (X(.66), y(.07)), (X(.66), y(-.05))], SB, trait=5)
            c.forme([(X(.25), y(.09)), (X(.29), y(.34)), (X(.35), y(.36)), (X(.43), y(.22)), (X(.55), y(.38)), (X(.63), y(.385)), (X(.655), y(.07))], BRUN, trait=6)
            [c.forme([(X(.305) + i * .010 + .008 * math.cos(q), y(.13 + i * .07 + .015 * math.sin(q))) for q in np.linspace(0, 6.28, 9)], OCRE, trait=2) for i in range(3)]
            c.forme([(X(.60), y(-.05)), (X(.605), y(.17)), (X(.66), y(.23)), (X(.74), y(.22)), (X(.80), y(.30)), (X(.865), y(.52)), (1.1, y(.52)), (1.1, y(-.05))], VERT, trait=6)
            if g: c.forme([(X(.865) + .02, .42), (1.1, .42), (1.1, .58), (X(.865) + .02, .58)], VERT)
            for zz in ZL: c.forme([(X(zz) + .022 * math.cos(q), y(.345) + .034 * math.sin(q)) for q in np.linspace(0, 6.28, 13)], '#ecc25c', trait=3.4); c.forme([(X(zz) + .011 * math.cos(q), y(.35) + .017 * math.sin(q)) for q in np.linspace(0, 6.28, 11)], ENCRE)
    SM.append(F.dessus([.02, .08, .18, .30, .42, .54, .66, .78, .88, .96], [.62, .76, .82, .80, .80, .86, .90, .90, .80, .52], [.100, .140, .158, .158, .144, .124, .106, .090, .068, .030], [(0, .092), (.3, .080), (.6, .076), (.85, .086), (1, .086)], pd))
    SM += F.lacets(ZL, [.46] * 5, '#f6f1fb', .0105); SM.append(F.col(.250, .150, (.076, .092), (.092, .112), lambda c: (c.fond(BLANC), c.forme([(-60, .3), (60, .3), (60, 1.1), (-60, 1.1)], BLANC), c.ligne([(-180, .22), (180, .22)], 5)), .004))
    M += SM + [reflet(m) for m in SM]
    # ── visage relevé sur le dessin ──
    U = vers_visage(s, TT, lambda P: D([(178 + x / 2.5, 166 + y / 2.5) for x, y in P])); SO, MA, CI = '#7a2650', '#7d55b4', '#6237a0'; k = lambda P, col: dict(f='poly', p=U(P), col=col); fer = lambda P, col, l=.022: [k(P, col), dict(f='ligne', p=U([*P, P[0], P[1]]), col=ENCRE, l=l)]
    MQ = [k([(430, 415), (462, 415), (360, 690), (292, 960), (226, 945), (322, 665)], CI), k([(342, 690), (385, 725), (572, 922), (505, 885), (350, 742)], CI), k([(196, 790), (222, 800), (208, 910), (176, 890)], CI)]
    MQ += [*fer([(468, 462), (585, 412), (660, 368), (650, 455), (530, 548), (494, 520)], SO), *fer([(700, 372), (880, 318), (885, 345), (780, 366), (705, 425)], SO, .012), *fer([(1002, 872), (1060, 854), (1150, 862), (1112, 965), (1048, 975)], MA, .020), *fer([(308, 1082), (398, 1008), (408, 1150), (345, 1175)], MA, .020)]
    G = oeil_trace(U, [(596, 694), (645, 622), (705, 556), (780, 506), (870, 474), (970, 452), (1060, 440), (1130, 446)], [(598, 690), (690, 722), (800, 750), (928, 778), (1005, 740), (1070, 670), (1112, 570), (1130, 446)], .062, .032, (745, 570), [dict(p=[(690, 420), (838, 420), (812, 520), (816, 580), (812, 624), (788, 650), (744, 656), (710, 640), (690, 600), (684, 540)], col='#43257c')], ph=(.7, 1.1, 1.2, 1, .7), pb=(.5, 1, 1.1, .8, .4), pend=1)
    V_ = dict(trait='#2c1650', peau=PEAU, marques=MQ, oeil=dict(x=.196, y=.520, l=.196, h=.180, blanc='#f6edff', trace=G), oeilD=dict(non=1), base=dict(c=1.1, w=1.2, dx=.32), bouche=dict(x=.03, y=.80, l=.165, t=.034, trace=U(fin([(470, 1040), (560, 1046), (680, 1010), (800, 938), (905, 856), (950, 806)], 18)), pr=[.8, .9, 1, 1, .95]))
    return s, M, dict(nom='Usayuko', visage=V_, chaines=chs, poses=poses(s), souples=sou, encre=ENCRE)

def poses(s):
    """« repos » : planté sur une jambe, buste rejeté en arrière, menton haut, poing gauche sur la hanche. « dessin » : assis comme sur le dessin (assise à la hauteur du bassin), bras gauche appuyé derrière."""
    y = s.hy; r = pose_monde(s, dict(bassin=(-6, -8, 5), colonne=(-9, -10, 1), torse=(-12, -12, -4), cou=(-6, -6, -5), tete=(-13, 8, -8), pied_D=(0, -30, 0), pied_G=(0, 30, 0)),
        dict(cuisse_D=((-.16, -1, .22), (-.35, 0, 1)), jambe_D=((-.05, -1, -.10), (-.35, 0, 1)), cuisse_G=((.10, -1, -.02), (.35, 0, 1)), jambe_G=((.06, -1, -.12), (.35, 0, 1)), bras_D=((-.42, -1, -.12), (0, .1, 1)), avant_D=((-.10, -1, .22), (.2, .1, 1)), main_D=((0, -1, .2), (.3, 0, 1))),
        dict(G=dict(p=(.262, y + .115, .010), coude=(1, .05, -.55), main=(-.55, -.85, .1), devant=(-.3, .3, 1))))
    d = pose_monde(s, dict(bassin=(-14, -16, 4), colonne=(-14, -14, 1), torse=(-12, -12, -4), cou=(-4, -4, -6), tete=(-12, 10, -9), pied_D=(0, -40, 0), pied_G=(0, -22, 0)),
        dict(cuisse_D=((-.52, -.10, .86), (0, 1, .15)), jambe_D=((-.22, -1, .16), (-.5, 0, 1)), cuisse_G=((-.06, -.16, .98), (0, 1, .15)), jambe_G=((-.04, -1, -.05), (-.2, 0, 1)), bras_D=((-.55, -1, -.30), (0, .1, 1)), avant_D=((-.05, -1, -.12), (.2, .1, 1)), main_D=((0, -1, .2), (.3, 0, 1))),
        dict(G=dict(p=(.300, y + .06, -.10), coude=(1, .25, -.5), main=(.10, -1, .1), devant=(-.2, .3, 1)))); return dict(repos=r, dessin=d)

if __name__ == '__main__': sortie(fabrique, 'usayuko')
