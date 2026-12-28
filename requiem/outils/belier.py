"""Le Bélier Noir (4 m) : surveillant de nuit, tout noir ; cornes enroulées, casquette sur un œil, l'autre éblouit ; dix tentacules, trousseau de clés."""
from grands import *
from alice_vraie import dard, tentacule_peint
N0, N1, N2, PLI, LIS, OR, OR2, FEU, CLAIR = '#0d0a14', '#171124', '#221934', '#4d3f78', '#7d68b8', '#ffcf3a', '#b57e12', '#ffe14a', '#fff6c0'
def pch(c):
    c.fond(N1); c.forme([(30, .08), (56, .16), (62, .45), (48, .70), (42, .40)], N2, True); c.trait([(66, .02), (72, .35), (84, .80)], 8, PLI, (.1, 1, .6, .05)); c.trait([(114, .10), (106, .45), (94, .92)], 6.5, PLI, (.05, 1, .5, .05)); c.trait([(268, .1), (270, .85)], 6.5, PLI, (.05, 1, .05))
def etoile(R, r=.45, n=5): return [(math.sin(math.pi * k / n) * R * (1 if k % 2 == 0 else r), math.cos(math.pi * k / n) * R * (1 if k % 2 == 0 else r)) for k in range(2 * n)]
def fabrique():
    s = rig(H=2.36, tete=.40, epaule=.205, hanche=.095, jambe=.50, bras=.44, avant=.44, main=.145, pied=.20, cou=.17); M = []; S = Souples(s); ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .200, .014); R = V3(.172, .216, .178); tp = crane(Hc, R)
    # ── tête : ovale noir, menton en avant, barbiche ──
    t = boule('tete', Hc, R, N0, 'tete', n=30, m=19, lueur=1., deforme=lambda d: np.stack([1 - .26 * np.maximum(-d[:, 1], 0) ** 1.5, 1 + .10 * np.maximum(-d[:, 1], 0), 1 + .13 * np.maximum(d[:, 2], 0) * np.maximum(-d[:, 1], 0)], 1), plume=1.4); t.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(t)
    M.append(tuyau('cou', [(0, ny + .08, -.02), (0, sy - .06, -.014)], [(0, .068, .066), (.5, .070, .070), (1, .092, .080)], N0, ['tete', 'cou', 'torse'], n=12, anneaux=6, plume=1.5))
    b0 = V3(0, ny - .026, .140); l = S.chaine('barbe', 'tete', [b0, b0 + [.01, -.11, .035], b0 + [-.02, -.22, .030], b0 + [.02, -.33, .075]], 3, 60, 6, .4, .6); M.append(meche('barbe', [b0 + [0, .040, -.02], b0 + [.01, -.09, .030], b0 + [-.02, -.21, .030], b0 + [.03, -.35, .085]], [.024, .038, .028, 0], .5, (0, .2, 1), pch, ['tete', *l], (.24, .40), n=12, feuille='frange', dens=1.6, plume=1.5, c=7))
    # ── cornes : une spirale énorme, annelée ──
    n = 44; A_ = np.linspace(0, 1, n); an = math.radians(148) - A_ * 2 * math.pi * 1.52; ra = .305 * (1 - .74 * A_ ** .9); yaw = math.radians(34); U = V3(math.cos(yaw), 0, -math.sin(yaw)); W_ = V3(math.sin(yaw), 0, math.cos(yaw)); cc = V3(.435, ny + .215, -.060)
    P = cc + U * (np.cos(an) * ra)[:, None] + V3(0, 1, 0) * (np.sin(an) * ra * .96)[:, None] + W_ * (A_ ** 1.3 * .235)[:, None]; P[0] = V3(.095, ny + .330, -.030)
    # épaisseur nervurée : un anneau en creux sur deux
    ep = .104 * (1 - A_) ** .62 + .004; cl = [(float(a), float(e * (1.07 if i % 2 else .93)), float(e * (1.07 if i % 2 else .93) * .92)) for i, (a, e) in enumerate(zip(A_, ep))]; cl[0] = (0, .050, .046); cl[-1] = (1, .002, .002)
    def pco(c):
        c.fond(N2); c.forme([(40, -.02), (128, -.02), (118, .9), (90, 1.02), (62, .9)], '#33284f', True)
        for i in range(21): q = (i * 2 + 1) / (n - 1); c.ligne([(-180, q), (180, q)], 7 * (1 - q * .6), N0); c.trait([(30, q + .010), (86, q + .013), (140, q + .010)], 6 * (1 - q * .6), LIS, (.05, 1, .05))
        c.degrade(.82, 1., OR, 0, .9)
    M += deux(tuyau('corne_G', P, cl, pco, 'tete', n=9, anneaux=n, devant=W_, feuille='corne', plume=1.7, brille=.12, lueur=.08))
    M += deux(lame('oreille_G', [tp(84, 6, .92), tp(92, 0, 1.55), tp(100, -14, 2.35), tp(104, -26, 2.95)], [.020, .052, .038, 0], .36, (.2, .5, 1), lambda c: (c.fond(N1), c.trait([(90, .1), (90, .85)], 12, PLI, (.2, 1, .1))), 'tete', n=9, c=6, dos=.8, feuille='oreille', plume=1.4))
    # ── casquette de surveillant, penchée sur l'œil droit ──
    X, Y = nz(V3(1, .17, .04)), None; Y = nz(np.cross(V3(0, -.22, 1), X)); Z = np.cross(X, Y); co = Hc + V3(-.010, .146, -.004); T_ = [0, .22, .42, .52, .70, .74, 1.]
    def calot(A, T): q = np.radians(A); f = .5 + .5 * np.cos(q); r = np.interp(T, T_, [0, .140, .236, .242, .182, .180, .182]) * (1 + .03 * np.cos(2 * q)); y = np.interp(T, T_, [.205, .200, .178, .150, .068, .064, -.004]) + .075 * f ** 1.5 * np.interp(T, T_, [.6, .9, 1.1, 1., .08, 0, 0]); return co + X * (np.sin(q) * r)[..., None] + Z * (np.cos(q) * r)[..., None] + Y * y[..., None]
    def pca(c):
        c.fond(N1); c.bande(.72, 1.01, N2); c.ligne([(-180, .725), (180, .725)], 9, OR); c.ligne([(-180, .985), (180, .985)], 7, OR2); c.ligne([(-180, .50), (180, .50)], 6, LIS)
        for q in range(-150, 181, 45): c.trait([(q, .54), (q + 5, .62), (q + 2, .70)], 5, PLI, (.05, 1, .05))
    M += nappe('casquette', calot, -180, 180, 34, 11, 0, pca, 'tete', ferme=True, plume=1.6, brille=.15)
    def vis(A, T): q = np.radians(A); f = np.cos(np.radians(A * 90 / 84.)); r = .178 + .135 * T * np.maximum(f, 0) ** .55; y = .012 - (.060 * T ** 1.3) * np.maximum(f, 0) ** .6; return co + X * (np.sin(q) * r)[..., None] + Z * (np.cos(q) * r)[..., None] + Y * y[..., None]
    M += nappe('visiere', vis, -84, 84, 18, 3, .012, lambda c: (c.fond(N0), c.ligne([(-80, .90), (80, .90)], 8, OR), c.trait([(-46, .30), (-20, .42), (10, .40)], 9, LIS, (.05, 1, .05))), 'tete', N0, plume=1.6, brille=.30)
    be = co + Z * .226 + Y * .158; M.append(extrude('insigne', etoile(.084), .034, .010, (be, X, nz(Y + Z * .32)), lambda c: (c.fond(OR), c.forme([(.5, .20), (.58, .44), (.5, .56), (.42, .44)], CLAIR)), 'tete', brille=1., lueur=.35, plume=1.4))
    # ── chevelure qui flotte ──
    def longue(nom, P, w, ep=.32, dehors=(0, .3, 1), n=14, os=4, raide=28, poids=-.18): l = S.chaine(nom, 'tete', P[1:], os, raide, 4, .6, poids); M.append(meche(nom, P, w, ep, dehors, pch, ['tete', *l], (.30, 1.15), n=n, feuille='longs', dens=.9, c=7, plume=1.7, dur=.06))
    H_ = ((180, 52, [(.02, ny + .34, -.42), (-.07, ny + .20, -.78), (.07, ny + .24, -1.12), (.0, ny + .50, -1.44)], .140, (0, 1, -.2)), (158, 22, [(.20, ny + .14, -.40), (.44, ny + .02, -.70), (.54, ny + .20, -1.00), (.80, ny + .48, -1.10)], .150, (.3, 1, -.2)), (-158, 22, [(-.20, ny + .12, -.40), (-.46, ny - .02, -.68), (-.60, ny + .10, -.98), (-.90, ny + .34, -1.06)], .150, (-.3, 1, -.2)), (180, -8, [(.0, ny - .12, -.36), (.07, ny - .42, -.52), (-.06, ny - .72, -.66), (.10, ny - 1.02, -.86)], .150, (0, .3, -1)), (146, -14, [(.20, ny - .12, -.30), (.30, ny - .42, -.42), (.24, ny - .68, -.50), (.40, ny - .92, -.62)], .125, (.5, .2, -1)), (-146, -14, [(-.20, ny - .12, -.30), (-.30, ny - .44, -.42), (-.26, ny - .72, -.50), (-.46, ny - .98, -.60)], .125, (-.5, .2, -1)))
    for i, (az, el, pts, w, de) in enumerate(H_): longue(f'ch{i}_', [tp(az, el, .85), *pts], [w * .75, w * 1.15, w * 1.05, w * .70, 0], dehors=de, n=13)
    M.append(boule('nuque', Hc + [0, .0, -.030], R * [1.08, 1.02, 1.05], pch, 'tete', n=18, m=11, deforme=lambda d: 1 - .24 * ss(-.05, .25, d[:, 2]), plume=1.5))
    # ── buste : manteau croisé, col haut, insigne ──
    def pb(c):
        c.fond(N1); c.forme([(-30, -.02), (30, -.02), (6, .24), (-4, .24)], N0); c.forme([(-7, .0), (7, .0), (10, .10), (0, .23), (-9, .10)], OR2, trait=5)
        for g in (1, -1): c.forme([(g * 14, -.02), (g * 52, .02), (g * 60, .16), (g * 40, .17), (g * 4, .34)], N2, trait=0); c.ligne([(g * 52, .02), (g * 60, .16), (g * 40, .17), (g * 4, .34)], 6, LIS); c.trait([(g * 84, .20), (g * 74, .40), (g * 60, .54)], 7, PLI, (.1, 1, .1)); c.trait([(g * 126, .10), (g * 136, .4), (g * 122, .8)], 7, PLI, (.1, 1, .1))
        c.ligne([(-4, .33), (-14, .6), (-14, 1.)], 7, LIS)
    M.append(tuyau('buste', [(0, sy + .024, -.014), (0, sy - .16, .010), (0, sy - .40, .004), (0, hy + .06, .0)], [(0, .080, .070), (.06, .175, .100), (.14, .234, .130), (.32, .214, .150), (.55, .154, .118), (.78, .132, .106), (1, .150, .118)], pb, ['bassin', 'colonne', 'torse'], n=22, anneaux=13, sq=2.3, net=.12, dur=.07, plume=1.7))
    # boutons d'or posés sur le tissu : deux rangs
    bu = M[-1]
    def surf(x, y): v = bu.v[(np.abs(bu.v[:, 1] - y) < .06) & (bu.v[:, 2] > 0)]; return float(np.interp(x, *(lambda o: (v[o, 0], v[o, 2]))(np.argsort(v[:, 0])))) if len(v) > 2 else .12
    for y in (sy - .235, sy - .335, sy - .435):
        for x in (-.075, .060): M.append(boule('bouton', V3(x, y, surf(x, y) + .004), V3(.020, .020, .010), OR, ['torse' if y > sy - .30 else 'colonne'], n=8, m=5, brille=1., plume=1.))
    z_ = V3(.112, sy - .150, surf(.112, sy - .150) + .012); M.append(extrude('badge', [(-.046, .040), (.046, .040), (.046, -.012), (0, -.058), (-.046, -.012)], .018, .006, (z_, nz(V3(1, 0, -.35)), (0, 1, .06)), lambda c: (c.fond(OR), c.forme([(.16, .12), (.84, .12), (.84, .52), (.5, .84), (.16, .52)], N0), c.forme([(.5, .18), (.60, .40), (.78, .42), (.63, .54), (.5, .74), (.37, .54), (.22, .42), (.40, .40)], FEU)), 'torse', brille=1., lueur=.3, plume=1.2))
    def col(A, T): q = np.radians(A); d_ = np.minimum(A, 360 - A); h = .10 + .10 * np.sin(q * .5) + .07 * np.exp(-((d_ - 66) / 14) ** 2); r = .096 + .125 * (1 - T) ** 1.2; return np.stack([np.sin(q) * r * 1.16, sy - .024 + h * (1 - T), np.cos(q) * r * .95 - .012], -1)
    M += nappe('col', col, 50, 310, 26, 4, .014, lambda c: (c.fond(N1), c.ligne([(52, .09), (308, .09)], 8, OR), *[c.trait([(q, .25), (q + 3, .9)], 6, PLI) for q in (90, 130, 230, 270)]), ['cou', 'torse'], '#3a2c62', dur=.03, plume=1.6)
    # ── manches, épaulettes, brassard ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; ex = nz(np.cross((0, 0, 1), d)); ez = V3(0, 0, 1)
    def pma(c):
        c.fond(N1)
        for q in (([(60, .05), (72, .20), (58, .38)]), ([(-100, .08), (-112, .24), (-98, .40)]), ([(110, .44), (84, .47), (58, .45)]), ([(120, .50), (90, .54), (62, .52)]), ([(70, .60), (84, .74), (74, .90)])): c.trait(q, 8, PLI, (.1, 1, .1))
    M += deux(tuyau('manche_G', [a - d * .03, b, w - d * .02], [(0, .084, .092), (.12, .092, .096), (.42, .064, .066), (.50, .070, .074), (.62, .062, .064), (.92, .066, .068), (1, .072, .074)], pma, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=13, anneaux=13, net=.1, dur=.05, plume=1.7))
    def man(A, T): q = np.radians(A); r = .078 + .034 * T; o = w - d * .15; return o + d * (T * .17)[..., None] + ex * (np.sin(q) * r)[..., None] + ez * (np.cos(q) * r)[..., None]
    for m in nappe('revers_G', man, -180, 180, 16, 2, .012, lambda c: (c.fond(N2), c.ligne([(-180, .12), (180, .12)], 7, OR), c.ligne([(-180, .86), (180, .86)], 7, OR)), 'avant_G', '#3a2c62', ferme=True, plume=1.6): M += deux(m)
    ep_ = a + V3(.012, .098, -.004); M += deux(extrude('epaulette_G', [(-.085, .058), (.070, .066), (.100, 0), (.070, -.066), (-.085, -.058)], .030, .010, (ep_, nz(V3(1, -.32, 0)), (0, 0, 1)), lambda c: (c.fond(OR), c.forme([(.10, .14), (.72, .14), (.86, .5), (.72, .86), (.10, .86)], N2), c.forme([(.62, .3), (.76, .5), (.62, .7), (.30, .5)], OR)), ['torse', 'epaule_G'], brille=.8, plume=1.5))
    for j in range(5): o = ep_ + V3(.078 + .012 * (j in (1, 2, 3)), -.030, -.052 + j * .026); M += deux(tuyau('frange_G', [o, o + [.018, -.085, 0]], [(0, .012, .012), (1, .006, .006)], OR, ['epaule_G', 'bras_G'], n=5, anneaux=2, brille=.8, plume=1.))
    br = a + d * .215; M.append(tuyau('brassard', [br - d * .062, br + d * .062], [(0, .092, .096), (1, .084, .088)], lambda c: (c.fond(OR), c.ligne([(-180, .10), (180, .10)], 6, OR2), c.ligne([(-180, .90), (180, .90)], 6, OR2), c.forme([(90 + 26 * x / .05, .5 - y * 6.2) for x, y in etoile(.05)], N0)), ['bras_G'], n=14, anneaux=2, plume=1.6, lueur=.15))
    M += griffes(s, N0, OR, L=1.36, r=1.15, G=1.30, n=6, plume=1.6, lueur=.18, ouvre=1.2, brille=.8, anneaux=6)
    # ── long manteau fendu, qui claque au vent ──
    y0 = hy + .14
    def pan(A, T): q = np.radians(A); f = .5 - .5 * np.cos(q); dent = 1 - tri((A - 6) / 34.); y = y0 + (.16 + .02 * f - y0) * T + (.17 * (1 - dent)) * T ** 5; r = .150 + (.32 + .30 * f ** 1.5) * T ** 1.15 + .03 * (1 - tri(A / 30.) - .5) * T; return np.stack([np.sin(q) * r * 1.12, y, np.cos(q) * r * .92 - .10 * f * T], -1)
    J = []
    for i, (q, pere, g) in enumerate(((32, 'cuisse_G', '_G'), (80, 'cuisse_G', '_G'), (126, 'bassin', '_G'), (165, 'bassin', '_G'), (-165, 'bassin', '_D'), (-126, 'bassin', '_D'), (-80, 'cuisse_D', '_D'), (-32, 'cuisse_D', '_D'))): l = chaine_os(s, f'ma{i}', pere, [np.asarray(pan(np.array(q % 360.), np.array(t))) for t in (.16, .45, .72, .98)], 3, g); J += l; S.ajoute(l, 40, 5.5, .6, .8)
    def pma2(c):
        c.fond(N1); c.degrade(.55, 1., N0, 0, 1)
        for i in range(12): q = 34 + i * 26.5; c.trait([(q, .04), (q + (4 if i % 2 else -4), .45), (q, .90)], 10 if i % 2 else 7, PLI, (.1, 1, .6, .05))
        for g, q in ((1, 20), (-1, 340)): c.ligne([(q + g * 5, 0), (q + g * 5, .93)], 9, OR)
        c.ligne([(q, .945) for q in np.linspace(20, 340, 60)], 9, OR); c.trait([(180, .30), (180, .98)], 10, N0)
    M += nappe('manteau', pan, 20, 340, 48, 7, .016, pma2, ['bassin', 'colonne', *J], '#3a2c62', dur=.08, dens=.65, plume=1.8)
    M.append(tuyau('ceinture', [(0, y0 + .062, 0), (0, y0 - .030, 0)], [(0, .150, .120), (.2, .158, .128), (.8, .162, .132), (1, .156, .126)], lambda c: (c.fond(N0), c.ligne([(-180, .10), (180, .10)], 6, LIS), c.ligne([(-180, .90), (180, .90)], 6, LIS)), ['bassin', 'colonne'], n=22, anneaux=4, net=.4, plume=1.5))
    M.append(extrude('boucle', [(-.052, .044), (.052, .044), (.052, -.044), (-.052, -.044)], .022, .008, ((0, y0 + .014, .136), (1, 0, 0), (0, 1, 0)), lambda c: (c.fond(OR), c.forme([(.22, .24), (.78, .24), (.78, .76), (.22, .76)], N0), c.forme([(.44, .2), (.56, .2), (.56, .8), (.44, .8)], OR)), ['bassin'], brille=1., plume=1.3))
    # trousseau de clés
    k0 = V3(.150, y0 - .010, .120); l = S.chaine('cles', 'bassin', [k0, k0 + [.015, -.07, .025], k0 + [.02, -.28, .045]], 2, 30, 3, .8, 1.4); kc = k0 + [.015, -.075, .025]
    M.append(tuyau('anneau', [kc + V3(math.sin(q) * .055, math.cos(q) * .055, 0) for q in np.linspace(-math.pi, math.pi, 13)], [(0, .008, .008), (1, .008, .008)], OR, [l[0]], n=5, anneaux=13, lisse_chemin=1, bouts=(False, False), brille=1., plume=1.1))
    for j, q in enumerate((-22, 4, 28)):
        q = math.radians(q); u = V3(math.sin(q), -math.cos(q), .02 * (j - 1)); v = V3(math.cos(q), math.sin(q), 0); L_ = (.17, .21, .16)[j]; M.append(extrude('cle', [(-.024, .0), (.024, 0), (.024, -.044), (.009, -.052), (.009, -L_ + .05), (.036, -L_ + .05), (.036, -L_ + .022), (.009, -L_ + .022), (.009, -L_), (-.009, -L_), (-.009, -.052), (-.024, -.044)], .014, .004, (kc + u * .045 + [0, 0, .012 * (j - 1)], v, -u), lambda c: c.fond(OR), l[1], brille=1., plume=1.1))
    # ── jambes, sabots fendus ──
    h, k, an_ = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; m = tuyau('jambe_G', [h + [0, .03, 0], k + [0, 0, .014], an_ + [0, .02, -.004]], [(0, .092, .098), (.35, .074, .080), (.5, .060, .066), (.62, .060, .066), (.86, .044, .046), (1, .058, .060)], lambda c: (c.fond(N1), c.trait([(40, .1), (52, .3), (40, .46)], 8, PLI, (.1, 1, .1)), c.trait([(-60, .55), (-70, .7), (-60, .9)], 8, PLI, (.1, 1, .1))), ['cuisse_G', 'jambe_G'], n=11, anneaux=9, net=.1, dur=.05, plume=1.6); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += deux(m)
    o = V3(an_[0], 0, an_[2])
    for x in (-.034, .036): M += deux(tuyau('sabot_G', [o + [x * .7, .135, -.012], o + [x, .070, .030], o + [x * 1.25, .012, .135], ], [(0, .040, .048), (.45, .044, .058), (.80, .040, .034), (1, .012, .010)], lambda c: (c.fond(N0), c.bande(.40, .46, OR), c.trait([(20, .55), (30, .9)], 7, LIS, (.1, 1, .1))), ['jambe_G', 'pied_G', 'orteil_G'], n=8, anneaux=7, net=.1, devant=(0, 1, .2), brille=.8, plume=1.5, dur=.02))
    # ── dix tentacules : une araignée derrière lui ──
    pt = tentacule_peint(N1, '#e0a820', PLI, 11); dT = [spirale([(.06, sy + .0, -.10), (.24, sy + .10, -.42), (.50, sy + .44, -.62), (.62, sy + .86, -.54)], (.46, sy + 1.12, -.40), .17, -.1, .95), [(.07, sy - .08, -.10), (.46, sy + .02, -.46), (.96, sy + .36, -.52), (1.30, sy + .62, -.28), (1.46, sy + .46, .08), (1.44, sy + .16, .34)], spirale([(.07, sy - .20, -.10), (.50, sy - .30, -.46), (1.06, sy - .22, -.54), (1.42, sy + .04, -.38)], (1.40, sy + .30, -.24), .15, -.2, .95), [(.06, sy - .34, -.10), (.48, sy - .56, -.48), (1.00, sy - .76, -.50), (1.38, sy - .62, -.20), (1.50, sy - .56, .16), (1.34, sy - .68, .44)], [(.05, sy - .46, -.10), (.36, sy - .72, -.50), (.72, .56, -.66), (1.02, .16, -.50), (1.30, .07, -.20), (1.52, .09, .10)]]
    for i, (P0, r) in enumerate(zip(dT, (.92, .95, .86, .92, .95))):
        for g in (1, -1):
            f = 1 if g > 0 else (.86, 1.06, .92, 1.05, .94)[i]; dy = 0 if g > 0 else (.14, -.16, .15, -.10, 0)[i]; P = [np.array([g * x * f, y + dy * min(1, abs(x) / .8), z]) for x, y, z in P0]; l = S.chaine(f'te{i}{"GD"[g < 0]}', 'torse', P, 6, 36, 4., .45, .05); M.append(corde('tent', P, [.062 * r, .072 * r, .066 * r, .056 * r, .044 * r, .028 * r, .004 if i in (0, 2, 4) else .018], pt, ['torse', *l], n=8, anneaux=24, fin=1.6, devant=(0, .2, 1), feuille='tentacule', plume=1.8, brille=.10, dur=.05))
            if i in (1, 3): M.append(dard('dard', P[-1], P[-1] - P[-2], .34, .056, OR, l[-1], dehors=(g * .5, 1, .2), bord=OR2, lueur=.18, plume=1.7))
    ray = [dict(f='ligne', p=[(.585 + .16 * math.cos(q), .535 - .15 * math.sin(q)), (.585 + (.16 + e) * math.cos(q), .535 - (.15 + e) * math.sin(q))], col=OR, l=.012) for q, e in ((-.35, .10), (-.80, .075), (-1.25, .06), (-1.75, .06), (-2.3, .08), (-2.8, .07))]
    V_ = dict(trait=FEU, peau=N0, oeil=dict(x=.085, y=.535, l=.245, h=.235, t=.0170, blanc=FEU, iris='#fff3a0', pupille=N0, forme='fente', rx=.62, ry=.62, repos=.62, queue=-.12, iy=-.02, vers=.0, cils=0, lueur='#ffffff', ombre=0), oeilD=dict(non=1), base=dict(c=1.0, w=1.7, bas=.10, inc=.16, o=.0), bouche=dict(x=.0, y=.830, l=.120, t=.0160, crocs=1.2, fond=OR2, langue=OR, dents=CLAIR), marques=ray)
    agrandis(s, M, 4. / 2.36); return s, M, dict(nom='Bélier Noir', visage=V_, chaines=S.ch, souples=S.so, encre=PLI, contour='#e6c866', taille=4.)
if __name__ == '__main__': s, M, x = fabrique(); print(sum(len(m.f) for m in M), len(s.n), compte(M)[:24])
