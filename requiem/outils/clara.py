"""Clara, voix repentie des Abysses : ombre au masque de renard, long poncho en losange qui flotte, bâton à clochette moitié couleur, moitié gris."""
from renfort import *
ENCRE = '#0e0a15'; OMBRE, PONCHO, PONCHO2, MASQUE, ROSE, ROSE2, OR, GRIS, GRISF, CHEV = '#17121f', '#2f2542', '#3f3258', '#f5f0f8', '#e0608f', '#a83a68', '#f0b450', '#a7a2b2', '#6d6879', '#1e1829'
def fabrique():
    A = Atelier(H=1.60, tete=.325, epaule=.112, hanche=.066, jambe=.475, bras=.205, avant=.195, main=.082, pied=.18, cou=.045); s, ny, hy, sy = A.s, A.ny, A.hy, A.sy
    # ── tête d'ombre, masque de renard ──
    A.tete((.158, .160, .152), OMBRE); tete = A.M.pop(); del tete.face; A.M.append(tete); Hc, R, tp = A.Hc, A.R, A.tp
    def museau(d):
        z = np.maximum(d[:, 2], 0); av = ss(-.10, .15, d[:, 2]); nez = np.exp(-(d[:, 0] / .20) ** 2 - ((d[:, 1] + .34) / .20) ** 2) * z; bas = np.maximum(-d[:, 1] - .05, 0); joue = np.exp(-((d[:, 1] + .16) / .16) ** 2) * np.exp(-((np.abs(d[:, 0]) - .86) / .25) ** 2)
        return np.stack([(1 - .62 * bas ** 1.15 + .15 * joue) * lerp(.86, 1, av), (1 + .10 * bas) * lerp(.86, 1, av), (1 + .52 * nez + .10 * np.exp(-(d[:, 0] / .30) ** 2) * z * (d[:, 1] < .5)) * lerp(.80, 1, av)], 1)
    def pm(c):
        c.fond(MASQUE); t = lambda y: .5 - y * .32
        for g in (1, -1):  # contour des yeux, joues, front
            c.forme([(g * 13, t(-.10)), (g * 22, t(.10)), (g * 40, t(.30)), (g * 66, t(.55)), (g * 50, t(.18)), (g * 38, t(-.10)), (g * 24, t(-.17))], ROSE, True)
            c.forme([(g * 46, t(-.30)), (g * 62, t(-.20)), (g * 84, t(-.12)), (g * 66, t(-.32))], ROSE, True); c.forme([(g * 38, t(-.50)), (g * 54, t(-.42)), (g * 74, t(-.40)), (g * 58, t(-.54))], ROSE, True)
            c.trait([(g * 2, t(-.62)), (g * 12, t(-.72)), (g * 24, t(-.64)), (g * 34, t(-.54))], 5, ENCRE, (1, .9, .1))
        c.forme([(0, t(1.0)), (9, t(.84)), (4, t(.62)), (0, t(.46)), (-4, t(.62)), (-9, t(.84))], ROSE2, True); c.forme([(13, t(.92)), (19, t(.80)), (12, t(.64)), (9, t(.76))], ROSE, True); c.forme([(-13, t(.92)), (-19, t(.80)), (-12, t(.64)), (-9, t(.76))], ROSE, True); c.trait([(0, t(-.46)), (0, t(-.62))], 4, ENCRE, (1, 1, .6))
    mq = boule('masque', Hc + [0, .004, .010], R * [1.10, 1.08, 1.12], pm, 'tete', n=36, m=26, deforme=museau, plume=1.); mq.face = (2.3, Hc[1] + R[1], R[1] * 2); A.aj(mq); zn = mq.v[np.argmax(mq.v[:, 2])]; A.aj(boule('truffe', zn + [0, .012, -.004], (.017, .011, .012), ENCRE, 'tete', n=10, m=7, plume=.5, brille=.8))
    for g in (1, -1):  # oreilles du masque
        b = tp(34 * g, 52, 1.02); e = tp(38 * g, 60, 1.0) + V3(g * .060, .190, -.012); P = [b, b * .6 + e * .4 + [g * .020, 0, 0], e]; A.aj(lame('oreille', P, [.056, .060, .0], .50, (0, -.1, 1), lambda c: (c.fond(MASQUE), c.forme([(58, .20), (122, .20), (104, .70), (90, .88), (76, .70)], ROSE, True, trait=3)), 'tete', n=8, feuille='oreille'))
    A.aj(tuyau('cordon', [tp(q, 8, 1.13) for q in range(74, 287, 21)], [(0, .008, .010), (1, .008, .010)], ROSE2, 'tete', n=6, anneaux=11, lisse_chemin=1, devant=(0, 1, 0), plume=.5))
    # ── cheveux d'encre : longues mèches qui se tordent vers le haut ──
    def pc(c): c.fond(CHEV); c.degrade(.45, 1., '#4a3a63', 0., .8); c.trait([(60, .06), (70, .4), (84, .92)], 5, '#5b4a78', (.1, 1, .1)); c.trait([(120, .2), (108, .6), (95, .9)], 4, '#5b4a78', (.05, 1, .1))
    A.calotte(CHEV, e=(1.13, 1.12, 1.18), front=-.10, creux=.26, n=22, m=13)
    for i, (az, x, z, y, dx, w) in enumerate(((180, 0, -.24, .72, .16, .088), (150, .10, -.21, .86, .22, .074), (-150, -.10, -.21, .80, -.20, .074), (118, .165, -.12, 1.02, .22, .056), (-118, -.165, -.12, 1.00, -.22, .056))):
        g = 1 if x >= 0 else -1; P = [tp(az, 50, 1.0), tp(az, 6, 1.18), (x, sy - .02, z), (x * 1.25 + g * .03, (sy + y) / 2, z - .10), (x + dx * .6, y, z - .16), (x + dx * 1.35, y - .03, z - .20), (x + dx * 1.75, y + .10, z - .20)]; A.meche(f'dos{i}', [V3(p) for p in P], [w * .6, w, w * .95, w, w * .8, w * .5, 0], pc, .34, 16, 4, dehors=(g * .5 * (x != 0), .1, -1), taille=(.24, .9), dens=.9, raide=52, amorti=5, max=.7, poids=.35)
    for g in (1, -1): P = [tp(74 * g, 34, 1.08), tp(80 * g, 4, 1.22), V3(g * .186, ny - .02, .060), V3(g * .176, sy - .16, .150), V3(g * .200, sy - .34, .185)]; A.meche(f'temp{g}', P, [.030, .040, .042, .036, 0], pc, .45, 12, 3, taille=(.24, .9), dens=.9, raide=80, amorti=7, max=.5, poids=.8)
    # ── corps d'ombre ──
    A.cou(.042, OMBRE)
    A.aj(tuyau('corps', [(0, sy + .01, -.010), (0, hy + .05, 0), (0, hy - .14, 0)], [(0, .05, .05), (.10, .098, .070), (.30, .100, .078), (.55, .088, .070), (.72, .110, .088), (1, .130, .115)], OMBRE, ['bassin', 'colonne', 'torse'], n=16, anneaux=10, net=.3, dur=.05))
    a, b, w = A.P('bras_G'), A.P('avant_G'), A.P('main_G'); d = A.d
    A.duo(tuyau('bras_G', bras_droits(A), [(0, .036, .038), (.5, .031, .032), (1, .026, .027)], OMBRE, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=10, anneaux=8, net=.2, dur=.022))
    A.duo(tuyau('bandage_G', [w - d * .105, w + d * .016], [(0, .030, .031), (1, .029, .030)], lambda c: (c.fond(GRIS), *[c.ligne([(-180, .12 + i * .2), (180, .02 + i * .2)], 3, GRISF) for i in range(6)]), 'avant_G', n=10, anneaux=3, net=1, plume=.7))
    A.aj(mains(s, OMBRE, ep=1.15, griffe=.18, tris=1900))
    # ── poncho en losange : pointe devant et derrière, côtés posés sur les bras ──
    T_ = [0, .12, .30, .58, 1.]; side = etage(T_, [.058, .122, .215, .330, .470], [sy + .045, sy + .020, sy - .062, sy - .215, sy - .335]); av = etage(T_, [.060, .100, .150, .200, .330], [sy + .040, sy - .012, sy - .18, sy - .50, .235])
    def S(a, t, k=0.):
        a = np.asarray(a, float); q = np.radians(a); X, Ys = side(t); Z, Yf = av(t); g = np.abs(np.sin(q)) ** 1.7; f = .5 - .5 * np.cos(q); pli = (1.3 * np.abs(np.sin(q * 4.5 + .4)) - .75) * .030 * t ** 1.2; y = Yf * (1 - g) + Ys * g + .05 * t ** 3 * f * (1 - g); r = 1 + pli / .2; return np.stack([np.sin(q) * X * r * (1 + .10 * np.sin(2 * q) ** 2 * t), y + .022 * t ** 6 * np.abs(((a / 12.) % 1) * 2 - 1), np.cos(q) * Z * r * (1 + .22 * f * t) + .10 * np.sin(2 * q) ** 2 * t * np.sign(np.cos(q)) * .5], -1)
    def pp(c):
        c.fond(PONCHO); c.degrade(.0, .3, '#1f182c', .8, 0)
        for q in range(0, 360, 20): c.trait([(q + 3, .08), (q + (5 if q % 40 else -3), .45), (q + 2, .84)], 6 if q % 40 else 4.5, ENCRE, (.1, 1, .3))
        for lo, hi, C1, C2 in ((0, 180, OR, ROSE), (180, 360, GRIS, GRISF)):  # liseré : moitié en couleur, moitié en gris
            c.forme([(lo, .845), (hi, .845), (hi, .955), (lo, .955)], PONCHO2); c.ligne([(lo, .845), (hi, .845)], 6, C1); c.ligne([(lo, .955), (hi, .955)], 6, C1)
            for i in range(9): q = lo + 10 + i * 20; c.forme([(q, .868), (q + 5, .90), (q, .932), (q - 5, .90)], C2 if i % 2 else C1, trait=2.5)
    angs = [(0, 'torse'), (34, 'torse'), (-34, 'torse'), (180, 'torse'), (146, 'torse'), (-146, 'torse')]; Lc = {}
    for i, (q, p) in enumerate(angs): Lc[q] = A.chaine(f'po{i}_', p, [S(q % 360, t) for t in (.22, .48, .74, 1.)], 3, raide=44, amorti=5, max=.75, poids=.55)
    noms = ['torse', 'epaule_G', 'epaule_D', 'bras_G', 'bras_D', 'avant_G', 'avant_D'] + [x for q, _ in angs for x in Lc[q]]
    def poids_poncho(AT):
        q, t = AT; q = (q + 180) % 360 - 180; W = np.zeros((len(q), len(noms))); g = np.abs(np.sin(np.radians(q))) ** 1.7; cote = np.where(q > 0, 0, 1); i = np.arange(len(q)); tb = 1 - ss(.10, .30, t); W[:, 0] += tb * (1 - g * .6); W[i, 1 + cote] += tb * g * .6; r = 1 - tb; k = ss(.35, .85, g)  # k : part du bras
        e = ss(.42, .66, t); W[i, 3 + cote] += r * k * (1 - e); W[i, 5 + cote] += r * k * e; D = np.stack([np.abs((q - x + 180) % 360 - 180) for x, _ in angs], 1); B = np.exp(-(D / 17.) ** 2) + 1e-9; B /= B.sum(1, keepdims=True); x = np.clip((t - .22) / .26, 0, 2.999)
        for j in range(len(angs)):
            for o in range(3): W[:, 7 + j * 3 + o] += r * (1 - k) * B[:, j] * np.clip(1 - np.abs(np.clip(x - .5, 0, 2) - o), 0, 1)
        return W
    PO = nappe('poncho', S, 0, 360, 72, 11, .007, pp, 'torse', '#120d1a', ferme=True, dens=.62)
    for m in PO:
        G = (m.uv[:, 0] * 360, m.uv[:, 1]); m.att = Libre(noms, lambda v, G=G: poids_poncho(G) + 1e-9)
    PO[1].ao = .45; A.aj(PO)
    # col relevé et grelots
    P = [(math.sin(q) * .088, sy + .046 - .030 * max(0, math.cos(q)) ** 2, math.cos(q) * .076 - .010) for q in np.radians(np.linspace(0, 360, 19))]; A.aj(tuyau('col', P, [(0, .026, .034), (.5, .034, .046), (1, .026, .034)], lambda c: (c.fond(PONCHO2), *[c.trait([(q, .06 + i * .16), (q + 40, .10 + i * .16)], 4, ENCRE) for i, q in enumerate((0, -30, 10, -20, 20, -10))]), ['cou', 'torse'], n=9, anneaux=19, devant=(0, 1, 0), lisse_chemin=1, dur=.02, bouts=(False, False)))
    # ── jambes, hautes socques à une dent ──
    A.duo(pointe(A, 'jambe_G', [(0, .058, .064), (.4, .044, .048), (.55, .038, .042), (.72, .040, .046), (.9, .027, .030), (1, .030, .034)], OMBRE, bas=.085, n=11, anneaux=11))
    an = A.P('pied_G'); o = V3(an[0] + .004, 0, an[2])
    A.duo(tuyau('chaussette_G', [o + [0, .215, .002], o + [0, .115, .0], o + [0, .098, .035], o + [.004, .090, .100], o + [.006, .084, .148]], [(0, .036, .040), (.3, .032, .036), (.52, .038, .034), (.78, .042, .024), (1, .028, .012)], lambda c: (c.fond(GRIS), c.ligne([(-180, .05), (180, .05)], 4, GRISF), c.trait([(-20, .36), (10, .42), (30, .36)], 3.4, GRISF), c.trait([(-8, 1.), (-4, .72)], 3.4, GRISF)), ['jambe_G', 'pied_G', 'orteil_G'], n=11, anneaux=10, net=.1, lisse_chemin=1, devant=(0, .5, 1), dur=.02))
    A.duo(extrude('planche_G', [(-.042, -.075), (.042, -.075), (.050, .06), (.048, .165), (.030, .190), (-.030, .190), (-.046, .165), (-.050, .06)], .020, .004, (o + [.004, .068, 0], (1, 0, 0), (0, 0, 1)), '#241b2d', ['pied_G', 'orteil_G'], dur=.03), extrude('dent_G', [(-.040, .0), (.040, .0), (.046, -.056), (-.046, -.056)], .034, .004, (o + [.004, .058, .045], (1, 0, 0), (0, 1, 0)), '#3a2b45', 'pied_G'))
    A.duo(tuyau('laniere_G', [o + [-.038, .076, .060], o + [-.006, .118, .096], o + [.004, .100, .136]], [(0, .008, .006), (1, .008, .006)], ROSE, ['pied_G', 'orteil_G'], n=6, anneaux=6, lisse_chemin=1, plume=.5), tuyau('laniere2_G', [o + [.046, .076, .060], o + [.014, .118, .096], o + [.004, .100, .136]], [(0, .008, .006), (1, .008, .006)], ROSE, ['pied_G', 'orteil_G'], n=6, anneaux=6, lisse_chemin=1, plume=.5))
    # ── bâton : haut en couleur, bas en gris, anneau et clochette mi-partie ──
    m = V3(-1, 1, 1); wD, dD = w * m, d * m; mm = s.main; c0 = wD + dD * mm * .62 + V3(0, 0, .012) + V3(math.sin(ANG), -math.cos(ANG), 0) * .012; u = nz(-dD * .93 + V3(0, 0, .30) + V3(-math.sin(ANG), math.cos(ANG), 0) * .26); haut, bas = 1.06, .66; s.os('baton', 'main_D', c0, c0 + u * haut); X = nz(np.cross(u, (0, 0, 1))); Z = nz(np.cross(X, u))
    def pb(c):
        c.fond(GRIS); t0 = haut / (haut + bas); n = 11
        for i in range(n):
            t = i / n; g = t > t0 - .05; c.bande(t, t + 1 / n + .01, (['#8d8898', '#a7a2b2', '#777283'] if g else [OR, '#e0608f', '#56b6c9'])[i % 3])
        for i in range(n * 2): c.ligne([(-180, i / n / 2), (180, i / n / 2 + .03)], 2.6, ENCRE)
    A.aj(tuyau('hampe', [c0 + u * haut, c0 - u * bas], [(0, .013, .013), (.5, .0145, .0145), (1, .012, .012)], pb, 'baton', n=8, anneaux=9, net=1, plume=.9))
    e = c0 + u * (haut + .105); demi = lambda q0, q1, col, br: A.aj(tuyau('anneau', [e + X * math.sin(q) * .112 + u * math.cos(q) * .118 for q in np.radians(np.linspace(q0, q1, 11))], [(0, .015, .015), (.5, .019, .019), (1, .012, .012)], col, 'baton', n=7, anneaux=11, lisse_chemin=1, devant=Z, brille=br)); demi(182, 8, OR, .8); demi(178, 352, GRISF, .5)
    for g, col in ((1, OR), (-1, GRISF)): A.aj(lame('aileron', [e + X * g * .108 + u * .02, e + X * g * .165 + u * .055, e + X * g * .190 + u * .125], [.024, .022, 0], .5, Z, col, 'baton', n=6, brille=.6))
    lc = A.chaine('cloche', 'baton', [e + u * .100, e - u * .055], 1, raide=70, amorti=2.2, max=1.0, poids=1.6)
    def pcl(c): c.fond(OR); c.forme([(-185, -.1), (0, -.1), (0, 1.1), (-185, 1.1)], GRIS); [c.ligne([(-180, t), (180, t)], 3.4, ENCRE) for t in (.22, .80)]; c.trait([(40, .3), (46, .7)], 6, '#ffe2a0'); c.trait([(-60, .3), (-54, .7)], 6, '#d9d5e0')
    A.aj(tuyau('clochette', [e + u * .052, e - u * .070], [(0, .016, .016), (.12, .034, .034), (.55, .046, .046), (.84, .058, .058), (.93, .068, .068), (1, .066, .066)], pcl, lc[0], n=14, anneaux=9, net=.3, devant=Z, brille=.8), boule('battant', e - u * .074, .018, ROSE, lc[0], n=8, m=6, plume=.6), tuyau('attache', [e + u * .108, e + u * .046], [(0, .008, .008), (1, .008, .008)], ENCRE, lc[0], n=6, anneaux=2, plume=.4))
    for i, (g, col) in enumerate(((1, ROSE), (-1, GRIS))): o_ = c0 + u * (haut - .03); P = [o_, o_ + X * g * .06 - u * .09 + Z * .02, o_ + X * g * .11 - u * .24, o_ + X * g * .07 - u * .40, o_ + X * g * .14 - u * .52]; l = A.chaine(f'ruban{i}_', 'baton', P, 4, raide=30, amorti=4, max=.9, poids=.8); A.aj(lame('ruban', P, [.010, .022, .026, .026, .030], .16, Z, lambda c, col=col: (c.fond(col), c.trait([(90, .1), (80, .5), (96, .9)], 3, ENCRE)), ('chaine', ['baton', *l]), n=11, c=6, feuille='ruban%d' % i, plume=.7))
    V_ = dict(trait='#2a0f22', peau=MASQUE, oeil=dict(x=.196, y=.520, l=.150, h=.128, t=.017, blanc='#12080f', iris='#d8578c', pupille='#ffd3e6', forme='fente', rx=.40, ry=.86, repos=.60, queue=-.62, inc=-.02, iy=-.02, pli=0, ombre=0, lueur='#ffffff'), base=dict(c=0.), bouche=dict(y=.80, l=.05, t=.01, non=1))
    return A.fin('Clara', V_, ENCRE, '#8f80b4')
