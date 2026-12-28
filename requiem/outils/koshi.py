"""Koshi : curieux et chanceux. Énorme tignasse claire et « fluffy », t-shirt au trèfle sur manches rayées, chemise à carreaux nouée à la taille, pansement, treillis, hache de pompier dans le dos."""
from ski import *
ENCRE = '#1b1424'; PEAU, CH1, CH2, CH3, TEE, TEE2, RAY1, RAY2, TREF, TREF2, CAR1, CAR2, CAR3, KAKI, KAKI2, KAKI3, ORA, ORA2, BL, BOIS, BOIS2, ACIER, ACIER2, ROUGE = '#e9d3cc', '#9a6a6c', '#5f3d4c', '#e8c3b2', '#35304a', '#262138', '#e8e1ee', '#524a68', '#6fb562', '#3f7f48', '#a83a4a', '#6e2338', '#d98a86', '#77725f', '#565043', '#928c76', '#d9643f', '#9c3f2c', '#f0eaf2', '#a06f45', '#6f4730', '#9aa3b8', '#dfe6f2', '#c23a3f'
def fabrique():
    s = rig(H=1.60, tete=.335, epaule=.128, hanche=.084, jambe=.455, bras=.205, avant=.200, main=.082, pied=.19, cou=.035); M = []; hy, sy, ny = s.hy, s.sy, s.ny; Hc = V3(0, ny + .163, -.002); R = V3(.178, .166, .168); tp = sur(Hc, R); chs = []; sou = {}
    def chaine(nom, P, k, pere='tete', **o): a = chaine_os(s, nom, coupe_os(P, k), pere); chs.append(a); sou[a[0]] = dict(raide=90, amorti=6, max=.45, poids=.6) | o; return ('chaine', [pere, *a])
    M.append(boule_tete(s, Hc, R, PEAU, n=26, m=17)); M.append(tuyau('cou', [(0, ny + .05, -.01), (0, sy - .06, -.012)], [(0, .048, .046), (1, .060, .052)], PEAU, ['tete', 'cou', 'torse'], n=10, anneaux=4, plume=.6))
    # ── tignasse : grosses touffes molles en couches ──
    def ph(c):
        c.fond(CH1); c.degrade(.0, .50, CH2, .95, 0.); c.degrade(.62, 1., CH3, 0., 1.)
        for a, e, t0 in ((52, 4.2, .26), (92, 6., .16), (134, 4.2, .32)): c.trait([(a, t0), (a + (90 - a) * .2, .55), (90 + (a - 90) * .3, .88)], e, ENCRE, (.1, 1, .1))
        c.trait([(262, .2), (270, .55), (270, .88)], 5, ENCRE)
    M.append(calotte(Hc, R, CH2, k=1.16, front=.36, creux=.20)); f_ = ('c', Hc)
    def touf(nom, az, el, w, L, da, de, k=0, n=8):
        """Touffe épaisse, bout recourbé en crochet ; da, de : dérive du bout en azimut et en élévation."""
        P = [tp(az, el, .95), tp(az - da * .15, el - de * .30, 1. + L * .50), tp(az + da * .25, el - de * .15, 1. + L * 1.02), tp(az + da * .9, el + de * 1.15, 1. + L * 2.0)]
        M.append(lame(nom, P, [w * .95, w * 1.12, w * .66, 0], .60, f_, ph, chaine(nom, P[1:], 2) if k else 'tete', n=n, feuille='touffe', net=.0, taille=(.36, .30), c=7))
    i = 0
    for el, N_, w, L, a0, de, da in ((74, 5, .105, .60, 40, 14, 30), (44, 8, .112, .74, 42, 18, 26), (14, 8, .112, .80, 60, 16, 22), (-16, 7, .102, .72, 78, 12, 24), (-40, 5, .086, .56, 104, 4, 20)):
        for j in range(N_):
            az = a0 + (360 - 2 * a0) * j / (N_ - 1); i += 1; q = math.sin(i * 2.4); s_ = 1 if az < 180 else -1; touf(f't{i}_', az, el + 6 * q, w * (1 + .10 * math.cos(i * 1.7)), L * (1 + .16 * q), s_ * da * (1.1 if j % 2 else -.7), de + 8 * math.cos(i * 3.1), k=1 if i in (7, 12, 15, 20, 23, 27) else 0)
    # frange épaisse, un œil à demi couvert
    me = lambda nom, P, w, ep=.42: M.append(lame(nom, P, w, ep, f_, ph, 'tete', n=9, feuille='touffe', net=.1, taille=(.36, .30)))
    me('fr0', [tp(-4, 78, 1.10), tp(-8, 54, 1.38), tp(-20, 32, 1.40), tp(-44, 16, 1.36)], [.07, .100, .076, 0], .50)
    me('fr1', [tp(18, 72, 1.12), tp(22, 50, 1.37), tp(18, 34, 1.38), tp(-2, 20, 1.32)], [.07, .090, .068, 0], .50)
    me('fr2', [tp(42, 66, 1.12), tp(48, 44, 1.36), tp(54, 26, 1.38), tp(36, 8, 1.36)], [.065, .086, .068, 0], .50)
    me('fr3', [tp(-40, 66, 1.12), tp(-54, 44, 1.38), tp(-64, 20, 1.38), tp(-50, -4, 1.36)], [.065, .090, .070, 0], .50)
    for g in (1, -1): me('fa', [tp(72 * g, 40, 1.12), tp(76 * g, 12, 1.36), tp(76 * g, -16, 1.38), tp(92 * g, -38, 1.62)], [.06, .084, .066, 0], .50)
    # ── t-shirt ample, trèfle à quatre feuilles ──
    def pt(c):
        c.fond(TEE); c.degrade(.6, 1., TEE2, 0., .9); c.bande(-.1, .045, RAY2); c.ligne([(-180, .045), (180, .045)], 3); c.ligne([(-180, .965), (180, .965)], 2.6, RAY2)
        kx, ky, y0 = 40, .165, .42; f = lambda a, r=1.: [(kx * (x * math.cos(a) - y * math.sin(a)), y0 - ky * (x * math.sin(a) + y * math.cos(a))) for x, y in [(0, 0), (.36, .34), (.52, .66), (.42, .92), (.18, .96), (0, .76), (-.18, .96), (-.42, .92), (-.52, .66), (-.36, .34)]]
        c.trait([(0, .42), (5, .56), (16, .66)], 11, TREF2, (1, .8, .6))
        for i in range(4): a = math.pi / 4 + i * math.pi / 2; c.forme(f(a), TREF, True, trait=4.6); c.trait([(kx * -math.sin(a) * .15, y0 - ky * math.cos(a) * .15), (kx * -math.sin(a) * .62, y0 - ky * math.cos(a) * .62)], 3.6, TREF2)
        for g in (1, -1): c.trait([(g * 84, .2), (g * 80, .5), (g * 86, .9)], 4.2); c.trait([(g * 66, .74), (g * 44, .80), (g * 26, .79)], 4.4)
        c.trait([(140, .4), (166, .46), (178, .45)], 4.2); c.trait([(-130, .66), (-156, .72), (-172, .70)], 4.2)
    M.append(robe('tee', [(sy + .012, .072, .062), (sy - .025, .128, .088), (sy - .10, .160, .108), (hy + .20, .156, .116), (hy + .05, .170, .126), (hy - .06, .184, .138)], pt, buste(s, hy - .30, k=.5), n=22, anneaux=13, dur=.05, bouts=(True, False)))
    def pmc(c): c.fond(TEE); c.degrade(.4, 1., TEE2, 0., .9); c.ligne([(-180, .88), (180, .88)], 2.6, RAY2); c.trait([(20, .3), (40, .5), (36, .8)], 4.2); c.trait([(100, .35), (86, .7)], 4.); c.trait([(170, .3), (150, .6)], 4)
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d
    m = tuyau('manchette_G', [a - d * .045 + V3(0, .006, 0), a + d * .02, a + d * .165], [(0, .062, .064), (.3, .080, .082), (1, .104, .102)], pmc, ['torse', 'epaule_G', 'bras_G'], n=14, anneaux=6, bouts=(True, True), net=.5, dur=.03); M += [m, miroite(m)]
    def pr(c):
        c.fond(RAY1)
        for i in range(8): c.bande(.16 + i * .105, .16 + i * .105 + .05, RAY2)
        c.trait([(-60, .52), (-8, .475), (50, .51)], 4); c.trait([(120, .50), (176, .465), (230, .5)], 4)
    M += manches(s, [(0, .044, .046), (.2, .056, .058), (.48, .050, .052), (.58, .060, .060), (.88, .062, .060), (.95, .054, .052), (1, .048, .046)], pr, n=13, anneaux=13)
    # avant-bras bandé (gauche) et main nue
    t_ = lambda u, r, q: b + (w - b) * u + (V3(math.sin(ANG), math.cos(ANG), 0) * math.cos(q) + V3(0, 0, 1) * math.sin(q)) * r
    P = [t_(.42 + .50 * q / 15.7, .066, q) for q in np.linspace(0, 15.7, 30)]; Nn = [nz(p - (b + (w - b) * ((p - b) @ (w - b)) / ((w - b) @ (w - b)))) for p in P]; M.append(sangle('bande', P, Nn, .021, .008, lambda c: (c.fond(BL), *[c.trait([(.2, t), (.7, t + .02)], 2.4) for t in np.linspace(.05, .95, 9)]), 'avant_G', m=30, plume=.7))
    M += mains_s(s, PEAU, ep=1.32, tris=1900)
    # ── chemise à carreaux nouée ──
    def pk(c, na=16, nt=5, a0=0, a1=360):
        c.fond(CAR1)
        for i in range(na): x = a0 + (a1 - a0) * (i + .5) / na; dx = (a1 - a0) / na * .25; c.forme([(x - dx, -.1), (x + dx, -.1), (x + dx, 1.1), (x - dx, 1.1)], CAR2, a=.62)
        for j in range(nt): t = (j + .5) / nt; c.forme([(a0 - 9, t - .22 / nt), (a1 + 9, t - .22 / nt), (a1 + 9, t + .22 / nt), (a0 - 9, t + .22 / nt)], CAR2, a=.62)
        for i in range(na): x = a0 + (a1 - a0) * i / na; c.ligne([(x, -.1), (x, 1.1)], 2.4, CAR3)
        for j in range(nt + 1): c.ligne([(a0 - 9, j / nt), (a1 + 9, j / nt)], 2.4, CAR3)
    NB = 18; de = lambda a: np.where(np.round((a - a[0]) / (a[1] - a[0])).astype(int) % 2, -.030, .02)
    M.append(ouvert('chemise', [(hy + .055, .180, .136, 0, 62), (hy - .02, .200, .160, -.004, 66), (hy - .16, .216, .190, -.016, 74), (hy - .335, .236, .226, -.030, 84)], .016, pk, buste(s, hy - .33, k=.62), n=NB, anneaux=8, bas=de, dur=.05))
    M.append(robe('noue', [(hy + .085, .182, .138), (hy + .070, .194, .150), (hy + .020, .196, .152), (hy + .005, .184, .140)], lambda c: (c.fond(CAR1), c.ligne([(-180, .5), (180, .5)], 3.4), *[c.ligne([(x, 0), (x + 10, 1)], 3, CAR2) for x in range(-170, 180, 24)]), ['bassin', 'colonne'], n=18, anneaux=4, net=1, bouts=(False, False)))
    M.append(boule('noeud', (.022, hy + .040, .166), (.036, .032, .028), CAR2, ['bassin', 'colonne'], n=10, m=7))
    for i, (g, L_) in enumerate(((1, .30), (-1, .25))): P = [(.022, hy + .040, .172), (.022 + .050 * g, hy - .03, .205), (.022 + .062 * g, hy - L_ * .6, .205), (.022 + .080 * g, hy - L_, .222)]; at = chaine('manche_n%d_' % i, P, 2, 'bassin', raide=50, poids=1.6); M.append(sangle('manchen', P, [(.1 * g, .2, 1)] * 4, [.022, .038, .044, .050], .020, lambda c: (pk(c, 3, 5, 0, 1), c.forme([(-.1, .84), (1.1, .84), (1.1, 1.1), (-.1, 1.1)], CAR2, trait=3.4)), at, m=8))
    # ── treillis à grandes poches, bas roulé ──
    def pj(c):
        c.fond(KAKI); c.degrade(.6, 1., KAKI2, 0., .6); plis_jambe(c, 4.6)
        c.forme([(58, .40), (122, .40), (122, .60), (90, .625), (58, .60)], KAKI3, trait=4); c.forme([(54, .385), (126, .385), (126, .445), (90, .475), (54, .445)], KAKI, trait=4); c.forme([(88, .445), (92, .445), (92, .458), (88, .458)], ENCRE)
    M += jambes(s, [(0, .082, .102), (.16, .096, .110), (.40, .098, .104), (.50, .090, .098), (.74, .108, .112), (.92, .116, .120), (1, .104, .108)], pj, bas=.125, n=14, anneaux=13); M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .062, 0)], [(0, .140, .100), (.45, .148, .106), (.8, .125, .096), (1, .06, .07)], KAKI, 'bassin', n=18, anneaux=5, sq=2.4, net=.6))
    an = s.P['pied_G']; m = tuyau('ourlet_G', [an + V3(.012, .165, .004), an + V3(.012, .085, .006)], [(0, .108, .112), (.15, .122, .126), (.85, .122, .126), (1, .104, .108)], lambda c: (c.fond(KAKI3), c.ligne([(-180, .3), (180, .3)], 2.6, KAKI2), c.trait([(-30, .2), (-20, .8)], 3.6), c.trait([(120, .2), (126, .8)], 3.6)), 'jambe_G', n=14, anneaux=4, net=1); M += [m, miroite(m)]
    for m in allege(chaussure(s, semelle=BL, dessus=ORA, langue=BL, lacet=BL, oeillets=None, L=.340, l=.078, h=.066, tige=.19, bout=BL)): M += [m, reflet(m)]
    # ── hache dans le dos (os séparé) ──
    a_, b_ = V3(.235, hy - .16, -.215), V3(-.250, sy + .235, -.215); T = nz(b_ - a_); Y = nz(np.cross((0, 0, 1), T)); Y = Y if Y[0] < 0 else -Y; L = np.linalg.norm(b_ - a_); s.os('hache', 'torse', a_ + T * L * .4, b_); O = lambda x, y=0., z=0.: a_ + T * x + Y * y + V3(0, 0, z)
    M.append(tuyau('manche', [O(-.02, .014), O(L * .25, -.004), O(L * .6, .004), O(L + .05)], [(0, .026, .020), (.06, .019, .016), (.5, .017, .015), (1, .021, .016)], lambda c: (c.fond(BOIS), c.degrade(0, .3, BOIS2, .9, 0.), *[c.bande(.10 + i * .034, .10 + i * .034 + .024, BL) for i in range(5)], c.trait([(20, .4), (26, .6), (18, .8)], 3), c.trait([(-160, .4), (-150, .7)], 3)), 'hache', n=8, anneaux=12, lisse_chemin=1, brille=.2))
    F_ = [(-.050, -.050), (.050, -.050), (.056, .030), (.080, .095), (.140, .170), (.060, .205), (-.040, .205), (-.125, .160), (-.070, .095), (-.056, .030)]
    def pf(c):  # x le long du manche, y vers le tranchant
        c.fond(ROUGE); c.forme([(-.1, -.1), (1.1, -.1), (1.1, .16), (.72, .30), (.5, .32), (.26, .30), (-.1, .16)], ACIER2, trait=4); c.trait([(.2, .1), (.5, .05), (.8, .12)], 3); c.trait([(.34, .5), (.4, .7), (.36, .9)], 4); c.forme([(.6, .52), (.68, .48), (.72, .60), (.62, .64)], ACIER, trait=2.6)
    M.append(extrude('fer', F_, .052, .014, (O(L - .03), T, Y), pf, 'hache', brille=.8)); M.append(extrude('talon', [(-.042, -.045), (.042, -.045), (.030, -.105), (-.030, -.105)], .050, .012, (O(L - .03), T, Y), lambda c: (c.fond(ROUGE), c.bande(.7, 1.1, ACIER)), 'hache', brille=.8))
    B = [(-.110, sy + .010, -.085), (-.112, sy + .012, .030), (-.080, sy - .10, .130), (.030, hy + .30, .142), (.150, hy + .165, .085), (.176, hy + .13, -.02)]; M.append(sangle('sangle', B, [(-.2, 1, -.4), (-.3, 1, .4), (-.2, .3, 1), (0, 0, 1), (.7, 0, .7), (1, 0, 0)], .020, .012, lambda c: (c.fond(BOIS2), c.ligne([(.15, 0), (.15, 1)], 2.2, BOIS), c.ligne([(.85, 0), (.85, 1)], 2.2, BOIS), c.forme([(-.1, .40), (1.1, .40), (1.1, .455), (-.1, .455)], ACIER, trait=3)), ['torse', 'colonne'], m=14))
    # ── visage : curieux, pansement en croix sur la joue ──
    croix = lambda x, y, r, q: [dict(f='poly', p=[(x + math.cos(q + A) * r * m_ - math.sin(q + A) * n_ * .020, y + math.sin(q + A) * r * m_ + math.cos(q + A) * n_ * .020) for m_, n_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], col=c_, **o) for A in (0, 1.5) for c_, o in ((BL, {}), (ENCRE, dict(l=.0065, ferme=1)))]
    MQ = croix(.745, .735, .058, .3) + [dict(f='rond', p=[x, y, .0055], col='#b98a80', m=1) for x, y in ((.60, .665), (.625, .685), (.655, .668))]
    V_ = dict(trait=ENCRE, peau=PEAU, marques=MQ, oeil=dict(x=.200, y=.545, l=.156, h=.150, iris='#7a9a4e', pupille='#1f2216', rx=.40, ry=.80, repos=.60, queue=.02, iy=-.06, inc=-.04, lueur='#ffffff', t=.0145), oeilD=dict(repos=.52), base=dict(c=.85, w=1.1, dx=.15), bouche=dict(y=.785, l=.092, t=.0125))
    return s, M, dict(nom='Koshi', visage=V_, chaines=chs, souples=sou, encre=ENCRE, taille=1.7)
