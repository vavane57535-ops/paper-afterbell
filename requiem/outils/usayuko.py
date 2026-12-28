"""Usayuko, d'après son dessin : tentacules prune à revers blanc, bandeau kaki, tête qui flotte sans cou, col roulé rouge, manches déchirées, mains bandées, rubans ocre, énormes baskets."""
from trait import *
from lysia import Libre, chaine_os, le_long, plateforme
ENCRE = '#1a1130'; TENT, TENT2, REVERS, PEAU, KAKI, ROUGE, COTE, CHEM, CHEM2, TROU, CEINT, PANT, OCRE, ORANGE, METAL, BLANC, VERT, BRUN = '#7e3390', '#5a2470', '#ece0f8', '#bca6e8', '#69744f', '#99323f', '#ab4340', '#9f86d6', '#7f7cca', '#5f549e', '#3a3260', '#523c69', '#e2b261', '#c65a30', '#85799c', '#e2dcf4', '#41703f', '#8a352e'
def mains_dessin(s, peint, ep=1.2, tris=2300, griffe=0., feuille='mains', plume=.8, col=None):
    """Mains dont le dessin est projeté : a = 0 poignet → 1 bout des doigts, t = travers de la main."""
    L = mains(s, '#ffffff', ep=ep, griffe=griffe, tris=tris, plume=plume); W, d, h = s.P['main_G'], s.d, s.main; lo, hi = -h * .55, h * 2.05
    for m, c in zip(L, (1, -1)): q = m.v * [c, 1, 1] - W; m.uv = np.stack([np.clip((q @ d - lo) / (hi - lo), 0, 1), np.clip(.5 + q[:, 2] / (h * 2.0), 0, 1)], 1); m.taille = (hi - lo, h * 2.0); m.a = (0, 1); m.peint = peint; m.feuille = feuille
    return L
def bandage(fond='#dcd4ee', enc='#2a2146', phal=True):
    """Bandes croisées sur la paume, tours serrés sur les doigts."""
    def p(c):
        c.fond(fond)
        for i in range(5): u = .02 + i * .085; c.ligne([(u, -.02), (u + .09, .5), (u + .02, 1.02)], 2.4, enc)
        for i in range(3): u = .06 + i * .12; c.ligne([(u + .10, -.02), (u, 1.02)], 1.8, enc)
        if phal:
            for i in range(9):
                u = .48 + i * .056
                for j in range(5): v = .06 + j * .19; c.ligne([(u, v), (u + .022, v + .09), (u, v + .17)], 2., enc)
            for j in range(4): c.ligne([(.50, .245 + j * .19), (1.02, .245 + j * .19)], 2.2, enc)
    return p
def ruban(nom, Q, U, w, N, peint, att, ep=.010, div=3, biais=.6, plume=.9, feuille='ruban'):
    """Ruban plié : la largeur garde sa direction U, chaque pli est une cassure franche ; bout coupé en biais."""
    Q = np.asarray(Q, float); U, N = nz(U), nz(N); m = len(Q); us = np.linspace(0, m - 1, (m - 1) * div + 1); C = np.stack([np.interp(us, np.arange(m), Q[:, i]) for i in range(3)], 1); W = np.interp(us, np.arange(m), w); T = nz(Q[-1] - Q[-2]); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; D /= D[-1]; v, uv = [], []
    for i in range(len(us)):
        k = max(0, us[i] - (m - 2)) ; b = T * biais * W[i] * k
        for x, z, a in ((1, .5, 0), (1, -.5, 0), (-1, -.5, 1), (-1, .5, 1)): v.append(C[i] + U * x * W[i] + N * z * ep + b * x); uv.append((a, D[i]))
    f = []
    for i in range(len(us) - 1):
        for j in range(4): a, b, c, d = i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + (j + 1) % 4, i * 4 + (j + 1) % 4; f += [(a, b, c), (a, c, d)]
    e = (len(us) - 1) * 4; f += [(0, 1, 2), (0, 2, 3), (e, e + 2, e + 1), (e, e + 3, e + 2)]; L = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); v = np.array(v); f = np.array(f); tri = v[f]; M = Morceau(nom, tri.reshape(-1, 3), np.arange(len(f) * 3), None, np.array(uv)[f].reshape(-1, 2), (max(w) * 2, L), peint, att, a=(0, 1), feuille=feuille, plume=plume); oriente(M); M.n = np.repeat(nz(np.cross(M.v[M.f[:, 1]] - M.v[M.f[:, 0]], M.v[M.f[:, 2]] - M.v[M.f[:, 0]])), 3, 0) if (M.f == np.arange(len(f) * 3).reshape(-1, 3)).all() else norm_l(M.v, M.f, False); return M
def fabrique():
    s = rig(H=1.85, tete=.350, epaule=.152, hanche=.096, jambe=.472, bras=.255, avant=.225, main=.112, pied=.21, cou=.072); M = []; ny, hy, sy = s.ny, s.hy, s.sy; Hc = V3(0, ny + .178, .004); R = V3(.178, .172, .170); chs = []; sou = {}
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    # ── tête flottante ──
    tete = boule('tete', Hc, R, PEAU, 'tete', n=30, m=20, deforme=lambda d: np.stack([1 + .02 * np.exp(-((d[:, 1] + .2) / .35) ** 2) - .06 * np.maximum(-d[:, 1] - .3, 0), np.where(d[:, 1] < 0, 1.0, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)); tete.face = (2.3, Hc[1] + R[1], R[1] * 2); M.append(tete)
    # ── bandeau ──
    M.append(tuyau('bandeau', [Hc + [0, .146, .004], Hc + [0, .052, .006]], [(0, .098, .094), (.10, .118, .114), (.5, .158, .152), (.9, .177, .171), (1, .172, .166)], lambda c: (c.fond(KAKI), c.trait([(-60, .3), (-20, .24), (10, .30)], 3), c.trait([(20, .74), (50, .70)], 3)), 'tete', n=26, anneaux=6, net=1))
    # ── tentacules ──
    def pt(c):
        c.fond(TENT); c.degrade(.0, .25, '#93429f', .8, 0.); c.degrade(.45, 1., TENT2, 0., 1.)
        c.forme([(180, -.05), (366, -.05), (366, 1.05), (180, 1.05)], '#4d2064'); c.forme([(-6, .10), (16, .13), (34, .30), (22, .46), (40, .62), (30, .80), (38, .92), (-6, .985)], REVERS); c.ligne([(-6, .10), (16, .13), (34, .30), (22, .46), (40, .62), (30, .80), (38, .92), (-6, .985)], 5); c.forme([(366, .10), (326, .14), (306, .30), (322, .46), (300, .62), (314, .80), (308, .92), (366, .985)], REVERS); c.ligne([(366, .10), (326, .14), (306, .30), (322, .46), (300, .62), (314, .80), (308, .92), (366, .985)], 5)
        c.trait([(118, .10), (112, .40), (104, .62)], 3.6, ENCRE, (.1, 1, .1)); c.trait([(250, .1), (240, .8)], 4)
    def tent(nom, P, w, i0=None, n=12, ep=.44, net=.55, fin=None, **k):
        att = 'tete'
        if i0 is not None: a = chaine_os(s, 'tt_' + nom, P[i0:]); chs.append(a); sou[a[0]] = dict(raide=80, amorti=6, max=.5, poids=.6); att = ('chaine', ['tete', *a])
        M.append(lame('tent_' + nom, P, w, ep, ('c', Hc - [0, .02, .02]) if fin is None else fin, pt, att, n=n, net=net, feuille='tentacule', **k))
    M.append(boule('calotte', Hc + [0, .014, -.012], R * [1.07, 1.10, 1.10], TENT2, 'tete', n=20, m=12, deforme=lambda d: 1 - .20 * ss(.0, .16, d[:, 2] - .10 - .80 * np.maximum(d[:, 1], 0) ** 1.5 + .35 * np.maximum(-d[:, 1], 0))))
    # face : deux lanières sur le bandeau
    tent('fD', [tp(-6, 82, 1.04), tp(-24, 58, 1.24), tp(-33, 30, 1.31), tp(-34, 2, 1.31), tp(-27, -22, 1.25), tp(-13, -36, 1.18)], [.034, .062, .066, .062, .042, 0], n=13, net=.7)
    tent('fG', [tp(10, 82, 1.04), tp(26, 60, 1.24), tp(40, 38, 1.32), tp(46, 16, 1.32), tp(41, -6, 1.28), tp(31, -12, 1.21)], [.034, .060, .064, .054, .032, 0], n=13, net=.7)
    for g in (1, -1): tent('sommet%d' % g, [tp(4 * g, 88, 1.02), tp(12 * g, 72, 1.22), tp(18 * g, 55, 1.24), tp(20 * g, 44, 1.16)], [.040, .058, .050, .012], n=8, net=.7)
    # joues : coudées vers la mâchoire
    tent('jG', [tp(44, 74, 1.02), tp(60, 46, 1.27), tp(67, 8, 1.33), tp(70, -20, 1.34), tp(52, -46, 1.24)], [.040, .058, .052, .042, 0], net=.75)
    tent('jD', [tp(-44, 74, 1.02), tp(-60, 46, 1.27), tp(-66, 6, 1.33), tp(-68, -26, 1.33), tp(-46, -56, 1.26)], [.040, .058, .054, .046, 0], net=.75)
    # longues : devant, côtés, dos
    tent('devG', [tp(62, 72, 1.02), tp(78, 44, 1.32), tp(80, 6, 1.42), V3(.232, 1.52, .035), V3(.170, 1.385, .135), V3(.118, 1.245, .165), V3(.128, 1.090, .180), V3(.190, 1.045, .195), V3(.235, 1.075, .20)], [.040, .062, .064, .060, .056, .050, .044, .030, 0], 3, n=19, net=.6, fin=('c', Hc - [0, .20, .10]))
    tent('devD', [tp(-62, 72, 1.02), tp(-78, 44, 1.32), tp(-80, 6, 1.42), V3(-.235, 1.52, .030), V3(-.225, 1.40, .105), V3(-.180, 1.27, .150), V3(-.205, 1.17, .175)], [.040, .062, .064, .060, .054, .038, 0], 3, n=15, net=.6, fin=('c', Hc - [0, .20, .10]))
    for g, S in ((1, 'G'), (-1, 'D')):
        tent('c1' + S, [tp(100 * g, 74, 1.02), tp(100 * g, 46, 1.33), tp(100 * g, 8, 1.46), V3(.262 * g, 1.50, -.085), V3(.272 * g, 1.32, -.150), V3(.235 * g, 1.10, -.180), V3(.255 * g, .92, -.175), V3(.315 * g, .84, -.150)], [.042, .064, .066, .062, .058, .052, .040, 0], 3, n=16, net=.6, fin=('c', V3(0, 1.4, .05)))
        tent('c2' + S, [tp(136 * g, 74, 1.02), tp(134 * g, 46, 1.33), tp(134 * g, 6, 1.42), V3(.165 * g, 1.48, -.200), V3(.180 * g, 1.26, -.225), V3(.140 * g, 1.02, -.235), V3(.165 * g, .82, -.230), V3(.130 * g, .70, -.210)], [.044, .068, .070, .066, .060, .054, .040, 0], 3, n=16, net=.6, fin=(.35 * g, 0, -1))
    for x, b, y in ((.062, .010, .60), (-.050, -.035, .66)): az = 180 - 22 * np.sign(x); tent('d%d' % (x > 0), [tp(az, 72, 1.04), tp(az, 44, 1.33), tp(az, 4, 1.40), V3(x, 1.47, -.225), V3(x + b, 1.24, -.250), V3(x - b, .98, -.255), V3(x + b * 2, .80, -.245), V3(x + b * 4, y, -.225)], [.046, .072, .074, .070, .064, .056, .040, 0], 3, n=16, net=.6, fin=(.12 * np.sign(x), 0, -1))
    # ── col roulé ──
    def pc(c):
        c.fond(COTE); c.bande(-.1, .07, '#3d1526')
        for i in range(16): a = -180 + i * 22.5; c.ligne([(a, .08), (a + 3, .94)], 7)
        c.ligne([(-180, .97), (180, .97)], 7)
    M.append(tuyau('col', [(0, ny - .010, -.002), (0, sy - .052, -.008)], [(0, .088, .082), (.12, .100, .094), (.6, .106, .098), (1, .102, .092)], pc, ['cou', 'torse'], n=22, anneaux=5, net=1, dur=.02, bouts=(False, False)))
    def pr(c):
        c.fond(ROUGE); c.trait([(-26, .57), (6, .53), (24, .555)], 7, plein=(1, .7, .15)); c.trait([(-58, .46), (-46, .62), (-52, .74)], 5); c.trait([(62, .40), (50, .56), (54, .70)], 5); c.trait([(-30, .92), (4, .86), (34, .90)], 5); c.trait([(-14, .13), (-4, .20)], 5); c.trait([(28, .74), (48, .66)], 4.4)
        for g in (1, -1): c.trait([(g * 96, .22), (g * 92, .6), (g * 95, 1)], 5); c.trait([(g * 176, .30), (g * 140, .36)], 5); c.trait([(g * 172, .72), (g * 144, .64)], 5)
        c.trait([(150, .5), (180, .54)], 5); c.trait([(-180, .54), (-160, .52)], 4)
    M.append(tuyau('pull', [(0, sy - .022, -.012), (0, hy + .050, 0)], [(0, .098, .086), (.05, .150, .098), (.12, .174, .108), (.32, .160, .114), (.66, .134, .102), (1, .134, .104)], pr, ['bassin', 'colonne', 'torse'], n=26, anneaux=14, sq=2.5, net=.6, dur=.055, bouts=(False, True)))
    # ── manches de chemise déchirées ──
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; P = [a - d * .030 + [0, -.006, 0], a + [0, -.004, 0], b, w - d * .006]
    def etoile(c, x, y, rx, ry, col, k=7, ph=.3, trait=3.6): c.forme([(x + math.cos(ph + i * math.pi / k) * rx * (1 if i % 2 == 0 else .45), y + math.sin(ph + i * math.pi / k) * ry * (1 if i % 2 == 0 else .45)) for i in range(2 * k)], col, trait=trait)
    def pm(c, col=CHEM):
        c.fond(col); c.degrade(.55, 1., nuance(col, .84), 0., .9)
        for A in (0, 180, -180):
            c.trait([(A - 20, .10), (A - 34, .26), (A - 30, .38)], 4.6, TROU); c.trait([(A + 36, .12), (A + 10, .34)], 4.6, TROU); c.trait([(A - 6, .20), (A - 12, .40)], 4.2, TROU)
            for i in range(4): c.trait([(A - 44 + i * 9, .62 + i * .07), (A - 4 + i * 8, .58 + i * .07), (A + 14 + i * 6, .54 + i * .075)], 4.4, TROU, (.1, 1, .1))
            c.trait([(A + 44, .47), (A + 14, .52), (A + 2, .60)], 5.4)
        etoile(c, 74, .53, 26, .075, TROU); etoile(c, -58, .30, 9, .022, '#4a4080', 5, 1., 3); c.forme([(20, .205), (30, .195), (33, .215), (24, .23)], '#4a4080', trait=3); etoile(c, -120, .76, 16, .045, TROU, 6, .8)
        c.trait([(86, .18), (94, .30), (88, .40)], 5)
    m = tuyau('manche_G', P, [(0, .046, .052), (.09, .068, .070), (.24, .073, .071), (.42, .062, .060), (.50, .060, .060), (.58, .068, .066), (.78, .062, .060), (.95, .051, .050), (1, .046, .045)], pm, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=18, anneaux=18, net=.75, dur=.022); q = m.uv[:, 0]; m.v += d * ((m.uv[:, 1] > .97) * .010 * np.sign(np.sin(q * 2 * np.pi * 6)))[:, None]; m.n = norm_l(m.v, m.f); m2 = reflet(m, 'manche_D'); m.peint = lambda c: pm(c, CHEM2); M += [m, m2]
    M += mains_dessin(s, bandage(), ep=1.32, tris=2400)
    m = tuyau('bandes_G', [w - d * .040, w + d * .040], [(0, .040, .040), (.5, .045, .043), (1, .042, .044)], lambda c: (c.fond('#dcd4ee'), [c.ligne([(-200 + i * 60, -.05), (-130 + i * 60, 1.05)], 2.6, '#2a2146') for i in range(7)], [c.ligne([(-170 + i * 90, 1.05), (-120 + i * 90, -.05)], 2.2, '#2a2146') for i in range(4)]), ['avant_G', 'main_G'], n=14, anneaux=4, net=1, plume=.7); M += [m, reflet(m)]
    # bracelet clouté (poignet gauche)
    o = w - d * .012; M.append(tuyau('bracelet', [o - d * .024, o + d * .024], [(0, .056, .056), (.1, .061, .061), (.9, .061, .061), (1, .056, .056)], lambda c: (c.fond(BRUN), c.bande(.26, .74, VERT), c.bande(.42, .58, OCRE), c.ligne([(-180, .26), (180, .26)], 2.4), c.ligne([(-180, .74), (180, .74)], 2.4)), 'avant_G', n=18, anneaux=4, net=1))
    ex = nz(np.cross((0, 0, 1), d))
    for i in range(8):
        q = i / 8 * 2 * math.pi + .2; r = ex * math.cos(q) + V3(0, 0, 1) * math.sin(q)
        if i % 2: M.append(boule('clou', o + r * .061, .0125, BLANC, 'avant_G', n=8, m=5, plume=.6, brille=.9)); M.append(boule('clou2', o + r * .0705, .0055, ENCRE, 'avant_G', n=6, m=4, plume=0))
        else: M.append(tuyau('pique', [o + r * .058, o + r * .074, o + r * .098], [(0, .013, .013), (.4, .012, .012), (1, .001, .001)], BLANC, 'avant_G', n=8, anneaux=3, net=1, plume=.6, brille=.9))
    # ── ceintures ──
    M.append(tuyau('ceinture', [(0, hy + .092, .002), (0, hy + .030, .004)], [(0, .150, .118), (.14, .160, .128), (.86, .165, .133), (1, .156, .124)], lambda c: (c.fond(CEINT), [c.forme([(q - 4.5, -.1), (q + 4.5, -.1), (q + 4.5, 1.1), (q - 4.5, 1.1)], '#574b85', trait=4.4) for q in (-150, -84, -48, 48, 84, 150, 180, -180)]), ['bassin', 'colonne'], n=26, anneaux=4, sq=2.5, net=1))
    M.append(extrude('boucle', [(-.046, .036), (.040, .038), (.050, .030), (.050, -.030), (.040, -.038), (-.046, -.036)], .020, .006, ((-.012, hy + .062, .136), (1, 0, -.05), (0, 1, 0)), lambda c: (c.fond(METAL), c.ligne([(.80, 0), (.80, 1)], 4), c.trait([(.12, .3), (.5, .24)], 3, '#b3a8c8')), 'bassin', brille=.8))
    def lani(nom, P, g, w=.027): M.append(lame(nom, P, [w, w, w, w], .22, ('c', V3(.02 * g, hy - .02, 0)), lambda c: (c.fond(CEINT), c.ligne([(20, 0), (20, 1)], 3, '#574b85'), c.ligne([(160, 0), (160, 1)], 3, '#574b85')), 'bassin', n=15, c=6, dos=1., feuille='laniere'))
    lani('sangle', [V3(.040, hy + .050, .136), V3(.110, hy - .030, .138), V3(.190, hy - .125, .095), V3(.226, hy - .160, .010), V3(.205, hy - .100, -.075), V3(.150, hy + .050, -.105)], 1)
    lani('sangle2', [V3(-.080, hy + .050, .130), V3(-.150, hy - .030, .122), V3(-.206, hy - .070, .030), V3(-.196, hy - .020, -.060), V3(-.150, hy + .050, -.100)], -1, .022)
    # ── pantalon ──
    h, k, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']
    def pp(gauche):
        def f(c):
            c.fond(PANT); c.degrade(.55, 1., '#3f3560', 0., .9)
            c.trait([(66, .05), (34, .10), (-20, .125)], 7, plein=(.9, 1, .1)); c.trait([(50, .135), (22, .17)], 5.4); c.trait([(-34, .40), (-4, .455), (30, .43)], 6, lisse=False); c.trait([(8, .50), (-12, .54)], 5); c.trait([(38, .52), (16, .72)], 6)
            c.trait([(-52, .94), (-30, .825), (-2, .800), (14, .845), (20, .95)], 7.4, plein=(.15, 1, .9, .7, .15), lisse=False); c.trait([(-10, .86), (6, .95)], 6); c.trait([(34, .80), (50, .93)], 6); c.trait([(-58, .60), (-34, .76)], 6)
            c.trait([(150, .12), (178, .17)], 6); c.trait([(-176, .18), (-140, .10)], 6); c.trait([(140, .50), (176, .45)], 6); c.trait([(-170, .56), (-130, .50)], 6); c.trait([(130, .94), (158, .80), (178, .78)], 7, lisse=False); c.trait([(-160, .92), (-140, .80)], 6); c.trait([(-104, .3), (-96, .5), (-104, .7)], 5)
            if gauche:  # zigzag orange du genou à l'ourlet
                z = [(64, .33), (78, .47), (62, .55), (96, .70), (76, .78), (100, .88), (84, 1.05)]; e = [15, 13, 9, 15, 10, 14, 13]; c.forme([(x - q, t) for (x, t), q in zip(z, e)] + [(x + q, t + .02) for (x, t), q in zip(z[::-1], e[::-1])], ORANGE, trait=6); c.forme([(46, .50), (38, .60), (62, .62)], '#a8452a', trait=5)
        return f
    C = [(0, .074, .108), (.10, .102, .122), (.36, .102, .110), (.46, .092, .102), (.62, .104, .116), (.82, .124, .142), (1, .140, .160)]
    for S in 'GD':
        m = tuyau('jambe_G' if S == 'G' else 'jambe_D', [h + [-.012, .040, 0], h + [.006, -.06, .002], k + [.016, 0, .006], an + [.020, .055, .012]], C, pp(S == 'G'), ['bassin', 'cuisse_G', 'jambe_G'], n=24, anneaux=20, sq=2.3, net=.6, dur=.032, bouts=(True, False), feuille='jambe' + S)
        q = np.radians(m.uv[:, 0] * 360 - 180); t = m.uv[:, 1]; m.v[:, 1] += t ** 8 * (.026 * np.sign(np.sin(q * 4 + .5)) * np.abs(np.sin(q * 4 + .5)) ** .6 + .080 * np.maximum(np.cos(q), 0) ** 2); m.v[:, 0] = np.maximum(m.v[:, 0], .006); m.n = norm_l(m.v, m.f)
        if S == 'D': fe = m.feuille; m = reflet(m); m.feuille = fe
        M.append(m)
    M.append(tuyau('hanches', [(0, hy + .066, 0), (0, hy - .070, 0)], [(0, .146, .114), (.45, .158, .124), (.8, .14, .11), (1, .06, .07)], lambda c: (c.fond(PANT), c.trait([(14, .1), (16, .5), (2, .74)], 5)), 'bassin', n=22, anneaux=5, sq=2.4, net=.6))
    # sangle de cuisse, pattes métalliques et rubans flottants (jambe gauche)
    cu = lambda ang, y, r: V3(h[0] + .010 + math.sin(math.radians(ang)) * r * .96, y, .004 + math.cos(math.radians(ang)) * r)
    M.append(tuyau('tour_cuisse', [(h[0] + .008, hy - .205, .003), (h[0] + .010, hy - .250, .003)], [(0, .108, .117), (.15, .114, .124), (.85, .114, .124), (1, .108, .117)], lambda c: (c.fond(OCRE), c.forme([(-100, -.1), (24, -.1), (30, 1.1), (-100, 1.1)], ORANGE), c.ligne([(24, 0), (30, 1)], 4), c.ligne([(-180, .04), (180, .04)], 4), c.ligne([(-180, .96), (180, .96)], 4)), 'cuisse_G', n=22, anneaux=4, sq=2.3, net=1))
    def po(c): c.fond(OCRE); c.degrade(.30, 1., '#b0542c', 0., 1.); c.trait([(.30, .36), (.44, .46), (.42, .82)], 5.5, ENCRE, (.1, .8, 1)); c.ligne([(-.1, .333), (1.1, .333)], 3.4)
    for i, (ang, y, r, os_, P, wd) in enumerate(((34, hy - .150, .134, 'cuisse_G', [V3(0, -.026, .0), V3(.030, -.150, .040), V3(.125, -.205, .030), V3(.265, -.240, -.010)], .046), (84, hy - .225, .128, 'cuisse_G', [V3(.0, -.026, 0), V3(.050, -.120, -.050), V3(.115, -.200, -.090), V3(.190, -.330, -.120)], .040), (50, hy - .420, .118, 'jambe_G', [V3(0, -.026, .0), V3(.050, -.105, .030), V3(.120, -.185, .020), V3(.190, -.330, -.010)], .044))):
        o = cu(ang, y, r); X = V3(math.cos(math.radians(ang)), 0, -math.sin(math.radians(ang))); M.append(extrude('patte', [(-.048, .042), (.048, .050), (.052, -.036), (-.044, -.044)], .034, .007, (o + [0, .004, 0], X, (0, 1, 0)), lambda c: (c.fond(METAL), c.ligne([(0, .74), (1, .70)], 4), c.trait([(.2, .22), (.7, .18)], 3, '#b3a8c8')), os_, brille=.7)); Q = [o + p for p in P]; a_ = chaine_os(s, f'ruban{i}_', Q[1:], os_); chs.append(a_); sou[a_[0]] = dict(raide=70, amorti=5, max=.6, poids=.4); U = nz(X + [0, .30, .25]); M.append(ruban(f'ruban{i}', Q, U, [wd * .85, wd, wd * 1.05, wd * .85], np.cross(U, nz(Q[-1] - Q[0])), po, ('chaine', [os_, *a_])))
    # ── baskets ──
    L_, l_, h_ = .390, .096, .078
    def ps(c):
        c.fond(BLANC)
        for g in (1, -1): c.forme([(g * 128, 1.1), (g * 112, .52), (g * 58, .52), (g * 36, 1.1)], BRUN, trait=4.4); c.forme([(g * 186, -.1), (g * 150, -.1), (g * 141, 1.1), (g * 186, 1.1)], VERT, trait=4.4); c.forme([(g * 186, .34), (g * 164, .34), (g * 156, 1.1), (g * 186, 1.1)], BRUN, trait=3.6)
    SM, x0, z0, zc = plateforme(s, L_, l_, h_, ps, lambda c: (c.fond(BLANC), c.forme([(-.1, .3), (1.1, .3), (1.1, .62), (-.1, .62)], BRUN, trait=4), [c.ligne([(-.1, .66 + i * .06), (1.1, .66 + i * .06)], 4) for i in range(6)], [c.ligne([(-.1, .04 + i * .06), (1.1, .04 + i * .06)], 4) for i in range(5)]), dx=.012, haut=1.0, bas=.94); M += SM + [reflet(m) for m in SM]
    def pd(c):
        c.fond(BLANC)
        for g in (0, 1):
            y = lambda q: 1 - q if g else q
            c.forme([(.13, y(-.05)), (.22, y(.34)), (.30, y(.34)), (.27, y(.09)), (.66, y(.05)), (.66, y(-.05))], '#4a4068', trait=4)
            c.forme([(.27, y(.07)), (.31, y(.30)), (.42, y(.20)), (.54, y(.37)), (.60, y(.33)), (.62, y(.05))], BRUN, trait=5); [c.forme([(.335 + i * .012 + .007 * math.cos(q), y(.10 + i * .055 + .012 * math.sin(q))) for q in np.linspace(0, 6.28, 9)], OCRE) for i in range(3)]
            c.forme([(.61, y(-.05)), (.60, y(.13)), (.68, y(.25)), (.82, y(.26)), (1.05, y(.40)), (1.05, y(-.05))], VERT, True, trait=5); c.forme([(-.05, y(-.05)), (-.05, y(.36)), (.10, y(.30)), (.13, y(-.05))], VERT, trait=5); c.forme([(-.05, y(.02)), (-.05, y(.18)), (.07, y(.14)), (.08, y(.02))], BRUN, trait=4)
        
    m = boule('bout', (x0, h_ * .96, z0 + L_ * .800), (l_ * .87, .080, L_ * .178), lambda c: (c.fond(VERT), c.forme([(-190, -.1), (-190, .40), (-120, .40), (-60, .34), (-20, .27), (20, .27), (60, .34), (120, .40), (190, .40), (190, -.1)], BLANC, trait=5), c.ligne([(-180, .36), (180, .36)], .1)), 'orteil_G', n=18, m=10, deforme=lambda d: np.stack([1 + .10 * np.maximum(-d[:, 2], 0), np.where(d[:, 1] < 0, .4, 1.), np.ones(len(d))], 1)); M += [m, reflet(m)]
    for m in chaussure(s, semelle=BLANC, dessus=BLANC, langue=BLANC, lacet='#f2edf9', oeillets='#ecc25c', L=L_, l=l_ * .97, h=h_ * 1.02, tige=.180):
        if m.nom == 'semelle': continue
        if m.nom == 'basket': m.peint = pd
        if m.nom == 'langue': m.peint = lambda c: (c.fond(BLANC), c.forme([(.24, .14), (.76, .14), (.70, .55), (.30, .55)], VERT, True, trait=3))
        m.v = np.stack([x0 + (m.v[:, 0] + .008 - x0) * .94, m.v[:, 1], zc + (m.v[:, 2] - zc) * .955], 1); M += [m, reflet(m)]
    q = lambda P, x0=.205, s_=1: [(.5 + s_ * (x0 + x * .165), .535 + y * .15) for x, y in P]; SO, MA = '#5a2a5e', '#9880cc'; k = lambda P, col, **o: dict(f='poly', p=P, col=col, **o); fer = lambda P, l=.0085, col=ENCRE: [k(P, MA), dict(f='ligne', p=P, col=col, l=l, ferme=1)]
    MQ = [*[dict(z, m=1) for z in fer([(.705, .810), (.795, .785), (.752, .885)])], *fer(q([(-.92, -1.02), (-.52, -1.22), (-.46, -.90), (-.78, -.66)]), .0075) , *fer(q([(-.26, -1.28), (.70, -1.42), (1.30, -1.0), (1.22, -.82), (.66, -1.16), (-.20, -.98)]), .0075), *fer(q([(-.86, -1.0), (.3, -1.36), (1.2, -1.0), (1.1, -.82), (.3, -1.12), (-.70, -.74)], .205, -1), .0075)]
    for z in MQ[2:]: z['col'] = SO if not z.get('l') else ENCRE
    for P in ([(.425, .43), (.375, .60), (.345, .70)], [(.300, .55), (.375, .66), (.445, .745)]): MQ.append(dict(f='ligne', p=P, col='#6f55ac', l=.0125))
    V_ = dict(trait=ENCRE, peau=PEAU, marques=MQ, oeil=dict(x=.205, y=.545, l=.164, h=.150, iris='#5d5576', pupille='#1a1130', rx=.21, ry=.46, repos=.60, queue=-.20, iy=-.32, vers=-.36, inc=.20, t=.0165, pli=0), oeilD=dict(vers=.56), base=dict(c=1., w=1.1, dx=.12), bouche=dict(x=.02, y=.795, l=.105, t=.0155))
    return s, M, dict(nom='Usayuko', visage=V_, chaines=chs, souples=sou, encre=ENCRE)
