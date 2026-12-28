"""Werewolf : grande louve voûtée, pelage gris-bleu en pointes massives, crinière en pics, oreilles énormes, bandages, yeux pâles barrés d'une croix, col déchiré, pioche de fer à manche d'os."""
from ski import *
ENCRE = '#14111e'; POIL, SOMBRE, CLAIR, PATTE, BANDE, COL, COL2, OSS, FER, FER2, GRIFFE, NEZ, OREILLE, GUEULE = '#4f5877', '#2c3047', '#a3abc9', '#2a2c40', '#e6e0ee', '#6b3048', '#4a2036', '#e4dccb', '#7f889f', '#59617a', '#f1edf5', '#14111b', '#8a6480', '#3a1c30'
def fabrique():
    s = rig(H=3.2, tete=.60, epaule=.54, hanche=.24, jambe=.44, bras=.68, avant=.64, main=.26, pied=.52, cou=.10); cheville(s, .17); bouge(s, ['cou'], (0, -.03, .12)); bouge(s, ['tete'], (0, -.14, .42)); M = []; hy, sy = s.hy, s.sy; Hc = s.P['tete'] + V3(0, .17, .02); R = V3(.335, .285, .295); tp = sur(Hc, R); chs = []; sou = {}; T3 = ['bassin', 'colonne', 'torse']
    # ── dessins de la fourrure ──
    pn = fond_grad(SOMBRE, '#1c1d2d', .5, ((60, 13), (118, 10)), ENCRE, '#3f4666'); pp = fond_grad(POIL, SOMBRE, .62, ((66, 11),), ENCRE); pk = fond_grad(CLAIR, '#7d86a8', .5, ((64, 9),), ENCRE)
    def pi(nom, P, w, ep=.5, i0=None, p=pn, n=9, att='tete', racine='tete', fe='cri', de=None, **k):
        if i0 is not None: a = chaine_os(s, nom, P[i0:], racine); chs.append(a); sou[a[0]] = dict(raide=140, amorti=8, max=.4, poids=1.); att = ('chaine', [racine, *a])
        M.append(lame(nom, P, w, ep, de or ('c', Hc - [0, .05, .02]), p, att, n=n, feuille=fe, plume=2., **k))
    # ── tête : crâne large, museau taillé, mâchoire ouverte ──
    def pt(c):
        c.fond(POIL); c.forme([(-24, .56), (-60, .60), (-96, .74), (-120, 1.1), (120, 1.1), (96, .74), (60, .60), (24, .56)], CLAIR); 
        for g in (1, -1): c.trait([(g * 24, .56), (g * 60, .60), (g * 98, .75)], 9)
    tete = boule_tete(s, Hc, R, pt, joue=.10, plume=2.); d = np.abs(tete.v - Hc - [0, .015, .24]); q = np.hypot((d[:, 0] - .145) / .10, d[:, 1] / .10); tete.lueur = np.clip(1.25 - q, 0, 1) * .22 * (tete.v[:, 2] > Hc[2]); M.append(tete)
    m0, m1 = Hc + V3(0, -.130, .15), Hc + V3(0, -.205, .700)
    def pm(c):
        c.fond(CLAIR); c.forme([(-60, -.1), (-34, .5), (-20, .86), (20, .86), (34, .5), (60, -.1)], POIL); c.ligne([(-60, -.1), (-34, .5), (-20, .86), (20, .86), (34, .5), (60, -.1)], 8)
        for g in (1, -1): c.trait([(g * 26, .52), (g * 52, .60), (g * 70, .55)], 9); c.trait([(g * 24, .68), (g * 50, .76), (g * 66, .72)], 9); [c.forme([(g * (74 + 7 * math.cos(z)), t + .018 * math.sin(z)) for z in np.linspace(0, 6.28, 8)], ENCRE) for t in (.62, .72, .81)]
    mu = tuyau('museau', [m0, (m0 + m1) / 2 + V3(0, .012, 0), m1], [(0, .165, .105), (.25, .142, .098), (.55, .116, .088), (.86, .106, .084), (1, .078, .056)], pm, 'tete', n=16, anneaux=9, devant=(0, 1, 0), sq=2.7, net=.6, plume=1.8); mu.face = tete.face; M.append(mu)
    M.append(tuyau('truffe', [m1 + V3(0, .052, -.05), m1 + V3(0, .046, .030)], [(0, .040, .024), (.5, .060, .036), (1, .044, .026)], NEZ, 'tete', n=8, anneaux=4, devant=(0, 1, 0), sq=1.7, net=1, plume=1.4, brille=.9))
    s.os('machoire', 'tete', Hc + V3(0, -.19, .10), Hc + V3(0, -.36, .56)); j0, j1 = Hc + V3(0, -.225, .06), Hc + V3(0, -.355, .60)
    M.append(tuyau('gueule', [Hc + V3(0, -.20, .10), Hc + V3(0, -.27, .44)], [(0, .135, .09), (1, .074, .05)], GUEULE, 'tete', n=10, anneaux=3, devant=(0, 1, 0), plume=0))
    M.append(tuyau('machoire', [j0, (j0 + j1) / 2 + V3(0, -.012, 0), j1], [(0, .150, .070), (.4, .112, .056), (.85, .084, .046), (1, .058, .028)], lambda c: (c.fond(CLAIR), c.forme([(-58, -.1), (-58, 1.1), (58, 1.1), (58, -.1)], GUEULE), c.ligne([(-58, -.1), (-58, 1.1)], 9), c.ligne([(58, -.1), (58, 1.1)], 9)), 'machoire', n=14, anneaux=6, devant=(0, 1, 0), sq=2.6, net=.6, plume=1.8))
    M.append(lame('langue', [j0 + V3(0, .035, .10), (j0 + j1) / 2 + V3(0, .036, .03), j1 + V3(0, .035, -.10), j1 + V3(0, .03, -.05)], [.05, .060, .052, .012], .3, (0, 1, .3), lambda c: (c.fond('#6d3a55'), c.trait([(90, .1), (90, .8)], 8)), 'machoire', n=7, c=6, plume=1.2))
    ax = nz(m1 - m0); lm = np.linalg.norm(m1 - m0)
    for g in (1, -1):
        for u, h, r in ((.93, .125, .026), (.74, .070, .021), (.58, .085, .023), (.42, .060, .020), (.27, .050, .019)):
            w = np.interp(u, [0, .25, .55, .86, 1], [.165, .142, .116, .106, .078]); p = m0 + ax * lm * u + V3(g * w * .84, -np.interp(u, [0, .5, 1], [.066, .060, .028]), 0); M.append(cone('croc', [p, p + V3(g * .008, -h * .55, .012), p + V3(-g * .006, -h, .002)], r, GRIFFE, 'tete', n=5, plume=1., brille=.6))
        for u, h, r in ((.94, .105, .024), (.72, .060, .019), (.50, .070, .020)):
            w = np.interp(u, [0, .4, .85, 1], [.165, .118, .086, .058]); p = j0 + (j1 - j0) * u + V3(g * w * .80, .018, 0); M.append(cone('croc', [p, p + V3(g * .010, h * .55, .008), p + V3(g * .004, h, 0)], r, GRIFFE, 'machoire', n=5, plume=1., brille=.6))
        for x in (.032,): p = m1 + V3(g * x, -.030, -.005); M.append(cone('croc', [p, p + V3(0, -.035, .012), p + V3(-g * .004, -.066, .006)], .017, GRIFFE, 'tete', n=5, plume=.9, brille=.6))
        # arcades sombres
        M.append(lame('arcade', [tp(7 * g, 6, 1.02), tp(22 * g, 22, 1.10), tp(44 * g, 31, 1.13), tp(66 * g, 40, 1.24)], [.022, .046, .040, 0], .7, ('c', Hc), SOMBRE, 'tete', n=7, c=6, plume=1.6))
        # joues en pointes
        for az, el, L_, w in ((78, -8, .40, .085), (82, -36, .36, .085), (64, -62, .30, .075)): a = tp(az * g, el, .98); o = nz((a - Hc) / R); M.append(lame('joue', [a - o * .05, a + o * .10 + V3(0, .0, -.05), a + o * .22 + V3(0, -.05, -.14), a + o * L_ + V3(0, -.13, -.24)], [w * .7, w, w * .7, 0], .5, (0, .5, 1), pk, 'tete', n=7, c=6, feuille='poilc', plume=1.8))
    # ── oreilles immenses ──
    ct = [(-.115, -.06), (.105, -.06), (.158, .12), (.150, .34), (.098, .60), (.020, .86), (-.030, .66), (-.012, .55), (-.085, .50), (-.140, .28), (-.150, .10)]
    for g, S in ((1, 'G'), (-1, 'D')):
        o = tp(44 * g, 52, .95); Y = nz(V3(.52 * g, 1, -.22)); X = nz(np.cross(Y, nz(V3(.30 * g, .25, 1)))); a = chaine_os(s, 'oreille_%s' % S, [o, o + Y * .34, o + Y * .80]); chs.append(a); sou[a[0]] = dict(raide=220, amorti=9, max=.4, poids=.6); att = ('chaine', ['tete', *a]); c1 = [(x * g, y) for x, y in ct] if g > 0 else [(-x * g * .98, y * .97) for x, y in [(-.115, -.06), (.105, -.06), (.158, .12), (.150, .34), (.085, .62), (.010, .86), (-.060, .62), (-.130, .34), (-.150, .10)]]
        Z = nz(np.cross(X, Y)); plie = lambda m: (setattr(m, 'v', m.v + Z * (.55 * (((m.v - o) @ X) ** 2) / .15)[:, None] - Z * (.10 * np.clip(((m.v - o) @ Y) / .8, 0, 1) ** 2)[:, None]), setattr(m, 'n', norm_l(m.v, m.f, False)), m)[-1]
        M.append(plie(extrude('oreille', c1, .060, .020, (o, X, Y), lambda c: (c.fond(POIL), c.degrade(.0, .45, SOMBRE, 1., 0.)), att, plume=2.)))
        c2 = [(x * .70, y * .80 + .035) for x, y in c1]; M.append(plie(extrude('oreille2', c2, .022, .006, (o + Z * .036, X, Y), lambda c: (c.fond(OREILLE), c.degrade(.5, 1., '#4c2f49', 0., 1.), c.trait([(.5, .22), (.46, .6), (.5, .95)], 9)), att, plume=1.)))
        for x, l in ((-.052, .22), (.012, .30), (.070, .20)): M.append(lame('duvet', [o + X * x + Z * .07 - Y * .06, o + X * x * 1.25 + Z * .125 + Y * l * .5, o + X * x * 1.2 + Z * .115 + Y * l], [.036, .042, 0], .5, Z, CLAIR, att, n=5, c=6, plume=1.2))
    # ── crinière en pics ──
    pi('cr_a', [tp(0, 62, .98), tp(180, 88, 1.42), tp(180, 62, 2.0), tp(180, 50, 2.72)], [.10, .170, .125, 0], .5, 1)
    for g in (1, -1): S = 'G' if g > 0 else 'D'; pi('cr_b%s' % S, [tp(150 * g, 62, .98), tp(156 * g, 48, 1.42), tp(160 * g, 34, 2.05), tp(162 * g, 24, 2.85)], [.09, .165, .120, 0], .5, 1); pi('fr%s' % S, [tp(16 * g, 60, 1.0), tp(18 * g, 66, 1.22), tp(26 * g, 80, 1.42), tp(60 * g, 88, 1.72)], [.05, .080, .055, 0], .55, n=8)
    pi('fr', [tp(0, 34, 1.0), tp(0, 50, 1.20), tp(0, 66, 1.40), tp(0, 84, 1.74)], [.045, .080, .060, 0], .55, n=8)
    for g in (1, -1):
        S = 'G' if g > 0 else 'D'
        for i, (az, el, L_, up) in enumerate(((112, 30, .62, .30), (108, 2, .66, .02), (112, -26, .60, -.28))): a = tp(az * g, el, .98); o = nz(V3((a - Hc)[0], 0, 0) + V3(0, 0, -.12)); M.append(lame('eventail', [a - o * .08, a + o * L_ * .34 + V3(0, up * L_ * .10, -.03), a + o * L_ * .70 + V3(0, up * L_ * .45, -.12), a + o * L_ + V3(0, up * L_, -.24)], [.09, .125, .085, 0], .5, (0, .5, 1), pn, 'tete', n=7, c=6, feuille='cri', plume=1.9))
    # ── cou, buste ──
    M.append(tuyau('cou', [(0, sy - .20, -.02), (0, sy + .02, .12), Hc + V3(0, -.03, -.05)], [(0, .30, .28), (.5, .25, .24), (1, .22, .20)], SOMBRE, ['torse', 'cou', 'tete'], n=14, anneaux=6, lisse_chemin=1, plume=1.5, dur=.08))
    def pb(c):
        c.fond(POIL); z = [(-46, -.05), (-56, .10), (-44, .20), (-58, .30), (-42, .40), (-48, .52), (-32, .62), (-34, .76), (-18, .88), (0, .98)]; c.forme(z + [(-a, t) for a, t in z[::-1]], CLAIR); c.ligne(z + [(-a, t) for a, t in z[::-1]], 10)
        for a, t in ((-14, .30), (10, .38), (-8, .52), (12, .62), (-6, .74)): c.trait([(a - 8, t - .02), (a, t + .03), (a + 8, t - .025)], 9, lisse=False)
        for g in (1, -1):
            for a, t in ((84, .34), (100, .50), (78, .64), (130, .40), (150, .60)): c.trait([(g * a - 9, t - .025), (g * a, t + .035), (g * a + 9, t - .03)], 10, lisse=False)
        c.forme([(185, -.1), (150, .1), (164, .25), (148, .38), (166, .52), (156, .66), (180, .9), (185, .9)], SOMBRE); c.forme([(-185, -.1), (-150, .1), (-164, .25), (-148, .38), (-166, .52), (-156, .66), (-180, .9), (-185, .9)], SOMBRE)
        for i in range(3): c.trait([(16 + i * 9, .40 + i * .012), (30 + i * 9, .47 + i * .012), (40 + i * 9, .56 + i * .012)], 12, '#8e4a5e', (.1, 1, .1))
    M.append(tuyau('buste', [(0, sy + .02, -.03), (0, 2.28, -.05), (0, 1.98, -.01), (0, 1.70, .02), (0, hy - .10, -.02)], [(0, .24, .20), (.10, .44, .33), (.30, .535, .43), (.52, .43, .36), (.72, .31, .28), (.86, .34, .30), (1, .28, .24)], pb, T3, n=26, anneaux=18, sq=2.2, net=.45, plume=2., dur=.09, lisse_chemin=1))
    # poitrail en pointes claires
    for y, r, rz, A, L_, w in ((2.33, .34, .36, (-34, 0, 34), .42, .13), (2.12, .40, .41, (-50, -18, 18, 50), .40, .125), (1.90, .38, .37, (-34, 0, 34), .36, .115)): rang(M, 'poitrail', (0, y, -.01), r, rz, A, L_, w, pk, ['torse', 'colonne'], d=(0, -1, .10), feuille='poilc', plume=1.7, ep=.34, ouvre=.20)
    # dos : pics de la nuque aux reins
    for i, (y, z, l, w) in enumerate(((2.58, -.18, .74, .19), (2.34, -.32, .78, .20), (2.06, -.38, .66, .18), (1.80, -.32, .50, .15))):
        P = [(0, y + .06, z + .12), (0, y + .10, z - .16), (0, y + .02, z - .40 * l / .7), (0, y - .10, z - l)]; pi('dos%d' % i, P, [w * .7, w, w * .7, 0], .55, 1, att='torse', racine='torse' if y > 2 else 'colonne', de=(0, 1, -.4))
        for g in (1, -1):
            if i < 3: a = V3((.20 + .05 * (i == 1)) * g, y - .02, z + .06); M.append(lame('dosl', [a + V3(-.03 * g, .02, .10), a + V3(.07 * g, .06, -.12), a + V3(.13 * g, -.02, -.32), a + V3(.20 * g, -.16, -.56)], [w * .6, w * .82, w * .55, 0], .5, (.7 * g, .7, -.4), pn, 'torse' if y > 2 else 'colonne', n=8, feuille='cri', plume=2.))
    # ── col déchiré ──
    dent = lambda a: -.15 + .15 * np.abs(((a / 24) % 2) - 1) * 2 * (.6 + .4 * np.sin(a * 3.1))
    def pc(c):
        c.fond(COL); c.degrade(.35, 1., COL2, 0., 1.); c.ligne([(0, .12), (360, .12)], 9); c.cotes(.0, .10, 60, 6, ENCRE, 0)
        for a in (60, 110, 150, 205, 250, 305): c.trait([(a, .2), (a + 8, .55), (a - 2, .9)], 12)
        for a, t in ((85, .5), (228, .45), (285, .6)): c.forme([(a - 5, t), (a, t - .07), (a + 6, t + .02), (a + 1, t + .08)], ENCRE); c.ligne([(a - 9, t - .06), (a + 9, t - .08)], 7, BANDE); c.ligne([(a - 9, t + .08), (a + 10, t + .06)], 7, BANDE)
    M.append(ouvert('col', [(sy + .13, .30, .27, .06, 14), (sy + .02, .32, .31, .03, 18), (sy - .10, .50, .41, -.02, 20), (sy - .24, .66, .50, -.03, 24)], .030, pc, ['torse', 'cou', 'epaule_G', 'epaule_D'], n=30, bas=dent, anneaux=8, plume=1.8, dur=.07))
    for g in (1, -1): M.append(extrude('revers', [(-.02, .10), (.13, .16), (.20, -.02), (.10, -.26), (.05, -.10)] if g > 0 else [(.02, .10), (-.13, .16), (-.20, -.02), (-.13, -.20), (-.04, -.12)], .030, .008, ((.13 * g, sy + .03, .365), (1, 0, -.35 * g), (0, 1, -.30)), lambda c: (c.fond(COL), c.trait([(.2, .2), (.5, .5), (.5, .9)], 10)), 'torse', plume=1.6, feuille='rev%d' % g))
    # ── bras ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; no = V3(math.sin(ANG), math.cos(ANG), 0)
    def pa(c):
        c.fond(POIL); c.degrade(.58, 1., SOMBRE, 0., 1.)
        for A, t in ((-20, .22), (30, .30), (80, .20), (-70, .34), (120, .30), (170, .22), (10, .60), (70, .66), (140, .60), (-120, .62)): c.trait([(A - 13, t - .022), (A, t + .03), (A + 13, t - .025)], 10, lisse=False)
    m = tuyau('bras_G', [a - d * .16 + V3(0, .02, 0), a, b, w + d * .02], [(0, .15, .17), (.12, .220, .235), (.28, .200, .205), (.50, .135, .140), (.62, .160, .165), (.82, .185, .185), (1, .115, .115)], pa, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=16, anneaux=14, net=.5, dur=.07, plume=2.); M += [m, miroite(m)]
    B = []; rang(B, 'epaule', a + d * .02, .20, .22, (-70, -20, 30, 80, 130), (.50, .42), .125, pn, ['epaule_G', 'bras_G'], d=nz(d + no * .10), X=no, Z=(0, 0, 1), feuille='cri', plume=1.9, ouvre=.42)
    rang(B, 'coude', b - d * .10, .12, .13, (90, 150, 210, -150 + 360), .42, .095, pn, ['bras_G', 'avant_G'], d=nz(-d * .35 + no * .2 + V3(0, 0, -1)), X=no, feuille='cri', plume=1.8)
    rang(B, 'poignet', b + d * .24, .165, .165, np.arange(7) * 360 / 7, (.44, .38), .115, pp, ['avant_G'], d=d, X=no, feuille='poil', plume=1.8, ouvre=.42)
    M += B + [miroite(q) for q in B]
    for g in 'GD': M += patte(s, g, PATTE, GRIFFE, doigts=3, taille=1.08, Lg=.72, plume=1.7, gros=1.18)
    # bandage au bras droit
    q = lambda u: b + d * u
    for u, t in ((.0, .2), (.075, -.15), (.14, .1)): P = [q(u) + no * math.cos(z) * .172 + V3(0, 0, 1) * math.sin(z) * .176 + d * .03 * math.sin(z + t * 9) for z in np.linspace(0, 2 * math.pi, 15)]; r = sangle('bandeb', P, [nz(p - q(u)) for p in P], .042, .020, lambda c: (c.fond(BANDE), c.ligne([(.5, 0), (.45, 1)], 5), c.trait([(.1, .2), (.9, .3)], 5), c.trait([(.1, .7), (.9, .62)], 5)), ['bras_G', 'avant_G'], ferme=True, plume=1.2, dur=.07); M.append(miroite(r))
    # ── bandages du visage ──
    def pd(c): c.fond(BANDE); c.ligne([(.5, 0), (.40, .3), (.58, .6), (.5, 1)], 5); [c.trait([(.02, x), (.5, x + .012), (.98, x - .01)], 5) for x in (.12, .33, .52, .71, .88)]
    for n_, h, w_, k in (((.12, 1, .30), .165, .046, 1.05), ((-.26, 1, .16), .172, .042, 1.07)): P, N = tour(Hc, R, n_, h, k); M.append(sangle('bande', P, N, w_, .018, pd, 'tete', ferme=True, plume=1.3))
    for u, i_ in ((.40, .02), (.55, -.02)): C_ = m0 + ax * lm * u + V3(0, 0, 0); r0 = np.interp(u, [0, .25, .55, .86], [.165, .142, .116, .106]) + .012; r1 = np.interp(u, [0, .25, .55, .86], [.105, .098, .088, .084]) + .014; P = [C_ + V3(*(lambda x, z: (x, z, 0))(*ellipse(z, r0, r1, 2.7))) + ax * i_ * math.sin(math.radians(z)) * 1.4 for z in np.linspace(-118, 118, 13)]; M.append(sangle('bandem', P, [nz(p - C_) for p in P], .038, .016, pd, 'tete', plume=1.2))
    o = tp(-128, 22, 1.10); P = [o, o + V3(-.12, -.10, -.14), o + V3(-.18, -.34, -.20), o + V3(-.30, -.55, -.16), o + V3(-.28, -.78, -.22)]; a_ = chaine_os(s, 'bandage', P[1:]); chs.append(a_); sou[a_[0]] = dict(raide=40, amorti=4, max=.8, poids=.8); M.append(sangle('boutb', P, (-.8, .2, -.5), [.045, .045, .04, .045, .02], .014, pd, ('chaine', ['tete', *a_]), m=11, plume=1.3))
    # ── jambes ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pj(c):
        c.fond(POIL); c.degrade(.55, .95, SOMBRE, 0., 1.)
        for A, t in ((0, .18), (50, .26), (100, .16), (150, .28), (-150, .2), (-60, .3), (20, .38), (80, .44), (140, .46)): c.trait([(A - 12, t - .02), (A, t + .028), (A + 12, t - .022)], 10, lisse=False)
    m = tuyau('jambe_G', [h + V3(.0, .16, -.02), h + V3(.03, -.10, 0), k + V3(.02, 0, .02), an + V3(.01, .02, -.01)], [(0, .18, .23), (.16, .245, .285), (.36, .200, .225), (.52, .140, .160), (.66, .125, .140, 0, -.04), (.82, .098, .110, 0, -.06), (1, .110, .115)], pj, ['bassin', 'cuisse_G', 'jambe_G'], n=18, anneaux=16, sq=2.2, net=.5, dur=.07, plume=2.); m.v[:, 0] = np.maximum(m.v[:, 0], .012); M += [m, miroite(m)]
    B = []; rang(B, 'cuisse', h + V3(.04, -.12, -.01), .215, .255, (50, 100, 150), (.46, .40), .135, pp, ['cuisse_G'], d=(.12, -1, -.05), feuille='poil', plume=1.8, ouvre=.30); rang(B, 'genou', k + V3(.02, .02, .02), .13, .15, (20, 80, 200, 150), .34, .10, pn, ['cuisse_G', 'jambe_G'], d=(.1, -1, -.2), feuille='cri', plume=1.8, ouvre=.35); rang(B, 'botte', an + V3(.01, .30, -.05), .095, .105, (0, 60, 120, 180, 240, 300), (.30, .26), .095, pn, ['jambe_G'], feuille='cri', plume=1.7, ouvre=.40); M += B + [miroite(q) for q in B]
    M += rang([], 'hanche', (0, hy + .16, 0), .30, .27, (30, 75, 120, -30, -75, -120), (.44, .38), .135, pp, ['bassin', 'colonne'], feuille='poil', plume=1.8, ouvre=.30)
    # pieds
    x0 = an[0] + .01; B = [tuyau('pied', [(x0, .115, an[2] - .14), (x0, .13, an[2] + .06), (x0 + .01, .085, an[2] + .30)], [(0, .085, .080), (.35, .125, .115), (.8, .150, .085), (1, .125, .060)], PATTE, ['pied_G', 'orteil_G'], n=12, anneaux=6, devant=(0, 1, 0), sq=2.6, net=.6, plume=1.7, dur=.03)]
    for x in (-.088, 0, .088): p = V3(x0 + .01 + x, .066, an[2] + .31 - abs(x) * .4); B.append(boule('orteil', p, (.058, .062, .090), PATTE, 'orteil_G', n=9, m=7, plume=1.4)); B.append(cone('griffe', [p + V3(0, .012, .05), p + V3(x * .15, .030, .13), p + V3(x * .25, -.052, .215)], .034, GRIFFE, 'orteil_G', n=6, plume=1.1, brille=.5))
    B.append(cone('ergot', [V3(x0 + .09, .17, an[2] - .02), V3(x0 + .17, .17, an[2] + .05), V3(x0 + .19, .10, an[2] + .10)], .028, GRIFFE, 'pied_G', n=5, plume=1.)); M += B + [miroite(q) for q in B]
    # ── queue ──
    P = [V3(0, hy + .02, -.18), V3(0, hy - .14, -.50), V3(0, 1.02, -.80), V3(0, .82, -1.14), V3(0, .84, -1.52), V3(0, 1.06, -1.86)]; Q = coupe_os(P, 5); a_ = chaine_os(s, 'queue', Q, 'bassin'); chs.append(a_); sou[a_[0]] = dict(raide=90, amorti=6, max=.45, poids=.35); att = ('chaine', ['bassin', *a_])
    def pq(c): c.fond(POIL); c.degrade(.62, .86, SOMBRE, 0., 1.); [c.trait([(A - 14, t - .02), (A, t + .03), (A + 14, t - .022)], 10, lisse=False) for A, t in ((0, .3), (70, .38), (140, .3), (-140, .4), (-70, .3), (30, .52), (110, .56), (-110, .55), (-30, .6), (180, .5))]
    M.append(tuyau('queue', P, [(0, .10, .10), (.18, .15, .15), (.45, .225, .215), (.68, .235, .22), (.86, .14, .13), (1, .01, .01)], pq, att, n=14, anneaux=14, lisse_chemin=1, net=.3, plume=2., devant=(0, 1, 0)))
    for u, r, ang, l in ((.34, .19, (40, 140, 220, 320), .44), (.54, .21, (0, 90, 180, 270), .50), (.72, .19, (45, 135, 225, 315), .52)):
        C_ = le_long(P, [u])[0][0]; T = nz(le_long(P, [min(1, u + .03)])[0][0] - C_); X = V3(1, 0, 0); Z = np.cross(X, T); rang(M, 'queuep', C_, r, r, ang, l, .13, pp if u < .6 else pn, att, d=T, X=X, Z=Z, feuille='poil' if u < .6 else 'cri', plume=1.8, ouvre=.34)
    # ── pioche : manche d'os, tête de fer ──
    gp = s.P['main_D'] + V3(-d[0], d[1], 0) * s.main * .92 + V3(.02, -.03, 0); A = nz(V3(-.10, -.10, 1)); s.os('pioche', 'main_D', gp, gp + A * .5); dR = nz(V3(-d[0], d[1], 0)); dR = nz(dR - A * (dR @ A)); K = np.cross(A, dR); p0, p1 = gp - A * .62, gp + A * 1.35
    M.append(tuyau('manche', [p0, p0 + A * .7 + K * .02, p0 + A * 1.3 - K * .015, p1], [(0, .050, .048), (.05, .072, .066), (.12, .046, .044), (.45, .041, .040), (.70, .047, .045), (.92, .044, .042), (1, .062, .058)], lambda c: (c.fond(OSS), [c.trait([(z, .16 + i * .13), (z + 16, .22 + i * .13), (z + 6, .27 + i * .13)], 8, '#8d7f78') for i, z in enumerate((-60, 40, 140, -120, 10))]), 'pioche', n=9, anneaux=12, net=.4, lisse_chemin=1, plume=1.7))
    for q_ in (1, -1): M.append(boule('noeudos', p0 - A * .015 + K * q_ * .050, (.062, .062, .062), OSS, 'pioche', n=9, m=7, plume=1.6))
    for i in range(4): c_ = p1 - A * (.25 - i * .055); M.append(tuyau('lien', [c_ - A * .026 + K * .01, c_ + A * .026 - K * .01], [(0, .058, .056), (.5, .066, .064), (1, .058, .056)], COL, 'pioche', n=9, anneaux=3, plume=1.1, devant=dR))
    pt_ = [(-.80, -.34), (-.66, -.14), (-.42, .015), (-.14, .085), (.14, .085), (.40, .03), (.62, -.10), (.72, -.24), (.60, -.20), (.38, -.085), (.12, -.055), (-.12, -.055), (-.40, -.10), (-.62, -.22)]
    M.append(extrude('fer', [(x, y + .0) for x, y in pt_], .105, .034, (p1 - A * .02, dR, A), lambda c: (c.fond(FER), c.forme([(0, .5), (.2, .2), (.45, .02), (.75, .1), (1, .5), (1, -.2), (0, -.2)], '#a5aec4', True), c.trait([(.12, .55), (.3, .30), (.46, .24)], 9), c.trait([(.60, .22), (.78, .34)], 8), [c.trait([(x, .2), (x + .02, .34)], 7) for x in (.3, .68)]), 'pioche', plume=1.8, brille=.8)); M.append(tuyau('oeillet', [p1 - A * .10, p1 + A * .11], [(0, .085, .078), (.2, .095, .090), (.8, .095, .090), (1, .080, .075)], FER2, 'pioche', n=8, anneaux=4, devant=dR, sq=3, net=1, plume=1.6, brille=.6))
    V_ = dict(trait=ENCRE, peau=POIL, oeil=dict(x=.225, y=.490, l=.158, h=.150, iris='#dfe8ff', pupille='#262b45', forme='croix', rx=.70, ry=.92, blanc='#eef3ff', repos=.70, queue=.05, inc=.05, t=.016, pli=0, vers=.02, rot=-.50), base=dict(c=0), bouche=dict(y=.9, l=.05, t=.01, non=1))
    return s, M, dict(nom='Werewolf', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=3.3)
