"""Actes F (l'horloge explose, chute, nouvel affrontement), G (corps à corps final) et H (silence) — temps 144 à la fin."""
from .base import *
from .base import _e, compo
from .ab import COURSE_E
from .de import BOULE_T, COURSE_T, POING_T

def courseO(S, v, **k):
    lg = k.pop('lignes', True)
    course(S, v, lignes=False, **k)
    S.ton(**CIEL_OR)
    if lg and v > 30:
        S.lignes(int(14 + v * .16), 0 if k.get('sens', 1) > 0 else 180, v=v * 1.6, al=.6, coul=(255, 232, 190))


def cielO(S, v=(0, 0), **k):
    ciel_seul(S, v, **k)
    S.ton(**CIEL_OR)


def courO(S, hor=560, soleil=True, **k):
    cour(S, hor, **k)
    S.ton(**SOL_OR)
    if soleil:
        S.lumiere(960, hor - 60, 900, (255, 170, 70), .6, 'halo', p=.4)


PIECES = ((150, 140, 130), (206, 160, 70), (240, 234, 214))


def rouage(S, x, y, r, a, coul=(206, 158, 74), p=1.):
    """Roue dentée (contour noir) qui tourne."""
    n = 12
    P = []
    for i in range(n * 4):
        b = a + i * TAU / (n * 4)
        P.append(S.ecran(x + math.cos(b) * r * (1. if i % 4 < 2 else .8), y + math.sin(b) * r * (1. if i % 4 < 2 else .8), p))
    q = np.round(P).astype(np.int32)
    cv2.fillPoly(S.im, [q], bgr(coul))
    cv2.polylines(S.im, [q], True, bgr((40, 24, 22)), max(2, int(6 * S.R)), cv2.LINE_AA)
    c = tuple(int(v) for v in S.ecran(x, y, p))
    e = S._ech(p)
    cv2.circle(S.im, c, int(r * .55 * e), bgr([v * .72 for v in coul]), -1, cv2.LINE_AA)
    for i in range(4):
        b = a + i * TAU / 4
        d = tuple(int(v) for v in S.ecran(x + math.cos(b) * r * .6, y + math.sin(b) * r * .6, p))
        cv2.line(S.im, c, d, bgr(coul), max(2, int(r * .16 * e)), cv2.LINE_AA)
    cv2.circle(S.im, c, int(r * .16 * e), bgr((40, 24, 22)), -1, cv2.LINE_AA)


# =================================================================== F : 144-160
@M.plan(2, sons=[(0, 'explose', 1.4), (0, 'metal_gros', 1.1), (4, 'verre_gros', 1.), (10, 'metal', .8), (18, 'metal', .7)])
def f1_explosion_horloge(S):
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 4:
        return S.silhouettes([(TN, 'incruste1', 880, 560, 11, 1, 0), (E, '1_14', 1130, 580, 11, -1, 0)], x=960, larg=(380 + 90 * t, 560 + 120 * t), sol=880, cone=(255, 236, 200))
    k = t - 4
    S.cam.z = kf(k, (0, 1.5), (8, 1.06, 'out'), (30, 1.))
    S.cam.r = 3
    S.fond('ciel', 300, -380, p=.2)
    S.objet('ecole', 960, 1530, .95)
    nuit = clamp(1 - k / 12)
    S.ton(mul=tuple(a * nuit + b * (1 - nuit) for a, b in zip(NUIT_B['mul'], CIEL_OR['mul'])), add=(10, 2, 4))
    X, Y = 960, 330
    S.rayons(X, Y, 30, (255, 220, 150), .7 * clamp(1 - k / 9), r0=260) if k < 9 else None
    r = kf(k, (0, 200), (10, 520, 'out'), (28, 640))
    for j in range(9):
        a = j * TAU / 9
        S.fumee(X + math.cos(a) * r * .6, Y + math.sin(a) * r * .5, 240, k + j % 3, 34, var=j, n=13, coul='creme' if j % 3 else 'gris')
    S.eclat(X, Y, 620, k, 'feu', 1, 16, tenu=6)
    S.lumiere(X, Y, r * 1.3, (255, 190, 90), clamp(1.1 - k / 16), 'halo')
    S.lumiere(X, Y, r * .6, BLANC, clamp(1 - k / 7), 'boule')
    S.onde(X, Y, r * 1.6, .7 * clamp(1 - k / 18))
    S.debris(X, Y, k, 40, 44, g=1.3, ouv=180, taille=(14, 60), coul=PIECES)
    rg = alea('rou')
    for j in range(7):
        a, v = rg.uniform(0, TAU), rg.uniform(14, 34)
        rouage(S, X + math.cos(a) * v * k, Y + math.sin(a) * v * k + .7 * k * k, rg.uniform(40, 110), k * .16 * (1 if j % 2 else -1))
    for (c, i, sx, v) in ((TN, 'projete1' if k % 6 < 3 else 'projete2', -1, 1), (EN, 'projete1' if k % 6 < 3 else 'projete2', 1, -1)):
        S.perso(c, i, X + sx * (60 + 15 * k), Y + 6 * k + .4 * k * k, 6, vers=v)
    S.secoue(k, 66, 22)


@M.plan(4, sons=[(6, 'gros', 1.), (18, 'gros', 1.), (30, 'gros', 1.1), (42, 'mega', .9), (12, 'metal', .6), (36, 'metal', .6), (19, 'aie', .5), (43, 'mal', .6)])
def f2_chute_a_deux(S):
    """Ils tombent au milieu des rouages et se battent en tombant."""
    t = S.t
    S.cam.r = kf(t, (0, -7), (S.n, 7))
    S.cam.z = kf(t, (0, 1.12), (S.n, 1.))
    cielO(S, (0, 70), nuages=False)
    S.fond('ville', 500, base=1500 - 6 * t, p=.4, ech=1.2)
    S.lignes(40, 90, 260, .55, coul=(255, 236, 200))
    rg = alea('rouages')
    for j in range(9):
        x, r, v = rg.uniform(60, 1860), rg.uniform(50, 190), rg.uniform(10, 26)
        y = (rg.uniform(0, 1500) - v * t) % 1700 - 300
        if j < 6:
            rouage(S, x, y, r, t * .1 * (1 if j % 2 else -1) + j)
        else:
            S.debris(x, y, 1, 3, 40, var=j, coul=PIECES, taille=(30, 80))
    H = (6, 18, 30, 42)
    n = sum(t >= h for h in H)
    k = t - H[n - 1] if n else 99
    C = (960 + 60 * math.sin(t * .1), 540)
    pr = (('crochet2', 'joue1', -1), ('ventre1', 'genou1', 1), ('genou1', 'ventre1', -1), ('tete_arriere1', 'uppercut2', 1))       # (Erzo, Tango, qui frappe)
    ec = 190 if k < 7 else kf(k, (7, 190), (9, 380, 'out'), (12, 230, 'in2'))
    e = 12.5
    if n and k < 7:
        ie, it, q = pr[n - 1]
        A, V, v = ((EN, ie), (TN, it), -1) if q < 0 else ((TN, it), (EN, ie), 1)
        xa = C[0] - v * 150 + v * 3 * k
        xv, yv, X, Y = contact(*A, xa, C[1], e, v, *V, -v)
        S.eclat(X, Y, 340, k, 'feu' if q < 0 else 'vert', n, 10, tenu=2)
        S.perso(*V, xv + 9 * k * v, yv, e, vers=-v)
        S.perso(*A, xa, C[1], e, vers=v)
        impact_devant(S, k, X, Y, 190, n, A=30)
        return
    S.perso(TN, 'esquive2' if n % 2 else 'garde1', C[0] - ec, C[1] + 20 * math.sin(t * .2), e, vers=1)
    S.perso(EN, 'garde1' if n % 2 else 'esquive2', C[0] + ec, C[1] - 20 * math.sin(t * .2), e, vers=-1)


@M.plan(1.5, sons=[(2, 'sol', 1.3), (2, 'mega', .8), (3, 'gravats', 1.)])
def f3_atterrissage(S):
    t = S.t
    S.cam.z = kf(t, (0, 1.2), (2, 1.2), (10, 1., 'out'))
    courO(S, 540)
    for x, c in ((470, VERT), (1450, ORANGE)):
        if t < 4:
            S.cone(x, -900, x, 860, 40, 260, c, .9)
        k = t - 2
        S.fissures(x, 890, 420, int(x), 12, 11, plat=.27, g=clamp(k / 3))
        for j in range(4):
            S.fumee(x + (-200, 200, -90, 90)[j], 870 - 40 * (j > 1), 170, k - j * .5, 26, var=j, n=11, dirn=(180, 0, 215, -35)[j])
        S.debris(x, 880, k, 20, 38)
    if t >= 2:
        S.perso(TG, '10_2', 470, 896, 10, vers=1, anc='p')
        S.perso(EN, 'marteau3' if t < 12 else 'ramasse1', 1450, 896, 10, vers=-1, anc='p')
    S.secoue(t - 2, 50, 16)


@M.plan(2.5, sons=[(2, 'voix/film2/chronox_v2_8', 1.1), (4, 'ambiance/vent/vent_parc_01', .5), (29, 'mat', .9)])
def f4_enfin(S):
    """Au soleil couchant. Tango s'essuie la bouche, puis sourit : enfin un adversaire. Erzo fait craquer ses poings."""
    t = S.t
    if t < 24:
        decor(S, d=1.5 * t, z=2.1, flou=9, lum=.95)
        S.lumiere(300, 500, 900, (255, 200, 110), .45, 'halo')
        x = kf(t, (0, 700), (24, 750))
        S.perso(*((TN, 'essuie1') if t < 13 else (TG, '12_4')), x, 640, 23, vers=1)
        S.titre('Tango: Voilà. Là, on s\'amuse.', TANGO_C)
    else:
        decor(S, d=400 - 1.5 * t, z=2.1, flou=9, lum=.95)
        k = t - 29
        S.perso(E, '1_10' if t < 29 else '0_11' if t < 32 else '0_13', kf(t, (24, 1250), (42, 1200)), 620, 25, vers=-1)
        if 0 <= k < 9:
            S.lumiere(1010, 690, 330 * (1 - k / 9), (255, 236, 190), .9, 'halo')
            S.onde(1010, 690, 80 + 90 * k, .5 * (1 - k / 9))
            S.secoue(k, 14, 7)


@M.plan(1, sons=[(0, 'dash', .9), (0, 'cri', .9)])
def f5_erzo_court(S):
    t = S.t
    S.cam.r = -5
    S.cam.z = kf(t, (0, 1.), (S.n, 1.16, 'in2'))
    pres(S, 150, -1)
    S.ton(**CIEL_OR)
    S.cone(2500, 560, 1050, 580, 50, 380, ORANGE, .75)
    S.perso(E, boucle(COURSE_E, t, 2), 1000 - 3 * t, 600, 20, vers=-1)


@M.plan(1, sons=[(0, 'dash', .9)])
def f6_tango_court(S):
    t = S.t
    S.cam.r = 5
    S.cam.z = kf(t, (0, 1.), (S.n, 1.16, 'in2'))
    pres(S, 150, 1)
    S.ton(**CIEL_OR)
    S.cone(-600, 560, 850, 580, 50, 380, VERT, .75)
    S.perso(T, boucle(COURSE_T, t, 2), 920 + 3 * t, 600, 19, vers=1)


@M.plan(.5, sons=[(2, 'pierre', .9)])
def f7_pas_erzo(S):
    t = S.t
    decor(S, d=-130 * t, z=2.6, hor=620, v=120, dy=60)
    S.perso(E, '3_9' if t < 4 else '3_10', 1000 - 16 * t, 300, 40, vers=-1)
    S.fumee(1300, 930, 240, t * 2, 18, n=12, dirn=0)


@M.plan(.5, sons=[(2, 'pierre', .9)])
def f8_poing_tango(S):
    t = S.t
    decor(S, d=130 * t, z=2.3, v=120)
    S.perso(TG, '2_5' if t < 4 else '2_6', 700 + 16 * t, 640, 42, vers=1)
    S.eclairs(1000, 560, 360, VERT, 5, var=t // 2)


@M.plan(2, sons=[(0, 'dash', .7), (20, 'effort', .9)])
def f9_contre_jour(S):
    """Soleil au ras du sol : deux silhouettes se ruent l'une sur l'autre."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.5, 'in2'))
    S.cam.y = kf(t, (0, 540), (S.n, 700, 'in2'))
    S.aplat((255, 196, 96), (255, 120, 60))
    S.fond('ciel', 500, -760, p=.15, al=.45)
    S.lumiere(960, 690, 1100, (255, 236, 170), .9, 'halo')
    S.lumiere(960, 700, 250, BLANC, 1., 'boule')
    S.rayons(960, 700, 20, (255, 244, 200), .4, r0=260, pas=4)
    S.fond('ville', 300, base=790, ech=.8, p=.4, teinte=((120, 40, 40), .82, 1.))
    q = np.round([S.ecran(-400, 770), S.ecran(2400, 770), S.ecran(2400, 1500), S.ecran(-400, 1500)]).astype(np.int32)
    cv2.fillPoly(S.im, [q], bgr((74, 24, 34)))
    d = kf(t, (0, 860), (S.n - 4, 190, 'lin'), (S.n, 90, 'lin'))
    for c, i, s, col, v in ((T, boucle(COURSE_T, t, 2), -1, VERT, 1), (E, boucle(COURSE_E, t, 2), 1, ORANGE, -1)):
        x = 960 + s * d
        S.cone(x + s * 700, 760, x, 750, 6, 110, col, .7)
        if t > S.n - 7:
            i = '7_2' if c == T else '1_14'
        S.perso(c, i, x, 800, 9, vers=v, anc='p', lum=.12, contour=(255, 214, 140))
        S.fumee(x + s * 110, 800, 80, (t + 3) % 14, 14, var=t // 14 + (s > 0) * 9, n=7, coul='brun')


# =================================================================== G : 160-196
@M.plan(2.5, sons=[(0, 'explose', 1.3), (0, 'mega', 1.2), (6, 'grondement', 1.), (6, 'crash', .8)])
def g1_choc_des_poings(S):
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 3:
        return S.noir_etoile(960, 560, 520 + 160 * t, var=90)
    if t < 5:
        return S.silhouettes([(T, '7_2', 700, 600, 13, 1, 0), (E, '1_14', 1230, 600, 13, -1, 0)], x=960, larg=(420, 760), sol=860, cone=(255, 240, 210))
    k = t - 5
    S.cam.z = kf(k, (0, 1.3), (6, 1., 'out'), (40, 1.08))
    S.cam.r = kf(k, (0, -6), (36, 4))
    decor(S, z=1.5, lum=.82)
    X, Y = 960, 570
    if k < 8:
        S.rayons(X, Y, 30, r0=260, al=.8 * (1 - k / 8))
    S.fissures(X, 960, 900, 7, 14, 12, plat=.25, g=clamp(k / 8))
    vib = 4 * (1 if t % 2 else -1)
    xt, xe = X - pointe(T, '7_2', 'avant', 1)[0] * 16 - 6, X - pointe(E, '1_14', 'avant', -1)[0] * 16 + 6
    S.eclat(X, Y, 470, k, 'feu', 3, 14, tenu=20)
    for j in range(4):
        q = k - 7 * j
        if 0 <= q < 15:
            S.onde(X, Y, 90 + 100 * q, .7 * (1 - q / 15), (255, 240, 210))
    S.perso(T, '7_2', xt + vib, 640, 16, vers=1)
    S.perso(E, '1_14', xe - vib, 640, 16, vers=-1)
    S.eclairs(X, Y, 560, VERT, 4)
    S.eclairs(X, Y, 460, (255, 190, 90), 4, var=k // 3 if k % 3 else None)
    S.debris(X, 980, k, 30, 38, g=.9, ouv=85, taille=(12, 50))
    impact_devant(S, k, X, Y, 300, A=54)
    S.secoue(1 + k % 2, 9, 5)


# (Erzo, Tango, qui touche : E / T / parade)
ECH = [('erzon:crochet2', 'tangon:joue1', 'E'), ('erzon:bloque_pied1', 'tangon:tournant2', 'p'), ('erzon:ventre1', 'tangon:genou1', 'T'), ('9_11', 'tangon:tete_arriere1', 'E'),
       ('erzon:garde1', '7_7', 'p'), ('erzon:joue1', '7_2', 'T'), ('erzon:genou1', 'tangon:ventre1', 'E'), ('1_14', '7_2', 'c')]


@M.plan(4, sons=[(0, 'coup', 1.), (8, 'bloc', 1.), (16, 'gros', .9), (24, 'gros', .9), (32, 'bloc', 1.), (40, 'gros', .9), (48, 'gros', 1.), (56, 'mega', 1.),
                 (17, 'aie', .4), (41, 'aie', .5), (4, 'souffle', .5), (20, 'souffle', .5), (36, 'souffle', .5), (52, 'souffle', .6)])
def g2_echange(S):
    """Huit coups en quatre temps, au contact : on touche, on pare, on encaisse, on rend."""
    t = S.t
    n = min(7, int(t // (S.n / 8)))
    k = t - n * S.n / 8
    ie, it, q = ECH[n]
    S.cam.r = (-5, -2, 4, 6, 2, -3, -6, 0)[n]
    S.cam.z = (1., 1.14, 1.02, 1.2, 1.05, 1.16, 1.08, 1.25)[n] + .012 * k
    S.cam.x = 960 + (-60, 40, 90, -90, 60, 100, -80, 0)[n]
    e = 16
    (cE, ie), (cT, it) = pz(E, ie), pz(T, it)
    if q == 'E':
        xe, ye = 1200, 620
        xv, yv, X, Y = contact(cE, ie, xe, ye, e, -1, cT, it, 1, yv=600, prof=6)
        xt, yt = xv - 5 * k, yv
        if k >= 5:
            cT, it = corps_a(cT, it, k)
    else:
        xt, yt = 700 if q in 'pc' else 720, 620
        xv, yv, X, Y = contact(cT, it, xt, yt, e, 1, cE, ie, -1, yv=620 if q in 'pc' else 600, prof=2 if q in 'pc' else 6)
        xe, ye = xv + (5 * k if q == 'T' else 1.5 * k), yv
        if k >= 5 and q == 'T':
            cE, ie = corps_a(cE, ie, k)
    (c1, i1), (c2, i2) = pz(E, ECH[n][0]), pz(T, ECH[n][1])           # cadré sur les poses du contact : tout le monde en entier
    cadre(S, (c1, i1, 1200 if q == 'E' else xv, ye, e, -1), (c2, i2, xv if q == 'E' else xt, yt, e, 1), marge=40)
    decor(S, d=420 * n + (-6 if q == 'E' else 6) * k, z=1.7)
    S.eclat(X, Y, 380 if q in 'ET' else 250, k, {'E': 'feu', 'T': 'vert', 'p': 'sable', 'c': 'feu'}[q], n, 10, tenu=3)
    if q == 'p' and k < 7:
        S.onde(X, Y, 80 + 80 * k, .6 * (1 - k / 7))
    a = ((cE, ie, xe, ye, -1), (cT, it, xt, yt, 1))
    for c, i, x, y, v in (a[::-1] if q == 'E' else a):
        S.perso(c, i, x, y, e, vers=v)
    impact_devant(S, k, X, Y, 170, n, A=22)


@M.plan(3, sons=[(0, 'dash', .8), (10, 'explosion1', 1.), (10, 'gros', .7), (22, 'explosion1', 1.), (22, 'gros', .7), (32, 'explosion2', 1.), (32, 'gros', .8), (40, 'explosion2', 1.), (40, 'mega', .8)])
def g3_deux_lumieres(S):
    """Au-dessus de la ville : on ne voit plus que deux traits, rouge et vert, qui se percutent."""
    t = S.t
    S.cam.r = kf(t, (0, 3), (S.n, -5))
    S.cam.z = kf(t, (0, 1.), (S.n, 1.15))
    S.fond('ciel', 1500, -420, p=.1)
    S.fond('ville', 400, base=930, ech=1.2, p=.3)
    S.fond('toits', 100, base=1230, ech=.9, p=.7)
    S.ton(**CIEL_OR)
    S.ton((.50, .40, .56), (6, 0, 16))                       # crépuscule : les deux lumières ressortent
    P = [(960, 1000), (560, 420), (1330, 300), (820, 560), (1500, 640), (1500, 640)]
    T0 = [0, 10, 22, 32, 40, 99]
    n = max(i for i in range(6) if T0[i] <= t)

    def pos(q, s):
        q = max(0, q)
        i = max(j for j in range(5) if T0[j] <= q)
        a, b = P[i], P[i + 1]
        u = clamp((q - T0[i]) / (T0[i + 1] - T0[i]))
        L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        w = math.sin(u * math.pi) * 300 * s * (1 if i % 2 else -1)
        uu = _e(u, 'in2') * .6 + u * .4
        return a[0] + (b[0] - a[0]) * uu + nx * w, a[1] + (b[1] - a[1]) * uu + ny * w
    for j in range(1, n + 1 if n < 5 else 5):
        k = t - T0[j]
        if 0 <= k < 16:
            X, Y = P[j]
            S.lumiere(X, Y, 500, (255, 220, 150), .7 * (1 - k / 16), 'halo')
            S.eclat(X, Y, 240, k, 'feu', j, 11, tenu=2)
            S.onde(X, Y, 80 + 75 * k, .85 * (1 - k / 16))
            if k == 0:
                S.zfin = 1.04
            S.secoue(k, 30, 9)
    for s, c in ((1, (255, 60, 30)), (-1, VERT)):
        tr = [pos(t - j * .8, s) for j in range(12, -1, -1)]
        S.arc_trainee(tr, 60, c, .95, .5)
        S.lumiere(*tr[-1], 110, c, 1., 'halo')
        S.lumiere(*tr[-1], 34, BLANC, 1., 'boule')


@M.plan(1, sons=[(0, 'dash', .6), (3, 'gros', 1.2), (3, 'cri', .6)])
def g4a_crochet(S):
    t = S.t
    if t < 3:
        S.cam.r = 6
        decor(S)
        S.perso(T, '7_1', 700, 610, 19, vers=1)
        return elan(S, t, 3, EN, 'crochet1', 1900, 1260, 640, 20, -1, ORANGE)
    frappe(S, t - 3, EN, 'crochet2', TN, 'ventre1', 1230, 640, 20, -1, True, 'feu', prof=8, dy=-1, roul=6, tenu=8, r=500, ejec=5)


@M.plan(1, sons=[(2, 'gros', 1.2), (2, 'aie', .7)])
def g4b_coude(S):
    t = S.t
    S.cam.r = 7
    if t < 2:
        decor(S)
        S.perso(EN, 'crochet3', 1290, 630, 19, vers=-1)
        return elan(S, t, 2, T, '8_1', 200, 600, 620, 20, 1, VERT)
    frappe(S, t - 2, TN, 'coude1', EN, 'joue1', 620, 620, 21, 1, True, 'vert', prof=5, roul=0, tenu=8, r=500, etin=(200, 255, 170), ejec=5)


@M.plan(1, sons=[(2, 'mega', .9), (2, 'mal', .6)])
def g4c_genou(S):
    t = S.t
    S.cam.r = -8
    if t < 2:
        decor(S)
        S.perso(TN, 'coude1', 700, 620, 19, vers=1)
        return elan(S, t, 2, EN, 'ramasse1', 1500, 1200, 720, 19, -1, ORANGE)
    frappe(S, t - 2, EN, 'genou1', TN, 'tete_arriere1', 1190, 680, 20, -1, True, 'feu', prof=5, dy=-4, roul=0, tenu=8, r=520, ejec=4)


@M.plan(3, sons=[(0, 'souffle', 1.2), (4, 'souffle', 1.2), (14, 'mega', 1.4), (14, 'boum2', .8), (16, 'mal', .7), (16, 'aie', .7)])
def g5_coup_croise(S):
    """Les deux bras se croisent… et les deux poings touchent en même temps."""
    t = S.t
    h = 11
    if t < h:
        S.cam.r = -8
        decor(S, z=1.9, flou=6, lum=.8)
        u = _e(t / h, 'in2')
        S.cone(-900, 840, -160 + 700 * u, 780, 40, 250, VERT, .8)
        S.cone(2820, 520, 2080 - 700 * u, 600, 40, 250, ORANGE, .8)
        S.perso(T, '7_2', -160 + 700 * u, 760, 34, vers=1)
        S.perso(E, '1_14', 2080 - 700 * u, 590, 34, vers=-1)
        return
    if t == h:
        return S.blanc()
    if t < h + 3:
        return S.noir_etoile(960, 480, 420 + 260 * (t - h), var=t)
    k = t - h - 3
    S.cam.z = kf(k, (0, 1.3), (5, 1., 'out'), (40, 1.12, 'lin'))
    S.cam.r = kf(k, (0, 5), (34, 1))
    if k < 12:
        S.fond_rayons((40, 8, 30), (255, 190, 110), 960, 470, var=t // 2, contraste=1.2)
    else:
        decor(S, z=1.7, lum=.85)
    e = 19
    X = 960
    # chacun a le poing dans la joue de l'autre
    xe = X + 235
    xt = X - 235
    S.eclat(X - 130, 430, 420, k, 'feu', 5, 14, tenu=20)
    S.eclat(X + 130, 430, 420, k, 'vert', 6, 14, tenu=20)
    S.perso(T, '7_2', xt - 1.2 * k, 640, e, vers=1, rot=-7 - .15 * k)
    S.perso(E, '1_14', xe + 1.2 * k, 640, e, vers=-1, rot=7 + .15 * k)
    impact_devant(S, k, X, 470, 340, A=56)
    S.etincelles(X, 460, k % 12, 24, 44, (255, 230, 160), k // 12)


@M.plan(2, sons=[(0, 'gravats', .7), (8, 'charge', .9), (8, 'dbz/aura/aura_pulsee_02', .8), (18, 'elec', .6), (24, 'cri', 1.)])
def g6_a_fond(S):
    """Écran coupé : les deux montent à fond."""
    def g(s):
        s.cam.r = -3
        decor(s, lum=.6)
        s.ton((.62, 1., .80))
        aura_x = 560
        s.aura(aura_x, 560, 420 + 12 * (s.t % 3), 560, 'vert', .95, q=10)
        s.perso(TG, '5_14' if s.t > 6 else '5_13', aura_x, 620, 18, vers=1)
        s.eclairs(aura_x, 600, 520, VERT, 5)
        s.debris(aura_x, 1040, s.t, 12, 24, g=.2, ouv=50)

    def d(s):
        s.cam.r = 3
        decor(s, lum=.68)
        s.aura(1420, 560, 420 + 12 * (s.t % 3), 560, 'feu', .95, q=10)
        s.perso(EN, 'cri1' if s.t % 4 < 2 else 'cri2', 1420, 640, 18, vers=-1)
        s.eclairs(1420, 600, 520, (255, 190, 90), 5)
        s.debris(1420, 1040, s.t, 12, 24, g=.2, ouv=50)
    S.partage(g, d, 1090, 830)
    S.secoue(1 + S.t % 2, 9, 5)
    S.zfin = 1 + .003 * S.t


@M.plan(2.5, sons=[(2, 'gros', 1.2), (20, 'dbz/divers/tonal_court_01', .5), (27, 'mega', 1.3), (27, 'mal', .8)])
def g7_coup_de_boule(S):
    """Le poing de Tango s'écrase sur son front. Erzo ne recule pas. Il l'empoigne : coup de boule."""
    t = S.t
    h = 27
    if t < h - 9:
        S.cam.r = 3
        S.cam.z = kf(t, (0, 1.12), (4, 1., 'out'), (20, 1.3, 'in2'))
        S.cam.x = kf(t, (0, 960), (20, 1080))
        S.cam.y = 520
        decor(S, z=1.7, lum=.85)
        xv, yv, X, Y = contact(T, '7_2', 560, 560, 20, 1, E, '8_18', -1, yv=650, prof=4)
        if t < 12:
            S.eclat(X, Y, 330, t, 'vert', 3, 10)
        S.perso(E, '8_18', xv, yv, 20, vers=-1)
        S.perso(T, '7_2', 560, 560, 20, vers=1)
        if t > 10:
            S.ting(xv - 80, yv - 50, 60 + 40 * (t - 10), (255, 120, 60), 1.)
        impact_devant(S, t, X, Y, 190, A=20)
        return
    if t < h:
        k = t - h + 9
        S.cam.r = kf(k, (0, 0), (9, 5))
        S.cam.z = 1.1 + .01 * k
        decor(S, z=1.7, lum=.85)
        S.perso(TN, 'garde1', 700, 610, 20, vers=1)
        S.perso(EN, 'tete1', 1180 + 5 * k, 610, 21, vers=-1)
        return
    frappe(S, t - h, EN, 'tete2', TN, 'tete_arriere1', 1200, 600, 21, -1, True, 'feu', prof=6, roul=-7, tenu=9, r=600, A_=50, R=270, dy=-1, ejec=8, z=((0, 1.25), (4, 1., 'out'), (16, 1.06)))


@M.plan(3, sons=[(0, 'rafale', 1.2), (14, 'rafale', 1.2), (0, 'cri', 1.), (33, 'mega', 1.2), (34, 'mal', .8)])
def g8_deluge(S):
    """Déluge de poings d'Erzo, puis le dernier le décolle."""
    t = S.t
    h = 30
    if t < h:
        S.cam.z = kf(t, (0, 1.15), (h, 1.02))
        S.cam.r = -3 + 1.3 * math.sin(t * .8)
        decor(S, d=-24 * t, v=24)
        x = 1250 - 4 * t
        n = t // 3
        ie = 'rafale%d' % (n % 3 + 1)
        it = ('joue1', 'ventre1', 'joue2', 'tete_arriere1', 'ventre2')[n % 5]
        xv, yv, X, Y = contact(EN, ie, x, 620, 17, -1, TN, it, 1, prof=5)
        xt = .35 * xv + .65 * (x - 560)                          # il tressaute à chaque coup sans traverser l'écran
        S.perso(TN, it, xt + 6 * (t % 2), .4 * yv + .6 * 600, 17, vers=1)
        S.perso(EN, ie, x, 620, 17, vers=-1)
        for j in range(2):
            rg = alea('del', n, j)
            S.eclat(X + rg.uniform(-60, 60), 580 + rg.uniform(-170, 170), rg.uniform(130, 220), t % 3 + 1 + j, 'feu', n + 9 * j, 8)
        S.etincelles(X, Y, t % 7, 14, 44, (255, 220, 130), t // 7, dirn=180, ouv=80)
        S.secoue(3, 16, 14)
        return
    if t < h + 3:
        S.cam.r = 6
        decor(S)
        S.perso(TN, 'joue2', 700, 610, 19, vers=1)
        S.perso(EN, 'crochet1', 1300 - 12 * (t - h), 640, 20, vers=-1)
        return
    S.cam.r = 6
    frappe(S, t - h - 3, E, '1_15', TN, 'joue1', 1330, 640, 22, -1, True, 'feu', prof=5, roul=0, tenu=9, r=560, dv=6, A_=50, ejec=12)


@M.plan(1.5, sons=[(0, 'grondement', 1.1), (0, 'dbz/divers/craquement_01', .8), (12, 'voix/film2/chann_v2_1', 1.2)])
def g9_la_tour_tombe(S):
    """Au-dessus : un pan entier de la tour se détache. Dessous : Chann."""
    t = S.t
    S.cam.r = -3
    courO(S, 600, ecole=True)
    k = kf(t, (0, 0), (S.n, 1, 'in2'))
    y = -40 + 400 * k
    ombre_ = 260 + 260 * k
    S.ombre(520, 930, ombre_, .6)
    S.perso('chann', '9_3' if t < 9 else '30_9' if t % 6 < 3 else '30_10', 520, 930, 7.5, vers=1, anc='p')
    for dx, dy, r, v in ((-300, -60, 170, 21), (300, -90, 200, 22), (-170, 180, 130, 23), (210, 170, 150, 24), (0, -230, 190, 25)):
        S.bloc(560 + dx, y + dy, r, .3 * v + .3 * k, v, lum=.82)
    S.objet('horloge', 560, y, .56, 'c', rot=-14 + 10 * k)
    S.fissures(560, y, 330, 5, 7, 9, g=.9)
    S.objet('aiguille_h', 560, y, .56, 'c', rot=46 + 10 * k)
    S.objet('aiguille_m', 560, y, .56, 'c', rot=-20 + 60 * k)
    S.debris(560, y + 200, t % 14, 10, 14, var=t // 14, dirn=90, coul=PIECES)
    S.titre('Chann: ERZO !', (255, 170, 60))


@M.plan(1, sons=[(0, 'dbz/divers/tonal_court_01', .6), (8, 'dash', 1.)])
def g10_il_choisit(S):
    """Tango est à sa merci. Il tourne la tête."""
    t = S.t
    if t < 9:
        decor(S, d=2 * t, z=2.4, flou=11, lum=.8)
        S.perso(E, '1_10' if t < 4 else '25_17', 960, 720, 40, vers=-1 if t < 4 else 1)
        S.ting(1080, 520, 60 + 50 * t, (255, 220, 150), .8) if t > 4 else None
    else:
        decor(S, d=-140 * t, v=120)
        x = kf(t, (9, 1200), (S.n, 200, 'in2'))
        S.cone(2400, 700, x, 520, 40, 260, ORANGE, .8)
        S.perso(EN, 'poings1', x, 520, 17, vers=-1, etire=(4, 1.25), flou=(60, 6))


@M.plan(2, sons=[(3, 'mega', 1.2), (3, 'crash', 1.3), (3, 'metal_gros', 1.), (8, 'verre_gros', .8)])
def g11_il_la_brise(S):
    t = S.t
    if t < 2:
        return S.noir_trace(1700, 1200, 860, 400, var=130, etoile=t == 1, ep=380, coul=(255, 232, 196))
    if t == 2:
        return S.blanc()
    k = t - 3
    S.cam.z = kf(k, (0, 1.25), (5, 1., 'out'), (30, 1.06))
    S.cam.r = 5
    cielO(S, (0, 0), nuages=False)
    X, Y = 800, 400
    if k < 8:
        S.rayons(X, Y, 30, (255, 236, 190), .7 * (1 - k / 8), r0=300)
    S.eclat(X, Y, 640, k, 'feu', 4, 16, tenu=8)
    rg = alea('morceaux')
    for j in range(13):
        a, v = rg.uniform(0, TAU), rg.uniform(12, 38)
        x, y = X + math.cos(a) * (120 + v * k), Y + math.sin(a) * (90 + v * k) + .6 * k * k
        if j % 4 == 0:
            rouage(S, x, y, rg.uniform(60, 120), k * .15 + j)
        else:
            S.bloc(x, y, rg.uniform(60, 170), k * .06 * (1 if j % 2 else -1) + j, 30 + j, lum=.85)
    S.debris(X, Y, k, 34, 48, ouv=180, coul=PIECES, taille=(12, 46))
    if k < 11:
        S.perso(E, '8_3', X + 130, Y + 250, 15, vers=-1)
    else:
        S.perso(E, '8_2', X + 130 + 4 * (k - 11), Y + 250, 15, vers=1)
    S.arc_trainee([(1700 - 60 * i, 1200 - 50 * i) for i in range(12)], 220, ORANGE, .7 * clamp(1 - k / 14))
    impact_devant(S, k, X, Y, 330, A=56)


@M.plan(1, sons=[(3, 'sol', 1.), (8, 'gravats', .9)])
def g12_chann_sauve(S):
    """Les morceaux tombent de chaque côté d'elle."""
    t = S.t
    courO(S, 560)
    S.perso('chann', '9_10', 960, 900, 8.5, vers=-1, anc='p', ombre=902)
    for j, (x, s) in enumerate(((430, 200), (1500, 230), (180, 150), (1780, 160))):
        k = t - 2 - j
        y = 900 - max(0, -k) * 170
        S.bloc(x, min(860, y), s, j, 40 + j, lum=.85)
        if k >= 0:
            S.fumee(x, 890, 190, k, 24, var=j, n=11)
            S.debris(x, 860, k, 8, 26, var=j)
            S.secoue(k, 30, 9)


def enlace(S, x, y, e):
    """Tango tient Erzo par derrière : Erzo, dos à lui, regarde vers la droite et se débat."""
    fx, fy = repere(TN, 'enserre1', 'frappe', 1)
    tx, ty = repere(EN, 'enserre1', 'touche', 1)
    X, Y = x + fx * e, y + fy * e
    S.perso(EN, 'enserre1', X - tx * e + 40, Y - ty * e, e, vers=1)
    S.perso(TN, 'enserre1', x, y, e, vers=1)
    return X, Y


@M.plan(1.5, sons=[(0, 'claque', 1.2), (0, 'dbz/divers/tonal_glisse_01', .4), (4, 'voix/film2/chronox_v2_6', 1.1)])
def g13_par_derriere(S):
    """Deux bras se referment sur lui, par derrière."""
    t = S.t
    S.cam.z = kf(t, (0, 1.2), (4, 1., 'out'), (S.n, 1.12))
    S.cam.r = -4
    decor(S, d=1.5 * t, z=1.9, flou=5, lum=.8)
    X, Y = enlace(S, 800 + 3 * (t % 2), 620, 19)
    if t < 5:
        S.lumiere(X, Y, 300 * (1 - t / 5), BLANC, 1., 'halo')
    S.eclairs(X, Y, 300, VERT, 3)
    S.titre('Tango: T\'aurais dû me finir.', TANGO_C)


@M.plan(1, sons=[(3, 'mega', 1.3), (3, 'mal', 1.)])
def g14_ventre(S):
    t = S.t
    S.cam.r = 6
    if t < 3:
        decor(S)
        S.perso(EN, 'enserre1', 1220, 610, 19, vers=1) if t < 1 else S.perso(EN, 'joue2', 1240, 610, 19, vers=-1)
        return elan(S, t, 3, T, '7_1', 200, 580, 640, 21, 1, VERT)
    frappe(S, t - 3, T, '7_2', EN, 'ventre1', 590, 640, 21, 1, True, 'vert', prof=6, dy=-1, roul=0, tenu=12, r=600, etin=(200, 255, 170), A_=52, R=280, ejec=3)


@M.plan(1.5, sons=[(0, 'dbz/charge/charge_montee_02', .7), (14, 'souffle', 1.3), (16, 'cri', .9)])
def g15_souleve(S):
    """Tango l'emporte au-dessus des nuages, à bout de bras."""
    t = S.t
    S.cam.r = kf(t, (0, 4), (S.n, -8))
    S.cam.z = kf(t, (0, 1.), (S.n, 1.2, 'in2'))
    cielO(S, (0, -60), ny=700)
    S.lumiere(960, 300, 800, (255, 220, 150), .7, 'halo')
    y = 640 - 2 * t
    S.cone(930, 1500, 930, y + 120, 30, 200, VERT, .5)
    S.aura(950, y, 300, 380, 'vert', .8, q=9)
    colle(S, TN, 'saisit2', 930, y + 60, 15, 1, EN, 'souleve3', prof=1, tr=2 * (t % 2))
    S.eclairs(960, y - 100, 460, VERT, 4)


def colle_pieds(S, x, y, e):
    """Les deux semelles de Tango posées en (x, y)."""
    fx, fy = repere(TN, 'ecrase_pieds1', 'frappe', 1)
    S.perso(TN, 'ecrase_pieds1', x - fx * e, y - fy * e, e, vers=1)


@M.plan(3.93, sons=[(0, 'dash', 1.2), (12, 'gros', 1.1), (13, 'mal', .7), (20, 'dbz/charge/charge_montee_04', .8), (34, 'dash', 1.), (44, 'cri', .8)])
def g16_chute_finale(S):
    """La même chute que tout à l'heure, à l'envers des rôles : Erzo dessous, Tango dessus."""
    t = S.t
    if t < 30:
        S.cam.r = kf(t, (0, -10), (30, -4))
        cielO(S, (0, 140), x0=1200)
        S.lignes(26, 90, 320, .55, coul=(255, 236, 200))
        ye = 700 + 14 * math.sin(t * .7)
        S.cone(1010, ye - 1400, 1010, ye, 30, 420, VERT, .8)
        i = 'projete1' if t % 8 < 4 else 'projete2'
        S.perso(EN, i, 1000, ye, 13, vers=-1)
        tx, ty = repere(EN, i, 'touche', -1)
        if t < 12:
            S.perso(TG, '5_11', 1000 + tx * 13, ye - kf(t, (0, 760), (12, 430, 'in2')), 13, vers=1)
        else:
            colle_pieds(S, 1000 + tx * 13, ye + (ty - 2) * 13, 13)       # les deux semelles sur le ventre d'Erzo
            S.lumiere(1000 + tx * 13, ye + ty * 13, 260 * clamp(1 - (t - 12) / 6), BLANC, 1., 'halo') if t < 18 else None
        S.eclairs(960, 560, 520, VERT, 4)
        return
    k, n = t - 30, S.n - 30
    S.cam.r = kf(k, (0, 24), (n, -6))
    S.cam.z = kf(k, (0, .55), (n, 3.4, 'in'))
    S.fond('sol_dessus', 1500, -1300, 1.7, p=1.)
    S.ton(**SOL_OR)
    S.ton((.82, .82, .86))
    S.cam.z = 1.
    S.concentration(960, 540, 60, 480, .6)
    e = kf(k, (0, 17), (n, 7, 'lin'))
    S.ombre(960, 560, 50 + 170 * k / n, .6)
    S.cone(300, -500, 950, 520, 380, 110, VERT, .8)
    i = 'projete1' if t % 8 < 4 else 'projete2'
    S.perso(EN, i, 980, 600, e, vers=-1)
    tx, ty = repere(EN, i, 'touche', -1)
    colle_pieds(S, 980 + tx * e, 600 + (ty - 2) * e, e)
    S.secoue(1 + t % 2, 6 + 14 * k / n, 6)


# =================================================================== H : la musique s'arrête net
@M.plan(6.2, sons=[(0, 'explose', 1.6), (0, 'mega', 1.3), (4, 'grondement', .8), (16, 'gravats', 1.), (40, 'cailloux', .8), (70, 'cailloux', .5), (30, 'ambiance/vent/vent_parc_01', .7)])
def h1_beton(S):
    """Écrasé. Plus de musique : la poussière, les cailloux qui retombent."""
    t = S.t
    if t < 2:
        return S.blanc()
    if t < 9:
        return S.silhouettes([(EN, 'ecrase1', 980, 800, 8, -1, 0), (TN, 'ecrase_pieds1', 950, 640, 8, 1, 0)], x=960, larg=(80 + 60 * (t - 2), 360 + 180 * (t - 2)), sol=890)
    k = t - 9
    S.cam.z = kf(k, (0, 1.3), (12, 1., 'out'), (110, 1.08))
    courO(S, 520)
    S.ton((.74, .74, .80), (12, 10, 14), .9)
    X, Y = 960, 820
    S.fissures(X, Y + 20, 1150, 20, 22, 16, plat=.27, g=clamp(k / 5))
    S.objet('cratere', X, Y + 30, .95, 'c', sy=.34)
    if k > 14:
        S.perso(EN, 'a_terre1', X + 30, Y + 66, 8, vers=-1, anc='p', lum=.9)
        S.perso(TG, '10_0' if k > 60 else '8_0', X - 330, Y + 50, 8, vers=1, anc='p', ombre=Y + 52) if k > 40 else None
    r = kf(k, (0, 200), (14, 900, 'out'), (60, 1100))
    al = kf(k, (0, 1.), (7, .85), (18, 0.))
    for j in range(9):
        a = math.radians(-180 + 22.5 * j)
        S.fumee(X + math.cos(a) * r * .85, Y + math.sin(a) * r * .28, 230 + 2 * k, k * .78 + j % 3, 40, var=j, n=15, coul='gris' if j % 2 else 'creme')
    S.lumiere(X, Y, r, BLANC, al, 'boule', sy=.7)
    S.onde(X, Y, r * 1.3, .8 * al)
    S.debris(X, Y, k, 44, 52, g=1.1, taille=(12, 62), sol=1000)
    S.secoue(k, 90, 34)


@M.plan(6.4, sons=[(4, 'voix/combat_hommes/effort_tension_homme_03', .5), (20, 'combat/pas/reception_lourde_01', .4), (0, 'ambiance/vent/vent_parc_01', .8)])
def h2_silence(S):
    """Gros plan : Erzo ne bouge plus. Tango s'éloigne. Noir."""
    t = S.t
    m = 44
    if t < m:
        S.cam.z = kf(t, (0, 1.), (m, 1.1, 'lin'))
        S.fond('sol_dessus', 700, -300, 1.6, p=.7)
        S.ton((.46, .42, .50))
        S.fissures(960, 760, 900, 22, 14, 18)
        S.lumiere(700, 200, 900, (255, 190, 120), .3, 'halo')
        S.perso(EN, 'a_terre2' if 8 < t < 28 else 'a_terre1', 980, 860, 25, vers=-1, anc='p', lum=.92)       # il essaie de se relever… et retombe
        for j in range(3):
            S.fumee(300 + 700 * j, 1000, 200, (t * .5 + j * 9) % 34, 34, var=j, n=9, coul='gris')
    else:
        k = t - m
        courO(S, 520)
        S.ton((.70, .70, .78), (10, 8, 12), .92)
        S.objet('cratere', 1160, 850, .8, 'c', sy=.34)
        S.perso(EN, 'a_terre1', 1180, 888, 7.5, vers=-1, anc='p', lum=.86)
        S.perso(TG, boucle(ids('tango', '4_0', '4_7'), t, 6), 740 - 3.2 * k, 930, 10, vers=-1, anc='p', ombre=932)
        for j in range(4):
            S.fumee(200 + 520 * j, 980, 170, (k * .5 + j * 8) % 34, 34, var=j, n=8, coul='gris')
        S.assombrit(clamp((S.n - 2 - t) / 26))
