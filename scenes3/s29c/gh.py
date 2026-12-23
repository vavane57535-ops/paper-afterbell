"""Fin de l'acte G (coup de boule, déluge, l'horloge qui tombe, le coup final) et H (silence) — temps 178 à la fin."""
from .base import *
from .base import _e, compo
from .ab import COURSE_E
from .d import BOULE_T, COURSE_T, POING_T
from .f import PIECES, cielO, courO, courseO, rouage
from engine.compo import _R, _S, _T, _dec


# =================================================================== outils de ce fichier
# poses en l'air : leur ombre reste au sol, sous eux ; les autres ont l'ombre sous leurs semelles
VOLE = {(TN, i) for i in ('ventre1', 'ventre2', 'tete_arriere1', 'tete_arriere2', 'projete1', 'projete2', 'projete3')} | {(E, '3_20'), (E, '3_21')}


def semelles(c, i, e):
    """Hauteur (px) entre le centre du corps et le bas des pieds."""
    return (corps(c, i)[1] - corps(c, i)[2]) * e


def ombre_sous(S, c, i, x, y, e, sol):
    """Ombre portée d'un perso dont le centre est en (x, y) ; elle rétrécit et pâlit quand il monte."""
    bas = y + semelles(c, i, e)
    ys = max(sol, bas) if (c, i) in VOLE else bas
    h = clamp(1 - (ys - bas) / 700.)
    S.ombre(x, ys, 15 * e * (.6 + .4 * h), .38 * h)


def cogne(S, k, A, iA, V, iV, xa, ya, e, vers, dec=(0, 0), ra=0., prof=4., tenue=6, v=26., acc=3., monte=0., fond=None, coul='feu',
          z=((0, 1.16), (4, 1., 'out'), (30, 1.08, 'lin')), roul=0., r=520, R=250, A_=44, var=0, etin=(255, 214, 90), tenu=9, iV2=None,
          n2=5, leve=0., sol=None, envol=('projete1', 'projete2')):
    """Coup posé au pixel : la victime reste collée `tenue` images au point touché, PUIS elle part, et son corps se dégage
    de l'attaquant dès les premières images du vol. dec = décalage (px de planche) de la victime par rapport à son point `touche`.
    sol = y du sol (ombres portées) ; envol = poses de la victime une fois en l'air."""
    A, iA = pz(A, iA)
    V, iV0 = pz(V, iV)
    iV2 = iV2 or APRES.get((V, iV0), iV0)
    S.cam.z = kf(k, *z)
    S.cam.r += roul * (1.4 - .4 * clamp(k / 5))
    xv, yv, X, Y = contact(A, iA, xa, ya, e, vers, V, iV0, -vers, prof=prof, rot=ra)
    xv, yv = xv + dec[0] * e * vers, yv + dec[1] * e

    def vol(k):
        q = max(0., k - tenue)
        i = iV0 if not q else iV2
        if q > n2 and (V, iV2) in ENVOL:
            i = envol[k % 6 // 3 % len(envol)]
        x = xv + (1.6 * min(k, tenue) + v * q + acc * q * q) * vers
        if q:                                                    # aucun membre de la victime ne reste dans l'attaquant
            libre = X + (cote(V, i, -vers, -vers) - 2) * e * vers
            x = vers * max(vers * x, vers * (xv + (libre - xv) * clamp(q / 3)) + v * max(0, q - 2))
        return i, x, yv - leve * min(k, tenue) - monte * q, q
    cadre(S, (A, iA, xa, ya, e, vers), (V, iV0, xv, yv, e, -vers))

    def manque(kk):
        i, x, _, _ = vol(max(0, kk))
        return max(0., vers * (x - S.cam.x) + cote(V, i, vers, -vers) * e + 120 - 960 / S.cam.z)
    S.cam.x += vers * sum(manque(k + n) for n in range(-1, 3)) / 4      # la caméra part un rien avant lui : il ne touche jamais le bord
    i, x, y, q = vol(k)
    if fond:
        fond(S, X, Y)
    else:
        decor(S, d=vers * (9 * q + 2.2 * q * q) + .8 * (S.cam.x - 960), v=26 * clamp(q / 4))
    impact_fort(S, k, X, Y, coul, r=r, var=var, tenu=tenu)
    g = kf(k, (0, 1.12), (3, 1., 'out'))
    tr = 5 * (-1) ** k * clamp(1 - k / 6)
    if sol is not None:
        ombre_sous(S, V, i, x, y, e, sol)
        ombre_sous(S, A, iA, xa + (.9 * min(k, tenue) + 1.5 * q) * vers, ya, e, sol)
    for n in (2, 1):
        if q > 1:
            S.perso(V, i, x - vers * n * (.3 * v + acc * q), y, e, vers=-vers, al=.26 / n)
    S.perso(V, i, x + tr, y, e, vers=-vers, sx=2 - g, sy=g, rot=.8 * q * vers)
    S.perso(A, iA, xa + (.9 * min(k, tenue) + 1.5 * q) * vers, ya, e, vers=vers, rot=ra)
    impact_devant(S, k, X, Y, R, var, etin, A=A_)
    return X, Y


def flou_perso(S, cle, iid, x, y, e, vers, ray, lum=.8):
    """Perso hors de la zone de netteté (premier plan)."""
    im = image(cle, iid)
    cx, _, cy = corps(cle, iid)
    q = 4
    b = max(1, int(3 * ray / e))
    g = cv2.copyMakeBorder(cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_NEAREST), b * q, b * q, b * q, b * q, cv2.BORDER_CONSTANT)
    g = g.astype(np.float32)
    g[..., :3] *= g[..., 3:] / 255. * lum
    g = np.clip(cv2.GaussianBlur(g, (0, 0), max(.6, ray * q / e)), 0, 255).astype(np.uint8)
    f = 1 if vers == SENS.get(cle, 1) else -1
    S._pose(g, S.m() @ _T(x, y) @ _S(e / q * f, e / q) @ _T(-(cx + b) * q, -(cy + b) * q), interp=cv2.INTER_LINEAR, premult=True)


def casse(x0, y0, x1, y1, n, amp, *g):
    """Ligne brisée de (x0, y0) à (x1, y1) : le bord d'une pierre cassée."""
    rg = alea('casse', *g)
    L = math.hypot(x1 - x0, y1 - y0) + 1e-6
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    P = [(x0, y0)]
    for i in range(1, n):
        u, o = (i + rg.uniform(-.25, .25)) / n, rg.uniform(-amp, amp)
        P.append((x0 + (x1 - x0) * u + nx * o, y0 + (y1 - y0) * u + ny * o))
    return P + [(x1, y1)]


def taille(im, P, ep=34, trait=9, tranche=(96, 66, 60)):
    """Morceau d'un décor cassé suivant le polygone P : la matière, une tranche sombre dessous, un contour."""
    im = im if im.shape[2] == 4 else cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
    Q = np.array(P, np.float32)
    x0, y0 = np.floor(Q.min(0)).astype(int) - trait - 2
    x1, y1 = np.ceil(Q.max(0)).astype(int) + trait + ep + 3
    Q = np.round(Q - [x0, y0]).astype(np.int32)
    s = cv2.warpAffine(im, np.float32([[1, 0, -x0], [0, 1, -y0]]), (int(x1 - x0), int(y1 - y0)))
    m = np.zeros(s.shape[:2], np.uint8)
    cv2.fillPoly(m, [Q], 255, cv2.LINE_AA)
    m = np.minimum(m, s[..., 3])
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * trait + 1, 2 * trait + 1))
    bas = np.zeros_like(m)
    for d in range(0, ep + 1, 4):
        bas = np.maximum(bas, cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, d]]), m.shape[::-1]))
    o = np.zeros_like(s)
    for masque, c in ((cv2.dilate(bas, ker), (30, 24, 40)), (bas, bgr(tranche)), (cv2.dilate(m, np.ones((5, 5), np.uint8)), (30, 24, 40))):
        a = masque[..., None] / 255.
        o[..., :3] = o[..., :3] * (1 - a) + np.array(c) * a
        o[..., 3] = np.maximum(o[..., 3], masque)
    a = m[..., None] / 255.
    o[..., :3] = o[..., :3] * (1 - a) + s[..., :3] * a
    c = Q.mean(0)
    return o, (float(c[0]), float(c[1])), (float(c[0] + x0), float(c[1] + y0))


def morceau(S, m, x, y, ech, rot=0., lum=1., p=1., centre=None):
    """Pose un morceau (résultat de `taille`) : (x, y) = son centre."""
    im, (cx, cy), _ = m
    if lum != 1.:
        im = im.copy()
        im[..., :3] = (im[..., :3] * lum).astype(np.uint8)
    S._pose(im, S.m(p) @ _T(x, y) @ _R(rot) @ _S(ech, ech) @ _T(-cx, -cy), interp=cv2.INTER_LINEAR)


CAD = 700.                                                       # rayon du cadran entier, dans l'image du décor


@lru_cache(None)
def cadran():
    """Le cadran de la tour, fêlé, avec ses aiguilles arrêtées."""
    im = _dec('horloge').copy()
    for nom, a in (('aiguille_h', 46), ('aiguille_m', 200)):
        q = _dec(nom)
        M = _T(700, 700) @ _R(a) @ _T(-q.shape[1] / 2, -q.shape[0] / 2)
        w = cv2.warpAffine(q, M[:2], (1400, 1400))
        k = w[..., 3:] / 255.
        im[..., :3] = im[..., :3] * (1 - k) + w[..., :3] * k
    rg = alea('felures')
    for i in range(7):
        a, x, y = (i + rg.uniform(-.3, .3)) * TAU / 7, 700., 700.
        for j in range(9):
            a += rg.uniform(-.45, .45)
            nx, ny = x + math.cos(a) * 78, y + math.sin(a) * 78
            cv2.line(im, (int(x), int(y)), (int(nx), int(ny)), (44, 30, 40, 255), 13 - j, cv2.LINE_AA)
            x, y = nx, ny
    return im


def secteur(a0, a1, *g, r0=0., r1=720.):
    """Contour d'un quartier de cadran entre deux angles (degrés), bords cassés."""
    b0, b1 = math.radians(a0), math.radians(a1)
    c = 700.
    p = lambda r, b: (c + math.cos(b) * r, c + math.sin(b) * r)
    arc = [p(r1, b0 + (b1 - b0) * i / 10) for i in range(11)]
    return casse(*p(r0, b0), *arc[0], 8, 34, a0, *g) + arc[1:-1] + casse(*arc[-1], *p(r0, b1), 8, 34, a1, *g)


@lru_cache(None)
def cadran_entame():
    """Cadran auquel il manque un quart (emporté par l'explosion de l'horloge)."""
    return taille(cadran(), secteur(8, 280), 60, 12)


@lru_cache(None)
def quartiers():
    """Ce qui en reste, en six morceaux."""
    A = (8, 58, 100, 146, 190, 236, 280)
    return tuple(taille(cadran(), secteur(a, b, 'q'), 60, 12) for a, b in zip(A, A[1:]))


@lru_cache(None)
def briques(j):
    """Bloc de maçonnerie de la tour (le mur de l'école, cassé)."""
    rg = alea('brique', j)
    x, y = ((1015, 320), (1000, 640), (1030, 1300), (1010, 1620), (1022, 760), (1000, 1760))[j % 6]
    n = int(rg.integers(7, 10))
    P = [(x + math.cos(i * TAU / n + .3) * 235 * rg.uniform(.7, 1.05), y + math.sin(i * TAU / n + .3) * 200 * rg.uniform(.7, 1.05)) for i in range(n)]
    return taille(_dec('mur'), P, 70, 11)


@lru_cache(None)
def pan_de_tour():
    """Grand pan de brique et de pierre d'angle resté accroché au cadran."""
    im = cv2.resize(_dec('mur')[1110:1990, 772:1268], None, fx=3., fy=2.2, interpolation=cv2.INTER_LINEAR)
    P = casse(110, 260, 760, 90, 5, 60, 1) + casse(1290, 170, 1420, 900, 5, 60, 2) + casse(1330, 1560, 620, 1820, 5, 70, 3) + casse(180, 1590, 60, 900, 5, 60, 4)
    return taille(im, P, 90, 12)


def horloge_brisee(S, x, y, e, a):
    """L'horloge telle que l'explosion de f1 l'a laissée : un quart en moins, rouages à l'air, un pan de tour derrière. e = rayon."""
    ech = e / CAD
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    P = lambda dx, dy: (x + (dx * c - dy * s) * e, y + (dx * s + dy * c) * e)
    morceau(S, pan_de_tour(), *P(.05, .02), ech * .92, a, .82)
    for dx, dy, r, v in ((.34, -.36, .30, 1), (.66, -.62, .22, -1), (.20, -.74, .19, -1), (.74, -.20, .17, 1)):
        rouage(S, *P(dx, dy), r * e, math.radians(a) + v * S.t * .05 + dx * 9)
    m = cadran_entame()
    morceau(S, m, *P((m[2][0] - 700) / CAD, (m[2][1] - 700) / CAD), ech, a)


@lru_cache(None)
def ecole_brisee():
    """L'école depuis f1 : la tour de l'horloge n'est plus qu'un moignon."""
    im = _dec('ecole').copy()
    P = casse(1488, 395, 1912, 300, 9, 34, 'tour')
    m = np.full(im.shape[:2], 255, np.uint8)
    Q = np.round(np.array([(1470, -10), (1470, 395)] + P + [(1930, 300), (1930, -10)])).astype(np.int32)
    cv2.fillPoly(m, [Q], 0)
    T0 = np.round(np.array(P)).astype(np.int32)
    cv2.polylines(im, [T0 + [0, 12]], False, (62, 50, 84, 255), 30, cv2.LINE_AA)
    cv2.polylines(im, [T0], False, (36, 26, 44, 255), 12, cv2.LINE_AA)
    im[..., 3] = np.minimum(im[..., 3], m)
    return im


@lru_cache(4)
def _ecole_brisee_premul():
    q = ecole_brisee().astype(np.float32)
    q[..., :3] *= q[..., 3:] / 255.
    return q.astype(np.uint8)


def courB(S, hor=560, ox=0., ech=.5, soleil=True, z=0.):
    """La cour au couchant, l'école avec sa tour cassée (même mise en place que courO)."""
    S.fond('ciel', 300 + ox * .05, -620, p=.15)
    S.fond('ville', 200 + ox * .12, base=hor + 26, p=.3)
    im = _ecole_brisee_premul()
    S._pose(im, S.m(.45) @ _T(1010 - ox * .3, hor + 22) @ _S(ech, ech) @ _T(-im.shape[1] / 2, -im.shape[0]), interp=cv2.INTER_LINEAR, premult=True)
    S.fond('arbres', 700 + ox * .4, base=hor + 40, ech=.62, p=.5)
    S.sol(hor, ox * 1.2, z, haut=900., brume=((206, 222, 236), .75), lum=.80)
    S.ton(**SOL_OR)
    if soleil:
        S.lumiere(960, hor - 60, 900, (255, 170, 70), .6, 'halo', p=.4)


@M.plan(2, sons=[(0, 'gravats', .7), (8, 'charge', .9), (8, 'dbz/aura/aura_pulsee_02', .8), (18, 'elec', .6), (24, 'cri', 1.)])
def g6_a_fond(S):
    """Écran coupé : les deux montent à fond."""
    def g(s):
        s.cam.r = -3
        decor(s, lum=.6)
        s.ton((.62, 1., .80))
        aura_x = 560
        s.aura(aura_x, 535, 420 + 12 * (s.t % 3), 560, 'vert', .95, q=10)
        s.perso(TG, '5_14' if s.t > 6 else '5_13', aura_x, 590, 16.5, vers=1)
        s.eclairs(aura_x, 600, 520, VERT, 5)
        s.debris(aura_x, 1040, s.t, 12, 24, g=.2, ouv=50)

    def d(s):
        s.cam.r = 3
        decor(s, lum=.68)
        s.aura(1420, 535, 420 + 12 * (s.t % 3), 560, 'feu', .95, q=10)
        s.perso(EN, 'cri1' if s.t % 4 < 2 else 'cri2', 1420, 590, 16.5, vers=-1)
        s.eclairs(1420, 600, 520, (255, 190, 90), 5)
        s.debris(1420, 1040, s.t, 12, 24, g=.2, ouv=50)
    S.partage(g, d, 1090, 830)
    S.secoue(1 + S.t % 2, 9, 5)
    S.zfin = 1 + .003 * S.t


@M.plan(2.5, sons=[(2, 'gros', 1.2), (17, 'claque', .9), (20, 'dbz/divers/tonal_court_01', .5), (27, 'mega', 1.3), (27, 'mal', .8)])
def g7_coup_de_boule(S):
    """Le poing de Tango s'écrase sur son front. Erzo ne recule pas, les bras le long du corps. Il l'empoigne : coup de boule."""
    t = S.t
    h = 27
    e = 18
    if t < h:
        S.cam.y = 545
        S.cam.r = -3                                             # (penché vers eux : leurs pieds sont sur la même ligne)
        yt = 530
        xv, yv, X, Y = contact(T, '7_2', 580, yt, e, 1, E, '26_16', -1, yv=yt + 4.4 * e, prof=4)
    if t < 17:                                                   # il encaisse sans bouger
        S.cam.z = kf(t, (0, 1.12), (4, 1., 'out'), (17, 1.12, 'in2'))
        S.cam.x = kf(t, (0, 960), (17, 1000))
        decor(S, z=1.7, lum=.85)
        k = t - 2
        if k >= 0:
            S.eclat(X, Y, 330, k, 'vert', 3, 10)
        ombre_sous(S, E, '26_16', xv, yv, e, 0)
        ombre_sous(S, T, '7_2', 580, yt, e, 0)
        S.perso(E, '26_16', xv + (7 * (-1) ** k * clamp(1 - k / 5) if k >= 0 else 0), yv, e, vers=-1)
        S.perso(T, '7_1' if t < 1 else '7_2', 580 + kf(t, (0, -130), (2, 0, 'lin')), yt, e, vers=1)
        if t > 8:
            S.ting(xv - 40, yv - 110, 40 + 26 * (t - 8), (255, 120, 60), .9)
        impact_devant(S, k, X, Y, 190, A=20)
        return
    if t < h:                                                    # il lui attrape le poignet, la tête part en arrière… et il tire
        k = t - 17
        S.cam.z = 1.12 - .02 * k
        S.cam.x = 1000
        decor(S, z=1.7, lum=.85)
        fx, fy = repere(EN, 'tete1', 'frappe', -1)
        tire = kf(k, (5, 0), (10, 1, 'in2'))
        xt = 580 + 120 * tire                                    # Tango est tiré vers lui
        xe = xt + (16 - fx) * e + kf(k, (0, -30), (3, 0, 'out'), (7, 24)) - 150 * tire
        ombre_sous(S, T, '7_2', xt, yt, e, 0)
        ombre_sous(S, EN, 'tete1', xe, yt - (fy + 1) * e, e, 0)
        S.perso(T, '7_2', xt, yt, e, vers=1)
        if k < 9:
            S.perso(EN, 'tete1', xe, yt - (fy + 1) * e, e, vers=-1)
        else:                                                    # le front part
            S.perso(EN, 'tete2', xe - 40, yt + 10, e, vers=-1, rot=9, etire=(0, 1.12), flou=(46, 0))
        if k < 5:
            S.onde(xt + 16 * e, yt + 10, 60 + 30 * k, .6 * (1 - k / 5))
        S.secoue(k, 12, 6)
        return
    cogne(S, t - h, EN, 'tete2', TN, 'tete_arriere1', 1215, 548, 18, -1, dec=(4.5, 3.5), ra=9, prof=0, tenue=6, v=30, acc=4, monte=6, leve=3,
          coul='feu', roul=-6, r=600, R=230, A_=50, z=((0, 1.06), (4, 1., 'out'), (16, 1.05)), sol=548 + semelles(EN, 'tete2', 18))


POINGS = {'rafale1': ((-23, -6.5), (-18, 5.4)), 'rafale2': ((-23, 1.2), (-16, -7.6), (-17, 5.3)), 'rafale3': ((-24, 7.5), (-15, -7.6), (-18, -.6))}


@M.plan(3, sons=[(0, 'dash', .8), (2, 'rafale', 1.2), (15, 'rafale', 1.2), (0, 'cri', 1.), (33, 'mega', 1.2), (34, 'mal', .8)])
def g8_deluge(S):
    """Il le rattrape en plein vol : déluge de poings, puis le dernier le décolle : il part à l'horizontale, bras en croix."""
    t = S.t
    h = 30
    sol = 620 + semelles(EN, 'rafale2', 17)
    if t < h:
        S.cam.z = kf(t, (0, 1.12), (h, 1.02))
        S.cam.r = -3 + 1.3 * math.sin(t * .8)
        decor(S, d=-24 * t, v=24)
        x = 1250 - 4 * t
        e = 17
        if t < 2:                                                # Tango est encore en l'air, Erzo lui saute dessus
            S.cone(2300, 640, x + 110 - 70 * t, 620, 40, 260, ORANGE, .7)
            ombre_sous(S, TN, 'projete2', 500 + 40 * t, 600, e, sol)
            ombre_sous(S, E, '3_21' if t else '3_20', x + 110 - 70 * t, 620, e, sol)
            S.perso(TN, 'projete2' if t else 'projete1', 500 + 40 * t, 600, e, vers=1)
            S.perso(E, '3_21' if t else '3_20', x + 110 - 70 * t, 620, e, vers=-1, etire=(0, 1.2), flou=(60, 0))
            return
        n = (t - 2) // 3
        k = (t - 2) % 3
        ie = 'rafale%d' % ((2, 1, 3)[n % 3])
        it = ('ventre1', 'joue1', 'ventre2', 'ventre1', 'tete_arriere1', 'ventre2')[n % 6]
        xv, yv, X, Y = contact(EN, ie, x, 620, e, -1, TN, it, 1, prof=5)
        ombre_sous(S, TN, it, xv - 34 - 7 * k, yv - 3 * k, e, sol)
        ombre_sous(S, EN, ie, x, 620, e, sol)
        S.perso(TN, it, xv - 34 - 7 * k, yv - 3 * k, e, vers=1)
        S.perso(EN, ie, x, 620, e, vers=-1)
        for j, (dx, dy) in enumerate(POINGS[ie]):                # un éclat au bout de chaque poing dessiné
            px, py = (X, Y) if j == 0 else (x + dx * e, 620 + dy * e)
            S.eclat(px, py, 170 if j == 0 else 78, k + 1 + (j > 0), 'feu', n + 9 * j, 8)
        S.lumiere(X, Y, 50 * (1 - k / 3), BLANC, 1., 'boule')
        S.etincelles(X, Y, k + 1, 14, 44, (255, 220, 130), n, dirn=180, ouv=80)
        S.secoue(3, 16, 14)
        return
    if t < h + 3:
        S.cam.r = 6
        decor(S)
        ombre_sous(S, TN, 'joue2', 700, 585, 19, 0)
        ombre_sous(S, E, '1_13', 1300 - 12 * (t - h), 590, 20, 0)
        S.perso(TN, 'joue2', 700, 585, 19, vers=1)
        S.perso(E, '1_13', 1300 - 12 * (t - h), 590, 20, vers=-1)
        return
    S.cam.r = 6
    cogne(S, t - h - 3, E, '1_15', TN, 'joue1', 1330, 645, 20, -1, prof=5, tenue=5, n2=1, v=40, acc=3, monte=8, envol=('projete3',), r=560, A_=50,
          z=((0, 1.02), (4, .97, 'out'), (7, .93), (13, .78, 'out')), sol=645 + semelles(E, '1_15', 20))


CHX = 1340                                                       # la place de Chann dans la cour (g9, g12, g13)


@M.plan(1.5, sons=[(0, 'grondement', 1.1), (0, 'dbz/divers/craquement_01', .8), (4, 'gravats', .6), (12, 'voix/film2/chann_v2_1', 1.2)])
def g9_la_tour_tombe(S):
    """L'horloge déjà éventrée finit de tomber de la tour cassée. Dessous : Chann, qui appelle Erzo (à gauche).
    À la coupe, l'horloge est encore à la cime des arbres : seule son ombre a déjà atteint Chann."""
    t = S.t
    S.cam.r = 3
    S.cam.z = kf(t, (0, 1.06), (S.n, 1.))
    courB(S, 690, ech=.45)
    for j in range(3):                                           # la tour vient de lâcher
        S.fumee(960 + 90 * (j - 1), 170, 120, t + 3 - 3 * j, 30, var=j, n=10, coul='creme' if j % 2 else 'gris', p=.45)
    S.debris(960, 170, t + 2, 14, 13, g=.9, ouv=90, taille=(8, 22), p=.45, coul=PIECES)
    k = kf(t, (0, 0), (S.n, 1, 'in2'))
    y = -130 + 235 * k
    S.ombre(CHX, 890, 240 + 260 * k, .35 + .35 * k)
    S.perso('chann', '9_3' if t < 9 else '30_9' if t % 6 < 3 else '30_10', CHX, 890, 8, vers=1, anc='p')
    for j, (dx, dy, r) in enumerate(((-430, -120, .42), (400, 40, .36), (-330, 230, .28), (380, -270, .4))):
        morceau(S, briques(j), CHX + dx, y + dy + 90 * k * (j % 2), r, 20 * j + (3 - 2 * j) * t, .92)
    horloge_brisee(S, CHX - 30, y, 300, -16 + 16 * k)
    for j, dx in enumerate((-300, 290)):                         # les gravats tombent de part et d'autre, jamais sur Chann
        S.debris(CHX + dx, 60 + 70 * j, t - 3 - 4 * j, 7, 9, var=j, dirn=90, ouv=30, coul=PIECES, taille=(8, 22), g=1.9)
    S.titre('Chann: ERZO !', (255, 170, 60))


@M.plan(1, sons=[(0, 'dbz/divers/tonal_court_01', .6), (8, 'dash', 1.)])
def g10_il_choisit(S):
    """Tango est à sa merci, à genoux. Erzo entend le cri, tourne la tête… et part de l'autre côté, vers Chann."""
    t = S.t
    if t < 9:
        decor(S, d=2 * t, z=2.1, flou=9, lum=.82)
        S.perso(*((E, '1_10') if t < 4 else (E, '26_17')), 1230, 585, 24, vers=-1 if t < 4 else 1)
        if t >= 4:
            S.ting(1325, 440, 40 + 40 * (t - 4), (255, 220, 150), .8)
        flou_perso(S, TN, 'a_genoux1', 400, 690, 25, 1, 6, .74)
    else:
        k = t - 9
        decor(S, d=140 * t, v=120)
        x = kf(k, (0, 640), (6, 1720, 'in2'))
        S.cone(x - 1700, 640, x - 60, 640, 40, 260, ORANGE, .8)
        S.fumee(x - 330, 900, 150, k * 2 + 2, 20, n=9, dirn=180)
        S.perso(E, boucle(ids(E, '3_19', '4_1'), k, 2), x, 640, 18, vers=1, flou=(46, 0))


@M.plan(2, sons=[(3, 'mega', 1.2), (3, 'crash', 1.3), (3, 'metal_gros', 1.), (8, 'verre_gros', .8)])
def g11_il_la_brise(S):
    """Il bondit : son poing traverse le cadran, qui part en quartiers."""
    t = S.t
    X, Y = 1030, 400
    if t < 2:
        return S.noir_trace(230, 1250, X, Y, var=130, etoile=t == 1, ep=380, coul=(255, 232, 196))
    if t == 2:
        return S.blanc()
    k = t - 3
    S.cam.z = kf(k, (0, 1.22), (5, 1., 'out'), (30, 1.05))
    S.cam.r = -5
    cielO(S, (0, 0), nuages=False)
    if k < 8:
        S.rayons(X, Y, 30, (255, 236, 190), .6 * (1 - k / 8), r0=330)
    S.eclat(X, Y, 640, k, 'feu', 4, 16, tenu=7)
    u = max(0., k - 3)                                           # 4 images : le cadran entier, éclaté autour du poing
    ec = 1 + .02 * k
    rg = alea('morceaux')
    e = 320.
    for j in range(5):
        a, v = rg.uniform(0, TAU), rg.uniform(18, 34)
        morceau(S, briques(j), X + math.cos(a) * (250 + v * u), Y + math.sin(a) * (210 + v * u) + 1.05 * u * u, rg.uniform(.35, .55), 40 * j + u * rg.uniform(-5, 5), .95)
    for j in range(5):
        a, v = rg.uniform(0, TAU), rg.uniform(14, 36)
        rouage(S, X + math.cos(a) * (150 + v * u), Y + math.sin(a) * (130 + v * u) + 1.1 * u * u, rg.uniform(46, 100), k * .15 + j)
    for j, m in enumerate(quartiers()):                          # chaque quartier part dans sa propre direction
        dx, dy = (m[2][0] - 700) / CAD, (m[2][1] - 700) / CAD
        v = 13 + 7 * (j % 3)
        r = e * ec + v * u / math.hypot(dx, dy)
        morceau(S, m, X + dx * r, Y + dy * r + 1.05 * u * u, e / CAD * (1 + .01 * u), (3.2, -4.1, 2.4, -2.8, 4.4, -3.4)[j] * u)
    S.debris(X, Y, k, 30, 48, ouv=180, coul=PIECES, taille=(12, 40))
    px, py = pointe(E, '8_3', 'haut', 1)
    xe, ye = X - px * 15, Y - (py + 5) * 15
    if k < 11:
        S.arc_trainee([(xe - 640 + 58 * i, ye + 860 - 78 * i) for i in range(12)], 220, ORANGE, .75 * clamp(1 - k / 10))
        S.perso(E, '8_3', xe, ye + 1.5 * k, 15, vers=1)
    else:                                                        # puis il retombe avec les morceaux
        q = k - 11
        S.perso(E, '8_4' if q < 3 else '6_15' if q % 6 < 3 else '6_16', xe + 5 * q, ye + 16 + 2.7 * q * q, 15, vers=1)
    impact_devant(S, k, X, Y, 230, A=56)


TAS = ((1640, 850, .46, 14), (300, 890, .62, 8), (1790, 940, .5, -30), (140, 870, .42, 150), (1560, 930, .28, 60))


def tas(S, k=99, lum=.92):
    """Ce qui est tombé de chaque côté de Chann, posé dans la cour (k = images depuis la chute du premier morceau)."""
    for j, (m, (x, y, r, a)) in enumerate(zip((quartiers()[1], briques(0), briques(3), quartiers()[4], briques(4)), TAS)):
        q = k - j
        S.ombre(x, y + 200 * r, 330 * r * clamp(1 + q / 5), .5)
        morceau(S, m, x, y - max(0, -q) * 190, r, a + (20 * min(0, q)), lum)


@M.plan(1, sons=[(2, 'sol', 1.), (3, 'crash', .5), (6, 'gravats', .9), (7, 'pierre', .8), (12, 'dash', .8)])
def g12_chann_sauve(S):
    """Les morceaux tombent de chaque côté de Chann, Erzo se pose près d'elle… et Tango surgit dans son dos."""
    t = S.t
    S.cam = Cam(1010, 700, kf(t, (0, 1.16), (S.n, 1.24, 'lin')))
    courB(S, 560)
    tas(S, t - 2)
    S.perso('chann', '9_10' if t < 10 else '0_14', CHX, 910, 8.5, vers=1, anc='p', ombre=912)
    for j, (x, *_) in enumerate(TAS):
        k = t - 2 - j
        if k >= 0:
            S.fumee(x, 920, 120, k + 1, 18, var=j, n=9)
            S.debris(x, 880, k, 7, 26, var=j, coul=PIECES)
            S.secoue(k, 26, 9)
    xe = 950
    if 4 <= t:
        if t < 7:
            S.perso(E, '6_17', xe, 910 - 190 * (7 - t), 9.5, vers=1, anc='p', flou=(0, 50))
        else:
            for j in (0, 1):
                S.fumee(xe - 110 + 220 * j, 915, 60, (t - 7) * 1.6, 15, n=8, var=7 + j, dirn=180 * (1 - j))
            S.perso(E, '6_19' if t < 11 else '26_17', xe, 912, 9.5, vers=1, anc='p', ombre=912)
    if t >= 12:                                                  # Tango, mains ouvertes, juste derrière lui
        x = kf(t, (12, 60), (15, 640, 'out'))
        S.cone(x - 900, 800, x, 800, 20, 170, VERT, .75)
        S.perso(TN, 'paume1', x, 912, 10, vers=1, anc='p', flou=(40, 0) if t < 14 else None)


@lru_cache(None)
def _devant_enserre():
    """Tango (pose enserre1) sans la manche du bras éloigné : on le repasse par-dessus Erzo, qui se retrouve donc ENTRE ses deux bras."""
    im = image(TN, 'enserre1').copy()
    im[10:15, 23:30] = 0
    return im


def enlace(S, x, y, e, dx=12.5, haut=1.5):
    """Tango tient Erzo par derrière : Erzo lui tourne le dos et regarde vers la droite ; le bras de Tango passe devant son ventre."""
    M_ = S.perso(TN, 'enserre1', x, y, e, vers=1)
    b = (corps(TN, 'enserre1')[1] - corps(TN, 'enserre1')[2]) - (corps(EN, 'enserre1')[1] - corps(EN, 'enserre1')[2])
    S.perso(EN, 'enserre1', x + dx * e, y + (b - haut) * e, e, vers=-1)      # dessiné tourné vers la droite sur sa planche
    S._pose(_devant_enserre(), M_)
    return x + 17 * e, y + 2 * e


def cour_proche(S, d=0., flou=5., zoom=1.55, x=930, y=770, chann='30_9'):
    """La même cour que g12, cadrée de près derrière eux : Chann et les morceaux du cadran sont toujours là."""
    c = S.cam
    S.cam = Cam(x + d, y, zoom + (c.z - 1) * .7, c.r)
    courB(S, 560)
    tas(S)
    if chann:
        S.perso('chann', chann, CHX, 890, 8.5, vers=1, anc='p', ombre=892)
    S.cam = c
    S.im = cv2.GaussianBlur(S.im, (0, 0), max(.6, flou * S.R))
    S.assombrit(.86)


def par_le_col(S, x, sol, e, i='flotte1', dx=0., dy=0., rot=0.):
    """Tango (debout en x) tient Erzo à bout de bras par le col, face à lui, pieds décollés, l'autre poing armé."""
    y = sol - semelles(TN, 'retient1', e)
    hx, hy = repere(TN, 'retient1', 'frappe', 1)
    S.ombre(x + (hx + 5) * e, sol, 11 * e, .3)
    S.ombre(x, sol, 14 * e, .38)
    S.perso(EN, i, x + (hx + 5 + dx) * e, y + (hy - 3 + dy) * e, e, vers=-1, rot=rot)
    S.perso(TN, 'retient1', x, y, e, vers=1)


@M.plan(1.5, sons=[(0, 'claque', 1.2), (0, 'dbz/divers/tonal_glisse_01', .4), (4, 'voix/film2/chronox_v2_6', 1.1), (17, 'claque', .7)])
def g13_par_derriere(S):
    """Deux bras se referment sur lui, par derrière, et le soulèvent… Puis Tango le retourne d'une main et le tient par le col."""
    t = S.t
    e = 19
    m = 14                                                       # il le lâche d'un bras et le fait pivoter
    S.cam.r = -4
    S.cam.z = kf(t, (0, 1.1), (4, 1., 'out'), (m - 3, 1.06), (m, .97, 's'), (m + 3, .97), (S.n, 1.04))
    S.cam.x = kf(t, (m - 3, 960), (m + 2, 985, 's'))
    S.cam.y = kf(t, (m - 3, 540), (m, 508, 's'), (m + 3, 508), (m + 6, 540, 's'))
    cour_proche(S, d=1.2 * t, chann='30_9' if t % 8 < 4 else '30_10')
    sol = 600 + semelles(TN, 'enserre1', e)
    if t < m:
        x = 760 + 3 * (t % 2)
        S.ombre(x, sol, 15 * e, .38)
        S.ombre(x + 12.5 * e, sol, 11 * e, .3)
        X, Y = enlace(S, x, 600, e, haut=1.5 + kf(t, (3, 0), (10, 3.5, 's')) + (t % 4 < 2) * .7)      # ses pieds quittent le sol
        if t < 5:
            S.lumiere(X, Y, 260 * (1 - t / 5), BLANC, 1., 'halo')
            S.secoue(t, 16, 6)
        S.eclairs(X, Y, 300, VERT, 3)
    elif t < m + 3:                                              # une main sur l'épaule : il pivote (de profil droit, il finit face à Tango)
        k = t - m
        x = 745
        y = sol - semelles(TN, 'saisit1', e)
        hx, hy = repere(TN, 'saisit1', 'frappe', 1)
        ex, ey = x + (hx + 6) * e, y + (hy - 5) * e           # la main est sur sa poitrine, pas sur son visage
        S.ombre(ex, sol, 11 * e, .3)
        S.ombre(x, sol, 14 * e, .38)
        S.perso(EN, 'flotte2', ex, ey, e, vers=1 if k < 1 else -1, sx=(.9, .72, .95)[k], rot=(5, 0, -4)[k])
        S.perso(TN, 'saisit1', x, y, e, vers=1)
    else:                                                        # il l'a retourné : par le col, le poing déjà armé
        k = t - m - 3
        par_le_col(S, 740 - kf(k, (0, 0), (6, 26, 's')), sol, e, 'flotte1' if k < 3 or k > 5 else 'flotte2', dy=kf(k, (0, 1.4), (2, 0, 'out')), rot=kf(k, (0, -7), (3, 0, 'out')))
        S.eclairs(1000, 600, 300, VERT, 3)
        S.secoue(k, 14, 5)
    S.titre('Tango: T\'aurais dû me finir.', TANGO_C)


@M.plan(1, sons=[(3, 'mega', 1.3), (3, 'mal', 1.), (11, 'dash', 1.)])
def g14_ventre(S):
    """Le poing armé part… et le coup dans le ventre les emporte tous les deux vers le haut."""
    t = S.t
    e = 20
    S.cam.r = kf(t, (0, -4), (3, 4, 'in2'))                      # la caméra bascule avec le coup
    if t < 3:                                                    # il recule l'épaule, puis il y va
        S.cam.z = kf(t, (0, 1.), (2, 1.08))
        cour_proche(S, d=30, chann='30_9')
        par_le_col(S, (676, 640, 690)[t], 605 + semelles(T, '7_2', e), e)
        return
    k = t - 3
    mont = 0. if k < 7 else 13. * (k - 6) ** 2                   # le coup le soulève : ils quittent le sol ensemble
    S.cam.z = kf(k, (0, 1.08), (4, 1., 'out'))
    cour_proche(S, d=30, y=770 - .35 * mont, chann='30_10')
    xa, ya = 640 + 3 * min(k, 6), 605 - mont
    iV = 'ventre1'                                               # (sur ventre2, sa main dépasserait dans le dos de Tango)
    xv, yv, X, Y = contact(T, '7_2', xa, ya, e, 1, EN, iV, -1, prof=6)
    impact_fort(S, k, X, Y, 'vert', r=560, var=0, tenu=6)
    if mont:
        S.cone(xa + 160, 1300, xa + 160, ya + 120, 60, 330, VERT, .6)
    g = kf(k, (0, 1.12), (3, 1., 'out'))
    solT = 605 + semelles(T, '7_2', e)                           # leurs ombres restent au sol quand ils montent
    for x, w in ((xa, 15), (xv, 13)):
        h = clamp(1 - mont / 700.)
        S.ombre(x, solT, w * e * (.6 + .4 * h), .38 * h)
    S.perso(EN, iV, xv + 6 * (-1) ** k * clamp(1 - k / 6), yv, e, vers=-1, sx=2 - g, sy=g)
    S.perso(T, '7_2', xa, ya, e, vers=1)
    impact_devant(S, k, X, Y, 270, 0, (200, 255, 170), A=50)


def porte(S, iA, x, y, e, tr=0.):
    """Tango (iA, bras levé) tient Erzo couché sur sa main ; la tête d'Erzo est à DROITE, ses pieds à gauche."""
    xv, yv, X, Y = contact(TN, iA, x, y, e, 1, EN, 'souleve3', 1, prof=1)
    S.perso(EN, 'souleve3', xv + tr, yv, e, vers=1)
    S.perso(TN, iA, x, y, e, vers=1)
    return xv, yv


@M.plan(1.5, sons=[(0, 'dbz/charge/charge_montee_02', .7), (16, 'cri', .9), (18, 'souffle', 1.3)])
def g15_souleve(S):
    """Il l'emporte au-dessus des nuages, à bout de bras… et le jette."""
    t = S.t
    S.cam.r = kf(t, (0, 4), (S.n, -8))
    S.cam.z = kf(t, (0, 1.), (S.n, 1.06, 'in2'))
    cielO(S, (0, -60), ny=700)
    S.lumiere(960, 300, 800, (255, 220, 150), .7, 'halo')
    m = 18
    e = 13.5
    y = 700 + kf(t, (0, 520), (6, 0, 'out')) - 1.5 * t               # ils percent les nuages par le bas
    S.cone(900, 1700, 900, y + 120, 30, 200, VERT, .5 if t < m else .5 * clamp(1 - (t - m) / 4))
    S.aura(915, y, 270, 360, 'vert', .7, q=9)
    # le trajet d'Erzo pendant le jet : au bout de la main levée, par-dessus la tête de Tango, devant sa main ouverte, puis vers le bas
    arc = {14: (880, y - 330), 15: (1010, y - 300), 16: (1130, y - 190), 17: (1215, y - 40)}

    def jet(q):
        return arc[q] if q < m else (1290 + 42 * (q - m), y + 75 + 78 * (q - m) + 5 * (q - m) ** 2)
    if t < 9:
        porte(S, 'saisit2', 890, y, e, tr=2 * (t % 2))
    elif t < 14:                                                 # il prend son élan en arrière
        porte(S, 'lance1', 890 - 9 * (t - 8), y - 6 + 2 * (t - 9), e)
    else:
        for q in range(max(14, t - 4), t):                       # la traînée suit l'arc du lancer
            S.cone(*jet(q), *jet(q + 1), 60 + 24 * (q - t + 4), 60 + 24 * (q - t + 5), ORANGE, .22 + .1 * (q - t + 4))
        x, yy = jet(t)
        if t < 16:                                               # la main passe au-dessus de la tête, Erzo couché dessus
            S.perso(EN, 'souleve3', x, yy, e, vers=1, rot=(0, 16)[t - 14])
            S.perso(TN, 'uppercut2', 845 + 12 * (t - 14), y - 10, e, vers=1)
        else:                                                    # la main s'ouvre : il part, la tête toujours à droite
            S.perso(EN, 'projete1' if t % 4 < 2 else 'projete2', x, yy, e, vers=-1, rot=kf(t, (16, -14), (19, 0)))
            S.perso(TN, 'lance2', 872 + 4 * min(t - 16, 2), y + 6, e, vers=1)
    if t > 4:
        S.eclairs(930, y - 60, 430, VERT, 4)


def colle_pieds(S, x, y, e, i='ecrase_pieds1'):
    """Les deux semelles de Tango posées en (x, y)."""
    if i == 'ecrase_pieds1':
        fx, fy = repere(TN, i, 'frappe', 1)
        S.perso(TN, i, x - fx * e, y - fy * e, e, vers=1)
    else:                                                        # jambes pliées, il va repousser
        S.perso(TG, i, x - 2 * e, y, e, vers=1, anc='p')


@M.plan(3.93, sons=[(0, 'dash', 1.2), (12, 'gros', 1.1), (13, 'mal', .7), (20, 'dbz/charge/charge_montee_04', .8), (34, 'dash', 1.), (34, 'gros', .9), (44, 'cri', .8)])
def g16_chute_finale(S):
    """La même chute que tout à l'heure, à l'envers des rôles : Erzo dessous, Tango dessus. L'école puis la cour montent vers eux."""
    t = S.t
    h1, h2 = 12, 34                                              # les pieds s'écrasent sur son ventre ; puis le poing sur la poitrine
    a1 = 24                                                      # il s'est accroupi sur lui et lève le poing
    e = 12
    S.cam.z = kf(t, (0, 1.), (h2, 1.), (h2 + 3, 1.10, 'out'), (S.n - 1, 1.20, 'lin'))
    S.cam.y = kf(t, (h2, 540), (h2 + 3, 580, 'out'), (S.n - 1, 610, 'lin'))
    S.cam.r = kf(t, (0, -9), (30, -4), (S.n, 0))
    ciel_seul(S, (0, 140), x0=1200)
    hor = kf(t, (36, 2150), (S.n - 1, 690, 'lin'))
    if t >= 36:
        S.fond('ville', 200, base=min(hor + 26, 1500), p=1., ech=1.)
        im = _ecole_brisee_premul()
        S._pose(im, S.m() @ _T(1010, hor + 22) @ _S(.72, .72) @ _T(-im.shape[1] / 2, -im.shape[0]), interp=cv2.INTER_LINEAR, premult=True)
        S.fond('arbres', 700, base=hor + 40, ech=.8, p=1.)
        if hor < 1300:
            S.sol(hor, 0, 0, haut=900., brume=((206, 222, 236), .75), lum=.80)
    S.ton(**CIEL_OR)
    S.lignes(30, 90, 320, .55, coul=(255, 236, 200))
    ye = kf(t, (0, 850), (h1, 830), (h1 + 3, 880, 'out'), (26, 760), (h2, 740), (h2 + 3, 830, 'out'), (S.n - 1, 800, 'lin')) + 8 * math.sin(t * .7)
    xe = 1010
    i = 'projete1' if t % 8 < 4 else 'projete2'
    tx, ty = repere(EN, i, 'touche', -1)
    X, Y = xe + tx * e, ye + ty * e
    S.cone(X + 20, Y - 1500, X + 20, Y - 60, 30, 320, VERT, .6)
    if t >= S.n - 12:                                            # le sol arrive
        S.ombre(xe, 960, kf(t, (S.n - 12, 60), (S.n - 1, 330)), .6)
    ax, ay = repere(EN, 'projete1', 'touche', -1)
    fx, fy = repere(TN, 'cogne_bas2', 'frappe', 1)
    px, py = X + (fx - 5 - ax) * e, Y + (fy - 16 - ay) * e       # là où le poing s'enfonce
    k2 = t - h2
    if 0 <= k2 < 12:                                             # l'éclat est DERRIÈRE eux : le coup reste lisible
        S.eclat(px, py, 520, k2, 'vert', h2, 13, tenu=4)
        S.onde(px, py, 120 + 95 * k2, .9 * (1 - k2 / 12))
    S.perso(EN, i, xe, ye, e, vers=-1)
    def dessus(im, dx, dy=0.):
        """Tango accroupi sur Erzo : (dx, dy) = son centre en px de planche depuis celui d'Erzo ; il ne bouge pas quand Erzo change d'image."""
        x, y = X + (dx - ax) * e, Y + (dy - ay) * e
        S.perso(TN, im, x, y, e, vers=1)
        return x, y

    if t < h1:
        S.perso(TG, '5_11', X, Y - kf(t, (0, 560), (h1, 300, 'in2')), e, vers=1)
    elif t < a1:
        colle_pieds(S, X, Y - 2 * e, e, '10_2' if t >= a1 - 4 else 'ecrase_pieds1')
    elif t < h2:                                                 # une main sur lui, l'autre poing monte et se charge
        b = kf(t, (a1, 1.6), (a1 + 3, 0, 'out'), (h2 - 3, -.6), (h2, -1.2))
        x, y = dessus('cogne_bas1', -13, -20 + b)
        fx, fy = pointe(TN, 'cogne_bas1', 'haut', 1)
        q = clamp((t - a1) / (h2 - a1))
        S.lumiere(x + fx * e, y + (fy + 3) * e, 60 + 130 * q, (150, 255, 130), .35 + .5 * q, 'halo')
        S.ting(x + fx * e, y + (fy + 3) * e, 60 + 90 * q, VERT, .8 * q)
    else:                                                        # abattu : le poing reste enfoncé jusqu'au sol
        dessus('cogne_bas2', -5, -16 + kf(t, (h2, 1.4), (h2 + 3, 0, 'out')) + .35 * (t % 4 < 2))
    k = t - h1
    if 0 <= k < 12:
        S.eclat(X, Y, 330, k, 'vert', h1, 11, tenu=2)
        impact_devant(S, k, X, Y, 200, h1, (200, 255, 170), A=36)
    if 0 <= k2 < 12:
        impact_devant(S, k2, px, py, 200, h2, (200, 255, 170), A=54)
    elif k2 > 0 and t % 2:                                       # il appuie encore
        S.etincelles(px, py, 1 + k2 % 6, 10, 46, (200, 255, 170), k2 // 6, dirn=-90, ouv=80)
    S.eclairs(xe, 560, 520, VERT, 4)
    if t > h2 + 4:
        S.secoue(1 + t % 2, 4 + 10 * (t - h2) / (S.n - h2), 6)


# =================================================================== H : la musique s'arrête net
XC, YC = 960, 820                                                # le cratère


def cour_defoncee(S, g=1., k=99):
    """La cour après l'impact : exactement la même dans h1 et h2 (mêmes fissures, mêmes pierres)."""
    nom, S.g = S.g, 'h1_beton'
    courB(S, 520)
    S.ton((.74, .74, .80), (12, 10, 14), .9)
    S.fissures(XC, YC + 20, 1150, 20, 22, 16, plat=.27, g=g)
    S.objet('cratere', XC, YC + 30, .95, 'c', sy=.34)
    S.g = nom


def pierres(S, k=99):
    """Les pavés arrachés retombent, chacun à sa place, et n'en bougent plus."""
    rg = alea('h1_beton', 'pierres')
    z = S._ech()
    L = []
    for i in range(46):
        a, v = math.radians(-90 + rg.uniform(-70, 70)), 52 * rg.uniform(.4, 1.)
        vx, vy, g = math.cos(a) * v * 1.25, math.sin(a) * v, 1.25
        sol = rg.uniform(935, 1035) if i % 3 else rg.uniform(700, 760)
        fin = (-vy + math.sqrt(vy * vy + 2 * g * (sol - YC))) / g if sol > YC else (-vy + math.sqrt(max(0., vy * vy - 2 * g * (YC - sol)))) / g
        s, ro, w = rg.uniform(12, 58) * (1. if i % 3 else .5), rg.uniform(0, 6), rg.uniform(-.35, .35)
        n = int(rg.integers(4, 7))
        f = [rg.uniform(.6, 1.) for _ in range(n)]
        if not 1370 < XC + vx * fin < 1610:                      # aucune ne retombe sur Chann
            L.append((sol, vx, vy, g, fin, s, ro, w, f, i))
    for sol, vx, vy, g, fin, s, ro, w, f, i in sorted(L):
        t = min(k, fin)
        X, Y = S.ecran(XC + vx * t, YC + vy * t + .5 * g * t * t)
        r = ro + w * t
        q = np.round([(X + math.cos(r + j * TAU / len(f)) * s * z * f[j], Y + math.sin(r + j * TAU / len(f)) * s * z * f[j]) for j in range(len(f))]).astype(np.int32)
        cv2.fillPoly(S.im, [q], bgr(((150, 140, 134), (112, 104, 102), (186, 176, 166))[i % 3]))
        cv2.polylines(S.im, [q], True, (20, 16, 18), max(1, int(3 * z)))


XT, YT = XC - 410, YC + 50                                       # où Tango se tient : assez loin pour ne pas toucher Erzo
CH = (1500, YC + 74)                                             # Chann, à droite du cratère, contre les morceaux du cadran
TAS_H = ((1690, 838, .46, 14), (150, 700, .34, 8), (1800, 950, .5, -30), (70, 985, .42, 150), (1610, 965, .26, 60))


def alentours(S, devant):
    """Les morceaux de l'horloge tombés dans g12, soufflés vers les bords : ceux du fond d'abord, ceux de devant après les persos."""
    L = tuple(zip((quartiers()[1], briques(0), briques(3), quartiers()[4], briques(4)), TAS_H))
    for m, (x, y, r, a) in L:
        if (y > YC + 60) == devant:
            S.ombre(x, y + 200 * r, 330 * r, .5)
            morceau(S, m, x, y, r, a, .80)


def chann_a_terre(S, i, x=CH[0], e=7.2):
    S.perso('chann', i, x, CH[1], e, vers=1, anc='p', ombre=CH[1] + 2, lum=.95)


@lru_cache(None)
def encre(cle, iid, clair):
    """Le dessin en deux tons. clair : corps blanc cerné de noir ; sinon corps noir, gants, yeux et dents blancs, cerné de blanc."""
    im = cv2.copyMakeBorder(image(cle, iid), 1, 1, 1, 1, cv2.BORDER_CONSTANT)
    q = im[..., :3].astype(int)
    blanc = q.max(2) > 125 if clair else q.min(2) > 150
    o = np.zeros_like(im)
    o[..., :3] = blanc[..., None] * 255
    o[..., 3] = im[..., 3]
    c = (cv2.dilate(im[..., 3], np.ones((3, 3), np.uint8)) > 0) & (im[..., 3] == 0)
    o[c] = (0, 0, 0, 255) if clair else 255
    return o


def impact_noir(S, k):
    """Noir et blanc de l'écrasement : Tango, noir, enfonce son poing dans Erzo, blanc, sur la dalle qui craque."""
    S.silhouettes([], x=960, larg=(430 + 130 * k, 640 + 230 * k), sol=900)
    fond = S.remplace
    e = 12.5

    def f():
        fond()
        c = S.cam
        S.cam = Cam()
        xe, ye = 1010, 905 - semelles(EN, 'ecrase1', e)
        for (cl, i), x, y, v, clair in (((EN, 'ecrase1'), xe, ye, -1, True), ((TN, 'cogne_bas2'), xe + 2 * e, ye - 19 * e, 1, False)):
            cx, _, cy = corps(cl, i)
            S._pose(encre(cl, i, clair), S.m() @ _T(x, y) @ _S(e * (1 if v == SENS.get(cl, 1) else -1), e) @ _T(-cx - 1, -cy - 1))
        S.cam = c
    S.remplace = f


@M.plan(6.2, sons=[(0, 'explose', 1.6), (0, 'mega', 1.3), (4, 'grondement', .8), (11, 'gravats', 1.), (35, 'cailloux', .8), (65, 'cailloux', .5), (30, 'ambiance/vent/vent_parc_01', .7)])
def h1_beton(S):
    """Écrasé. Plus de musique : la poussière, les cailloux qui retombent. Tango se redresse ; Chann, jetée à terre par le souffle, regarde."""
    t = S.t
    if t < 1:
        return S.blanc()
    if t < 4:
        return impact_noir(S, t - 1)
    k = t - 4
    S.cam.z = kf(k, (0, 1.3), (12, 1., 'out'), (26, 1.), (95, 1.18, 's'))     # la poussière tombée, on s'approche d'eux trois
    S.cam.y = kf(k, (26, 540), (95, 622, 's'))
    S.cam.x = kf(k, (26, 960), (95, 985, 's'))
    cour_defoncee(S, clamp(k / 5))
    alentours(S, False)
    if k > 8:
        c = k - 24                                               # assise, oreilles dressées ; puis elles retombent, elle se met à quatre pattes
        chann_a_terre(S, ('18_5', '18_6', '18_7', '18_6')[k // 3 % 4] if c < 26 else '18_4' if c < 29 else ('20_7' if 38 <= c < 42 else '20_8') if c < 50 else '18_11' if c < 53 else '9_10' if (c // 9) % 2 else '9_11',
                      CH[0] + kf(k, (8, -40), (16, 0, 'out')))
        S.perso(EN, 'sur_dos1', XC + 20, YC + 66, 8, vers=-1, anc='p', lum=.9)     # tombé sur le dos, il y reste ; la tête à droite
        if k > 12:                                               # Tango a sauté de côté ; il se redresse, s'essuie la bouche, croise les bras
            S.perso(*((TG, '10_2') if k < 30 else (TG, '10_1') if k < 34 else (TG, '8_0') if k < 48 else (TN, 'essuie1') if k < 66 else (TG, '10_0')),
                    XT, YT, 8, vers=1, anc='p', ombre=YT + 2)
    alentours(S, True)
    r = kf(k, (0, 200), (14, 900, 'out'), (60, 1100))
    al = kf(k, (0, 1.), (4, .85), (11, 0.))
    for j in range(9):
        a = math.radians(-180 + 22.5 * j)
        S.fumee(XC + math.cos(a) * r * .85, YC + math.sin(a) * r * .28, 230 + 2 * k, k * .9 + j % 3, 27, var=j, n=15, coul='gris' if j % 2 else 'creme')
    S.lumiere(XC, YC, r, BLANC, al, 'boule', sy=.7)
    S.onde(XC, YC, r * 1.3, .8 * al)
    pierres(S, k)
    S.secoue(k, 90, 34)


@M.plan(6.4, sons=[(4, 'voix/combat_hommes/effort_tension_homme_03', .5), (28, 'combat/pas/reception_lourde_01', .4), (0, 'ambiance/vent/vent_parc_01', .8)])
def h2_silence(S):
    """Gros plan dans le cratère : Erzo essaie de se relever, retombe. Tango s'en va ; Chann rampe vers Erzo. Noir."""
    t = S.t
    m = 44
    if t < m:
        z = kf(t, (0, 2.5), (m, 2.7, 'lin'))
        S.cam = Cam(XC + 20, YC - 40, z)
        cour_defoncee(S)
        S.im = cv2.GaussianBlur(S.im, (0, 0), max(.6, 2.2 * S.R))
        S.ombre(XC + 10, YC + 64, 210, .55)
        S.perso(EN, 'sur_dos2' if 8 < t < 28 else 'sur_dos1', XC + 20, YC + 66, 8.6, vers=-1, anc='p', lum=.95)       # il essaie de se relever… et retombe
        S.secoue(t - 28, 7, 6)
    else:
        k = t - m
        S.cam = Cam(960, 612, 1.15)
        cour_defoncee(S)
        alentours(S, False)
        S.perso(EN, 'sur_dos1', XC + 20, YC + 66, 8, vers=-1, anc='p', lum=.9)
        S.perso(TG, boucle(ids('tango', '4_0', '4_7'), t, 3.8), XT - 7.4 * k, YT, 8, vers=-1, anc='p', ombre=YT + 2)
        d = 12                                                   # dès qu'il a le dos tourné, elle rampe vers Erzo : une main devant, puis elle se tire
        n, q = divmod(max(0, k - d), 14)
        i = ('9_10' if k < 6 else '9_11') if k < d else '9_23' if q < 7 else '9_24'
        chann_a_terre(S, i, CH[0] - 62 * (n + _e(clamp((q - 5) / 8), 's')) if k >= d else CH[0])
        pierres(S, 999)
        alentours(S, True)
        S.assombrit(clamp((S.n - 2 - t) / 26))
