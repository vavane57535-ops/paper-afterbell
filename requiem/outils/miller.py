"""Miller, démon de l'Underground : longs pics bleu nuit sur un œil, manteau d'officier, gilet pare-balles, bandages, flamme bleue au cou."""
from grands import *
ENCRE = '#0b0f22'; NUIT, NUIT2, GILET, SANGLE, METAL, BLEU, VIF, PEAU, BANDE, CHEV, CHEV2, PANT = '#1a2345', '#11172e', '#4d5b88', '#7c8bb8', '#b9c3d8', '#2a62e0', '#4aa3ff', '#efe9f8', '#e8e6f4', '#1a2450', '#3a62cf', '#343e66'
def tete_miller(M, Hc, R, peau, lueur=0.):
    t = boule('tete', Hc, R, peau, 'tete', n=32, m=20, lueur=lueur, deforme=lambda d: np.stack([1 - .20 * np.maximum(-d[:, 1], 0) ** 1.8, np.where(d[:, 1] < 0, 1 + .07 * np.maximum(d[:, 2], 0) * np.maximum(-d[:, 1], 0), 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); t.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(t); return t
def peint_pic(base=CHEV, clair=CHEV2, bout=BLEU, fort=1.):
    def f(c):
        c.fond(base); c.degrade(.0, .4, '#0e1430', .8, 0.); c.degrade(.62, 1., bout, 0., fort); c.forme([(100, .16), (124, .30), (118, .52), (104, .80), (108, .5), (96, .3)], clair, True); c.trait([(62, .04), (66, .40), (80, .72), (88, .97)], 5.4, ENCRE, (.1, 1, .9, .2)); c.trait([(136, .12), (128, .5), (100, .92)], 4.2, ENCRE, (.05, 1, .2)); c.trait([(268, .1), (270, .9)], 5, ENCRE)
    return f
def fabrique():
    s = rig(H=1.75, tete=.345, epaule=.150, hanche=.080, jambe=.515, bras=.255, avant=.235, main=.086, pied=.19, cou=.055); M = []; S = Souples(s); ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .170, -.002); R = V3(.170, .176, .164); tp = crane(Hc, R)
    tete_miller(M, Hc, R, PEAU)
    # oreilles pointues, anneaux
    for g in (1, -1): M.append(lame('oreille', [tp(84 * g, -4, .92), tp(92 * g, 5, 1.22), tp(102 * g, 20, 1.72)], [.030, .036, 0], .30, (g * .5, 0, 1), PEAU, 'tete', n=7, c=6, dos=.5, plume=.8))
    for y in (0, 1): M.append(boule('anneau', tp(90 + 4 * y, 0 + 7 * y, 1.20 + .13 * y) + [0, -.018, .010], .0105, METAL, 'tete', n=7, m=5, plume=.6, brille=1.))
    # ── cou bandé, col ──
    def pcou(c):
        c.fond(BANDE)
        for i, t in enumerate((.12, .30, .46, .62, .80)): c.trait([(-180, t + .05), (-60, t - .05), (40, t + .06), (180, t - .02)], 3.4, ENCRE, (.8, 1, .8))
    M.append(tuyau('cou', [(0, ny + .06, -.006), (0, sy - .06, -.012)], [(0, .054, .052), (.5, .050, .049), (1, .070, .060)], pcou, ['tete', 'cou', 'torse'], n=16, anneaux=6))
    # ── cheveux ──
    pc = peint_pic(); F_ = dict(feuille='pics')
    def L(nom, P, w, ep=.40, att='tete', n=10, dehors=None, c=7): m = lame(nom, P, w, ep, dehors or ('c', Hc - [0, .03, .03]), pc, att, n=n, c=c, **F_); m.taille = (.20, .40); M.append(m)
    def pique(nom, P, w, ep=.46, n=10, raide=130): l = S.chaine('ch_' + nom, 'tete', P[1:], min(3, len(P) - 2), raide, 8, .42, 1.); L(nom, P, w, ep, ('chaine', ['tete', *l]), n)
    M.append(boule('calotte', Hc + [0, .008, -.010], R * [1.08, 1.09, 1.12], CHEV, 'tete', n=26, m=14, deforme=lambda d: 1 - .17 * ss(.0, .16, d[:, 2] - .26 - .66 * np.maximum(d[:, 1], 0) ** 1.4 + .35 * np.maximum(-d[:, 1], 0))))
    # crête : trois grands pics dressés, jetés vers sa gauche
    ev = lambda th, r, z: Hc + R * V3(math.sin(math.radians(th)) * r, math.cos(math.radians(th)) * r, z)  # éventail vu de face, comme soufflé vers sa gauche
    for i, (P, w) in enumerate((([(-12, .84, .62), (0, 1.27, .28), (18, 1.88, -.25), (36, 3.05, -.75)], .150), ([(-42, .84, .45), (-36, 1.28, .10), (-22, 1.84, -.45), (-6, 2.85, -1.0)], .138), ([(24, .84, .50), (40, 1.28, .15), (57, 1.86, -.40), (71, 3.05, -.95)], .138), ([(-66, .86, .25), (-68, 1.27, -.05), (-64, 1.86, -.55), (-49, 2.95, -1.1)], .130), ([(62, .86, .15), (77, 1.26, -.15), (92, 1.86, -.65), (104, 3.0, -1.2)], .126), ([(-92, .86, .0), (-98, 1.26, -.3), (-102, 1.86, -.75), (-92, 3.0, -1.3)], .122))): pique(f'ev{i}', [ev(*q) for q in P], [w * .62, w, w * .62, 0], .44)
    pique('haut', [tp(180, 66, .98), tp(180, 52, 1.34), tp(182, 34, 1.95), tp(186, 26, 2.95)], [.08, .150, .110, 0], .42)
    for g, X in ((1, 'G'), (-1, 'D')):
        k = 1.06 if g < 0 else 1.
        pique('su' + X, [tp(128 * g, 36, .97), tp(142 * g, 24, 1.32), tp(148 * g, 2, 1.92 * k), tp(146 * g, -8, 2.95 * k)], [.07, .128, .096, 0], .44)
        pique('mi' + X, [tp(100 * g, 8, .97), tp(122 * g, -4, 1.30), tp(134 * g, -24, 1.86 * k), tp(134 * g, -32, 2.95 * k)], [.06, .112, .086, 0], .44)
        pique('ba' + X, [tp(118 * g, -14, .97), tp(140 * g, -34, 1.30), tp(148 * g, -54, 2.04), tp(144 * g, -62, 3.20)], [.05, .094, .074, 0], .42)
    pique('nu', [tp(180, 8, .98), tp(180, -20, 1.34), tp(180, -48, 1.96), tp(176, -62, 3.50)], [.07, .115, .090, 0], .42)
    # longues mèches de devant : l'une tombe sur la poitrine
    pique('lg', [tp(72, 34, 1.04), tp(80, -4, 1.20), tp(70, -42, 1.44), tp(54, -62, 2.34)], [.034, .050, .046, 0], .42, 11, 90)
    pique('ld', [tp(-76, 34, 1.04), tp(-84, -4, 1.22), tp(-74, -44, 1.52), tp(-50, -66, 2.72)], [.038, .058, .054, 0], .42, 11, 90)
    # grande mèche qui barre l'œil droit
    L('ba0', [tp(34, 72, 1.04), tp(4, 54, 1.20), tp(-18, 26, 1.24), tp(-27, -6, 1.24), tp(-20, -40, 1.24)], [.045, .080, .084, .058, 0], .30, n=12)
    L('ba1', [tp(20, 78, 1.05), tp(-34, 54, 1.21), tp(-47, 20, 1.27), tp(-50, -18, 1.32), tp(-40, -52, 1.50)], [.045, .078, .076, .052, 0], .32, n=12)
    L('fr0', [tp(24, 74, 1.05), tp(20, 48, 1.21), tp(10, 24, 1.24), tp(2, -1, 1.17)], [.036, .058, .042, 0], .32, n=9)
    L('fr1', [tp(34, 74, 1.05), tp(48, 48, 1.20), tp(56, 28, 1.23), tp(47, 7, 1.18)], [.040, .060, .042, 0], .32, n=9)
    L('fr2', [tp(48, 70, 1.03), tp(72, 44, 1.18), tp(74, 14, 1.23), tp(62, -14, 1.20)], [.036, .054, .040, 0], .32, n=9)
    # ── gilet pare-balles ──
    def pg(c):
        c.fond(GILET)
        for t in (.30, .40, .50): c.forme([(-52, t), (52, t), (52, t + .045), (-52, t + .045)], SANGLE, trait=2.6); [c.ligne([(a, t), (a, t + .045)], 2.2) for a in (-30, 0, 30)]
        c.ligne([(-52, .0), (-56, .26), (-56, 1)], 4.4); c.ligne([(52, 0), (56, .26), (56, 1)], 4.4); c.forme([(-50, .13), (-22, .13), (-22, .23), (-50, .23)], NUIT2, trait=3.4); c.forme([(-46, .155), (-32, .155), (-39, .21)], VIF)
        for g in (1, -1): c.trait([(g * 70, .4), (g * 92, .46), (g * 120, .43)], 4)
    M.append(tuyau('gilet', [(0, sy + .004, -.010), (0, hy + .055, 0)], [(0, .074, .060), (.05, .092, .080), (.14, .132, .108), (.42, .134, .112), (.72, .120, .102), (1, .126, .104)], pg, ['bassin', 'colonne', 'torse'], n=24, anneaux=12, sq=2.8, net=.4, dur=.05))
    for i, x in enumerate((-.066, .0, .066)): M.append(extrude('poche', [(-.028, .040), (.028, .040), (.030, -.040), (-.030, -.040)], .040, .010, ((x, hy + .205, .116 - abs(x) * .28), (1, 0, -x * 2.6), (0, 1, 0)), lambda c: (c.fond(GILET), c.forme([(-.1, -.1), (1.1, -.1), (1.1, .40), (.5, .50), (-.1, .40)], SANGLE, trait=5), c.forme([(.40, .34), (.60, .34), (.60, .54), (.40, .54)], METAL, trait=3)), ['colonne'], feuille='poche'))
    # ── pendentif : flamme bleue, sur deux os souples ──
    y0 = sy - .012; pt = V3(.010, sy - .165, .150); l = S.chaine('pend', 'torse', [(0.004, y0 - .03, .10), pt + [0, .042, 0], pt + [0, -.05, .004]], 2, 90, 5, .35, 2.)
    for g in (1, -1): M.append(tuyau('chainette', [(g * .070, sy + .030, .035), (g * .050, sy - .060, .112), pt + [g * .008, .048, 0]], [(0, .0062, .0062), (1, .0062, .0062)], lambda c: (c.fond(METAL), [c.bande(t / 9, t / 9 + .04, ENCRE) for t in range(1, 9)]), ['torse', l[0]], n=6, anneaux=8, plume=.7, brille=.9, lisse_chemin=1, dur=.03))
    M.append(tuyau('monture', [pt + [0, .052, 0], pt + [0, .030, 0], pt + [0, -.100, .010], pt + [0, -.112, .010]], [(0, .008, .008), (.12, .006, .006), (.68, .005, .005), (.80, .024, .018), (.95, .026, .020), (1, .014, .012)], METAL, l[1], n=10, anneaux=4, brille=1., plume=.8))
    pf = lambda c: (c.fond('#1d47d8'), c.forme([(-60, .30), (-25, .08), (0, .30), (28, .14), (62, .34), (40, .80), (0, .95), (-40, .80)], '#4aa9ff', True), c.forme([(-26, .50), (0, .30), (26, .52), (12, .80), (-12, .80)], '#eafaff', True))
    for Q, r in (([(0, -.052, 0), (0, -.022, .004), (.006, .018, .006), (-.010, .058, .010), (.012, .098, .006)], .036), ([(.018, -.040, 0), (.032, -.012, 0), (.034, .014, .002), (.050, .044, .002)], .020), ([(-.018, -.040, 0), (-.034, -.008, 0), (-.030, .018, .002), (-.048, .056, .002)], .021)): M.append(flamme('feu', [pt + np.array(q) - [0, .030, -.012] for q in Q], r, pf, l[1], n=10, anneaux=7, lueur=.85, plume=.8, feuille='feu'))
    # ── manteau d'officier ouvert, longues basques en pointes ──
    ys, X_, Z_ = [0, .035, .11, .30, .345, .46, .72, 1.], [.074, .158, .178, .142, .144, .186, .275, .385], [.072, .100, .126, .116, .118, .152, .225, .320]
    def manteau(A, T):
        t = np.radians(A); f = .5 - .5 * np.cos(t); dent = 1 - tri((A - 4) / 44.); bas = np.maximum(T - .35, 0) / .65; pli = (tri(A / 22.) - .5) * .026 * bas; y = sy + .010 + (.235 - .085 * f ** 2 + .15 * (1 - f) ** 3 - sy) * T + .13 * (1 - dent) * bas ** 4; rx, rz = np.interp(T, ys, X_), np.interp(T, ys, Z_); q = (np.abs(np.cos(t)) ** 2.3 + np.abs(np.sin(t)) ** 2.3) ** (-1 / 2.3); return np.stack([np.sin(t) * q * (rx + pli), y, np.cos(t) * q * (rz + pli) - .012 - .06 * f * bas ** 2], -1)
    J = []
    for i, (q, per, g) in enumerate(((30, 'cuisse_G', '_G'), (76, 'cuisse_G', '_G'), (124, 'bassin', '_G'), (164, 'bassin', '_G'), (-164, 'bassin', '_D'), (-124, 'bassin', '_D'), (-76, 'cuisse_D', '_D'), (-30, 'cuisse_D', '_D'))): l = chaine_os(s, f'ba{i}', per, [manteau(np.array(q % 360.), np.array(t)) for t in (.40, .60, .80, .99)], 3, g); J += l; S.ajoute(l, 48, 5.5, .6, 1.4)
    def pm(c):
        c.fond(NUIT); c.degrade(.55, 1., NUIT2, 0., .9)
        for g in (1, -1):
            e = lambda a: a if g > 0 else 360 - a; c.forme([(e(20), .0), (e(66), .02), (e(74), .10), (e(58), .13), (e(64), .16), (e(20), .335)], NUIT2, trait=4.4); c.ligne([(e(24), .32), (e(60), .165)], 2.6, BLEU)
            c.forme([(e(20), .37), (e(27.5), .37), (e(27.5), 1.02), (e(20), 1.02)], BLEU); c.ligne([(e(27.5), .37), (e(27.5), 1.)], 4)
            c.trait([(e(96), .10), (e(104), .20), (e(98), .30)], 4.4); c.trait([(e(70), .39), (e(74), .60), (e(68), .92)], 5.4, ENCRE, (1, .8, .1)); c.trait([(e(112), .38), (e(110), .66), (e(116), .96)], 5.4, ENCRE, (1, .8, .1)); c.trait([(e(44), .42), (e(46), .56), (e(42), .7)], 4.4, ENCRE, (.8, .6, .05)); c.trait([(e(150), .37), (e(146), .55), (e(150), .8)], 5, ENCRE, (1, .7, .05)); c.trait([(e(150), .05), (e(156), .18), (e(150), .30)], 4); c.trait([(e(84), .47), (e(100), .455), (e(108), .46)], 5)
        c.ligne([(180, .36), (180, 1.02)], 6); c.trait([(180, .02), (180, .34)], 3.4, ENCRE, (1, .6, .2))
        P = [(a, .955 - 0 * a) for a in range(20, 341, 4)]; c.ligne(P, 6, BLEU)
    M += nappe('manteau', manteau, 24, 336, 58, 12, .010, pm, ['bassin', 'colonne', 'torse', *J], '#2446a8', dur=.045, dens=.8)
    # col montant, pointes
    def col(A, T): t = np.radians(A); f = .5 - .5 * np.cos(t); h = .118 + .050 * np.exp(-((np.minimum(A, 360 - A) - 74) / 20) ** 2) + .02 * f; r = .084 + .120 * (1 - T) ** 1.1; return np.stack([np.sin(t) * r * 1.10, sy + .004 - .030 * np.maximum(np.cos(t), 0) + h * (1 - T), np.cos(t) * r * .98 - .012], -1)
    M += nappe('col', col, 62, 298, 24, 4, .009, lambda c: (c.fond(NUIT), c.ligne([(62, .07), (298, .07)], 5, BLEU), c.trait([(110, .2), (114, .9)], 3), c.trait([(250, .2), (246, .9)], 3)), ['cou', 'torse'], '#2c5ad0', dur=.03)
    # ceinturon
    ce = lambda T: hy + .068 - .046 * T
    M.append(tuyau('ceinture', [(0, hy + .082, -.010), (0, hy + .028, -.010)], [(0, .150, .126), (.15, .158, .132), (.85, .162, .136), (1, .154, .130)], lambda c: (c.fond(NUIT2), c.ligne([(-180, .12), (180, .12)], 3, SANGLE), c.ligne([(-180, .88), (180, .88)], 3, SANGLE), *[c.forme(cercle(a, .5, 2.2, 8, .10), METAL, trait=2) for a in (-150, -120, -90, -60, 60, 90, 120, 150, 180)]), ['bassin'], n=26, anneaux=5, sq=2.3, net=.5, brille=.3))
    M.append(extrude('boucle', [(-.036, .034), (.036, .034), (.036, -.034), (-.036, -.034)], .020, .006, ((0, hy + .055, .128), (1, 0, 0), (0, 1, 0)), lambda c: (c.fond(METAL), c.forme([(.18, .2), (.82, .2), (.82, .8), (.18, .8)], NUIT2, trait=4), c.forme([(.5, .22), (.70, .55), (.5, .78), (.30, .55)], VIF)), 'bassin', brille=.9))
    for x, a in ((-.128, -38), (.146, 58)): t = math.radians(a); M.append(extrude('sacoche', [(-.036, .036), (.036, .036), (.036, -.044), (-.036, -.044)], .046, .012, ((math.sin(t) * .182, hy + .028, math.cos(t) * .150), (math.cos(t), 0, -math.sin(t)), (0, 1, 0)), lambda c: (c.fond(GILET), c.forme([(-.1, -.1), (1.1, -.1), (1.1, .38), (.5, .52), (-.1, .38)], SANGLE, trait=5)), 'bassin', feuille='sacoche'))
    # ── manches retroussées, avant-bras bandés ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pma(c):
        c.fond(NUIT)
        for A in (0, 175): c.trait([(A - 50, .60), (A - 8, .55), (A + 26, .61), (A + 58, .58)], 4.4, plein=(.1, 1, .8, .1))
        c.trait([(70, .16), (88, .30), (84, .44)], 4); c.trait([(-100, .2), (-84, .34)], 3.6); c.bande(.80, 1.05, NUIT2); c.ligne([(-180, .80), (180, .80)], 4.4); c.ligne([(-180, .86), (180, .86)], 3.4, BLEU)
    M += deux(tuyau('manche_G', [a - d * .055 + [0, .004, 0], a, b, b + (w - b) * .20], [(0, .046, .050), (.10, .070, .070), (.30, .070, .066), (.55, .060, .058), (.68, .054, .054), (.78, .056, .056), (.80, .066, .064), (.97, .070, .068), (1, .058, .056)], pma, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=16, anneaux=14, net=.5, dur=.025))
    def pb(c):
        c.fond(BANDE)
        for i in range(8): t = .06 + i * .125; c.trait([(-180, t + .07), (-70, t), (60, t + .085), (180, t + .02)], 3.2, ENCRE, (.8, 1, .8))
        c.forme([(-30, .52), (10, .50), (30, .56), (-6, .60)], '#c4c4de')
    M += deux(tuyau('bande_G', [b + (w - b) * .06, w + d * .008], [(0, .044, .043), (.3, .047, .045), (.62, .042, .041), (.9, .037, .036), (1, .034, .033)], pb, ['avant_G', 'bras_G'], n=14, anneaux=8, net=.2))
    M += griffes(s, NUIT2, '#4a78e8', L=1.02, r=1.06, G=.55, n=6, plume=.7, peint_paume=BANDE, anneaux=6)
    for g, X in ((1, 'G'), (-1, 'D')):  # bouts de bandage qui flottent
        m3 = np.array([g, 1, 1]); P0 = (b + (w - b) * .78) * m3; P = [P0 + [0, 0, -.034], P0 + V3(g * .03, -.05, -.085), P0 + V3(g * .015, -.13, -.110), P0 + V3(g * .05, -.24, -.135)]; l = S.chaine('bd' + X, 'avant_' + X, P, 3, 40, 4, .8, 1.6); M.append(lame('ruban', P, [.016, .018, .017, .010], .22, (g, .2, .3), lambda c: (c.fond(BANDE), c.trait([(90, .1), (80, .5), (95, .9)], 3)), ('chaine', ['avant_' + X, *l]), n=9, c=5, feuille='ruban', plume=.8))
    # épaulière de métal bleui à gauche, patte d'épaule à droite
    for i, (k, r) in enumerate(((.0, .092), (.062, .080))): c0 = a + d * (k - .010) + [0, .018, 0]; M.append(boule('epauliere', c0, (r, r * .62, r * .98), lambda c: (c.fond('#5b6a94'), c.ligne([(-180, .43), (180, .43)], 4.6, METAL), c.trait([(-40, .10), (-50, .28), (-44, .4)], 3.6), c.forme([(80, .20), (100, .20), (90, .36)], VIF, trait=3)), ['epaule_G', 'bras_G'], n=16, m=9, rot=np.stack([-np.cross(nz(V3(.42, .90, 0)), (0, 0, 1)) * -1, nz(V3(.42, .90, 0)), V3(0, 0, 1)], 1), deforme=lambda d: np.stack([np.ones(len(d)), np.where(d[:, 1] < -.05, .15, 1.), np.ones(len(d))], 1), brille=.7, feuille='epauliere', dur=.03))
    M.append(extrude('patte', [(-.050, .024), (.040, .024), (.058, 0), (.040, -.024), (-.050, -.024)], .014, .004, ((-.112, sy - .001, -.010), (-1, -.30, 0), (0, 0, 1)), lambda c: (c.fond(NUIT2), c.ligne([(.05, .12), (.80, .12), (.97, .5), (.80, .88), (.05, .88)], 4, BLEU), c.forme(cercle(.74, .5, .09, 10, .18), METAL, trait=3)), ['torse', 'epaule_D']))
    # ── pantalon, genouillères ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pp(c): c.fond(PANT); c.trait([(-52, .10), (-20, .17), (16, .15)], 4.6); c.trait([(-30, .32), (4, .36), (38, .33)], 4.2); c.trait([(-50, .72), (-8, .68), (30, .73)], 4.4); c.trait([(140, .5), (172, .46), (190, .47)], 4.4); c.trait([(-160, .62), (-130, .58)], 3.8); c.ligne([(92, 0), (92, 1)], 3.4); c.forme([(72, .26), (112, .26), (112, .42), (72, .42)], PANT, trait=4); c.forme([(70, .25), (114, .25), (112, .30), (92, .325), (72, .30)], GILET, trait=3.6)
    m = tuyau('jambe_G', [h + [0, .060, 0], h + [.004, -.05, .002], k + [.006, 0, .004], an + [.004, .20, .0]], [(0, .074, .098), (.14, .084, .100), (.42, .070, .080), (.56, .060, .070), (.66, .066, .076), (.88, .066, .072), (1, .054, .058)], pp, ['bassin', 'cuisse_G', 'jambe_G'], n=16, anneaux=14, sq=2.2, net=.5, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += deux(m)
    M += deux(boule('genou_G', k + [.006, -.004, .048], (.050, .066, .036), lambda c: (c.fond('#5b6a94'), c.ligne([(-90, .32), (0, .40), (90, .32)], 4), c.ligne([(-90, .66), (0, .60), (90, .66)], 4)), ['cuisse_G', 'jambe_G'], n=12, m=8, brille=.5, dur=.02))
    M.append(tuyau('fourche', [(0, hy + .05, 0), (0, hy - .055, 0)], [(0, .125, .102), (.6, .130, .098), (1, .06, .07)], PANT, 'bassin', n=18, anneaux=4, sq=2.3, net=.6))
    M.append(tuyau('jarretiere', [h * [-1, 1, 1] + V3(-.004, -.135, .002), h * [-1, 1, 1] + V3(-.004, -.175, .002)], [(0, .080, .092), (1, .078, .090)], lambda c: (c.fond(NUIT2), c.ligne([(-180, .5), (180, .5)], 3, SANGLE)), 'cuisse_D', n=16, anneaux=2, net=1)); M.append(extrude('etui', [(-.030, .06), (.034, .06), (.030, -.05), (.012, -.085), (-.020, -.085), (-.032, -.04)], .040, .010, (h * [-1, 1, 1] + V3(-.092, -.150, .008), (0, 0, 1), (.06, 1, 0)), lambda c: (c.fond(NUIT2), c.ligne([(0, .35), (1, .30)], 5, SANGLE), c.forme([(.3, .10), (.7, .10), (.7, .24), (.3, .24)], METAL, trait=4)), 'cuisse_D'))
    # ── rangers ──
    M_ = chaussure(s, semelle='#4d5672', dessus=NUIT2, langue=GILET, oeillets=None, L=.330, l=.074, h=.068, tige=.18); M += [q for m in M_[:4] for q in (m, reflet(m))]
    def pbo(c): c.fond(NUIT2); [(c.forme([(-190, t), (190, t), (190, t + .11), (-190, t + .11)], GILET, trait=4), c.forme([(28, t - .02), (58, t - .02), (58, t + .13), (28, t + .13)], METAL, trait=3.4)) for t in (.14, .42, .70)]; c.trait([(-20, .28), (0, .34), (18, .28)], 3.6)
    M += deux(tuyau('tige_G', [an + [.004, .290, .000], an + [.004, .160, .004], an + [.004, .060, .008]], [(0, .074, .076), (.06, .082, .085), (.5, .068, .074), (1, .066, .074)], pbo, ['jambe_G', 'pied_G'], n=16, anneaux=7, net=.3, brille=.35, dur=.02))
    # ── queue de démon, dard bleu ──
    P = [(0, hy + .02, -.10), (.02, hy - .10, -.30), (.10, hy - .32, -.46), (.30, hy - .46, -.52), (.52, hy - .36, -.46), (.62, hy - .10, -.38), (.56, hy + .12, -.32)]; l = S.chaine('queue', 'bassin', P, 8, 40, 4, .5, .2); M.append(corde('queue', P, [.034, .030, .025, .021, .018, .015, .013], lambda c: (c.fond(NUIT2), c.trait([(70, 0), (74, .5), (70, 1)], 5, '#34478a', (1, 1, .4)), *[c.trait([(-70, t), (0, t + .012), (70, t)], 3.4, '#2a3870') for t in np.linspace(.06, .94, 16)]), ['bassin', *l], n=8, anneaux=22, dur=.03, plume=.9))
    q = V3(.56, hy + .12, -.32); u = nz(V3(-.10, .26, .05)); M.append(extrude('dard', [(-.018, -.02), (-.085, -.055), (-.055, .040), (0, .190), (.055, .040), (.085, -.055), (.018, -.02)], .030, .012, (q, np.cross(u, nz(np.cross((0, 0, 1), u))) * 0 + nz(np.cross(u, (0, 0, 1))), u), lambda c: (c.fond(BLEU), c.forme([(.5, .02), (.62, .7), (.5, .8), (.38, .7)], VIF, trait=5), c.degrade(.55, 1.05, NUIT2, 0, 1)), l[-1], lueur=.12, brille=.5))
    marq = [dict(f='poly', p=[(.700, .665), (.716, .660), (.722, .80), (.708, .835), (.697, .79)], col='#2f6fe8'), dict(f='poly', p=[(.748, .655), (.760, .648), (.762, .735), (.750, .75)], col='#2f6fe8')]
    V_ = dict(trait=ENCRE, peau=PEAU, oeil=dict(x=.200, y=.520, l=.160, h=.135, t=.0145, iris='#1f86ff', pupille='#04081c', forme='fente', rx=.44, ry=.94, repos=.46, queue=-.26, iy=-.06, vers=.0, lueur='#e6f8ff', cerne='#8f94c4', inc=.16), oeilD=dict(non=1), base=dict(c=1.35, w=1.5, dx=.8, bas=.12, o=.13), bouche=dict(y=.785, l=.100, t=.0135, crocs=1., fond='#0c1236', langue='#3a56b8', dents='#ffffff'), marques=marq)
    return s, M, dict(nom='Miller', visage=V_, chaines=S.ch, souples=S.so, encre=ENCRE, taille=1.75)
if __name__ == '__main__': s, M, x = fabrique(); print(compte(M))
