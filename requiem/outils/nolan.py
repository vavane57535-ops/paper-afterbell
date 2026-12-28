"""Nolan : garçon-chat en doudoune jaune beaucoup trop grande, bonnet violet percé par ses oreilles, queue rayée, gros sac à dos, moufles et bottes de neige."""
from ski import *
ENCRE = '#1b1424'; PEAU, POIL, POIL2, POIL3, ROSE, CREME, CREME2, DOU, DOU2, DOU3, BON, BON2, BON3, SAC, SAC2, SAC3, PANT, PANT2, OR = '#efdfe0', '#3a3140', '#241d2c', '#77687c', '#c98592', '#efe7ee', '#bfb2c8', '#dfa03a', '#b3702c', '#f3c56a', '#5f4d86', '#43366a', '#8a77b4', '#9c4450', '#6b2c3e', '#c46a6e', '#454058', '#322d44', '#e8c04a'
def fabrique():
    s = rig(H=1.52, tete=.345, epaule=.118, hanche=.080, jambe=.440, bras=.185, avant=.180, main=.080, pied=.19, cou=.030); M = []; hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .166, -.002); R = V3(.186, .170, .174); tp = sur(Hc, R); chs = []; sou = {}
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=60, amorti=6, max=.6, poids=1.5) | o; return ('chaine', [pere, *a])
    M.append(boule_tete(s, Hc, R, PEAU, joue=.05, n=26, m=17)); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .05, -.012)], [(0, .046, .046), (1, .054, .05)], PEAU, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=.6))
    # ── cheveux en bataille ──
    def ph(c):
        c.fond(POIL); c.degrade(.0, .3, POIL2, .8, 0.); c.degrade(.62, 1., POIL3, 0., .75)
        for a, e in ((50, 4.), (90, 5.2), (132, 3.6)): c.trait([(a, .10), (a + (90 - a) * .3, .55), (90 + (a - 90) * .25, .94)], e, ENCRE, (.2, 1, .1))
        c.trait([(262, .1), (270, .5), (270, .9)], 4.6, ENCRE)
    M.append(calotte(Hc, R, POIL, k=1.06, front=.32)); f_ = ('c', Hc - V3(0, .06, .02))
    def me(nom, P, w, ep=.42, k=0, n=9, i0=1, fin=f_, net=0, **o): M.append(lame(nom, P, w, ep, fin, ph, chaine(nom, P[i0:], k, **o) if k else 'tete', n=n, feuille='cheveux', net=net))
    me('fr0', [tp(2, 60, 1.06), tp(-6, 42, 1.20), tp(-16, 26, 1.22), tp(-14, 6, 1.16)], [.05, .070, .050, 0], .36)
    me('fr1', [tp(18, 60, 1.06), tp(24, 42, 1.20), tp(22, 26, 1.21), tp(10, 10, 1.15)], [.05, .064, .046, 0], .36)
    me('fr2', [tp(42, 56, 1.06), tp(50, 36, 1.20), tp(56, 16, 1.23), tp(48, -8, 1.17)], [.045, .062, .048, 0], .36)
    me('fr3', [tp(-32, 58, 1.06), tp(-44, 38, 1.21), tp(-54, 18, 1.24), tp(-52, -8, 1.17)], [.045, .064, .048, 0], .36)
    for g, S in ((1, 'G'), (-1, 'D')):
        me('jo' + S, [tp(74 * g, 26, 1.05), tp(78 * g, 2, 1.22), tp(76 * g, -24, 1.30), tp(66 * g, -36, 1.52)], [.045, .066, .050, 0], .42)
        me('ja' + S, [tp(96 * g, 14, 1.05), tp(102 * g, -8, 1.26), tp(106 * g, -28, 1.42), tp(104 * g, -30, 1.78)], [.05, .078, .058, 0], .44)
        me('nu' + S, [tp(132 * g, 10, 1.05), tp(136 * g, -14, 1.28), tp(138 * g, -34, 1.46), tp(140 * g, -36, 1.86)], [.055, .090, .066, 0], .44)
    me('nuq', [tp(180, 8, 1.05), tp(180, -18, 1.28), tp(180, -38, 1.48), tp(180, -42, 1.84)], [.055, .090, .066, 0], .44)
    # ── bonnet tricoté percé par les oreilles ──
    def pbo(c):
        c.fond(BON); c.degrade(.1, .7, BON3, .55, 0.)
        for i in range(18): a = -180 + i * 20; c.trait([(a, .06), (a, .3), (a, .62)], 3.4, BON2, (.3, 1, 1))
        for i in range(18):
            a = -170 + i * 20; c.forme([(a - 6, .36), (a, .33), (a + 6, .36), (a, .39)], CREME)
    M.append(boule('bonnet', Hc + V3(0, .046, -.018), (.211, .190, .206), pbo, 'tete', n=24, m=12, deforme=lambda d: np.stack([np.ones(len(d)), np.where(d[:, 1] > 0, 1., .35), np.ones(len(d))], 1) * (1 - .24 * ss(.0, .14, d[:, 2] - .56 - .55 * np.maximum(d[:, 1], 0)))[:, None]))
    P, N = tour(Hc + V3(0, 0, -.006), R, (0, 1, -.32), .062, k=1.17, m=25, ref=(0, 0, 1)); M.append(tuyau('revers_b', P, [(0, .022, .040), (1, .022, .040)], lambda c: (c.fond(BON3), *[c.ligne([(-180, i / 40), (180, i / 40)], 2.6, BON2) for i in range(41)]), 'tete', n=8, anneaux=25, lisse_chemin=1, devant=(0, 1, 0), bouts=(False, False)))
    M.append(boule('pompon', Hc + V3(0, .262, -.045), (.062, .058, .062), lambda c: (c.fond(CREME), c.degrade(.5, 1., CREME2, 0., 1.), *[c.trait([(a, t), (a + 9, t + .1), (a + 4, t + .18)], 3.4) for a, t in ((-150, .3), (-100, .5), (-60, .25), (-20, .5), (20, .25), (60, .52), (110, .3), (150, .55))]), 'tete', n=12, m=8, deforme=lambda d: 1 + .10 * np.sin(d[:, 0] * 9 + 1) * np.cos(d[:, 1] * 8) + .08 * np.sin(d[:, 2] * 10)))
    for g, S in ((1, 'G'), (-1, 'D')):  # grandes oreilles
        b = tp(48 * g, 46, 1.02); h = V3(.135 * g, .245, -.020); at = chaine('oreille_' + S, [b + h * .10, b + h * .55, b + h], 2, raide=240, amorti=10, max=.45, poids=.4); fo = nz(V3(.40 * g, 0, 1))
        def po(c, POIL=POIL): c.fond(POIL); c.degrade(.0, .45, POIL2, 0., .0); c.forme([(48, .16), (132, .16), (120, .55), (92, .86), (60, .55)], ROSE, trait=3.6); c.forme([(50, .16), (74, .16), (84, .46), (72, .60)], CREME, trait=3.); c.forme([(130, .16), (108, .16), (100, .40), (110, .52)], CREME, trait=3.); c.degrade(.82, 1., POIL2, 0., 1.); c.trait([(262, .1), (270, .5), (270, .9)], 5)
        M.append(lame('oreille', [b - h * .12, b + h * .30, b + h * .68, b + h * 1.02], [.086, .096, .062, 0], [.50, .40, .32, .3], fo, po, at, n=8, creux=.22, feuille='oreille', net=.3))
    # ── doudoune : boudins ──
    def boud(yh, yb, n, r0, r1, z0, z1, creux=.88):
        K = []; e = (yh - yb) / n
        for i in range(n):
            for u, k in ((.0, creux), (.22, .985), (.5, 1.), (.78, .985)): t = (i + u) / n; K.append((yh - (i + u) * e, (r0 + (r1 - r0) * t) * k, (z0 + (z1 - z0) * t) * k))
        K.append((yb, r1 * creux, z1 * creux)); return K
    def pd(c):
        c.fond(DOU)
        for i in range(5):
            t = i / 5; c.degrade(t + .10, t + .20, DOU2, 0., .85); c.ligne([(-180, t), (180, t)], 5)
            for a in (-150, -112, -74, -34, 34, 74, 112, 150): a += (i % 2) * 8; c.trait([(a, t + .008), (a + 3, t + .045), (a + 1, t + .08)], 3.8); c.trait([(a + 10, t + .19), (a + 8, t + .165)], 3.4)
            for a in (-96, -20, 60, 130): c.forme([(a, t + .035), (a + 16, t + .030), (a + 17, t + .058), (a + 2, t + .062)], DOU3, True)
        c.forme([(-5, -.02), (5, -.02), (5, 1.02), (-5, 1.02)], DOU2); [c.ligne([(-3.4, .02 + i / 26), (3.4, .02 + i / 26)], 3.4, OR) for i in range(26)]; c.ligne([(-5, 0), (-5, 1)], 3.4); c.ligne([(5, 0), (5, 1)], 3.4)
        for g in (1, -1): c.trait([(g * 34, .66), (g * 44, .72), (g * 48, .78)], 6)
    K = boud(sy - .035, hy - .175, 5, .188, .236, .158, .205); M.append(robe('doudoune', [(sy + .004, .075, .070), *K], pd, buste(s, hy - .17, k=.55), n=22, anneaux=24, net=.35, dur=.05, bouts=(True, True)))
    q = np.linspace(15, 345, 17); P = [(math.sin(a) * .146, sy + .046 + .028 * (1 - math.cos(a)) / 2, math.cos(a) * .128 - .008) for a in np.radians(q)]
    M.append(tuyau('col', P, [(0, .034, .036), (.06, .046, .062), (.94, .046, .062), (1, .034, .036)], lambda c: (c.fond(DOU), c.degrade(0, .5, DOU, 0, 0), *[c.trait([(-150, t), (0, t + .012), (120, t)], 4.) for t in (.16, .33, .5, .67, .84)], c.forme([(-200, -.1), (-200, 1.1), (-120, 1.1), (-120, -.1)], DOU3), c.forme([(200, -.1), (200, 1.1), (120, 1.1), (120, -.1)], DOU2)), ['cou', 'torse'], n=8, anneaux=17, devant=(0, 1, 0), lisse_chemin=1, dur=.02))
    # manches boudinées
    def pmb(c):
        c.fond(DOU)
        for i in range(4):
            t = .02 + i * .245; c.degrade(t + .12, t + .24, DOU2, 0., .85); c.ligne([(-180, t), (180, t)], 5)
            for a in (-140, -70, 0, 70, 140): a += (i % 2) * 20; c.trait([(a, t + .01), (a + 5, t + .06), (a + 2, t + .11)], 3.8); c.trait([(a + 16, t + .235), (a + 13, t + .20)], 3.4)
            c.forme([(20, t + .04), (62, t + .035), (64, t + .075), (24, t + .08)], DOU3, True)
    K = [(0, .060, .062)]
    for i in range(4): t = .02 + i * .245; r = .083 + i * .004; K += [(t + .001, r * .86, r * .88), (t + .06, r, r * 1.02), (t + .125, r * 1.04, r * 1.06), (t + .19, r, r * 1.02)]
    M += manches(s, K + [(1, .078, .080)], pmb, fin=.018, n=12, anneaux=18, net=.35)
    d, w = s.d, s.P['main_G']; m = tuyau('poignet_G', [w - d * .004, w + d * .040], [(0, .058, .060), (.4, .066, .068), (1, .058, .060)], lambda c: (c.fond(BON3), c.cotes(0, 1, 18, 2.6, BON2)), 'avant_G', n=12, anneaux=4, net=.8); M += [m, miroite(m)]
    # moufles
    for c_ in (1, -1):
        g = 'G' if c_ > 0 else 'D'; z = V3(0, 0, 1); no = V3(-math.sin(ANG), -math.cos(ANG), 0); W = s.P['main_G'] + d * .022; L_ = [tuyau('moufle', [W, W + d * .055, W + d * .115 + no * .006, W + d * .168 + no * .022], [(0, .044, .036), (.35, .062, .046), (.75, .058, .044), (.94, .036, .028), (1, .016, .014)], lambda c: (c.fond(CREME), c.degrade(.5, 1., CREME2, 0., .7), c.trait([(40, .3), (20, .42), (50, .5)], 3.6), c.forme([(166, .40), (180, .34), (194, .40), (194, .52), (180, .60), (166, .52)], BON), c.forme([(-166, .40), (-180, .34), (-194, .40), (-194, .52), (-180, .60), (-166, .52)], BON)), ['main_' + g, 'doigts_' + g], n=12, anneaux=9, devant=no, sq=2.3, lisse_chemin=1), tuyau('moufle_p', [W + d * .030 + z * .038, W + d * .062 + z * .074, W + d * .098 + z * .078], [(0, .026, .026), (.5, .027, .026), (.9, .018, .018), (1, .008, .008)], CREME, 'pouce_' + g, n=8, anneaux=6, devant=no, lisse_chemin=1)]
        for m in L_:
            if c_ < 0: m.v = m.v * [-1, 1, 1]; m.f = m.f[:, ::-1]; m.n = m.n * [-1, 1, 1]
            M.append(m)
    # ── jambes, bottes de neige ──
    def pj(c): c.fond(PANT); plis_jambe(c, 4.6); c.forme([(-34, .40), (26, .38), (30, .56), (-30, .58)], POIL3, trait=4); [c.ligne([(-34 + i * 13, .372), (-33 + i * 13, .40)], 3.2, CREME) for i in range(5)]; [c.ligne([(-30 + i * 13, .562), (-29 + i * 13, .592)], 3.2, CREME) for i in range(5)]
    M += jambes(s, [(0, .080, .096), (.2, .094, .104), (.46, .084, .094), (.54, .082, .092), (.80, .098, .104), (1, .080, .086)], pj, bas=.18, n=14, anneaux=12)
    for m in allege(chaussure(s, semelle='#d8cfe0', dessus=BON, langue=CREME, lacet=CREME, oeillets=None, L=.330, l=.080, h=.070, tige=.19)): M += [m, reflet(m)]
    q_ = s.P['pied_G']; X = V3(q_[0] + .005, 0, q_[2]); m = tuyau('tige_G', [X + V3(0, .275, .004), X + V3(0, .10, 0)], [(0, .096, .100), (.5, .092, .098), (1, .080, .092)], lambda c: (c.fond(BON), c.ligne([(-180, .42), (180, .42)], 4.4), c.ligne([(-180, .78), (180, .78)], 4.4), c.degrade(.0, .42, BON2, 0., .6), c.degrade(.42, .78, BON2, 0., .6), c.forme([(-20, .46), (20, .46), (16, .72), (-16, .72)], CREME, trait=3.)), 'jambe_G', n=12, anneaux=5, bouts=(True, False)); M += [m, miroite(m)]
    m = fourrure('fourrure_G', [X + V3(0, .305, .004), X + V3(0, .225, .004)], [(0, .080, .084), (.25, .108, .112), (1, .120, .124)], CREME, 'jambe_G', 8, .034, .008, CREME2); M += [m, miroite(m)]
    # ── queue de chat rayée ──
    P = [V3(0, hy - .06, -.16), V3(.03, hy - .17, -.30), V3(.10, .36, -.43), V3(.21, .33, -.54), V3(.31, .46, -.58), V3(.33, .66, -.55), V3(.28, .82, -.52)]; at = chaine('queue', P, 6, 'bassin', raide=55, amorti=5, max=.55, poids=.2)
    def pq(c):
        c.fond(POIL); [c.forme([(-190, t), (-90, t + .012), (0, t - .008), (90, t + .012), (190, t), (190, t + .045), (90, t + .058), (0, t + .038), (-90, t + .058), (-190, t + .045)], POIL3) for t in (.24, .36, .48, .60, .72)]; c.forme([(-190, .87), (-120, .82), (-60, .87), (0, .82), (60, .87), (120, .82), (190, .87), (190, 1.1), (-190, 1.1)], CREME, trait=3.6)
    M.append(tuyau('queue', P, [(0, .040, .040), (.3, .048, .048), (.62, .060, .060), (.86, .066, .066), (.95, .048, .048), (1, .010, .010)], pq, at, n=9, anneaux=20, lisse_chemin=1, net=0))
    # ── sac à dos ──
    zs = -.262
    def ps(c):
        c.fond(SAC); c.degrade(.55, 1., SAC2, 0., .9); c.trait([(-60, .55), (0, .58), (60, .55)], .1)
        c.forme([(150, .48), (210, .48), (210, .84), (150, .84)], SAC3, trait=4.4); c.forme([(-150, .48), (-210, .48), (-210, .84), (-150, .84)], SAC3, trait=4.4); c.ligne([(-180, .30), (180, .30)], 5); c.trait([(90, .32), (94, .6), (88, .9)], 4.4); c.trait([(-90, .32), (-94, .6), (-88, .9)], 4.4)
        for g in (1, -1): c.forme([(g * 168, .24), (g * 176, .24), (g * 176, .40), (g * 168, .40)], CREME, trait=3)
    M.append(tuyau('sac', [(0, sy + .035, zs), (0, hy - .02, zs - .012)], [(0, .070, .050), (.08, .138, .090), (.24, .160, .108), (.30, .150, .100), (.36, .166, .114), (.85, .172, .118), (.96, .140, .095), (1, .08, .05)], ps, ['torse', 'colonne'], n=20, anneaux=12, sq=3., net=.6, dur=.05))
    M.append(tuyau('tapis', [(-.205, sy + .070, zs - .010), (.205, sy + .070, zs - .010)], [(0, .062, .062), (1, .062, .062)], lambda c: (c.fond(BON3), c.degrade(0, 1, BON3, 0, 0), *[c.forme([(-190, t), (190, t), (190, t + .07), (-190, t + .07)], CUI, trait=3.4) for t, CUI in ((.20, SAC2), (.73, SAC2))], c.ligne([(0, 0), (0, 1)], 3.4)), 'torse', n=12, anneaux=4, net=1))
    for g in (1, -1): p = V3(.206 * g, sy + .070, zs - .010); M.append(extrude('spirale', [(math.cos(q) * .054, math.sin(q) * .054) for q in np.linspace(0, 6.28, 13)[:-1]], .012, .004, (p, (0, 0, -g), (0, 1, 0)), lambda c: (c.fond(CREME2), c.trait([(.5 + .036 * i * math.cos(i * .62), .5 + .036 * i * math.sin(i * .62)) for i in range(13)], 4, plein=(1, 1))), 'torse', plume=.8))
    for g in (1, -1): B = [(.080 * g, sy + .040, -.150), (.104 * g, sy + .022, .010), (.112 * g, sy - .07, .165), (.122 * g, sy - .22, .176), (.170 * g, sy - .33, .095), (.185 * g, sy - .36, -.06)]; m = sangle('bretelle', B, [(0, 1, -.2), (0, 1, .3), (.1 * g, .4, 1), (.2 * g, 0, 1), (.8 * g, 0, .6), (1 * g, 0, 0)], .024, .016, lambda c: (c.fond(SAC), c.ligne([(.14, 0), (.14, 1)], 2.4, SAC3), c.ligne([(.86, 0), (.86, 1)], 2.4, SAC3), c.forme([(-.1, .52), (1.1, .52), (1.1, .58), (-.1, .58)], OR, trait=3)), ['torse', 'colonne'], m=13); M.append(m)
    # petit poisson porte-bonheur accroché au sac
    o = V3(-.182, hy + .10, zs - .03); M.append(extrude('poisson', [(-.004, .058), (.024, .030), (.022, -.006), (.006, -.028), (.026, -.056), (-.026, -.056), (-.006, -.028), (-.022, -.006), (-.024, .030)], .014, .004, (o - V3(.022, .07, 0), (.25, 0, -1), (0, 1, 0)), lambda c: (c.fond(CREME), c.trait([(.2, .5), (.5, .6), (.8, .5)], 3), c.forme([(.60, .18), (.70, .18), (.70, .24), (.60, .24)], ENCRE)), 'colonne', plume=.8)); M.append(tuyau('ficelle', [o + V3(.012, .02, 0), o - V3(.020, .010, 0)], [(0, .005, .005), (1, .005, .005)], CREME, 'colonne', n=5, anneaux=2, net=1, plume=.5))
    MQ = [dict(f='ligne', p=[(.80, y), (.89, y - dy)], col='#8c7a88', l=.0085, m=1) for y, dy in ((.700, .022), (.745, .0))] + [dict(f='poly', p=[(.484, .700), (.516, .700), (.500, .722)], col='#c98592')]
    V_ = dict(trait=ENCRE, peau=PEAU, marques=MQ, oeil=dict(x=.200, y=.575, l=.162, h=.158, iris='#d8b23c', pupille='#1d1626', forme='fente', rx=.46, ry=.86, repos=.62, queue=-.16, iy=-.06, inc=-.20, lueur='#fff6d0', t=.0145), base=dict(c=.3, w=.9), bouche=dict(y=.795, l=.066, t=.0115), joues='#e0a3ab')
    return s, M, dict(nom='Nolan', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=1.6)
