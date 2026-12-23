"""Actes F (l'horloge explose, chute, nouvel affrontement), G (corps à corps final) et H (silence) — temps 144 à la fin."""
from .base import *
from .base import _e, compo
from .ab import COURSE_E
from .de import BOULE_T, COURSE_T, POING_T

CIEL_OR = dict(mul=(1.10, .74, .56), add=(12, 2, 4))
SOL_OR = dict(mul=(1.08, .72, .56), add=(8, 0, 6))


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


def rose(S, x, y, k=1.):
    S.fond_rayons((60, 14, 44), (255, 170, 90), x, y, var=S.t // 2, contraste=k)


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
        return S.silhouettes([(T, '7_17', 880, 560, 11, 1, 0), (E, '1_14', 1130, 580, 11, -1, 0)], x=960, larg=(380 + 90 * t, 560 + 120 * t), sol=880, cone=(255, 236, 200))
    k = t - 4
    S.cam.z = kf(k, (0, 1.5), (8, 1.06, 'out'), (30, 1.))
    S.cam.r = 3
    S.fond('ciel', 300, -380, p=.2)
    S.objet('ecole', 960, 1530, .95)
    nuit = clamp(1 - k / 12)
    S.ton(mul=tuple(a * nuit + b * (1 - nuit) for a, b in zip(NUIT_B['mul'], CIEL_OR['mul'])), add=(10, 2, 4))
    X, Y = 960, 330
    S.rayons(X, Y, 30, (255, 220, 150), .7 * clamp(1.2 - k / 26), r0=260)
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
    for (c, i, sx, v) in ((T, '7_17', -1, 1), (E, '16_18', 1, -1)):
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
    pr = (('1_14', '7_12', -1), ('16_0', '10_7', 1), ('9_11', '7_13', -1), ('16_17', '8_6', 1))       # (Erzo, Tango, qui frappe)
    ec = 190 if k < 7 else kf(k, (7, 190), (9, 380, 'out'), (12, 230, 'in2'))
    if n and k < 7:
        ie, it, q = pr[n - 1]
        X, Y = C[0] - (q * 40), C[1] - 20
        S.eclat(X, Y, 340, k, 'feu' if q < 0 else 'vert', n, 10, tenu=2)
    else:
        ie, it, q = '15_16', '5_10', 0
    e = 12.5
    S.perso(T if it not in ('5_10',) else TG, it, C[0] - ec - (14 * k if n and k < 7 and q < 0 else 0), C[1] + 20 * math.sin(t * .2), e, vers=1, rot=-6 * (q < 0))
    S.perso(E, ie, C[0] + ec + (14 * k if n and k < 7 and q > 0 else 0), C[1] - 20 * math.sin(t * .2), e, vers=-1, rot=6 * (q > 0))
    if n and k < 7:
        impact_devant(S, k, X, Y, 190, n, A=30)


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
        S.perso(E, '11_22', 1450, 896, 10, vers=-1, anc='p')
    S.secoue(t - 2, 50, 16)


@M.plan(2.5, sons=[(2, 'voix/film2/chronox_v2_8', 1.1), (4, 'ambiance/vent/vent_parc_01', .5), (24, 'mat', .9)])
def f4_enfin(S):
    """Deux silhouettes dans le soleil couchant. Tango sourit."""
    t = S.t
    if t < 22:
        S.fond_stries((70, 24, 40), (255, 150, 70), 14)
        S.lumiere(300, 500, 900, (255, 200, 110), .6, 'halo')
        x = kf(t, (0, 700), (22, 760))
        S.perso(TG, '12_4' if t < 10 else '13_1', x, 640, 23, vers=1)
        S.titre('Tango: Voilà. Là, on s\'amuse.', TANGO_C)
    else:
        S.fond_stries((90, 14, 20), (255, 130, 50), 30)
        S.perso(E, '1_10' if t < 27 else '0_11' if t < 30 else '0_13', kf(t, (22, 1260), (40, 1200)), 620, 25, vers=-1)
        k = t - 27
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
    S.fond_stries((110, 60, 40), (250, 200, 140), -260)
    S.perso(E, '3_9' if t < 4 else '3_10', 1000 - 16 * t, 300, 40, vers=-1)
    S.fumee(1300, 930, 240, t * 2, 18, n=12, dirn=0)


@M.plan(.5, sons=[(2, 'pierre', .9)])
def f8_poing_tango(S):
    t = S.t
    S.fond_stries((10, 50, 36), (90, 240, 130), 260)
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
    rose(S, 960, 560, 1.1)
    X, Y = 960, 570
    S.rayons(X, Y, 30, r0=260, al=.7)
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
ECH = [('10_2', '7_14', 'E'), ('8_19', '8_6', 'p'), ('16_17', '10_7', 'T'), ('9_11', '7_17', 'E'), ('8_22', '7_7', 'p'),
       ('16_0', '7_2', 'T'), ('10_3', '7_12', 'E'), ('1_14', '7_2', 'c')]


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
    if n % 2 == 0:
        pres(S, 140, -1 if q == 'E' else 1)
        S.ton(**CIEL_OR)
    else:
        rose(S, 960, 560)
    e = 16
    if q == 'E':
        xe = 1200
        xv, yv, X, Y = contact(E, ie, xe, 620, e, -1, T, it, 1, yv=600, prof=6)
        xt, ye, yt = xv - 5 * k, 620, yv
    elif q == 'T':
        xt = 720
        xv, yv, X, Y = contact(T, it, xt, 620, e, 1, E, ie, -1, yv=600, prof=6)
        xe, ye, yt = xv + 5 * k, yv, 620
    else:
        xt = 700
        xv, yv, X, Y = contact(T, it, xt, 620, e, 1, E, ie, -1, yv=620, prof=2)
        xe, ye, yt = xv, yv, 620
    S.eclat(X, Y, 380 if q in 'ET' else 250, k, {'E': 'feu', 'T': 'vert', 'p': 'sable', 'c': 'feu'}[q], n, 10, tenu=3)
    if q == 'p' and k < 7:
        S.onde(X, Y, 80 + 80 * k, .6 * (1 - k / 7))
    a = ((E, ie, xe, ye, -1), (T, it, xt, yt, 1))
    for c, i, x, y, v in (a if q == 'T' else a[::-1]):
        S.perso(c, i, x, y, e, vers=v, rot=(7 * v * -1 if (q == 'E') == (c == T) and q in 'ET' else 0))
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


@M.plan(1, sons=[(2, 'gros', 1.2), (2, 'cri', .6)])
def g4a_crochet(S):
    t = S.t
    if t < 2:
        return S.gris_etoile(840, 600, var=101)
    frappe(S, t - 2, E, '10_3', T, '7_14', 1230, 640, 20, -1, rouge, 'feu', prof=8, yv=560, rv=-4, dy=-1, roul=6, tenu=8, r=500)


@M.plan(1, sons=[(2, 'gros', 1.2), (2, 'aie', .7)])
def g4b_coude(S):
    t = S.t
    if t < 2:
        return S.noir_trace(-100, 300, 1060, 480, var=102, etoile=t == 1, coul=(210, 255, 210))
    S.cam.r = 7
    frappe(S, t - 2, T, '8_6', E, '16_1', 560, 600, 21, 1, vert, 'vert', prof=5, yv=690, rv=12, roul=0, tenu=8, r=500, etin=(200, 255, 170))


@M.plan(1, sons=[(2, 'mega', .9), (2, 'mal', .6)])
def g4c_genou(S):
    t = S.t
    if t < 2:
        return S.gris_etoile(900, 380, var=103, sombre=True)
    S.cam.r = -9
    frappe(S, t - 2, E, '9_11', T, '7_18', 1190, 680, 20, -1, rose, 'feu', prof=5, yv=520, rv=10, dy=-3, roul=0, tenu=8, r=520)


@M.plan(3, sons=[(0, 'souffle', 1.2), (4, 'souffle', 1.2), (14, 'mega', 1.4), (14, 'boum2', .8), (16, 'mal', .7), (16, 'aie', .7)])
def g5_coup_croise(S):
    """Les deux bras se croisent… et les deux poings touchent en même temps."""
    t = S.t
    h = 11
    if t < h:
        S.cam.r = -8
        S.fond_stries((50, 16, 40), (255, 170, 90), 60 + 30 * (t % 2))
        u = _e(t / h, 'in2')
        S.cone(-300, 700, 300 + 760 * u, 610, 40, 250, VERT, .85)
        S.cone(2220, 320, 1620 - 760 * u, 440, 40, 250, ORANGE, .85)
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
    S.fond_rayons((40, 8, 30), (255, 190, 110), 960, 470, var=t // 2, contraste=1.2)
    e = 19
    X = 960
    # chacun a le poing dans la joue de l'autre
    xe = X + 235
    xt = X - 235
    S.rayons(X, 470, 34, r0=300, al=.75)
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
        s.fond_stries((4, 34, 24), (60, 220, 110), 90)
        s.rayons(560, 1000, 16, (150, 255, 160), .4, r0=200)
        aura_x = 560
        s.aura(aura_x, 560, 420 + 12 * (s.t % 3), 560, 'vert', .95, q=10)
        s.perso(TG, '5_14' if s.t > 6 else '5_13', aura_x, 620, 18, vers=1)
        s.eclairs(aura_x, 600, 520, VERT, 5)
        s.debris(aura_x, 1040, s.t, 12, 24, g=.2, ouv=50)

    def d(s):
        s.cam.r = 3
        s.fond_stries((90, 10, 14), (255, 140, 50), -90)
        s.rayons(1430, 1000, 16, (255, 230, 170), .4, r0=200)
        s.aura(1420, 560, 420 + 12 * (s.t % 3), 560, 'feu', .95, q=10)
        s.perso(E, '24_5' if s.t < 5 else '24_3', 1420, 660 + 3 * (s.t % 2), 18, vers=-1)
        s.eclairs(1420, 600, 520, (255, 190, 90), 5)
        s.debris(1420, 1040, s.t, 12, 24, g=.2, ouv=50)
    S.partage(g, d, 1090, 830)
    S.secoue(1 + S.t % 2, 9, 5)
    S.zfin = 1 + .003 * S.t


@M.plan(2.5, sons=[(2, 'gros', 1.2), (20, 'dbz/divers/tonal_court_01', .5), (27, 'mega', 1.3), (27, 'mal', .8)])
def g7_coup_de_boule(S):
    """Le poing de Tango s'écrase sur son front. Erzo ne recule pas. Coup de boule."""
    t = S.t
    h = 27
    if t < 2:
        return S.gris_etoile(1060, 420, var=110)
    if t < h - 3:
        k = t - 2
        S.cam.r = 3
        S.cam.z = kf(k, (0, 1.), (22, 1.35, 'in2'))
        S.cam.x = kf(k, (0, 960), (22, 1100))
        S.cam.y = 500
        S.fond_rayons((30, 10, 30), (150, 120, 130) if k > 6 else (100, 240, 120), 1080, 480, var=k // 4)
        xv, yv, X, Y = contact(T, '7_2', 560, 560, 20, 1, E, '8_18', -1, yv=650, prof=4)
        if k < 12:
            S.eclat(X, Y, 330, k, 'vert', 3, 10)
        S.perso(E, '8_18', xv, yv, 20, vers=-1)
        S.perso(T, '7_2', 560, 560, 20, vers=1)
        if k > 14:
            S.ting(xv - 80, yv - 50, 60 + 40 * (k - 14), (255, 120, 60), 1.)
        impact_devant(S, k, X, Y, 190, A=20)
        return
    if t < h:
        return S.noir_trace(1500, 300, 800, 500, var=112, etoile=t == h - 1, ep=360, coul=(255, 226, 190))
    k = t - h
    S.cam.r = -7
    S.cam.z = kf(k, (0, 1.25), (4, 1., 'out'), (16, 1.06))
    rouge(S, 860, 440, 1.2)
    impact_fort(S, k, 860, 440, 'feu', r=620, tenu=9)
    S.perso(T, '7_17', 640 - 5 * k, 580, 20, vers=1, rot=-12)
    S.perso(E, '3_24', 1120, 600, 21, vers=-1, rot=-10)
    impact_devant(S, k, 860, 440, 280, A=50)


@M.plan(3, sons=[(0, 'rafale', 1.2), (14, 'rafale', 1.2), (0, 'cri', 1.), (32, 'mega', 1.2), (33, 'mal', .8)])
def g8_deluge(S):
    """Déluge de poings d'Erzo, puis le dernier le décolle."""
    t = S.t
    h = 32
    if t < h - 2:
        S.cam.z = kf(t, (0, 1.15), (h, 1.02))
        S.cam.r = -3 + 1.3 * math.sin(t * .8)
        S.fond_stries((90, 10, 12), (255, 150, 60), -220)
        x = 1250 - 4 * t
        n = t // 3
        ie = ('1_14', '10_2', '9_18', '1_6', '10_3')[n % 5]
        it = ('7_12', '7_14', '7_17', '7_15', '7_18')[n % 5]
        # bras fantômes
        for j in range(3):
            rg = alea('bras', n, j)
            y = 600 + rg.uniform(-230, 210)
            S.cone(x + 60, 600, x - 430, y, 20, 100, (255, 244, 236), .75, 0)
            S.perso(E, '1_14', x + rg.uniform(-10, 50), y + 40, 17, vers=-1, al=.34)
        S.perso(T, it, x - 560 + 6 * (t % 2), 590, 17, vers=1, rot=-5)
        S.perso(E, ie, x, 620, 17, vers=-1)
        for j in range(2):
            rg = alea('del', n, j)
            S.eclat(x - 430 + rg.uniform(-70, 70), 580 + rg.uniform(-190, 190), rg.uniform(150, 260), t % 3 + 1 + j, 'feu', n + 9 * j, 8)
        S.etincelles(x - 420, 580, t % 7, 14, 44, (255, 220, 130), t // 7, dirn=180, ouv=80)
        S.secoue(3, 16, 14)
        return
    if t < h:
        return S.gris_etoile(760, 460, var=120 + t)
    S.cam.r = 6
    frappe(S, t - h, E, '1_15', T, '7_18', 1330, 640, 22, -1, rouge, 'feu', prof=5, yv=600, rv=14, roul=0, tenu=9, r=600, dv=9, A_=50)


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
    S.concentration(520, 820, 40, 560, .35)
    S.titre('Chann: ERZO !', (255, 170, 60))


@M.plan(1, sons=[(0, 'dbz/divers/tonal_court_01', .6), (8, 'dash', 1.)])
def g10_il_choisit(S):
    """Tango est à sa merci. Il tourne la tête."""
    t = S.t
    if t < 9:
        S.fond_stries((90, 14, 20), (240, 110, 50), 30)
        S.perso(E, '1_10' if t < 4 else '25_17', 960, 720, 40, vers=-1 if t < 4 else 1)
        S.ting(1080, 520, 60 + 50 * t, (255, 220, 150), .8) if t > 4 else None
    else:
        S.fond_stries((90, 14, 20), (255, 140, 60), -260)
        x = kf(t, (9, 1200), (S.n, 200, 'in2'))
        S.cone(2400, 700, x, 520, 60, 420, ORANGE, .95)
        S.perso(E, '7_18', x, 520, 17, vers=-1, etire=(10, 1.35), flou=(80, 10))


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
    S.rayons(X, Y, 30, (255, 236, 190), .7 * clamp(1.2 - k / 24), r0=300)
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


@M.plan(1.5, sons=[(0, 'claque', 1.2), (0, 'dbz/divers/tonal_glisse_01', .4), (4, 'voix/film2/chronox_v2_6', 1.1)])
def g13_par_derriere(S):
    """Une main se referme sur son bras."""
    t = S.t
    S.cam.z = kf(t, (0, 1.2), (4, 1., 'out'), (S.n, 1.1))
    S.cam.r = -4
    S.fond_stries((10, 20, 30), (40, 120, 80), 20)
    S.lumiere(700, 560, 800, (40, 200, 90), .35, 'halo')
    x = 1160
    S.perso(E, '15_16', x, 600, 19, vers=1)
    S.perso(TG, '6_8', x - 430, 600, 19, vers=1, lueur=(VERT, 18, .8))
    if t < 5:
        S.lumiere(x - 180, 610, 300 * (1 - t / 5), BLANC, 1., 'halo')
    S.eclairs(x - 200, 600, 300, VERT, 4)
    S.titre('Tango: T\'aurais dû me finir.', TANGO_C)


@M.plan(1, sons=[(2, 'mega', 1.3), (2, 'mal', 1.)])
def g14_ventre(S):
    t = S.t
    if t == 0:
        return S.blanc()
    if t == 1:
        return S.noir_etoile(1000, 560, 640, coul=(210, 255, 210))
    S.cam.r = 6
    frappe(S, t - 2, T, '7_2', E, '16_0', 590, 640, 21, 1, vert, 'vert', prof=10, yv=540, rv=2, dy=-1, roul=0, tenu=12, r=640, etin=(200, 255, 170), A_=52, R=290)


@M.plan(1.5, sons=[(0, 'dbz/charge/charge_montee_02', .7), (14, 'souffle', 1.3), (16, 'cri', .9)])
def g15_souleve(S):
    """Tango l'emporte au-dessus des nuages, à bout de bras."""
    t = S.t
    S.cam.r = kf(t, (0, 4), (S.n, -8))
    S.cam.z = kf(t, (0, 1.), (S.n, 1.2, 'in2'))
    cielO(S, (0, -60), ny=700)
    S.lumiere(960, 300, 800, (255, 220, 150), .7, 'halo')
    y = 640 - 2 * t
    S.cone(960, 1500, 960, y, 40, 300, VERT, .6)
    S.perso(E, '18_2', 980, y - 330, 14, vers=-1)
    S.aura(950, y, 300, 380, 'vert', .8, q=9)
    S.perso(TG, '5_5' if t % 6 < 3 else '5_6', 950, y, 15, vers=1)
    S.eclairs(960, y - 100, 460, VERT, 4)


@M.plan(3.93, sons=[(0, 'dash', 1.2), (20, 'dbz/charge/charge_montee_04', .8), (34, 'dash', 1.), (44, 'cri', .8)])
def g16_chute_finale(S):
    """La même chute que tout à l'heure, à l'envers des rôles : Erzo dessous, Tango dessus."""
    t = S.t
    if t < 30:
        S.cam.r = kf(t, (0, -10), (30, -4))
        cielO(S, (0, 140), x0=1200)
        S.lignes(64, 90, 320, .8, coul=(255, 236, 200))
        ye = 700 + 14 * math.sin(t * .7)
        yt = kf(t, (0, 200), (14, 380, 'out'), (30, 400))
        S.cone(1010, ye - 1400, 1010, ye, 30, 420, VERT, .8)
        S.perso(E, '20_3' if t % 8 < 4 else '20_4', 1020, ye, 13, vers=-1)
        S.perso(TG if t < 14 else T, '5_11' if t < 14 else '8_9', 900, yt, 13, vers=1)
        S.eclairs(960, 560, 520, VERT, 4)
        return
    k, n = t - 30, S.n - 30
    S.cam.r = kf(k, (0, 24), (n, -6))
    S.cam.z = kf(k, (0, .55), (n, 3.4, 'in'))
    S.fond('sol_dessus', 1500, -1300, 1.7, p=1.)
    S.ton(**SOL_OR)
    S.ton((.82, .82, .86))
    S.cam.z = 1.
    S.concentration(960, 540, 100, 400, .95)
    e = kf(k, (0, 17), (n, 7, 'lin'))
    S.ombre(960, 560, 50 + 170 * k / n, .6)
    S.cone(300, -500, 950, 520, 380, 110, VERT, .8)
    S.perso(E, '20_3', 980, 590, e, vers=-1)
    S.perso(TG, '10_2', 950, 430 + 20 * k / n, e * 1.1, vers=1)
    S.secoue(1 + t % 2, 6 + 14 * k / n, 6)


# =================================================================== H : la musique s'arrête net
@M.plan(6.2, sons=[(0, 'explose', 1.6), (0, 'mega', 1.3), (4, 'grondement', .8), (16, 'gravats', 1.), (40, 'cailloux', .8), (70, 'cailloux', .5), (30, 'ambiance/vent/vent_parc_01', .7)])
def h1_beton(S):
    """Écrasé. Plus de musique : la poussière, les cailloux qui retombent."""
    t = S.t
    if t < 2:
        return S.blanc()
    if t < 9:
        return S.silhouettes([(E, '20_3', 980, 800, 8, -1, 0), (TG, '10_2', 950, 690, 8, 1, 0)], x=960, larg=(80 + 60 * (t - 2), 360 + 180 * (t - 2)), sol=890)
    k = t - 9
    S.cam.z = kf(k, (0, 1.3), (12, 1., 'out'), (110, 1.08))
    courO(S, 520)
    S.ton((.74, .74, .80), (12, 10, 14), .9)
    X, Y = 960, 820
    S.fissures(X, Y + 20, 1150, 20, 22, 16, plat=.27, g=clamp(k / 5))
    S.objet('cratere', X, Y + 30, .95, 'c', sy=.34)
    if k > 14:
        S.perso(E, '20_4', X + 30, Y + 66, 8, vers=-1, anc='p', lum=.86)
        S.perso(TG, '10_0' if k > 60 else '8_0', X - 330, Y + 50, 8, vers=1, anc='p', ombre=Y + 52) if k > 40 else None
    r = kf(k, (0, 200), (14, 900, 'out'), (60, 1100))
    al = kf(k, (0, 1.), (7, .85), (18, 0.))
    for j in range(9):
        a = math.radians(-180 + 22.5 * j)
        S.fumee(X + math.cos(a) * r * .85, Y + math.sin(a) * r * .28, 230 + 2 * k, k * .55 + j % 3, 40, var=j, n=15, coul='gris' if j % 2 else 'creme')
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
        S.perso(E, '20_4' if t < 26 else '7_10', 980, 700, 27, vers=-1, lum=.9)
        for j in range(3):
            S.fumee(300 + 700 * j, 1000, 200, (t * .5 + j * 9) % 34, 34, var=j, n=9, coul='gris')
    else:
        k = t - m
        courO(S, 520)
        S.ton((.70, .70, .78), (10, 8, 12), .92)
        S.objet('cratere', 1160, 850, .8, 'c', sy=.34)
        S.perso(E, '7_10', 1180, 888, 7.5, vers=-1, anc='p', lum=.86)
        S.perso(TG, boucle(ids('tango', '4_0', '4_7'), t, 6), 740 - 3.2 * k, 930, 10, vers=-1, anc='p', ombre=932)
        for j in range(4):
            S.fumee(200 + 520 * j, 980, 170, (k * .5 + j * 8) % 34, 34, var=j, n=8, coul='gris')
        S.assombrit(clamp((S.n - 2 - t) / 26))
