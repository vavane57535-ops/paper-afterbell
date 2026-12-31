"""Simon, d'après son dessin (forme de gauche) : mèche balayée qui sort du visage, pointe entre les yeux, trois ailerons derrière, épi en croissant, casque blanc, regard en coin sous des paupières lourdes, étoile de lancer.
Fabrique : python tapes/outils/perso/simon.py [sortie.glb]"""
import os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_quatre import *
ENCRE = '#17111f'; NOIR, VESTE, CLAIR, PANT, GRIS = '#322b3e', '#3b3348', '#e4dfe4', '#5a5660', '#979198'
def fabrique(autre=None):
    """autre(s, M, Hc, R, os_ch, TT) : la variante Shoda (shoda.py) pose ses propres cheveux et rend son visage."""
    s = rig(H=1.80, tete=.365, epaule=.134, hanche=.090, jambe=.490, bras=.258, avant=.240, main=.108, pied=.24, cou=.03); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .178, -.002); R = V3(.206, .184, .186); tp = crane(Hc, R); ch = {}
    K = .000700; D = releve(486, 640, K, Hc)  # pixels du dessin (tête agrandie deux fois)
    TT = tete_ronde(Hc, R * [.985, 1, 1], CLAIR, .06, .045, pointu=.05, bas=1.10); M.append(TT); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .05, .048), (1, .056, .05)], CLAIR, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=.5))
    # ── cheveux : aplats, presque aucun trait à l'intérieur, comme sur le dessin ──
    def os_ch(nom, pts):
        l = []; p = 'tete'
        for i in range(len(pts) - 1): o = f'{nom}{i}'; s.os(o, p, pts[i], pts[i + 1]); p = o; l.append(o)
        ch[nom] = l; return ('chaine', ['tete', *l])
    V_ = autre(s, M, Hc, R, os_ch, TT) if autre else None
    if not autre:
        calotte = boule('calotte', Hc + [0, .010, -.012], R * [1.07, 1.10, 1.10], NOIR, 'tete', n=28, m=18, deforme=lambda d: 1 - .20 * ss(.0, .16, d[:, 2] - .22 - .62 * np.maximum(d[:, 1], 0) ** 1.4 + .35 * np.maximum(-d[:, 1], 0))); M.append(calotte)
        dev = casque(Hc, R[0] * 1.10, R[1] * 1.14, R[2] * 1.10)
        def pm(P, T):  # peint : fond + quelques traits du dessin
            q = plan(P, D); return lambda c: (c.fond(NOIR), [c.trait(q(t), e, ENCRE, pr) for t, e, pr in T])
        def piece(nom, px, z0, T, traits=(), att='tete', **k): P = D(px); M.append(galbe(nom, P, z0, T, pm(P, traits), att, **k)); return P
        # frange d'un seul tenant : mèche balayée à gauche, pointe entre les yeux, rideau rond sur l'œil gauche
        FR = [(330, 330), (245, 350), (228, 410), (190, 480), (120, 565), (30, 635), (95, 655), (180, 655), (245, 630), (312, 585), (320, 620), (348, 670), (398, 738), (455, 778), (458, 715), (474, 655), (487, 696), (500, 640), (556, 520), (566, 565), (586, 625), (622, 680), (668, 704), (735, 706), (790, 600), (800, 530), (750, 470), (640, 405), (540, 370), (430, 345)]
        z = lambda x, y: dev(x, y) + .004 + .05 * np.clip((Hc[0] - .19 - x) / .13, 0, 1); a = os_ch('ch_balai', [V3(*D([(210, 500)])[0], .105), V3(*D([(130, 580)])[0], .060), V3(*D([(30, 635)])[0], .050)])
        piece('frange', FR, z, .040, [([(312, 500), (312, 545), (318, 600)], 6.5, (.1, .8, 1)), ([(536, 512), (506, 570), (484, 640)], 6, (.3, 1, .6)), ([(556, 520), (552, 505)], 4, (1, .1)), ([(718, 548), (704, 600), (712, 680)], 6, (.1, 1, .5)), ([(420, 352), (370, 370), (330, 388)], 5, (.1, 1, .1))], a, pas=.0205)
        # tempe gauche : longue mèche devant l'oreille, trois pointes fines sur la joue
        TG = [(742, 640), (738, 720), (712, 790), (676, 836), (618, 856), (556, 838), (588, 880), (640, 898), (700, 890), (668, 912), (610, 920), (650, 950), (690, 944), (672, 984), (700, 966), (722, 922), (738, 900), (736, 932), (764, 900), (800, 880), (796, 820), (804, 740), (800, 600), (780, 560)]
        a = os_ch('ch_tempeG', [V3(*D([(765, 700)])[0], .055), V3(*D([(735, 830)])[0], .080), V3(*D([(690, 960)])[0], .100)]); piece('tempeG', TG, lambda x, y: .072 + .034 * np.clip((Hc[1] - .02 - y) / .20, 0, 1) - np.clip(x - .16, 0, 1) * .6, .020, [([(700, 838), (660, 866), (600, 862)], 4.5, (1, .7, .1))], a, pas=.0150, arete=.4, vif=30)
        # tempe droite : mèches qui rebiquent vers l'extérieur, bouts effilés
        TD = [(300, 640), (225, 680), (205, 740), (150, 812), (70, 874), (150, 850), (205, 822), (150, 860), (126, 915), (128, 975), (164, 1036), (160, 985), (185, 930), (222, 900), (212, 950), (168, 1000), (222, 988), (264, 948), (290, 890), (300, 800)]
        a = os_ch('ch_tempeD', [V3(*D([(250, 740)])[0], .03), V3(*D([(200, 850)])[0], .045), V3(*D([(160, 1000)])[0], .055)]); piece('tempeD', TD, lambda x, y: .046 + .022 * np.clip((Hc[1] - .06 - y) / .2, 0, 1), .024, [([(215, 815), (180, 825), (150, 850)], 5, (1, .8, .1))], a, pas=.0160, arete=.35, vif=30)
        # trois ailerons du dessin : vus de face, ce contour ; vus de côté, ils filent en arrière
        F1 = [(300, 345), (380, 305), (470, 258), (560, 215), (645, 188), (750, 190), (860, 214), (930, 245), (968, 272), (890, 300), (826, 345), (780, 402), (770, 500), (600, 470), (420, 420)]
        F2 = [(640, 400), (780, 398), (880, 425), (985, 474), (1085, 545), (1130, 640), (1165, 745), (1080, 725), (985, 712), (902, 708), (850, 760), (740, 700)]
        F3 = [(760, 600), (902, 700), (985, 790), (1085, 890), (1066, 1000), (1035, 1092), (1000, 1012), (940, 932), (865, 850), (800, 800)]
        for i, (F, T, z, w, pts) in enumerate(((F1, .085, lambda x, y: .000 - .95 * np.maximum(x - .03, 0), .075, ((700, 300), (830, 270), (968, 272))), (F2, .085, lambda x, y: -.035 - .80 * np.maximum(x - .10, 0), .075, ((860, 540), (1000, 600), (1165, 745))), (F3, .075, lambda x, y: -.055 - .72 * np.maximum(x - .12, 0), .065, ((900, 780), (990, 880), (1035, 1090))))):
            a = os_ch(f'ch_aile{i}', [V3(*p, z(p[0], p[1])) for p in D(pts)]); piece(f'aile{i}', F, z, T * .8, (), a, larg=w, dos=.9, pas=.030, arete=.75, vif=24)
        # tout l'arrière d'un seul tenant : la nappe part sous le casque et fait le tour, sans couture ni trou
        def nappe_ch(nom, LL, idx, n_os=2, **k):
            n = len(LL); a = ['tete']; k = dict(dict(haut=14., k0=1.05, k=1.15), **k); _, f = chevelure(nom, Hc, R, LL, NOIR, 'tete', **k)
            for i in idx: a += os_ch(f'ch_{nom}{i}_', [f(2 * i, u) for u in np.linspace(.62, 1, n_os + 1)])[1][1:]
            M.extend(chevelure(nom, Hc, R, LL, chev_peint(NOIR, n // 2 + 1, ENCRE, 7), ('chaine', a), **k)[0])
        nappe_ch('nuque', [(52, -.04, 1.08), (62, -.135, 1.10), (74, -.10, 1.12), (88, -.245, 1.20), (102, -.135, 1.16), (118, -.315, 1.34, 4), (134, -.165, 1.18), (150, -.345, 1.42, 4), (164, -.185, 1.2), (180, -.375, 1.46), (196, -.185, 1.2), (211, -.350, 1.42, -3), (227, -.165, 1.18), (243, -.315, 1.34, -4), (258, -.135, 1.16), (272, -.245, 1.20), (286, -.10, 1.12), (298, -.135, 1.10), (308, -.04, 1.08)], (3, 5, 7, 9, 11, 13, 15), creux=.075, nt=10)
        # hérisson : grandes lames qui partent en arrière, de profil comme de dos
        def pique(nom, P, w, e=.62, **k):
            P = [V3(*p) for p in P]; a = os_ch('ch_' + nom, [P[1], P[2], P[3]]); M.append(lame(nom, P, w, e, k.get('de', (0, .55, -1)), lambda c: (c.fond(NOIR), c.trait([(90, .30), (86, .62), (90, .92)], 6, ENCRE, (.1, 1, .1))), a, n=8, c=8, net=.25, dos=.9, feuille='pique'))
        H_ = lambda x, y, z: Hc + [x, y, z]
        pique('p_haut', [H_(.02, .13, -.05), H_(.03, .235, -.20), H_(.03, .235, -.36), H_(.01, .165, -.50)], [.09, .100, .062, 0])
        pique('p_mil', [H_(-.05, .04, -.10), H_(-.09, .095, -.25), H_(-.12, .060, -.39), H_(-.15, -.050, -.52)], [.09, .095, .060, 0], de=(-.45, .5, -1))
        pique('p_milG', [H_(.08, .02, -.10), H_(.12, .055, -.25), H_(.15, .010, -.37), H_(.17, -.105, -.47)], [.08, .088, .056, 0], de=(.45, .5, -1))
        pique('p_bas', [H_(.0, -.05, -.12), H_(-.02, -.055, -.27), H_(-.03, -.130, -.38), H_(-.04, -.270, -.44)], [.08, .085, .055, 0])
        # épi en croissant et sa petite pointe
        e = lambda x, y, z=.03: V3(*D([(x, y)])[0], z); P = [e(372, 350, .06), e(312, 285, .05), e(282, 200), e(300, 115), e(368, 55), e(440, 40), e(506, 64)]; a = os_ch('ch_epi', [P[0], P[2], P[4]]); M.append(lame('epi', P, [.006, .013, .021, .022, .017, .010, 0], .55, (0, .1, 1), NOIR, a, n=20, plume=1.2)); M.append(lame('epi2', [e(370, 352, .06), e(400, 305, .05), e(455, 250, .04), e(516, 190, .03)], [.012, .020, .013, 0], .6, (0, .2, 1), NOIR, 'tete', n=9))
        # ── casque audio : bande blanche fine au centre, écouteurs ──
        AR = lambda P: [(x / 1.1 + 20, y / 1.1) for x, y in P]; M.append(bandeau_pose([m for m in M if m.nom in ('calotte', 'frange', 'aile0')], D(AR([(316, 432), (370, 410), (440, 400), (540, 407), (640, 428), (715, 466), (775, 510), (826, 552)])), np.array([.05, .4, .75, 1., 1.05, .95, .6, .05]) * .0185, CLAIR, 'tete'))
        for g in (1, -1):  # écouteurs : deux morceaux à facettes, serrés contre la tête
            o = Hc + [g * R[0] * 1.105, .004, .012]; q = nz(V3(.30 * g, 0, 1)); hx = q * -g
            A1 = [(-.050, .040), (-.026, .078), (.022, .086), (.050, .046), (.052, -.022), (.026, -.052), (-.030, -.046), (-.052, -.012)]; A2 = [(-.034, -.052), (.024, -.060), (.040, -.082), (.030, -.112), (-.022, -.108), (-.040, -.080)]
            M.append(facettes(extrude('coque', A1, .034, .012, (o, hx, (-.10 * g, 1, 0)), lambda c: (c.fond(CLAIR), c.ligne([(.70, -.1), (.80, .30), (.80, .72), (.62, 1.1)], 6)), 'tete'))); M.append(facettes(extrude('coque2', A2, .028, .010, (o, hx, (-.10 * g, 1, 0)), CLAIR, 'tete')))
    # ── gilet ──
    def pg(c):
        c.fond(VESTE)
        for a in (-62, 62): c.trait([(a * 1.06, .30), (a * .98, .44), (a * .72, .52)], 4.2)  # plis de poitrine
        c.trait([(9, .58), (26, .46), (50, .30)], 5.4); c.trait([(10, .82), (30, .74), (62, .62)], 5.4); c.trait([(-12, .56), (-22, .60), (-34, .58)], 4.); c.trait([(60, .90), (72, .80), (78, .66)], 3.6)
        for g in (1, -1): c.forme([(g * 38, .68), (g * 45, .665), (g * 56, .875), (g * 49, .89)], '#241d30', trait=4)
        for g in (1, -1): c.trait([(g * 100, .22), (g * 96, .5), (g * 100, .98)], 3.6)
        c.trait([(180 - 26, .18), (180 - 60, .22)], 4); c.trait([(-154, .18), (-120, .22)], 4); c.ligne([(-180, .16), (180, .16)], .1); c.trait([(150, .45), (170, .52), (178, .50)], 4); c.trait([(-130, .7), (-150, .76), (-172, .74)], 4)
        c.forme([(-7.5, -.02), (7.5, -.02), (7.5, 1.02), (-7.5, 1.02)], '#241d30'); n = 21
        for i in range(n): t = .02 + i / n; c.forme([(-5.2, t), (5.2, t), (5.2, t + .028), (-5.2, t + .028)], GRIS)
        for g in (1, -1): c.ligne([(g * 7.5, 0), (g * 7.5, 1)], 3)
    M.append(tuyau('gilet', [(0, sy + .012, -.012), (0, hy + .075, 0)], [(0, .062, .058, 0, 0), (.055, .108, .076), (.12, .137, .090), (.24, .148, .101), (.50, .138, .102), (.78, .140, .100), (1, .148, .106)], pg, ['bassin', 'colonne', 'torse'], n=26, anneaux=16, sq=2.45, net=.5, bouts=(True, True), dur=.05))
    M.append(tuyau('bas_gilet', [(0, hy + .092, 0), (0, hy + .040, 0)], [(0, .146, .104), (.12, .152, .110), (.88, .152, .110), (1, .140, .10)], lambda c: (c.fond(GRIS), c.cotes(.0, 1., 40, 3, pente=5)), ['bassin', 'colonne'], n=26, anneaux=5, sq=2.45, net=1))
    # col de sweat clair, capuche dans le dos
    for i, (y, r, e, h) in enumerate(((sy + .006, .092, .021, .030), (sy - .016, .114, .020, .027))):
        q = np.radians(np.linspace(-158, 158, 20)) + math.pi; P = [(math.sin(a) * r * 1.03, y + .018 * (1 - math.cos(a)) / 2 * (1 if i == 0 else .7) - .026 * (max(0, math.cos(a)) ** 3), math.cos(a) * r * .92 - .008) for a in np.radians(np.linspace(14, 346, 22))]; M.append(tuyau(f'col{i}', P, [(0, .010, h * .8), (.08, e, h), (.5, e * 1.2, h * 1.15), (.92, e, h), (1, .010, h * .8)], lambda c: (c.fond(CLAIR), c.trait([(0, .1), (20, .3), (0, .5), (-20, .7), (0, .92)], 3), c.trait([(70, .15), (55, .34)], 3), c.trait([(60, .85), (75, .66)], 3)), ['cou', 'torse'], n=10, anneaux=22, devant=(0, 1, 0), lisse_chemin=1, dur=.02))
    M.append(boule('capuche', (0, sy - .045, -.098), (.112, .078, .044), lambda c: (c.fond(CLAIR), c.trait([(-150, .45), (180 - 360, .62)], 4), c.trait([(150, .45), (180, .62)], 4), c.trait([(170, .3), (150, .5), (120, .6)], 3.5), c.trait([(-170, .3), (-150, .5), (-120, .6)], 3.5)), 'torse', n=20, m=12, deforme=lambda d: np.stack([1 - .25 * np.maximum(-d[:, 1], 0), np.ones(len(d)), np.ones(len(d))], 1)))
    # tirette de fermeture + étoile
    M.append(extrude('tirette', [(-.013, .040), (.015, .040), (.036, -.038), (-.032, -.038)], .012, .004, ((-.034, sy - .078, .106), (1, .12, .1), (-.1, 1, -.12)), lambda c: (c.fond('#a9a3b2'), c.forme([(.34, .55), (.62, .55), (.68, .78), (.30, .78)], VESTE, trait=4)), 'torse', brille=.6))
    S_ = lambda P: [((x - 555) * .00056, (255 - y) * .00058) for x, y in P]
    et = S_([(405, 58), (452, 102), (492, 158), (518, 196), (555, 188), (592, 196), (628, 164), (674, 118), (727, 80), (706, 138), (672, 184), (640, 218), (634, 258), (622, 292), (634, 340), (647, 408), (606, 366), (578, 318), (555, 322), (530, 318), (492, 352), (424, 412), (440, 356), (464, 304), (482, 270), (472, 228), (436, 166)])
    def pe(c): c.fond('#f4eff8'); m = np.array(et); mn, mx = m.min(0), m.max(0); o = (0 - mn) / (mx - mn); q = lambda r, n=22: [(o[0] + math.cos(a) * r / (mx - mn)[0], 1 - o[1] - math.sin(a) * r / (mx - mn)[1]) for a in np.linspace(0, 2 * np.pi, n)]; c.forme(q(.0245), VESTE, trait=6)
    M.append(extrude('etoile', et, .014, .004, ((.100, sy - .110, .116), (1, 0, -.30), (0, 1, .06)), pe, 'torse', brille=.8, lueur=.35 if autre else 0.))
    # ── manches ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; P = [a - d * .035 + [0, .004, 0], a, b, w - d * .004]
    def pm(c):
        c.fond(CLAIR)
        for A in (0, 175): c.trait([(A - 50, .50), (A - 8, .455), (A + 26, .50), (A + 58, .475)], 4.4, plein=(.1, 1, .8, .1)); c.trait([(A + 20, .555), (A + 48, .575)], 3.4)
        c.trait([(-20, .80), (18, .83), (50, .80)], 4); c.trait([(130, .74), (158, .79), (178, .78)], 4); c.trait([(70, .16), (88, .24), (84, .34)], 3.6); c.trait([(-100, .2), (-84, .28)], 3.4); c.trait([(-70, .87), (-40, .84)], 3.4)
    m = tuyau('manche_G', [P[0], P[1], P[2] + V3(.018, .016, -.010), P[3] - d * .012], [(0, .048, .052), (.10, .070, .072), (.26, .074, .074), (.42, .074, .074), (.50, .072, .080, .008), (.56, .086, .084, .006), (.74, .088, .086, 0), (.90, .080, .080), (1, .062, .062)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=20, net=.7, dur=.022); plis3d(m, [(-60, .46, 40, .53, .012, .020), (110, .44, 200, .53, .012, .020), (-30, .62, 60, .57, .011, .018), (150, .60, 230, .66, .011, .018), (-50, .82, 30, .88, .010, .018), (120, .88, 210, .82, .010, .018), (20, .22, 80, .32, .009, .018)]); M += [m, reflet(m)]
    m = tuyau('poignet_G', [w - d * .056, w + d * .010], [(0, .062, .062), (.12, .073, .073), (.90, .070, .070), (1, .052, .052)], lambda c: (c.fond(CLAIR), c.ligne([(-180, .12), (180, .12)], 4.4), c.trait([(-40, .4), (-10, .62), (20, .5)], 3.4)), 'avant_G', n=16, anneaux=4, net=1); M += [m, reflet(m)]
    M += mains_dessin(s, CLAIR, larg=1.25, gros=1.30, courbe=.40, ecart=1.7, pointe=.72)
    # ── pantalon ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pp(S):
        def f(c):
            c.fond(PANT)
            if S == 'G': c.trait([(-70, .06), (-30, .13), (20, .10)], 6); c.trait([(-46, .20), (-14, .245), (14, .23)], 5); c.trait([(-50, .52), (-10, .46), (30, .50)], 6, lisse=False); c.trait([(-8, .56), (24, .60)], 5); c.trait([(-64, .92), (-40, .74), (-6, .66), (18, .70), (24, .84)], 7, plein=(.1, 1, 1, .8, .1), lisse=False); c.trait([(-24, .93), (-14, .80)], 5.4); c.trait([(38, .74), (46, .92)], 5)
            else: c.trait([(-60, .05), (-24, .12), (24, .13)], 6); c.trait([(66, .40), (20, .435), (-20, .42)], 6.5, lisse=False); c.trait([(-34, .47), (0, .52), (10, .60)], 6, lisse=False); c.trait([(40, .55), (18, .66)], 5); c.trait([(56, .90), (30, .78), (-6, .72), (-34, .80), (-40, .92)], 7, plein=(.1, 1, 1, .8, .1), lisse=False); c.trait([(-4, .82), (8, .94)], 5.4)
            c.trait([(150, .16), (178, .22)], 5); c.trait([(-178, .22), (-140, .12)], 5); c.trait([(130, .50), (172, .45), (180, .47)], 6); c.trait([(-180, .47), (-140, .54)], 5); c.trait([(128, .88), (150, .78), (170, .80)], 6, lisse=False); c.trait([(-168, .84), (-150, .91), (-120, .82)], 5)
            z = [(0, 0), (.07, 6), (.46, -1), (.50, -10), (.56, 5), (.86, -5), (.92, 9), (1, 2)]; g = [(52 + o, t) for t, o in z]; c.forme([(a - 11, t) for a, t in g] + [(a + 11, t) for a, t in g[::-1]], CLAIR); c.ligne([(a - 11, t) for a, t in g], 5.5); c.ligne([(a + 11, t) for a, t in g], 5.5); c.ligne([(a + 30, t) for a, t in g], 4)
        return f
    PL = dict(G=[(-60, .50, 40, .47, .016, .030), (-40, .22, 30, .26, .010, .026), (-70, .86, 0, .67, .020, .034), (0, .67, 40, .86, .016, .030), (130, .52, 200, .46, .014, .028), (120, .86, 200, .74, .016, .032), (80, .58, 120, .66, .012, .026)], D=[(60, .40, -40, .43, .018, .030), (-40, .47, 10, .58, .014, .028), (56, .88, 0, .72, .020, .034), (0, .72, -50, .88, .016, .030), (130, .50, 210, .54, .014, .028), (130, .82, 210, .78, .016, .032), (85, .62, 120, .56, .012, .026)])
    CL = dict(G=[(0, .086, .108), (.12, .112, .120), (.30, .116, .120, .002), (.44, .108, .114, .000, .010), (.49, .124, .130, .006, .016), (.60, .124, .122, .006, .002), (.78, .138, .136, .008, .004), (.90, .134, .138, .004, .006), (.965, .094, .100), (1, .070, .074)], D=[(0, .086, .108), (.12, .114, .120), (.28, .126, .122, .010, .004), (.42, .134, .134, .018, .022), (.48, .128, .134, .016, .016), (.60, .116, .120, .002, .000), (.76, .134, .134, .002, .002), (.90, .138, .138, .006, .004), (.965, .094, .100), (1, .070, .074)])
    for S in 'GD':
        m = tuyau('jambe_' + S, [h + [-.006, .062, 0], h + [.010, -.10, .004], k + [.040, .004, .014], an + [.030, .172, -.004]], CL[S], pp(S), ['bassin', 'cuisse_G', 'jambe_G'], n=26, anneaux=24, sq=2.7, net=1., dur=.03, lisse_chemin=.5, feuille='jambe' + S); plis3d(m, PL[S]); m.v[:, 0] = np.maximum(m.v[:, 0], .006); m.n = norm_l(m.v, m.f); M.append(m if S == 'G' else reflet(m, 'jambeD'))
    M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .062, 0)], [(0, .142, .102), (.45, .150, .108), (.8, .120, .088), (1, .05, .045)], lambda c: (c.fond(PANT), c.trait([(-46, .42), (-30, .54), (-14, .60)], 5), c.trait([(56, .44), (30, .56), (12, .60)], 4.6), c.forme([(22, .16), (56, .16), (56, .40), (22, .38)], PANT, trait=3.4)), 'bassin', n=24, anneaux=6, sq=2.4, net=.6))
    m = tuyau('cheville_G', [an + [.030, .190, -.002], an + [.022, .070, -.002]], [(0, .064, .068), (.2, .072, .076), (.8, .070, .074), (1, .060, .064)], lambda c: (c.fond('#837d8c'), c.cotes(0, 1, 18, 4.4, pente=5)), 'jambe_G', n=18, anneaux=5, net=1); M += [m, reflet(m)]
    # ── baskets : longues, semelle blanche sculptée, tournées vers l'extérieur ──
    F = Pied(s, .440, .116, .022, 15, .27); SO, BA = '#ece6ee', '#332b40'; PQ = 2.35
    def ps(c):
        c.fond(SO); A = lambda z, g: F.a(z, g, PQ)
        for g in (1, -1): a = lambda z: A(z, g); c.forme([(a(.36), .68), (a(.24), .40), (a(.14), .26), (a(.08), .32), (a(.09), .62), (a(.16), .72)], BA, True, trait=6)  # goutte du talon
        # coque ovale du bout, puis le trait en vague qui remonte sur le côté
        ov = [(A(.80, 1) * 1. * math.sin(q), .60 - .27 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 26)]; c.forme(ov, SO, trait=9)
        for g in (1, -1): c.trait([(A(.80, g), .60), (A(.66, g), .72), (A(.50, g), .80), (A(.40, g), .82)], 8, ENCRE, (1, .8, .1))
        c.forme([(-185, .93), (185, .93), (185, 1.1), (-185, 1.1)], ENCRE)
    SM = F.semelle([0, .12, .32, .50, .70, .88, 1], [.80, .84, .80, .84, 1.0, 1.0, .95], [(0, .122), (.12, .130), (.24, .104), (.40, .064), (.54, .062), (.70, .088), (.86, .116), (1, .108)], [(0, .014), (.1, 0), (.8, 0), (1, .012)], [(0, .92), (.12, 1.), (.55, 1.04), (.90, 1.), (1, .93)], ps, lambda c: (c.fond(ENCRE), [c.ligne([(.1, .1 + i * .1), (.9, .1 + i * .1)], 6, '#6c6674') for i in range(9)]), n=32, p=PQ, bombe=.24)
    ZL = [.355, .425, .495, .565, .635]
    def pd(c):
        c.fond(BA)
        for g in (0, 1):
            y = lambda q: 1 - q if g else q; c.trait([(.62, y(.10)), (.40, y(.17)), (.24, y(.15))], 4.4, '#5d5270'); c.trait([(.28, y(.05)), (.36, y(.14)), (.38, y(.26))], 4.); c.trait([(.94, y(.18)), (.84, y(.22)), (.77, y(.34))], 4)
            for zz in ZL: q0 = [(zz - .02) / .93, y(.285)]; c.forme([(q0[0] + .036 * math.cos(q), q0[1] + .056 * math.sin(q)) for q in np.linspace(0, 6.28, 19)], '#f0a158', trait=3); c.forme([(q0[0] + .017 * math.cos(q), q0[1] + .026 * math.sin(q)) for q in np.linspace(0, 6.28, 13)], ENCRE)
    SM.append(F.dessus([.05, .10, .18, .30, .40, .50, .62, .74, .86, .95], [.34, .56, .72, .76, .76, .78, .84, .86, .76, .46], [.055, .085, .112, .134, .130, .108, .076, .050, .034, .012], [(0, .124), (.12, .124), (.24, .100), (.42, .056), (.56, .056), (.72, .080), (.95, .104)], pd, n=18))
    SM += F.lacets(ZL, [.50, .50, .50, .50, .48], '#f3eef5', .0100, plume=.9)
    SM.append(F.col(.206, .120, (.066, .080), (.080, .098), lambda c: (c.fond(BA), c.bande(-.1, .22, '#4a4058'), c.ligne([(-180, .22), (180, .22)], 4)), .004))
    lg = [(-.050, -.05), (.050, -.05), (.072, .030), (.064, .054), (-.064, .054), (-.072, .030)]; SM.append(F.pose(extrude('langue', lg, .026, .008, ((0, .232, .425 * F.L), (1, 0, 0), (0, 1, .10)), lambda c: (c.fond(SO), c.forme([(.20, -.1), (.80, -.1), (.76, .44), (.66, .56), (.34, .56), (.24, .44)], BA, False, trait=6)), 'pied_G')))
    SM.append(F.pose(lame('tirant', [(0, .150, .03 * F.L), (0, .190, .0), (0, .222, -.03 * F.L), (0, .232, -.055 * F.L)], [.020, .020, .020, .017], .5, (0, .3, -1), BA, 'pied_G', n=6, c=6)))
    M += SM + [reflet(m) for m in SM]
    if not autre:
        # ── visage : relevé sur le dessin ──
        U = vers_visage(s, TT, lambda P: D([(170 + x / 2, 480 + y / 2) for x, y in P])); IR, PU = '#332b3f', '#17111f'
        G = oeil_trace(U, [(598, 530), (645, 486), (700, 448), (770, 414), (840, 398), (960, 394), (1070, 402), (1135, 450)], [(598, 538), (660, 580), (745, 622), (850, 648), (935, 618), (1015, 568), (1080, 505), (1135, 450)], .036, .024, (725, 490), [dict(p=[(664, 330), (826, 330), (822, 440), (800, 505), (764, 568), (724, 592), (690, 576), (664, 520), (654, 450)], col=IR), dict(p=[(706, 430), (744, 426), (762, 462), (738, 514), (710, 530), (692, 490)], col=PU)],
            dans=[dict(p=[(838, 340), (862, 424), (912, 478), (1000, 504), (1100, 492), (1170, 440), (1100, 330)], col='#40364e', h=1), dict(p=[(842, 390), (864, 426), (914, 480), (1002, 506), (1104, 494)], l=.022, pr=[.6, 1, 1, .8], h=1)], ph=(.35, .8, 1, 1.25, 1.2, .7), pb=(.5, .9, 1.1, .8, .3), pend=1)
        d_ = oeil_trace(U, [(108, 352), (150, 325), (235, 316), (310, 328), (372, 402), (425, 524)], [(108, 352), (118, 430), (150, 508), (210, 566), (262, 574), (345, 558), (425, 528)], .036, .024, (235, 450), [dict(p=[(176, 290), (302, 290), (303, 385), (275, 465), (243, 530), (225, 537), (205, 512), (182, 440)], col=IR)], ph=(.6, 1.2, 1.3, .9, .3), pb=(.3, .7, 1, 1, .4), pend=1)
        V_ = dict(trait=ENCRE, peau=CLAIR, oeil=dict(x=.225, y=.640, l=.192, h=.165, blanc='#efeaf0', trace=G), oeilD=dict(trace=d_), base=dict(c=1.05, w=1.), bouche=dict(x=.02, y=.868, l=.105, t=.0145, trace=U(fin([(486, 762), (530, 790), (590, 800), (655, 788), (715, 752), (756, 708)], 18)), pr=[.4, .9, 1, 1, .8]))
    po = dict(repos=poses(s)); echelle(s, M, .91, po)
    return s, M, dict(nom='Shoda' if autre else 'Simon', visage=V_, chaines=list(ch.values()), poses=po, souples={c[0]: dict(raide=300, amorti=11, max=.22, poids=.02) if 'aile' in c[0] or '_p_' in c[0] or 'balai' in c[0] or 'epi' in c[0] else dict(raide=170, amorti=9, max=.40, poids=.25) for c in ch.values()}, encre=ENCRE)

def poses(s):
    """La pose du dessin : appuyé, bassin déhanché, une jambe croisée devant l'autre, les deux mains dans les poches, tête penchée."""
    y = s.hy; return pose_monde(s, dict(bassin=(-3, 10, -5), colonne=(-1, 8, 1), torse=(3, 6, 5), cou=(4, 2, 7), tete=(4, 4, 9), pied_D=(0, -26, 0), pied_G=(0, 24, 0)),
        dict(cuisse_D=((-.30, -1, .42), (-.35, .3, 1)), jambe_D=((.22, -1, -.16), (-.35, 0, 1)), cuisse_G=((-.02, -1, -.06), (.3, 0, 1)), jambe_G=((-.10, -1, -.20), (.35, 0, 1))),
        dict(G=dict(p=(.150, y + .185, .012), coude=(1, -.1, -.35), main=(-1, -.45, .0), devant=(-.5, .2, 1), dmain=(-.5, 1, 0)), D=dict(p=(-.150, y + .185, .006), coude=(-1, -.1, -.45), main=(1, -.45, .0), devant=(.5, .2, 1), dmain=(.5, 1, 0))))

if __name__ == '__main__': sortie(fabrique, 'simon')
