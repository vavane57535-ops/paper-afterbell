"""Alice, « Final Form » (7 m) : déesse noire à huit bras, chevelure à pointes de braise, auréole de deltas, étoile rouge, un seul œil."""
from alice_vraie import *
from trait import _cub
N0, N1, N2, PLI, ROUGE, VIF, BRAISE = '#10060b', '#1c0a13', '#2a0d1a', '#74142a', '#d0142e', '#ff3a4e', '#ffb0a8'; TR = '#8a1a30'
def ph(long):
    def f(c):
        c.fond(N1); a = .62 if long else .58
        c.forme([(28, .10), (52, .20), (60, .42), (50, .62), (40, .40)], '#2c0c18', True); c.forme([(104, .06), (128, .18), (124, .46), (112, .60), (108, .30)], '#2c0c18', True)
        c.degrade(a, a + .22, ROUGE, 0., 1.); c.degrade(a + .20, 1., VIF, 0., 1.)
        k = 5 if not long else 7
        for q in ((66, .04, .60), (112, .10, .80)): c.trait([(q[0], q[1]), (q[0] + 5, .3), (q[0] * .6 + 36, q[2])], k, '#6a1428', (.05, 1, .5, .05))
        c.trait([(268, .1), (270, .7)], k, '#6a1428', (.05, 1, .05))
    return f
def fabrique():
    s = rig(H=2.50, tete=.40, epaule=.160, hanche=.085, jambe=.525, bras=.54, avant=.56, main=.165, pied=.21, cou=.27); M = []; S = Souples(s); ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .196, .012); R = V3(.178, .204, .174); tp = crane(Hc, R); pc, pl = ph(False), ph(True)
    tete_alice(M, Hc, R, N0, .75)
    M.append(tuyau('cou', [(0, ny + .06, -.004), (.018, ny - .06, .012), (-.010, sy + .02, -.004), (0, sy - .06, -.012)], [(0, .046, .044), (.4, .038, .038), (.7, .042, .042), (1, .070, .060)], lambda c: (c.fond(N0), *[c.trait([(-70, t), (0, t + .05), (70, t)], 5, TR) for t in (.25, .45, .65)]), ['tete', 'cou', 'torse'], n=12, anneaux=8, plume=1.6, lisse_chemin=1))
    # ── chevelure immense ──
    M.append(boule('calotte', Hc + [0, .012, -.012], R * [1.10, 1.09, 1.13], N1, 'tete', n=22, m=12, deforme=lambda d: 1 - .19 * ss(.0, .16, d[:, 2] - .22 - .70 * np.maximum(d[:, 1], 0) ** 1.4 + .30 * np.maximum(-d[:, 1], 0)), plume=1.6))
    L = lambda nom, P, w, ep=.36, n=11, att='tete', dehors=None, **k: M.append(meche(nom, P, w, ep, dehors or ('c', Hc - [0, .03, .02]), pc, att, COURT, n=n, feuille='frange', dens=1.8, **{**dict(plume=1.6, c=7, lueur=.12), **k}))
    def longue(nom, P, w, ep, dehors, n=14, os=5, raide=30, poids=.35): l = S.chaine(nom, 'tete', P[1:], os, raide, 4.5, .5, poids); M.append(meche(nom, P, w, ep, dehors, pl, ['tete', *l], LONG, n=n, feuille='longs', dens=.9, c=7, plume=1.9, dur=.07, lueur=.30))
    for i, (az, pts, w) in enumerate((
        (180, [(.02, ny - .12, -.36), (.10, sy - .50, -.58), (-.08, 1.02, -.86), (.08, .50, -1.20), (-.06, .10, -1.66)], .190),
        (152, [(.18, ny - .10, -.34), (.42, sy - .44, -.60), (.42, 1.0, -.80), (.70, .48, -1.02), (.72, .06, -1.40)], .170),
        (-152, [(-.18, ny - .10, -.34), (-.40, sy - .50, -.60), (-.48, .94, -.80), (-.68, .44, -1.02), (-.90, .08, -1.36)], .170),
        (128, [(.30, ny - .04, -.28), (.66, sy - .34, -.54), (.76, 1.12, -.62), (1.10, .62, -.66), (1.16, .10, -.80)], .155),
        (-128, [(-.30, ny - .04, -.28), (-.70, sy - .36, -.54), (-.72, 1.06, -.62), (-1.10, .56, -.66), (-1.28, .10, -.74)], .155),
        (112, [(.36, ny + .06, -.22), (.84, sy - .02, -.46), (1.06, 1.46, -.54), (1.46, 1.12, -.50), (1.70, .56, -.52)], .140),
        (-112, [(-.36, ny + .06, -.22), (-.86, sy + .02, -.46), (-1.02, 1.50, -.54), (-1.44, 1.10, -.50), (-1.78, .64, -.46)], .140),
        (112, [(.34, ny + .26, -.22), (.74, ny + .30, -.40), (1.04, ny + .02, -.46), (1.44, ny + .10, -.42), (1.86, ny - .16, -.38)], .120),
        (-112, [(-.34, ny + .26, -.22), (-.76, ny + .34, -.40), (-1.06, ny + .08, -.46), (-1.46, ny + .20, -.42), (-1.92, ny + .0, -.38)], .120))):
        t = math.radians(az); longue(f'do{i}_', [tp(az, 40, 1.0), *pts], [w * .55, w * 1.12, w * 1.25, w * 1.15, w * .74, 0], .30, (math.sin(t) * .8, .25, 1. if i > 6 else math.cos(t) - .1))
    for g, y, e in ((1, .90, .24), (-1, .66, .16)): P = [tp(92 * g, 46, 1.05), tp(90 * g, 0, 1.20), (g * .240, ny - .12, .060), (g * .200, sy - .22, .170), (g * .290, sy - .62, .200), (g * .230, y + .20, .270), (g * (.26 + e), y, .330)]; longue(f'de{"GD"[g < 0]}_', P, [.03, .062, .068, .060, .070, .050, 0], .42, (g * .75, .1, .75), 15, 4)
    L('vague0', [tp(28, 80, 1.05), tp(2, 60, 1.20), tp(-18, 36, 1.27), tp(-25, 8, 1.27), tp(-26, -20, 1.29), tp(-36, -46, 1.45), tp(-26, -62, 1.90)], [.05, .084, .088, .070, .050, .034, 0], .32, 14)
    L('vague1', [tp(22, 82, 1.06), tp(-26, 62, 1.21), tp(-44, 36, 1.30), tp(-50, 4, 1.33), tp(-52, -28, 1.42), tp(-60, -54, 1.80), tp(-72, -56, 2.60)], [.05, .088, .094, .084, .064, .040, 0], .32, 14)
    L('vague2', [tp(12, 82, 1.05), tp(-66, 54, 1.19), tp(-82, 24, 1.27), tp(-86, -8, 1.32), tp(-82, -36, 1.52), tp(-92, -44, 2.15)], [.05, .080, .084, .070, .046, 0], .34, 11)
    L('gau0', [tp(20, 80, 1.05), tp(48, 60, 1.20), tp(70, 38, 1.27), tp(78, 8, 1.28), tp(77, -20, 1.34), tp(80, -44, 1.62), tp(90, -44, 2.30)], [.045, .074, .074, .058, .044, .030, 0], .34, 13)
    L('petite', [tp(30, 82, .99), tp(36, 60, 1.23), tp(42, 44, 1.29), tp(32, 26, 1.22)], [.032, .054, .038, 0], .34, 8)
    # couronne d'encre : longues pointes à bout de braise
    co = V3(.018, Hc[1] + R[1] * .92, -.005); X, Y = nz(V3(1, -.10, 0)), nz(V3(.10, 1, -.06)); Z = np.cross(X, Y); nb = 9
    for i in range(nb):
        t = 2 * math.pi * i / nb; u = X * math.sin(t) + Z * math.cos(t); h_ = (.30 + .20 * max(0, math.cos(t)) + .05 * (i % 2)) * (.5 if i == 7 else 1.); b0 = co + u * .118; M.append(tuyau('pointe', [b0 - Y * .03, b0 + Y * h_ * .45 + u * .045, b0 + Y * h_ + u * (.075 + .03 * (i % 2))], [(0, .040, .030), (.30, .034, .022), (1, .001, .001)], lambda c: (c.fond(N1), c.degrade(.30, .8, ROUGE, 0, 1), c.degrade(.75, 1., VIF, 0, 1), c.trait([(0, .1), (0, .8)], 6, VIF, (1, .7, .1))), 'tete', n=6, anneaux=6, devant=u, net=.6, feuille='pointe', plume=1.6, lueur=.45, brille=.5))
    A_ = [co + X * math.sin(q) * .124 + Z * math.cos(q) * .124 - Y * .012 for q in np.linspace(-math.pi, math.pi, 21)]; M.append(tuyau('bandeau', A_, [(0, .024, .014), (1, .024, .014)], lambda c: (c.fond(N1), *[c.forme([(-60, k / 9 - .02), (60, k / 9 - .02), (0, k / 9 + .03)], VIF) for k in range(10)]), 'tete', n=7, anneaux=21, lisse_chemin=1, devant=X * 0 + Y, bouts=(False, False), plume=1.6, lueur=.4))
    # ── auréole de deltas : os propre « halo », qu'on peut faire tourner ──
    hc = V3(0, ny + .34, -.36); s.os('halo', 'torse', hc, hc + [0, .3, 0])
    for a0, a1 in ((14, 118), (134, 226), (242, 346)): A_ = [hc + V3(math.sin(q) * .60, math.cos(q) * .60, 0) for q in np.radians(np.linspace(a0, a1, 13))]; M.append(tuyau('anneau', A_, [(0, .002, .002), (.12, .020, .012), (.88, .020, .012), (1, .002, .002)], VIF, 'halo', n=5, anneaux=13, lisse_chemin=1, plume=1.6, lueur=.55))
    for i in range(12):
        t = math.radians(i * 30); L_ = .40 if i % 3 == 0 else (.26 if i % 2 else .20); w = .075 if i % 3 == 0 else .055; u = V3(math.sin(t), math.cos(t), 0); v = V3(math.cos(t), -math.sin(t), 0); M.append(extrude('rayon', [(-w, 0), (0, -.05), (w, 0), (0, L_)], .030, .010, (hc + u * .68, v, u), lambda c: (c.fond('#e01c36'), c.forme([(.5, .10), (.74, .86), (.5, .96), (.26, .86)], '#ff8a90')), 'halo', lueur=.8, plume=1.8, feuille='rayon'))
    # ── buste tordu, fissuré de braise, étoile rouge ──
    def fiss(c, L_, e): [(c.ligne(q, e * 2.4, ROUGE), c.ligne(q, e, BRAISE)) for q in L_]
    def pb(c):
        c.fond(N0)
        for g in (1, -1):
            for i, t in enumerate((.27, .34, .41, .48)): c.trait([(g * 14, t + .035), (g * 44, t - .02), (g * 84, t + .015), (g * 108, t + .05)], 7, TR, (.1, 1, .8, .1))
            c.trait([(g * 60, .60), (g * 40, .78), (g * 52, .98)], 7, TR); c.trait([(g * 150, .10), (g * 158, .5), (g * 150, .98)], 7, TR)
        fiss(c, ([(0, .26), (8, .36), (-7, .44), (10, .53), (-4, .62), (7, .72), (-3, .84), (4, 1.0)], [(8, .36), (26, .33), (40, .37)], [(-7, .44), (-28, .42), (-46, .46)], [(10, .53), (30, .52)], [(-4, .62), (-26, .60), (-40, .64)]), 5.5)
    M.append(tuyau('buste', [(0, sy + .012, -.014), (.030, sy - .20, .012), (.018, sy - .36, .010), (-.030, sy - .52, -.004), (0, hy + .06, .0)], [(0, .066, .060), (.05, .128, .078), (.12, .162, .096), (.28, .152, .114), (.44, .120, .096), (.62, .078, .066), (.74, .074, .064), (.88, .104, .084), (1, .130, .100)], pb, ['bassin', 'colonne', 'torse'], n=20, anneaux=14, sq=2.15, net=.12, dur=.07, lisse_chemin=1, plume=1.9, lueur=.6))
    et = []
    for k in range(8): a_ = math.radians(45 * k); e = (.175, .085)[k % 2] * (1.25 if k == 4 else 1.); et += [(math.sin(a_) * e, math.cos(a_) * e), (math.sin(a_ + .3927) * .038, math.cos(a_ + .3927) * .038)]
    pd = V3(0, sy - .135, .128); M.append(extrude('etoile', et, .046, .014, (pd, (1, 0, 0), (0, 1, .12)), lambda c: (c.fond('#ff1f3a'), c.forme([(.5, .22), (.56, .40), (.72, .45), (.56, .50), (.5, .72), (.44, .50), (.28, .45), (.44, .40)], '#fff0ea')), 'torse', lueur=1., plume=2.))
    for i in range(8): t = i / 7; y = sy + .02 - t * .56; h_ = .26 * (1 - .5 * abs(t - .3)); o = V3(.02 * math.sin(t * 5), y, -.075); M.append(tuyau('vertebre', [o, o + [0, .04, -h_ * .55], o + [0, .16, -h_]], [(0, .040, .034), (.45, .024, .020), (1, .001, .001)], lambda c: (c.fond(N1), c.degrade(.40, 1., VIF, 0, 1)), 'torse' if t < .55 else 'colonne', n=5, anneaux=5, lisse_chemin=1, feuille='epine', plume=1.5, lueur=.35))
    def col(A, T): t = np.radians(A); d_ = np.minimum(A, 360 - A); h = .12 + .10 * np.abs(np.sin(t * .5)) + .07 * np.exp(-((d_ - 78) / 20) ** 2) + .09 * (1 - tri(A / 24.)); r = .076 + .190 * (1 - T) ** 1.2; return np.stack([np.sin(t) * r * 1.12, sy - .020 + h * (1 - T), np.cos(t) * r * .95 - .014], -1)
    M += nappe('col', col, 52, 308, 30, 4, .010, lambda c: (c.fond(N1), c.ligne([(52, .05), (308, .05)], 8, VIF), *[c.trait([(q, .2), (q + 3, .9)], 5, TR) for q in (84, 122, 238, 276)]), ['cou', 'torse'], '#a8122a', dur=.03, plume=1.8, lueur=.2)
    # ── les deux bras premiers ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    def pbr(c):
        c.fond(N0); fiss(c, ([(12, .16), (26, .26), (8, .38), (24, .49), (6, .60), (22, .72), (4, .86), (12, .98)], [(150, .22), (168, .42), (150, .6), (166, .8)], [(24, .49), (54, .52), (72, .50)], [(6, .60), (-22, .63), (-44, .60)]), 4.6)
        for q in (96, -96): c.trait([(q, .12), (q + 8, .34), (q, .46)], 8, TR); c.trait([(q, .54), (q - 8, .72), (q, .94)], 8, TR)
    M += deux(tuyau('bras_G', [a, b, w + d * .02], [(0, .072, .070), (.18, .062, .058), (.40, .042, .040), (.485, .056, .058), (.56, .050, .048), (.80, .036, .034), (1, .038, .036)], pbr, ['epaule_G', 'bras_G', 'avant_G'], n=10, anneaux=13, net=.1, dur=.04, lueur=.6, plume=1.9))
    for k, (x, q) in enumerate(((-.02, .34), (.07, .26), (.15, .18))): o = a + d * x + V3(0, .05, -.01); M += deux(tuyau(f'epaule{k}_G', [o - [0, .03, 0], o + [.04, q * .55, -.03], o + [.12, q, -.08]], [(0, .046, .040), (.45, .028, .022), (1, .001, .001)], lambda c: (c.fond(N1), c.degrade(.40, 1., VIF, 0, 1)), ['epaule_G', 'bras_G'], n=6, anneaux=5, lisse_chemin=1, feuille='epine', plume=1.6, lueur=.35))
    M += deux(tuyau('coude_G', [b + [.0, .0, -.02], b + V3(.09, .07, -.14), b + V3(.16, .21, -.28)], [(0, .042, .036), (.45, .026, .022), (1, .001, .001)], lambda c: (c.fond(N1), c.degrade(.40, 1., VIF, 0, 1)), ['bras_G', 'avant_G'], n=6, anneaux=5, lisse_chemin=1, feuille='epine', plume=1.6, lueur=.35))
    M += griffes(s, N0, '#e8203a', L=1.45, r=1.05, G=1.7, n=6, plume=1.7, lueur=.22, ouvre=1.35, brille=.5, anneaux=6)
    # ── six bras en plus : bras2 (levés), bras3 (ouverts), bras4 (bas) ──
    def psup(c):
        c.fond(N0); fiss(c, ([(6, .06), (24, .20), (4, .34), (20, .48), (2, .62), (18, .78), (6, .95)], [(170, .1), (186, .3), (168, .5), (184, .8)], [(24, .20), (56, .23)], [(4, .34), (-34, .37), (-52, .35)]), 4.6)
        for q in (96, -96): c.trait([(q, .05), (q + 8, .24), (q, .42)], 8, TR); c.trait([(q, .54), (q - 8, .72), (q, .94)], 8, TR)
    for nom, A, K, W, D, N, r, m in (('bras2_', (.10, sy - .06, -.09), (.70, sy + .22, -.34), (.88, sy + 1.02, -.10), (-.22, .85, .45), (-.35, -.30, .9), .054, .172), ('bras3_', (.11, sy - .24, -.10), (.84, sy - .36, -.40), (1.52, sy + .10, .02), (.55, .55, .60), (-.55, .05, .85), .054, .176), ('bras4_', (.10, sy - .46, -.08), (.92, sy - .84, -.40), (1.44, sy - 1.30, .14), (.50, -.55, .66), (-.6, -.55, .5), .050, .168)):
        for g, X in ((1, 'G'), (-1, 'D')):
            e = V3(g, 1, 1); k = 1. if g > 0 else {'bras2_': .92, 'bras3_': 1.05, 'bras4_': .97}[nom]; mm_, l = bras_libre(s, nom + X, 'torse', V3(*A) * e, V3(*K) * [g * k, 1, 1] + V3(0, .07 * (g < 0), 0), V3(*W) * [g * k, 1, 1] + V3(0, (-.10 if nom == 'bras2_' else .14) * (g < 0), 0), V3(*D) * e, V3(*N) * e, r, m, psup, N0, '#e8203a', nos=(2, 2), n=8, anneaux=11, plume=1.9, lueur=.6, feuille='bras_sup', dur=.05, main=dict(ouvre=1.5, anneaux=4), L=1.45, G=1.55); M += mm_; S.ajoute(l, 34, 5, .38, .12)
    # ── robe : montagne d'encre fissurée ──
    y0 = hy + .16; prof = lambda T: 1 - (1 - T) ** 1.8
    def dessous(A, T): t = np.radians(A); f = .5 - .5 * np.cos(t); pli = 1 - tri(A / 20.); y = y0 - .05 + (.04 - y0 + .05) * T + .18 * (1 - pli) * T ** 3; r = .085 + (.46 + .10 * f - .085) * prof(T) + .03 * (pli - .5) * T; return np.stack([np.sin(t) * r * 1.05, y, np.cos(t) * r - .01], -1)
    def dessus(A, T): t = np.radians(A); f = .5 - .5 * np.cos(t); dent = 1 - tri((A - 4) / 26.); d2 = .5 + .5 * np.sin(A * .13); y = y0 + (.03 - y0) * T + (.34 * (1 - dent) + .16 * d2 * (1 - f)) * T ** 3.4; r = .098 + (.72 + .42 * f ** 2 - .098) * (T ** 1.15 * .62 + prof(T) * .38) + (.040 * (dent - .5) + .13 * dent * T ** 5) * T; return np.stack([np.sin(t) * r * (1.12 - .06 * f), y, np.cos(t) * r - .01 - .10 * f * T], -1)
    J = []
    for i, (q, pere, g) in enumerate(((30, 'cuisse_G', '_G'), (74, 'cuisse_G', '_G'), (118, 'bassin', '_G'), (160, 'bassin', '_G'), (-160, 'bassin', '_D'), (-118, 'bassin', '_D'), (-74, 'cuisse_D', '_D'), (-30, 'cuisse_D', '_D'))): l = chaine_os(s, f'ju{i}', pere, [np.asarray(dessus(np.array(q % 360.), np.array(t))) for t in (.18, .45, .72, .98)], 3, g); J += l; S.ajoute(l, 40, 6, .5, .9)
    def pde(c):
        c.fond('#30081a'); c.degrade(0, .45, N0, 1., 0); c.degrade(.58, 1., '#d8182f', 0, 1)
        for i in range(18): q = i * 20 + 10; c.trait([(q, .02), (q, .5), (q, .93)], 13, N0, (.4, 1, .5))
    M += nappe('jupon', dessous, 0, 360, 54, 5, 0, pde, ['bassin', 'colonne', *J], ferme=True, dur=.09, dens=.45, plume=1.6, lueur=.32)
    def pdd(c):
        c.fond(N0)
        for i in range(15): q = 24 + i * 22.4; c.trait([(q, .05), (q + (3 if i % 2 else -3), .4), (q, .80)], 11, TR, (.1, 1, .7, .1))
        for q, t, h_ in ((40, .62, .055), (76, .72, .045), (118, .58, .065), (158, .70, .05), (204, .60, .065), (246, .72, .045), (284, .60, .055), (322, .68, .05), (96, .40, .03), (264, .42, .03), (180, .42, .035)): tri_ = [(q - h_ * 62, t - h_ * .45), (q + h_ * 62, t - h_ * .45), (q, t + h_ * .75)]; c.forme(tri_, ROUGE); c.forme([(q - h_ * 30, t - h_ * .24), (q + h_ * 30, t - h_ * .24), (q, t + h_ * .34)], BRAISE)
        for i in range(16): q = 18 + i * 21.6; z = [(q, 1.02), (q + 4, .93), (q - 3, .86), (q + 3, .78 - .05 * (i % 3))]; c.ligne(z, 13, ROUGE); c.ligne(z, 5, BRAISE)
        bord = np.linspace(14, 346, 60); c.forme([(10, 1.05), *[(q, .965) for q in bord], (350, 1.05)], VIF)
        for g, q in ((1, 14), (-1, 346)): c.forme([(q, -.02), (q + g * 5, -.02), (q + g * 5, 1.02), (q, 1.02)], ROUGE); c.ligne([(q + g * 7.6, 0), (q + g * 8, .94)], 6, VIF)
    M += nappe('robe', dessus, 14, 346, 68, 7, .014, pdd, ['bassin', 'colonne', *J], '#7a1024', dur=.09, dens=.62, lueur=.55, plume=2.)
    M.append(tuyau('taille', [(-.006, y0 + .060, 0), (0, y0 - .050, 0)], [(0, .096, .080), (.2, .112, .094), (.8, .124, .102), (1, .110, .092)], lambda c: (c.fond(N1), c.ligne([(-180, .14), (180, .14)], 5, VIF), c.ligne([(-180, .86), (180, .86)], 5, VIF), *[c.forme([(q - 12, .30), (q + 12, .30), (q, .74)], ROUGE) for q in range(-180, 181, 36)]), ['bassin', 'colonne'], n=20, anneaux=5, net=.4, plume=1.7, lueur=.4))
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; m = tuyau('jambe_G', [h + [0, .02, 0], k + [0, 0, .01], an + [0, .03, 0]], [(0, .074, .080), (.5, .046, .050), (.9, .030, .032), (1, .032, .034)], N0, ['cuisse_G', 'jambe_G'], n=7, anneaux=6, net=.1, dur=.04, plume=1.6); m.v[:, 0] = np.maximum(m.v[:, 0], .006); M += deux(m); M += pattes(s, N0, VIF, L=1.2, r=1.1, n=7, plume=1.6, lueur=.35, talon=False)
    marq = [dict(f='ligne', p=[(.655, .615), (.68, .68), (.66, .75), (.69, .86)], col=VIF, l=.012), dict(f='ligne', p=[(.80, .46), (.86, .42), (.885, .36)], col=VIF, l=.010), dict(f='ligne', p=[(.80, .56), (.87, .59), (.90, .65)], col=VIF, l=.009), dict(f='ligne', p=[(.62, .36), (.60, .29), (.63, .24)], col=VIF, l=.010), dict(f='ligne', p=[(.74, .35), (.77, .27)], col=VIF, l=.009)]
    V_ = dict(trait='#ff2c42', peau=N0, oeil=dict(x=.190, y=.500, l=.205, h=.215, t=.0170, blanc='#a00c24', iris='#ff5a5f', pupille='#140206', forme='fente', rx=.44, ry=.92, repos=.56, queue=-.28, iy=-.04, vers=.0, cils=3, lueur='#fff0ea', ombre=0), oeilD=dict(non=1), base=dict(c=1.7, w=1.7, bas=.10, inc=.26, o=.26), bouche=dict(x=.09, y=.770, l=.165, t=.0190, crocs=1.7, fond='#c0142c', langue='#ff6a60', dents=N0), marques=marq)
    ys = [0, hy - .15, hy + .05, hy + .26, sy - .22, sy, sy + .16, ny + .04, 9]
    def torsion(p):
        x = np.interp(p[:, 1], ys, [0, -.065, -.080, -.01, .080, .060, .025, 0, 0]); z = np.interp(p[:, 1], ys, [0, .02, .045, .0, -.055, -.01, .06, .10, .10]); q = np.clip(1 - (np.abs(p[:, 0]) - .5) / .6, 0, 1) * np.clip(1 + (p[:, 2] + .45) / .25, 0, 1); k = np.clip((p[:, 1] - hy + .3) / .8, 0, 1) * np.clip((ny + .15 - p[:, 1]) / .25, 0, 1); return np.stack([x * q, -.24 * np.clip(p[:, 0], -.32, .32) * k, z * q], 1)
    tord(s, M, torsion); agrandis(s, M, 7. / 2.5); return s, M, dict(nom='Alice', visage=V_, chaines=S.ch, souples=S.so, encre=TR, contour='#d83a50', taille=7.)
if __name__ == '__main__': s, M, x = fabrique(); print(sum(len(m.f) for m in M), len(s.n), compte(M)[:24])
