"""Acte F (l'horloge explose, chute, nouvel affrontement) et début de G (corps à corps) — temps 144 à 178."""
from .base import *
from .base import _e, compo
from .ab import COURSE_E
from .d import BOULE_T, COURSE_T, POING_T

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
