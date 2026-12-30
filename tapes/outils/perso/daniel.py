"""Daniel, d'après son dessin : tignasse brune en pointes, mèche en croissant, trois fleurs, clin d'œil, joues roses, sweat ocre à bande noire et capuche gonflée, bottes noires tournées en dehors.
Fabrique : python tapes/outils/perso/daniel.py [sortie.glb]"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_quatre import *
ENCRE, BRUN, NOIR, PEAU, OMB, JOUE, OCRE, LIGNE, PETALE, COEUR = '#140d11', '#3a2826', '#0e0b10', '#b3978d', '#83706a', '#bf726c', '#c6955e', '#99612f', '#d2beba', '#cf9f60'
def fabrique():
    s = rig(H=1.62, tete=.385, epaule=.112, hanche=.061, jambe=.455, bras=.240, avant=.225, main=.086, pied=.21, cou=.066); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .176, 0); R = V3(.180, .176, .172); tp = crane(Hc, R); ch = []; so = {}
    K = .000725; D = releve(470, 485, K, Hc); D3 = lambda x, y, z: V3(*D([(x, y)])[0], z)  # pixels du dessin agrandi 4 fois
    TT = tete_ronde(Hc, R * [.985, 1, 1], PEAU, .16, .03, pointu=.0, bas=1.10); M.append(TT)
    M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .07, -.010)], [(0, .046, .044), (1, .050, .046)], lambda c: (c.fond(NOIR), c.forme([(-22, 1.05), (-20, .88), (24, .52), (24, 1.05)], PEAU)), ['tete', 'cou', 'torse'], n=14, anneaux=4, plume=.5))
    # ── tignasse ──
    H_ = []
    def chn(nom, P, n=2, **o): l = chaine_os(s, 'ch_' + nom, 'tete', P, n); ch.append(l); so[l[0]] = {**dict(raide=170, amorti=9, max=.35, poids=.15), **o}; return l
    cal = boule('calotte', Hc + [.004, .014, -.014], R * [1.12, 1.12, 1.16], BRUN, 'tete', n=28, m=18, deforme=lambda d: 1 - .20 * ss(.0, .16, d[:, 2] - .20 - .60 * np.maximum(d[:, 1], 0) ** 1.4 + .34 * np.maximum(-d[:, 1], 0))); M.append(cal); H_.append(cal)
    dev = casque(Hc, R[0] * 1.13, R[1] * 1.16, R[2] * 1.12)
    MA = [(340, 236), (290, 238), (235, 256), (170, 320), (108, 386), (22, 434), (118, 458), (94, 532), (50, 622), (138, 582), (130, 660), (108, 740), (222, 713), (262, 752), (311, 802), (320, 758), (342, 694), (302, 640), (287, 560), (290, 490), (314, 524), (356, 553), (421, 577), (404, 530), (395, 483), (432, 520), (496, 550), (520, 510), (536, 456), (574, 487), (642, 505), (658, 540), (656, 585), (643, 640), (640, 690), (650, 730), (655, 762), (700, 702), (726, 648), (760, 672), (795, 696), (795, 610), (772, 543), (835, 516), (911, 478), (850, 465), (806, 435), (790, 370), (746, 310), (739, 253), (676, 250), (640, 206), (592, 183), (545, 178), (490, 190), (430, 218), (390, 230)]
    def etire(L, k=.17):  # les pointes du contour s'étalent davantage, le tour du visage ne bouge pas
        o = []
        for x, y in L: u, v = x - 470, y - 455; r_ = math.hypot(u, v * 1.15); f = 1 + k * max(0, min(1, (r_ - 330) / 130)); o.append((470 + u * f, 455 + v * f) if y > 330 else (x, y))
        return o
    MA = etire(MA); P = D(MA); q = plan(P, D); a = chn('gauche', [D3(200, 470, .03), D3(170, 600, .03), D3(120, 730, .02)]); b = chn('droite', [D3(740, 460, .03), D3(765, 570, .03), D3(790, 690, .02)])
    m = galbe('tignasse', P, lambda x, y: np.maximum(dev(x, y), .0) + .003, .031, lambda c: (c.fond(BRUN), [c.trait(q(t), 5, '#2a1a1b', pr) for t, pr in (([(118, 458), (150, 462), (180, 455)], (1, .6, .1)), ([(138, 582), (160, 560), (172, 530)], (1, .6, .1)), ([(772, 543), (745, 535), (725, 512)], (1, .6, .1)), ([(222, 713), (212, 680), (214, 640)], (1, .6, .1)), ([(690, 492), (712, 494)], (.4, .1)))]), ('chaine', ['tete', *a, *b]), pas=.021); e_ = m.v - Hc; m.plume = np.where((np.hypot(e_[:, 0] / R[0], e_[:, 1] / R[1]) < 1.42) & (e_[:, 2] < .085) & (e_[:, 1] > -.12), 0., 1.); M.append(m); H_.append(m)  # pas de trait là où elle rejoint la nappe arrière
    for i, (P_, z) in enumerate((([(720, 270), (790, 330), (850, 350), (955, 338), (920, 380), (880, 428), (820, 455), (740, 450)], -.020), ([(176, 640), (176, 720), (178, 806), (238, 744), (300, 720), (300, 640)], -.03), ([(292, 600), (310, 700), (328, 772), (430, 735), (480, 730), (560, 735), (652, 768), (668, 690), (672, 600)], -.075))): M.append(galbe(f'dessous{i}', D(P_), lambda x, y, z=z: z + 0 * x, .030, NOIR, 'tete', pas=.026))
    # côtés et arrière : une seule nappe qui repart de sous la mèche de devant et fait le tour ; ses pointes s'écartent
    def nappe_ch(nom, LL, idx, **k):
        n = len(LL); a = ['tete']; _, f = chevelure(nom, Hc, R, LL, BRUN, 'tete', **k)
        for i in idx: a += chn(f'{nom}{i}_', [f(2 * i, u) for u in (.6, .8, 1)])
        X = chevelure(nom, Hc, R, LL, chev_peint(BRUN, n // 2 + 1, '#241617', 6, .5), ('chaine', a), **k)[0]; M.extend(X); H_.extend(X)
    nappe_ch('bas', [(48, -.02, 1.06), (60, -.21, 1.12), (72, -.165, 1.18), (86, -.150, 1.46), (100, -.085, 1.22), (116, -.215, 1.62), (131, -.110, 1.26), (146, -.250, 1.66), (163, -.125, 1.28), (180, -.275, 1.68), (197, -.125, 1.28), (214, -.250, 1.66), (229, -.110, 1.26), (244, -.215, 1.62), (260, -.085, 1.22), (274, -.150, 1.46), (288, -.165, 1.18), (300, -.21, 1.12), (312, -.02, 1.06)], (3, 5, 7, 9, 11, 13, 15), k0=1.02, k=1.18, haut=5., nt=11, creux=.07, tuck=.12)
    nappe_ch('haut', [(74, .06, 1.12), (92, -.015, 1.50), (112, .040, 1.22), (134, -.055, 1.86), (158, .015, 1.27), (181, -.085, 1.90), (204, .015, 1.27), (227, -.055, 1.86), (249, .040, 1.22), (268, -.015, 1.50), (286, .06, 1.12)], (3, 5, 7), k0=1.02, k=1.21, haut=5., nt=9, creux=.06, tuck=.0)
    # croissant
    EP = [(400, 262), (340, 262), (285, 234), (225, 200), (196, 150), (200, 105), (230, 72), (280, 58), (353, 66), (310, 80), (283, 106), (277, 140), (290, 175), (330, 212), (400, 236)]; l = chn('epi', [D3(330, 236, .02), D3(225, 165, .02), D3(320, 66, .02)], raide=320, max=.28, poids=0.); M.append(galbe('epi', (D(EP) - D([(370, 245)])[0]) * 1.10 + D([(370, 245)])[0], lambda x, y: .020 + 0 * x, .017, BRUN, ('chaine', ['tete', *l]), pas=.016, dos=1.))
    # ── couronne de fleurs ──
    sc = rs.EmbreeScene(); [TriangleMesh(sc, m.v[m.f].astype('f4')) for m in H_]
    tir = lambda o, u: float(sc.run(np.asarray(o)[None].astype('f4'), -np.asarray(u)[None].astype('f4'), query='DISTANCE')[0])
    def surf(az, el): u = nz(tp(az, el) - Hc); o = Hc + u * .5; return o - u * tir(o, u), u
    def surfp(x, y): o = D3(x, y, .6); p = o - V3(0, 0, 1) * tir(o, V3(0, 0, 1)); return p, nz((p - Hc) * [.62, .80, 1.])
    def fleur(o, u, r, tour):
        r *= 1.12
        X = nz(np.cross((0, 1, 0), u)); Y = np.cross(u, X); a0 = math.radians(tour); ct = []; pt = o + u * .3 + np.array([[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) @ np.stack([X, Y]) * r * .62; h = np.array([.3 - tir(x, u) for x in pt]); h = np.where((h > -.03) & (h < .05), h, 0.); u2 = nz(u - X * (h[1] - h[2]) / (1.24 * r) - Y * (h[3] - h[4]) / (1.24 * r)); o = o + u * max(0, (h[1:].mean() + np.abs(h[1:] - h[1:].mean()).max() * .3)); u = u2; X = nz(np.cross((0, 1, 0), u)); Y = np.cross(u, X)
        for i in range(4):
            A_ = a0 + i * math.pi / 2 + (.10 if i % 2 else -.06); l_ = r * (1. if i % 2 else .96)
            for q in np.radians((-160, -130, -104, -80, -56, -34, -14, 0, 14, 34, 56, 80, 104, 130, 160)): x, y = l_ * (.57 + .43 * math.cos(q)), r * .43 * math.sin(q) * (.74 + .26 * math.cos(q)); ct.append((math.cos(A_) * x - math.sin(A_) * y, math.sin(A_) * x + math.cos(A_) * y))
        fl = extrude('fleur', ct, .008, .002, (o + u * .008, X, Y), PETALE, 'tete', plume=.8); fl.n[len(ct):] = u; M.append(fl); M.append(extrude('coeur', [(math.cos(q) * r * .25, math.sin(q) * r * .25) for q in np.linspace(0, 2 * math.pi, 13)[:-1]], .007, .002, (o + u * .017, X, Y), COEUR, 'tete', plume=.35))
    for x, y, t in ((270, 400, 4), (466, 389, 8), (657, 391, -8)): fleur(*surfp(x, y), .066, t)
    for x, y in ((170, 477), (757, 453)): o, u = surfp(x, y); M.append(boule('bouton', o + V3(0, 0, .010), (.0145, .0145, .0145), PETALE, 'tete', n=9, m=6, plume=.6))
    for az, el, r, t in ((100, 22, .056, 20), (-100, 22, .056, 5), (142, 20, .058, 30), (-142, 20, .058, 12), (180, 20, .060, 0)): fleur(*surf(az, el), r, t)
    # ── sweat ──
    yh, yb = 1.170, .775
    T_ = lambda y: (yh - y) / (yh - yb)
    def ps(c):
        c.fond(OCRE); D_ = lambda q: .06 * (1 - math.cos(math.radians(min(abs(q), 90) * 1.2))) * .9; c.forme([(q, T_(1.000) + D_(q)) for q in range(-190, 191, 10)] + [(q, T_(.885) + D_(q)) for q in range(190, -191, -10)], NOIR)
        for g in (1, -1): c.ligne([(g * 15, T_(1.13)), (g * 18, T_(.985))], 26, OCRE); c.trait([(g * 74, .18), (g * 66, .30), (g * 70, .42)], 4, LIGNE); c.trait([(g * 70, .90), (g * 58, .84), (g * 64, .76)], 4, LIGNE)
        for g in (1, -1): c.ligne([(g * 80, T_(1.01)), (g * 80, T_(.86))], 6, OCRE)
        for g in (1, -1): c.trait([(g * 46, T_(.892)), (g * 62, T_(.862)), (g * 48, T_(.822)), (g * 53, T_(.778))], 7.5, LIGNE, (1, 1, 1), lisse=False); c.trait([(g * 52, T_(1.075)), (g * 46, T_(1.0))], 7, LIGNE, (.5, 1, 1))
        c.trait([(150, .5), (175, .55)], 4, '#3b3340'); c.trait([(-150, .80), (-178, .84)], 4, LIGNE)
    M.append(tuyau('sweat', [(0, yh, -.008), (0, yb, 0)], [(0, .060, .056), (.09, .106, .080), (.22, .124, .094), (.48, .120, .097), (.68, .127, .101), (.86, .146, .114), (.95, .143, .112), (1, .124, .102)], ps, ['bassin', 'colonne', 'torse'], n=28, anneaux=17, sq=2.35, net=.4, dur=.05))
    M.append(tuyau('ourlet', [(0, .788, 0), (0, .738, 0)], [(0, .124, .102), (.15, .130, .107), (.85, .128, .105), (1, .118, .096)], lambda c: (c.fond(OCRE), *[c.ligne([(q, 0), (q, 1)], 6, LIGNE) for q in range(-162, 180, 36)], c.ligne([(-180, .08), (180, .08)], 8, LIGNE), c.ligne([(-180, .96), (180, .96)], 6, LIGNE)), ['bassin', 'colonne'], n=28, anneaux=5, sq=2.35, net=1))
    # pointes de chemise
    for g in (1, -1):
        def pt(A, T, g=g): t = np.radians(A); k = (np.abs(np.cos(t)) ** 2.35 + np.abs(np.sin(t)) ** 2.35) ** (-1 / 2.35); bas = np.interp(A, [1, 36, 66], [.738, .670, .738]); y = .752 + (bas - .752) * T; e = .004 * T; return np.stack([g * np.sin(t) * k * (.120 + e), y, np.cos(t) * k * (.098 + e)], -1)
        M += nappe('chemise', pt, 1, 66, 10, 2, .006, PETALE, ['bassin'], plume=.8)
    # col-capuche : grands plis anguleux sur les épaules, encolure en V
    def cap(A, T):
        q = np.abs(A); t = np.radians(A); r0 = np.interp(q, [0, 25, 60, 120, 180], [.060, .070, .080, .080, .074]); y0 = sy + np.interp(q, [0, 14, 34, 70, 120, 180], [-.050, -.020, .032, .040, .030, .022]); rx = np.interp(q, [0, 24, 55, 70, 90, 120, 180], [.100, .122, .168, .186, .196, .182, .150]); rz = np.interp(q, [0, 24, 60, 90, 180], [.112, .116, .128, .13, .150]); y1 = sy + np.interp(q, [0, 22, 50, 64, 84, 112, 180], [-.104, -.074, -.134, -.150, -.092, -.090, -.130]); x0, z0 = np.sin(t) * r0 * 1.05, np.cos(t) * r0 * .95 - .006; x1, z1 = np.sin(t) * rx, np.cos(t) * rz - .008; b = np.sin(np.pi * np.clip(T, 0, 1)) * np.interp(q, [0, 40, 180], [.012, .034, .044]); return np.stack([x0 + (x1 - x0) * T, y0 + (y1 - y0) * T ** 1.25 + b, z0 + (z1 - z0) * T], -1)
    M += nappe('capuche', cap, 62, 298, 30, 7, .012, lambda c: (c.fond(OCRE), c.trait([(-52, .20), (-40, .55), (-46, .95)], 4, LIGNE), c.trait([(52, .20), (40, .55), (46, .95)], 4, LIGNE), c.trait([(110, .3), (128, .7)], 4, LIGNE), c.trait([(-110, .3), (-128, .7)], 4, LIGNE), c.ligne([(-180, .965), (180, .965)], 5, LIGNE)), ['cou', 'torse', 'epaule_G', 'epaule_D'], NOIR, dur=.04)
    CA = [(432, 716), (384, 733), (322, 764), (262, 802), (214, 852), (222, 884), (240, 915), (238, 944), (246, 968), (272, 978), (300, 930), (344, 890), (394, 858), (432, 868), (478, 880), (520, 868), (556, 852), (606, 894), (650, 940), (690, 976), (706, 962), (706, 912), (726, 884), (752, 850), (706, 795), (650, 757), (580, 720), (524, 706), (520, 738), (534, 768), (562, 790), (520, 812), (482, 830), (440, 814), (412, 792), (440, 764), (442, 738)]
    P = D(CA); q = plan(P, D); M.append(galbe('capuche_av', P, lambda x, y: .120 - 2.2 * x * x - .30 * np.maximum(y - ny + .02, 0) + .05 * np.minimum(y - ny + .10, 0), .042, lambda c: (c.fond(OCRE), c.trait(q([(256, 978), (278, 944), (326, 896), (394, 850), (430, 862)]), 7, LIGNE, (1, 1, .3)), c.trait(q([(530, 860), (556, 846), (606, 888), (650, 932), (694, 978)]), 7, LIGNE, (.3, 1, 1)), c.trait(q([(436, 772), (440, 740)]), 5, LIGNE, (1, .1)), c.trait(q([(516, 770), (514, 740)]), 5, LIGNE, (1, .1))), ['cou', 'torse', 'epaule_G', 'epaule_D'], pas=.0195, larg=.040, dur=.04, arete=.10, vif=48))
    M.append(boule('sac', (0, sy - .060, -.112), (.120, .092, .062), lambda c: (c.fond(OCRE), c.trait([(150, .35), (180, .62)], 4.4, LIGNE), c.trait([(-150, .35), (-180, .62)], 4.4, LIGNE), c.trait([(128, .55), (156, .74), (178, .78)], 4, LIGNE), c.trait([(-128, .55), (-156, .74), (-178, .78)], 4, LIGNE)), 'torse', n=20, m=12, deforme=lambda d: np.stack([1 - .35 * np.maximum(-d[:, 1], 0), np.ones(len(d)), np.ones(len(d))], 1)))
    # cordons
    for g, S_ in ((1, '_G'), (-1, '_D')):
        P = [(g * .030, sy - .072, .104), (g * .031, sy - .120, .112), (g * .035, sy - .170, .1145), (g * .037, sy - .222, .1135)]; l = chaine_os(s, 'cordon', 'torse', P, 2, S_); ch.append(l); so[l[0]] = dict(raide=70, amorti=5, max=.6, poids=1.); M.append(tuyau('cordon', P, [(0, .0065, .0065), (.9, .0065, .0065), (1, .0055, .0055)], NOIR, ('chaine', ['torse', *l]), n=7, anneaux=9, net=.5, plume=.7))
    # ── manches évasées au coude ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pm(c):
        c.fond(OCRE); c.forme([(-190, .26), (190, .26), (190, .52), (-190, .52)], NOIR); c.trait([(-50, .92), (-28, .80), (-30, .68)], 4.4, LIGNE); c.trait([(20, .60), (40, .68), (34, .80)], 4.2, LIGNE); c.trait([(130, .62), (150, .74), (146, .88)], 4.4, LIGNE); c.trait([(-130, .66), (-112, .78)], 4.2, LIGNE)
    m = tuyau('manche_G', [a - d * .045 + [0, .006, 0], a, b + V3(.012, .010, 0), w - d * .012], [(0, .044, .048), (.12, .060, .060), (.30, .062, .060), (.48, .064, .062), (.58, .076, .074), (.80, .122, .100), (.92, .078, .074), (1, .054, .054)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=15, net=.85, dur=.022); M += [m, reflet(m)]
    m = tuyau('poignet_G', [w - d * .034, w + d * .014], [(0, .050, .054), (.12, .055, .060), (.88, .054, .059), (1, .044, .048)], lambda c: (c.fond(OCRE), *[c.ligne([(q, 0), (q, 1)], 6, LIGNE) for q in range(-160, 180, 60)], c.ligne([(-180, .10), (180, .10)], 7, LIGNE), c.ligne([(-180, .95), (180, .95)], 5, LIGNE)), 'avant_G', n=16, anneaux=5, net=1); M += [m, reflet(m)]
    N_ = V3(-math.sin(ANG), -math.cos(ANG), 0); h_ = s.main  # grosses moufles anguleuses, sans doigts dessinés
    m = tuyau('moufle_G', [w - d * h_ * .1, w + d * h_ * .7, w + d * h_ * 1.30 + N_ * h_ * .06, w + d * h_ * 1.72 + N_ * h_ * .16], [(0, .036, .050), (.16, .044, .060), (.46, .060, .084, 0, .004), (.64, .062, .082, 0, .010), (.97, .030, .038, 0, .026), (1, .014, .022, 0, .030)], PEAU, ['avant_G', 'main_G', 'doigts_G'], n=14, anneaux=9, sq=3.2, net=1., dur=.014); M += [m, reflet(m)]
    r = V3(0, 0, 1); o = w + d * h_ * .38 + r * .034; m = tuyau('pouce_G', [o, o + d * h_ * .30 + r * .030, o + d * h_ * .72 + r * .036], [(0, .019, .021), (.5, .019, .020), (.92, .012, .012), (1, .003, .003)], PEAU, ['main_G', 'pouce_G'], n=8, anneaux=6, net=.4, dur=.012); M += [m, reflet(m)]
    # ── pantalon noir, bottes à plateforme ──
    PLI = '#3a313c'; h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    M.append(tuyau('hanches', [(0, .800, 0), (0, .575, 0)], [(0, .112, .090), (.35, .119, .097), (.75, .112, .095), (.92, .085, .080), (1, .045, .055)], lambda c: (c.fond(NOIR), c.trait([(-6, .40), (-8, .64), (-2, .82)], 3.6, PLI), c.trait([(-36, .80), (-10, .88)], 3.6, PLI), c.trait([(36, .80), (10, .88)], 3.6, PLI)), 'bassin', n=24, anneaux=8, sq=2.35, net=.4))
    m = tuyau('jambe_G', [(.060, .735, 0), (.061, .52, .002), (k[0] + .002, k[1], .006), (an[0] - .002, .262, -.004)], [(0, .054, .084), (.18, .055, .078), (.45, .054, .064), (.62, .0535, .056), (.80, .0535, .0545), (.835, .045, .045), (1, .045, .045)], lambda c: (c.fond(NOIR), c.trait([(-46, .60), (-10, .65), (26, .61)], 3.8, PLI), c.trait([(-30, .70), (6, .73)], 3.4, PLI), c.trait([(-40, .20), (-4, .25)], 3.6, PLI), c.trait([(150, .60), (178, .64)], 3.6, PLI)), ['bassin', 'cuisse_G', 'jambe_G'], n=18, anneaux=15, sq=2.4, net=.6, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .007); M += [m, reflet(m)]
    # bottes d'un seul tenant : dos droit, grande courbe jusqu'au bout tourné en dehors, encoche devant le talon
    F = Pied(s, .1, .1, .002, 58, 0); KB = .000455; x0 = 800; prof = [(150, 915), (240, 915), (330, 918), (420, 932), (500, 962), (580, 1012), (660, 1080), (730, 1152), (780, 1214), (806, 1250), (812, 1254)]; yy = lambda y: (915 - y) * KB
    larg = [.0525, .0530, .0535, .055, .058, .064, .071, .078, .082, .083, .082]; r = [((y - 150) / 662, l_, (a_ - 682) * KB / 2 + (.054 - (915 - 682) * KB / 2) * max(0, 1 - max(0, y - 240) / 180), 0, ((a_ + 682) / 2 - x0) * KB * min(1, max(0, y - 150) / 270)) for (y, a_), l_ in zip(prof, larg)]
    m = F.pose(tuyau('botte_G', [(0, yy(150), 0), (0, yy(812), 0)], r, lambda c: (c.fond(NOIR), c.trait([(-180, .072), (-90, .066), (0, .060), (90, .066), (180, .072)], 6, '#6a5648', (1, 1, 1)), c.trait([(60, .54), (30, .64), (-30, .64), (-60, .54)], 3.6, PLI)), ['jambe_G', 'pied_G', 'orteil_G'], n=20, anneaux=14, sq=2.4, net=.2, dur=.03)); M += [m, reflet(m)]
    for nm, a_, b_, w0, w1, at in (("talon", 682, 772, .072, .072, 'pied_G'), ("avant", 872, 1256, .078, .084, ['pied_G', 'orteil_G'])):
        z0, z1 = (a_ - x0) * KB, (b_ - x0) * KB; ct = [(-w0, -z0), (-w1, -(z0 * .3 + z1 * .7)), (-w1 * .92, -z1 + .020), (-w1 * .60, -z1), (w1 * .60, -z1), (w1 * .92, -z1 + .020), (w1, -(z0 * .3 + z1 * .7)), (w0, -z0)]; h_b = yy(802); m = F.pose(facettes(extrude(nm + '_G', ct, h_b, .002, ((0, h_b / 2, 0), (1, 0, 0), (0, 0, -1)), NOIR, at, dur=.02))); M += [m, reflet(m)]
    U = vers_visage(s, TT, lambda P: D([(240 + x / 2.75, 400 + y / 2.75) for x, y in P])); jo = lambda P, col: dict(f='poly', p=U(fin(P + P[:1], 40)), col=col); y_ = U([(600, 610)])[0][1]
    CX = lambda x, a, b: [(x[0] + a * math.cos(p), x[1] + b * math.sin(p)) for p in np.linspace(0, 2 * math.pi, 18)]
    ma = [dict(f='poly', p=[(-.02, -.02), (1.02, -.02), (1.02, y_), (-.02, y_)], col=OMB), jo(CX((338, 716), 118, 86), JOUE), jo(CX((925, 722), 112, 84), JOUE)]
    dX = lambda L: [(x - 34 - .06 * (x - 720), y + 4) for x, y in L]
    G = oeil_trace(U, dX([(716, 500), (726, 455), (765, 392), (832, 322), (900, 292), (980, 290), (1060, 322), (1122, 376), (1156, 455)]), dX([(716, 500), (720, 560), (745, 612), (800, 650), (870, 664), (960, 652), (1050, 624), (1118, 570), (1150, 510), (1156, 455)]), .027, 0, dX([(870, 470)])[0], [dict(p=dX([(814, 420), (910, 420), (916, 528), (896, 572), (862, 588), (830, 570), (812, 528)]), col='#3f8389'), dict(p=dX([(816, 500), (914, 500), (914, 534), (896, 572), (862, 588), (830, 570), (813, 530)]), col='#6fb0b2'), dict(p=dX(CX((846, 496), 13, 14)), col='#e9f7f5'), dict(p=dX([(804, 250), (916, 250), (916, 452), (808, 466)]), col='#0b080c')], ph=(.35, .9, 1.15, 1.1, .5), pend=1)
    W_ = U(fin([(142, 498), (185, 548), (265, 590), (355, 606), (450, 592), (545, 548)], 22))
    V_ = dict(trait='#0d090d', peau=PEAU, oeil=dict(x=.190, y=.690, l=.150, h=.150, t=.0165, blanc='#dccac5', trace=G), oeilD=dict(x=.205, y=.700, l=.142, h=.115, t=.020, trace=dict(haut=W_, bas=W_, eh=.032, eb=0, ph=[.5, 1, 1.15, 1, .5], pb=[1, 1], c=W_[11], pup=[])), base=dict(c=.2, w=1.), bouche=dict(x=.035, y=U([(645, 818)])[0][1], l=.026, t=.014, trace=U([(620, 799), (632, 806), (645, 815), (658, 826), (668, 831)]), pr=[.5, 1.3, 1.6, 1.2, .4]), marques=ma)
    return s, M, dict(nom='Daniel', visage=V_, chaines=ch, poses=dict(repos=poses(s)), souples=so, encre=ENCRE)

def poses(s):
    """La pose du dessin : debout, bras le long du corps, pieds tournés vers l'extérieur, tête un peu penchée."""
    b = lambda g: {f'bras_{S}': ((g * .30, -1, .0), (0, 0, 1)) for S in ('G' if g > 0 else 'D')} | {f'avant_{S}': ((g * -.02, -1, .10), (0, 0, 1)) for S in ('G' if g > 0 else 'D')}
    return pose_monde(s, dict(tete=(3, 0, 5), cou=(2, 0, 2), pied_G=(0, 22, 0), pied_D=(0, -22, 0)), {**b(1), **b(-1)})

if __name__ == '__main__': sortie(fabrique, 'daniel')
