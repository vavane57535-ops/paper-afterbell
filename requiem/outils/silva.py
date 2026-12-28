"""Silva, d'après son dessin : crinière argentée en pics nouée haut, yeux jaunes sous l'ombre de la frange, col de fourrure, long manteau à bandes, bottes énormes."""
from patrons import *
ENCRE, CLAIR, GRIS, BLEU, NUIT, BANDE, FER, ZIP, OMB = '#332f3f', '#e6e8e4', '#7e7985', '#808792', '#403c54', '#5c6873', '#343041', '#766d92', '#a9b6b3'
def fabrique():
    s = rig(H=1.80, tete=.345, epaule=.142, hanche=.092, jambe=.500, bras=.250, avant=.225, main=.092, pied=.22, cou=.06); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .162, 0); R = V3(.156, .166, .154); tp = crane(Hc, R); ch = []; so = {}
    tete = boule('tete', Hc, R, CLAIR, 'tete', n=32, m=22, deforme=lambda d: np.stack([1 + .02 * np.exp(-((d[:, 1] + .2) / .4) ** 2) - .06 * np.maximum(-d[:, 1] - .3, 0), np.ones(len(d)), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .048, .046), (1, .055, .05)], CLAIR, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=.5))
    # ── chevelure argentée ──
    PETIT, GRAND = (.20, .32), (.34, .62)
    def pc(c): c.fond(CLAIR); c.degrade(.0, .22, '#b9c1c6', .6, 0.); c.trait([(70, .34), (76, .58), (87, .86)], 3.1, ENCRE, (.02, 1, .7, .05)); c.trait([(268, .1), (270, .9)], 4, ENCRE, (.1, 1, .1))
    def pl(c): c.fond(CLAIR); c.degrade(.0, .24, '#aab3ba', .9, 0.); c.trait([(60, .18), (64, .46), (80, .82)], 6, ENCRE, (.05, 1, .7, .05)); c.trait([(114, .34), (110, .56), (100, .78)], 5, ENCRE, (.05, 1, .05)); c.trait([(250, .1), (262, .5), (270, .9)], 5, ENCRE, (.1, 1, .1))
    def pq(c): c.fond(CLAIR); c.trait([(96, .42), (94, .62), (91, .82)], 5.4, ENCRE, (.02, 1, .05)); c.trait([(268, .4), (270, .8)], 5, ENCRE, (.05, 1, .05))
    M.append(boule('calotte', Hc + [0, .008, -.008], R * [1.09, 1.10, 1.12], lambda c: (c.fond(CLAIR), *[c.trait([(a, .10), (a * 1.02, .34), (a, .60)], 4, ENCRE, (.05, 1, .05)) for a in (-164, -130, -96, 98, 132, 166)]), 'tete', n=24, m=15, deforme=lambda d: 1 - .18 * ss(.0, .16, d[:, 2] - .20 - .62 * np.maximum(d[:, 1], 0) ** 1.4 + .30 * np.maximum(-d[:, 1], 0))))
    L = lambda nom, P, w, ep=.38, att='tete', n=13, dehors=None, g=False, **k: M.append(meche(nom, P, w, ep, dehors or ('c', Hc - [0, .02, .02]), pl if g else pc, att, GRAND if g else PETIT, n=n, dens=1.1 if g else 1.8, feuille='grandes' if g else 'petites', **k))
    def souple(nom, P, w, ep=.42, n=14, os=2, raide=130, g=True, dehors=None, mx=.42, q=False): l = chaine_os(s, 'ch_' + nom, 'tete', P[1:], os); ch.append(l); so[l[0]] = dict(raide=raide, amorti=8, max=mx, poids=.2); L(nom, P, w, ep, ('chaine', ['tete', *l]), n, dehors, g) if not q else M.append(meche(nom, P, w, ep, dehors, pq, ('chaine', ['tete', *l]), (.30, .42), n=n, feuille='gerbe', dens=1.1))
    # queue haute : une seule grosse gerbe hérissée, penchée vers la gauche
    N = V3(.012, Hc[1] + .150, -.070); BO = N + [.045, .110, -.095]
    M.append(boule('gerbe', BO, (.125, .112, .118), lambda c: (c.fond(CLAIR), *[c.trait([(q, .86), (q + 6, .66), (q + 2, .44)], 4.6, ENCRE, (.3, 1, .02)) for q in (-150, -96, -40, 24, 78, 140)]), 'tete', n=20, m=12, deforme=lambda d: np.stack([1 - .35 * np.maximum(-d[:, 1], 0), np.ones(len(d)), 1 - .35 * np.maximum(-d[:, 1], 0)], 1)))
    for i, (dx, dy, dz, w) in enumerate(((.105, .345, -.050, .100), (.232, .235, -.085, .098), (.292, .070, -.080, .086), (.225, -.060, -.045, .064), (-.085, .275, -.060, .082), (-.165, .160, -.050, .072), (-.215, .030, -.035, .058), (.060, .285, -.250, .100), (.180, .110, -.300, .100), (-.060, .170, -.300, .098), (.070, -.040, -.345, .098), (.215, -.030, -.215, .080), (-.130, .010, -.235, .080))):
        T = N + [dx, dy, dz]; di = nz(T - BO); P = [BO - di * .02, BO * .62 + T * .38 + [0, .022, 0], BO * .30 + T * .70 + [0, .018, 0], T]; av = dz > -.2; souple(f'pic{i}', P, [w * .80, w, w * .62, 0], .62, 11, 2, 200, True, (0, .2, 1) if av else nz(V3(di[0] * .4, .8, -.6)), .26, True)
    for P, w in (([N + [-.030, .06, .035], N + [-.095, .125, .045], N + [-.150, .158, .04], N + [-.178, .152, .035]], .015), ([N + [-.040, .03, .035], N + [-.120, .075, .045], N + [-.178, .080, .04], N + [-.205, .050, .035]], .016), ([N + [-.010, .13, .025], N + [-.030, .195, .03], N + [-.010, .245, .025], N + [.012, .225, .025]], .014)): L('boucle', P, [w * .7, w, w * .8, 0], .55, n=10, dehors=(0, 0, 1))
    M.append(tuyau('lien', [N + [0, -.030, .014], N + [.006, .022, -.012]], [(0, .078, .072), (.3, .086, .080), (.7, .086, .080), (1, .076, .070)], lambda c: (c.fond(FER), c.ligne([(-180, .5), (180, .5)], 3, ZIP)), 'tete', n=16, anneaux=5, net=.4))
    # frange : grandes masses qui descendent jusqu'aux yeux, mèches des tempes
    L('fr_g', [tp(4, 80, 1.05), tp(-24, 62, 1.21), tp(-44, 38, 1.32), tp(-52, 12, 1.33), tp(-44, -4, 1.27), tp(-24, -7, 1.19)], [.045, .086, .098, .088, .054, 0], .34, n=18)
    L('fr_g2', [tp(-2, 80, 1.04), tp(-60, 58, 1.18), tp(-80, 28, 1.31), tp(-82, -2, 1.32), tp(-70, -20, 1.29), tp(-50, -16, 1.27)], [.045, .078, .084, .070, .044, 0], .34, n=16)
    L('fr_c', [tp(6, 82, 1.06), tp(-3, 60, 1.24), tp(-10, 36, 1.34), tp(-8, 12, 1.32), tp(-7, -10, 1.21)], [.040, .078, .088, .062, 0], .32, n=16)
    L('fr_c2', [tp(10, 82, 1.05), tp(18, 58, 1.22), tp(20, 34, 1.31), tp(14, 12, 1.29), tp(8, -1, 1.21)], [.040, .066, .070, .048, 0], .34, n=14)
    L('fr_d', [tp(12, 82, 1.05), tp(38, 62, 1.21), tp(45, 36, 1.34), tp(42, 10, 1.35), tp(33, -12, 1.29), tp(40, -30, 1.24)], [.045, .080, .090, .072, .046, 0], .36, n=17)
    L('fr_d2', [tp(12, 80, 1.04), tp(66, 58, 1.18), tp(78, 30, 1.31), tp(77, 0, 1.33), tp(66, -26, 1.31), tp(60, -50, 1.38)], [.045, .078, .084, .070, .046, 0], .36, n=16)
    for P, w in (([tp(84, 14, 1.18), tp(94, 0, 1.44), tp(98, -4, 1.72), tp(97, 14, 1.86)], .038), ([tp(-92, -14, 1.18), tp(-100, -18, 1.48), tp(-104, -14, 1.84), tp(-104, 0, 2.08)], .040), ([tp(92, -28, 1.16), tp(98, -38, 1.44), tp(100, -40, 1.74), tp(99, -30, 1.98)], .036),
                 ([tp(-58, 40, 1.20), tp(-76, 34, 1.42), tp(-84, 22, 1.60), tp(-92, 22, 1.98)], .045), ([tp(-66, 14, 1.24), tp(-80, 6, 1.42), tp(-86, -8, 1.52), tp(-94, -8, 1.90)], .042), ([tp(62, 42, 1.20), tp(78, 34, 1.42), tp(84, 20, 1.56), tp(92, 20, 1.92)], .044), ([tp(-40, 66, 1.18), tp(-58, 60, 1.36), tp(-72, 50, 1.50), tp(-84, 48, 1.84)], .040), ([tp(44, 68, 1.18), tp(62, 60, 1.36), tp(74, 50, 1.48), tp(88, 48, 1.80)], .040)): L('crochet', P, [w * .75, w, w * .66, 0], .5, n=11, dehors=(0, .25, 1))
    # épis dressés à la racine de la queue et raies en chevron
    for q, r, w in ((-26, 1.20, .034), (4, 1.24, .036), (34, 1.20, .034)): L('epi', [tp(q, 58, 1.16), tp(q * 1.1, 68, 1.28), tp(q * 1.3, 78, r + .16)], [w, w * .9, 0], .4, n=8, dehors=(0, .3, 1))
    # longue crinière qui retombe dans le dos
    for i, (az, w, P) in enumerate(((112, .092, [(.200, ny + .060, -.040), (.222, sy - .050, -.060), (.262, sy - .150, -.055), (.318, sy - .215, -.030)]), (-112, .096, [(-.206, ny + .060, -.040), (-.244, sy - .030, -.060), (-.292, sy - .115, -.055), (-.352, sy - .170, -.030)]), (126, .092, [(.180, ny + .02, -.110), (.206, sy - .150, -.125), (.246, sy - .280, -.120), (.292, sy - .365, -.080)]), (-126, .092, [(-.180, ny + .02, -.110), (-.214, sy - .130, -.125), (-.262, sy - .245, -.120), (-.322, sy - .320, -.080)]), (152, .110, [(.110, ny + .020, -.170), (.120, sy - .150, -.215), (.150, sy - .350, -.235), (.200, sy - .500, -.215)]), (-152, .110, [(-.110, ny + .020, -.170), (-.130, sy - .130, -.215), (-.156, sy - .310, -.235), (-.218, sy - .450, -.215)]), (180, .125, [(0, ny + .010, -.195), (.010, sy - .160, -.245), (-.012, sy - .380, -.265), (.020, sy - .580, -.235)]))):
        a = math.radians(az); souple(f'dos{i}', [tp(az, 40, .98), tp(az, 12, 1.16), *map(V3, P)], [w * .5, w * .9, w, w * .98, w * .74, 0], .34, 16, 3, 90, True, (math.sin(a) * .7, .05, math.cos(a) if i > 3 else .7), .45)
    # ── pull sombre à fermeture, manteau ──
    def pv(c):
        c.fond(GRIS); D = lambda q: .016 * math.cos(math.radians(q * 1.0 + 60))
        for t0, t1, col in ((.215, .275, BLEU), (.275, .385, CLAIR), (.385, .440, BLEU)): c.forme([(q, t0 + D(q)) for q in range(-190, 191, 10)] + [(q, t1 + D(q)) for q in range(190, -191, -10)], col)
        c.forme([(-10, -.02), (10, -.02), (12.5, 1.02), (-12.5, 1.02)], NUIT); c.forme([(-3.2, -.02), (3.2, -.02), (4.4, .66), (-4.4, .66)], ZIP, trait=3); c.forme([(-5.4, .655), (5.4, .655), (5.6, .69), (-5.6, .69)], FER)
        for g in (1, -1):
            c.ligne([(g * 10, -.02), (g * 12.5, 1.02)], 5); c.trait([(g * 62, .20), (g * 55, .33), (g * 59, .48)], 4.6); c.trait([(g * 72, .20), (g * 64, .30)], 4); c.trait([(g * 26, .78), (g * 36, .84), (g * 38, .93)], 4)
        c.trait([(150, .5), (172, .56)], 4); c.trait([(-150, .56), (-174, .60)], 4); c.ligne([(180, .1), (180, 1)], 4); c.ligne([(-180, .1), (-180, 1)], 4)
    yb = 1.045; M.append(tuyau('veste', [(0, sy + .012, -.010), (0, yb, 0)], [(0, .070, .064), (.09, .132, .088), (.18, .158, .108), (.42, .156, .118), (.75, .148, .116), (1, .152, .120)], pv, ['bassin', 'colonne', 'torse'], n=30, anneaux=15, sq=2.4, net=.45, dur=.05))
    # basques en pointe, ouvertes devant
    def ovale(A, rx, rz): t = np.radians(A); c_, s_ = np.cos(t), np.sin(t); k = (np.abs(c_) ** 2.4 + np.abs(s_) ** 2.4) ** (-1 / 2.4); return s_ * k * rx, c_ * k * rz
    def basque(A, T): bas = np.interp(np.abs(A), [12, 36, 64, 84, 180], [1.020, .905, .985, 1.000, 1.000]); y = (yb + .034) + (bas - yb - .034) * T; x, z = ovale(A, .157 + .014 * T, .125 + .016 * T); return np.stack([x, y, z], -1)
    for g in (1, -1): M += nappe('basque', (lambda g: lambda A, T: basque(A * g, T))(g), 12, 180, 42, 2, .008, lambda c: (c.fond(GRIS), c.ligne([(12.8, 0), (12.8, 1)], 4), c.trait([(58, .1), (62, .8)], 3.6)), ['bassin', 'colonne'], '#5f5a69', dur=.05)
    # sangles sombres sur les flancs, pointe vers le centre
    for g in (1, -1):
        for y in (1.148, 1.080):
            def sg(A, T, g=g, y=y): l = np.clip((A - 23) / 11, 0, 1); hh = .001 + .0165 * l; r = np.interp(y, [1.045, 1.14, 1.25], [.153, .150, .157]); rz = np.interp(y, [1.045, 1.14, 1.25], [.121, .117, .120]); x, z = ovale(A, r + .010, rz + .010); return np.stack([g * x, y + hh * (1 - 2 * T) + .012 * g * np.cos(np.radians(A)), z], -1)
            M += nappe('sangle', sg, 23, 100, 14, 1, .009, FER, ['colonne', 'bassin'], plume=.8)
    # pans du manteau
    def pan(g):
        def f(A, T): y0 = 1.060; bas = np.interp(A, [66, 84, 108, 150, 180], [.500, .395, .250, .330, .420]); y = y0 + (bas - y0) * T; t = np.radians(A); e = T ** .85; rx = .150 + .245 * e; rz = .122 + .200 * e; pli = .012 * T * np.cos(np.radians(A * 9)); return np.stack([g * np.sin(t) * (rx + pli), y, np.cos(t) * (rz + pli) - .02 * T], -1)
        return f
    for g, S in ((1, '_G'), (-1, '_D')):
        f = pan(g); PA = []
        for i, q in enumerate((80, 118, 160)): l = chaine_os(s, f'pan{i}', 'bassin', [f(np.array(float(q)), np.array(t)) for t in (.12, .42, .72, .98)], 3, S); PA += l; ch.append(l); so[l[0]] = dict(raide=85, amorti=5.5, max=.5, poids=.25)
        M += nappe('pan' + S, f, 66, 180, 22, 7, .010, lambda c: (c.fond(GRIS), c.trait([(92, .12), (98, .5), (104, .9)], 7, ENCRE, (.1, 1, .1)), c.trait([(136, .2), (142, .6), (140, .92)], 6, ENCRE, (.1, 1, .1)), c.forme([(66, -.02), (71, -.02), (70, 1.02), (66, 1.02)], nuance(GRIS, .82)), c.ligne([(71, 0), (70, 1)], 4)), ['bassin', 'colonne', *PA], '#6b6672', sens=None, dur=.05, dens=.7)
    # ── col de fourrure ──
    def pf(c):
        c.fond(CLAIR)
        for q in range(-150, 180, 60): c.trait([(q - 16, .30), (q - 6, .42), (q + 3, .32)], 3.6, ENCRE, (.1, 1, .1)); c.trait([(q + 14, .62), (q + 22, .74), (q + 32, .66)], 3.6, ENCRE, (.1, 1, .1))
    def fourrure(A, T):
        t = np.radians(A); th = math.pi * (.06 + .98 * T); d1 = 1 - tri(A / 36. + .1); touffe = .014 * d1 * np.sin(np.pi * np.clip(T, 0, 1)) + .030 * d1 * np.exp(-((T - .84) / .12) ** 2) + .018 * (1 - tri(A / 40.)) * np.exp(-((T - .16) / .12) ** 2); r0 = .100 + .058 * np.sin(th) + touffe; y = sy - .006 + .056 * np.cos(th) - .024 * d1 * np.exp(-((T - .92) / .12) ** 2) + .022 * (1 - tri(A / 40.)) * np.exp(-((T - .08) / .10) ** 2) - .020 * np.cos(t) - .012; return np.stack([np.sin(t) * r0 * 1.10, y, np.cos(t) * r0 * .98 - .010], -1)
    M += nappe('fourrure', fourrure, -180, 180, 50, 9, 0, pf, ['cou', 'torse'], ferme=True, dur=.02)
    for i, (q, dy, r, l) in enumerate(((-24, -.050, .142, .054), (20, -.056, .142, .048), (60, -.040, .152, .060), (-64, -.040, .152, .060))):
        t = math.radians(q); o = V3(math.sin(t) * r * 1.08, sy + dy, math.cos(t) * r * .95 - .010); u = V3(math.sin(t), 0, math.cos(t)); M.append(meche('touffe', [o - u * .028 + [0, .028, 0], o + u * .006, o + u * .020 + [.012 * (1 if q > 0 else -1), -l, 0]], [.036, .034, 0], .55, u, CLAIR, ['cou', 'torse'], (.1, .1), n=6, dur=.02))
    for g in (1, -1):
        for x, y, z, ex, ey in ((.122, .026, .072, .038, .064),): o = V3(g * x, sy + y, z); M.append(meche('touffe', [o - [g * .010, .030, .010], o, o + [g * ex, ey, .006]], [.030, .028, 0], .55, (g * .6, .1, .8), CLAIR, ['cou', 'torse'], (.1, .1), n=6, dur=.02))
    M.append(tuyau('fourrure_i', [(0, sy + .036, -.008), (0, sy + .0, -.008)], [(0, .118, .106), (1, .06, .06)], '#b9c0c2', ['cou', 'torse'], n=16, anneaux=3, plume=0.))
    # ── manches immenses, poignets sanglés, gants ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pm(c):
        c.fond(GRIS)
        for t0, t1, col in ((.175, .235, BLEU), (.235, .355, CLAIR), (.355, .415, BLEU)): c.forme([(-190, t0), (190, t0), (190, t1), (-190, t1)], col)
        c.trait([(-46, .54), (-8, .48), (30, .52)], 5); c.trait([(-8, .57), (22, .60), (48, .55)], 4.6); c.trait([(-60, .86), (-30, .74), (4, .72)], 4.6); c.trait([(130, .5), (160, .56), (178, .52)], 5); c.trait([(-160, .72), (-126, .62)], 4.6); c.trait([(70, .70), (92, .80), (90, .92)], 4.4)
    m = tuyau('manche_G', [a - d * .055 + [0, .010, 0], a, b, w - d * .010], [(0, .050, .056), (.10, .084, .084), (.24, .094, .090), (.40, .086, .084), (.50, .074, .076), (.57, .096, .090), (.74, .108, .098), (.88, .100, .092), (.96, .076, .070), (1, .058, .054)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=17, net=.75, dur=.022, plume=1.05); M += [m, reflet(m)]
    m = tuyau('sangle_p_G', [w - d * .040, w + d * .008], [(0, .070, .066), (.12, .074, .070), (.88, .064, .060), (1, .058, .054)], lambda c: (c.fond('#66626c'), c.ligne([(-180, .1), (180, .1)], 2.6), c.forme([(60, .15), (112, .15), (112, .85), (60, .85)], '#56525c', trait=3), c.forme(cercle(74, .5, 7, 12, .16), FER)), 'avant_G', n=18, anneaux=5, net=1); M += [m, reflet(m)]
    m = tuyau('gant_G', [w - d * .012, w + d * .040], [(0, .050, .050), (.5, .047, .050), (1, .036, .044)], CLAIR, ['avant_G', 'main_G'], n=14, anneaux=4, net=.2, dur=.02); M += [m, reflet(m)]
    M += mains(s, CLAIR, ep=1.42, tris=2100)
    no = V3(math.sin(ANG), math.cos(ANG), 0); mm = s.main; c0 = w + d * mm * .50 + no * mm * .24  # dos de la main gauche
    def rond(c): c.fond(BLEU); c.forme(cercle(.5, .5, .30, 16), FER, trait=3); c.forme(cercle(.5, .5, .14, 12), '#d9b765')
    for g in (1, -1): k = V3(g, 1, 1); M.append(extrude('rond', cercle(0, 0, .021, 14), .012, .004, (c0 * k, (0, 0, -g) , nz(-d) * k), rond, 'main_G' if g > 0 else 'main_D', plume=.7, brille=.5))
    # grappin discret à droite, petit lanceur à gauche
    kD = V3(-1, 1, 1); e0 = (w - d * .060 + no * .078) * kD; dD = d * kD; M.append(tuyau('treuil', [e0 - dD * .034, e0 + dD * .034], [(0, .015, .015), (.1, .019, .019), (.9, .019, .019), (1, .012, .012)], lambda c: (c.fond(FER), c.bande(.40, .60, '#8d8798'), c.bande(.80, 1., BLEU)), 'avant_D', n=12, anneaux=5, net=1, brille=.5, plume=.8))
    for q in (-.9, 0, .9): t = nz(dD + V3(0, 0, 1) * q); M.append(tuyau('croc', [e0 + dD * .030, e0 + dD * .050 + t * .018, e0 + dD * .046 + t * .036 + V3(0, 0, 1) * q * .004, e0 + dD * .026 + t * .044], [(0, .0052, .0052), (.6, .0044, .0044), (1, .0008, .0008)], '#b9c0c6', 'avant_D', n=6, anneaux=7, net=.2, plume=.6, brille=.7))
    e1 = w - d * .060 + no * .078; M.append(tuyau('lanceur', [e1 - d * .036, e1 + d * .040], [(0, .012, .014), (.15, .016, .020), (.8, .016, .020), (1, .014, .017)], lambda c: (c.fond(FER), c.bande(.2, .32, '#8d8798'), c.bande(.88, 1., '#1f1c28')), 'avant_G', n=10, anneaux=4, net=1, brille=.5, plume=.8))
    # ── pantalon bouffant ──
    M.append(tuyau('hanches', [(0, 1.130, 0), (0, hy - .070, 0)], [(0, .140, .108), (.35, .148, .112), (.75, .150, .116), (.92, .118, .100), (1, .07, .075)], lambda c: (c.fond(NUIT), c.trait([(-7, .40), (-9, .62), (-3, .80)], 4.4), c.trait([(7, .44), (9, .66), (4, .82)], 4.4), c.trait([(-34, .86), (0, .92), (36, .90)], 4.4), *[c.trait([(g * 34, .46), (g * 30, .66), (g * 50, .76)], 7, '#6f98a4', (.4, 1, 1, .4)) for g in (1, -1)]), 'bassin', n=26, anneaux=9, sq=2.4, net=.4))
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pp(c):
        c.fond(NUIT); c.forme([(-190, .245), (190, .245), (190, .43), (-190, .43)], BANDE); c.ligne([(-180, .245), (180, .245)], 4.6); c.ligne([(-180, .43), (180, .43)], 4.6)
        c.trait([(-46, .52), (-18, .56), (8, .54)], 4.4, '#292539'); c.trait([(-50, .86), (-26, .72), (4, .74)], 5, '#292539'); c.trait([(34, .84), (48, .70), (64, .66)], 4.6, '#292539'); c.trait([(140, .62), (172, .58)], 4.6, '#292539'); c.trait([(-170, .80), (-130, .74)], 4.6, '#292539'); c.ligne([(90, 0), (90, 1)], 3.6, '#292539'); c.ligne([(-180, .885), (180, .885)], 5)
    y1 = .415; m = tuyau('jambe_G', [h + [-.004, .060, 0], h + [.004, -.10, .002], k + [.012, .02, .006], V3(k[0] + .014, y1, .004)], [(0, .086, .104), (.18, .098, .110), (.42, .104, .110), (.66, .122, .122), (.80, .125, .125), (.885, .096, .098), (.90, .098, .100), (1, .092, .094)], pp, ['bassin', 'cuisse_G', 'jambe_G'], n=18, anneaux=17, sq=2.3, net=.55, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .009); M += [m, reflet(m)]
    # revers de fourrure
    X = an[0] + .012; m = tuyau('revers_G', [(X, .450, .0), (X, .300, -.002)], [(0, .070, .072), (.10, .104, .106), (.34, .116, .118), (.70, .119, .121), (.90, .106, .108), (1, .078, .080)], lambda c: (c.fond(CLAIR), c.ligne([(-180, .40), (-52, .46), (-46, .60), (14, .62), (20, .48), (180, .40)], 5)), 'jambe_G', n=20, anneaux=11, net=.15); m.v[:, 0] = np.maximum(m.v[:, 0], .009); M += [m, reflet(m)]
    # ── bottes énormes ──
    def pb(c):
        c.fond(BLEU); c.forme([(8, -.02), (64, -.02), (60, .74), (34, 1.02), (12, .9)], GRIS, trait=5); c.forme([(18, .10), (48, .10), (48, .42), (18, .42)], FER); c.ligne([(-60, 0), (-60, 1)], 4); c.trait([(140, .5), (172, .56)], 4)
    X = an[0] + .010; m = tuyau('tige_G', [(X, .340, -.010), (X, .070, -.008)], [(0, .078, .082), (.3, .076, .080), (.7, .078, .088), (1, .086, .098)], pb, ['jambe_G', 'pied_G'], n=18, anneaux=9, net=.4, dur=.02); M += [m, reflet(m)]
    def pbt(c): c.fond(BLEU); c.trait([(-70, .36), (0, .30), (70, .36)], .1); c.trait([(150, .2), (180, .42)], 4)
    m = boule('bout_G', (X + .012, .074, .118), (.100, .114, .126), BLEU, ['pied_G', 'orteil_G'], n=20, m=13, deforme=lambda q: np.stack([np.ones(len(q)), np.where(q[:, 1] < 0, .55, 1.), np.ones(len(q))], 1), plume=1.1); M += [m, reflet(m)]
    ct = [(X + .012 + math.sin(t) * .093 * (1 if abs(t) < 1.7 else .92), .112 + math.cos(t) * (.124 if abs(t) < math.pi / 2 else .222)) for t in np.linspace(-math.pi, math.pi, 25)[:-1]]
    m = extrude('semelle_G', [(x, -z) for x, z in ct], .036, .006, ((0, .018, 0), (1, 0, 0), (0, 0, -1)), FER, ['pied_G', 'orteil_G'], dur=.02); m.v[:, 1] = np.maximum(m.v[:, 1], 0); M += [m, reflet(m)]
    ma = [dict(f='poly', p=[(-.02, -.02), (1.02, -.02), (1.02, .60), (.90, .66), (.74, .70), (.60, .675), (.46, .70), (.30, .745), (.16, .775), (-.02, .80)], col=OMB)]
    V_ = dict(trait=ENCRE, peau=CLAIR, oeil=dict(x=.178, y=.640, l=.128, h=.112, t=.0115, iris='#cfb97e', pupille='#b99449', blanc='#dfe5e2', rx=.36, ry=.86, repos=.46, queue=.02, iy=-.16, vers=.06), base=dict(c=1.1, w=1.), bouche=dict(y=.835, l=.090, t=.0125), marques=ma)
    return s, M, dict(nom='Silva', visage=V_, chaines=ch, souples=so, encre=ENCRE)
