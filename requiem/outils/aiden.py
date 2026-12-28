"""Aiden : chasseuse muette. Énorme chapka à fourrure et losange bleu, lunettes rondes, pèlerine et manteau bleus, écharpe rouge démesurée, bottes fourrées, fusil dans le dos."""
from ski import *
ENCRE = '#1b1424'; PEAU, BLEU, BLEU2, BLEU3, ROUGE, ROUGE2, BLANC, CHEV, CHEV2, CUIR, CUIR2, FOUR, FOUR2, LOS, OR, BOIS, METAL = '#eadbdc', '#35608f', '#274872', '#4d7db0', '#bf2f3c', '#8a1f33', '#f1ebf2', '#1f4a3c', '#3f7f64', '#6d4530', '#4a2d25', '#eee5df', '#c9bcc4', '#58b4f5', '#e8b84a', '#8a5a38', '#4b5268'
def fabrique():
    s = rig(H=1.72, tete=.335, epaule=.128, hanche=.080, jambe=.470, bras=.225, avant=.215, main=.080, pied=.19, cou=.035); M = []; hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .162, -.004); R = V3(.176, .165, .168); tp = sur(Hc, R); chs = []; sou = {}
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=60, amorti=6, max=.7, poids=2.) | o; return ('chaine', [pere, *a])
    M.append(boule_tete(s, Hc, R, PEAU, menton=.06, n=24, m=16)); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .05, .048), (1, .056, .05)], PEAU, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=.5))
    # ── cheveux vert sombre ──
    def ph(c):
        c.fond(CHEV); c.degrade(.0, .20, '#143229', .8, 0.); c.forme([(-5, .20), (20, .24), (44, .19), (70, .27), (92, .20), (118, .27), (140, .19), (162, .24), (185, .20), (185, .25), (162, .29), (140, .25), (118, .34), (92, .26), (70, .34), (44, .25), (20, .29), (-5, .26)], CHEV2); c.degrade(.6, 1., '#143229', 0., .9)
        for a, e in ((50, 4.), (90, 5.4), (132, 3.6)): c.trait([(a, .10), (a + (90 - a) * .25, .55), (90 + (a - 90) * .25, .95)], e, ENCRE, (.2, 1, .1))
        c.trait([(262, .1), (270, .5), (270, .9)], 5, ENCRE)
    M.append(calotte(Hc, R, CHEV, k=1.07)); f_ = ('c', Hc - V3(0, .08, .02))
    def me(nom, P, w, ep=.42, k=0, n=10, i0=1, fin=f_, **o): M.append(lame(nom, P, w, ep, fin, ph, chaine(nom, P[i0:], k, **o) if k else 'tete', n=n, feuille='cheveux'))
    me('fr0', [tp(6, 62, 1.05), tp(4, 40, 1.17), tp(-3, 20, 1.17), tp(-6, 4, 1.13)], [.045, .062, .042, 0], .34)
    me('fr1', [tp(-20, 60, 1.05), tp(-28, 38, 1.17), tp(-36, 18, 1.18), tp(-40, -3, 1.13)], [.045, .060, .044, 0], .34)
    me('fr2', [tp(28, 60, 1.05), tp(33, 38, 1.17), tp(37, 22, 1.18), tp(30, 6, 1.14)], [.045, .056, .042, 0], .34)
    me('fr3', [tp(54, 56, 1.05), tp(60, 30, 1.15), tp(62, 4, 1.17), tp(55, -22, 1.14)], [.04, .050, .038, 0], .34)
    me('fr4', [tp(-54, 56, 1.05), tp(-61, 30, 1.15), tp(-63, 2, 1.17), tp(-56, -26, 1.14)], [.04, .050, .038, 0], .34)
    for g, S in ((1, 'G'), (-1, 'D')):
        me('av' + S, [tp(80 * g, 20, 1.06), tp(78 * g, -20, 1.16), Hc + V3(.216 * g, -.24, .100), Hc + V3(.205 * g, -.44, .185), Hc + V3(.240 * g, -.64, .175), Hc + V3(.190 * g, -.84, .205)], [.040, .062, .066, .064, .048, 0], .42, 4, 13)
        me('co' + S, [tp(118 * g, 10, 1.05), tp(120 * g, -26, 1.18), Hc + V3(.220 * g, -.30, -.10), Hc + V3(.250 * g, -.54, -.13), Hc + V3(.205 * g, -.78, -.15), Hc + V3(.270 * g, -.98, -.13)], [.05, .078, .086, .084, .062, 0], .42, 4, 13)
        me('do' + S, [tp(160 * g, 0, 1.04), tp(158 * g, -30, 1.20), Hc + V3(.10 * g, -.34, -.205), Hc + V3(.125 * g, -.60, -.25), Hc + V3(.085 * g, -.86, -.25), Hc + V3(.14 * g, -1.08, -.24)], [.06, .090, .095, .092, .068, 0], .40, 4, 13, fin=(0, 0, -1))
    # ── chapka ──
    def pf(c): c.fond(FOUR); c.degrade(.45, 1., FOUR2, 0., .9); c.trait([(60, .15), (78, .5), (88, .9)], 3.4); c.trait([(124, .25), (108, .6)], 3.)
    def pcu(c):
        c.fond(CUIR); c.degrade(.0, .55, '#80533a', .9, 0.)
        for a in (0, 90, 180, -90): c.trait([(a, .0), (a, .3), (a, .7)], 4.4, plein=(.4, 1, .6)); [c.ligne([(a + 5, .10 + i * .05), (a + 5, .125 + i * .05)], 2.4, '#b98a63') for i in range(10)]
        c.trait([(44, .30), (30, .42), (36, .5)], 4); c.trait([(-60, .28), (-42, .40)], 3.6)
    M.append(boule('chapka', Hc + V3(0, .088, -.022), (.226, .182, .222), pcu, 'tete', n=22, m=11, deforme=lambda d: np.stack([np.ones(len(d)), np.where(d[:, 1] > 0, 1 - .16 * d[:, 1] ** 4, .5), np.ones(len(d))], 1), plume=1.1))
    # bandeau de fourrure relevé devant, tour de tête
    A = np.linspace(-62, 62, 11); G = np.array([[tp(a, 21 + 40 * (1 - t) * (1 - .20 * abs(a) / 62), 1.33 + .16 * (1 - t)) for a in A] for t in np.linspace(0, 1, 5)]); M.append(nappe('visiere', G, .034, lambda c: (c.fond(FOUR), c.degrade(.5, 1., FOUR2, 0., .8), c.trait([(.08, .3), (.16, .55), (.15, .8)], 4), c.trait([(.92, .3), (.84, .55), (.86, .8)], 4), c.trait([(.28, .55), (.33, .8)], 3.4), c.trait([(.72, .5), (.68, .8)], 3.4)), 'tete', envers=True, dur=.02))
    al = np.linspace(-58, 58, 8); touffes(M, 'fourrure', [tp(a, 58 - 9 * abs(a) / 58, 1.46) for a in al], [nz(tp(a, 20) - Hc) for a in al], (.105, .080), .042, pf, 'tete', lambda i: V3(math.sin(math.radians(al[i])) * .75, 1, .15), ouvre=.16)
    al2 = np.linspace(-54, 54, 7); touffes(M, 'fourrure', [tp(a, 27, 1.37) for a in al2], [nz(tp(a, 10) - Hc) for a in al2], (.050, .062), .034, pf, 'tete', lambda i: V3(math.sin(math.radians(al2[i])) * .5, -1, .1), ouvre=.2)
    A = np.linspace(62, 298, 23); G = np.array([[tp(a, 34 - 26 * t - (9 * t ** 3 if i % 2 else 0), 1.25 + .07 * t) for i, a in enumerate(A)] for t in np.linspace(0, 1, 4)]); M.append(nappe('tour', G, .026, lambda c: (c.fond(FOUR), c.degrade(.4, 1., FOUR2, 0., .85), *[c.trait([((i * 2 + 1) / 22, .35), ((i * 2 + 1.2) / 22, .7), ((i * 2 + 1) / 22, .98)], 3.6) for i in range(11)]), 'tete', envers=True, dur=.02))
    c0 = tp(0, 41, 1.53); M.append(extrude('losange', [(0, .060), (.041, 0), (0, -.060), (-.041, 0)], .022, .007, (c0, (1, 0, 0), nz(V3(0, 1, -.10))), lambda c: (c.fond(LOS), c.forme([(.5, .0), (.5, .5), (.0, .5)], '#a6dcff'), c.forme([(.5, .5), (1, .5), (.5, 1)], '#2f7cc4')), 'tete', brille=.9, lueur=.12, plume=.9))
    # rabats d'oreilles : cuir dehors, fourrure tout autour, bout pendant
    for g, S in ((1, 'G'), (-1, 'D')):
        C = [tp(90 * g, 22, 1.24), tp(88 * g, -6, 1.30), Hc + V3(.236 * g, -.13, .030), Hc + V3(.250 * g, -.235, .050)]; at = chaine('rabat' + S, C, 2, raide=120, amorti=9, max=.4, poids=1.); P, _ = le_long(C, np.linspace(0, 1, 7)); w = np.array([.088, .092, .086, .078, .066, .050, .026]); G = np.array([[P[i] + V3(-.012 * abs(u) ** 2 * g, 0, u * w[i]) for u in (-1, -.5, 0, .5, 1)] for i in range(7)])
        M.append(nappe('rabat', G + V3(.023 * g, 0, 0), .020, lambda c: (c.fond(CUIR), c.degrade(.5, 1., CUIR2, 0., .8), c.ligne([(.12, .02), (.14, .55), (.5, .90), (.86, .55), (.88, .02)], 3, '#b98a63'), c.trait([(.4, .2), (.5, .45), (.46, .7)], 4)), at, envers=g < 0, dur=.02))
        P2, _ = le_long([*C, C[-1] + V3(.012 * g, -.075, .012)], np.linspace(.04, 1, 12)); w2 = np.array([.100, .124, .098, .124, .094, .118, .086, .106, .070, .082, .040, .004]); G = np.array([[P2[i] + V3((-.004 - .010 * u * u) * g, -.022 * abs(u) * (i % 2), u * w2[i]) for u in (-1, 0, 1)] for i in range(12)]); M.append(nappe('rabatf', G, .030, lambda c: (c.fond(FOUR), c.degrade(.5, 1., FOUR2, 0., .7), *[c.trait([(x, y), (x + (.5 - x) * .28, y - .035)], 3.2) for y in (.2, .38, .56, .74) for x in (.05, .95)]), at, envers=g < 0, dur=.02))
    # lunettes rondes
    M += lunettes(Hc, R, .205, .555, .0585, '#d9a441', 2.3, k=1.10, ep=.0072)
    # ── manteau et pèlerine ──
    def pm(c):
        c.fond(BLEU); c.degrade(.55, 1., BLEU2, 0., .8); c.ligne([(5, .2), (5, 1.0)], 4.6); c.ligne([(-4, .52), (-3, 1.0)], 2.2, BLEU2)
        for t in (.60, .73): c.forme([(-6, t - .010), (12, t - .014), (12, t + .008), (-6, t + .012)], CUIR, True, trait=3)
        for g in (1, -1): c.forme([(g * 30, .60), (g * 62, .58), (g * 64, .74), (g * 32, .765)], BLEU3, trait=4.4); c.forme([(g * 28, .585), (g * 64, .565), (g * 65, .61), (g * 47, .635), (g * 29, .63)], BLEU, trait=4.4); c.trait([(g * 80, .55), (g * 78, .75), (g * 84, .98)], 5); c.trait([(g * 22, .82), (g * 20, .92), (g * 26, 1.)], 4.4); c.trait([(g * 118, .56), (g * 122, .8), (g * 116, .97)], 5); c.trait([(g * 60, .40), (g * 36, .45), (g * 18, .45)], 4.4)
        c.trait([(180, .52), (178, .8), (180, 1.)], 5.4); c.trait([(-180, .52), (-178, .8), (-180, 1.)], 5.4); c.bande(.955, 1.1, BLEU2); c.ligne([(-180, .955), (180, .955)], 3.4)
    M.append(robe('manteau', [(sy + .012, .060, .056), (sy - .02, .112, .082), (sy - .08, .146, .098), (hy + .30, .142, .108), (hy + .14, .124, .102), (hy + .04, .152, .128), (hy - .14, .204, .178), (hy - .33, .272, .240)], pm, buste(s, hy - .33), n=24, anneaux=14, dur=.05))
    def pp(c):
        c.fond(BLEU2); c.degrade(.0, .5, BLEU, .7, 0.); c.bande(.86, 1.2, BLEU3); c.ligne([(-180, .86), (180, .86)], 3.6)
        for a in (-150, -112, -66, -30, 30, 66, 112, 150): c.trait([(a, .30), (a * 1.02, .6), (a * .98, .86)], 5)
        c.ligne([(180, .1), (180, 1)], 3)
    NP = 14; m = robe('pelerine', [(sy + .020, .074, .070), (sy - .012, .160, .108), (sy - .085, .262, .150), (sy - .205, .352, .190)], pp, ['torse', 'epaule_G', 'epaule_D', 'bras_G', 'bras_D'], n=NP * 2, anneaux=9, sq=2.15, net=.3, dur=.08); M.append(ourlet(m, NP * 2, .055, .012, irr=.3))
    M.append(robe('ceinture', [(hy + .180, .128, .106), (hy + .170, .138, .116), (hy + .115, .140, .118), (hy + .105, .130, .108)], lambda c: (c.fond(CUIR), c.ligne([(-180, .32), (180, .32)], 2.4, '#b98a63'), c.ligne([(-180, .70), (180, .70)], 2.4, '#b98a63')), ['bassin', 'colonne'], anneaux=4, net=1, bouts=(False, False)))
    M.append(extrude('boucle', [(-.046, .042), (.046, .042), (.046, -.042), (-.046, -.042)], .020, .006, ((.0, hy + .142, .124), (1, 0, 0), (0, 1, 0)), lambda c: (c.fond(OR), c.forme([(.24, .24), (.76, .24), (.76, .76), (.24, .76)], CUIR2, trait=3), c.ligne([(.5, .5), (.98, .5)], 7, OR)), ['bassin', 'colonne'], brille=.9))
    # ── manches, gants, revers de fourrure ──
    def pb(c): c.fond(BLEU); c.degrade(.6, 1., BLEU2, 0., .6); plis_bras(c, 4.6)
    M += manches(s, [(0, .05, .052), (.12, .062, .064), (.42, .060, .062), (.50, .054, .056), (.58, .066, .066), (.86, .078, .076), (1, .080, .078)], pb, n=14, anneaux=13)
    d = s.d; w = s.P['main_G']; m = fourrure('revers_G', [w - d * .058, w + d * .012], [(0, .078, .076), (.25, .094, .092), (1, .108, .106)], FOUR, 'avant_G', 8, .034, .008, FOUR2); M += [m, miroite(m)]
    M += mains_s(s, CUIR, ep=1.45, tris=1600)
    # ── jambes, bottes fourrées ──
    M += jambes(s, [(0, .080, .095), (.3, .076, .086), (.55, .066, .074), (1, .064, .070)], '#33304a', bas=.20, n=10, anneaux=7)
    for m in allege(chaussure(s, semelle='#d8cbc4', dessus=CUIR, langue=CUIR2, lacet=FOUR, oeillets=None, L=.345, l=.082, h=.066, tige=.18)): M += [m, reflet(m)]
    q = s.P['pied_G']; X = V3(q[0] + .006, 0, q[2]); m = tuyau('tige_G', [X + V3(0, .345, .004), X + V3(0, .12, .0)], [(0, .088, .092), (.5, .080, .086), (1, .076, .086)], lambda c: (c.fond(CUIR), c.degrade(.5, 1., CUIR2, 0., .8), c.trait([(-40, .5), (0, .58), (40, .5)], 4.6), c.trait([(150, .55), (178, .6)], 4.4), c.trait([(80, .3), (96, .5), (90, .8)], 4.4)), 'jambe_G', n=14, anneaux=6, bouts=(True, False)); M += [m, miroite(m)]
    m = fourrure('fourrure_botte_G', [X + V3(0, .385, .004), X + V3(0, .275, .004)], [(0, .076, .080), (.22, .108, .112), (1, .124, .128)], FOUR, 'jambe_G', 9, .045, .010, FOUR2); M += [m, miroite(m)]
    # ── écharpe rouge à bande blanche ──
    def pe(c):
        c.fond(ROUGE); c.forme([(-190, .30), (190, .30), (190, .37), (-190, .37)], BLANC, trait=3); c.forme([(-190, .74), (190, .74), (190, .81), (-190, .81)], BLANC, trait=3)
        for a, t0, t1 in ((20, .04, .16), (-30, .10, .24), (40, .42, .54), (-10, .50, .62), (30, .60, .70), (-30, .84, .95), (20, .88, .98)): c.trait([(a, t0), (a + 14, (t0 + t1) / 2), (a, t1)], 4.2, ROUGE2 if abs(a) == 10 else None)
    for i, (y, r, e, h, pl) in enumerate(((sy + .054, .112, .038, .038, .028), (sy + .006, .146, .042, .044, .046))):
        P = [(math.sin(a) * r * 1.08, y + .016 * (1 - math.cos(a)) - pl * max(0, math.cos(a)) ** 2 + (.012 * math.sin(a) if i else -.008 * math.sin(a)), math.cos(a) * r - .012) for a in np.radians(np.linspace(20, 380, 22))]; M.append(tuyau(f'echarpe{i}', P, [(0, e, h), (.5, e * 1.12, h * 1.1), (1, e, h)], pe, ['cou', 'torse'], n=10, anneaux=22, devant=(0, 1, 0), lisse_chemin=1, dur=.02))
    def pq(c):
        c.fond(ROUGE); c.degrade(0, .2, ROUGE2, .9, 0.)
        for t in (.60, .76): c.forme([(-.1, t), (1.1, t), (1.1, t + .075), (-.1, t + .075)], BLANC, trait=3)
        c.trait([(.3, .05), (.42, .3), (.36, .55)], 4.6); c.trait([(.72, .1), (.62, .34), (.70, .55)], 4.); [c.ligne([(x, .93), (x, 1.02)], 3.4) for x in (.17, .33, .5, .67, .83)]
    def pan(nom, P, N, w, k): m = sangle(nom, P, N, w, .020, pq, chaine(nom, P, k, 'torse', raide=26, amorti=4, max=.9, poids=1.6), m=14, feuille='pan'); M.append(m)
    pan('pan', [(.060, sy + .020, .128), (.075, sy - .075, .208), (.085, sy - .30, .215), (.095, sy - .52, .245), (.150, sy - .76, .290)], (.12, .1, 1), [.048, .062, .070, .076, .084], 4)
    pan('panb', [(-.090, sy + .02, -.135), (-.14, sy - .10, -.20), (-.20, sy - .28, -.27), (-.30, sy - .42, -.36), (-.42, sy - .50, -.42)], (-.2, .55, -1), [.046, .058, .066, .072, .078], 4)
    # ── bandoulière à cartouches (tient le fusil) ──
    B = [(-.118, sy - .005, .100), (-.085, sy - .11, .196), (.0, sy - .265, .200), (.090, hy + .19, .138), (.142, hy + .10, .080)]; Nb = [(-.4, .6, .7), (-.2, .35, 1), (0, .1, 1), (.35, 0, 1), (.9, 0, .4)]; M.append(sangle('bandouliere', B, Nb, .025, .012, lambda c: (c.fond(CUIR2), c.ligne([(.12, 0), (.12, 1)], 2.2, '#b98a63'), c.ligne([(.88, 0), (.88, 1)], 2.2, '#b98a63')), ['torse', 'colonne'], m=12))
    Pb, _ = le_long(B, np.linspace(.30, .72, 6))
    for i, p in enumerate(Pb): t = nz(V3(*B[3]) - V3(*B[1])); u = nz(np.cross((0, 0, 1), t)); q = p + V3(0, 0, .020); M.append(tuyau('cartouche', [q + u * .034, q + u * .012, q - u * .030], [(0, .0125, .0125), (.3, .0125, .0125), (1, .0125, .0125)], lambda c: (c.fond(ROUGE), c.bande(-.1, .30, OR), c.ligne([(-180, .30), (180, .30)], 2.4)), ['torse', 'colonne'], n=8, anneaux=3, net=1, plume=.6, brille=.4))
    # ── fusil de chasse, os séparé ──
    a, b = V3(-.250, .86, -.235), V3(.275, 1.845, -.215); T = nz(b - a); Y = nz(np.cross((0, 0, 1), T)); Y = Y if Y[0] < 0 else -Y; s.os('fusil', 'torse', a + T * .45, a + T * .9); L = np.linalg.norm(b - a); O = lambda x, y=0., z=0.: a + T * x + Y * y + V3(0, 0, z)
    M.append(extrude('crosse', [(0, .040), (-.01, -.10), (.025, -.108), (.20, -.030), (.27, -.062), (.315, -.052), (.33, -.022), (.45, -.018), (.45, .030), (.30, .032), (.18, .030)], .046, .011, (O(0), T, Y), lambda c: (c.fond(BOIS), c.bande(.62, 1.2, '#6c4129'), c.forme([(-.1, -.1), (.035, -.1), (.035, 1.1), (-.1, 1.1)], METAL, trait=3), *[c.trait([(.08, y), (.3, y - .1), (.55, y - .14)], 3.4) for y in (.35, .55)]), 'fusil', plume=.9))
    M.append(extrude('culasse', [(.36, .036), (.36, -.034), (.50, -.036), (.53, -.020), (.53, .038)], .054, .010, (O(0), T, Y), lambda c: (c.fond(METAL), c.trait([(.2, .3), (.5, .6), (.8, .4)], 3.), c.ligne([(.72, 0), (.72, 1)], 3)), 'fusil', brille=.9, plume=.9))
    for z_ in (.017, -.017): M.append(tuyau('canon', [O(.50, .012, z_), O(L, .012, z_)], [(0, .0175, .0175), (.93, .0155, .0155), (.935, .019, .019), (1, .019, .019)], METAL, 'fusil', n=8, anneaux=4, net=1, brille=.9, plume=.8))
    M.append(extrude('devant', [(.52, .002), (.52, -.040), (.74, -.034), (.79, -.004), (.79, .004)], .060, .012, (O(0), T, Y), lambda c: (c.fond(BOIS), c.ligne([(.1, .5), (.8, .5)], 3), c.ligne([(.1, .7), (.7, .7)], 3)), 'fusil', plume=.9)); M.append(tuyau('pontet', [O(.355, -.03), O(.375, -.072), O(.43, -.072), O(.45, -.03)], [(0, .006, .008), (1, .006, .008)], METAL, 'fusil', n=5, anneaux=7, devant=(0, 0, 1), plume=.6)); M.append(boule('mire', O(L - .02, .034), .010, OR, 'fusil', n=6, m=5, plume=.5))
    V_ = dict(trait=ENCRE, peau=PEAU, oeil=dict(x=.205, y=.555, l=.142, h=.130, iris='#3f8a66', pupille='#14281f', rx=.36, ry=.78, repos=.50, queue=.04, iy=-.10, cils=1, cerne=1, t=.014), base=dict(c=.75, w=.9), bouche=dict(y=.785, l=.060, t=.011), joues='#d98a95')
    return s, M, dict(nom='Aiden', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=1.72)
