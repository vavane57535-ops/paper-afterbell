"""Le fantôme : fillette pâle comme du papier recollé. Cheveux qui montent comme sous l'eau, coutures tracées, petits triangles sombres dans les raccords, robe de nuit dont le bas s'effiloche en lanières. Elle ne touche jamais le sol."""
from ski import *
ENCRE = '#4d4583'; PAP, PAP2, PAP3, PAP4, OMB, CHV, CHV2, CHV3, NUIT, NUIT2, RUB = '#f1f2fc', '#dfe2f5', '#cdd1ec', '#e8e0f3', '#aeb1da', '#c3c4e8', '#8f8fca', '#eceefb', '#2c2450', '#4a3f7c', '#6a5fae'
def fabrique():
    s = rig(H=1.30, tete=.315, epaule=.098, hanche=.064, jambe=.430, bras=.160, avant=.155, main=.060, pied=.12, cou=.040); M = []; hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .158, .0); R = V3(.172, .158, .162); tp = sur(Hc, R); chs = []; sou = {}
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=20, amorti=4, max=.8, poids=-.25) | o; return ('chaine', [pere, *a])
    LU = .10
    def points(c, P, e=3.2, pas=.5, h=(4., .012), col=ENCRE):
        """Couture : une ligne et ses points en travers."""
        P = np.asarray(P, float); c.trait([tuple(p) for p in P], e, col, (.7, 1, .7)); Q = spline(np.c_[P, np.zeros(len(P))], max(3, int(len(P) * 2 / pas)))[:, :2]
        for a, b in zip(Q[1:-1], Q[2:]):
            m = (a + b) / 2; t = b - a; n = np.array([-t[1] * h[0] / h[1], t[0] * h[1] / h[0]]); n = n / (abs(n[0]) / h[0] + abs(n[1]) / h[1] + 1e-9); c.ligne([tuple(m - n), tuple(m + n)], e * .85, col)
    def tri(c, a, t, k=1., q=0., col=NUIT):
        c.forme([(a + 8 * k * math.cos(q + i * 2.0944 - 1.5708), t + .028 * k * math.sin(q + i * 2.0944 - 1.5708)) for i in range(3)], col, trait=2.4, enc=ENCRE)
    # ── tête : feuilles de papier recollées ──
    def pt(c): c.fond(PAP)
    te = boule_tete(s, Hc, R, pt, joue=.045, menton=.03, n=26, m=17); te.lueur = LU; M.append(te)
    # ── cheveux qui montent ──
    def ph(c):
        c.fond(CHV); c.degrade(.0, .35, CHV2, .95, 0.); c.degrade(.60, 1., CHV3, 0., 1.)
        for a, e in ((50, 3.4), (90, 4.6), (132, 3.2)): c.trait([(a, .10), (a + (90 - a) * .25, .55), (90 + (a - 90) * .25, .95)], e, ENCRE, (.2, 1, .1))
        c.trait([(262, .1), (270, .5), (270, .9)], 4, ENCRE)
    M.append(calotte(Hc, R, CHV2, k=1.08, front=.32)); f_ = ('c', Hc - V3(0, .06, .02))
    def me(nom, P, w, ep=.42, k=0, n=10, i0=1, fin=f_, **o): M.append(lame(nom, P, w, ep, fin, ph, chaine(nom, P[i0:], k, **o) if k else 'tete', n=n, feuille='cheveux', lueur=LU))
    me('fr0', [tp(4, 78, 1.05), tp(2, 54, 1.19), tp(-8, 32, 1.20), tp(-16, 14, 1.14)], [.04, .062, .044, 0], .34)
    me('fr1', [tp(-20, 74, 1.05), tp(-34, 50, 1.19), tp(-46, 28, 1.21), tp(-44, 2, 1.16)], [.042, .060, .046, 0], .34)
    me('fr2', [tp(26, 74, 1.05), tp(36, 50, 1.19), tp(46, 28, 1.21), tp(46, 4, 1.16)], [.042, .060, .046, 0], .34)
    for g, S in ((1, 'G'), (-1, 'D')):
        k_ = 1. if g > 0 else .9
        me('te' + S, [tp(66 * g, 50, 1.05), tp(74 * g, 16, 1.20), tp(74 * g, -20, 1.26), Hc + V3(.225 * g, -.22, .08), Hc + V3(.290 * g, -.34, .09), Hc + V3(.370 * g, -.36, .06)], [.036, .056, .054, .046, .030, 0], .42, 3, 12, 2)
        me('ha' + S, [tp(52 * g, 66, 1.0), tp(74 * g, 62, 1.42), Hc + V3(.250 * g, .285 * k_, -.05), Hc + V3(.245 * g, .420 * k_, -.10), Hc + V3(.330 * g, .520 * k_, -.12), Hc + V3(.430 * g, .530 * k_, -.10)], [.05, .092, .090, .068, .042, 0], .40, 4, 17, fin=(0, .15, 1))
        me('co' + S, [tp(96 * g, 34, 1.0), tp(108 * g, 28, 1.46), Hc + V3(.370 * g, .085, -.10), Hc + V3(.480 * g, .180 * k_, -.14), Hc + V3(.600 * g, .165, -.15), Hc + V3(.680 * g, .255 * k_, -.12)], [.055, .100, .094, .074, .046, 0], .40, 4, 17, fin=(0, .15, 1))
        me('ba' + S, [tp(120 * g, 4, 1.0), tp(126 * g, -8, 1.46), Hc + V3(.330 * g, -.125, -.20), Hc + V3(.455 * g, -.165, -.24), Hc + V3(.560 * g, -.085, -.27), Hc + V3(.690 * g, -.115, -.26)], [.055, .098, .092, .072, .044, 0], .40, 4, 17, fin=(0, .3, 1))
        me('do' + S, [tp(154 * g, 22, 1.0), tp(156 * g, 14, 1.50), Hc + V3(.130 * g, .010, -.355), Hc + V3(.215 * g, -.085, -.470), Hc + V3(.170 * g, -.055, -.600), Hc + V3(.270 * g, .035, -.700)], [.06, .108, .102, .080, .050, 0], .40, 4, 17, fin=(.35 * g, 1, .1))
    me('haut', [tp(180, 70, 1.0), tp(180, 72, 1.50), Hc + V3(.020, .350, -.12), Hc + V3(-.055, .470, -.17), Hc + V3(.020, .590, -.20), Hc + V3(-.050, .690, -.17)], [.06, .108, .100, .076, .046, 0], .40, 4, 17, fin=(0, .1, 1))
    me('nuq', [tp(180, -10, 1.0), tp(180, -22, 1.44), Hc + V3(-.02, -.210, -.300), Hc + V3(.05, -.330, -.400), Hc + V3(-.03, -.400, -.520), Hc + V3(.04, -.360, -.640)], [.06, .104, .098, .076, .046, 0], .40, 4, 17, fin=(0, .8, -1))
    for a, e, q in ((180, 40, 0), (146, 46, 1), (-146, 46, -1), (166, 6, 1), (-166, 6, -1)): me('nuque', [tp(a, e + 34, 1.06), tp(a, e + 6, 1.20), tp(a - 6 * q, e - 22, 1.24), tp(a - 14 * q, e - 46, 1.36)], [.05, .086, .066, 0], .36, n=9)
    # ── cou, chemise de nuit rapiécée ──
    M.append(tuyau('cou', [(0, ny + .05, -.004), (0, sy - .05, -.010)], [(0, .036, .036), (1, .044, .040)], PAP2, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=.7))
    y1 = .33; NR = 20
    def pr(c):
        c.fond(PAP2); c.forme([(-190, -.1), (-28, -.1), (-20, .22), (-44, .44), (-30, .70), (-60, 1.1), (-190, 1.1)], PAP4); c.forme([(30, .36), (96, .28), (120, .62), (70, .78), (22, .66)], PAP); c.forme([(120, -.1), (190, -.1), (190, .5), (140, .42)], PAP3); c.forme([(-40, .78), (24, .72), (40, 1.1), (-60, 1.1)], PAP3); c.degrade(.70, 1., OMB, 0., .75)
        points(c, [(-28, -.02), (-20, .22), (-44, .44), (-30, .70), (-60, 1.02)], 3.4); points(c, [(30, .36), (96, .28), (120, .62), (70, .78), (22, .66), (30, .36)], 3.2); points(c, [(120, -.02), (140, .42), (180, .5)], 3.2); points(c, [(-180, .5), (-150, .62), (-120, .98)], 3.2)
        tri(c, -24, .33, 1.05, .2); tri(c, 74, .29, .8, 2.); tri(c, 118, .64, .9, .8); tri(c, -34, .73, .8, 1.2); tri(c, 24, .665, .7, .4)
        for a in (-100, -66, 8, 52, 100, 150): c.trait([(a, .62), (a + 3, .8), (a, .98)], 4.2)
    m = robe('robe', [(sy + .012, .044, .042), (sy - .022, .090, .066), (sy - .09, .108, .082), (hy + .16, .110, .092), (hy + .02, .140, .124), (hy - .12, .186, .170), (y1, .222, .205)], pr, buste(s, y1, lx=.07, k=.18), n=NR, anneaux=13, dur=.05, lueur=LU); M.append(ourlet(m, NR, .050, .012, irr=.35))
    # lanières qui s'effilochent
    def pl(c): c.fond(PAP3); c.degrade(.0, .2, OMB, .8, 0.); c.degrade(.45, 1., PAP, 0., 1.); c.trait([(60, .1), (86, .5), (90, .9)], 3.6); c.trait([(124, .15), (100, .6), (92, .92)], 3.); c.trait([(270, .1), (270, .9)], 3.6)
    for j in range(11):
        a = math.radians(j * 360 / 11 + 9); r = .185 + .012 * math.sin(j * 2.2); L = .235 + .055 * math.sin(j * 2.7 + .6); X = V3(math.sin(a), 0, math.cos(a) * .92); T_ = V3(math.cos(a), 0, -math.sin(a)) * (.030 * math.sin(j * 1.9)); P = [X * r * .93 + V3(0, y1 + .065, 0), X * r * 1.05 + V3(0, y1 - .03, 0) + T_ * .4, X * r * 1.12 + V3(0, y1 - .03 - L * .45, 0) + T_, X * r * (.98 + .16 * math.sin(j * 3.1)) + V3(0, y1 - .03 - L, 0) - T_ * .8]
        at = chaine('lan%d_' % j, P, 2, 'bassin', raide=24, max=.7, poids=.3) if j % 2 == 0 else buste(s, y1, lx=.07, k=.18); M.append(lame('laniere', P, [.050, .052 + .008 * math.sin(j), .032, 0], .20, X, pl, at, n=8, c=6, feuille='laniere', lueur=LU))
    # col rond et ruban
    for g in (1, -1):
        A = np.linspace(6, 172, 9); G = np.array([[V3(math.sin(math.radians(q)) * (.046 + .064 * u) * g * 1.05, sy + .016 - .014 * u - .050 * u * u - .012 * math.cos(math.radians(q)) * u, math.cos(math.radians(q)) * (.044 + .046 * u) + .004) for q in A] for u in np.linspace(0, 1, 4)]); M.append(nappe('colr', G, .010, lambda c: (c.fond(PAP), c.ligne([(.0, .86), (1., .86)], 2.4), c.degrade(0, .5, PAP3, .8, 0.)), ['torse', 'cou'], envers=g > 0, lueur=LU))
    o = V3(0, sy - .008, .080)
    for g in (1, -1): M.append(lame('noeudr', [o, o + V3(.040 * g, .022, .010), o + V3(.082 * g, .010, .0)], [.010, .030, .022], .34, (0, 0, 1), RUB, ['torse', 'cou'], n=6, c=6)); P = [o, o + V3(.022 * g, -.055, .018), o + V3(.040 * g, -.125, .028)]; M.append(sangle('pend', P, [(0, .2, 1)] * 3, [.010, .015, .020], .007, RUB, chaine('ruban%d_' % (g > 0), P, 2, 'torse', raide=30, poids=.4), m=5, plume=.8))
    M.append(boule('noeudc', o + V3(0, 0, .008), (.015, .016, .012), NUIT2, ['torse', 'cou'], n=8, m=6))
    # ── bras : manches trop longues ; l'avant-bras gauche est décollé, retenu par trois fils ──
    def pm(c): c.fond(PAP2); c.forme([(-190, .30), (-60, .36), (40, .28), (190, .34), (190, .62), (30, .58), (-80, .66), (-190, .60)], PAP4); points(c, [(-180, .32), (-60, .36), (40, .28), (180, .33)], 3.2); points(c, [(-180, .61), (-80, .66), (30, .58), (180, .62)], 3.2); c.trait([(70, .10), (88, .18), (84, .26)], 3.4); c.trait([(-20, .74), (18, .78), (50, .74)], 3.6); tri(c, 34, .30, .8, .7); tri(c, -76, .65, .8, 2.2)
    NM = 12; r_ = manches(s, [(0, .034, .036), (.10, .052, .054), (.40, .045, .047), (.55, .046, .048), (.85, .062, .062), (1, .076, .074)], pm, fin=.030, n=NM, anneaux=12, lueur=LU)[1]; q = np.round(r_.uv[:, 0] * NM).astype(int) % NM; dD = s.d * V3(-1, 1, 1); r_.v += dD * (r_.uv[:, 1] ** 7 * np.where(q % 2, .040, -.008))[:, None]; r_.n = norm_l(r_.v, r_.f); M.append(r_)
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; no = V3(math.sin(ANG), math.cos(ANG), 0)
    M.append(tuyau('mancheg', [a - d * .035 + V3(0, .004, 0), a + d * .05, b + d * .012], [(0, .034, .036), (.22, .052, .054), (.9, .044, .046), (1, .038, .040)], lambda c: (c.fond(PAP4), points(c, [(-180, .5), (-60, .42), (60, .55), (180, .5)], 3.2), tri(c, 40, .50, .9, .3), c.ligne([(-180, .955), (180, .955)], 3)), ['torse', 'epaule_G', 'bras_G'], n=12, anneaux=7, lueur=LU, dur=.02))
    m = tuyau('avantg', [b + d * .046, w + d * .030], [(0, .038, .040), (.10, .046, .048), (.7, .062, .062), (1, .078, .076)], lambda c: (c.fond(PAP2), c.ligne([(-180, .06), (180, .06)], 3), c.trait([(-20, .5), (18, .56), (50, .5)], 3.6), points(c, [(-180, .74), (-60, .68), (60, .78), (180, .73)], 3.2)), 'avant_G', n=NM, anneaux=7, lueur=LU); q = np.round(m.uv[:, 0] * NM).astype(int) % NM; m.v += d * (m.uv[:, 1] ** 6 * np.where(q % 2, .040, -.008))[:, None]; m.n = norm_l(m.v, m.f); M.append(m); M.append(boule('vide', b + d * .029, (.016, .016, .016), NUIT, ['bras_G', 'avant_G'], n=8, m=6, plume=.4))
    for q in (.3, 1.6, 2.9, 4.2, 5.4): e = no * math.cos(q) + V3(0, 0, 1) * math.sin(q); M.append(tuyau('fil', [b - d * .006 + e * .041, b + d * .029 + e * .040, b + d * .064 + e * .046], [(0, .0028, .0028), (1, .0028, .0028)], NUIT2, ['bras_G', 'avant_G'], n=5, anneaux=4, plume=.5))
    M += mains_s(s, PAP, ep=1.25, tris=1500)
    c_ = s.P['main_D'] + dD * .085 + V3(0, 0, .034); M.append(tuyau('craie', [c_ + V3(-.012, .010, -.040), c_ + V3(.008, -.012, .050)], [(0, .011, .011), (.9, .011, .011), (1, .007, .007)], '#ffffff', ['doigts_D'], n=7, anneaux=3, net=1, plume=.8))
    # ── petits triangles qui flottent aux raccords ──
    for i, (p, r, q, os_) in enumerate(((Hc + V3(.205, .125, .080), .030, .3, 'tete'), (Hc + V3(-.235, .02, .105), .022, 1.1, 'tete'), (Hc + V3(.09, .235, .06), .020, 2.2, 'tete'), (b + d * .03 + V3(.055, .055, .03), .024, .7, 'avant_G'), (V3(-.225, hy - .10, .12), .026, 1.7, 'bassin'), (V3(.255, hy - .21, .06), .020, .2, 'bassin'), (V3(.10, hy - .33, .20), .018, 2.6, 'bassin'))): M.append(extrude('triangle', [(math.cos(q + k * 2.0944) * r, math.sin(q + k * 2.0944) * r) for k in range(3)], .009, .003, (p, (1, 0, -.25), (0, 1, 0)), NUIT if i % 2 else '#ffffff', os_, plume=.7, lueur=0 if i % 2 else .5))
    # ── visage : couture en travers, joue ébréchée, yeux dépareillés ──
    sut = lambda P, l=.0085, n=7, h=.019: [dict(f='ligne', p=P, col=ENCRE, l=l)] + [dict(f='ligne', p=[(x - ty * h, y + tx * h), (x + ty * h, y - tx * h)], col=ENCRE, l=l * .85) for (x, y), (tx, ty) in (lambda Q: [(q, nz(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)])) for i, q in enumerate(Q)][1:-1])(spline(np.c_[np.array(P, float), np.zeros(len(P))], n, 1.)[:, :2])]
    MQ = [dict(f='poly', p=[(.0, .0), (.40, .0), (.44, .22), (.36, .40), (.30, .66), (.36, .84), (.30, 1.), (0, 1.)], col=PAP2), dict(f='poly', p=[(.66, .74), (.86, .66), (1., .74), (1., 1.), (.70, 1.)], col=PAP4)]
    MQ += sut([(.42, .08), (.44, .22), (.40, .33)], n=7) + sut([(.315, .69), (.36, .84), (.335, .95)], n=7) + sut([(.70, .97), (.66, .74), (.86, .66), (.99, .73)], n=12)
    MQ += [dict(f='poly', p=[(.635, .712), (.700, .700), (.662, .770)], col=NUIT), dict(f='poly', p=[(.418, .290), (.446, .345), (.385, .345)], col=NUIT), dict(f='ligne', p=[(.690, .635), (.693, .69)], col='#a9acd8', l=.010), dict(f='ligne', p=[(.290, .635), (.283, .72), (.288, .79)], col='#a9acd8', l=.010)]
    V_ = dict(trait=ENCRE, peau=PAP, marques=MQ, oeil=dict(x=.200, y=.540, l=.150, h=.150, rx=.46, ry=.80, repos=.62, inc=-.34, queue=.10, iy=.04, t=.0145, blanc='#ffffff', cerne='#a9acd8'), oeilG=dict(iris='#8f8fca', pupille='#2c2450', lueur='#ffffff'), oeilD=dict(iris='#2c2450', pupille='#f1f2fc', forme='losange', repos=.52, l=.140), base=dict(c=-.55, w=.8), bouche=dict(y=.790, l=.055, t=.0115))
    return s, M, dict(nom='La fillette fantôme', visage=V_, chaines=chs, souples=sou, encre=ENCRE, contour='#5a5196', taille=1.35)
