"""Lysia, d'après son dessin : tignasse qui rebique, épi en cœur, grande mèche ronde sur l'œil droit, œil noir étoilé cerné de pointes, sourire en coin à boucle, deux nattes géantes à nœuds roses, câble à prise, semelles énormes à barres.
Fabrique : python tapes/outils/perso/lysia.py [sortie.glb]"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_quatre import *
from outils_quatre import chaine_os as _chaine
def chaine_os(s, nom, pts, pere='tete'): return _chaine(s, nom, pere, pts, len(pts) - 1)
ENCRE = '#221935'; CHEV, CHEV2, PEAU, BLANC, GILET, JUPE, PANT, GANT, BLEU, ROSE, CABLE, GUETRE = '#4a3d64', '#594a7a', '#ddd0f0', '#ddd3ea', '#362e4c', '#4b4166', '#4c4070', '#34294f', '#2f2662', '#b0647f', '#40365a', '#aa9cc8'
def chaussures(s):
    """Souliers géants : une seule semelle taillée en long losange, barrée dessous ; dessus bleu nuit à liseré clair."""
    F = Pied(s, .740, .180, .066, 20, .26); COL, CL = '#cfc2e8', '#8a7db4'
    def dessous(c): c.fond('#cbbcea'); c.forme([(-.1, -.1), (.30, -.1), (.36, 1.1), (-.1, 1.1)], '#b9a8de'); [c.ligne([(-.1, u + .025), (1.1, u - .025)], 6) for u in (.07, .15, .25, .37, .49, .61, .73, .85)]
    M = F.semelle([0, .14, .36, .62, .80, .94, 1], [.62, .74, .90, 1., .92, .70, .56], [(0, .104), (.5, .094), (.8, .104), (1, .122)], [(0, .012), (.12, 0), (.82, 0), (1, .022)], [(0, .95), (.14, 1.), (.88, 1.), (1, .97)], lambda c: (c.fond(COL), c.ligne([(-180, .16), (180, .16)], 5)), dessous, n=30, p=4.6)
    def pd(c):
        c.fond(BLEU)
        for g in (0, 1):
            y = lambda q: 1 - q if g else q
            c.forme([(.10, y(-.1)), (.34, y(-.1)), (.30, y(.30)), (.16, y(.36))], '#282054', trait=5); c.forme([(.34, y(-.1)), (1.1, y(-.1)), (1.1, y(.10)), (.80, y(.13)), (.52, y(.10))], '#3f3478', trait=5); c.trait([(.30, y(.12)), (.40, y(.30)), (.44, y(.46))], 6); c.trait([(.50, y(.20)), (.56, y(.34)), (.57, y(.48))], 5)
        c.forme([(.62, .20), (.74, .30), (.82, .46), (.70, .40)], '#5246a0'); c.forme([(.80, .60), (.90, .52), (.97, .66), (.86, .80)], '#453a8c'); c.trait([(.66, .10), (.77, .30), (.77, .70), (.66, .90)], 11); c.trait([(.86, .22), (.92, .40), (.92, .60), (.86, .78)], 8); c.trait([(.60, .5), (.75, .5)], 7)
    M.append(F.dessus([.05, .11, .22, .34, .46, .58, .70, .82, .92, .97], [.46, .56, .69, .76, .82, .88, .86, .76, .56, .32], [.120, .165, .190, .186, .164, .136, .114, .094, .064, .026], [(0, .108), (.2, .096), (.5, .084), (.8, .092), (1, .108)], pd, p=2.3))
    M.append(F.col(.30, .19, (.084, .092), (.098, .116), lambda c: (c.fond(BLEU), c.bande(-.1, .16, '#5f5494'), c.ligne([(-180, .16), (180, .16)], 4)), .0))
    return M + [reflet(m) for m in M]
def fabrique():
    H = 1.74; s = rig(H=H, tete=.348, epaule=.122, hanche=.104, jambe=.500, bras=.220, avant=.205, main=.128, pied=.29, cou=.035); f_ = 1.05; M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .178, -.002); R = V3(.192, .180, .180); chs = {}; sou = {}; tp = crane(Hc, R)
    K = .000560; D = releve(612, 752, K, Hc)  # pixels du dessin (tête agrandie deux fois)
    TT = tete_ronde(Hc, R * [.99, 1, 1], PEAU, .10, .07, n=22, m=16, pointu=.36, bas=1.16); M.append(TT); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .046, .044), (1, .054, .048)], PEAU, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=.5))
    # ── cheveux ──
    def pc(c): c.fond(CHEV)
    M.append(boule('calotte', Hc + [0, .014, -.014], R * [1.08, 1.12, 1.14], CHEV, 'tete', n=20, m=11, deforme=lambda d: 1 - .20 * ss(.0, .16, d[:, 2] - .36 - .60 * np.maximum(d[:, 1], 0) ** 1.5 + .35 * np.maximum(-d[:, 1], 0))))
    dev = casque(Hc, R[0] * 1.14, R[1] * 1.18, R[2] * 1.12)
    def piece(nom, px, z0, T, traits=(), os_=None, **k):
        P = D(px); q = plan(P, D); att = 'tete'
        if os_:
            att = ['tete']
            for i, o in enumerate(os_): a = chaine_os(s, f'ch_{nom}{"abcd"[i]}', [V3(*p, float(z0(p[0], p[1]))) for p in D(o)]); chs[nom + str(i)] = a; sou[a[0]] = dict(raide=190, amorti=9, max=.35, poids=.08); att += a
            att = ('chaine', att)
        M.append(galbe('m_' + nom, P, z0, T, lambda c: (c.fond(CHEV), [c.trait(q(t), e, ENCRE, pr) for t, e, pr in traits]), att, **k))
    # toute la silhouette de la tignasse, d'un trait : vagues du dessus, pointe, grand crochet, petites boucles
    MASSE = [(690, 290), (735, 300), (806, 330), (850, 300), (892, 306), (925, 345), (962, 408), (1030, 458), (1110, 466), (1172, 452), (1219, 422), (1180, 500), (1098, 580), (1180, 547), (1262, 570), (1312, 638), (1328, 704), (1316, 760), (1290, 702), (1240, 666), (1196, 690), (1186, 742), (1212, 802), (1262, 836), (1312, 845), (1374, 832), (1292, 876), (1250, 890), (1276, 920), (1240, 1000), (1180, 1052), (1126, 1096), (1108, 1010), (1090, 984), (1070, 1010), (1040, 1060), (900, 1090), (612, 1100), (420, 1060), (300, 960), (218, 850), (186, 806), (206, 768), (160, 802), (122, 776), (162, 740), (106, 724), (88, 684), (110, 650), (114, 686), (150, 706), (194, 696), (214, 660), (222, 590), (242, 530), (342, 506), (384, 450), (436, 398), (500, 420), (566, 412), (630, 334)]
    def enfle(L):  # la tignasse s'élargit, le tour du visage ne bouge pas
        o = []
        for x, y in L: u, v = x - 612, y - 760; k = np.clip((math.hypot(u, v) - 380) / 120, 0, 1); o.append((612 + u * (1 + (.17 if u < 0 else .07) * k), 760 + v * (1 + .09 * k * (v < 0))))
        return o
    MASSE = enfle(MASSE); piece('masse', MASSE, lambda x, y: -.030 - .10 * np.clip(np.abs(x) - .17, 0, 1), .105, [([(1096, 580), (1130, 556)], 5, (1, .1)), ([(806, 330), (820, 360)], 5, (1, .1))], [[(960, 480), (1080, 520), (1219, 422)], [(1050, 640), (1230, 610), (1316, 760)], [(1050, 860), (1200, 850), (1374, 832)], [(260, 720), (180, 730), (88, 684)]], larg=.075, pas=.038, dos=.9)
    m = M[-1]; e_ = m.v - Hc; m.plume = np.where((np.hypot(e_[:, 0] / R[0], e_[:, 1] / R[1]) < 1.36) & (e_[:, 1] > -.16), 0., 1.)
    # grande mèche ronde sur l'œil droit et balayage du front
    FR = [(690, 300), (780, 335), (880, 350), (930, 420), (955, 520), (924, 560), (840, 590), (740, 604), (655, 582), (600, 528), (604, 600), (570, 690), (556, 790), (520, 856), (500, 822), (490, 862), (516, 932), (452, 912), (396, 880), (338, 818), (314, 752), (300, 846), (276, 770), (266, 690), (240, 600), (300, 520), (384, 455), (440, 405), (566, 412), (630, 340)]
    piece('frange', FR, lambda x, y: dev(x, y) + .006, .040, [([(368, 542), (300, 598), (268, 690)], 5.5, (.1, 1, .6)), ([(586, 480), (598, 505), (601, 530)], 6, (.1, 1)), ([(516, 536), (548, 620), (560, 700)], 5.5, (.1, 1, .5)), ([(780, 456), (860, 492), (924, 560)], 6, (.1, 1, .8))], pas=.024)
    # mèches qui enserrent les joues, bout en crochet
    JG = [(925, 540), (955, 620), (960, 700), (940, 772), (896, 806), (846, 796), (868, 838), (906, 854), (930, 900), (1000, 940), (1040, 860), (1050, 700), (1010, 560)]
    piece('joueG', JG, lambda x, y: dev(x, y) * .92 + .006, .030, [([(900, 854), (930, 848), (956, 834)], 5, (1, .6, .1))], pas=.019)
    JD = [(300, 700), (250, 760), (215, 840), (290, 950), (390, 1034), (480, 1052), (520, 1016), (512, 945), (492, 978), (446, 990), (398, 944), (374, 880), (336, 800)]
    piece('joueD', JD, lambda x, y: dev(x, y) * .85 + .010, .030, pas=.019)
    # côtés et arrière : une tignasse continue, frisottée, dont chaque boucle rebique
    def nappe_ch(nom, LL, idx, **k):
        n = len(LL); a = ['tete']; _, f = chevelure(nom, Hc, R, LL, CHEV, 'tete', **k)
        for i in idx: l = chaine_os(s, f'ch_{nom}{i}_', [f(2 * i, u) for u in (.6, .8, 1)]); chs[nom + str(i)] = l; sou[l[0]] = dict(raide=190, amorti=9, max=.35, poids=.10); a += l
        M.extend(chevelure(nom, Hc, R, LL, chev_peint(CHEV, n // 2 + 1, ENCRE, 6.5, .55), ('chaine', a), **k)[0])
    nappe_ch('nuque', [(50, -.04, 1.08), (62, -.200, 1.16, 6), (74, -.13, 1.20), (86, -.245, 1.62, 12), (99, -.165, 1.30), (112, -.215, 1.80, -12), (124, -.19, 1.34), (137, -.330, 1.72, 10), (150, -.21, 1.32), (164, -.300, 1.78, -12), (177, -.22, 1.32), (190, -.350, 1.68, 10), (203, -.21, 1.32), (216, -.290, 1.80, 12), (229, -.20, 1.34), (243, -.325, 1.74, -12), (256, -.17, 1.32), (270, -.235, 1.84, 12), (283, -.13, 1.22), (296, -.225, 1.50, -10), (310, -.04, 1.08)], (3, 5, 7, 9, 11, 13, 15, 17), k0=1.05, k=1.24, haut=6., nt=5, creux=.07, tuck=.05, sup=3.6)
    nappe_ch('dessus', [(70, .06, 1.16), (84, -.030, 1.66, -10), (98, .035, 1.30), (114, -.095, 1.84, 12), (131, .010, 1.36), (148, -.060, 1.92, -12), (165, -.005, 1.36), (182, -.125, 1.80, 12), (199, .000, 1.36), (215, -.050, 1.94, 12), (232, .010, 1.36), (248, -.105, 1.80, -12), (263, .035, 1.30), (277, -.020, 1.72, 10), (290, .06, 1.16)], (3, 7, 11), k0=1.05, k=1.30, haut=6., nt=5, creux=.07, tuck=.0, sup=3.2)
    # épi en cœur : une seule mèche, fine à la racine, qui s'enroule et finit en grosse goutte
    CO = [(545, 420), (585, 340), (640, 235), (655, 150), (620, 82), (550, 62), (470, 86), (402, 150), (334, 106), (256, 124), (218, 200), (262, 276), (338, 272), (366, 222)]; CO = [(560, 420), (600, 345), (648, 250), (660, 160), (618, 92), (545, 78), (474, 104), (418, 168), (350, 112), (268, 128), (236, 206), (276, 278), (356, 292), (420, 250)]; b_ = np.array([560, 400.]); CO = [tuple(b_ + (np.array(q) - b_) * .80) for q in CO]; P = [V3(*p, .015 - .010 * i / 33 + .016 * max(0, i - 25) / 8) for i, p in enumerate(D(fin(CO, 34)))]
    a = chaine_os(s, 'ch_coeur', [P[0], P[10], P[21]]); chs['co'] = a; sou[a[0]] = dict(raide=260, amorti=9, max=.28, poids=.05); M.append(tuyau('coeur', P, [(0, .014, .014), (.25, .025, .023), (.5, .036, .031), (.62, .032, .029), (.76, .042, .036), (.90, .042, .036), (.97, .030, .028), (1, .010, .010)], CHEV, ('chaine', ['tete', *a]), n=9, anneaux=24, lisse_chemin=1, net=.0))
    # ── nattes : maillons ronds, serrés, qui se chevauchent ──
    def natte(nom, P, W, peint, att, pas=.44, n=8, m=6):
        f, L = le_long(P, np.linspace(0, 1, 200)); T, X, Z = reperes(f, (0, 0, 1)); o = []; y = 0.; k = 0; us = np.linspace(0, 1, 200)
        while y < L:
            u = y / L; w = np.interp(u, np.linspace(0, 1, len(W)), W); c, t_, x, z = [np.array([np.interp(u, us, q[:, i]) for i in range(3)]) for q in (f, T, X, Z)]; g = 1 if k % 2 else -1; a = nz(x * g * .80 - t_ * .60); ro = np.stack([np.cross(a, z), a, z], 1)
            o.append(boule(f'{nom}_l', c + x * g * w * .40, np.array([w * .66, w * .98, w * .80]), peint, att, n=n, m=m, deforme=lambda d: np.stack([.84 + .24 * d[:, 1], np.ones(len(d)), .86 + .20 * d[:, 1]], 1), rot=ro, feuille='natte', plume=.9, ao=.98)); y += w * pas; k += 1
        return o
    def pn(c):
        c.fond(CHEV); c.degrade(.0, .55, CHEV2, .9, 0.); c.degrade(.62, 1., '#352b4c', 0., .9)
        for a in (-120, 60): c.trait([(a, .22), (a + 26, .40), (a + 20, .60)], 4, ENCRE, (.1, 1, .1))
    for g, S in ((1, 'G'), (-1, 'D')):
        P = [V3(.120 * g, ny + .06, -.170), V3(.280 * g, ny - .04, -.250), V3(.500 * g, 1.14 * f_, -.270), V3(.650 * g, .90 * f_, -.240), V3(.665 * g, .64 * f_, -.140), V3(.600 * g, .42 * f_, .030), V3(.640 * g, .37 * f_, .200), V3(.770 * g, .38 * f_, .330)]; N = 7; Q, _ = le_long(P, np.linspace(0, 1, N + 1)); T = nz(Q[-1] - Q[-2]); q = V3(Q[-1] + T * .17); a = chaine_os(s, 'natte' + S, [*Q[:-1], q]); chs['n' + S] = a; sou[a[0]] = dict(raide=95, amorti=6, max=.5, poids=.7); att = ('chaine', ['tete', *a]); M += natte('natte', P, [.074, .102, .120, .124, .116, .098, .072], pn, att, pas=.53, n=8, m=6); e = Q[-1]
        for k in range(5): d = (k - 2) / 2; X = V3(1, 0, .2 * g); M.append(lame('touffe', [e - T * .01, e + T * .07 + X * d * .034 + [0, 0, .022 * (1 if k % 2 else -1)], e + T * .135 + X * d * .050, e + T * (.20 - .02 * abs(d)) + X * d * .034], [.018, .030, .024, 0], .7, (0, 0, 1 if k % 2 else -1), pc, att, n=5, plume=.8))
        M += noeud('noeud', e + T * .012 + [0, 0, .010], (1, .10 * g, .18 * g), nz(-T + V3(0, .8, 0)), (0, .1, 1), .235, att, ROSE)
    # ── câble et prise ──
    P = [V3(.01, hy + .040, -.05), V3(-.06, hy - .015, -.17), V3(-.22, hy - .060, -.27), V3(-.44, hy + .010, -.34), V3(-.62, 1.07, -.38), V3(-.76, 1.28, -.40), V3(-.80, 1.52, -.40), V3(-.68, 1.71, -.38), V3(-.50, 1.70, -.35), V3(-.415, 1.55, -.33)]; Q, _ = le_long(P, np.linspace(0, 1, 8)); d = nz(P[-1] - P[-2]); e = P[-1]; a = chaine_os(s, 'cable', [*Q[:-1], e + d * .12], 'bassin'); chs['ca'] = a; sou[a[0]] = dict(raide=150, amorti=8, max=.30, poids=.12); att = ('chaine', ['bassin', *a])
    M.append(tuyau('cable', P, [(0, .046, .046), (.9, .046, .046), (1, .042, .042)], CABLE, att, n=9, anneaux=30, lisse_chemin=1, brille=.5))
    M.append(tuyau('prise', [e - d * .035, e + d * .095], [(0, .044, .044), (.18, .050, .046), (.30, .080, .056), (.88, .082, .058), (1, .066, .046)], lambda c: (c.fond(CABLE), c.ligne([(-180, .30), (180, .30)], 4, '#6d6288')), att, n=12, anneaux=7, sq=3, net=.8, brille=.5)); x = nz(np.cross(d, (0, 0, 1)))
    for g in (1, -1): M.append(extrude('broche', [(-.021, 0), (.021, 0), (.021, .092), (-.021, .092)], .013, .003, (e + d * .088 + x * g * .038, x, d), lambda c: (c.fond('#d8cfe2'), c.forme([(.5 + .24 * math.cos(q), .26 + .11 * math.sin(q)) for q in np.linspace(0, 6.28, 14)], '#2a2140')), att, brille=.8, plume=.7))
    # ── buste ──
    def pv(c):
        c.fond(GILET); c.forme([(-26, -.02), (26, -.02), (13, .26), (11, 1.02), (-11, 1.02), (-13, .26)], BLANC, trait=4)
        for i in range(5): y = .30 + i * .13; c.ligne([(-15, y), (15, y + .09)], 5, '#2c2440'); c.ligne([(15, y), (-15, y + .09)], 5, '#2c2440')
        for g in (1, -1): c.trait([(g * 15, .26), (g * 34, .10), (g * 50, .02)], 4.4); c.trait([(g * 60, .30), (g * 44, .55), (g * 40, .98)], 4.4); c.trait([(g * 98, .24), (g * 92, .6), (g * 96, 1)], 3.8); c.trait([(g * 78, .60), (g * 46, .74), (g * 18, .96)], 4.2); c.trait([(g * 70, .40), (g * 40, .34)], 3.6)
        for g in (1, -1): c.trait([(g * 140, .10), (g * 150, .5), (g * 160, 1.)], 4.2)
    M.append(tuyau('gilet', [(0, sy + .008, -.012), (0, hy + .085, -.002)], [(0, .056, .054), (.07, .104, .074), (.17, .128, .086), (.38, .126, .094), (.72, .108, .084), (1, .112, .086)], pv, ['bassin', 'colonne', 'torse'], n=20, anneaux=10, sq=2.35, net=.5, dur=.05))
    # col blanc à pointes, ras-de-cou à bouton
    M.append(tuyau('col', [(0, sy + .036, -.012), (0, sy - .012, -.010)], [(0, .070, .064), (.5, .078, .070), (1, .086, .072)], lambda c: (c.fond(BLANC), c.bande(-.1, .12, '#2c2440')), ['cou', 'torse'], n=16, anneaux=3, net=1, dur=.02))
    for g in (1, -1): M.append(extrude('pointe_col', [(.004 * g, .022), (.050 * g, .030), (.066 * g, .002), (.036 * g, -.046), (.008 * g, -.004)], .012, .003, ((0, sy + .006, .072), (1, 0, -.30 * g), (0, 1, -.35)), lambda c: (c.fond(BLANC),), 'torse', plume=.8, feuille='pc%d' % g))
    M.append(tuyau('ras', [(0, ny + .012, -.008), (0, ny - .024, -.010)], [(0, .054, .052), (.2, .057, .055), (.8, .058, .056), (1, .055, .053)], '#2c2440', ['cou', 'torse'], n=14, anneaux=4, net=1, plume=.7))
    M.append(boule('bouton', (0, sy + .012, .078), (.013, .013, .009), ROSE, 'torse', n=10, m=6, plume=.7, brille=.6))
    # ceinture de tissu blanc froissé, sacoche
    M.append(tuyau('ceinture', [(0, hy + .108, -.002), (0, hy + .030, 0)], [(0, .112, .088), (.15, .124, .099), (.5, .127, .102), (.85, .134, .108), (1, .124, .098)], lambda c: (c.fond(BLANC), [c.trait([(q, .30 + .1 * (k % 2)), (q + 38, .52), (q + 80, .44)], 4.2) or c.trait([(q + 30, .72), (q + 62, .82), (q + 92, .74)], 3.6) for k, q in enumerate(range(-175, 120, 58))]), ['bassin', 'colonne'], n=26, anneaux=7, sq=2.35, net=.7))
    for i, (yy, a0) in enumerate(((.092, .012), (.066, -.014), (.042, .010))): M.append(tuyau('pli', [V3(math.sin(q) * .130, hy + yy + a0 * math.sin(q + i), math.cos(q) * .106) for q in np.linspace(-math.pi, math.pi, 13)], [(0, .015, .011), (1, .015, .011)], lambda c: (c.fond(BLANC), c.trait([(40, .1), (70, .4), (30, .6), (60, .9)], 4)), ['bassin', 'colonne'], n=5, anneaux=12, bouts=(False, False), net=1))
    M.append(extrude('sacoche', [(-.070, .060), (.062, .068), (.080, .0), (.050, -.086), (-.042, -.094), (-.078, -.024)], .052, .012, ((-.190, hy - .030, .135), (.62, 0, .78), (.10, 1, .30)), lambda c: (c.fond('#5b5077'), c.trait([(.05, .38), (.42, .56), (.92, .34)], 4), c.ligne([(.42, .56), (.40, .72)], 4), c.trait([(.3, .85), (.7, .86)], 3)), 'bassin'))
    # ── jupe en éventail ──
    NP = 12; y0, y1 = hy + .050, .490
    def pj(c):
        c.fond(JUPE); w = 360 / NP
        for i in range(NP):
            a = -180 + i * w; c.forme([(a, -.05), (a + w * .5, -.05), (a + w * .5, 1.05), (a, 1.05)], JUPE); c.forme([(a + w * .5, .02), (a + w * .98, .0), (a + w * 1.02, 1.05), (a + w * .56, 1.05)], '#3f3657'); c.ligne([(a, .0), (a, 1.02)], 5); c.trait([(a + w * .5, .16), (a + w * .52, .6), (a + w * .5, 1.02)], 4., ENCRE, (.1, .7, 1))
    def tri(a): q = ((a + 180) / 360 * NP) % 1; return np.where(q < .5, 1 - 4 * np.abs(q - .25), -1 + 4 * np.abs(q - .75))
    ju = tuyau('jupe', [(0, y0, 0), (0, y1, 0)], [(0, .124, .098), (.08, .146, .122), (.45, .400, .370), (1, .580, .520)], pj, 'bassin', n=NP * 4, anneaux=6, sq=2.1, net=.3, bouts=(True, False), module=lambda u, an: 1 + .13 * u * tri(an))
    an, t = ju.uv[:, 0] * 360 - 180, ju.uv[:, 1]; an = np.where(t < .001, 0, an); ju.v[:, 1] -= (t ** 6) * (.105 * tri(an) + .024 * np.cos(np.radians(an * 3))); ju.n = norm_l(ju.v, ju.f)
    def wj(v):
        t = np.clip((y0 - v[:, 1]) / (y0 - y1), 0, 1); f = ss(-.02, .10, v[:, 2]); x = np.clip(v[:, 0] / (.16 - .05 * f), -1, 1); k = ss(.05, 1., t) * .42 * (1 - f) + ss(-.05, .42, t) * .46 * f; g = .5 + .5 * np.sign(x) * np.abs(x) ** .8; j = (1 - ss(-.06, .04, v[:, 2])) * ss(.45, 1., t) * .55; return np.stack([1 - k, k * g * (1 - j), k * (1 - g) * (1 - j), k * g * j, k * (1 - g) * j], 1) + 1e-6
    ju.att = Libre(['bassin', 'cuisse_G', 'cuisse_D', 'jambe_G', 'jambe_D'], wj); M.append(ju)
    # ── manches et épaulettes ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; P = [a - d * .035 + [0, .002, 0], a, b, w + d * .010]
    def pm(c):
        c.fond(BLANC)
        for A in (4, 176): c.trait([(A - 34, .30), (A + 4, .38), (A - 14, .52)], 4.6, plein=(.15, 1, .15), lisse=False); c.trait([(A + 40, .44), (A + 14, .66)], 4.4); c.trait([(A - 34, .62), (A - 6, .70), (A - 26, .88)], 4.6, plein=(.15, 1, .15), lisse=False); c.trait([(A + 34, .74), (A + 26, .90)], 4)
        c.trait([(82, .24), (90, .40), (80, .54)], 4.2, lisse=False); c.trait([(-92, .5), (-84, .66), (-96, .80)], 4.2, lisse=False)
    m = tuyau('manche_G', P, [(0, .040, .042), (.10, .054, .055), (.30, .056, .056), (.46, .050, .051), (.56, .058, .058), (.78, .072, .074), (1, .084, .088)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=14, anneaux=13, net=.6, dur=.022); M += [m, reflet(m)]
    def pr(c):
        c.fond(BLANC); c.ligne([(-180, .10), (180, .10)], 4); c.ligne([(-180, .86), (180, .86)], 6, '#2c2440'); c.bande(.975, 1.1, '#2c2440')
        for A in (62, -118): c.forme([(A, .74), (A - 13, .46), (A - 11, .32), (A - 4, .30), (A, .40), (A + 4, .30), (A + 11, .32), (A + 13, .46)], '#2c2440', True)
    m = tuyau('revers_G', [w - d * .045, w + d * .040], [(0, .080, .084), (.06, .089, .093), (.93, .100, .104), (1, .088, .092)], pr, 'avant_G', n=14, anneaux=5, net=1); M += [m, reflet(m)]
    NZ = 6; m = tuyau('epaulette_G', [a - d * .062 + [0, .012, 0], a - d * .01 + [0, .004, 0], a + d * .100], [(0, .034, .040), (.16, .060, .064), (.45, .072, .074), (1, .080, .082)], lambda c: (c.fond(GILET), c.trait([(80, .1), (92, .45), (84, .9)], 4.2), c.trait([(-20, .3), (4, .52), (0, .8)], 4), c.trait([(170, .3), (150, .6)], 4)), ['torse', 'epaule_G', 'bras_G'], n=NZ * 4, anneaux=8, net=.4, bouts=(True, False), dur=.022); q = m.uv[:, 0] * NZ % 1; m.v += d * ((m.uv[:, 1] ** 5) * (.022 - .060 * np.abs(q - .5)))[:, None]; m.n = norm_l(m.v, m.f); M += [m, reflet(m)]
    M += mains_dessin(s, GANT, larg=1.10, gros=.98, long=1.95, courbe=.22, pointe=.40, ecart=2.6)
    # ── jambes ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    m = tuyau('jambe_G', [h + [-.030, .040, 0], h + [-.004, -.05, .002], k + [.010, 0, .004], an + [.010, .200, .002]], [(0, .050, .076), (.2, .078, .090), (.6, .082, .090), (.8, .080, .086), (1, .070, .076)], lambda c: (c.fond(PANT), c.trait([(-40, .58), (0, .62), (38, .57)], 4), c.trait([(130, .6), (170, .56)], 4), c.trait([(70, .3), (84, .5), (80, .8)], 4)), ['bassin', 'cuisse_G', 'jambe_G'], n=12, anneaux=9, sq=2.2, net=.5, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += [m, reflet(m)]
    M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .055, 0)], [(0, .100, .080), (.5, .108, .086), (1, .06, .06)], PANT, 'bassin', n=12, anneaux=4, sq=2.3, net=.6, plume=0))
    # guêtres : tissu ample qui tombe en cloche sur la chaussure
    def pg(c):
        c.fond(GUETRE); c.degrade(.0, .35, '#8f82b2', .7, 0.); c.forme([(-30, .30), (-8, .20), (30, .16), (10, .70)], '#cfc3e6'); c.forme([(110, .30), (150, .22), (140, .80)], '#cfc3e6'); c.ligne([(-180, .05), (180, .05)], 3.6)
        c.trait([(-52, .14), (-34, .18)], 4.6); c.trait([(-28, .17), (8, .25), (-26, .60)], 5.2, plein=(.2, 1, .15), lisse=False); c.trait([(48, .14), (22, .46)], 5); c.trait([(-34, .40), (-30, .52), (-34, .64)], 4.4); c.trait([(100, .16), (84, .40), (96, .60)], 4.8); c.trait([(60, .62), (72, .84)], 4); c.trait([(150, .24), (176, .44), (160, .62)], 4.8); c.trait([(-150, .30), (-120, .52), (-134, .74)], 4.8); c.trait([(-92, .60), (-80, .84)], 4.2)
    NG = 8; GP = dict(G=([(-50, .20, 20, .34, .022, .034), (20, .34, -40, .60, .018, .032), (60, .16, 34, .66, .020, .036), (-70, .66, -14, .84, .018, .034), (110, .30, 160, .52, .020, .034), (160, .52, 120, .80, .018, .032), (200, .24, 250, .60, .018, .034)], .0), D=([(-34, .16, 40, .28, .022, .034), (40, .28, 10, .58, .020, .034), (-56, .40, -20, .78, .020, .036), (30, .70, 70, .90, .018, .032), (100, .22, 150, .60, .020, .034), (190, .40, 240, .56, .020, .034), (210, .72, 160, .90, .018, .032)], 1.3))
    for S in 'GD':
        L_, ph = GP[S]; m = tuyau('guetre_' + S, [k + [.010, .055, .0], k + [.018, -.10, .006], an + [.030, .125, .014]], [(0, .090, .098), (.05, .112, .120), (.22, .150, .160, .010, .006), (.34, .140, .150, -.004, .0), (.55, .176, .196, .020, .020), (.70, .170, .194, .020, .024), (.88, .218, .262, .046, .044), (1, .234, .285, .056, .056)], pg, ['jambe_G', 'cuisse_G'], n=24, anneaux=12, sq=2.3, net=.8, bouts=(True, False), dur=.02, feuille='guetre', module=lambda u, a, ph=ph: 1 + .10 * u * np.cos(np.radians(a * NG * .75) + ph) )
        plis3d(m, L_); m.att = 'jambe_G'; q = np.radians(m.uv[:, 0] * 360 - 180); m.v[:, 1] += (m.uv[:, 1] ** 4) * (.040 * np.cos(q * 5 + 1 + ph) + .022 * np.cos(q * 8 + ph) + .085 * np.maximum(np.cos(q), 0) ** 2); m.v[:, 0] = np.maximum(m.v[:, 0], .005); m.n = norm_l(m.v, m.f); M.append(m if S == 'G' else reflet(m))
    # cheville : touffe sombre et nœud rose devant la guêtre
    o = an + [.150, .215, .245]; X_ = nz(V3(1, 0, -.75)); Z_ = nz(V3(.6, .15, 1)); Bq = []
    for i in range(4): e_ = (i - 1.5) / 1.5; Bq.append(lame('touffe_chev', [o + [0, -.01, -.02], o + X_ * e_ * .05 + [0, .07, .0], o + X_ * e_ * .11 + [0, .135 - .03 * abs(e_), .01], o + X_ * e_ * .13 + [0, .20 - .05 * abs(e_), .03]], [.026, .036, .024, 0], .6, Z_, lambda c: c.fond('#362b4e'), 'jambe_G', n=5, c=6, plume=.8))
    Bq += noeud('noeud_chev', o, X_, (0, 1, 0), Z_, .120, 'jambe_G', ROSE); M += Bq
    M += chaussures(s)
    # ── visage relevé sur le dessin : amande au blanc visible, cils séparés, étoile irrégulière, sourire qui remonte dans la joue ──
    U = vers_visage(s, TT, lambda P: D([(364 + x / 2.2, 478 + y / 2.2) for x, y in P])); X0, Y0 = 790, 490
    MA = [(790 + (x - 790) * 1.05, 480 + (y - 480) * (1.20 if y > 480 else 1.10)) for x, y in [(440, 470), (500, 440), (590, 360), (640, 290), (668, 225), (730, 245), (760, 285), (830, 280), (900, 262), (940, 230), (950, 268), (1060, 268), (1125, 255), (1090, 330), (1040, 430), (1000, 500), (1065, 560), (1000, 550), (920, 540), (850, 560), (850, 630), (800, 615), (750, 600), (690, 630), (630, 690), (600, 740), (582, 775), (562, 740), (500, 765), (480, 730), (495, 680), (490, 600), (490, 545), (440, 490)]]
    ET = [(780, 418), (806, 460), (874, 438), (842, 486), (874, 512), (816, 524), (800, 548), (752, 556), (756, 514), (716, 498), (764, 480)]
    G = oeil_trace(U, [(508, 695), (530, 590), (560, 505), (620, 430), (700, 365), (780, 345), (900, 350), (1000, 372)], [(508, 695), (580, 650), (645, 610), (700, 598), (760, 594), (850, 572), (940, 510), (1000, 372)], .014, .010, (X0, Y0), [dict(p=[(X0 + 172 * math.cos(q), Y0 - 6 + 146 * math.sin(q)) for q in np.linspace(0, 6.283, 26)], col='#1b1329'), dict(p=ET, col='#ffffff')], masque=[dict(p=MA, col=ENCRE)], fond=[dict(p=[(500, 700), (560, 610), (640, 520), (720, 440), (1000, 380), (1000, 300), (500, 300)], col='#c3b6e2')], pend=0)
    V_ = dict(trait=ENCRE, peau=PEAU, marques=[dict(f='ligne', p=U(fin([(1012, 690), (1040, 742), (1030, 812)], 10)), col=ENCRE, l=.012)], oeil=dict(x=.200, y=.540, l=.152, h=.128, blanc='#fbf7ff', trace=G), oeilD=dict(non=1), base=dict(c=1.0, w=1.2), bouche=dict(x=.035, y=.815, l=.130, t=.0185, trace=U(fin([(340, 1120), (410, 1132), (510, 1106), (620, 1066), (730, 1012), (830, 942), (915, 860), (978, 775), (990, 735), (955, 722), (916, 748)], 26)), pr=[.3, .9, 1.05, 1, .9, .5]))
    if os.environ.get('COMPTE'):
        import collections; q = collections.Counter()
        for m in M: q[m.nom] += len(m.f)
        print(q.most_common(40))
    return s, M, dict(nom='Lysia', visage=V_, chaines=list(chs.values()), poses=poses(s, Hc), souples=sou, encre=ENCRE)

def poses(s, Hc):
    """« repos » : hanche sortie, une main griffue contre la joue, l'autre poignet cassé, tête penchée. « dessin » : assise, une jambe lancée vers nous semelle en avant, coude replié, joue dans la main."""
    y = s.hy; j = Hc + V3(.135, -.345, .150); r = pose_monde(s, dict(bassin=(2, 10, 4), colonne=(4, 4, -3), torse=(6, 0, -7), cou=(2, 4, 4), tete=(6, 10, 12), pied_D=(0, -6, 0), pied_G=(0, 18, 0)),
        dict(cuisse_D=((-.07, -1, .34), (-.35, 0, 1)), jambe_D=((.04, -1, -.10), (-.35, 0, 1)), cuisse_G=((.0, -1, -.04), (.3, 0, 1)), jambe_G=((.04, -1, -.12), (.35, 0, 1)), bras_D=((-.72, -1, .10), (0, 0, 1)), avant_D=((-.62, -.30, .75), (0, 1, .3)), main_D=((-.35, -1, .55), (0, .5, 1)), doigts_G=((-.55, .8, -.45), (1, .3, .6))),
        dict(G=dict(p=j, ref='tete', coude=(.8, -1, .35), main=(-.16, 1, .06), devant=(.5, .2, 1), dmain=(1, .1, .9))))
    d = pose_monde(s, dict(bassin=(-12, 6, 0), colonne=(8, 4, -2), torse=(22, 2, -5), cou=(8, 4, 4), tete=(4, 8, 14), pied_D=(-58, -10, 0), pied_G=(-4, 26, 0)),
        dict(cuisse_D=((-.34, .10, 1), (0, 1, -.1)), jambe_D=((-.10, -.10, 1), (0, 1, .1)), cuisse_G=((.34, -.02, 1), (0, 1, 0)), jambe_G=((.12, -1, .10), (.3, 0, 1)), bras_D=((-.55, -1, .45), (0, 0, 1)), avant_D=((.10, -.45, 1), (0, 1, .4)), main_D=((-.15, -1, .7), (0, .7, 1)), doigts_G=((-.55, .8, -.45), (1, .3, .6))),
        dict(G=dict(p=j, ref='tete', coude=(.5, -1, .5), main=(-.16, 1, .06), devant=(.5, .2, 1), dmain=(1, .1, .9))), appuis=('pied_G',)); return dict(repos=r, dessin=d)

if __name__ == '__main__': sortie(fabrique, 'lysia')
