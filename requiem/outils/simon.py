"""Simon, d'après sa fiche dessinée : tête large, pointes massives, baggy anguleux, étoile de lancer."""
from trait import *
ENCRE = '#1b1424'; NOIR, VESTE, CLAIR, PANT, GRIS = '#2c2438', '#322a40', '#e9e2ee', '#625d6b', '#a39dac'
def fabrique():
    s = rig(H=1.50, tete=.33, epaule=.125, hanche=.084, jambe=.45, bras=.2, avant=.19, main=.080, pied=.19, cou=.03); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .163, -.004); R = V3(.176, .166, .168)
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    # ── tête ──
    tete = boule('tete', Hc, R, CLAIR, 'tete', n=32, m=22, deforme=lambda d: np.stack([1 + .03 * np.exp(-((d[:, 1] + .25) / .35) ** 2), np.where(d[:, 1] < 0, .97, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .05, .048), (1, .056, .05)], CLAIR, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=.5))
    # ── cheveux ──
    def pc(c):
        c.fond(NOIR); c.degrade(.0, .55, '#40354f', .55, 0.)
        for a, e in ((52, 3.4), (90, 4.6), (128, 3.)): c.trait([(a, .16), (a + (90 - a) * .3, .55), (90 + (a - 90) * .25, .93)], e, ENCRE, (.2, 1, .1))
        c.trait([(232, .1), (262, .5), (270, .9)], 4, ENCRE); c.trait([(300, .15), (285, .6), (272, .92)], 3.4, ENCRE)
    calotte = boule('calotte', Hc + [0, .006, -.006], R * [1.075, 1.085, 1.09], NOIR, 'tete', n=28, m=18, deforme=lambda d: 1 - .17 * ss(.0, .16, d[:, 2] - .30 - .62 * np.maximum(d[:, 1], 0) ** 1.4 + .35 * np.maximum(-d[:, 1], 0)) * ss(-1.2, -.6, -np.abs(d[:, 1]))); M.append(calotte)
    L = lambda nom, P, w, ep=.42, att='tete', n=10, **k: M.append(lame(nom, P, w, ep, ('c', Hc - [0, .02, .02]), pc, att, n=n, **k))
    ch = {}
    def os_ch(nom, pts):
        l = []; p = 'tete'
        for i in range(len(pts) - 1): o = f'{nom}{i}'; s.os(o, p, pts[i], pts[i + 1]); p = o; l.append(o)
        ch[nom] = l; return ('chaine', ['tete', *l])
    # grandes pointes vers l'arrière
    def pique(nom, P, w, ep=.5, n=10): a = os_ch('ch_' + nom, [P[1], P[2], P[3]] if len(P) > 3 else [P[1], P[2]]); L(nom, P, w, ep, a, n)
    pique('haut', [tp(0, 72, .98), tp(180, 84, 1.34), tp(180, 56, 1.80), tp(180, 40, 2.62)], [.09, .150, .115, 0], .46)
    for g, S in ((1, 'G'), (-1, 'D')):
        pique('sup' + S, [tp(58 * g, 62, .98), tp(106 * g, 60, 1.34), tp(126 * g, 40, 1.86), tp(130 * g, 28, 2.62)], [.07, .128, .098, 0], .48)
        pique('mil' + S, [tp(86 * g, 30, .98), tp(112 * g, 20, 1.32), tp(124 * g, 4, 1.80), tp(128 * g, -4, 2.50)], [.06, .120, .090, 0], .48)
        pique('bas' + S, [tp(108 * g, 0, .98), tp(134 * g, -16, 1.24), tp(142 * g, -36, 1.66), tp(144 * g, -46, 2.36)], [.05, .100, .074, 0], .48)
    pique('nuque', [tp(180, 10, 1.0), tp(180, -14, 1.32), tp(180, -36, 1.72), tp(180, -46, 2.42)], [.07, .120, .088, 0], .44)
    # frange
    L('fr0', [tp(8, 70, 1.05), tp(4, 44, 1.17), tp(-4, 20, 1.17), tp(-5, -7, 1.12)], [.045, .066, .046, 0], .34)
    L('fr1', [tp(-16, 72, 1.05), tp(-30, 46, 1.17), tp(-47, 26, 1.20), tp(-66, 12, 1.24), tp(-86, 10, 1.60)], [.05, .068, .056, .04, 0], .36, n=12)
    L('fr2', [tp(26, 70, 1.05), tp(32, 44, 1.18), tp(40, 22, 1.19), tp(33, -1, 1.13)], [.045, .062, .046, 0], .34)
    L('fr3', [tp(50, 62, 1.05), tp(60, 38, 1.18), tp(66, 14, 1.2), tp(58, -14, 1.14)], [.04, .056, .042, 0], .34)
    L('fr4', [tp(-48, 60, 1.03), tp(-60, 34, 1.15), tp(-66, 8, 1.17), tp(-57, -14, 1.13)], [.04, .052, .038, 0], .34)
    for g, S in ((1, 'G'), (-1, 'D')):  # longues mèches des tempes, bout retroussé
        P = [tp(80 * g, 26, 1.05), tp(76 * g, -4, 1.16), tp(70 * g, -34, 1.22), tp(58 * g, -58, 1.42), tp(46 * g, -56, 1.62)]; a = os_ch('ch_tempe' + S, [P[1], P[2], P[3]]); L('tempe' + S, P, [.036, .046, .040, .022, 0], .42, a, 12)
        P = [tp(100 * g, 6, 1.04), tp(98 * g, -26, 1.18), tp(94 * g, -50, 1.42), tp(104 * g, -58, 1.72)]; L('mech' + S, P, [.036, .046, .03, 0], .42, a, 10)
    # grande mèche en croissant
    P = [(.012, 1.485, .035), (-.052, 1.555, .04), (-.066, 1.640, .034), (-.012, 1.715, .02), (.065, 1.728, .01), (.118, 1.700, .004)]; a = os_ch('ch_epi', [P[0], P[2], P[4]]); M.append(lame('epi', P, [.008, .021, .027, .024, .014, 0], .55, (.35, .1, 1), pc, a, n=16))
    # ── casque audio ──
    A = [Hc + R * 1.175 * V3(math.sin(q), math.cos(q), .16 + .10 * math.cos(q)) for q in np.radians(np.linspace(-84, 84, 15))]; M.append(tuyau('arceau', A, [(0, .017, .007), (.5, .021, .008), (1, .017, .007)], CLAIR, 'tete', n=8, anneaux=16, sq=4, devant=(0, 0, 1), lisse_chemin=1, brille=.5))
    for g in (1, -1):
        o = Hc + [g * R[0] * 1.20, -.004, .020]; ct = [(-.034, -.060), (.034, -.060), (.047, -.044), (.047, .044), (.034, .060), (-.034, .060), (-.047, .044), (-.047, -.044)]; M.append(extrude('coque', ct, .030, .008, (o, (0, 0, -g), (0, 1, 0)), lambda c: (c.fond(CLAIR), c.forme([(.27, .2), (.73, .2), (.80, .3), (.80, .7), (.73, .8), (.27, .8), (.2, .7), (.2, .3)], '#cfc7d6', trait=3)), 'tete', brille=.4)); M.append(extrude('coussin', [(x * .9, y * .9) for x, y in ct], .022, .006, (o - [g * .024, 0, 0], (0, 0, -g), (0, 1, 0)), VESTE, 'tete'))
    # ── gilet ──
    def pg(c):
        c.fond(VESTE)
        for a in (-62, 62): c.trait([(a * 1.06, .30), (a * .98, .44), (a * .72, .52)], 4.2)  # plis de poitrine
        c.trait([(10, .60), (30, .53), (47, .43)], 4.6); c.trait([(12, .80), (34, .73), (56, .70)], 4.6); c.trait([(-12, .56), (-22, .60), (-34, .58)], 4.); c.trait([(60, .90), (72, .80), (78, .66)], 3.6)
        for g in (1, -1): c.forme([(g * 38, .68), (g * 45, .665), (g * 56, .875), (g * 49, .89)], '#241d30', trait=4)
        for g in (1, -1): c.trait([(g * 100, .22), (g * 96, .5), (g * 100, .98)], 3.6)
        c.trait([(180 - 26, .18), (180 - 60, .22)], 4); c.trait([(-154, .18), (-120, .22)], 4); c.ligne([(-180, .16), (180, .16)], .1); c.trait([(150, .45), (170, .52), (178, .50)], 4); c.trait([(-130, .7), (-150, .76), (-172, .74)], 4)
        c.forme([(-7.5, -.02), (7.5, -.02), (7.5, 1.02), (-7.5, 1.02)], '#241d30'); n = 21
        for i in range(n): t = .02 + i / n; c.forme([(-5.2, t), (5.2, t), (5.2, t + .028), (-5.2, t + .028)], GRIS)
        for g in (1, -1): c.ligne([(g * 7.5, 0), (g * 7.5, 1)], 3)
    M.append(tuyau('gilet', [(0, sy + .012, -.012), (0, hy + .075, 0)], [(0, .062, .058, 0, 0), (.055, .108, .076), (.12, .137, .090), (.24, .144, .099), (.50, .136, .100), (.78, .138, .098), (1, .146, .104)], pg, ['bassin', 'colonne', 'torse'], n=26, anneaux=16, sq=2.45, net=.5, bouts=(True, True), dur=.05))
    M.append(tuyau('bas_gilet', [(0, hy + .092, 0), (0, hy + .040, 0)], [(0, .146, .104), (.12, .152, .110), (.88, .152, .110), (1, .140, .10)], lambda c: (c.fond(GRIS), c.cotes(.0, 1., 40, 3, pente=5)), ['bassin', 'colonne'], n=26, anneaux=5, sq=2.45, net=1))
    # col de sweat clair, capuche dans le dos
    for i, (y, r, e, h) in enumerate(((sy + .020, .088, .021, .030), (sy - .004, .110, .020, .027))):
        q = np.radians(np.linspace(-158, 158, 20)) + math.pi; P = [(math.sin(a) * r * 1.03, y + .018 * (1 - math.cos(a)) / 2 * (1 if i == 0 else .7) - .026 * (max(0, math.cos(a)) ** 3), math.cos(a) * r * .92 - .008) for a in np.radians(np.linspace(14, 346, 22))]; M.append(tuyau(f'col{i}', P, [(0, .010, h * .8), (.08, e, h), (.5, e * 1.2, h * 1.15), (.92, e, h), (1, .010, h * .8)], lambda c: (c.fond(CLAIR), c.trait([(0, .1), (20, .3), (0, .5), (-20, .7), (0, .92)], 3), c.trait([(70, .15), (55, .34)], 3), c.trait([(60, .85), (75, .66)], 3)), ['cou', 'torse'], n=10, anneaux=22, devant=(0, 1, 0), lisse_chemin=1, dur=.02))
    M.append(boule('capuche', (0, sy - .045, -.115), (.118, .082, .058), lambda c: (c.fond(CLAIR), c.trait([(-150, .45), (180 - 360, .62)], 4), c.trait([(150, .45), (180, .62)], 4), c.trait([(170, .3), (150, .5), (120, .6)], 3.5), c.trait([(-170, .3), (-150, .5), (-120, .6)], 3.5)), 'torse', n=20, m=12, deforme=lambda d: np.stack([1 - .25 * np.maximum(-d[:, 1], 0), np.ones(len(d)), np.ones(len(d))], 1)))
    # tirette de fermeture + étoile
    M.append(extrude('tirette', [(-.012, .030), (.012, .030), (.026, -.028), (-.026, -.028)], .012, .004, ((-.022, sy - .075, .102), (1, .12, .1), (-.1, 1, -.12)), lambda c: (c.fond('#a9a3b2'), c.forme([(.34, .55), (.62, .55), (.68, .78), (.30, .78)], VESTE, trait=4)), 'torse', brille=.6))
    et = []
    for k in range(4): a = math.radians(45 + 90 * k + 8); e = .082 if k in (0, 1) else .062; et += [(math.cos(a) * e, math.sin(a) * e), (math.cos(a + .30) * e * .62, math.sin(a + .30) * e * .62), (math.cos(a + .785) * .026, math.sin(a + .785) * .026), (math.cos(a + 1.27) * (.062 if k in (1, 2) else .082) * .62, math.sin(a + 1.27) * (.062 if k in (1, 2) else .082) * .62)]
    def pe(c): c.fond('#f4eff8'); m = np.array(et); mn, mx = m.min(0), m.max(0); o = (0 - mn) / (mx - mn); q = lambda r, n=20: [(o[0] + math.cos(a) * r / (mx - mn)[0], 1 - o[1] - math.sin(a) * r / (mx - mn)[1]) for a in np.linspace(0, 2 * np.pi, n)]; c.forme(q(.017), '#4d4460', trait=4)
    M.append(extrude('etoile', et, .018, .005, ((.066, sy - .100, .100), (1, 0, -.35), (0, 1, .10)), pe, 'torse', brille=.8))
    # ── manches ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; P = [a - d * .035 + [0, .004, 0], a, b, w - d * .004]
    def pm(c):
        c.fond(CLAIR)
        for A in (0, 175): c.trait([(A - 50, .50), (A - 8, .455), (A + 26, .50), (A + 58, .475)], 4.4, plein=(.1, 1, .8, .1)); c.trait([(A + 20, .555), (A + 48, .575)], 3.4)
        c.trait([(-20, .80), (18, .83), (50, .80)], 4); c.trait([(130, .74), (158, .79), (178, .78)], 4); c.trait([(70, .16), (88, .24), (84, .34)], 3.6); c.trait([(-100, .2), (-84, .28)], 3.4); c.trait([(-70, .87), (-40, .84)], 3.4)
    m = tuyau('manche_G', P, [(0, .044, .046), (.10, .059, .060), (.26, .060, .059), (.42, .054, .054), (.49, .046, .048), (.55, .061, .060), (.72, .064, .062), (.86, .067, .064), (.95, .063, .060), (1, .050, .048)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=20, net=.75, dur=.022); M += [m, reflet(m)]
    m = tuyau('poignet_G', [w - d * .018, w + d * .016], [(0, .046, .044), (.2, .049, .047), (.85, .046, .044), (1, .036, .034)], lambda c: (c.fond(CLAIR), c.ligne([(-180, .14), (180, .14)], 2.4), c.cotes(.2, .95, 18, 2)), 'avant_G', n=16, anneaux=4, net=1); M += [m, reflet(m)]
    M += mains(s, CLAIR, ep=1.35)
    # ── pantalon ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pp(c):
        c.fond(PANT)
        c.trait([(-52, .10), (-20, .16), (16, .14)], 5); c.trait([(-60, .20), (-30, .235), (-8, .22)], 4.2); c.trait([(-30, .45), (4, .50), (38, .46)], 4.6); c.trait([(-14, .555), (16, .585)], 3.8); c.trait([(-60, .86), (-22, .70), (14, .685), (22, .80)], 5.2, plein=(.1, 1, .9, .2)); c.trait([(28, .92), (44, .80), (58, .76)], 4.4); c.trait([(-40, .95), (-10, .88), (16, .91)], 4.6)
        c.trait([(150, .16), (178, .22)], 4.6); c.trait([(-178, .22), (-140, .12)], 4.6); c.trait([(140, .52), (172, .47), (180, .48)], 4.6); c.trait([(-180, .48), (-140, .54)], 4.4); c.trait([(-160, .62), (-130, .58)], 3.8); c.trait([(130, .9), (160, .74), (180, .76)], 5); c.trait([(-180, .85), (-150, .92), (-120, .84)], 4.6)
        z = [(0, 0), (.07, 5), (.46, 0), (.50, -8), (.56, 4), (.88, -4), (.93, 8), (1, 2)]; g = [(90 + o, t) for t, o in z]; c.forme([(a - 15, t) for a, t in g] + [(a + 15, t) for a, t in g[::-1]], CLAIR); c.ligne([(a - 15, t) for a, t in g], 4.6); c.ligne([(a + 15, t) for a, t in g], 4.6)
    m = tuyau('jambe_G', [h + [-.006, .062, 0], h + [.006, -.05, .002], k + [.016, 0, .006], an + [.016, .150, .004]], [(0, .084, .104), (.16, .096, .110), (.38, .092, .102), (.47, .078, .090), (.55, .098, .108), (.74, .108, .114), (.88, .122, .124), (.95, .108, .110), (1, .060, .062)], pp, ['bassin', 'cuisse_G', 'jambe_G'], n=20, anneaux=20, sq=2.3, net=.7, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += [m, reflet(m)]
    M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .062, 0)], [(0, .142, .102), (.45, .150, .108), (.8, .125, .098), (1, .06, .07)], lambda c: (c.fond(PANT), c.trait([(-46, .42), (-8, .72), (8, .72)], 5), c.trait([(56, .44), (20, .60), (-10, .78)], 4.6), c.forme([(22, .16), (56, .16), (56, .40), (22, .38)], PANT, trait=3.4)), 'bassin', n=24, anneaux=6, sq=2.4, net=.6))
    m = tuyau('cheville_G', [an + [.012, .185, .004], an + [.006, .088, .006]], [(0, .060, .062), (.25, .068, .070), (.8, .066, .068), (1, .058, .060)], lambda c: (c.fond('#7d7787'), c.cotes(0, 1, 22, 3, pente=4)), 'jambe_G', n=16, anneaux=5, net=1); M += [m, reflet(m)]
    # pan de chemise à damier
    def pk(c):
        c.fond('#4a4058')
        for i in range(10):
            for j in range(8):
                if (i + j) % 2: c.forme([(i / 10, j / 8), ((i + 1) / 10, j / 8), ((i + 1) / 10, (j + 1) / 8), (i / 10, (j + 1) / 8)], '#2c2438')
    M.append(extrude('pan', [(-.075, .05), (.055, .05), (.040, -.028), (-.030, -.074), (-.082, -.110)], .008, .002, ((-.120, hy - .002, .122), (.86, 0, .50), (.02, 1, -.02)), pk, ['bassin', 'cuisse_D']))
    for m in chaussure(s, dessus='#2e2639', L=.315, l=.072, h=.060, tige=.185): M += [m, reflet(m)]
    V_ = dict(trait=ENCRE, peau=CLAIR, oeil=dict(x=.205, y=.535, l=.158, h=.130, iris='#5a5266', pupille='#2a2333', rx=.34, ry=.80, repos=.42, queue=.10, iy=-.18, vers=.05), base=dict(c=.8, w=1., rx=0), bouche=dict(y=.80, l=.085, t=.011))
    return s, M, dict(nom='Simon', visage=V_, chaines=list(ch.values()), souples={c[0]: dict(raide=150, amorti=9, max=.45) for c in ch.values()}, encre=ENCRE)
