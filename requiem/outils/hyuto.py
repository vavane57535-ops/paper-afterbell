"""Hyuto : soigneur géant au masque de porcelaine souriant. Pointes bleu nuit, longue blouse blanche ouverte, gilet sombre, cravate bleue, queue de démon, main droite remplacée par une immense plume de stylo."""
from ski import *
ENCRE = '#171226'; MASQ, MASQ2, NUIT, NUIT2, NUIT3, BLOU, BLOU2, CRAV, CRAV2, OR, OR2, PANT, CUIR, ACIER, GANT = '#fbf7fb', '#cfc6dc', '#26304f', '#171b33', '#3f5590', '#ece9f4', '#a9a3c4', '#3f73d8', '#2a4da0', '#e8b84a', '#a87428', '#2b2c42', '#1f1c2e', '#7d86a4', '#f4eff6'
def fabrique():
    s = rig(H=2.96, tete=.50, epaule=.26, hanche=.135, jambe=.520, bras=.48, avant=.47, main=.175, pied=.32, cou=.10); cheville(s, .13); bouge(s, ['cou'], (0, 0, .05)); bouge(s, ['tete'], (0, -.03, .13)); M = []; hy, sy = s.hy, s.sy; Hc = s.P['tete'] + V3(0, .222, .0); R = V3(.250, .276, .226); tp = sur(Hc, R); chs = []; sou = {}
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=60, amorti=6, max=.6, poids=2.) | o; return ('chaine', [pere, *a])
    # ── masque : ovale étroit, bord épais, attaches ──
    t = boule_tete(s, Hc, R, MASQ, menton=.13, joue=.0, n=28, m=20, plume=1.7); M.append(t)
    P, N = tour(Hc, R, (0, 0, 1), .060, k=1.045, m=33, ref=(0, 1, 0)); M.append(tuyau('bord', P, [(0, .024, .026), (1, .024, .026)], MASQ2, 'tete', n=6, anneaux=33, lisse_chemin=1, bouts=(False, False), plume=1.1, brille=.3))
    M.append(tuyau('cou', [(0, sy - .16, -.02), (0, sy + .03, .02), Hc + V3(0, -.14, -.05)], [(0, .125, .115), (.45, .088, .088), (1, .082, .085)], NUIT2, ['torse', 'cou', 'tete'], n=12, anneaux=6, lisse_chemin=1, plume=1.4, dur=.05))
    # ── cheveux : grandes pointes bleu nuit ──
    def ph(c):
        c.fond(NUIT); c.degrade(.0, .3, NUIT2, .8, 0.); c.degrade(.62, 1., NUIT3, 0., 1.)
        for a, e in ((48, 8.), (90, 11.), (132, 7.)): c.trait([(a, .10), (a + (90 - a) * .3, .55), (90 + (a - 90) * .25, .94)], e, ENCRE, (.2, 1, .1))
        c.trait([(262, .1), (270, .5), (270, .9)], 10, ENCRE)
    M.append(calotte(Hc, R, NUIT, k=1.10, front=.36, creux=.16, plume=1.6)); f_ = ('c', Hc - V3(0, .04, .06))
    def me(nom, P, w, ep=.46, k=0, n=9, i0=1, fin=f_, net=.35, **o): M.append(lame(nom, P, w, ep, fin, ph, chaine(nom, P[i0:], k, **(dict(raide=170, amorti=9, max=.35, poids=.8) | o)) if k else 'tete', n=n, feuille='cheveux', plume=1.7, net=net))
    me('haut', [tp(170, 80, .92), tp(-172, 78, 1.50), tp(-160, 68, 2.25), tp(-150, 58, 3.15)], [.17, .20, .125, 0], .50, 2)
    for g, S in ((1, 'G'), (-1, 'D')):
        me('cor' + S, [tp(24 * g, 60, .92), tp(44 * g, 68, 1.48), tp(66 * g, 64, 2.15), tp(80 * g, 57, 3.10 if g < 0 else 2.75)], [.13, .170, .105, 0], .52, 2)
        me('sup' + S, [tp(74 * g, 42, .92), tp(92 * g, 42, 1.48), tp(100 * g, 34, 2.12), tp(104 * g, 30, 2.95 if g > 0 else 2.7)], [.14, .175, .110, 0], .52, 2)
        me('mil' + S, [tp(92 * g, 12, .92), tp(104 * g, 8, 1.42), tp(110 * g, 0, 1.95), tp(114 * g, 4, 2.65)], [.13, .160, .10, 0], .52, 2)
        me('bas' + S, [tp(108 * g, -14, .92), tp(118 * g, -24, 1.36), tp(122 * g, -36, 1.80), tp(122 * g, -36, 2.40)], [.12, .140, .09, 0], .52, 2)
        me('arr' + S, [tp(140 * g, 34, .92), tp(148 * g, 30, 1.50), tp(150 * g, 18, 2.15), tp(150 * g, 14, 2.85)], [.15, .180, .115, 0], .52, 2)
        me('tem' + S, [tp(72 * g, 48, 1.02), tp(80 * g, 14, 1.24), tp(77 * g, -18, 1.30), tp(74 * g, -44, 1.55)], [.07, .092, .066, 0], .42, net=0)
    me('nuque', [tp(180, 4, .92), tp(180, -8, 1.38), tp(180, -18, 1.75), tp(180, -20, 2.15)], [.15, .18, .12, 0], .46, 2)
    me('fr0', [tp(-4, 78, 1.03), tp(-20, 58, 1.28), tp(-42, 42, 1.36), tp(-74, 32, 1.70)], [.085, .120, .080, 0], .36, net=0)
    me('fr1', [tp(8, 78, 1.03), tp(12, 60, 1.27), tp(8, 44, 1.27), tp(-4, 30, 1.18)], [.075, .100, .066, 0], .34, net=0)
    me('fr2', [tp(32, 72, 1.03), tp(40, 54, 1.26), tp(48, 40, 1.28), tp(46, 20, 1.20)], [.075, .098, .070, 0], .34, net=0)
    # ── gilet, chemise, cravate ──
    def pg(c):
        c.fond(NUIT); c.degrade(.0, .3, NUIT2, .6, 0.); c.forme([(-34, -.02), (34, -.02), (0, .36)], BLOU); c.ligne([(-34, -.02), (0, .36)], 10); c.ligne([(34, -.02), (0, .36)], 10); c.forme([(34, -.02), (52, .04), (30, .24), (4, .40), (0, .36)], NUIT3, trait=8); c.forme([(-34, -.02), (-52, .04), (-30, .24), (-4, .40), (0, .36)], NUIT3, trait=8); c.ligne([(0, .36), (0, 1.)], 8)
        for t in (.47, .60, .73, .86): c.forme([(6 + 5 * math.cos(q), t + .013 * math.sin(q)) for q in np.linspace(0, 6.28, 10)], OR, trait=5)
        for g in (1, -1): c.trait([(g * 60, .40), (g * 40, .47), (g * 20, .47)], 9); c.trait([(g * 56, .66), (g * 34, .70), (g * 16, .68)], 9)
        c.trait([(-24, .78), (-46, .76)], 8, OR); c.trait([(-46, .76), (-60, .80), (-72, .74)], 6, OR)
    M.append(robe('gilet', [(sy + .0, .11, .10), (sy - .05, .20, .125), (sy - .20, .245, .165), (sy - .50, .215, .165), (hy + .16, .190, .155), (hy - .06, .215, .175), (hy - .16, .20, .165)], pg, ['torse', 'colonne', 'bassin'], n=22, anneaux=12, dur=.09, plume=1.6))
    M.append(tuyau('col', [(0, sy + .075, .034), (0, sy - .035, .004)], [(0, .098, .098), (1, .145, .128)], BLOU, ['cou', 'torse'], n=14, anneaux=3, net=1, bouts=(False, False), plume=1.4))
    at = chaine('cravate', [(0, sy - .02, .15), (0, sy - .30, .215), (.01, sy - .62, .225), (.03, sy - .86, .225)], 3, 'torse', raide=60, amorti=6, max=.6, poids=1.4)
    M.append(sangle('cravate', [(0, sy - .02, .150), (0, sy - .16, .200), (0, sy - .42, .222), (.01, sy - .64, .228), (.03, sy - .86, .226)], (0, .12, 1), [.034, .046, .070, .088, .006], .026, lambda c: (c.fond(CRAV), c.degrade(.0, .5, CRAV2, .8, 0.), *[c.forme([(-.1, t), (1.1, t - .07), (1.1, t - .03), (-.1, t + .04)], '#8fb4ff') for t in (.30, .48, .66, .84)]), at, m=11, net=.6, plume=1.5))
    M.append(extrude('noeud', [(-.050, .038), (.050, .038), (.030, -.046), (-.030, -.046)], .050, .014, ((0, sy - .005, .148), (1, 0, 0), (0, 1, .15)), CRAV2, ['torse', 'cou'], plume=1.4))
    # ── longue blouse blanche ouverte, pans déchiquetés ──
    def pb(c):
        c.fond(BLOU); c.degrade(.42, .8, BLOU2, 0., .8)
        H = [0, .05, .02, .11, .04, .015, .07, .03, .13, .05, .01, .06, .15, .07, .02, .05, .10, .03, .0, .08, .04, .12, .05, .02, .06]; B_ = [(i * 15 + o_, .845 - h * (1 if o_ == 0 else -.25) + (.03 if o_ else 0)) for i, h in enumerate(H) for o_ in (0, 7.5)]; c.forme([(-10, 1.1), (-10, .85), *B_, (370, .85), (370, 1.1)], NUIT, True); c.degrade(.90, 1.02, NUIT2, 0., 1.)
        for a, t, q_ in ((40, .72, 5), (96, .69, 4), (128, .74, 6), (215, .66, 5), (262, .73, 4), (318, .70, 6), (22, .62, 3), (240, .60, 3), (196, .74, 3)): c.forme([(a + q_ * .55 * math.cos(q), t + q_ * .0026 * math.sin(q)) for q in np.linspace(0, 6.28, 9)], NUIT)
        for o in (0, 1): f = (lambda a: 360 - a) if o else (lambda a: a); c.forme([(f(14), -.02), (f(62), -.02), (f(70), .10), (f(54), .135), (f(62), .165), (f(30), .36), (f(12), .36)], '#ffffff', trait=9); c.trait([(f(30), .52), (f(56), .53), (f(84), .515)], 10); c.ligne([(f(30), .52), (f(33), .64), (f(80), .635), (f(84), .515)], 8); c.trait([(f(92), .20), (f(98), .42), (f(94), .66), (f(98), .98)], 10); c.trait([(f(130), .5), (f(136), .75), (f(128), .97)], 11); c.trait([(f(44), .72), (f(40), .86), (f(46), .99)], 10); c.trait([(f(74), .40), (f(52), .44), (f(38), .43)], 9)
        c.trait([(180, .46), (180, .75), (180, 1.02)], 13); c.trait([(150, .40), (180, .415), (210, .40)], 11); c.forme([(150, .385), (210, .385), (210, .415), (150, .415)], '#ffffff', trait=8); c.trait([(165, .2), (150, .26)], 9); c.trait([(195, .2), (212, .27)], 9)
    NB = 24; y1 = .52; dents = lambda a: np.where(np.round((a - a[0]) / (a[1] - a[0])).astype(int) % 2, -.115, .03)
    M.append(ouvert('blouse', [(sy + .015, .150, .130, .01, 36), (sy - .06, .245, .165, .0, 36), (sy - .25, .285, .205, .0, 30), (sy - .62, .250, .205, .0, 27), (hy + .05, .262, .225, -.01, 27), (hy - .35, .350, .310, -.03, 32), (hy - .72, .455, .400, -.06, 38), (y1, .560, .490, -.10, 44)], .030, pb, buste(s, y1, lx=.18, k=.62), n=NB, anneaux=15, bas=dents, plume=1.8, dur=.05))
    # col de blouse relevé
    M.append(ouvert('col_blouse', [(sy + .27, .345, .270, -.02, 62), (sy + .13, .270, .215, .0, 52), (sy + .02, .235, .185, .005, 42), (sy - .10, .262, .190, 0, 34)], .030, lambda c: (c.fond('#ffffff'), c.degrade(.4, 1., BLOU2, 0., .7), c.trait([(110, .2), (116, .8)], 9), c.trait([(250, .2), (244, .8)], 9)), ['torse', 'cou'], n=16, anneaux=5, plume=1.7))
    # ── manches : larges poignets ──
    def pm(c): c.fond(BLOU); c.degrade(.55, 1., BLOU2, 0., .8); plis_bras(c, 9.)
    M += manches(s, [(0, .095, .10), (.10, .125, .130), (.42, .108, .112), (.50, .096, .102), (.60, .118, .122), (.86, .150, .152), (1, .165, .168)], pm, fin=-.05, haut=-.07, n=14, anneaux=13, plume=1.7, dur=.045)
    d, w = s.d, s.P['main_G']; m = tuyau('revers_G', [w - d * .14, w - d * .035], [(0, .160, .164), (.2, .182, .186), (1, .186, .190)], lambda c: (c.fond('#ffffff'), c.degrade(.5, 1., BLOU2, 0., .5), c.ligne([(90, 0), (90, 1)], 8), c.forme([(76 + 6 * math.cos(q), .5 + .10 * math.sin(q)) for q in np.linspace(0, 6.28, 9)], CRAV, trait=5)), 'avant_G', n=14, anneaux=3, net=1, plume=1.7); M += [m, miroite(m)]
    m = tuyau('poignet_G', [w - d * .13, w + d * .03], [(0, .085, .088), (1, .068, .070)], NUIT, 'avant_G', n=10, anneaux=3, net=1, plume=1.3); M += [m, miroite(m)]
    M += mains_s(s, GANT, ep=1.5, griffe=.0, tris=2400, plume=1.4, qui='G')
    # ── main droite : porte-plume géant ──
    c_ = V3(-1, 1, 1); wd = w * c_; dd = nz(d * c_); no = V3(-math.sin(ANG), math.cos(ANG), 0); z = V3(0, 0, 1); O = lambda x, y=0., k=0.: wd + dd * x + z * y + no * k
    M.append(tuyau('bague', [O(-.02), O(.13)], [(0, .080, .080), (.15, .098, .098), (.35, .098, .098), (.42, .082, .082), (.62, .082, .082), (.68, .094, .094), (1, .074, .074)], lambda c: (c.fond(NUIT2), c.bande(-.1, .38, OR), c.bande(.66, 1.1, OR), c.ligne([(-180, .38), (180, .38)], 6), c.ligne([(-180, .66), (180, .66)], 6)), 'main_D', n=12, anneaux=8, net=1, plume=1.5, brille=.8))
    pl = [(.0, .060), (.10, .105), (.26, .130), (.42, .098), (.60, .034), (.70, .006)]; ct = [(-y, x) for x, y in pl] + [(y, x) for x, y in pl[::-1]]
    ZW = nz(z * .62 + no * .78); NW = nz(np.cross(dd, ZW)); NW = NW if NW[2] > 0 else -NW
    G = []  # plume bombée : grille (longueur, largeur)
    for x, y in [(.0, .058), (.08, .096), (.17, .122), (.27, .128), (.40, .100), (.53, .052), (.63, .020), (.72, .004)]: G.append([O(.10 + x) + ZW * (y * 1.12 * u) + NW * (.060 * (1 - u * u) * (1 - x / .85) - .01) for u in np.linspace(-1, 1, 7)])
    def pn(c):
        c.fond(OR); c.degrade(.0, .35, '#fff0b8', .9, 0.); c.degrade(.70, 1., OR2, 0., .7); c.ligne([(.5, .40), (.5, 1.)], 10); c.forme([(.5 + .085 * math.cos(q), .36 + .042 * math.sin(q)) for q in np.linspace(0, 6.28, 14)], ENCRE); c.forme([(.12, .04), (.88, .04), (.80, .24), (.66, .28), (.60, .50), (.5, .62), (.40, .50), (.34, .28), (.20, .24)], MASQ2, a=.55, trait=6); c.ligne([(.5, .40), (.5, 1.)], 8); c.forme([(.5 + .085 * math.cos(q), .36 + .042 * math.sin(q)) for q in np.linspace(0, 6.28, 14)], ENCRE); c.forme([(-.1, .93), (1.1, .93), (1.1, 1.1), (-.1, 1.1)], ENCRE)
    M.append(nappe('plume', G, .022, pn, 'main_D', envers=True, plume=1.7, brille=1., dur=.02))
    M.append(tuyau('conduit', [O(.10) - NW * .02, O(.34) - NW * .015, O(.60) - NW * .008], [(0, .062, .040), (.5, .050, .032), (1, .010, .008)], NUIT2, 'main_D', n=8, anneaux=5, devant=ZW, plume=1.3))
    # ── jambes : pantalon à pinces, souliers démesurés ──
    def pj(c): c.fond(PANT); c.degrade(.6, 1., ENCRE, 0., .6); plis_jambe(c, 9.); c.trait([(4, .08), (2, .4), (4, .9)], 7, '#4a4c70')
    M += jambes(s, [(0, .135, .160), (.2, .148, .165), (.46, .100, .115), (.54, .098, .115), (.80, .118, .130), (1, .142, .155)], pj, bas=.045, x=.014, haut=.10, n=14, anneaux=13, plume=1.6, dur=.06)
    a = s.P['pied_G']; X = V3(a[0] + .012, 0, a[2])
    m = tuyau('soulier_G', [X + V3(0, .080, -.10), X + V3(0, .078, .06), X + V3(.012, .062, .30), X + V3(.026, .070, .56)], [(0, .070, .066), (.12, .100, .092), (.40, .100, .086), (.62, .104, .066), (.85, .072, .048), (1, .014, .014)], lambda c: (c.fond(CUIR), c.degrade(.60, .9, '#3b3a58', 0., .9), c.trait([(-150, .55), (0, .60), (150, .55)], 9, MASQ2), c.trait([(-60, .1), (-30, .3), (-40, .5)], 8)), ['pied_G', 'orteil_G'], n=12, anneaux=9, devant=(0, 1, 0), lisse_chemin=1, net=.4, plume=1.6, brille=.7, dur=.05); m.v[:, 1] = np.maximum(m.v[:, 1], .022); M += [m, miroite(m)]
    m = tuyau('semelle_G', [X + V3(0, .014, -.115), X + V3(0, .014, .06), X + V3(.012, .014, .30), X + V3(.026, .024, .52)], [(0, .060, .014), (.12, .106, .015), (.40, .098, .014), (.62, .112, .014), (.85, .078, .013), (1, .016, .010)], MASQ2, ['pied_G', 'orteil_G'], n=8, anneaux=9, devant=(0, 1, 0), lisse_chemin=1, net=.4, plume=1.3); M += [m, miroite(m)]
    m = extrude('talon', [(-.085, .10), (.085, .10), (.074, -.03), (-.074, -.03)], .036, .008, (X + V3(0, .018, -.055), (1, 0, 0), (0, 0, -1)), CUIR, 'pied_G', plume=1.2); M += [m, miroite(m)]
    # ── queue de démon ──
    P = [V3(0, hy + .02, -.15), V3(-.05, hy - .10, -.50), V3(-.20, 1.10, -.80), V3(-.45, .84, -.98), V3(-.78, .86, -1.02), V3(-1.02, 1.12, -.95), V3(-1.05, 1.42, -.86)]; Q = coupe_os(P, 6); T = nz(Q[-1] - Q[-2]); a_ = chaine_os(s, 'queue', [*Q, Q[-1] + T * .35], 'bassin'); chs.append(a_); sou[a_[0]] = dict(raide=60, amorti=5, max=.5, poids=.3); at = ('chaine', ['bassin', *a_])
    M.append(tuyau('queue', P, [(0, .066, .066), (.4, .052, .052), (1, .028, .028)], lambda c: (c.fond(NUIT), c.degrade(.6, 1., NUIT3, 0., .8), *[c.trait([(-60, t), (0, t + .012), (60, t)], 8) for t in np.linspace(.1, .9, 9)]), at, n=8, anneaux=20, lisse_chemin=1, net=0, plume=1.6))
    X_ = nz(np.cross(T, (0, 0, 1))); M.append(extrude('pique', [(-.018, -.04), (.018, -.04), (.032, .03), (.135, -.045), (.112, .10), (.0, .34), (-.112, .10), (-.135, -.045), (-.032, .03)], .050, .017, (Q[-1], X_, T), lambda c: (c.fond(NUIT), c.degrade(.0, .6, NUIT3, 1., 0.), c.ligne([(.5, .12), (.5, .75)], 9)), at, plume=1.7))
    # ── visage de porcelaine : yeux en croissant, sourire d'une oreille à l'autre, fêlure ──
    arc = lambda x, y, l, h, n=11, e=.03: [(x + l * u, y - h * (1 - u * u)) for u in np.linspace(-1, 1, n)] + [(x + l * u * .92, y - h * (1 - u * u) + e * (1 - u * u) ** .6 + .004) for u in np.linspace(1, -1, n)]
    W_, y0 = .315, .575; hau = lambda u: y0 + .150 * (1 - u * u); ba = lambda u: y0 + .285 * (1 - abs(u) ** 2.2) ** .85; U = np.linspace(-1, 1, 21); Hh = [(.5 + W_ * u, hau(u)) for u in U]; bas = [(.5 + W_ * u, ba(u)) for u in U[::-1]]
    MQ = [dict(f='poly', p=arc(.690, .490, .110, .115, e=.052), col=ENCRE, m=1), dict(f='poly', p=Hh + bas, col=ENCRE)]
    MQ += [dict(f='ligne', p=[(.5 - W_ + .004, y0 + .006), (.5 - W_ - .018, y0 - .012), (.5 - W_ - .012, y0 - .045)], col=ENCRE, l=.013, m=1), dict(f='poly', p=[(.5 + W_ * .86 * u, hau(u * .86) + .012) for u in U] + [(.5 + W_ * .86 * u, ba(u * .86) - .012) for u in U[::-1]], col=MASQ)]
    MQ.append(dict(f='ligne', p=[(.5 + W_ * .86 * u, (hau(u * .86) * .52 + ba(u * .86) * .48)) for u in U], col=ENCRE, l=.009))
    for i in range(-5, 6): u = i / 6.2; MQ.append(dict(f='ligne', p=[(.5 + W_ * u, hau(u)), (.5 + W_ * u * .985, ba(u))], col=ENCRE, l=.008))
    for P_ in ([(.60, .02), (.585, .13), (.63, .20), (.605, .29), (.64, .36), (.632, .395)], [(.63, .20), (.70, .235), (.72, .29)], [(.605, .29), (.555, .325)], [(.30, .98), (.33, .90), (.30, .84), (.325, .79)]): MQ.append(dict(f='ligne', p=P_, col='#7a84a4', l=.0085))
    
    V_ = dict(trait=ENCRE, peau=MASQ, oeil=dict(non=1), bouche=dict(non=1, y=.72), marques=MQ)
    return s, M, dict(nom='Hyuto', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=3.1)
