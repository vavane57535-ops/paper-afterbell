"""Anki, le parieur des Abysses : ombre au rictus de crocs, une seule pupille blanche, visage fêlé d'argent, blouse claire à longs pans, griffes, dés et boules de loto."""
from renfort import *
ENCRE = '#0b0a14'; OMBRE, OMBRE2, BLOUSE, PLI, DOUBL, ARG, ARG2, CHEV, NOIR, MENTHE = '#1c1a2c', '#121020', '#dfe4f2', '#aab0cc', '#2a2740', '#e6ecf6', '#98a2ba', '#201d33', '#17152280'[:7], '#63c79a'
def eclat(A, nom, o, v, l, w, att, tourne=0., **k):
    """Éclat d'argent taillé à facettes, le long de v."""
    v = nz(V3(v)); X = nz(np.cross(v, (.3, .2, 1))); Z = np.cross(X, v); X = X * math.cos(tourne) + Z * math.sin(tourne); return tuyau(nom, [V3(o) - v * l * .35, V3(o), V3(o) + v * l], [(0, .0008, .0008), (.26, w, w * .55), (.34, w * .92, w * .5), (1, .0008, .0008)], lambda c: (c.fond(ARG), c.forme([(-180, 0), (-90, 0), (-90, 1), (-180, 1)], ARG2), c.forme([(0, 0), (90, 0), (90, 1), (0, 1)], '#c2cbdd')), att, n=4, anneaux=2, net=1, feuille='eclat', brille=.95, **{'plume': .7, **k})
def fabrique():
    A = Atelier(H=1.80, tete=.345, epaule=.138, hanche=.080, jambe=.505, bras=.262, avant=.250, main=.105, pied=.20, cou=.055); s, ny, hy, sy, d = A.s, A.ny, A.hy, A.sy, A.d
    A.tete((.172, .172, .164), OMBRE, menton=.22, lueur=.16, plume=1.1); Hc, R, tp = A.Hc, A.R, A.tp; A.cou(.044, OMBRE, .054)
    # ── cheveux : éventail de pointes dressées, bouts d'argent ──
    def pc(c): c.fond(CHEV); c.degrade(.62, 1., ARG2, 0., 1.); c.degrade(.84, 1., ARG, 0., 1.); c.trait([(58, .06), (68, .42), (84, .93)], 5, ENCRE, (.1, 1, .8, .1)); c.trait([(120, .16), (110, .55), (96, .9)], 4.4, ENCRE, (.05, 1, .1)); c.trait([(92, .1), (92, .5)], 3.4, '#4a4668', (.05, 1, .05))
    A.calotte(CHEV, e=(1.10, 1.09, 1.12), front=.30, n=24, m=14)
    E = [((0, 66), (4, 84, 1.36), (175, 84, 1.86), (172, 80, 2.55), .098), ((34, 60), (50, 72, 1.36), (66, 72, 1.80), (70, 74, 2.42), .092), ((-34, 60), (-54, 70, 1.36), (-72, 68, 1.86), (-76, 66, 2.70), .096), ((70, 44), (82, 48, 1.36), (92, 46, 1.82), (94, 46, 2.50), .092), ((-70, 44), (-84, 44, 1.36), (-96, 40, 1.80), (-100, 36, 2.35), .090), ((96, 20), (104, 20, 1.34), (112, 14, 1.76), (116, 10, 2.40), .084), ((-96, 20), (-106, 16, 1.34), (-116, 8, 1.72), (-120, 0, 2.20), .080), ((180, 62), (180, 58, 1.42), (180, 50, 1.90), (178, 46, 2.65), .112), ((140, 30), (142, 26, 1.40), (146, 16, 1.86), (148, 8, 2.45), .100), ((-140, 30), (-142, 24, 1.40), (-148, 12, 1.84), (-150, 4, 2.40), .100), ((180, 8), (180, -4, 1.36), (180, -22, 1.76), (180, -34, 2.30), .100)]
    for i, (a0, p1, p2, p3, w) in enumerate(E): A.meche(f'p{i}', [tp(*a0, 1.0), tp(*p1), tp(*p2), tp(*p3)], [w * .7, w, w * .66, 0], pc, .46, 9, 2, raide=190, amorti=10, max=.30, poids=.4)
    for i, (P, w) in enumerate((([tp(-6, 74, 1.05), tp(-22, 50, 1.22), tp(-30, 24, 1.26), tp(-22, 2, 1.18)], .058), ([tp(8, 74, 1.05), tp(12, 48, 1.21), tp(8, 26, 1.22), tp(2, 12, 1.16)], .044), ([tp(24, 72, 1.05), tp(40, 48, 1.22), tp(54, 30, 1.26), tp(66, 30, 1.60)], .054), ([tp(-40, 66, 1.05), tp(-56, 38, 1.22), tp(-64, 8, 1.26), tp(-58, -20, 1.26)], .054), ([tp(70, 40, 1.05), tp(76, 10, 1.22), tp(74, -18, 1.26), tp(64, -44, 1.34)], .046), ([tp(-76, 40, 1.05), tp(-80, 6, 1.22), tp(-78, -26, 1.28), tp(-70, -52, 1.44)], .044))): A.meche(f'fr{i}', P, [w * .7, w, w * .7, 0], pc, .34, 9)
    # ── fêlure d'argent plantée à la place de l'œil droit ──
    for i, (az, el, v, l, w) in enumerate(((-27, 6, (-.10, .55, .9), .085, .024), (-34, -4, (-.60, .05, .8), .070, .020), (-20, -2, (.10, -.30, 1.), .055, .016), (-30, 14, (-.5, .75, .5), .060, .017))): A.aj(eclat(A, f'ecl{i}', tp(az, el, .99), v, l, w, 'tete', i * .7))
    for i, (az, w) in enumerate(((-88, .013),)): pass
    # dés en boucle d'oreille
    for g in (1, -1):
        o = tp(92 * g, -22, 1.10); l = A.chaine(f'de{"GD"[g < 0]}_', 'tete', [o, o + V3(g * .012, -.085, 0)], 1, raide=60, amorti=3, max=.9, poids=1.); e = .026; q = o + V3(g * .012, -.095, 0); X, Y = nz(V3(1, .25 * g, .35)), nz(V3(-.25 * g, 1, .1)); Y = nz(Y - X * (X @ Y)); A.aj(fil('chainette', [o, q], .004, ARG2, l[0], n=4, anneaux=2))
        def pde(c): c.fond(BLOUSE); [c.forme(cercle(x, y, .10, 8), ENCRE) for x, y in ((.28, .28), (.72, .28), (.5, .5), (.28, .72), (.72, .72))]
        A.aj(extrude('de', [(-e, -e), (e, -e), (e, e), (-e, e)], e * 2, .005, (q, X, Y), pde, l[0], plume=.7, brille=.5))
    # ── chemise sombre, gilet à losanges, cravate-lacet ──
    def pb(c):
        c.fond(OMBRE2); c.forme([(-30, -.02), (30, -.02), (16, .34), (24, 1.02), (-24, 1.02), (-16, .34)], '#343050', trait=4)
        for i in range(5): y = .40 + i * .13; c.forme([(0, y - .045), (9, y), (0, y + .045), (-9, y)], ARG if i % 2 == 0 else MENTHE, trait=3)
        c.trait([(-30, 0), (-16, .34), (-24, 1.)], 4); c.trait([(30, 0), (16, .34), (24, 1.)], 4)
    A.aj(tuyau('buste', [(0, sy + .015, -.012), (0, hy + .02, 0)], [(0, .056, .054), (.08, .108, .074), (.22, .130, .088), (.50, .116, .088), (.72, .104, .082), (1, .112, .090)], pb, ['bassin', 'colonne', 'torse'], n=20, anneaux=11, sq=2.3, net=.3, dur=.05))
    A.aj(tuyau('hanches', [(0, hy + .06, 0), (0, hy - .07, 0)], [(0, .112, .092), (.5, .118, .096), (1, .07, .075)], OMBRE2, 'bassin', n=16, anneaux=4, net=.5, plume=.5))
    for g in (1, -1): A.aj(lame('noeud', [V3(0, sy - .022, .076), V3(g * .040, sy - .010, .088), V3(g * .088, sy - .030, .080)], [.012, .030, .036], .4, (0, .1, 1), lambda c: (c.fond(MENTHE), c.trait([(90, .1), (96, .8)], 4, ENCRE)), 'torse', n=6, c=6, feuille='papillon', plume=.8))
    A.aj(boule('noeud_c', (0, sy - .022, .090), (.016, .018, .013), '#3f8a68', 'torse', n=8, m=6, plume=.7))
    # ── blouse : épaules carrées, col à revers, pans immenses en pointe ──
    def revers(c, X, k=1.): return None
    y0 = sy - .004; Sv = etage([0, .05, .13, .30, .60, 1.], [.070, .124, .156, .152, .128, .140], [.064, .092, .108, .114, .104, .112])
    def V1(a, t): q = np.radians(a); X, Z = Sv(t); sq = 2.5; r = (np.abs(np.sin(q)) ** sq + np.abs(np.cos(q)) ** sq) ** (-1 / sq); return np.stack([np.sin(q) * X * r, y0 + (hy + .10 - y0) * t, np.cos(q) * Z * r - .006], -1)
    def V1o(a, t): ou = np.interp(t, [0, .12, .5, 1], [44, 34, 24, 26]); f = (np.asarray(a) - 180) / 180.; return V1(180 + f * (180 - ou), t)
    def pv(c):
        c.fond(BLOUSE)
        for g in (0, 1): X = lambda q: 360 - q if g else q; c.forme([(X(-2), -.02), (X(36), -.02), (X(40), .16), (X(26), .20), (X(30), .27), (X(-2), .62)], '#c9cfe4', trait=5); c.trait([(X(62), .14), (X(56), .4), (X(60), .96)], 4.6, PLI); c.forme([(X(44), .46), (X(84), .44), (X(84), .50), (X(44), .52)], '#c9cfe4', trait=4)
        c.trait([(180, .06), (178, .98)], 4, PLI); c.trait([(146, .3), (152, .9)], 5, PLI); c.trait([(214, .3), (208, .9)], 5, PLI)
        c.trait([(118, .50), (140, .44), (150, .52)], 4.4, ENCRE); c.trait([(70, .62), (96, .70), (110, .64)], 4.4, ENCRE); c.trait([(290, .62), (262, .72), (246, .66)], 4.4, ENCRE)
        for i, (x, y) in enumerate(((286, .30), (300, .34), (292, .39))): c.forme([(x, y - .035), (x + 5, y + .01), (x, y + .045), (x - 5, y)], ARG2, trait=2.4)
    A.aj(nappe('blouse', V1o, 0, 360, 34, 10, .010, pv, ['bassin', 'colonne', 'torse'], DOUBL, dur=.05, dens=.8))
    S0 = cloche(hy + .115, .30, (.140, .330), (.112, .290), 1.35, 12, .022, bas=lambda a: -.16 * (.5 - .5 * np.cos(np.radians(a))) ** 3 + .10 * np.cos(np.radians(a)), dents=6, dh=.20, dz=-.10)
    def S(a, t): ou = np.interp(t, [0, 1], [26, 40]); f = (np.asarray(a) - 180) / 180.; return S0(180 + f * (180 - ou), t)
    L = A.pans('bl', S, (10, 60, 110, 158, 202, 250, 300, 350), (.10, .42, .72, 1.), 3, lambda a: 'bassin' if 125 < a < 235 else ('cuisse_G' if a < 180 else 'cuisse_D'), raide=46, amorti=5.5, max=.7, poids=.9)
    def pp(c):
        c.fond(BLOUSE); c.degrade(.0, .16, '#b8bed6', .8, 0)
        for i in range(12): q = 15 + i * 30; c.trait([(q, .02), (q + (4 if i % 2 else -4), .45), (q, .92)], 7 if i % 2 else 5, ENCRE if i % 2 else PLI, (.15, 1, .3))
        for i, q in enumerate(range(24, 360, 48)): c.forme([(q, .60), (q + 6, .665), (q, .73), (q - 6, .665)], (ARG2, DOUBL)[i % 2], trait=3)
        c.ligne([(0, .0), (0, 1)], 8, PLI); c.ligne([(360, .0), (360, 1)], 8, PLI)
    def pdb(c): c.fond(DOUBL); [c.forme([(q, y - .06), (q + 7.5, y), (q, y + .06), (q - 7.5, y)], '#3b3759') for i, y in enumerate(np.arange(.05, 1.1, .12)) for q in range(0 if i % 2 else 8, 365, 15)]
    A.aj(nappe('pans', S, 0, 360, 60, 8, .009, pp, ['bassin', 'colonne', *L], pdb, dur=.05, dens=.5))
    A.aj(tuyau('martingale', [(0, hy + .145, 0), (0, hy + .095, 0)], [(0, .140, .116), (.2, .148, .124), (.8, .150, .126), (1, .142, .118)], lambda c: (c.fond(NOIR), c.ligne([(-180, .5), (180, .5)], 3, ARG2), *[c.forme(cercle(q, .5, 3, 10, .13), ARG) for q in range(-170, 180, 20)]), ['bassin', 'colonne'], n=22, anneaux=4, sq=2.4, net=1, plume=.8))
    # boules de loto pendues à la ceinture
    for i, (x, l_, col, n_) in enumerate(((-.050, .115, MENTHE, 0), (-.112, .165, ARG, 1), (.092, .13, '#c9cfe4', 2))):
        o = V3(x, hy + .100, .118 - abs(x) * .35); q = o + V3(x * .15, -l_, .022); l = A.chaine(f'lo{i}_', 'bassin', [o, q], 1, raide=34, amorti=3, max=.9, poids=1.4)
        def pbo(c, col=col, n_=n_): c.fond(col); c.forme(cercle(0, .5, 46, 16, .24), '#ffffff', trait=3); c.trait([[(-10, .40), (4, .36), (2, .62)], [(-14, .42), (8, .38), (-10, .60), (14, .62)], [(-12, .38), (10, .42), (-6, .50), (10, .56), (-12, .63)]][n_], 6, ENCRE, (1, 1, 1), lisse=False)
        A.aj(fil('chainette', [o, q], .0045, ARG2, l[0], n=4, anneaux=2), boule('boule', q, .036, pbo, l[0], n=14, m=9, plume=.8, brille=.6, feuille=f'loto{i}'))
    # ── manches évasées, griffes d'argent ──
    a, b, w = A.P('bras_G'), A.P('avant_G'), A.P('main_G')
    def pm(c):
        c.fond(BLOUSE); c.trait([(-40, .44), (-6, .48), (30, .45)], 5); c.trait([(-20, .53), (14, .56)], 4); c.trait([(130, .46), (170, .50)], 4.4); c.trait([(88, .1), (94, .4), (88, .8)], 5, PLI); c.trait([(-40, .72), (-20, .80), (-34, .9)], 4.4); c.trait([(30, .70), (44, .82)], 4.4); c.ligne([(-180, .955), (180, .955)], 7, NOIR)
    m = tuyau('manche_G', [a - d * .050 + [0, .008, 0], a, b, w - d * .020], [(0, .050, .052), (.08, .072, .070), (.25, .064, .062), (.46, .052, .052), (.54, .058, .058), (.78, .076, .080), (1, .108, .116)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=16, anneaux=15, net=.45, dur=.022, bouts=(True, False)); A.duo(m)
    q = m.v[m.uv[:, 1] > .5].copy(); k = (m.uv[m.f][:, :, 1] > .5).all(1); f = m.f[k][:, ::-1]; ix = np.unique(f); r_ = np.zeros(len(m.v), int); r_[ix] = np.arange(len(ix)); ax = a + (w - a) * (((m.v[ix] - a) @ (w - a)) / ((w - a) @ (w - a)))[:, None]; v = ax + (m.v[ix] - ax) * .94; A.duo(Morceau('creux_G', v, r_[f], None, None, None, OMBRE2, ['bras_G', 'avant_G'], plume=0, ao=.5))
    A.duo(tuyau('avant_nu_G', [b, w + d * .012], [(0, .036, .036), (1, .026, .028)], OMBRE, 'avant_G', n=9, anneaux=3, plume=.6)); A.duo(griffes(A, OMBRE, ARG, r=.0112, g=1.0, k=1.05, brille=1.))
    for i, (t, l_, w_) in enumerate(((.10, .16, .034), (.30, .12, .027), (-.08, .13, .028))): A.aj(eclat(A, f'epa{i}', (a + d * t * .6) * [-1, 1, 1] + V3(-.028, .050, -.01), (-.75 + i * .1, .75 - i * .22, -.25 + .2 * i), l_, w_, ['epaule_D', 'bras_D'], i))
    # éclats qui flottent derrière lui
    for i, (x, y, z, l_, w_) in enumerate(((-.40, sy + .10, -.22, .13, .030), (-.34, sy + .32, -.30, .10, .024), (.42, sy + .06, -.24, .11, .026), (.36, sy + .34, -.30, .14, .032), (-.52, sy - .16, -.20, .09, .021), (.54, sy - .20, -.22, .08, .020))): o = V3(x, y, z); l = A.chaine(f'ef{i}_', 'torse', [o * .55 + V3(0, sy - .1, -.1) * .45, o], 1, raide=26, amorti=2.6, max=.8, poids=0.); A.aj(eclat(A, f'ef{i}', o, (x * .5, .9, -.1), l_, w_, l[0], i * 1.3))
    # ── jambes ──
    h, k, an = A.P('cuisse_G'), A.P('jambe_G'), A.P('pied_G'); m = tuyau('jambe_G', [h + [-.004, .04, 0], k + [.004, 0, .004], an + [0, .06, 0]], [(0, .076, .088), (.3, .068, .074), (.5, .052, .056), (.62, .056, .062), (1, .036, .040)], lambda c: (c.fond(OMBRE2), c.trait([(-34, .46), (0, .50), (34, .46)], 4, '#4a4668'), c.trait([(-20, .56), (16, .58)], 4, '#4a4668'), c.trait([(88, .1), (92, .9)], 4, '#4a4668')), ['bassin', 'cuisse_G', 'jambe_G'], n=13, anneaux=11, net=.3, dur=.03); m.v[:, 0] = np.maximum(m.v[:, 0], .005); A.duo(m)
    A.duo(soulier(A, lambda c: (c.fond(OMBRE2), c.forme([(-50, .62), (0, .56), (50, .62), (60, 1.05), (-60, 1.05)], ARG, trait=4), c.ligne([(-180, .05), (180, .05)], 4, ARG2), *[c.ligne([(-24, t), (24, t + .03)], 4, ARG) for t in (.14, .24, .34)]), haut=.19, L=.29, l=.048, tal=.02, brille=.5), tuyau('talon_G', [V3(an[0], .055, an[2] - .03), V3(an[0], 0, an[2] - .036)], [(0, .028, .032), (1, .022, .024)], ARG2, 'pied_G', n=8, anneaux=2))
    q = lambda x, y: (.5 - x, .5 + y); fe = [dict(f='ligne', p=[q(*z) for z in L_], col=ARG, l=l_) for L_, l_ in (([(.20, .06), (.23, .15), (.17, .22), (.24, .33), (.20, .42)], .014), ([(.24, -.02), (.33, .05), (.36, .16)], .011), ([(.18, -.06), (.13, -.17), (.17, -.28)], .012), ([(.23, .15), (.31, .20)], .008), ([(.17, .22), (.10, .25)], .008), ([(.14, .0), (.07, .02), (.03, -.04)], .009))]
    V_ = dict(trait='#c9d2e6', peau=OMBRE, oeil=dict(x=.196, y=.490, l=.158, h=.160, t=.013, trait='#c9d2e6', blanc='#050409', iris='#ffffff', pupille='#ffffff', rx=.27, ry=.36, repos=.80, queue=-.16, inc=.12, pli=0, ombre=0), oeilD=dict(non=1), base=dict(c=1.5, w=1.35, o=.34, dx=.18), marques=fe, bouche=dict(y=.735, l=.170, t=.014, crocs=1.0, fond='#06040c', langue='#3a3658', dents='#eef2fb'))
    return A.fin('Anki', V_, ENCRE, '#8d8bb8')
