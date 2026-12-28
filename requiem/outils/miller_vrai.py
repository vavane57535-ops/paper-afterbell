"""Miller, vraie forme : la mèche s'est levée. Trop d'yeux, une bouche qui a glissé sur la joue droite, des griffes et du feu bleu."""
from miller import *
from trait import _cub
CORPS, CORPS2, FEU, FEU2, FEU3 = '#10142e', '#0a0d20', '#143ad6', '#3288ff', '#c6ecff'
def fabrique():
    s = rig(H=1.95, tete=.375, epaule=.190, hanche=.088, jambe=.53, bras=.355, avant=.345, main=.128, pied=.22, cou=.10); M = []; S = Souples(s); ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .186, .012); R = V3(.182, .194, .176); tp = crane(Hc, R); PE = '#e9e6fb'
    def pte(c):
        c.fond(PE); G = [(-74, .30), (-62, .40), (-70, .47), (-58, .56), (-68, .64), (-56, .72), (-60, .80), (-40, .84), (-30, .93), (-8, .885), (8, .95), (26, .875), (40, .90), (50, .80), (64, .77), (58, .68), (70, .60), (62, .50), (74, .43), (64, .34), (72, .28), (50, .22), (0, .16), (-50, .22)]
        c.forme([(-185, -.02), (185, -.02), (185, 1.02), (-185, 1.02), (-185, .5), *[G[k % len(G)] for k in range(len(G) + 1)], (-185, .5)], CORPS); c.ligne([*G, G[0]], 7, FEU)
        for q in ([(-70, .47), (-46, .50)], [(70, .60), (44, .63), (30, .70)], [(-30, .93), (-24, .86)], [(58, .68), (46, .74), (50, .80)], [(8, .95), (6, .88)]): c.trait(q, 6, CORPS, (1, .7, .05))
    te = tete_miller(M, Hc, R, pte); te.taille = (1.1, .55); te.v[:, 1] = np.where(te.v[:, 1] < Hc[1], Hc[1] + (te.v[:, 1] - Hc[1]) * 1.04, te.v[:, 1])
    for g in (1, -1): M.append(lame('oreille', [tp(84 * g, -4, .92), tp(94 * g, 8, 1.32), tp(104 * g, 26, 2.10)], [.034, .042, 0], .30, (g * .5, 0, 1), PE, 'tete', n=8, c=6, dos=.5, plume=.9))
    # yeux en trop, bombés, sur le visage
    po = peint_oeil('#1f86ff', '#eef8ff', '#03071a', '#080c20', '#ffffff', 'fente', .27, None, .16); pr = peint_oeil('#1f86ff', '#eef8ff', '#03071a', '#080c20', '#ffffff', 'rond', .25, '#69c2ff', .10)
    for az, el, w, h, inc, p in ((7, 21, .036, .025, 82, po), (61, 17, .024, .017, 20, pr), (55, -15, .034, .024, -14, po), (35, -29, .022, .016, 8, pr), (68, -34, .020, .014, -40, pr), (30, -47, .017, .012, 10, po)):
        n = nz(tp(az, el) - Hc); M.append(oeil3d('oeil', tp(az, el, .985), n, w, h, p, 'tete', inc=inc, lueur=.55, plume=.75, feuille='oeil_' + ('f' if p is po else 'r'), n=12, bombe=.36))
    # ── cou, bandages défaits ──
    def pcou(c):
        c.fond(CORPS)
        for t in (.10, .52): c.forme([(-190, t + .04), (-60, t - .02), (60, t + .08), (190, t + .02), (190, t + .22), (60, t + .27), (-60, t + .17), (-190, t + .24)], BANDE, trait=3)
    M.append(tuyau('cou', [(0, ny + .06, -.002), (0, ny - .04, .0), (0, sy - .07, -.014)], [(0, .054, .052), (.5, .048, .048), (1, .076, .064)], pcou, ['tete', 'cou', 'torse'], n=16, anneaux=7))
    # ── crinière dressée comme un feu ──
    pc = peint_pic(CHEV, CHEV2, '#3f9bff', 1.); F_ = dict(feuille='pics')
    def L(nom, P, w, ep, att, n, dehors, c=7): m = lame(nom, P, w, ep, dehors, pc, att, n=n, c=c, plume=1.25, lueur=.10, **F_); m.taille = (.20, .40); M.append(m); return m
    def pique(nom, P, w, ep=.40, n=10, dehors=None, raide=90, oeil=None, k=3):
        l = S.chaine('ch_' + nom, 'tete', P[1:], min(k, len(P) - 2), raide, 6, .5, .8); m = L(nom, P, w, ep, ['tete', *l], n, dehors or ('c', Hc - [0, .03, .03])); m.dur = .035
        if oeil:
            u, e = oeil; C = spline(P, 41); i = int(u * 40); T = nz(C[min(40, i + 1)] - C[i - 1]); D = nz(np.asarray(dehors, float)); D = nz(D - T * (D @ T)); W = float(_cub(np.array([u]), np.linspace(0, 1, len(w)), np.array(w, float))[0]); os_ = l[0] if u < .55 else l[min(1, len(l) - 1)]; X = nz(np.cross(D, T)); M.append(oeil3d('oeil_ch', C[i] + D * W * ep * 1.02, D, e, e * .64, po if i % 2 else pr, os_, haut=X, lueur=.75, plume=.9, feuille='oeil_' + ('f' if i % 2 else 'r'), n=12, bombe=.40))
    ev = lambda th, r, z: Hc + R * V3(math.sin(math.radians(th)) * r, math.cos(math.radians(th)) * r, z)
    M.append(boule('calotte', Hc + [0, .012, -.012], R * [1.08, 1.10, 1.12], CHEV, 'tete', n=26, m=14, deforme=lambda d: 1 - .19 * ss(.0, .16, d[:, 2] - .30 - .40 * np.maximum(d[:, 1], 0) ** 1.4 + .35 * np.maximum(-d[:, 1], 0))))
    for i, (P, w, o) in enumerate((
        ([(2, .80, .66), (7, 1.30, .45), (-4, 2.2, .02), (9, 3.2, -.30), (4, 4.5, -.60)], .150, (.40, .058)),
        ([(-26, .82, .60), (-31, 1.30, .34), (-24, 2.0, -.10), (-29, 2.9, -.45), (-17, 3.7, -.80)], .138, (.36, .044)),
        ([(30, .82, .60), (37, 1.30, .34), (27, 2.05, -.10), (34, 3.0, -.50), (22, 4.1, -.80)], .138, (.44, .050)),
        ([(-56, .84, .45), (-61, 1.30, .16), (-50, 1.95, -.30), (-54, 2.7, -.70), (-39, 3.35, -1.1)], .130, (.42, .046)),
        ([(60, .84, .45), (67, 1.30, .16), (55, 2.0, -.30), (60, 2.85, -.70), (45, 3.75, -1.1)], .130, (.38, .042)),
        ([(-84, .86, .25), (-93, 1.28, -.05), (-82, 1.95, -.55), (-83, 2.65, -1.0), (-64, 3.15, -1.4)], .118, (.44, .038)),
        ([(84, .86, .25), (95, 1.28, -.05), (86, 1.95, -.55), (87, 2.75, -1.0), (69, 3.4, -1.4)], .118, (.40, .040)))):
        th = math.radians(P[2][0]); pique(f'ev{i}', [ev(*q) for q in P], [w * .62, w, w * .74, w * .40, 0], .36, 11, (math.sin(th) * .55, math.cos(th) * .55, 1.), oeil=o)
    for i, (az, x, z, y, w, e) in enumerate(((180, .0, -.30, .80, .125, .02), (156, .14, -.27, .98, .110, .12), (-156, -.14, -.27, .90, .110, -.12), (128, .24, -.18, 1.14, .095, .14), (-128, -.24, -.18, 1.08, .095, -.14))):
        t = math.radians(az); pique(f'do{i}', [tp(az, 40, .98), tp(az, 6, 1.20), (x, ny - .10, z), (x * 1.15 + e * .3, (ny + y) / 2, z - .06), (x * 1.2 + e, y, z - .02)], [w * .6, w, w * .95, w * .7, 0], .34, 11, (math.sin(t) * .9, .1, math.cos(t)), raide=60, k=3)
    pique('lg', [tp(78, 34, 1.04), tp(86, -4, 1.20), tp(80, -44, 1.55), tp(62, -62, 2.50), tp(66, -66, 3.40)], [.036, .054, .050, .034, 0], .42, 12, ('c', Hc - [0, .03, .03])); pique('ld', [tp(-80, 34, 1.04), tp(-88, -4, 1.20), tp(-82, -44, 1.60), tp(-64, -64, 2.70), tp(-70, -68, 3.80)], [.036, .054, .050, .034, 0], .42, 12, ('c', Hc - [0, .03, .03]))
    # la grande mèche n'est plus qu'une mâchoire d'yeux ; elle s'arrête au-dessus de la bouche
    for nom, P, w, o in (('ba0', [tp(30, 70, 1.04), tp(2, 52, 1.22), tp(-20, 26, 1.28), tp(-30, 2, 1.30), tp(-22, -13, 1.34)], [.045, .084, .088, .056, 0], (.60, .046)), ('ba1', [tp(16, 76, 1.05), tp(-38, 52, 1.23), tp(-54, 22, 1.30), tp(-62, -4, 1.36), tp(-76, -20, 1.62)], [.045, .080, .080, .054, 0], (.56, .038)), ('fr0', [tp(24, 74, 1.05), tp(22, 50, 1.22), tp(18, 34, 1.25), tp(22, 19, 1.20)], [.036, .058, .040, 0], None), ('fr1', [tp(34, 74, 1.05), tp(48, 48, 1.21), tp(56, 30, 1.24), tp(46, 14, 1.18)], [.040, .062, .042, 0], None), ('fr2', [tp(48, 70, 1.03), tp(72, 44, 1.19), tp(78, 16, 1.25), tp(74, -10, 1.36)], [.036, .056, .040, 0], None)):
        L(nom, P, w, .30, 'tete', 11, ('c', Hc - [0, .03, .03]))
        if o: u, e = o; C = spline(P, 41); i = int(u * 40); T = nz(C[i + 1] - C[i - 1]); D = nz(C[i] - Hc + [0, .03, .03]); D = nz(D - T * (D @ T)); W = float(_cub(np.array([u]), np.linspace(0, 1, len(w)), np.array(w, float))[0]); M.append(oeil3d('oeil_ch', C[i] + D * W * .30, D, e, e * .66, pr if nom == 'ba0' else po, 'tete', haut=(0, 1, 0), lueur=.75, plume=.9, feuille='oeil_' + ('r' if nom == 'ba0' else 'f'), n=14, bombe=.40))
    for az, el, r_, e in ((-46, 40, 1.33, .026), (-2, 47, 1.33, .024), (-50, 4, 1.40, .022)): M.append(oeil3d('oeil_ch', tp(az, el, r_), tp(az, el) - Hc, e, e * .66, po, 'tete', lueur=.75, plume=.8, feuille='oeil_f', n=10, bombe=.36, inc=az))
    # ── torse d'encre fissuré de bleu, gilet éclaté ──
    def pt(c):
        c.fond(CORPS)
        for g in (1, -1):
            c.trait([(g * 6, .44), (g * 26, .47), (g * 44, .42)], 5, '#2c3b7c'); c.trait([(g * 6, .52), (g * 24, .56), (g * 40, .52)], 5, '#2c3b7c'); c.trait([(g * 5, .60), (g * 20, .65), (g * 34, .62)], 5, '#2c3b7c'); c.trait([(g * 60, .20), (g * 76, .45), (g * 62, .80)], 5, '#2c3b7c')
        F0 = [(0, .16), (10, .24), (-6, .30), (14, .38), (0, .46), (9, .54), (-3, .62), (4, .74)]; c.ligne(F0, 15, FEU); c.ligne(F0, 6, '#a8e0ff')
        for q in ([(10, .24), (30, .20), (44, .26), (62, .22)], [(-6, .30), (-28, .27), (-40, .33), (-60, .30)], [(14, .38), (34, .42), (50, .38)], [(0, .46), (-22, .50), (-36, .46)]): c.ligne(q, 10, FEU); c.ligne(q, 3.6, '#a8e0ff')
    M.append(tuyau('torse', [(0, sy + .008, -.014), (0, sy - .22, .006), (0, hy + .02, -.004)], [(0, .068, .058), (.07, .150, .094), (.18, .186, .122), (.36, .168, .122), (.58, .120, .094), (.76, .108, .086), (1, .130, .100)], pt, ['bassin', 'colonne', 'torse'], n=20, anneaux=12, sq=2.2, net=.2, lueur=.30, dur=.06, plume=1.3))
    def pgi(c): c.fond(GILET); c.degrade(.55, 1., NUIT2, 0, .9); [c.forme([(-200, t), (200, t), (200, t + .055), (-200, t + .055)], SANGLE, trait=3) for t in (.34, .48, .62)]; c.ligne([(-180, .04), (180, .04)], 5, SANGLE)
    def gil(A, T): t = np.radians(A); q = (np.abs(np.cos(t)) ** 2.4 + np.abs(np.sin(t)) ** 2.4) ** (-1 / 2.4); h = .30 + .07 * (1 - tri(A / 30.)); y = sy - .07 - h * T; r = np.interp(T, [0, .35, 1], [.184, .206, .166]); rz = np.interp(T, [0, .35, 1], [.120, .142, .118]); return np.stack([np.sin(t) * q * r, y, np.cos(t) * q * rz + .004], -1)
    for a0, a1 in ((30, 150), (210, 330)): M += nappe('gilet', gil, a0, a1, 14, 4, .012, pgi, ['torse', 'colonne'], NUIT2, dur=.05, plume=1.2)
    for g in (1, -1): M.append(tuyau('bretelle', [(g * .115, sy - .11, .128), (g * .118, sy + .008, .05), (g * .118, sy - .01, -.05), (g * .115, sy - .12, -.125)], [(0, .030, .010), (1, .030, .010)], GILET, 'torse', n=8, anneaux=7, sq=4, lisse_chemin=1, devant=(0, 1, .2)))
    # ── pendentif : le feu a débordé ──
    pt_ = V3(.0, sy - .245, .185); l = S.chaine('pend', 'torse', [(0, sy - .05, .12), pt_ + [0, .06, 0], pt_ + [0, -.08, .01]], 2, 80, 4.5, .4, 1.6)
    for g in (1, -1): M.append(tuyau('chainette', [(g * .088, sy + .030, .030), (g * .066, sy - .080, .132), pt_ + [g * .010, .040, 0]], [(0, .0080, .0080), (1, .0080, .0080)], lambda c: (c.fond(METAL), [c.bande(t / 9, t / 9 + .04, ENCRE) for t in range(1, 9)]), ['torse', l[0]], n=6, anneaux=8, plume=.8, brille=.9, lisse_chemin=1, dur=.03))
    pf = lambda c: (c.fond(FEU), c.forme([(-60, .30), (-25, .08), (0, .30), (28, .14), (62, .34), (40, .80), (0, .95), (-40, .80)], '#4aa9ff', True), c.forme([(-26, .50), (0, .30), (26, .52), (12, .80), (-12, .80)], '#f2fcff', True))
    for Q, r in (([(0, -.10, 0), (0, -.06, .01), (.012, .02, .014), (-.02, .10, .02), (.02, .20, .012)], .066), ([(.03, -.075, 0), (.058, -.02, .004), (.056, .03, .006), (.088, .10, .006)], .036), ([(-.03, -.075, 0), (-.060, -.015, .004), (-.054, .04, .006), (-.088, .12, .006)], .038)): M.append(flamme('feu', [pt_ + np.array(q) - [0, .02, -.02] for q in Q], r, pf, l[1], n=10, anneaux=8, lueur=.6, plume=1.1, feuille='feu'))
    # ── manteau en lambeaux, ourlet qui brûle ──
    ys, X_, Z_ = [0, .05, .14, .30, .37, .50, .74, 1.], [.090, .196, .212, .160, .160, .205, .315, .430], [.080, .112, .140, .116, .118, .150, .240, .350]
    def manteau(A, T):
        t = np.radians(A); f = .5 - .5 * np.cos(t); dent = 1 - tri((A - 3) / 30.); d2 = .5 + .5 * np.sin(A * .21); bas = np.maximum(T - .37, 0) / .63; pli = (tri(A / 15.) - .5) * .034 * bas; y = sy + .012 + (.27 - .15 * f ** 2 - sy) * T + (.24 * (1 - dent) + .10 * d2) * bas ** 3; rx, rz = np.interp(T, ys, X_), np.interp(T, ys, Z_); q = (np.abs(np.cos(t)) ** 2.3 + np.abs(np.sin(t)) ** 2.3) ** (-1 / 2.3); return np.stack([np.sin(t) * q * (rx + pli), y, np.cos(t) * q * (rz + pli) - .014 - .07 * f * bas ** 2], -1)
    J = []
    for i, (q, per, g) in enumerate(((44, 'cuisse_G', '_G'), (84, 'cuisse_G', '_G'), (126, 'bassin', '_G'), (165, 'bassin', '_G'), (-165, 'bassin', '_D'), (-126, 'bassin', '_D'), (-84, 'cuisse_D', '_D'), (-44, 'cuisse_D', '_D'))): l = chaine_os(s, f'ba{i}', per, [manteau(np.array(q % 360.), np.array(t)) for t in (.40, .60, .80, .99)], 3, g); J += l; S.ajoute(l, 40, 4.5, .7, .6)
    def pm(c):
        c.fond(NUIT); c.degrade(.52, .80, FEU, 0., .55); c.degrade(.78, 1., FEU2, 0., 1.)
        for i in range(22): a = 44 + i * 13.; c.forme([(a - 5, 1.06), (a - 2, .90 - .06 * (i % 3)), (a, .80 - .07 * (i % 2)), (a + 2, .92), (a + 6, 1.06)], '#a8e0ff' if i % 2 else FEU2)
        for g in (1, -1):
            e = lambda a: a if g > 0 else 360 - a; c.forme([(e(36), .0), (e(74), .02), (e(84), .10), (e(68), .13), (e(72), .17), (e(36), .34)], NUIT2, trait=5); c.ligne([(e(40), .33), (e(68), .175)], 3, FEU2)
            c.trait([(e(80), .39), (e(84), .58), (e(78), .84)], 6.5, ENCRE, (1, .8, .1)); c.trait([(e(112), .38), (e(110), .62), (e(116), .86)], 6.5, ENCRE, (1, .8, .1)); c.trait([(e(150), .37), (e(146), .55), (e(150), .8)], 6, ENCRE, (1, .7, .05)); c.trait([(e(100), .10), (e(108), .20), (e(100), .30)], 5)
    M += nappe('manteau', manteau, 40, 320, 52, 9, .012, pm, ['bassin', 'colonne', 'torse', *J], '#2f6fe8', dur=.06, dens=.8, lueur=.16, plume=1.3)
    def col(A, T): t = np.radians(A); f = .5 - .5 * np.cos(t); dn = .055 * (1 - tri(A / 26.)); h = .150 + dn + .070 * np.exp(-((np.minimum(A, 360 - A) - 74) / 24) ** 2); r = .096 + .165 * (1 - T) ** 1.1; return np.stack([np.sin(t) * r * 1.10, sy - .004 + h * (1 - T), np.cos(t) * r * .98 - .018], -1)
    M += nappe('col', col, 58, 302, 30, 4, .010, lambda c: (c.fond(NUIT), c.ligne([(58, .07), (302, .07)], 6, FEU2), *[c.trait([(a, .2), (a + 4, .9)], 4) for a in (90, 135, 225, 270)]), ['cou', 'torse'], '#2c5ad0', dur=.03, plume=1.2)
    M.append(tuyau('ceinture', [(0, hy + .100, -.010), (0, hy + .040, -.010)], [(0, .164, .124), (.15, .174, .132), (.85, .180, .138), (1, .170, .130)], lambda c: (c.fond(NUIT2), c.ligne([(-180, .12), (180, .12)], 3.4, SANGLE), c.ligne([(-180, .88), (180, .88)], 3.4, SANGLE), *[c.forme(cercle(a, .5, 2.2, 8, .10), METAL, trait=2) for a in (-150, -120, -90, -60, 60, 90, 120, 150, 180)]), ['bassin'], n=20, anneaux=4, sq=2.3, net=.5, brille=.3))
    M.append(extrude('boucle', [(-.040, .038), (.044, .030), (.036, -.040), (-.044, -.034)], .022, .006, ((0, hy + .070, .128), (1, .1, 0), (-.1, 1, 0)), lambda c: (c.fond(METAL), c.forme([(.18, .2), (.82, .2), (.82, .8), (.18, .8)], NUIT2, trait=4), c.ligne([(.5, .0), (.42, .4), (.60, .6), (.5, 1.)], 5, ENCRE)), 'bassin', brille=.9))
    # ── bras immenses : encre, épines au coude, bandages arrachés ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pbr(c):
        c.fond(CORPS); F1 = [(20, .30), (8, .38), (30, .45), (14, .53), (34, .62), (18, .74), (30, .90)]; c.ligne(F1, 13, FEU); c.ligne(F1, 5, '#a8e0ff')
        for t, h in ((.56, .05), (.66, .06), (.82, .05)): c.forme([(-190, t), (-60, t - .025), (60, t + .03), (190, t), (190, t + h), (60, t + h + .03), (-60, t + h - .025), (-190, t + h)], BANDE, trait=3)
        c.trait([(100, .28), (110, .4), (100, .5)], 5, '#2c3b7c'); c.trait([(-100, .30), (-110, .42), (-100, .5)], 5, '#2c3b7c')
    M += deux(tuyau('bras_G', [a - d * .03, a, b, w + d * .01], [(0, .064, .066), (.12, .074, .074), (.30, .058, .058), (.44, .046, .046), (.52, .060, .058), (.64, .060, .056), (.84, .044, .042), (1, .038, .038)], pbr, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=12, anneaux=14, net=.2, dur=.03, lueur=.30, plume=1.2))
    def pma(c): c.fond(NUIT); c.trait([(-30, .3), (10, .42), (40, .34)], 5); c.trait([(90, .15), (100, .4), (94, .7)], 4.4); c.degrade(.6, 1.05, FEU, 0, .9)
    def manche(A, T): t = np.radians(A); dn = 1 - tri(A / 40.); r = np.interp(T, [0, .25, .6, 1], [.060, .098, .094, .108]); u = T * (.20 + .07 * dn); ex = nz(np.cross((0, 0, 1), d)); o = a - d * .055 + V3(0, .006, 0); return o + d * u[..., None] + ex * (np.sin(t) * r)[..., None] + V3(0, 0, 1) * (np.cos(t) * r)[..., None]
    for m in nappe('manche_G', manche, -180, 180, 27, 4, .009, pma, ['epaule_G', 'bras_G'], NUIT2, ferme=True, dur=.03, plume=1.2): M += deux(m)
    for k, (t, L_) in enumerate(((.0, .20), (.16, .15), (.32, .11))): p = b + (w - b) * t; q = nz(V3(.62, .55, -.75)); M += deux(tuyau(f'epine{k}_G', [p + q * .02, p + q * (.05 + L_ * .5) + V3(0, .012, 0), p + q * (.05 + L_) + V3(0, .05, 0)], [(0, .032, .026), (.4, .020, .017), (1, .0008, .0008)], '#2b56d8', ['avant_G'] if k else ['bras_G', 'avant_G'], n=7, anneaux=5, lisse_chemin=1, brille=.6, plume=1., lueur=.1))
    M += griffes(s, CORPS2, '#7cc4ff', L=1.50, r=1.22, G=1.75, n=7, plume=1.1, lueur=.30, ouvre=1.25)
    for g, X in ((1, 'G'), (-1, 'D')):
        m3 = np.array([g, 1, 1])
        for k, (t, dy) in enumerate(((.18, .30), (.72, .42))): P0 = (b + (w - b) * t) * m3; P = [P0 + [0, 0, -.036], P0 + V3(g * .05, -.06, -.11), P0 + V3(g * .02, -.18, -.15), P0 + V3(g * .08, -dy, -.20)]; l = S.chaine(f'bd{k}' + X, 'avant_' + X, P, 3, 34, 3.5, .8, .6); M.append(lame('ruban', P, [.022, .026, .024, .014], .22, (g, .2, .3), lambda c: (c.fond(BANDE), c.trait([(90, .1), (80, .5), (95, .9)], 4), c.degrade(.6, 1.1, FEU2, 0, 1)), ['avant_' + X, *l], n=9, c=5, feuille='ruban', plume=.9))
    # ── jambes ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pj(c):
        c.fond('#1d2547'); c.trait([(-52, .12), (-20, .19), (16, .17)], 5); c.trait([(-30, .34), (4, .38), (38, .35)], 5)
        P = [(a_, .56 + (.09 if i % 2 else 0) + .03 * ((i * 5) % 3)) for i, a_ in enumerate(range(-190, 191, 20))]; c.forme([*P, (190, 1.1), (-190, 1.1)], CORPS); c.ligne(P, 4.6); F1 = [(-10, .72), (8, .78), (-8, .85), (10, .92)]; c.ligne(F1, 11, FEU); c.ligne(F1, 4, '#a8e0ff')
    pj0 = pj
    def pj(c):
        pj0(c)
        for q in ([(30, .10), (12, .20), (34, .29), (14, .40)], [(-26, .16), (-44, .26), (-30, .36)], [(100, .12), (116, .26), (98, .40)]): c.ligne(q, 9, '#123a9c'); c.ligne(q, 4, '#8fd0ff')
    m = tuyau('jambe_G', [h + [0, .070, 0], h + [.006, -.05, .002], k + [.010, 0, .014], an + [.0, .03, -.004]], [(0, .080, .104), (.14, .094, .110), (.38, .074, .084), (.50, .056, .062), (.62, .066, .080), (.85, .040, .044), (1, .034, .036)], pj, ['bassin', 'cuisse_G', 'jambe_G'], n=14, anneaux=14, sq=2.1, net=.35, dur=.035, lueur=.25, plume=1.2); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += deux(m)
    M.append(tuyau('fourche', [(0, hy + .06, 0), (0, hy - .06, 0)], [(0, .130, .102), (.6, .136, .098), (1, .06, .07)], '#1d2547', 'bassin', n=16, anneaux=4, sq=2.3, net=.6))
    M += pattes(s, CORPS2, '#7cc4ff', L=1.15, r=1.35, plume=1.1, lueur=.25)
    # ── ailes de feu bleu dans le dos ──
    pF = peint_flamme(FEU, FEU2, FEU3); pF2 = peint_flamme(FEU, FEU2, FEU3, c0=None, m0=.34)
    for i, (P, r, rr) in enumerate((([(.02, sy - .10, -.10), (.22, sy - .02, -.24), (.40, sy + .20, -.30), (.42, sy + .46, -.28), (.62, sy + .78, -.26)], .120, .066), ([(.02, sy - .28, -.10), (.28, sy - .30, -.26), (.56, sy - .16, -.32), (.66, sy + .06, -.30), (.92, sy + .28, -.28)], .108, .058))):
        for g, X in ((1, 'G'), (-1, 'D')):
            Q = [np.array(q) * [g * (1 if g > 0 else 1.08), 1, 1] + [0, .06 * (g < 0) * (j / 4), 0] for j, q in enumerate(P)]; l = S.chaine(f'fl{i}{X}', 'torse', Q, 4, 26, 3, .8, -.35); M.append(flamme('aile', Q, r, pF, ['torse', *l], n=8, anneaux=11, lueur=.42, plume=1.4, aplati=.42, dur=.05))
            for u, dx, dy, h_ in ((.34, -.10, .20, .42), (.55, .20, -.02, .36)): B = spline(Q, 21)[int(u * 20)]; q2 = [B + V3(0, -.03, 0), B + V3(g * dx * .55, abs(dy) * .4 + h_ * .22, -.02), B + V3(g * dx * .8, h_ * .62, -.03), B + V3(g * dx * 1.7, h_, -.02)]; M.append(flamme('aile2', q2, rr, pF2, l[1] if u < .5 else l[2], n=6, anneaux=7, lueur=.42, plume=1.3, aplati=.45, feuille='flamme2'))
    # flammèches sur les épaules et la tête
    for i, (B, h_, r) in enumerate(((V3(.21, sy - .015, -.03), .24, .045), (V3(-.215, sy - .015, -.03), .30, .052))): x = np.sign(B[0]); P = [B + [0, -.03, 0], B + [x * .01, h_ * .3, -.02], B + [x * .05, h_ * .65, -.04], B + [x * .03, h_, -.05]]; l = S.chaine(f'fe{i}', 'epaule_' + 'GD'[i], P[1:], 2, 30, 3, .7, -.3); M.append(flamme('feu_ep', P, r, pF, ['epaule_' + 'GD'[i], *l], n=8, anneaux=9, lueur=.45, plume=1.2, dur=.04))
    # ── queue, dard en feu ──
    P = [(0, hy + .04, -.11), (.03, hy - .10, -.36), (.16, hy - .36, -.56), (.42, hy - .50, -.62), (.70, hy - .36, -.54), (.82, hy - .04, -.44), (.74, hy + .24, -.38)]; l = S.chaine('queue', 'bassin', P, 9, 34, 3.6, .5, .1); M.append(corde('queue', P, [.046, .042, .036, .030, .026, .022, .018], lambda c: (c.fond(CORPS), *[c.forme([(-190, t), (190, t), (190, t + .012), (-190, t + .012)], FEU) for t in np.linspace(.08, .95, 14)]), ['bassin', *l], n=7, anneaux=19, dur=.04, plume=1.1, lueur=.3))
    q = V3(.74, hy + .24, -.38); M.append(flamme('feu_q', [q + [.02, -.05, 0], q + [-.01, .03, .01], q + [.02, .13, .02], q + [-.03, .25, .02]], .060, pF, l[-1], n=9, anneaux=9, lueur=.5, plume=1.3))
    # visage : œil gauche intact, œil droit écarquillé, bouche glissée à droite
    m_ = [dict(f='poly', p=[(.0, .575), (.065, .60), (.05, .635), (.10, .655), (.08, .69), (.13, .70), (.10, .74), (.05, .70), (.0, .66)], col='#050a2c'), dict(f='poly', p=[(.012, .592), (.050, .606), (.026, .640)], col='#ffffff'), dict(f='poly', p=[(.046, .650), (.088, .662), (.056, .694)], col='#ffffff')]
    V_ = dict(trait='#070b1e', peau=PE, oeil=dict(x=.195, y=.500, l=.165, h=.160, t=.0150, iris='#1f86ff', pupille='#02061a', forme='fente', rx=.44, ry=.96, repos=.64, queue=-.26, iy=-.06, lueur='#ffffff', cerne='#5a63b0', inc=.34), oeilD=dict(non=1), base=dict(c=1.55, w=1., dx=-1.4, bas=.05, o=.52), bouche=dict(x=-.035, y=.745, l=.300, t=.0200, crocs=1.7, rictus=1, fond='#050a2c', langue='#2a62e0', dents='#ffffff'), marques=m_)
    agrandis(s, M, 2.6 / 1.95); return s, M, dict(nom='Miller', visage=V_, chaines=S.ch, souples=S.so, encre=ENCRE, taille=2.6)
if __name__ == '__main__': s, M, x = fabrique(); print(sum(len(m.f) for m in M), compte(M))
