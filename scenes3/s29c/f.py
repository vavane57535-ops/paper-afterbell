"""Acte F (l'horloge explose, chute, nouvel affrontement) et début de G (corps à corps) — temps 144 à 178."""
from functools import lru_cache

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


# ------------------------------------------------------------------ outils de ce fichier
def sprite(S, ci, x, y, e, vers, **k):
    """ci = (planche, image)."""
    return S.perso(ci[0], ci[1], x, y, e, vers=vers, **k)


# poses en l'air : leur ombre reste au sol ; toutes les autres ont l'ombre sous leurs semelles (un pas plus loin = plus haut à l'écran)
EN_L_AIR = {(EN, 'ventre1'), (EN, 'ventre2'), (EN, 'genou1'), (EN, 'projete1'), (EN, 'projete2'), (TN, 'ventre1'), (TN, 'ventre2'), (TN, 'tete_arriere1'),
            (TN, 'tete_arriere2'), (TN, 'projete1'), (TN, 'projete2'), (TN, 'projete3'), (EN, 'projete3'), (E, '7_19'), (E, '7_20'), (E, '25_13'), (E, '15_19'), (T, '5_0')}


def ombre_de(S, ci, x, y_pieds, sol, e):
    y = sol if ci in EN_L_AIR else y_pieds
    h = clamp(1 - (y - y_pieds) / 700.)
    S.ombre(x, y, 15 * e * (.6 + .4 * h), .36 * h)


def bout(c, i, vers):
    """Distance (px de planche) du centre du corps au bord du dessin, du côté où il regarde (le poing, le pied tendu)."""
    return cote(c, i, vers, vers) - 1


def lie(a, b, u):
    return a + (b - a) * u


def frappe_de(ci, vers):
    """Le point qui frappe (poing, talon), en px de planche depuis le centre du corps : noté par le dessinateur, sinon le bout du dessin."""
    return repere(*ci, 'frappe', vers) or pointe(*ci, 'avant', vers)


def recale(ci, ci2, vers):
    """Décalage (px de planche) à donner à ci2 pour que son poing reste exactement là où était celui de ci."""
    a, b = frappe_de(ci, vers), frappe_de(ci2, vers)
    return a[0] - b[0], a[1] - b[1]


def au_point(ci, X, Y, e, vers, rot=0.):
    """Centre du corps pour que le point qui frappe tombe pile en (X, Y), le perso étant penché de `rot`."""
    dx, dy = frappe_de(ci, vers)
    a = math.radians(rot)
    return X - (dx * math.cos(a) - dy * math.sin(a)) * e, Y - (dx * math.sin(a) + dy * math.cos(a)) * e


def phase(k, *q):
    """Image du moment : phase(k, (0, a), (3, b), (5, c)) -> la dernière commencée."""
    r = q[0][1]
    for d, i in q:
        if k >= d:
            r = i
    return r


def cadrage(q, z=1., marge=56, y=None):
    """(x, y, zoom) de caméra pour tenir entiers les persos q = [(planche, image, x, y, échelle, vers)] : le calcul de `cadre`,
    rendu au lieu d'être appliqué, pour pouvoir passer en douceur d'un cadrage au suivant."""
    c = Cam(960, 540, z)
    s = type('Vue', (), {})()
    s.cam = c
    cadre(s, *q, marge=marge)
    return c.x, c.y, c.z


def lezardes(S, x, y, r, var, n=7, a0=18, a1=162, ep=10, coul=(62, 34, 38)):
    """Lézardes d'un mur : comme `fissures`, mais seulement vers le bas (jamais dans le ciel)."""
    rg = alea('lezardes', var)
    z = S._ech()
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + rg.uniform(.2, .8)) / n)
        px, py, l, L = x, y, 0., r * rg.uniform(.6, 1.)
        while l < L:
            a = min(max(a + rg.uniform(-.55, .55), math.radians(a0)), math.radians(a1))
            d = r * rg.uniform(.07, .14)
            nx, ny = px + math.cos(a) * d, py + math.sin(a) * d
            A, B = S.ecran(px, py), S.ecran(nx, ny)
            cv2.line(S.im, (int(A[0]), int(A[1])), (int(B[0]), int(B[1])), bgr(coul), max(1, int(ep * z * (1 - .8 * l / L))), cv2.LINE_AA)
            px, py, l = nx, ny, l + d


@lru_cache(None)
def ecole_eventree():
    """La façade de l'école après l'explosion : même décor peint, le coin du fronton et le haut du mur arrachés."""
    im = plaque('ecole_sans_aiguilles', 1., 0, None, False).copy()
    rg = alea('fronton')
    cx, cy = 1700, 278
    P = [(1712, -20), (1706, 34), (1738, 58), (1752, 98), (1790, 104), (1806, 148), (1846, 150), (1850, 196), (1878, 206), (1894, 190), (1894, -20)]
    P = [(x + rg.uniform(-6, 6), y + rg.uniform(-6, 6)) for x, y in P]
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(P).astype(np.int32)], 255)
    b = cv2.dilate(m, np.ones((13, 13), np.uint8)) & ~m                       # la tranche cassée : pierre sombre
    q = (b > 0) & (im[..., 3] > 0)
    im[q, :3] = (im[q, :3] * .34).astype(np.uint8)
    im[m > 0] = 0
    return im


@lru_cache(None)
def cadran_casse():
    """Le cadran d'horloge, le même objet que partout, avec le trou du choc au milieu et un quartier parti."""
    im = cv2.resize(plaque('horloge', 1., 0, None, False), (480, 480), interpolation=cv2.INTER_AREA)
    rg = alea('cadran')
    m = np.zeros(im.shape[:2], np.uint8)
    P = [(240 + math.cos(i * TAU / 18) * r, 240 + math.sin(i * TAU / 18) * r) for i, r in enumerate(rg.uniform(74, 142, 18))]
    cv2.fillPoly(m, [np.round(P).astype(np.int32)], 255)
    cv2.fillPoly(m, [np.array([(236, 236), (300, 120), (330, 96), (352, -4), (484, -4), (484, 232), (420, 222), (392, 250), (330, 240)], np.int32)], 255)
    b = cv2.dilate(m, np.ones((7, 7), np.uint8)) & ~m
    q = (b > 0) & (im[..., 3] > 0)
    im[q, :3] = (im[q, :3] * .4).astype(np.uint8)
    im[m > 0] = 0
    return im


def poing_haut(c, i):
    """Hauteur du poing au-dessus des pieds (px de planche)."""
    _, by, cy = corps(c, i)
    return by - cy - pointe(c, i, 'avant', 1 if c != E else -1)[1]


POING_H = (poing_haut(T, '7_2') + poing_haut(E, '1_14')) / 2       # f9, g1 : la hauteur commune des deux poings


# =================================================================== F : 144-160
@M.plan(2, sons=[(0, 'explose', 1.4), (0, 'metal_gros', 1.1), (4, 'verre_gros', 1.), (10, 'metal', .8), (18, 'metal', .7)])
def f1_explosion_horloge(S):
    """L'horloge explose. Quand la fumée s'ouvre : un trou dans la tour, le cadran crevé qui pend de travers."""
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 4:
        xv, yv, _, _ = contact(EN, 'poings1', 1180, 580, 11, -1, TN, 'incruste1', 1, prof=1)
        return S.silhouettes([(TN, 'incruste1', xv, yv, 11, 1, 0), (EN, 'poings1', 1180, 580, 11, -1, 0)], x=960, larg=(380 + 90 * t, 560 + 120 * t), sol=880, cone=(255, 236, 200))
    k = t - 4
    S.cam.z = kf(k, (0, 1.5), (8, 1.06, 'out'), (30, 1.))
    S.cam.y = kf(k, (0, 372), (2, 380), (12, 540))               # dès la première image en couleur, les deux persos sont entiers, là où étaient leurs silhouettes
    S.cam.r = 3
    S.fond('ciel', 300, -380, p=.2)
    X, Y = 960, 369                                              # centre du cadran peint sur la façade
    S._pose(ecole_eventree(), S.m() @ compo._T(960, 1530) @ compo._S(.95, .95) @ compo._T(-1700, -1500), interp=cv2.INTER_LINEAR, premult=True)
    lezardes(S, X, Y + 60, 430, 5)
    rg = alea('trou-tour')
    n = 22
    P = [(X + math.cos(i * TAU / n) * r, Y + math.sin(i * TAU / n) * r) for i, r in enumerate(rg.uniform(112, 158, n))]
    for c, d in (((74, 50, 52), 1.06), ((26, 18, 26), 1.), ((14, 9, 16), .7)):
        q = np.round([S.ecran(X + (a - X) * d, Y + (b - Y) * d) for a, b in P]).astype(np.int32)
        cv2.fillPoly(S.im, [q], bgr(c))
    rouage(S, X - 34, Y + 30, 62, .05 * k, (150, 112, 54))
    rouage(S, X + 58, Y - 28, 46, .4 - .07 * k, (178, 134, 64))
    S._pose(cadran_casse(), S.m() @ compo._T(X - 10, Y + 16) @ compo._R(-13 + 2.5 * math.sin(k * .5) * math.exp(-k / 14)) @ compo._S(.6, .6) @ compo._T(-240, -240),
            interp=cv2.INTER_LINEAR, premult=True)
    nuit = clamp(1 - k / 12)
    S.ton(mul=tuple(a * nuit + b * (1 - nuit) for a, b in zip(NUIT_B['mul'], CIEL_OR['mul'])), add=(10, 2, 4))
    Y0 = 330
    S.rayons(X, Y0, 30, (255, 220, 150), .7 * clamp(1 - k / 9), r0=260) if k < 9 else None
    r = kf(k, (0, 200), (10, 520, 'out'), (28, 640))
    for j in range(9):
        a = j * TAU / 9
        S.fumee(X + math.cos(a) * r * .6, Y0 + math.sin(a) * r * .5, 240, k + j % 3, 25, var=j, n=13, coul='creme' if j % 3 else 'gris')
    for j, (dx, d) in enumerate(((90, 9), (-60, 13), (40, 17), (-10, 21))):      # ensuite, ça fume encore par le trou
        S.fumee(X + dx, Y - 150 - 9 * (k - d), 84, k - d, 20, var=20 + j, n=9, coul='gris', mont=.9)
    S.eclat(X, Y0, 620, k, 'feu', 1, 16, tenu=6)
    S.lumiere(X, Y0, r * 1.3, (255, 190, 90), clamp(1.1 - k / 16), 'halo')
    S.lumiere(X, Y0, r * .6, BLANC, clamp(1 - k / 7), 'boule')
    S.onde(X, Y0, r * 1.6, .7 * clamp(1 - k / 18))
    S.debris(X, Y0, k, 40, 44, g=1.3, ouv=180, taille=(14, 60), coul=PIECES)
    rg = alea('rou')
    for j in range(7):
        a, v = rg.uniform(0, TAU), rg.uniform(14, 34)
        rouage(S, X + math.cos(a) * v * k, Y0 + math.sin(a) * v * k + .7 * k * k, rg.uniform(40, 110), k * .16 * (1 if j % 2 else -1))
    # soufflés chacun de son côté, puis ils se reprennent dans le vide : f2 repart de ces deux dernières poses
    iT = phase(k, (0, (TN, 'projete3')), (11, (T, BOULE_T[k % 4])), (19, (T, '5_2')))
    iE = phase(k, (0, (EN, 'projete1')), (7, (EN, 'projete2')), (14, (EN, 'projete3')), (21, (E, '18_18')))
    for ci, sx, v in ((iT, -1, 1), (iE, 1, -1)):
        sprite(S, ci, X + sx * (60 + 15 * k), Y0 + 6 * k + .4 * k * k, 6, v, rot=-sx * kf(k, (0, 0), (10, 8), (20, 0)))   # la tête reste plus haute que les pieds
    S.secoue(k, 58, 20)


# f2 : (instant, qui frappe, pose armée, coup tenu, suite du coup, victime touchée 1 et 2, éclat). Ensuite :
# PASSE : l'image à traînée du geste, (image, durée) : elle ne fait que passer, le coup est tenu par le membre entier ;
# SORTIE : comment la victime part, jamais deux fois de suite pareil ; LOIN : à quelle hauteur le coup l'envoie.
CHUTE = ((6, 'E', (E, '18_17'), (E, '18_15'), (E, '18_16'), (TN, 'ventre1'), (TN, 'ventre2'), 'feu'),
         (18, 'T', (T, '11_0'), (TN, 'uppercut2'), (TN, 'uppercut2'), (EN, 'tete_arriere1'), (EN, 'tete_arriere2'), 'vert'),
         (30, 'E', (E, '20_15'), (E, '20_14'), (E, '20_15'), (TN, 'joue1'), (TN, 'joue2'), 'feu'),
         (42, 'T', (T, '8_8'), (TN, 'talon2'), (TN, 'talon2'), (EN, 'joue1'), (EN, 'joue2'), 'vert'))
PASSE = {1: ((T, '11_1'), 1), 3: ((T, '8_9'), 2)}
SORTIE = (((5, (TN, 'projete1')), (7, (TN, 'projete2')), (8, (T, '5_2'))),                                       # plié en deux
          ((5, (EN, 'tete_arriere2')), (7, (EN, 'projete3')), (9, (E, '18_18'))),                                # la tête renversée
          ((6, (T, '4_8')), (7, (T, '4_9')), (8, (T, '4_10')), (9, (T, '4_9'))),                                 # il se roule en boule et revient
          ((5, (EN, 'projete1')), (7, (EN, 'projete2')), (9, (E, '18_18'))))
LOIN = (70, 85, 70, 10)
DERIVE = {1: ((2.5, -5.), (2., -4.))}                            # l'uppercut les monte tous les deux : (victime, attaquant), px par image ; sinon ((5, -2), (2, 0))


@M.plan(4, sons=[(6, 'gros', 1.), (18, 'gros', 1.), (30, 'gros', 1.1), (42, 'mega', .9), (12, 'metal', .6), (36, 'metal', .6), (19, 'aie', .5), (43, 'mal', .6),
                 (15, 'souffle', .4), (27, 'souffle', .4), (39, 'souffle', .5), (56, 'dash', .6)])
def f2_chute_a_deux(S):
    """Ils tombent au milieu des rouages et se battent en tombant : aucun appui, que des coups volants. Chaque coup envoie
    l'autre au loin, il se rattrape dans le vide et revient frapper. Puis le sol arrive."""
    t = S.t
    e = 12.5
    S.cam.r = kf(t, (0, -7), (S.n, 7))
    S.cam.z = kf(t, (0, 1.12), (S.n, 1.))
    cielO(S, (0, 70), nuages=False)
    S.fond('ville', 500, base=1500 - 6 * t, p=.4, ech=1.2)
    if t > 42:                                                   # les toits du quartier montent vers eux
        S.fond('toits', 900, y=kf(t, (42, 1180), (S.n, 430, 'lin')), ech=1., p=.7)
        S.ton((1.04, .97, .95))
    S.lignes(40, 90, 260, .55, coul=(255, 236, 200))
    rg = alea('rouages')
    for j in range(9):
        x, r, v = rg.uniform(60, 1860), rg.uniform(50, 190), rg.uniform(10, 26)
        y = (rg.uniform(0, 1500) - v * t) % 1700 - 300
        if j < 6:
            rouage(S, x, y, r, t * .1 * (1 if j % 2 else -1) + j)
        else:
            S.debris(x, y, 1, 3, 40, var=j, coul=PIECES, taille=(30, 80))

    def centre(t):
        return 960 + 60 * math.sin(t * .1), 540

    def contact_n(n):
        """Positions {'E': (x, y), 'T': (x, y)} et point du choc au moment du n-ième coup."""
        h, q, _, A, _, V, _, _ = CHUTE[n]
        v = -1 if q == 'E' else 1
        cx, cy = centre(h)
        xv, yv, X, Y = contact(*A, 0, 0, e, v, *V, -v, prof=5)
        x0, y0 = cx - xv / 2, cy - yv / 2                         # le couple est centré à l'écran
        o = 'T' if q == 'E' else 'E'
        return {q: (x0, y0), o: (x0 + xv, y0 + yv)}, (x0 + X, y0 + Y)
    n = sum(t >= c[0] for c in CHUTE) - 1
    k = t - CHUTE[n][0] if n >= 0 else 0
    P = {}                                                       # perso -> (image, x, y, rotation)
    if n >= 0 and k < (12 if n < 3 else 11):
        h, q, _, A, A2, V1, V2, col = CHUTE[n]
        o = 'T' if q == 'E' else 'E'
        v = -1 if q == 'E' else 1
        pos, (X, Y) = contact_n(n)
        nxt = contact_n(n + 1)[0] if n < 3 else {'E': (1480, 480), 'T': (440, 480)}
        loin = 960 + v * 520, pos[o][1] - LOIN[n]                 # là où le coup l'envoie
        # celui qui frappe : tient son coup 5 images, ramène son membre, retombe
        u = _e(clamp((k - 5) / 7), 's')
        (ox, oy), (qx, qy) = DERIVE.get(n, ((5., -2.), (2., 0.)))
        x, y = lie(pos[q][0] + v * qx * min(k, 5), nxt[q][0], u), lie(pos[q][1] + qy * min(k, 5), nxt[q][1], u)
        im = phase(k, (0, A), (5, A2), (7, (T, '5_3') if q == 'T' else (E, '18_18')))
        if n in PASSE and k < PASSE[n][1]:
            im = PASSE[n][0]
        P[q] = (im, x, y, v * 6 * clamp(k / 5) * (1 if k < 7 else 0))
        # celui qui encaisse : plié sur le coup, emporté loin en tournant à peine, se rattrape, revient armé
        if k < 5:
            x, y = pos[o][0] + v * ox * k, pos[o][1] + oy * k
        elif k < 9:
            u = _e((k - 4) / 4, 'out')
            x, y = lie(pos[o][0] + v * ox * 4, loin[0], u), lie(pos[o][1] + oy * 4, loin[1], u)
        else:
            u = _e((k - 8) / 4, 'in2')
            x, y = lie(loin[0], nxt[o][0], u), lie(loin[1], nxt[o][1], u)
        im = phase(k, (0, V1), (3, V2), *SORTIE[n], (10, CHUTE[n + 1][2] if n < 3 else (E, '18_18')))
        P[o] = (im, x, y, v * (2.5 * min(k, 7)) * (1 if k < 8 else .3))
    elif n < 0:                                                  # ils se sont vus : ils se jettent l'un sur l'autre en tombant
        pos = contact_n(0)[0]
        u = _e(t / 6, 'in2')
        P['E'] = ((E, '18_18') if t < 3 else CHUTE[0][2], lie(1500, pos['E'][0], u), lie(560, pos['E'][1], u), 8 * (1 - u))
        P['T'] = ((T, '5_2'), lie(420, pos['T'][0], u), lie(500, pos['T'][1], u), 0.)
    else:                                                        # séparés par le dernier coup : chacun plonge vers son côté de la cour
        u = _e((k - 11) / 11, 'in2')
        for q, x, c, im in (('E', 1480, ORANGE, (E, '14_12')), ('T', 440, VERT, (T, '5_0'))):
            y = 480 + 860 * u
            P[q] = (im, x, y, 0.)
            S.cone(x, y - 260 - 900 * u, x, y, 20, 150 + 90 * u, c, .85 * clamp((k - 10) / 4))
    if n >= 0 and k < 10:
        S.eclat(X, Y, 340, k, col, n, 10, tenu=2)
    ordre = ('T', 'E') if n < 0 or CHUTE[n][1] == 'E' else ('E', 'T')
    for q in ordre:
        im, x, y, r = P[q]
        if n >= 0 and 5 <= k < 9 and q != CHUTE[n][1]:            # traînée de l'éjection
            for j in (2, 1):
                sprite(S, im, x - v * 46 * j, y + 6 * j, e, 1 if q == 'T' else -1, rot=r, al=.26 / j)
        sprite(S, im, x, y, e, 1 if q == 'T' else -1, rot=r)
    if n >= 0 and k < 11:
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


@M.plan(.5, sons=[(1, 'pierre', 1.), (1, 'sol_lourd', .7)])
def f7_pas_erzo(S):
    """Très gros plan de sa chaussure en pleine course : elle s'écrase au sol, la cour se fend, le corps passe par-dessus."""
    t = S.t
    X, sol, e = 960, 905, 70
    decor(S, d=-90 * min(t, 1) - 14 * t, z=2.6, hor=600, v=60 if t < 1 else 0, dy=60)
    k = t - 1
    if k >= 0:
        S.fissures(X, sol, 620, 7, 12, 13, plat=.26, g=clamp(.55 + k / 3))
        S.debris(X, sol - 20, k, 18, 44, g=2.4, ouv=80, taille=(14, 44))
        for sx in (-1, 1):
            S.fumee(X + sx * 330, sol - 30, 190, 1.5 * k + 1, 18, n=12, var=sx + 1, dirn=180 if sx < 0 else 0, coul='creme')
    # (image de la course, colonne du milieu de la semelle, hauteur au-dessus du sol) : le pied reste posé, le corps avance
    i, fx, h = ((E, '3_24'), 11.5, 150) if t < 1 else ((E, '4_0'), 14.5, 0) if t < 4 else ((E, '4_1'), 19.5, 0) if t < 7 else ((E, '3_19'), 23., 0)
    cx = corps(*i)[0]
    S.perso(*i, X + (90 if t < 1 else 0) - (fx - cx) * e, sol + 12 - h, e, vers=-1, anc='p')
    if k >= 0:
        for sx in (-1, 1):
            S.fumee(X + sx * 420, sol + 60, 120, 1.5 * k + 1, 16, n=9, var=5 + sx, dirn=180 if sx < 0 else 0, coul='creme')
    S.secoue(k, 44, 7)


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
    # les deux poings se touchent pile en x = 960 sur les deux dernières images, à la même hauteur ; g1 repart de là
    h = S.n - 2
    e = 9
    if t >= h:
        S.lumiere(960, 800 - POING_H * e, 120 + 130 * (t - h), BLANC, 1., 'halo')
    for c, i, s, col, v in ((T, boucle(COURSE_T, t, 2), -1, VERT, 1), (E, boucle(COURSE_E, t, 2), 1, ORANGE, -1)):
        coup = '7_2' if c == T else '1_14'
        arrive = (bout(c, coup, v) - .5) * e                     # le contour des deux gants se confond, rien ne se traverse
        x = 960 + s * kf(t, (0, 860), (h, arrive, 'lin'))
        y = 800
        if t > h - 6:                                            # bras tendu : les pieds un peu décalés en profondeur, poings alignés
            i = coup
            y = 800 + (poing_haut(c, coup) - POING_H) * e
        S.cone(x + s * 700, 760, x, 750, 6, 110, col, .7)
        S.perso(c, i, x, y, e, vers=v, anc='p', lum=.12, contour=(255, 214, 140))
        S.fumee(x + s * 110, 800, 80, (t + 3) % 14, 14, var=t // 14 + (s > 0) * 9, n=7, coul='brun')
    if t >= h:
        S.lumiere(960, 800 - POING_H * e, 26 + 26 * (t - h), BLANC, 1., 'boule')
        S.etincelles(960, 800 - POING_H * e, t - h, 18, 30)


# =================================================================== G : 160-196
@M.plan(2.5, sons=[(0, 'explose', 1.3), (0, 'mega', 1.2), (6, 'grondement', 1.), (6, 'crash', .8), (34, 'gros', .9), (34, 'cailloux', .8), (39, 'souffle', .5)])
def g1_choc_des_poings(S):
    """Poing contre poing, pile au milieu. Ça tient, ça vibre… et ça casse : les deux bras rejetés, les deux corps qui glissent."""
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 3:
        return S.noir_etoile(960, 560, 520 + 160 * t, var=90)
    X, Y, e = 960, 640, 16
    pT, pE = pointe(T, '7_2', 'avant', 1), pointe(E, '1_14', 'avant', -1)
    dT, dE = bout(T, '7_2', 1) - .5, bout(E, '1_14', -1) - .5
    if t < 5:
        return S.silhouettes([(T, '7_2', X - dT * 13, 600 - pT[1] * 13, 13, 1, 0), (E, '1_14', X + dE * 13, 600 - pE[1] * 13, 13, -1, 0)],
                             x=960, larg=(420, 760), sol=860, cone=(255, 240, 210))
    k = t - 5
    h = 29                                                       # image de la rupture (t = 34)
    q = k - h
    S.cam.z = kf(k, (0, 1.3), (6, 1., 'out'), (h, 1.1), (h + 3, .97, 'out'))
    S.cam.r = kf(k, (0, -6), (h, 3), (h + 3, -2, 'out'), (36, -5))
    decor(S, z=1.5, lum=.82)
    if k < 8:
        S.rayons(X, Y, 30, r0=260, al=.8 * (1 - k / 8))
    S.fissures(X, 960, 900, 7, 14, 12, plat=.25, g=clamp(k / 8))
    vib = 4 * (1 if t % 2 else -1)
    S.eclat(X, Y - 30, 470, k, 'feu', 3, 14, tenu=17)
    for j in range(4):
        w = k - 7 * j
        if 0 <= w < 15:
            S.onde(X, Y, 90 + 100 * w, .7 * (1 - w / 15), (255, 240, 210))
    solT, solE = Y - pT[1] * e + (corps(T, '7_2')[1] - corps(T, '7_2')[2]) * e, Y - pE[1] * e + (corps(E, '1_14')[1] - corps(E, '1_14')[2]) * e
    if q < 0:
        S.perso(T, '7_2', X - dT * e + vib, Y - pT[1] * e, e, vers=1)
        S.perso(E, '1_14', X + dE * e - vib, Y - pE[1] * e, e, vers=-1)
        S.eclairs(X, Y, 560, VERT, 4)
        S.eclairs(X, Y, 460, (255, 190, 90), 4, var=k // 3 if k % 3 else None)
    else:                                                        # la rupture : bras rejetés en arrière, les semelles labourent la cour
        S.eclat(X, Y, 420, q, 'feu', 8, 9)
        S.onde(X, Y, 120 + 170 * q, .8 * (1 - q / 8))
        d = kf(q, (0, 60), (4, 250, 'out'), (7, 262))
        for (c, i, dd, sol, sx, v) in ((T, '7_11' if q < 4 else '8_19', dT, solT, -1, 1), (E, '5_3' if q < 5 else 'crochet1', dE, solE, 1, -1)):
            x = X + sx * (dd * e * .72 + d - (70 * (q - 4) if c == E and q > 4 else 0))
            for j in range(3):
                S.fumee(x + sx * (40 - 90 * j), sol - 10, 80 - 14 * j, q * 1.6 + j, 14, var=j + (sx > 0) * 5, n=8, dirn=180 if sx > 0 else 0)
            S.perso(EN if i == 'crochet1' else c, i, x, sol, e, vers=v, anc='p', rot=sx * kf(q, (0, 12), (4, 3)))
        S.debris(X, solE, q, 14, 30, g=1.8, ouv=70, var=3, taille=(10, 34))
    S.debris(X, 980, k, 30, 38, g=.9, ouv=85, taille=(12, 50))
    impact_devant(S, k, X, Y, 300, A=54)
    if q >= 0:
        impact_devant(S, q, X, Y, 170, 5, A=30)
    else:
        S.secoue(1 + k % 2, 9, 5)


# g2, coup par coup : (qui frappe, 'touche' ou 'pare', image d'Erzo dans le temps, image de Tango dans le temps, roulis, zoom maxi).
# k = 0 : le contact. Dès k = 5, le prochain qui frappe s'arme en allant vers sa place : chaque coup sort du précédent.
ECH = (
    # crochet d'Erzo sur la joue…
    ('E', 1, ((0, (EN, 'crochet2')), (2, (EN, 'crochet4')), (5, (EN, 'crochet3'))), ((0, (TN, 'joue1')), (3, (TN, 'joue2')), (6, (TN, 'tournant1'))), -5, 1.02),
    # … Tango se sert de l'élan pour tourner : pied haut, bloqué de l'avant-bras
    ('T', 0, ((0, (EN, 'bloque_pied1')),), ((0, (TN, 'tournant2')), (5, (TN, 'paume1'))), -1, 1.12),
    # la garde est haute, le ventre est ouvert : la paume
    ('T', 1, ((0, (EN, 'ventre1')), (3, (EN, 'ventre2')), (6, (E, '9_10'))), ((0, (TN, 'paume2')),), 4, 1.04),
    # Erzo répond du talon, au menton
    ('E', 1, ((0, (E, '9_11')), (5, (EN, 'garde1'))), ((0, (TN, 'tete_arriere1')), (3, (TN, 'tete_arriere2')), (6, (T, '10_5'))), 6, 1.14),
    # coup de pied dans la garde fermée
    ('T', 0, ((0, (EN, 'garde1')), (2, (EN, 'garde2'))), ((0, (T, '7_7')), (5, (TN, 'balayage1'))), 1, 1.05),
    # la garde est fermée en haut : il fauche les jambes
    ('T', 1, ((0, (E, '25_13')), (5, (E, '14_6'))), ((0, (TN, 'balayage2')),), -4, 1.14),
    # tombé sur les mains, Erzo se détend comme un ressort, poing en avant, dans le ventre
    ('E', 1, ((0, (E, '7_19')), (3, (E, '7_20')), (5, (E, '9_20'))), ((0, (TN, 'ventre1')), (3, (TN, 'ventre2')), (6, (T, '7_1'))), -6, 1.06),
    # Tango frappe : Erzo lui attrape le poing. Puis les deux se ramassent et bondissent : g3
    ('T', 0, ((0, (EN, 'attrape_poing1')), (5, (E, '8_0')), (7, (E, '15_19'))), ((0, (T, '7_2')), (5, (TG, '10_2')), (7, (T, '5_0'))), 0, 1.16),
)
H_ECH = (0, 8, 16, 24, 32, 40, 48, 56, 65)
E_ECH, SOL_ECH = 16, 930


@lru_cache(None)
def place_ech(n):
    """Le contact n : hauteur des pieds et x de chacun, point du choc, cadrage (tout le monde entier, le plus bas posé au sol)."""
    if n > 7:
        return place_ech(7)
    q, touche, ie, it = ECH[n][:4]
    A, V, v = (ie[0][1], it[0][1], -1) if q == 'E' else (it[0][1], ie[0][1], 1)
    e = E_ECH
    xv, yv, X, Y = contact(*A, 0, 0, e, v, *V, -v, yv=16 if V == (E, '25_13') else None, prof=5 if touche else 1)
    pied = lambda ci, y: y + (corps(*ci)[1] - corps(*ci)[2]) * e
    dy = SOL_ECH - max(pied(A, 0), pied(V, yv))
    x0 = 960 - xv / 2
    a, b = (x0, pied(A, dy)), (x0 + xv, pied(V, yv + dy))
    cE, cT = (a, b) if q == 'E' else (b, a)
    cam = cadrage([(*ie[0][1], cE[0], cE[1] - pied(ie[0][1], 0), e, -1), (*it[0][1], cT[0], cT[1] - pied(it[0][1], 0), e, 1)], ECH[n][5], 60)
    return dict(E=cE, T=cT, choc=(x0 + X, dy + Y), cam=cam, v=v)


@M.plan(4, sons=[(0, 'coup', 1.), (8, 'bloc', 1.), (16, 'gros', .9), (24, 'gros', .9), (32, 'bloc', 1.), (40, 'gros', .9), (48, 'gros', 1.), (56, 'bloc', 1.1), (56, 'claque', .8),
                 (17, 'aie', .4), (41, 'aie', .5), (49, 'mal', .4), (5, 'souffle', .5), (13, 'souffle', .4), (21, 'souffle', .5), (29, 'souffle', .4), (37, 'souffle', .5), (45, 'souffle', .5),
                 (53, 'souffle', .5), (62, 'dash', .9)])
def g2_echange(S):
    """Huit coups en quatre temps, sans coupe : on touche, on pare, on encaisse, on rend. Chaque coup s'arme dans la fin du précédent."""
    t = S.t
    n = sum(t >= h for h in H_ECH[1:-1])
    k, L = t - H_ECH[n], H_ECH[n + 1] - H_ECH[n]
    q, touche, ie, it, roul, _ = ECH[n]
    a, b = place_ech(n), place_ech(n + 1)
    e = E_ECH
    u = _e(clamp((k - 4) / (L - 4)), 'in2') if n < 7 else 0.     # passage au coup suivant
    S.cam.x, S.cam.y, S.cam.z = (lie(p, r, u) for p, r in zip(a['cam'], b['cam']))
    S.cam.z *= 1 + .006 * min(k, 4) * (1 - u)
    S.cam.r = lie(roul, ECH[min(7, n + 1)][4], u)
    d = 150 * n + 150 * u                                        # ils traversent la cour en se battant : le décor suit, sans saut
    decor(S, d=d, z=1.7, v=40 * u)
    X, Y = a['choc']
    recul = {'E': 0., 'T': 0.}
    recul['T' if q == 'E' else 'E'] = (9. if touche else 2.) * min(k, 5) * a['v'] * (1 - u)
    if n < 7 or k < 5:
        S.eclat(X, Y, 380 if touche else 250, k, 'sable' if not touche else 'feu' if q == 'E' else 'vert', n, 10, tenu=2)
    if not touche and k < 7:
        S.onde(X, Y, 80 + 80 * k, .6 * (1 - k / 7))
    P = {}
    for c, im in (('E', phase(k, *ie)), ('T', phase(k, *it))):
        x, y = lie(a[c][0], b[c][0], u) + recul[c], lie(a[c][1], b[c][1], u)
        rot = 0.
        if im == (EN, 'crochet4'):                               # la même pose sans la traînée : le poing ne bouge pas
            x += recale(ie[0][1], im, -1)[0] * e
        if n == 7 and k >= 5:                                    # on se ramasse… et on bondit
            s_ = -1 if c == 'T' else 1
            x += s_ * 34 * (k - 4)
            y = SOL_ECH - (0 if k < 7 else 330 * (k - 6) ** 1.2)
            if k >= 7:
                S.cone(x - s_ * 40, SOL_ECH + 40, x, y - 260, 30, 230, ORANGE if c == 'E' else VERT, .75)
                S.fumee(x - s_ * 60, SOL_ECH - 10, 120, 2 * (k - 6), 16, var=s_ + 1, n=10)
        P[c] = (im, x, y, rot)
    for c in ('ET' if q == 'T' else 'TE'):                       # celui qui frappe passe devant
        im, x, y, rot = P[c]
        ombre_de(S, im, x, y, SOL_ECH, e)
        sprite(S, im, x, y, e, -1 if c == 'E' else 1, anc='p', rot=rot)
    impact_devant(S, k, X, Y, 170, n, A=22)


# g3 : Erzo ne vole pas. Son trait rouge fait des lignes cassées, d'un toit à l'autre (les appuis A sont sur les faîtages peints) ;
# Tango, lui, vole : son trait vert tourne en courbe. Chocs C aux instants 10, 22, 32, 40, puis les deux plongent vers la cour.
# Aux chocs 3 et 4 le temps s'arrête (32 à 34, 40 à 42) : on revoit qui se bat, Erzo à droite, Tango à gauche.
CHOCS = ((10, 640, 440), (22, 1180, 370), (32, 800, 470), (40, 1010, 330))
APPUIS = ((4, 1190, 802), (16, 330, 838), (27, 1440, 802), (36, 1190, 802))
ROUGE = sorted(((0, 1230, 1040),) + CHOCS + APPUIS + ((34, 800, 470), (42, 1010, 330), (48, 1640, 1240)))
# (instant, x, y, vers l'instant suivant : courbure, ou les deux points qui tirent la courbe : il fait le tour pour revenir de la gauche)
VERTE = ((0, 700, 1040, 0), (10, 640, 440, 330), (22, 1180, 370, ((700, 20), (130, 400))), (32, 800, 470, 0), (34, 800, 470, -300), (40, 1010, 330, 0),
         (42, 1010, 330, 0), (48, 330, 1240, 0))
# (pose d'Erzo, penché de, pose de Tango, penché de) quand on les voit : poing contre pied, puis pied contre pied
FACE = {2: ((E, '7_20'), 14, (TN, 'pied_vol1'), 14), 3: ((E, '18_15'), 0, (TN, 'talon2'), 0)}
E_FACE = 7.6


@lru_cache(None)
def face(j):
    """Le choc j vu de près : [(pose, x, y, vers, penché)] et le milieu, la largeur, la hauteur du couple."""
    _, X, Y = CHOCS[j]
    iE, rE, iT, rT = FACE[j]
    L, P = [], []
    for ci, v, a in ((iT, 1, rT), (iE, -1, rE)):
        x, y = au_point(ci, X, Y, E_FACE, v, a)
        L.append((ci, x, y, v, a))
        im, (cx, _, cy) = image(*ci), corps(*ci)
        for px, py in ((0, 0), (im.shape[1], 0), (0, im.shape[0]), im.shape[1::-1]):
            dx, dy, b = (px - cx) * (1 if v == compo.SENS.get(ci[0], 1) else -1) * E_FACE, (py - cy) * E_FACE, math.radians(a)
            P.append((x + dx * math.cos(b) - dy * math.sin(b), y + dx * math.sin(b) + dy * math.cos(b)))
    (x0, y0), (x1, y1) = np.min(P, 0), np.max(P, 0)
    return L, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0


@M.plan(3, sons=[(0, 'dash', .8), (4, 'cailloux', .6), (10, 'explosion1', 1.), (10, 'gros', .7), (16, 'cailloux', .6), (22, 'explosion1', 1.), (22, 'gros', .7), (27, 'cailloux', .6),
                 (32, 'explosion2', 1.), (32, 'gros', .8), (36, 'cailloux', .6), (40, 'explosion2', 1.), (40, 'mega', .8), (47, 'sol', .7)])
def g3_deux_lumieres(S):
    """Au-dessus des toits, même soleil couchant : deux traits de lumière. Le rouge ricoche de toit en toit, le vert tourne ; ils se
    percutent. Deux fois, au moment du choc, le temps s'arrête de près : le poing d'Erzo contre le pied de Tango."""
    t = S.t
    q = .7                                                   # tout se passe dans le plan des toits
    fige = next((j for j in FACE if 0 <= t - CHOCS[j][0] < 3), None)
    S.cam.r = kf(t, (0, 3), (S.n, -4))
    if fige is not None:                                     # la caméra saute sur le contact et avance encore un peu
        _, mx, my, w, h = face(fige)
        z = min(1700 / w, 900 / h) * (.94 + .03 * (t - CHOCS[fige][0]))
        S.cam.z = 1 + (z - 1) / q
        S.cam.x, S.cam.y = 960 + (mx - 960) / q, 540 + (my - 540) / q
        S.cam.r = (-4, 4)[fige - 2]
    S.fond('ciel', 1500, -420, p=.1)
    S.fond('ville', 400, base=930, ech=1.2, p=.3)
    S.lumiere(1240, 760, 900, (255, 190, 110), .16, 'halo', p=.3)
    S.fond('toits', 100, base=1180, ech=.9, p=.7)
    S.ton(**CIEL_OR)
    S.ton((.86, .82, .86))                                   # à peine plus sombre que les plans voisins : les deux traits se détachent

    def rouge(u):
        u = clamp(u, -9, 47.99)                                # avant 0 : il monte déjà de la cour
        i = max(j for j in range(len(ROUGE)) if ROUGE[j][0] <= max(0, u))
        a, b = ROUGE[i], ROUGE[i + 1]
        w = (u - a[0]) / (b[0] - a[0])
        return lie(a[1], b[1], w), lie(a[2], b[2], w)

    def verte(u):
        u = clamp(u, -9, 47.99)
        i = max(j for j in range(len(VERTE)) if VERTE[j][0] <= max(0, u))
        a, b = VERTE[i], VERTE[i + 1]
        w = (u - a[0]) / (b[0] - a[0])
        if isinstance(a[3], tuple):
            w = .3 * w + .7 * w * w
            return tuple((1 - w) ** 3 * p0 + 3 * w * (1 - w) ** 2 * p1 + 3 * w * w * (1 - w) * p2 + w ** 3 * p3 for p0, p1, p2, p3 in zip(a[1:3], *a[3], b[1:3]))
        L = math.hypot(b[1] - a[1], b[2] - a[2]) + 1
        nx, ny = -(b[2] - a[2]) / L, (b[1] - a[1]) / L
        d = math.sin(w * math.pi) * a[3]
        w = _e(w, 'in2') * .5 + w * .5 if w > 0 else .5 * w
        return lie(a[1], b[1], w) + nx * d, min(lie(a[2], b[2], w) + ny * d, 760 if 10 <= u < 42 else 1300)
    for j, (h, X, Y) in enumerate(APPUIS):                       # l'appui : les tuiles sautent, le trait repart aussitôt
        k = t - h
        if 0 <= k < 16:
            S.eclat(X, Y - 10, 120, k, 'sable', 20 + j, 9, p=q)
            S.fumee(X, Y, 74, k * 1.3, 18, var=j, n=9, coul='brun', p=q, dirn=-90)
            S.debris(X, Y, k, 13, 24, g=1.9, ouv=70, var=j, coul=((176, 84, 74), (140, 62, 62), (206, 116, 92)), taille=(9, 24), p=q)
    for j, (h, X, Y) in enumerate(CHOCS):                        # quatre chocs, quatre allures différentes
        k = t - h
        if not 0 <= k < 16:
            continue
        if fige is not None and j != fige:                       # de près, on ne voit que le choc du moment
            continue
        m = max(0, k - 2) if j in FACE else k                    # après l'arrêt, l'explosion s'ouvre
        S.lumiere(X, Y, 500, (255, 220, 150), .6 * (1 - k / 16), 'halo', p=q)
        if j == 0:
            S.eclat(X, Y, 230, k, 'feu', j, 11, tenu=2, p=q)
            S.onde(X, Y, 80 + 75 * k, .8 * (1 - k / 16), p=q)
        elif j == 1:                                             # Tango a tapé plus fort : l'éclat est vert, l'air claque
            S.eclat(X, Y, 270, k, 'vert', j, 12, tenu=2, p=q)
            S.eclairs(X, Y, 420 * (1 - k / 20), VERT, 6, var=k // 3, al=1 - k / 16, p=q)
        elif j == 2:
            S.eclat(X, Y, 210 if fige == 2 else 250, k, 'feu', j, 14, tenu=4, p=q)
            S.onde(X, Y, 60 + 110 * m, .8 * clamp(1 - m / 9), (255, 214, 150), p=q)
        else:                                                    # le dernier : le plus gros, il souffle les tuiles du toit
            S.eclat(X, Y, 210, k, 'feu', j, 12, tenu=5, p=q) if fige == 3 else S.eclat(X, Y, 380, k, 'feu', j, 14, tenu=5, p=q)
            S.onde(X, Y, 90 + 130 * m, .9 * clamp(1 - m / 8), p=q)
            S.onde(X, Y, 40 + 90 * m, .6 * clamp(1 - m / 8), (255, 214, 150), p=q)
            if m:
                S.debris(X, 800, m, 26, 34, g=1.5, ouv=80, var=9, coul=((176, 84, 74), (140, 62, 62), (206, 116, 92)), taille=(10, 26), p=q)
        if k == 0 and j not in FACE:
            S.zfin = 1.04
        S.secoue(k, 14 if fige is not None else (30, 34, 34, 46)[j], 9)
    for f, c in ((rouge, (255, 50, 24)), (verte, (30, 226, 60))):
        tr = [f(t - j * .5) for j in range(17, -1, -1)]
        S.arc_trainee(tr, 92, c, 1., 0., p=q)                     # large et franc : la couleur se lit même sur un ciel clair
        S.arc_trainee(tr[6:], 26, (255, 240, 214), .9, 0., p=q)
        S.lumiere(*tr[-1], 130, c, .8, 'halo', p=q)
        S.lumiere(*tr[-1], 32, BLANC, 1., 'boule', p=q)
    if fige is not None:                                         # le temps s'arrête : les deux, semelle contre gant, pile au point du choc
        h, X, Y = CHOCS[fige]
        k = t - h
        S.eclat(X, Y, 190, k + 1, 'feu', fige, 14, tenu=4, p=q)
        for ci, x, y, v, a in face(fige)[0]:
            sprite(S, ci, x, y, E_FACE, v, rot=a, p=q)
        S.lumiere(X, Y, (46, 34, 24)[k], BLANC, (1., .75, .5)[k], 'boule', p=q)
        S.etincelles(X, Y, k + 1, 26, 34, (255, 230, 160), fige, p=q)
    if t >= 46:                                                  # ils touchent la cour, derrière les toits
        for X, c in ((330, VERT), (1640, ORANGE)):
            S.lumiere(X, 1000, 420 + 160 * (t - 46), c, .8, 'halo', p=q)


def coup_vole(S, k, A, A2, V, V2, F, xa, vers, coul, e=19, sol=930, k1=6, k2=9, D=560, roul=0., prof=5, cale=0., marge=80, r=500, etin=(255, 214, 90), var=0, A_=30, zmax=1.,
              vol=None, haut=70, net=None):
    """Un coup complet en un seul plan : le contact est tenu tant que la victime est dessus, puis elle part vraiment
    (`projete`), et se rattrape au sol (pose F, elle laboure la cour) avant de repartir au plan suivant.
    vol = sa pose en vol (à varier d'un coup à l'autre) ; haut = hauteur du vol ; net = la pose du coup sans sa traînée, dès la 3e image."""
    xv, yv, X, Y = contact(*A, 0, 0, e, vers, *V, -vers, yv=0, prof=prof)
    yv -= cale * e                                               # cale : le coup arrive un peu plus bas, pour que les deux aient les pieds au sol
    pied = lambda ci: (corps(*ci)[1] - corps(*ci)[2]) * e
    ya = sol - max(pied(A), yv + pied(V))
    xv, yv, X, Y = xa + xv, ya + yv, xa + X, ya + Y
    fin = xv + vers * D
    c1 = cadrage([(*A, xa, ya, e, vers), (*V, xv, yv, e, -vers)], zmax, marge)
    large = [(*vol, lie(xv, fin, .9), yv - .7 * haut, e, -vers)] if vol else []      # sa pose en vol tient entière, elle aussi
    c2 = cadrage([(*A2, xa + 14 * vers, sol - pied(A2), e, vers), (*F, fin + 90 * vers, sol - pied(F), e, -vers)] + large, zmax, 90)
    u = _e(clamp((k - k1 + 2) / 5), 's')
    S.cam.x, S.cam.y, S.cam.z = (lie(a, b, u) for a, b in zip(c1, c2))
    S.cam.z *= kf(k, (0, 1.06), (3, 1., 'out'))
    S.cam.r = (S.cam.r + roul * (1.4 - .4 * clamp(k / 5))) * (1 - .5 * u)
    decor(S, d=.9 * (S.cam.x - c1[0]), v=30 * clamp((k - k1 + 1) / 2) * clamp((k2 + 2 - k) / 2))
    if k < k1 + 2:                                               # l'éclat s'en va avec la victime : rien ne brille dans le vide
        impact_fort(S, k, X, Y, coul, r=r, var=var, tenu=2)
    tr = 5 * (-1) ** k * clamp(1 - k / 6)
    g = kf(k, (0, 1.12), (3, 1., 'out'))
    cV = V[0]
    if k < k1:                                                   # dessus : le membre qui frappe reste dedans, les deux avancent ensemble
        x, y, im, rot = xv + 2.4 * k * vers + tr, yv, V if k < 3 else V2, .8 * k * vers
        xk, a = xa + 2.4 * k * vers, A
        if net and k >= 2:                                       # la traînée du bras ne fait que passer ; le poing, lui, ne bouge pas
            dx, dy = recale(A, net, vers)
            xk, ya, a = xk + dx * e, ya + dy * e, net
    elif k < k2:                                                 # parti : trois images de vol, le dos en avant
        w = (k - k1 + 1) / (k2 - k1 + 1)
        x, y, im, rot = lie(xv, fin, _e(w, 'out') * .9), yv - haut * math.sin(w * math.pi), vol or (cV, 'projete1' if k % 4 < 2 else 'projete2'), 5 * vers
        xk, a = xa + 14 * vers, A2
    else:                                                        # rattrapé : pied et main au sol, il freine
        x = lie(xv, fin, .9) + vers * 150 * _e(clamp((k - k2 + 1) / 5), 'out')
        y, im, rot = sol - pied(F), F, 0.
        xk, a = xa + 14 * vers, A2
    yk = lie(ya, sol - pied(a), clamp((k - k1 + 1) / 3))         # une fois la victime partie, celui qui a frappé repose les pieds
    ombre_de(S, a, xk, yk + pied(a), sol, e)
    ombre_de(S, im, x, y + pied(im), sol, e)
    if k >= k2:
        for j in range(4):
            S.fumee(x - vers * (150 + 120 * j), sol - 8, 92 - 15 * j, 2.2 * (k - k2) + 2 + 1.6 * j, 17, var=j, n=9, dirn=180 if vers > 0 else 0)
        S.debris(x + vers * 60, sol, k - k2, 9, 24, g=2., ouv=60, var=var, taille=(8, 26))
        S.secoue(k - k2, 14, 6)
    if k1 <= k < k2:
        for j in (2, 1):
            sprite(S, im, x - vers * 70 * j, y + 6 * j, e, -vers, rot=rot, al=.24 / j)
    sv = dict(rot=rot, sx=2 - g, sy=g)
    if k < k2:
        sprite(S, im, x, y, e, -vers, **sv)
    sprite(S, a, xk, yk, e, vers)
    if k >= k2:
        sprite(S, im, x, y, e, -vers, **sv)
    impact_devant(S, k, X, Y, 230, var, etin, A=A_)


@M.plan(1, sons=[(0, 'dash', .6), (3, 'gros', 1.2), (3, 'cri', .6), (12, 'cailloux', .6)])
def g4a_crochet(S):
    """Crochet dans le ventre : le poing y reste jusqu'à ce que Tango parte. Il se rattrape, main au sol."""
    t = S.t
    if t < 3:
        S.cam.r = 6
        decor(S)
        S.perso(T, '7_1', 700, 610, 19, vers=1)
        return elan(S, t, 3, EN, 'crochet1', 1900, 1260, 640, 20, -1, ORANGE)
    coup_vole(S, t - 3, (EN, 'crochet2'), (EN, 'crochet3'), (TN, 'ventre1'), (TN, 'ventre2'), (TG, '10_3'), 1230, -1, 'feu', e=20, prof=8, roul=6, k2=9, marge=170,
              vol=(TN, 'projete3'), net=(EN, 'crochet4'))


@M.plan(1, sons=[(0, 'dash', .5), (2, 'gros', 1.2), (2, 'aie', .7), (11, 'cailloux', .6)])
def g4b_coude(S):
    """Tango repart aussitôt de son appui : le coude dans la joue. Erzo glisse sur ses talons et tient debout."""
    t = S.t
    S.cam.r = 7
    if t < 2:
        decor(S)
        S.perso(EN, 'crochet3', 1290, 630, 19, vers=-1)
        return elan(S, t, 2, T, '8_1', 400, 640, 620, 20, 1, VERT)
    coup_vole(S, t - 2, (TN, 'coude1'), (TN, 'coude1'), (EN, 'joue1'), (EN, 'joue2'), (E, '5_18'), 640, 1, 'vert', e=20, cale=3, marge=110, etin=(200, 255, 170), var=1)


@M.plan(1, sons=[(0, 'dash', .5), (2, 'mega', .9), (2, 'mal', .6), (12, 'sol_lourd', .6)])
def g4c_genou(S):
    """Erzo rebondit de sa glissade : le genou sous le menton. Le seul coup de genou d'Erzo dans cet acte."""
    t = S.t
    S.cam.r = -8
    if t < 2:
        decor(S)
        S.perso(TN, 'coude1', 700, 620, 19, vers=1)
        return elan(S, t, 2, EN, 'ramasse1', 1500, 1200, 720, 19, -1, ORANGE)
    coup_vole(S, t - 2, (EN, 'genou1'), (EN, 'ramasse1'), (TN, 'tete_arriere1'), (TN, 'tete_arriere2'), (TG, '10_2'), 1190, -1, 'feu', e=19, k1=7, k2=10, marge=175, r=520, var=2, A_=40,
              vol=(TN, 'tete_arriere2'), haut=150)


# g5 : la pose dessinée pour ce coup (chacun le poing dans la joue de l'autre) ; à défaut, les deux directs, bras décalés
CONTRE = all('rcontre1' in planche(c)[1] for c in (EN, TN))
C_T, C_E = ((TN, 'contre1'), (EN, 'contre1')) if CONTRE else ((T, '7_2'), (E, '1_14'))


def joues(S, X, Y, e, ec=0., dt=0., de=0.):
    """Contre croisé : le poing d'Erzo sur la joue de Tango et le poing de Tango sur la joue d'Erzo, au même instant.
    (X, Y) = milieu des deux visages. Le bras de Tango passe au-dessus, celui d'Erzo en dessous ; ec = écart en plus (px de planche).
    Rend les deux points de contact (joue de Tango, joue d'Erzo)."""
    def pt(ci, champ, v, defaut):
        return repere(*ci, champ, v) or defaut
    tT, fT = pt(C_T, 'touche', 1, (6., -3.)), pt(C_T, 'frappe', 1, (21., 1.))
    tE, fE = pt(C_E, 'touche', -1, (-6., -3.)), pt(C_E, 'frappe', -1, (-24., .5))
    lon = ((fT[0] - tT[0]) + (tE[0] - fE[0])) / 2 - 1 + ec       # d'une joue à l'autre : la longueur d'un bras, un pixel enfoncé
    yE = Y - tE[1] * e
    yT = yE + ((tE[1] + fE[1]) / 2 - (tT[1] + fT[1]) / 2 - 3.2) * e
    xT, xE = X - (lon / 2 + tT[0]) * e + dt, X + (lon / 2 - tE[0]) * e + de
    S.perso(*C_T, xT, yT, e, vers=1)
    S.perso(*C_E, xE, yE, e, vers=-1)
    im = image(*C_T).copy()                                      # son gant repasse devant le visage d'Erzo : même dessin, même place
    cx, _, cy = corps(*C_T)
    im[:, :int(cx + fT[0] - 9)] = 0
    S._pose(im, S.m() @ compo._T(xT, yT) @ compo._S(e, e) @ compo._T(-cx, -cy))
    return (xE + fE[0] * e, yE + fE[1] * e), (xT + fT[0] * e, yT + fT[1] * e), (xT, yT), (xE, yE)


@M.plan(3, sons=[(0, 'souffle', 1.2), (4, 'souffle', 1.2), (14, 'mega', 1.4), (14, 'boum2', .8), (16, 'mal', .7), (16, 'aie', .7), (34, 'gros', 1.), (34, 'souffle', .8), (39, 'cailloux', .8), (40, 'gravats', .5)])
def g5_coup_croise(S):
    """Les deux bras se croisent… les deux poings touchent en même temps, ça tient… et les deux sont éjectés, chacun de son côté."""
    t = S.t
    h = 11
    if t < h:
        S.cam.r = -8
        decor(S, z=1.9, flou=6, lum=.8)
        u = _e(t / h, 'in2')
        ec = lie(4.5, 2.6, u)                                    # le bras de Tango passe au-dessus, celui d'Erzo en dessous
        S.cone(-900, 470, -160 + 700 * u, 520, 40, 250, VERT, .8)
        S.cone(2820, 800, 2080 - 700 * u, 720, 40, 250, ORANGE, .8)
        S.perso(T, '7_2', -160 + 700 * u, 620 - (ec + 1.1) * 34, 34, vers=1)
        S.perso(E, '1_14', 2080 - 700 * u, 620 + (ec - .6) * 34, 34, vers=-1)
        return
    if t == h:
        return S.blanc()
    if t < h + 3:
        return S.noir_etoile(960, 480, 420 + 260 * (t - h), var=t)
    k = t - h - 3                                                # le contact : 20 images, ils poussent, rien ne cède
    q = t - 34                                                   # la rupture : 14 images
    e, X, Y, sol = 19, 960, 520, 520 + 23 * 19
    S.cam.r = kf(k, (0, 5), (19, 1), (24, 0))
    if q < 0:
        S.cam.z = kf(k, (0, 1.04), (5, .96, 'out'), (19, 1.05, 'lin'))
        S.cam.x, S.cam.y = 960, 510
        decor(S, z=1.7, lum=.85)
        v = 3 * (1 if t % 2 else -1)
        # le point de contact exact de chaque poing : l'éclat part du gant, pas du vide
        S2 = Image(S.W, S.H, S.t, S.n, S.g, S.N)
        S2.cam = S.cam
        (a, b, _, _) = joues(S2, X, Y, e, 0., v, -v)
        S.rayons(X, Y, 26, (255, 236, 190), .6 * (1 - k / 7), r0=330) if k < 7 else None
        S.eclat(*a, 360, k, 'feu', 5, 14, tenu=9)
        S.eclat(*b, 360, k, 'vert', 6, 14, tenu=9)
        for x in (X - 260, X + 260):
            S.ombre(x, sol, 15 * e, .34)
        S.fissures(X, sol + 10, 700, 9, 12, 11, plat=.22, g=clamp(k / 6))
        joues(S, X, Y, e, 0., v, -v)
        for j, (p, c) in enumerate(((a, (255, 214, 120)), (b, (190, 255, 170)))):
            if k < 4:
                S.lumiere(*p, 150 + 24 * k, BLANC, (1., .8, .4, .15)[k], 'boule')
            S.etincelles(*p, k % 9, 14, 38, c, k // 9 + 4 * j)
        S.secoue(k, 56, 12) if k < 8 else S.secoue(1 + k % 2, 7, 5)
        S.chroma += max(0., 9 - 1.1 * k)
        return
    # éjectés en sens opposés. Erzo décolle, puis laboure la cour sur ses talons ; Tango, lui, reste debout : la tête tournée par le
    # poing, il part à reculons sur un pied, la main à la mâchoire, et se rattrape de justesse
    vole, d0 = 5, 300
    d = kf(q, (-1, d0), (vole, 640, 'out'), (13, 760, 'out'))
    fT, fE = (TN, 'titube2'), (E, '5_18')
    pied = lambda ci: (corps(*ci)[1] - corps(*ci)[2]) * e
    S.cam.x, S.cam.y, z2 = cadrage([(TN, 'titube1', X - 585, sol - pied((TN, 'titube1')), e, 1), (*fE, X + 760, sol - pied(fE), e, -1)], 1., 60)
    S.cam.z = kf(q, (-1, 1.05), (3, z2, 'out'), (13, z2 * .98))
    S.cam.x, S.cam.y = kf(q, (-1, 960), (3, S.cam.x, 'out')), kf(q, (-1, 510), (3, S.cam.y, 'out'))
    decor(S, z=1.7, lum=.85)
    S.fissures(X, sol + 10, 700, 9, 12, 11, plat=.22, g=1.)
    if q < 9:
        if q < 5:
            S.eclat(X, Y, 330, q, 'feu', 8, 7)
        S.onde(X, Y, 140 + 150 * q, .85 * (1 - q / 9))
    iT = phase(q, (0, (TN, 'joue2')), (3, (TN, 'titube1')), (8, fT))
    x = X - kf(q, (-1, d0), (vole, 530, 'out'), (13, 620, 'out'))      # ses pieds ne quittent pas le sol : ils y tracent leur sillon
    S.ombre(x, sol, 15 * e, .36)
    for j in range(3):
        S.fumee(x + 90 + 120 * j, sol - 8, 92 - 14 * j, 1.5 * q + 2 - 2.2 * j, 20, var=20 + j, n=9, dirn=0)
    if q < 8:
        S.debris(x + 60, sol, q, 10, 22, g=2., ouv=60, var=7, taille=(8, 24))
        for j in (2, 1):
            sprite(S, iT, x + 58 * j * (1 - q / 9), sol, e, 1, anc='p', al=.24 / j)
    sprite(S, iT, x, sol, e, 1, anc='p', rot=-kf(q, (0, 7), (3, 4), (8, 0)))
    for (cN, F, s_, v, c) in ((EN, fE, 1, -1, ORANGE),):
        x = X + s_ * d
        w = clamp((q + 1) / (vole + 1))
        S.ombre(x, sol, 14 * e, .34)
        if q < vole:
            im, y, rot = (cN, 'projete3'), Y + 40 + 170 * w - 90 * math.sin(w * math.pi), s_ * 6
            for j in (2, 1):
                sprite(S, im, x - s_ * 62 * j, y, e, v, rot=rot, al=.24 / j)
        else:
            im, y, rot = F, sol - pied(F), 0.
            for j in range(5):
                S.fumee(x - s_ * (140 + 110 * j), sol - 8, 104 - 14 * j, 1.7 * (q - vole) + 2 + 1.6 * j, 20, var=j + (s_ > 0) * 6, n=9, dirn=180 if s_ > 0 else 0)
            S.debris(x + s_ * 50, sol, q - vole, 12, 26, g=2., ouv=60, var=s_ + 2, taille=(8, 28))
        sprite(S, im, x, y, e, v, rot=rot)
    S.secoue(q, 40, 9)
    S.secoue(q - vole, 18, 7)
    S.etincelles(X, Y, q, 30, 60, (255, 230, 160), 3)
