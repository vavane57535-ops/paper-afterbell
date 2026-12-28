"""Daniel, d'après son dessin : tignasse brune anguleuse à mèche en croissant, couronne de fleurs, sweat ocre à bande noire, bottes à plateforme, couteau à la ceinture."""
from patrons import *
ENCRE, BRUN, NOIR, PEAU, OMB, JOUE, OCRE, LIGNE, PETALE, COEUR = '#1c1217', '#402b2a', '#1b161d', '#c0a292', '#8f776c', '#d07f74', '#dba75e', '#a56c3a', '#f3e8e4', '#e2b45f'
K = .000582
def D(x, y, z=0.): return V3((x - 590) * K, 1.235 + (905 - y) * K, z)  # pixels du dessin (agrandi 5 fois) -> mètres
def fabrique():
    s = rig(H=1.62, tete=.385, epaule=.112, hanche=.061, jambe=.455, bras=.240, avant=.225, main=.086, pied=.21, cou=.05); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .172, 0); R = V3(.182, .172, .172); tp = crane(Hc, R); ch = []; so = {}
    tete = boule('tete', Hc, R, PEAU, 'tete', n=32, m=22, deforme=lambda d: np.stack([1 + .03 * np.exp(-((d[:, 1] + .3) / .4) ** 2), np.where(d[:, 1] < 0, .98, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .07, -.010)], [(0, .046, .044), (1, .050, .046)], lambda c: (c.fond(PEAU), c.bande(-.05, .50, NOIR)), ['tete', 'cou', 'torse'], n=14, anneaux=4, plume=.5))
    # ── tignasse ──
    def pc(col, tr):
        def f(c): c.fond(col); c.trait([(72, .30), (78, .56), (87, .86)], 3.2, tr, (.02, 1, .7, .05)); c.trait([(268, .3), (270, .85)], 3.4, tr, (.02, 1, .1))
        return f
    PB, PN = pc(BRUN, '#271819'), pc(NOIR, '#372c38')
    H_ = []
    def L(nom, P, w, ep=.36, att='tete', n=12, dehors=None, noir=False): m = meche(nom, P, w, ep, dehors or ('c', Hc - [0, .02, .02]), PN if noir else PB, att, (.18, .30), n=n, dens=1.5); M.append(m); H_.append(m); return m
    def souple(nom, P, w, ep=.36, n=12, os=2, raide=150, dehors=None, noir=False, mx=.38): l = chaine_os(s, 'ch_' + nom, 'tete', P[1:], os); ch.append(l); so[l[0]] = dict(raide=raide, amorti=8.5, max=mx, poids=.3); L(nom, P, w, ep, ('chaine', ['tete', *l]), n, dehors, noir)
    AV = (0, .12, 1)
    cal = boule('calotte', Hc + [.004, .012, -.012], R * [1.12, 1.13, 1.14], lambda c: (c.fond(BRUN), *[c.trait([(a, .10), (a * 1.03, .36), (a, .62)], 3.4, '#271819', (.05, 1, .05)) for a in (-165, -128, 130, 167)]), 'tete', n=30, m=19, deforme=lambda d: 1 - .20 * ss(.0, .16, d[:, 2] - .20 - .60 * np.maximum(d[:, 1], 0) ** 1.4 + .34 * np.maximum(-d[:, 1], 0))); M.append(cal); H_.append(cal)
    # côtés : pointes du dessin, une à une, de trois quarts vers le lecteur
    AG, AD = (-.42, .12, .9), (.42, .12, .9)
    souple('g1', [D(430, 350, .0), D(318, 405, .085), D(168, 498, .055), D(-14, 540, .02)], [.10, .125, .064, 0], .42, dehors=AG)
    souple('g2', [D(335, 470, -.02), D(272, 562, .070), D(178, 672, .058), D(14, 800, .03)], [.07, .122, .074, 0], .40, dehors=AV)
    souple('g3', [D(325, 610, -.02), D(278, 715, .070), D(218, 824, .062), D(92, 962, .045)], [.07, .108, .072, 0], .40, dehors=AV)
    souple('g4', [D(425, 390, .125), D(300, 560, .105), D(290, 800, .098), D(385, 1000, .108)], [.08, .098, .086, 0], .34, raide=120)
    souple('d1', [D(760, 350, .0), D(870, 425, .085), D(1006, 556, .055), D(1184, 597, .02)], [.10, .128, .064, 0], .42, dehors=AD)
    souple('d2', [D(850, 500, -.02), D(906, 630, .070), D(962, 750, .060), D(1030, 906, .035)], [.07, .125, .078, 0], .40, dehors=AV)
    souple('d3', [D(765, 380, .125), D(882, 560, .105), D(888, 780, .098), D(815, 958, .108)], [.08, .094, .082, 0], .34, raide=120)
    L('coin', [D(700, 305, -.01), D(830, 325, .0), D(945, 306, .0)], [.08, .075, 0], .5, n=8, dehors=AD)
    L('bosse', [D(500, 330, .03), D(600, 242, .01), D(700, 230, .0), D(830, 310, -.01)], [.07, .13, .13, .03], .4, n=10)
    L('n1', [D(880, 400, -.06), D(1000, 475, -.06), D(1065, 500, -.055), D(1125, 450, -.05)], [.10, .085, .055, 0], .4, noir=True, n=10, dehors=AV); L('n2', [D(320, 760, -.04), D(265, 890, -.04), D(242, 980, -.03)], [.10, .080, 0], .4, noir=True, n=8, dehors=AV); L('n3', [D(860, 740, -.04), D(880, 860, -.04), D(850, 960, -.03)], [.09, .075, 0], .4, noir=True, n=8, dehors=AV)
    # profils et arrière : même découpe en dents
    for i, (az, e1, e2, r2, w) in enumerate(((92, 36, 2, 1.30, .130), (-92, 36, 4, 1.30, .130), (100, 0, -42, 1.34, .110), (-100, 0, -42, 1.34, .110), (136, 26, 0, 1.78, .130), (-136, 26, 2, 1.80, .130), (142, -2, -36, 1.68, .115), (-142, -2, -36, 1.68, .115), (180, 34, -6, 1.84, .140), (166, 2, -44, 1.64, .115), (-166, 2, -46, 1.64, .115))):
        P = [tp(az, e1 + 34, 1.06), tp(az, e1 + 4, 1.22), tp(az, (e1 + e2) / 2 - 4, 1.32 if i > 3 else 1.26), tp(az, e2 - 6, r2)]; W_ = [w * .8, w, w * .62, 0]; L(f'pr{i}', P, W_, .32, n=10) if i < 4 else souple(f'ar{i}', P, W_, .34, n=10)
    # frange : trois mèches balayées, yeux dégagés
    L('f1', [D(490, 285, .12), D(402, 400, .188), D(412, 530, .200), D(526, 660, .192)], [.075, .098, .062, 0], .28)
    L('f2', [D(560, 285, .13), D(540, 400, .198), D(558, 520, .206), D(646, 645, .194)], [.08, .118, .076, 0], .28)
    L('f3', [D(660, 285, .12), D(690, 385, .194), D(742, 480, .196), D(835, 590, .160)], [.08, .115, .070, 0], .28)
    # croissant
    P = [D(510, 350, .0), D(452, 305, .02), *[D(388 + 100 * math.cos(math.radians(q)), 182 + 100 * math.sin(math.radians(q)), .035) for q in (100, 140, 180, 220, 255)], D(446, 78, .035)]; l = chaine_os(s, 'ch_epi', 'tete', [P[0], P[3], P[7]], 2); ch.append(l); so[l[0]] = dict(raide=320, amorti=9, max=.28, poids=.0); L('epi', P, [.030, .030, .034, .046, .052, .044, .026, 0], .42, ('chaine', ['tete', *l]), 22, (0, .1, 1))
    # ── couronne de fleurs ──
    sc = rs.EmbreeScene(); [TriangleMesh(sc, m.v[m.f].astype('f4')) for m in H_]
    def surf(az, el): u = nz(tp(az, el) - Hc); o = Hc + u * .5; d = float(sc.run(o[None].astype('f4'), -u[None].astype('f4'), query='DISTANCE')[0]); return o - u * d, u
    def fleur(az, el, r, tour):
        o, u = surf(az, el); X = nz(np.cross((0, 1, 0), u)); Y = np.cross(u, X); q = np.radians(np.arange(0, 360, 30)); E_ = np.concatenate([np.stack([np.cos(q), np.sin(q)], 1) * r * f for f in (0.01, .5, .9)]); pt = o + u * .3 + E_[:, :1] * X + E_[:, 1:] * Y; h_ = .3 - sc.run(pt.astype('f4'), np.broadcast_to(-u, pt.shape).astype('f4').copy(), query='DISTANCE').astype(float); h_ = np.clip(h_, -.03, .05); g_ = np.linalg.lstsq(np.c_[np.ones(len(E_)), E_], h_, rcond=None)[0]; o = o + u * (g_[0] + .75 * (h_ - np.c_[np.ones(len(E_)), E_] @ g_).max()); u = nz(u - g_[1] * X - g_[2] * Y); X = nz(np.cross((0, 1, 0), u)); Y = np.cross(u, X); a0 = math.radians(tour); ct = []
        for i in range(4):
            A_ = a0 + i * math.pi / 2 + (.10 if i % 2 else -.06); l_ = r * (1. if i % 2 else .93)
            for q in np.radians((-142, -95, -52, -16, 16, 52, 95, 142)): x, y = l_ * (.60 + .40 * math.cos(q)), r * .335 * math.sin(q); ct.append((math.cos(A_) * x - math.sin(A_) * y, math.sin(A_) * x + math.cos(A_) * y))
        M.append(extrude('fleur', ct, .012, .004, (o + u * .010, X, Y), PETALE, 'tete', plume=.8)); M.append(boule('coeur', o + u * .017, (r * .27, r * .27, r * .27), COEUR, 'tete', n=10, m=6, plume=.5))
    for az, el, r, t in ((-38, 27, .070, 10), (0, 29, .070, 12), (38, 27, .070, -12), (92, 24, .056, 20), (-92, 24, .056, 5), (138, 22, .058, 30), (-138, 22, .058, 12), (180, 22, .060, 0)): fleur(az, el, r, t)
    for az, el in ((-64, 15), (64, 17), (115, 28), (-115, 16), (159, 28), (-159, 15)): o, u = surf(az, el); M.append(boule('bouton', o + u * .002, (.0135, .0135, .0135), PETALE, 'tete', n=9, m=6, plume=.6))
    # ── sweat ──
    yh, yb = 1.170, .775
    T_ = lambda y: (yh - y) / (yh - yb)
    def ps(c):
        c.fond(OCRE); D_ = lambda q: .06 * (1 - math.cos(math.radians(min(abs(q), 90) * 1.2))) * .9; c.forme([(q, T_(1.000) + D_(q)) for q in range(-190, 191, 10)] + [(q, T_(.885) + D_(q)) for q in range(190, -191, -10)], NOIR)
        for g in (1, -1): c.ligne([(g * 15, T_(1.13)), (g * 18, T_(.985))], 26, OCRE); c.trait([(g * 74, .18), (g * 66, .30), (g * 70, .42)], 4, LIGNE); c.trait([(g * 70, .90), (g * 58, .84), (g * 64, .76)], 4, LIGNE)
        for g in (1, -1): c.ligne([(g * 80, T_(1.01)), (g * 80, T_(.86))], 6, OCRE)
        c.ligne([(-34, T_(.862)), (34, T_(.862)), (50, T_(.808)), (47, T_(.782)), (-47, T_(.782)), (-50, T_(.808)), (-34, T_(.862))], 4, LIGNE); c.trait([(150, .5), (175, .55)], 4, '#3b3340'); c.trait([(-150, .80), (-178, .84)], 4, LIGNE)
    M.append(tuyau('sweat', [(0, yh, -.008), (0, yb, 0)], [(0, .060, .056), (.09, .106, .080), (.22, .124, .094), (.48, .120, .097), (.68, .127, .101), (.86, .146, .114), (.95, .143, .112), (1, .124, .102)], ps, ['bassin', 'colonne', 'torse'], n=28, anneaux=17, sq=2.35, net=.4, dur=.05))
    M.append(tuyau('ourlet', [(0, .788, 0), (0, .738, 0)], [(0, .124, .102), (.15, .130, .107), (.85, .128, .105), (1, .118, .096)], lambda c: (c.fond(OCRE), *[c.ligne([(q, 0), (q, 1)], 4, LIGNE) for q in range(-162, 180, 36)], c.ligne([(-180, .06), (180, .06)], 4, LIGNE)), ['bassin', 'colonne'], n=28, anneaux=5, sq=2.35, net=1))
    # pointes de chemise
    for g in (1, -1):
        def pt(A, T, g=g): t = np.radians(A); k = (np.abs(np.cos(t)) ** 2.35 + np.abs(np.sin(t)) ** 2.35) ** (-1 / 2.35); bas = np.interp(A, [1, 36, 66], [.738, .670, .738]); y = .752 + (bas - .752) * T; e = .004 * T; return np.stack([g * np.sin(t) * k * (.120 + e), y, np.cos(t) * k * (.098 + e)], -1)
        M += nappe('chemise', pt, 1, 66, 10, 2, .006, PETALE, ['bassin'], plume=.8)
    # col-capuche : grands plis anguleux sur les épaules, encolure en V
    def cap(A, T):
        q = np.abs(A); t = np.radians(A); r0 = np.interp(q, [0, 25, 60, 120, 180], [.060, .070, .080, .080, .074]); y0 = sy + np.interp(q, [0, 14, 34, 70, 120, 180], [-.050, -.020, .032, .040, .030, .022]); rx = np.interp(q, [0, 24, 55, 70, 90, 120, 180], [.100, .122, .168, .186, .196, .182, .150]); rz = np.interp(q, [0, 24, 60, 90, 180], [.112, .116, .128, .13, .150]); y1 = sy + np.interp(q, [0, 22, 50, 64, 84, 112, 180], [-.104, -.074, -.134, -.150, -.092, -.090, -.130]); x0, z0 = np.sin(t) * r0 * 1.05, np.cos(t) * r0 * .95 - .006; x1, z1 = np.sin(t) * rx, np.cos(t) * rz - .008; b = np.sin(np.pi * np.clip(T, 0, 1)) * np.interp(q, [0, 40, 180], [.012, .034, .044]); return np.stack([x0 + (x1 - x0) * T, y0 + (y1 - y0) * T ** 1.25 + b, z0 + (z1 - z0) * T], -1)
    M += nappe('capuche', cap, -180, 180, 44, 7, .012, lambda c: (c.fond(OCRE), c.trait([(-52, .20), (-40, .55), (-46, .95)], 4, LIGNE), c.trait([(52, .20), (40, .55), (46, .95)], 4, LIGNE), c.trait([(110, .3), (128, .7)], 4, LIGNE), c.trait([(-110, .3), (-128, .7)], 4, LIGNE), c.ligne([(-180, .965), (180, .965)], 5, LIGNE)), ['cou', 'torse', 'epaule_G', 'epaule_D'], NOIR, ferme=True, dur=.04)
    M.append(boule('sac', (0, sy - .060, -.112), (.120, .092, .062), lambda c: (c.fond(OCRE), c.trait([(150, .35), (180, .62)], 4.4, LIGNE), c.trait([(-150, .35), (-180, .62)], 4.4, LIGNE), c.trait([(128, .55), (156, .74), (178, .78)], 4, LIGNE), c.trait([(-128, .55), (-156, .74), (-178, .78)], 4, LIGNE)), 'torse', n=20, m=12, deforme=lambda d: np.stack([1 - .35 * np.maximum(-d[:, 1], 0), np.ones(len(d)), np.ones(len(d))], 1)))
    # cordons
    for g, S_ in ((1, '_G'), (-1, '_D')):
        P = [(g * .030, sy - .072, .104), (g * .031, sy - .120, .112), (g * .035, sy - .170, .1145), (g * .037, sy - .222, .1135)]; l = chaine_os(s, 'cordon', 'torse', P, 2, S_); ch.append(l); so[l[0]] = dict(raide=70, amorti=5, max=.6, poids=1.); M.append(tuyau('cordon', P, [(0, .0065, .0065), (.82, .0065, .0065), (.86, .0085, .0085), (1, .0080, .0080)], lambda c: (c.fond(NOIR), c.bande(.85, 1.1, COEUR)), ('chaine', ['torse', *l]), n=7, anneaux=9, net=.5, plume=.7))
    # ── manches évasées au coude ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pm(c):
        c.fond(OCRE); c.forme([(-190, .26), (190, .26), (190, .52), (-190, .52)], NOIR); c.trait([(-50, .92), (-28, .80), (-30, .68)], 4.4, LIGNE); c.trait([(20, .60), (40, .68), (34, .80)], 4.2, LIGNE); c.trait([(130, .62), (150, .74), (146, .88)], 4.4, LIGNE); c.trait([(-130, .66), (-112, .78)], 4.2, LIGNE)
    m = tuyau('manche_G', [a - d * .045 + [0, .006, 0], a, b, w - d * .020], [(0, .044, .048), (.12, .062, .062), (.30, .062, .060), (.52, .060, .060), (.62, .070, .068), (.76, .088, .082), (.90, .066, .062), (1, .044, .042)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=17, net=.6, dur=.022); M += [m, reflet(m)]
    m = tuyau('poignet_G', [w - d * .032, w + d * .010], [(0, .043, .041), (.15, .047, .045), (.85, .045, .043), (1, .036, .034)], lambda c: (c.fond(OCRE), *[c.ligne([(q, 0), (q, 1)], 3.4, LIGNE) for q in range(-160, 180, 45)], c.ligne([(-180, .08), (180, .08)], 3.6, LIGNE)), 'avant_G', n=16, anneaux=5, net=1); M += [m, reflet(m)]
    M += mains(s, PEAU, ep=1.30, tris=2300)
    # ── pantalon noir, bottes à plateforme ──
    PLI = '#3a313c'; h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    M.append(tuyau('hanches', [(0, .800, 0), (0, .575, 0)], [(0, .112, .090), (.35, .119, .097), (.75, .112, .095), (.92, .085, .080), (1, .045, .055)], lambda c: (c.fond(NOIR), c.trait([(-6, .40), (-8, .64), (-2, .82)], 3.6, PLI), c.trait([(-36, .80), (-10, .88)], 3.6, PLI), c.trait([(36, .80), (10, .88)], 3.6, PLI)), 'bassin', n=24, anneaux=8, sq=2.35, net=.4))
    m = tuyau('jambe_G', [(.060, .735, 0), (.061, .52, .002), (k[0] + .002, k[1], .006), (an[0] - .002, .262, -.004)], [(0, .054, .084), (.18, .055, .080), (.45, .052, .066), (.62, .050, .060), (1, .049, .056)], lambda c: (c.fond(NOIR), c.trait([(-46, .60), (-10, .65), (26, .61)], 3.8, PLI), c.trait([(-30, .70), (6, .73)], 3.4, PLI), c.trait([(-40, .20), (-4, .25)], 3.6, PLI), c.trait([(150, .60), (178, .64)], 3.6, PLI)), ['bassin', 'cuisse_G', 'jambe_G'], n=18, anneaux=15, sq=2.2, net=.4, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .007); M += [m, reflet(m)]
    X = an[0]; yaw = math.radians(17)
    def ouvre(m):  # pointe du pied tournée vers l'extérieur, en bas seulement
        q = yaw * ss(.26, .10, m.v[:, 1]) if False else yaw * np.clip((.24 - m.v[:, 1]) / .12, 0, 1); x, z = m.v[:, 0] - X, m.v[:, 2]; m.v[:, 0], m.v[:, 2] = X + x * np.cos(q) + z * np.sin(q), z * np.cos(q) - x * np.sin(q); nx, nz_ = m.n[:, 0].copy(), m.n[:, 2].copy(); m.n[:, 0], m.n[:, 2] = nx * np.cos(q) + nz_ * np.sin(q), nz_ * np.cos(q) - nx * np.sin(q); return m
    m = tuyau('botte_G', [(X, .300, -.004), (X, .034, -.004)], [(0, .055, .061), (.06, .057, .064), (.40, .054, .064, 0, .002), (.58, .053, .076, .001, .012), (.74, .060, .100, .003, .034), (.88, .068, .126, .005, .056), (1, .072, .138, .006, .068)], lambda c: (c.fond(NOIR), c.ligne([(-180, .035), (180, .035)], 5, '#6a5b62'), c.trait([(-40, .66), (0, .60), (40, .66)], 3.6, PLI), c.trait([(-34, .78), (0, .72), (34, .78)], 3.4, PLI), c.trait([(100, .2), (104, .5), (96, .7)], 3.4, PLI)), ['jambe_G', 'pied_G', 'orteil_G'], n=20, anneaux=15, sq=2.3, net=.25, dur=.03); M.append(ouvre(m)); M.append(reflet(m))
    def sem(z0, z1, a0, a1): return [(X + .006 + x, -z) for x, z in [(-.050 * a0, z0), (.050 * a0, z0), (.076, z0 + .02), (.078, z1 - .050), (.060, z1 - .014), (.026, z1), (-.026, z1), (-.060, z1 - .014), (-.078, z1 - .050), (-.076, z0 + .02)]]
    for nm, ct, at in (('avant', sem(.012, .210, 1.35, .95), ['pied_G', 'orteil_G']), ('talon', sem(-.074, -.006, .95, 1.2) if False else [(X + .006 + x, -z) for x, z in ((-.044, -.078), (.044, -.078), (.066, -.054), (.068, -.012), (-.068, -.012), (-.066, -.054))], 'pied_G')): m = extrude(nm + '_G', ct, .048, .006, ((0, .024, 0), (1, 0, 0), (0, 0, -1)), '#262029', at, dur=.02); m.v[:, 1] = np.maximum(m.v[:, 1], 0); ouvre(m); M += [m, reflet(m)]
    # ── couteau à la ceinture (flanc droit) ──
    o = V3(-.138, .690, -.018); Y = nz(V3(.10, 1, .22)); Xk = nz(np.cross(Y, (-1, .05, -.1))); repk = lambda p: (o + V3(p), Xk, Y)
    M.append(extrude('fourreau', [(-.022, .050), (.022, .050), (.023, -.050), (.004, -.112), (-.012, -.104), (-.022, -.050)], .018, .005, repk((0, 0, 0)), lambda c: (c.fond('#7a4a32'), c.ligne([(0, .18), (1, .18)], 5, '#4a2b20'), c.trait([(.16, .3), (.16, .7), (.40, .92)], 2.6, '#c89a6a')), 'bassin', plume=.8))
    M.append(extrude('garde', [(-.030, .050), (.030, .050), (.030, .062), (-.030, .062)], .024, .004, repk((0, 0, 0)), '#c9c3cc', 'bassin', brille=.7, plume=.7)); M.append(extrude('manche_c', [(-.012, .060), (.012, .060), (.015, .098), (.012, .136), (-.012, .136), (-.015, .098)], .020, .006, repk((0, 0, 0)), lambda c: (c.fond('#33242a'), *[c.ligne([(0, t), (1, t + .06)], 3, '#8a6a52') for t in (.2, .42, .64)]), 'bassin', plume=.8))
    M.append(extrude('attache', [(-.017, .046), (.017, .046), (.017, .020), (-.017, .020)], .030, .004, repk((.012, .010, 0)), '#4a2b20', 'bassin', plume=.6))
    ma = [dict(f='poly', p=[(-.02, -.02), (1.02, -.02), (1.02, .735), (-.02, .735)], col=OMB), dict(f='rond', p=[.706, .806, .054, .046], col=JOUE), dict(f='rond', p=[.290, .806, .056, .046], col=JOUE)]
    V_ = dict(trait='#120d12', peau=PEAU, oeil=dict(x=.186, y=.640, l=.138, h=.156, t=.0165, iris='#4f9a97', pupille='#120d12', blanc='#f6ecea', rx=.21, ry=.62, repos=.80, queue=.02, iy=-.14, vers=-.22, pli=0), oeilD=dict(x=.190, y=.665, l=.120, h=.115, t=.021, repos=0), base=dict(c=-.1, w=1.), bouche=dict(y=.868, l=.030, t=.012), marques=ma)
    return s, M, dict(nom='Daniel', visage=V_, chaines=ch, souples=so, encre=ENCRE)
