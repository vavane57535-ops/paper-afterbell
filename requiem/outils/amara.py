"""Amara, la duelliste des Abysses : ombre immense, crinière en désordre, bras droit changé en grande lame, ficelles vertes cousues dans la joue et tendues entre les doigts."""
from renfort import *
ENCRE = '#070b0c'; OMBRE, OMBRE2, ROBE, ROBE2, VERT, VERT2, VERT3, ACIER, ACIER2, CHEV = '#161c21', '#0f1417', '#20302f', '#16211f', '#37ee66', '#2fae6e', '#1c6b47', '#5b6a72', '#38444b', '#1b2126'
def fabrique():
    A = Atelier(H=2.20, tete=.355, epaule=.138, hanche=.074, jambe=.535, bras=.335, avant=.315, main=.115, pied=.20, cou=.13); s, ny, hy, sy, d = A.s, A.ny, A.hy, A.sy, A.d
    A.tete((.156, .176, .154), OMBRE, menton=.30, lueur=.42, plume=1.2); Hc, R, tp = A.Hc, A.R, A.tp; A.cou(.040, OMBRE, .052)
    # ── crinière : grandes mèches brisées, lancées à sa gauche ──
    def pc(c): c.fond(CHEV); c.degrade(.55, 1., VERT3, 0., .9); c.degrade(.86, 1., VERT2, 0., .9); c.trait([(58, .04), (66, .40), (84, .95)], 6, ENCRE, (.1, 1, .8, .1)); c.trait([(118, .14), (112, .55), (95, .92)], 5, ENCRE, (.05, 1, .1)); c.trait([(88, .30), (92, .62)], 3.6, '#3f5a55', (.05, 1, .05))
    A.calotte(CHEV, e=(1.12, 1.11, 1.16), front=.24, n=24, m=14)
    dos = [(180, 0, -.24, .80, (.10, -.10), .110), (158, .12, -.22, .96, (.26, .02), .100), (-158, -.12, -.22, .68, (-.06, -.14), .100), (134, .19, -.17, 1.16, (.44, .10), .090), (-134, -.19, -.17, .98, (-.30, .06), .088), (112, .21, -.08, 1.36, (.46, .22), .074), (-112, -.21, -.08, 1.24, (-.34, .14), .070)]
    for i, (az, x, z, y, (ex, ey), w) in enumerate(dos):
        g = 1 if i % 2 else -1; P = [tp(az, 52, 1.0), tp(az, 14, 1.24), V3(x * 1.25, ny - .02, z), V3(x * 1.05 + g * .05, sy - .20, z - .10), V3(x * 1.75 - g * .07, (sy + y) / 2 - .02, z - .05 - .06 * (i % 3)), V3(x * 1.5 + ex * .6 + g * .05, y + .14, z - .16), V3(x * 1.3 + ex * 1.25, y + ey, z - .20)]
        A.meche(f'dos{i}', P, [w * .55, w * .95, w, w * 1.08, w * .85, w * .60, 0], pc, .34, 15, 5, net=.55, dehors=(math.sin(math.radians(az)) * .9, .08, math.cos(math.radians(az))), taille=(.30, 1.1), dens=.75, raide=60, amorti=6, max=.55, poids=.8)
    for i, (P, w) in enumerate((([(10, 78, 1.02), (52, 70, 1.22), (92, 48, 1.46), (108, 40, 2.15)], .096), ([(30, 66, 1.02), (72, 50, 1.24), (100, 24, 1.52), (112, 26, 2.30)], .092), ([(60, 40, 1.02), (88, 22, 1.26), (106, 0, 1.56), (116, 2, 2.10)], .080), ([(-4, 78, 1.02), (-60, 66, 1.22), (-100, 44, 1.40), (-116, 34, 1.86)], .092), ([(-46, 52, 1.02), (-84, 34, 1.24), (-108, 10, 1.46), (-118, 0, 1.96)], .084), ([(6, 82, 1.03), (150, 82, 1.24), (150, 52, 1.52), (142, 44, 2.25)], .104), ([(-10, 82, 1.03), (-160, 78, 1.24), (-164, 44, 1.50), (-158, 30, 2.05)], .100))):  # crinière jetée en arrière, pointes qui se redressent
        A.meche(f'to{i}', [tp(*p) for p in P], [w * .6, w, w * .70, 0], pc, .46, 9, 2, net=.35, feuille='court', raide=150, amorti=9, max=.35, poids=.6)
    # frange en éclats, une longue mèche en travers du visage
    for i, (P, w) in enumerate((([tp(8, 76, 1.05), tp(-10, 54, 1.24), tp(-20, 32, 1.29), tp(-14, 6, 1.24), tp(-2, -22, 1.20)], .044), ([tp(-24, 74, 1.05), tp(-46, 48, 1.24), tp(-60, 14, 1.30), tp(-64, -24, 1.30), tp(-54, -62, 1.46)], .062), ([tp(18, 76, 1.05), tp(26, 50, 1.24), tp(30, 28, 1.27), tp(20, 8, 1.20)], .046), ([tp(36, 70, 1.05), tp(52, 44, 1.24), tp(60, 16, 1.28), tp(56, -8, 1.22)], .050), ([tp(66, 54, 1.05), tp(78, 20, 1.25), tp(80, -22, 1.30), tp(72, -62, 1.52), tp(88, -78, 1.95)], .054), ([tp(-78, 50, 1.05), tp(-84, 10, 1.25), tp(-84, -36, 1.38), tp(-76, -70, 1.86)], .050))): A.meche(f'fr{i}', P, [w * .7, w, w * .9, w * .55, 0][:len(P)] if len(P) == 5 else [w * .7, w, w * .6, 0], pc, .34, 11, net=.45, feuille='court')
    # ── buste lacé de vert, col déchiré ──
    def pb(c):
        c.fond(ROBE)
        for g in (1, -1): c.forme([(g * 24, -.02), (g * 60, -.02), (g * 92, .22), (g * 80, .60), (g * 96, 1.02), (g * 30, 1.02), (g * 16, .55)], ROBE2); c.trait([(g * 24, 0), (g * 16, .55), (g * 30, 1)], 5); c.trait([(g * 88, .16), (g * 78, .6), (g * 94, 1.)], 5); c.trait([(g * 126, .1), (g * 142, .5), (g * 150, 1)], 5)
        for i in range(6): y = .16 + i * .125; c.ligne([(-18, y), (18, y + .10)], 6, VERT); c.ligne([(18, y), (-18, y + .10)], 6, VERT2)
    A.aj(tuyau('buste', [(0, sy + .02, -.012), (0, sy - .20, -.004), (0, hy + .08, 0)], [(0, .050, .050), (.07, .104, .070), (.16, .134, .086), (.30, .130, .094), (.50, .108, .086), (.70, .086, .072), (.86, .094, .078), (1, .112, .092)], pb, ['bassin', 'colonne', 'torse'], n=22, anneaux=14, sq=2.2, net=.15, dur=.05))
    def col(a, t): q = np.radians(a); h = .15 + .05 * (1 - tri(a / 45.)) - .02 * np.cos(q); r = .062 + .085 * (1 - t) ** 1.2; return np.stack([np.sin(q) * r * 1.15, sy - .012 + h * (1 - t), np.cos(q) * r - .015 - .02 * (1 - t)], -1)
    A.aj(nappe('col', col, 40, 320, 25, 3, .007, lambda c: (c.fond(ROBE), *[c.trait([(q, .05), (q, .95)], 4, ENCRE) for q in range(68, 320, 45)]), ['cou', 'torse'], VERT3, dur=.02))
    # ── longue robe en lambeaux ──
    S = cloche(hy + .115, .22, (.098, .370), (.082, .310), 1.35, 14, .020, bas=lambda a: -.05 + .10 * np.cos(np.radians(a)) + .16 * np.sin(np.radians(a * 7)) * (np.abs(np.sin(np.radians(a * 3.5))) > .2), dz=-.10)
    def dech(a, t): p = S(a, t); k = 1 - tri(a / 24. + .1); p = np.array(p); p[..., 1] += (.30 * (1 - k)) * np.asarray(t) ** 3; return p
    L = A.pans('ro', dech, (25, 75, 125, 180, -125, -75, -25), (.12, .45, .75, .99), 3, cuisse, raide=48, amorti=6, max=.6, poids=1.)
    def pr(c):
        c.fond(ROBE)
        for i in range(15): q = i * 24 + 9.6; c.trait([(q, .04), (q + 2, .4), (q, .97)], 8 if i % 2 else 6, ENCRE, (.1, 1, .5)); c.trait([(q + 11, .10), (q + 12, .42), (q + 9, .66)], 5, ENCRE, (.1, 1, .05))
        for i in range(15): q = i * 24 + 9.6; c.ligne([(q - 12, .72), (q, .985), (q + 12, .72)], 5, VERT2)
    A.aj(nappe('robe', dech, 14, 346, 90, 8, .008, pr, ['bassin', 'colonne', *L], '#0b1110', dur=.05, dens=.42))
    # ── bras gauche fin, longues griffes ; ficelles ──
    a, b, w = A.P('bras_G'), A.P('avant_G'), A.P('main_G'); m = V3(-1, 1, 1)
    A.aj(tuyau('bras_g', bras_droits(A), [(0, .044, .046), (.12, .046, .048), (.45, .034, .036), (.55, .036, .037), (1, .024, .025)], OMBRE, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=11, anneaux=11, net=.15, dur=.025)); A.aj(griffes(A, OMBRE, VERT, r=.0100, g=.62, lueur=.35))
    A.aj(fil('spire', helice(b + d * .02, w - d * .02, .036, 5.2, 34, r2=.029), .0042, VERT, 'avant_G', n=4, anneaux=34, lueur=.5), fil('spire2', helice(a + d * .03, a + d * .20, .050, 2.3, 16, r2=.044), .0042, VERT2, 'bras_G', n=4, anneaux=16, lueur=.3))
    mm = s.main; ez = V3(0, 0, 1); doigt = [w + d * mm * 1.75 + ez * o * mm * 1.4 for o in (.31, .10, -.11, -.31)]
    for i, (o, (dx, dy, dz)) in enumerate(zip(doigt, ((.10, -.42, .22), (.22, -.55, .06), (.16, -.46, -.12), (.30, -.36, -.22)))): P = [o, o + V3(dx * .2, dy * .35, dz * .5), o + V3(dx * .8, dy * .7, dz * .6), o + V3(dx, dy, dz)]; l = A.chaine(f'fi{i}_', 'doigts_G', P, 3, raide=16, amorti=2.6, max=1.1, poids=.5); A.aj(fil('ficelle', P, .0040, VERT, ('chaine', ['doigts_G', *l]), n=4, anneaux=9, lueur=.5))
    # ── bras droit : épaulière d'épines puis immense lame ──
    aD, bD, wD, dD = a * m, b * m, w * m, d * m; out = V3(-math.sin(ANG), math.cos(ANG), 0)
    A.aj(tuyau('bras_d', [aD - dD * .03, aD + dD * .05, bD, bD + dD * .06], [(0, .050, .052), (.14, .060, .060), (.55, .044, .046), (.82, .056, .060), (1, .050, .056)], OMBRE, ['torse', 'epaule_D', 'bras_D', 'avant_D'], n=11, anneaux=9, net=.2, dur=.025))
    pe = lambda c: (c.fond(ACIER2), c.ligne([(0, 0), (0, 1)], 6, VERT2), c.trait([(90, .1), (92, .8)], 5, ENCRE), c.trait([(-90, .1), (-92, .8)], 5, ENCRE))
    for i, (o, v, L_, l) in enumerate(((.02, (-.35, 1., -.10), .27, .050), (.09, (-.85, .85, -.30), .23, .046), (.16, (-1., .35, -.35), .17, .038))): e = aD + dD * o + out * .02; v = nz(V3(v)); A.aj(tranchant(f'epine{i}', [e - v * .04, e + v * L_ * .5 + dD * .01, e + v * L_ + dD * .045], [l * .9, l, l * .55, 0], .42, out * .2 + ez, pe, ['epaule_D', 'bras_D'], n=6, anneaux=7, feuille='epine', dur=.02))
    fd = nz(ez * .86 + out * -.40); Ll = 1.30; o = bD + dD * .02; cb = [o, o + dD * Ll * .25 - fd * .015, o + dD * Ll * .55 - fd * .005, o + dD * Ll * .82 + fd * .055, o + dD * Ll + fd * .16]
    def pl(c):
        c.fond(ACIER); c.forme([(-181, 0), (-128, 0), (-118, .5), (-150, .94), (-181, 1)], ACIER2); c.forme([(181, 0), (128, 0), (118, .5), (150, .94), (181, 1)], ACIER2)
        for g in (1, -1): c.trait([(g * 122, .02), (g * 116, .5), (g * 146, .93)], 7, ENCRE, (1, 1, .3)); c.trait([(g * 60, .10), (g * 58, .30)], 5, '#93a5ad', (.1, 1, .1)); c.trait([(g * 66, .46), (g * 62, .70)], 5, '#93a5ad', (.1, 1, .1)); [c.trait([(g * 128, y), (g * 170, y + .035)], 5, ENCRE, (1, .3)) for y in (.16, .30, .44, .58, .72)]
    A.aj(tranchant('lame', cb, [.050, .098, .118, .126, .122, .098, 0], .20, fd, pl, 'avant_D', n=8, anneaux=17, brille=.7, plume=1.1))
    A.aj(tranchant('fil_lame', [p + fd * q for p, q in zip(cb, (.062, .104, .117, .108, .012))], [.004, .016, .020, .020, .016, .001], .34, fd, VERT, 'avant_D', n=6, anneaux=13, lueur=.55, plume=.4))
    for i, t in enumerate((.20, .40, .60)): q = spline(np.array(cb), 100)[int(t * 99)] - fd * (.10, .118, .112)[i]; A.aj(tranchant('dent', [q + fd * .03, q - fd * .05 - dD * .02, q - fd * .10 - dD * .085], [.050, .036, 0], .34, -dD, ACIER2, 'avant_D', n=6, anneaux=4, brille=.5))
    A.aj(fil('noeud', helice(bD + dD * .03, bD + dD * .17, .078, 3.2, 24, r2=.074), .0055, VERT, 'avant_D', n=5, anneaux=24, lueur=.5))
    for i, (g, L_) in enumerate(((1, .46), (-1, .34))): o = bD + dD * .10 - fd * .07; P = [o, o - fd * .06 + V3(0, -.10, 0), o - fd * .10 + V3(-.05 * g, -L_ * .6, -.03), o - fd * .06 + V3(-.02, -L_, -.05 * g)]; l = A.chaine(f'fl{i}_', 'avant_D', P, 3, raide=18, amorti=3, max=1., poids=.7); A.aj(fil('ficelle', P, .0048, VERT, ('chaine', ['avant_D', *l]), n=4, anneaux=9, lueur=.5))
    # ── jambes interminables, en pointe ──
    A.duo(pointe(A, 'jambe_G', [(0, .070, .078), (.35, .052, .058), (.50, .040, .046), (.60, .046, .054), (.86, .026, .030), (1, .002, .003)], lambda c: (c.fond(OMBRE), c.trait([(-20, .47), (6, .50), (30, .47)], 4, '#3a4a4c'), *[c.ligne([(-180, .64 + i * .05), (180, .67 + i * .05)], 4, VERT2) for i in range(3)]), bas=.0, n=11, anneaux=14))
    q = lambda x, y: (.5 + x, .5 + y); couture = [dict(f='ligne', p=[q(.10, .17), q(.17, .215), q(.25, .20), q(.31, .13)], col=VERT, l=.0065)] + [dict(f='ligne', p=[q(x - .008, y - .022), q(x + .008, y + .022)], col=VERT, l=.0065) for x, y in ((.125, .188), (.165, .210), (.21, .210), (.255, .194), (.292, .155))]
    V_ = dict(trait='#07100c', peau=OMBRE, oeil=dict(x=.190, y=.500, l=.150, h=.120, t=.014, blanc='#22c456', iris='#5cf582', pupille='#04140b', forme='fente', rx=.30, ry=.92, repos=.44, queue=-.56, inc=.05, iy=-.05, pli=0, ombre=0, bas=[.1, .5, .8, .5, .1]), base=dict(c=1.1, w=1.1, dx=.20), marques=couture, bouche=dict(y=.795, l=.085, t=.016, fond='#04140b', langue=VERT3, dents='#d9ffe6', crocs=.8))
    V_['trait'] = '#3fcf86'; V_['oeil']['trait'] = '#050b08'
    return A.fin('Amara', V_, ENCRE, '#7fb8a2')
