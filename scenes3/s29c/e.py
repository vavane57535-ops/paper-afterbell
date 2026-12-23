"""Acte E (raclée aérienne, puis le mur, la riposte et l'horloge) — temps 109 à 144."""
from contextlib import contextmanager
from functools import lru_cache

from .base import *
from .base import _e, compo
from .ab import COURSE_E
from .d import BOULE_T, COURSE_T, POING_T, aura_t, cielN, courseN, eclair_rouge, nuit


# =================================================================== outils de l'acte E
@contextmanager
def glisse(S, dx=0., dy=0.):
    """Repère décalé de (dx, dy) : un effet qui voyage garde la même forme d'une image à l'autre."""
    c = S.cam
    S.cam = Cam(c.x - dx, c.y - dy, c.z, c.r)
    yield
    S.cam = c


def vise(c, i, col, lig, x, y, e, vers):
    """Centre à donner à `perso` pour que le pixel (col, lig) du dessin tombe en (x, y) : gros plans de visage."""
    cx, _, cy = corps(c, i)
    return x - (col + 1.5 - cx) * e * (1 if vers == compo.SENS.get(c, 1) else -1), y - (lig + 1.5 - cy) * e


def _nuit_im(im):
    """La nuit de l'acte E appliquée à un objet de décor (plus clair et plus chaud que le fond : il est au premier plan)."""
    f = im[..., :3].astype(np.float32) * np.array([.62, .60, .68], np.float32) + np.array([18, 8, 4], np.float32)
    return np.dstack([np.clip(f, 0, 255), im[..., 3]]).astype(np.uint8)


def _cerne(im, ep=5):
    """Contour sombre autour de la forme, puis couleurs prémultipliées."""
    a = cv2.copyMakeBorder((im[..., 3] > 127).astype(np.uint8) * 255, ep + 1, ep + 1, ep + 1, ep + 1, cv2.BORDER_CONSTANT)
    im = cv2.copyMakeBorder(im, ep + 1, ep + 1, ep + 1, ep + 1, cv2.BORDER_CONSTANT)
    g = cv2.dilate(a, np.ones((2 * ep + 1,) * 2, np.uint8))
    out = np.where(a[..., None] > 0, im[..., :3], np.array([26, 18, 16], np.uint8))
    return np.dstack([out * (g[..., None] > 0), g]).astype(np.uint8)


@lru_cache(None)
def morceaux(genre, coupe):
    """Une vraie cheminée de brique (matière de la planche « mur »), cassée en deux à `coupe` px du haut : (entière, haut, bas).
    genre 0 = simple, 1 = double, 2 = pignon de maison avec sa fenêtre."""
    mur = compo._dec('mur')[..., :3]
    if genre == 2:
        c = cv2.resize(mur[:, 0:1084], None, fx=.56, fy=.56, interpolation=cv2.INTER_AREA)
        im = np.dstack([c, np.full(c.shape[:2], 255, np.uint8)])
        cap = cv2.resize(mur[0:80, 0:1160], (im.shape[1] + 44, 58), interpolation=cv2.INTER_AREA)
        H, W = im.shape[0] + 58, cap.shape[1]
        g = np.zeros((H, W, 4), np.uint8)
        g[58:, 22:22 + im.shape[1]] = im
        g[:58, :, :3], g[:58, :, 3] = cap, 255
    else:
        b = mur[100:900, 1092:1292]
        b = np.concatenate([b, b[:, ::-1]], 1) if genre else b
        w, n = b.shape[1], 3 if genre else 2
        o = np.linspace(.72, 1.12, w)[None, :, None]                 # lumière venue de la droite
        b = np.clip(b * o, 0, 255).astype(np.uint8)
        H, W = 92 + 54 + len(b), w + 56
        g = np.zeros((H, W, 4), np.uint8)
        g[146:, 28:28 + w, :3], g[146:, 28:28 + w, 3] = b, 255
        g[92:146, :, :3] = np.array([196, 218, 232], np.uint8)
        g[128:146, :, :3] = np.array([150, 174, 196], np.uint8)
        g[92:146, :, 3] = 255
        for j in range(n):                                           # les pots de terre cuite
            x0 = 28 + int(w * (j + .5) / n) - 30
            u = np.linspace(.7, 1.15, 60)[None, :, None]
            g[0:92, x0:x0 + 60, :3] = np.clip(np.array([92, 132, 214]) * u, 0, 255)
            g[0:20, x0 - 6:x0 + 66, :3] = np.array([110, 152, 232], np.uint8)
            g[20:92, x0:x0 + 60, 3] = 255
            g[0:20, x0 - 6:x0 + 66, 3] = 255
    g = _nuit_im(g)
    rg = alea('cheminee', genre)
    xs = np.linspace(0, g.shape[1], 9)
    ys = coupe + np.array([(-1) ** i * rg.uniform(14, 46) for i in range(9)])
    lim = np.interp(np.arange(g.shape[1]), xs, ys)[None, :]
    yy = np.arange(g.shape[0])[:, None]
    ht, bs = g.copy(), g.copy()
    ht[..., 3] = np.where(yy < lim - 6, g[..., 3], 0)
    bs[..., 3] = np.where(yy > lim + 6, g[..., 3], 0)
    return _cerne(g), _cerne(ht[:int(coupe + 60)]), _cerne(bs)


def ecr(S, P):
    return np.round([S.ecran(*q) for q in P]).astype(np.int32)


def rend_le_ciel(S, ciel, P):
    """Remet dans le polygone P l'image d'avant le mur : ni fissure ni trou ne déborde sur le ciel."""
    m = np.zeros((S.H, S.W), np.uint8)
    cv2.fillPoly(m, [ecr(S, P)], 255)
    S.im[m > 0] = ciel[m > 0]


def gauche(x):
    """Tout ce qui est à gauche de l'arête x."""
    return [(-2600, -2000), (x, -2000), (x, 3200), (-2600, 3200)]


def pose_im(S, im, x, y, rot=0., flou=None):
    """Pose une image de décor fabriquée ici, (x, y) = milieu du haut."""
    h, w = im.shape[:2]
    S._pose(im, S.m() @ compo._T(x, y + h / 2) @ compo._R(rot) @ compo._T(-w / 2, -h / 2), interp=cv2.INTER_LINEAR, premult=True, flou=flou)


def aiguille(S, nom, piv, x, y, s, rot, teinte=((16, 60, 60), .18, .9)):
    im = plaque(nom, 1., 0, teinte, False)
    S._pose(im, S.m() @ compo._T(x, y) @ compo._R(rot) @ compo._S(s, s) @ compo._T(-piv[0], -piv[1]), interp=cv2.INTER_LINEAR, premult=True)


HAUT_CIEL = (18, 114, 193)
XH, YH, SH = 470, 350, .25                       # le cadran de l'école dans la vue de la ville (centre, échelle)


def ville_horloge(S, hh, mm):
    """La ville de nuit et la tour de l'horloge de l'école (la même que dans toute la scène). e15 et e16 filment CE décor :
    seule la caméra change. hh, mm = angles des aiguilles."""
    E_ = SH * 4.55                                # le cadran peint de l'école et la grande horloge se superposent
    S.fond('ciel', 700, -560, p=.12)
    S.fond('ville', 300, base=880, ech=1.3, p=.3)
    S.objet('ecole_sans_aiguilles', XH, YH + (1500 - 278) * E_, E_)
    if S.cam.z > 2.4:                             # de près, une vraie brique nette derrière le cadran
        im = plaque('mur', 1.55 * SH, 0, None, False)
        k = 1.55 * SH
        im = im[int(100 * k):int(1010 * k), int(1092 * k):int(1290 * k)]
        w, h = im.shape[1], im.shape[0]
        g = clamp((S.cam.z - 2.4) / .8)
        base = S.im.copy() if g < 1 else None
        for i in range(-2, 2):
            A = S.m() @ compo._T(XH + i * w, YH - 150 * E_ + 0) @ compo._T(0, 0)
            cv2.warpAffine(im, A[:2], (S.W, S.H), dst=S.im, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
        if base is not None:
            S.im = cv2.addWeighted(base, 1 - g, S.im, g, 0)
    S.fond('toits', 200, base=1150, ech=.8, p=1.)
    nuit(S)
    S.objet('horloge', XH, YH, SH, 'c', teinte=((16, 60, 60), .18, .9))
    aiguille(S, 'aiguille_h', (90, 360), XH, YH, SH, hh)
    aiguille(S, 'aiguille_m', (80, 520), XH, YH, SH, mm)


def ciel_v(S, dx=0., dy=0., x0=0., y0=-190., nuages=((0, 700),), ville=None, toits=None, flou=20, lignes=0):
    """Plein ciel de nuit où la caméra a descendu de dy (et avancé de dx) depuis le début du plan : tout MONTE quand dy grandit, le proche
    plus vite que le loin. nuages = (décalage x, y de départ) ; ville, toits = (y du bas au départ, part de dy, décalage x), ou None."""
    c, f = S.cam, flou if isinstance(flou, tuple) or not flou else (1, flou)
    S.fond('ciel', x0 + .12 * dx, min(-150, max(-690, y0 - .12 * dy)), 1.2, p=.2)
    S.ton((.86, .90, .98))
    if ville:
        S.fond('ville', ville[2] + .15 * dx, base=ville[0] - ville[1] * dy, ech=1.2, p=.3, flou=3)
    for ox, y in nuages:
        if -960 < y - .8 * dy < 1200:
            S.fond('nuages_pres', ox + .8 * dx, y - .8 * dy, 1., p=.8, flou=f)
    if toits and toits[0] - toits[1] * dy < 1800:
        S.fond('toits', toits[2] + .8 * dx, base=toits[0] - toits[1] * dy, ech=.8, p=.8, flou=f)
    nuit(S)
    if lignes:                                                    # l'air file vers le haut
        S.lignes(lignes, 90 + c.r, 300, .34, lon=(140, 460), ep=(1.5, 4), coul=(205, 228, 255))


# =================================================================== E : 112-144, en l'air
@M.plan(2, sons=[(4, 'mega', 1.2), (4, 'mal', .8), (17, 'dash', 1.1), (27, 'dash', .8)])
def e1_decolle(S):
    """Il le lance en l'air… et le cueille au vol : uppercut. Erzo part droit vers le ciel, Tango saute derrière lui."""
    t = S.t
    e, xa, ya = 18, 800, 700
    if t < 4:
        S.cam.r = 7
        xv, yv, _, _ = contact(TN, 'uppercut2', xa, ya, e, 1, EN, 'tete_arriere1', -1)
        cadre(S, (TN, 'uppercut2', xa, ya, e, 1), (EN, 'tete_arriere1', xv, yv, e, -1))
        decor(S)
        y = yv + kf(t, (0, 210), (1, 110), (3, -20, 'out'))       # il part de la main de Tango, lancé vers le haut
        S.perso(EN, 'flotte1', xv - 50 + 20 * t, y, e, vers=-1, rot=2 * t, flou=(0, 26))
        sol = pieds_y(TN, 'uppercut2', ya, e)
        if t < 1:
            S.perso(TN, 'saisit1', xa - 60, pieds(TN, 'saisit1', sol, e), e, vers=1)
        else:                                                     # …et il se ramasse aussitôt dessous
            S.perso(TN, 'uppercut1', xa - 40 + 10 * t, pieds(TN, 'uppercut1', sol, e), e, vers=1)
        return
    k = t - 4
    if k < 13:
        S.cam.r = 7
        frappe(S, k, TN, 'uppercut2', EN, 'tete_arriere1', xa, ya - 3 * k, e, 1, True, 'vert', roul=0, tenu=8, r=520, etin=(200, 255, 170), A_=40, R=240,
               dy=-9., dv=1., ejec=0., z=((0, 1.22), (4, 1., 'out'), (14, 1.05)))
        return
    k -= 13
    cour(S, 760)
    nuit(S)
    y = kf(k, (0, 440), (7, -500, 'in2'))
    S.cone(1000, 960, 1000, y, 30, 200, VERT, .8 * clamp(1.6 - k / 9))
    S.perso(EN, 'tete_arriere2', 1000, y, 8, vers=-1, etire=(90, 1.2))
    S.anneau_sol(960, 950, 160 + 60 * k, .8 * clamp(1 - k / 14))
    S.fumee(960, 940, 170, k, 20, n=14, plat=.5)
    if k < 8:
        S.perso(TN, 'uppercut2', 860, 960, 8, vers=1, anc='p')
    elif k < 10:                                                  # il se ramasse et bondit à sa poursuite
        S.perso(TN, 'uppercut1', 860, 964, 8, vers=1, anc='p')
    else:
        q = k - 9
        yt = 860 - 34 * q * q
        S.cone(870, 960, 900 + 12 * q, yt, 20, 130, VERT, .95)
        S.perso(T, BOULE_T[t % 4], 900 + 12 * q, yt, 7, vers=1, lueur=(VERT, 20, .8))


def pieds_y(cle, iid, y, e):
    """y du sol sous un perso posé par son centre."""
    _, by, cy = corps(cle, iid)
    return y + (by - cy) * e


@M.plan(4, sons=[(0, 'dash', .8), (8, 'gros', 1.), (16, 'dash', .6), (20, 'gros', 1.), (32, 'gros', 1.1), (40, 'dash', .6), (44, 'gros', 1.1), (56, 'mega', 1.), (21, 'aie', .6), (45, 'aie', .6)])
def e2_billard_du_ciel(S):
    """Plan large : Erzo est la boule, Tango un trait vert qui le renvoie d'un nuage à l'autre."""
    t = S.t
    S.cam.r = kf(t, (0, -5), (S.n, 6))
    S.cam.z = kf(t, (0, 1.15), (S.n, 1.))
    cielN(S, (26, 0), ny=620)
    H = [(300, 1200), (520, 330), (1480, 700), (1050, 230), (420, 760), (1500, 260), (1900, 900)]
    T0 = (0, 8, 20, 32, 44, 56, 68)

    def pos(q):
        for i in range(6):
            if q < T0[i + 1]:
                u = _e(clamp((q - T0[i]) / (T0[i + 1] - T0[i])), 'out') if i else clamp((q - T0[i]) / 8)
                return H[i][0] + (H[i + 1][0] - H[i][0]) * u, H[i][1] + (H[i + 1][1] - H[i][1]) * u
        return H[6]
    n = max(i for i in range(7) if T0[i] <= t)
    for i in range(1, n + 1):                                 # les trajectoires restent dessinées
        S.cone(*H[i - 1], *H[i], 6, 26, VERT if i % 2 else (150, 255, 160), .55 * clamp(1 - (t - T0[i]) / 40), .3)
    k = t - T0[n]
    x, y = pos(t)
    S.arc_trainee([pos(t - j) for j in range(9, -1, -1)], 80, ORANGE, .7)
    if 1 <= n <= 5:
        X, Y = H[n]
        S.eclat(X, Y, 230, k, 'vert', n, 11, tenu=2)
        if k < 11:
            S.onde(X, Y, 60 + 60 * k, .7 * (1 - k / 11), (210, 255, 210))
        a = math.atan2(H[n + 1][1] - Y, H[n + 1][0] - X)
        if k < 6:
            S.perso(*pz(T, ('8_6', 'tangon:genou1', '7_7', 'tangon:talon2', 'tangon:pied_vol1')[n - 1]), X - math.cos(a) * 130, Y - math.sin(a) * 60 - 20, 6.5, vers=1 if math.cos(a) > 0 else -1)
        S.secoue(k, 20, 7)
    if k >= 6 and n < 6:                                      # Tango file vers le point suivant en trait de lumière
        a, b = H[n], H[min(n + 1, 6)]
        u = clamp((k - 5) / 6)
        q = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - 260 * math.sin(u * math.pi))
        S.cone(*a, *q, 10, 60, VERT, .95)
        S.perso(T, BOULE_T[t % 4], *q, 4.5, vers=1, lueur=(VERT, 20, .8))
    # au dernier coup il part de face, bras et jambes écartés : e3 le reprend dans cette pose
    S.perso(EN, ('projete1', 'joue2', 'ventre2', 'projete3', 'projete2', 'flotte1')[min(n, 5)], x, y, 6.5, vers=-1 if n % 2 else 1, rot=8 * math.sin(t * .6))


@M.plan(1, sons=[(2, 'gros', 1.2), (2, 'aie', .6)])
def e3_pres1(S):
    """Pied sauté en plein dans le dos : ses reins cassent en avant, puis il part en vrille."""
    t = S.t
    e, xa, ya = 19, 600, 600
    k = t - 2
    S.cam.r = -8
    S.cam.z = kf(k, (0, 1.12), (4, 1., 'out'), (16, 1.05, 'lin'))
    xv, yv, X, Y = contact(TN, 'pied_vol1', xa, ya, e, 1, EN, 'dos1', 1, prof=0)
    cadre(S, (TN, 'pied_vol1', xa, ya, e, 1), (EN, 'dos1', xv, yv, e, 1))
    if t < 2:
        decor(S)
        S.perso(EN, 'flotte1', xv - 30 + 15 * t, yv, e, vers=-1, rot=-6)
        elan(S, t, 2, TN, 'pied_vol1', -300, xa, ya, e, 1, VERT)
        return
    q = max(0., k - 4)
    ej = 13 * q ** 1.45
    S.cam.x += .55 * ej
    decor(S, d=10 * q ** 1.45, v=26 * clamp((k - 5) / 4))
    impact_fort(S, k, X, Y, 'vert', r=460, tenu=7)
    tr = 5 * (-1) ** k * clamp(1 - k / 6)
    g = kf(k, (0, 1.12), (3, 1., 'out'))
    x, y = xv + 2.4 * k + ej + tr, yv - .12 * ej
    if k < 8:                                                    # le dos creusé par la botte ; la tête et les bras restent en arrière
        S.perso(EN, 'dos1', x, y, e, vers=1, rot=.8 * k, sx=2 - g, sy=g)
    else:                                                        # la vrille : de droite à gauche, il finit face à Tango
        S.perso(E, ('17_10', '17_11', '17_11', '17_12', '17_12', '17_13', '17_13')[min(k - 8, 6)], x, y, e, vers=-1, rot=6 - 2 * (k - 8), flou=(26, 0))
    S.perso(TN, 'pied_vol1' if k < 9 else 'pied_vol2', xa + 1.2 * k + .2 * ej, ya, e, vers=1)
    impact_devant(S, k, X, Y, 220, 0, (200, 255, 170), A=30)


@M.plan(1, sons=[(2, 'gros', 1.2)])
def e4_pres2(S):
    """Il sort de la vrille penché en avant ; Tango l'attend d'en dessous : le genou lui remonte le menton, et il repart vers le haut."""
    t = S.t
    e, xa, ya = 18, 720, 620
    k = t - 2
    S.cam.r = kf(t, (0, 5), (S.n, 8))

    def menton(iV, r, ya):
        """Centre d'Erzo pour que son menton, une fois penché de r degrés, soit posé sur le genou ; puis le point de contact."""
        _, _, X, Y = contact(TN, 'genou1', xa, ya, e, 1, EN, iV, -1)
        qx, qy = repere(EN, iV, 'touche', -1)
        a, b = math.cos(math.radians(r)), math.sin(math.radians(r))
        return X - (qx * a - qy * b) * e, Y - (qx * b + qy * a) * e, X, Y
    if t < 2:
        ciel_v(S, 0, 0, 2600, -330, ((2100, 520),), flou=0)
        xv, yv, _, _ = menton('tete_arriere2', -60, ya)
        S.perso(E, '17_13', xv + 60 - 50 * t, yv - 130 + 60 * t, e, vers=-1, rot=-12 - 6 * t)
        u = _e((t + .7) / 2, 'in2')
        x, y = xa - 120 * (1 - u), ya + 760 * (1 - u)             # il monte droit sous lui
        S.cone(x - 200, y + 1300, x, y + 60, 20, 260, VERT, .8)
        S.perso(TN, 'genou1', x, y, e, vers=1, flou=(12, -80))
        return
    K = 7                                                         # le genou reste planté jusque-là
    q = max(0, k - K + 1)
    m = 44 * q ** 1.2                                             # hauteur gagnée depuis le genou
    S.cam.z = kf(k, (0, 1.05), (4, .98, 'out'), (K - 1, .98), (13, .79))
    S.cam.x, S.cam.y = 960 + .12 * m, 604 - .47 * m
    c = S.cam
    S.cam = Cam(960, 540, 1 + (c.z - 1) * .5, c.r)
    ciel_v(S, 0, -.9 * m - 8 * k, 2600, -330, ((2100, 520),), flou=0)      # le ciel descend : il monte
    S.cam = c
    ya -= 6 * min(k, K) + 2 * q                                   # Tango monte avec son genou
    xv, yv, X, Y = menton('tete_arriere2', kf(k, (0, -60), (K, -46)), ya)
    Y0 = Y + 6 * min(k, K) + 2 * q - 5 * min(k, 4)
    impact_fort(S, k, X, Y0, 'vert', r=440, tenu=5)
    g = kf(k, (0, 1.12), (3, 1., 'out'))
    tr = 5 * (-1) ** k * clamp(1 - k / 6)
    if k < K:
        S.perso(EN, 'tete_arriere2', xv + tr, yv, e, vers=-1, rot=kf(k, (0, -60), (K, -46)), sx=2 - g, sy=g)
    else:                                                         # le corps suit la tête : cambré, puis à la renverse, tête en haut
        i, r = ('tete_arriere1', -30 + 8 * q) if q < 5 else ('projete1', -58 + 5 * (q - 5))
        x, y = xv + 40 + .62 * m, yv - m
        S.perso(EN, i, x, y, e, vers=-1, rot=r, flou=(12, 26))
    S.perso(TN, 'genou1' if k < 11 else 'bras_croises1', xa, ya, e, vers=1)
    impact_devant(S, k, X, Y0, 220, 0, (200, 255, 170))


@M.plan(2, sons=[(3, 'souffle', 1.1), (3, 'effort', .8), (13, 'pop', .6), (18, 'souffle', 1.1), (26, 'dash', .9), (23, 'dbz/divers/tonal_court_03', .4)])
def e5_dans_le_vide(S):
    """Erzo tombe et frappe deux fois, sans rien sous les pieds : le ciel monte, puis la ville. Le premier poing passe là où Tango n'est
    plus : il a reculé, bras croisés. Le second passe sous ses bottes, et Erzo bascule avec son propre coup. Tango lui retombe dessus."""
    t = S.t
    e = 13
    S.cam.r = kf(t, (0, 5), (S.n, -5))
    ciel_v(S, 8 * t, 58 * t, 300, -190, ((0, 620), (1900, 1500)), ville=(1560, .20, 900), toits=(2770, .72, 300), lignes=12)
    # --- Tango : recule dès la première image, puis monte
    xt = kf(t, (0, 640), (6, 430, 'out'), (12, 420), (17, 500, 'out'), (25, 500))
    yt = kf(t, (0, 530), (6, 530), (12, 536), (17, 296, 'out'), (25, 290))
    d1, d2 = t < 9, 12 <= t < 20
    for j in (3, 2, 1):
        if d1 or d2:
            S.perso(TN, 'bras_croises1', *((xt + 48 * j, yt) if d1 else (xt - 14 * j, yt + 62 * j)), e, vers=1, al=.16 * (4 - j) * clamp((9 - t if d1 else 20 - t) / 4), teinte=(VERT, .7))
    # --- Erzo : 1er direct, la vrille qui le vide de son élan, 2e direct vers le bas, il bascule et bat des bras
    if t < 15:
        c, i = (EN, 'flotte2') if t < 2 else (EN, 'cherche_appui1') if t < 8 else (E, f'17_{min(13, 6 + (t - 8))}')
        xe = kf(t, (0, 1500), (3, 1150, 'out'), (8, 1120), (14, 1250, 'out'))
        ye = kf(t, (0, 500), (3, 560, 'out'), (8, 600, 'lin'), (14, 670, 'lin'))
        r, k = kf(t, (2, 7), (4, 0, 'out'), (8, -7, 's')) if t < 8 else 0, t - 2
    else:
        c, i = (EN, 'cherche_appui1') if t < 17 else (EN, 'cherche_appui2') if t < 23 else (EN, 'flotte1' if (t - 23) % 6 < 3 else 'flotte2')
        xe = kf(t, (15, 1270), (18, 970, 'out'), (23, 930), (31, 1210))
        ye = kf(t, (15, 680), (18, 730), (23, 770, 'lin'), (31, 715))
        r, k = kf(t, (15, 8), (17, 0), (23, -10, 's')) if t < 23 else kf(t, (23, -8), (31, 8)), t - 16
    if 0 <= k < 7 and i.startswith('cherche'):                    # le trait du poing : dans l'axe du bras, derrière lui
        a = math.radians(r)
        px, py = repere(EN, i, 'frappe', -1)
        y1 = ye + (px * math.sin(a) + py * math.cos(a)) * e
        S.cone(xe + 800, y1 - (0 if t < 15 else 150), xe + 50, y1 - (0 if t < 15 else 30), 8, 74, BLANC, .6 * (1 - k / 7), 0)
    S.perso(c, i, xe, ye, e, vers=-1, rot=r, etire=(0, kf(k, (0, 1.28), (4, 1.))) if 0 <= k < 4 else None)
    if t < 25:
        S.perso(TN, 'bras_croises1', xt, yt + 4 * math.sin(t * .4), e, vers=1, lueur=(VERT, 14, .6))
    else:                                                        # il plonge, pied en avant : le choc ouvre le plan suivant
        u = _e((t - 24) / 7, 'in2')
        x, y = 500 + 250 * u, 290 + 310 * u
        if t > 26:
            S.cone(x - 700, y - 700, x, y, 16, 190, VERT, .8)
        S.perso(TN, 'talon1' if t < 26 else 'pied_vol1', x, y, e, vers=1, rot=0 if t < 26 else 14, lueur=(VERT, 14, .6))


CHOCS_E6 = (8, 16, 24, 32)


@M.plan(2.5, sons=[(0, 'mega', 1.), (0, 'mal', .7), (3, 'dash', .8), (8, 'crash', .9), (16, 'crash', .9), (24, 'crash', 1.), (32, 'crash', 1.2), (32, 'verre_gros', .9), (16, 'verre', .5)])
def e6_sur_les_toits(S):
    """Un pied dans le ventre, Tango le pousse au ras des toits : ses reins cassent une cheminée, deux, trois, puis tout un pignon."""
    t = S.t
    v = 100.
    D = lambda q: v * q * q / 8 if q < 4 else v * (q - 2)
    e = 13
    S.cam.r = 4
    S.cam.z = kf(t, (0, 1.16), (6, 1., 'out'))
    S.fond('ciel', 1200 + D(t) * .03, -520, p=.12)
    S.fond('ville', D(t) * .15, base=760, ech=1.2, p=.25)
    S.fond('toits', D(t) * .55, base=1060, ech=.8, p=.6, flou=(40, 1) if t > 2 else 0)
    S.fond('toits', 900 + D(t), base=1400, ech=1.0, p=1., flou=(56, 1) if t > 2 else 0)
    nuit(S)
    if t > 3:
        S.lignes(16, 0, 300, .45, coul=(190, 255, 210))
    ks = [t - h for h in CHOCS_E6]
    n = max([i for i, k in enumerate(ks) if k >= 0], default=-1)
    k = ks[n] if n >= 0 else 99
    y = 640 + 8 * math.sin(t * .8)
    xa = 640 + kf(t, (0, 60), (6, 0, 'out')) - (34 * math.exp(-k / 2.5) if 0 <= k < 9 and n < 3 else 0)
    iA = 'pied_vol1' if t % 8 < 4 else 'pied_vol2'
    iV = 'ventre1' if t < 5 else 'projete3' if 2 <= k < 6 or (n == 3 and k > 1) else 'projete1' if t % 8 < 4 else 'projete2'
    xv, yv, X, Y = contact(TN, iA, xa, y, e, 1, EN, iV, -1, yv=y, prof=6)
    x0, _, _, _ = contact(TN, 'pied_vol1', 640, 640, e, 1, EN, 'projete1', -1, yv=640, prof=6)
    dos = x0 + cote(EN, 'projete1', 1, -1) * e - 30              # là où son dos rencontre la brique
    k4 = ks[3]
    if k4 >= 0:                                                   # le pignon l'arrache du pied de Tango
        xa, ya = 640 - 40 * k4, 640 - 14 * k4
        xv, yv = xv + 26 * k4, yv - 5 * k4
    else:
        ya = y
    haut = (640 - 350, 640 - 330, 640 - 390, 640 - 420)
    for i, h in enumerate(CHOCS_E6):                             # les cheminées entrent par la droite, posées sur les toits
        g = (0, 1, 0, 2)[i]
        cp = 640 + 110 - haut[i]
        plein, ht, bs = morceaux(g, cp)
        xc = dos + plein.shape[1] / 2 + D(h) - D(t)
        if -600 < xc < 2500:
            pose_im(S, plein if t < h else bs, xc, haut[i], flou=(22, 0) if t > 2 else None)
        q = t - h
        if 0 <= q < 12:                                          # le haut bascule et part en arrière avec la brique
            pose_im(S, ht, dos + plein.shape[1] / 2 - 52 * q, haut[i] - 26 * q + 2.2 * q * q, rot=-9 * q, flou=(16, 0))
    for i, h in enumerate(CHOCS_E6):
        q = t - h
        if 0 <= q < 9:
            with glisse(S, -30 * q):
                S.eclat(dos, 640, 250 if i < 3 else 470, q, 'sable', i, 8, tenu=1)
        if 0 <= q < 14:                                          # la poussière monte derrière eux, jamais sur leurs visages
            with glisse(S, -70 * q):
                S.fumee(dos + 60, 700, 120 if i < 3 else 200, q, 14, var=i, n=9, coul='creme', dirn=-60)
    if t < 6:
        S.eclat(X, Y, 420, t, 'vert', 9, 9, tenu=2)
        S.onde(X, Y, 120 + 120 * t, .8 * (1 - t / 6), (210, 255, 210))
    if t > 3:
        S.cone(xa - 1500, ya - 90, xa - 40, ya, 24, 230, VERT, .8 * clamp(1 - k4 / 4 if k4 > 0 else (t - 3) / 3))
    if k4 >= 0:                                                   # tout le pignon part en briques, derrière lui
        with glisse(S, -56 * k4):
            S.debris(dos, 640, k4, 34, 46, var=3, dirn=-60, ouv=110, taille=(16, 66), coul=((150, 84, 66), (110, 58, 48), (150, 146, 142)))
    tr = 5 * (-1) ** t if t < 5 or k < 4 else 0
    S.perso(EN, iV, xv + tr, yv, e, vers=-1, rot=0 if k4 < 0 else 5 * k4, flou=(14, 0) if k4 > 0 else None)
    S.perso(TN, iA, xa, ya, e, vers=1)
    if t < 6:
        impact_devant(S, t, X, Y, 210, 0, (200, 255, 170), A=34)
    for i, h in enumerate(CHOCS_E6):
        q = t - h
        if 0 <= q < 16:
            with glisse(S, -56 * q):
                S.debris(dos, 640, q, 16 if i < 2 else 9 if i < 3 else 0, 34, var=i, dirn=-60, ouv=110, taille=(12, 40), coul=((150, 84, 66), (110, 58, 48), (150, 146, 142)))
            S.secoue(q, 34 if i < 3 else 60, 8)


@M.plan(2, sons=[(0, 'dbz/tir/tir_boule_03', .8), (7, 'explosion1', .8), (9, 'dbz/tir/tir_boule_03', .7), (13, 'explosion1', .9), (19, 'explosion2', .8), (20, 'dbz/tir/tir_boule_03', 1.), (26, 'explosion2', 1.1), (26, 'mal', .7)])
def e7_boules_vertes(S):
    """Arraché du pignon, Erzo retombe au-dessus de la ville, ses briques avec lui. Une volée d'orbes vertes : il recule derrière ses
    avant-bras. La dernière, énorme, casse la garde."""
    t = S.t
    S.cam.r = -5
    G = 26                                                        # la grosse arrive
    S.cam.z = kf(t, (0, 1.), (G, 1.04), (S.n, .93, 'lin'))
    S.cam.x = 960 + kf(t, (G, 0), (S.n, 140, 'lin'))              # la caméra part avec lui : il ne sort pas de l'image
    ciel_v(S, 22 * t, 34 * t, 1500, -190, ((1500, 420), (300, 1330)), ville=(1225, .06, 1450), toits=(1565, .11, 700), flou=16, lignes=9)
    e, eT, xT, yT = 13, 9, 340, 420
    P = [3 * j for j in range(5)]                                 # départ des cinq petites ; chacune met 7 images
    last = min([t - p - 7 for p in P if t >= p + 7], default=99)
    # --- Erzo : lancé en arrière par le pignon, il se referme en tombant, et chaque orbe le repousse d'un cran
    pas = lambda q: kf(q, (0, 1160), (6, 1300, 'out')) + sum(34 * (1 - math.exp(-(q - p - 6) / 1.4)) for p in P if q >= p + 7)
    alt = lambda q: kf(q, (0, 520), (5, 556, 'out'), (G, 610, 'lin'))
    x, y = pas(t), alt(t)
    sx = sy = 1.
    if t < 3:
        c, i, r = EN, 'projete3', 12 - 3 * t
    elif t < G:                                                   # il encaisse : tassé et basculé en arrière, puis il se replace
        b = math.exp(-last / 1.8) if last < 9 else 0.
        c, i, r = EN, 'garde_chute1', 3 + 3 * math.sin(t * .35) + 11 * b
        sx, sy = 1 - .07 * b, 1 + .04 * b
    else:
        k = t - G
        c, i, r = EN, 'projete3', 4 + 5 * k
        x, y = x + 40 * max(0, k - 1), y - 10 * k
    tx, ty = repere(EN, 'garde_chute1', 'touche', -1)
    X, Y = pas(G) + tx * e, alt(G) + ty * e
    BRIQUE = dict(coul=((150, 84, 66), (110, 58, 48), (150, 146, 142)), g=3.6)
    if t < G:                                                     # la poussière et les briques du pignon, qui retombent autour de lui
        with glisse(S, 34 * t):
            S.fumee(1330, 560, 170, t + 7, 21, var=20, n=11, coul='creme', dirn=0)
        S.debris(1290, 540, t + 7, 18, 36, var=21, dirn=-60, ouv=120, taille=(14, 40), **BRIQUE)
    for j, p in enumerate(P):                                     # la fumée reste DERRIÈRE lui et file vers la droite
        k = t - p - 7
        if 0 <= k < 16:
            with glisse(S, 14 * k):
                S.fumee(1500, 600 + (-1) ** j * 70, 120, k, 16, var=j, n=8, coul='gris', dirn=0)
    if t >= G:
        with glisse(S, 20 * (t - G)):
            S.fumee(1560, 620, 250, t - G, 16, var=9, n=13, coul='gris', dirn=0)
        S.eclat(X, Y, 480, t - G, 'vert', 3, 9, tenu=3)
    charge = 13 <= t < 20
    lance = t >= 20 or (t % 3 != 2 and t < 13)
    S.perso(TN, 'lance2' if lance else 'lance1', xT, yT, eT, vers=1, lueur=(VERT, 16, .7))
    fl, fh = repere(TN, 'lance2', 'frappe', 1), repere(TN, 'lance1', 'frappe', 1)
    x0, y0 = xT + (fl[0] + 4) * eT, yT + fl[1] * eT
    if charge:                                                    # il en gonfle une dernière au-dessus de sa tête
        g = (t - 12) / 7
        x1, y1 = xT + fh[0] * eT, yT + fh[1] * eT - 70 * g
        S.lumiere(x1, y1, 330 * g, (70, 255, 0), 1., 'halo')
        S.lumiere(x1, y1, 120 * g, BLANC, 1., 'boule')
        S.eclairs(x1, y1, 220 * g, VERT, 3)
    S.perso(c, i, x, y, e, vers=-1, rot=r, sx=sx, sy=sy, etire=(-8, 1.15) if t > G + 1 else None, flou=(46, 0) if t > G + 1 else None)
    if t < G:
        S.debris(1240, 800, t + 7, 4, 40, var=22, dirn=-90, ouv=100, taille=(18, 48), **BRIQUE)

    def orbe(u, x1, y1, bosse, r0):
        f = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + bosse * math.sin(u * math.pi))
        a, b = f(max(0., u - .28)), f(u)
        S.cone(*a, *b, r0 * .1, r0 * .9, VERT, .9)
        S.lumiere(*b, r0 * 1.5, (70, 255, 0), 1., 'halo')
        S.lumiere(*b, r0 * .64, BLANC, 1., 'boule')
    xg, yg = x + tx * e, y + ty * e                               # les avant-bras, où qu'ils soient
    for j, p in enumerate(P):
        u = (t - p) / 7
        dy = (-46, 40, -20, 62, 0)[j]
        if 0 <= u < 1:
            orbe(u, xg, yg + dy, (-1) ** j * (110 + 26 * j), 95)
        k = t - p - 7
        if 0 <= k < 7:
            S.eclat(xg - 6, yg + dy, 150, k, 'vert', j, 7)
            S.etincelles(xg, yg + dy, k, 12, 34, (190, 255, 170), j, dirn=180, ouv=80)
            S.secoue(k, 18, 6)
    if 20 <= t < G:
        orbe((t - 20) / 6, xg, yg, -60, 200)
    if t >= G:
        impact_devant(S, t - G, X, Y, 300, 0, (200, 255, 170), A=50)
        if t - G < 6:
            S.onde(X, Y, 160 + 150 * (t - G), .8 * (1 - (t - G) / 6), (210, 255, 210))


@M.plan(2, sons=[(0, 'mega', .9), (0, 'dash', .7), (12, 'pierre', 1.2), (12, 'grondement', .8), (13, 'gravats', .9), (28, 'effort', .9)])
def e8_agrippe(S):
    """Projeté contre la tour de l'horloge, il se retourne, plante ses poings dans le mur et ralentit."""
    t = S.t
    h = 12
    if t < h:
        S.cam.r = -8
        ciel_v(S, 110 * t, 24 * t, 2300, -230, ((2600, 60),), ville=(1240, .04, 2900), flou=(48, 1))      # la même ville, sous lui
        S.lignes(12, 0, 280, .4, coul=(205, 228, 255))
        S.objet('mur', kf(t, (0, 3300), (h, 2030, 'in2')), 540, 1.1, 'c', teinte=((16, 40, 50), .3, .7))
        x = kf(t, (0, 500), (h, 1080, 'in2'))
        if t < 8:
            S.perso(EN, 'projete3', x, 520, 14, vers=-1, etire=(0, 1.15), flou=(40, 0))
        else:                                                     # il se retourne vers le mur
            S.perso(E, '17_9' if t < 10 else '17_10', x, 520, 14, vers=-1, etire=(0, 1.1), flou=(34, 0))
        return
    k = t - h
    # vue de profil : le mur à droite, il glisse vers le bas en creusant deux sillons
    v = kf(k, (0, 90), (22, 0, 'out'))
    d = kf(k, (0, 0), (22, 900, 'out'))
    S.cam.r = kf(k, (0, 6), (22, -2))
    S.cam.z = 1.04
    S.fond('ciel', 1400, -420 - d * .05, p=.15)
    S.fond('ville', 600, base=1230 - d * .1, p=.3, ech=1.1)
    nuit(S)
    mur_profil(S, 1190, d)
    for j, dy in enumerate((-60, 60)):
        a, b = S.ecran(1194 + 16 * j, 520 + dy), S.ecran(1194 + 16 * j, 520 + dy - d)
        cv2.line(S.im, tuple(map(int, a)), tuple(map(int, b)), bgr((14, 12, 18)), max(2, int(9 * S.R)), cv2.LINE_AA)
    if v > 3:
        S.etincelles(1200, 470, k % 8, 18, 50, (255, 210, 110), k // 8, dirn=-90, ouv=45)
        S.fumee(1190, 420, 130, k % 20, 20, var=k // 20, n=9, dirn=-100)
        S.debris(1190, 480, k % 12, 9, 26, var=k // 12, dirn=-110, ouv=40)
        S.secoue(1 + k % 2, 10, 5)
    S.perso(E, '13_18' if k < 8 else '13_19', 1080, 560, 15, vers=1)


@M.plan(1, sons=[(3, 'pierre', 1.2), (3, 'mur', .6), (10, 'pierre', .9), (0, 'effort', .6)])
def e9_les_deux_pieds(S):
    """Toujours pendu au mur, il ramène les jambes : ses deux pieds se plantent dans la brique. Un appui, enfin. Il se ramasse."""
    t = S.t
    h = 3
    S.cam.r = kf(t, (0, -2), (S.n, -5))
    S.cam.z = kf(t, (0, 1.), (h, 1.04), (S.n, 1.12, 'in2'))
    S.fond('ciel', 1400, -470, p=.15)
    S.fond('ville', 600, base=1180, p=.3, ech=1.1)
    nuit(S)
    ciel = S.im.copy()
    mur_profil(S, 1330, 200)
    e = 22
    for j, dy in enumerate((-88, 88)):                            # les deux sillons creusés dans e8
        a, b = S.ecran(1336 + 23 * j, 500 + dy), S.ecran(1336 + 23 * j, -900)
        cv2.line(S.im, tuple(map(int, a)), tuple(map(int, b)), bgr((14, 12, 18)), max(2, int(13 * S.R)), cv2.LINE_AA)
    if t >= h:
        for y, v in ((400, 1), (690, 2)):
            S.fissures(1360, y, 430, v, 10, 12, g=.55 * clamp((t - h + 1) / 3) + .45 * clamp((t - 9) / 3))
        rend_le_ciel(S, ciel, gauche(1330))
    x = 1330 - 110 / 15 * e                                       # même prise que dans e8, vue de plus près
    if t < 2:
        S.perso(E, '13_19', x - 6 * t, 560, e, vers=1)
        return
    if t < h:                                                     # les jambes passent devant
        S.perso(E, '6_19', 1110, 560, e, vers=-1, rot=-42, flou=(30, 40))
        return
    S.lumiere(1000, 560, 700, (255, 140, 60), .35 * clamp((t - h) / 6), 'halo')
    im = compo.image(EN, 'accroche1')
    cx, _, cy = corps(EN, 'accroche1')
    s = kf(t, (h, .84), (h + 3, 1., 'out'), (9, 1.), (S.n, .9))   # il encaisse, puis se comprime comme un ressort
    S.perso(EN, 'accroche1', 1338 - (im.shape[1] - 1 - cx) * e * s, 560, e, vers=-1, sx=s)
    for i, (y, d) in enumerate(((400, -110), (690, 110))):        # la poussière file le long du mur, pas sur lui
        k = t - h
        if k < 12:
            S.fumee(1350, y + (-60 if i == 0 else 90), 110, k, 12, var=i, n=8, dirn=d)
            S.debris(1330, y, k, 8, 22, var=i, dirn=d, ouv=40, taille=(8, 26), coul=((120, 70, 60), (90, 50, 46), (150, 146, 142)))
    S.secoue(t - h, 26, 7)
    if t > 9:
        S.secoue(t - 10, 10, 6)


@M.plan(1.5, sons=[(0, 'dash', 1.), (0, 'dbz/charge/charge_montee_05', .7), (15, 'pop', .6)])
def e10_tango_plonge(S):
    """Tango revient finir le travail : boule verte, puis il se déplie, lancé à pleine vitesse vers la caméra."""
    t = S.t
    S.cam.r = kf(t, (0, -4), (S.n, -9))
    cielN(S, (90, 0), ny=700)
    S.lignes(40, 0, 300, .7, coul=(190, 255, 210))
    x = kf(t, (0, 40), (8, 620, 'out'), (S.n, 980, 'in2'))
    e = kf(t, (0, 9), (S.n, 20, 'in2'))
    S.cone(x - 1500, 460, x, 540, 40, 30 * e if t < 15 else 24 * e, VERT, .9)
    S.perso(T, BOULE_T[t % 4] if t < 15 else '4_0', x, 540, e, vers=1, lueur=(VERT, 28, .9), etire=(0, 1.12) if 15 <= t < 18 else None)
    if t == 15:
        S.onde(x, 540, 420, .7, (200, 255, 200))
    S.eclairs(x, 540, 28 * e, VERT, 4)


@M.plan(1.5, sons=[(0, 'elec', .5), (8, 'dbz/divers/tonal_court_01', .5)])
def e11_regards(S):
    """Écran coupé en deux : lui en plein vol, l'autre ramassé sur son mur. Les deux regards."""
    def g(s):
        decor(s, d=40 * s.t, flou=10, lum=.85)
        s.lignes(34, 0, 300, .75, coul=(190, 255, 210))
        x, y = vise(T, '4_0', 27, 14, 500 + 3 * s.t, 480, 40, 1)
        s.perso(T, '4_0', x + 3 * (s.t % 2), y, 40, vers=1, lueur=(VERT, 30, .5))

    def d(s):
        decor(s, d=0, flou=10, lum=.8)
        s.lumiere(1500, 560, 1000, (255, 120, 50), .5 + .012 * s.t, 'halo')
        x, y = vise(EN, 'accroche1', 9, 14, 1440 - 2 * s.t, 480, 42, -1)
        s.perso(EN, 'accroche1', x + (2 * (s.t % 2) if s.t > 12 else 0), y, 42, vers=-1)
        # l'éclat naît sur la prunelle (px (9, 17) du dessin), culmine avec le son, puis s'éteint : on finit sur le regard
        s.ting(x + (9.5 - 19) * 42, y + (17.7 - 18) * 42, kf(s.t, (0, 60), (9, 270, 'out'), (24, 110)), (255, 220, 150), kf(s.t, (0, .5), (8, .85), (12, .8), (24, .25)))
    S.partage(g, d)
    S.zfin = 1 + .004 * S.t


@M.plan(1.5, sons=[(0, 'cri', 1.2), (6, 'explose', 1.), (6, 'dash', 1.1)])
def e12_se_propulse(S):
    """Il pousse. L'arête entière du bâtiment explose derrière lui."""
    t = S.t
    h = 6
    S.cam.r = 3
    if t == h:
        return S.silhouettes([(EN, 'accroche2', 960, 560, 14, -1, 0)], x=960, larg=(500, 700), sol=700)
    k = t - h - 1
    S.cam.z = kf(t, (0, 1.2), (h, 1.3), (h + 6, 1., 'out'), (S.n, 1.04))
    if k > 0:                                                     # la caméra part avec lui
        S.cam.x = kf(k, (2, 960), (17, 420, 's'))
    S.fond('ciel', 1400, -500, p=.15)
    S.fond('ville', 600, base=1180, p=.3, ech=1.1)
    nuit(S)
    ciel = S.im.copy()
    mur_profil(S, 1330, 200)

    def patate(x, y, rx, ry, var, n=18):
        rg = alea('arrache', var)
        return [(x + math.cos(i * TAU / n) * rx * rg.uniform(.74, 1.1), y + math.sin(i * TAU / n) * ry * rg.uniform(.78, 1.08)) for i in range(n)]
    cx, _, cy = corps(EN, 'accroche1')
    xa = 1338 - (compo.image(EN, 'accroche1').shape[1] - 1 - cx) * 17
    if t < h:
        S.fissures(1400, 540, 700, 6, 14, 12, g=t / h)
        rend_le_ciel(S, ciel, gauche(1330))
        S.perso(EN, 'accroche1', xa + 4 * t, 560, 17, vers=-1, sx=1 - .035 * t)
        S.lumiere(xa, 560, 300 + 60 * t, (255, 150, 60), .8, 'halo')
        S.perso(EN, 'accroche1', xa + 4 * t, 560, 17, vers=-1, sx=1 - .035 * t, al=.8)
        return
    g = kf(k, (0, .55), (5, 1., 'out'))
    S.fissures(1500, 540, 760, 6, 14, 12)
    for f, c in ((1.07, (216, 200, 190)), (1., (20, 24, 34))):    # la brique arrachée, l'intérieur sombre…
        cv2.fillPoly(S.im, [ecr(S, patate(1420, 540, 330 * g * f, 430 * g * f, 11))], bgr(c))
    B = patate(1330, 540, 215 * g, 340 * g, 12)
    rend_le_ciel(S, ciel, B)                                               # … et le ciel qui entre par l'arête emportée
    cv2.polylines(S.im, [ecr(S, B)], True, bgr((168, 104, 86)), max(2, int(12 * S.R)), cv2.LINE_AA)
    rend_le_ciel(S, ciel, gauche(1330))
    S.eclat(1400, 540, 700, k, 'feu', 5, 14, tenu=5)
    S.debris(1400, 540, k, 40, 52, dirn=-150, ouv=110, taille=(18, 80), coul=((168, 92, 74), (120, 62, 52), (214, 190, 172)))
    for j in range(5):
        S.fumee(1520 + 60 * j, 230 + 160 * j, 270, k + j, 30, var=j, n=13, dirn=0)
    x = kf(k, (0, 1000), (2, 900), (17, -1300, 'in2'))
    S.cone(1330, 540, x, 540, 200, 160, ORANGE, .85 * clamp(1.6 - k / 18))
    S.perso(EN, 'accroche2' if k < 2 else 'poings1' if k % 6 < 3 else 'poings2', x, 540, 16, vers=-1, etire=(0, 1. if k < 2 else 1.25), flou=(60, 0) if k >= 2 else None)
    S.onde(1330, 540, 160 + 120 * k, .8 * clamp(1 - k / 12))
    S.secoue(k, 60, 16)


@M.plan(2.5, sons=[(3, 'mega', 1.3), (3, 'explosion2', .8), (4, 'mal', .9), (24, 'dash', 1.2), (25, 'flamme', .9)])
def e13_plein_ventre(S):
    """Les deux poings dans le ventre de Tango. Le plus gros coup du film jusque-là. Puis il l'emporte."""
    t = S.t
    if t == 0:
        return S.blanc()
    if t < 3:
        return S.noir_trace(2200, 560, 860, 540, var=80, etoile=t == 2, ep=380, coul=(255, 230, 200))
    k = t - 3
    S.cam.r = -5
    K = 21                                                        # tenu jusque-là, puis la charge repart
    Z = ((0, 1.3), (4, 1., 'out'), (38, 1.14, 'lin'))
    if k < K:
        def derriere(s, x, y):                                    # la traînée de sa charge passe DERRIÈRE eux
            if k < 14:
                eclair_rouge(s, x, y)
            else:
                decor(s, d=-7 * (k - 14) ** 1.6)
                s.lignes(14, 180, 320, .5, coul=(255, 220, 190))
            s.cone(2600, y, x + 260, y, 60, 420, ORANGE, .55 * clamp(1 - k / 24))
        X, Y = frappe(S, k, EN, 'poings1' if k % 6 < 3 or k < 14 else 'poings2', TN, 'ventre1', 1390, 600, 21, -1, derriere, 'feu', prof=9, dv=3, ejec=0., roul=-3, tenu=20, r=680, A_=60, R=320, z=Z)
        for j in range(3):
            q = k - 5 * j
            if 0 <= q < 13:
                S.onde(X, Y, 120 + 105 * q, .6 * (1 - q / 13), (255, 220, 190))
        return
    q = k - K                                                     # même cadre que l'image d'avant, mais eux partent
    S.cam.z = kf(K, *Z)
    S.cam.r -= 3
    xa = 1390 - 1.2 * K
    xv, yv, _, _ = contact(EN, 'poings1', xa, 600, 21, -1, TN, 'ventre1', 1, prof=9)
    cadre(S, (EN, 'poings1', xa, 600, 21, -1), (TN, 'ventre1', xv, yv, 21, 1))
    decor(S, d=-7 * 7 ** 1.6 - 90 * q)
    S.lignes(22, 172, 340, .7, coul=(255, 220, 190))
    u = _e(clamp(q / 16), 'in2')
    e = 21 - 9 * u
    x, y = xa + 26 * math.sin(clamp(q / 4) * math.pi) - 2500 * u, 600 + 90 * u     # un petit recul, puis l'accélération
    S.cone(x + 2600, y - 300, x + 10 * e, y, 80, 20 * e, ORANGE, .8 * clamp(q / 4))
    if q < 16:
        S.aura(x + 6 * e, y, 22 * e, 18 * e, 'feu', .85 * clamp(q / 4), q=9, vent=1.6)
        X, Y = colle(S, EN, 'poings1' if t % 4 < 2 else 'poings2', x, y, e, -1, TN, 'ventre2', prof=8)
        S.lumiere(X, Y, 340, (255, 200, 120), .55, 'halo')
    for j in range(2):
        w = q - 3 - 3 * j
        if 0 <= w < 11:                                           # l'air claque derrière lui
            S.onde(xa - 100, 610, 140 + 120 * w, .75 * (1 - w / 11), (255, 224, 196))
    S.secoue(q - 3, 26, 9)


@M.plan(2.5, sons=[(0, 'dash', 1.2), (10, 'flamme', 1.), (4, 'voix/film2/erzo_v2_3', 1.3)])
def e14_comete(S):
    """Très gros plan : il hurle. Puis la comète rouge, qui plonge vers la ville avec Tango au bout des poings."""
    t = S.t
    if t < 11:
        S.cam.r = -7
        S.cam.z = kf(t, (0, 1.14), (11, 1., 'lin'))
        decor(S, d=-130 * t, flou=7, lum=.9)
        S.lignes(40, 174, 420, .8, coul=(255, 226, 196))
        S.lumiere(1300, 480, 1100, (255, 130, 50), .55, 'halo')
        x, y = vise(EN, 'cri1', 14, 15, 960 - 4 * t, 500, 50, -1)
        S.perso(EN, 'cri1' if t % 6 < 3 else 'cri2', x + 5 * (t % 2), y + 4 * (t // 2 % 2), 50, vers=-1)
        S.titre('Erzo: ÇA, ÇA MARCHE AUSSI !', ERZO_C)
        return
    k = t - 11
    S.cam.r = kf(k, (0, -6), (28, -16))
    S.cam.z = kf(k, (0, 1.5), (9, 1.04, 'out'), (28, 1.))
    S.aplat(HAUT_CIEL)                                            # très penchée : pas de coin noir au-dessus du ciel peint
    cielN(S, (-130, 0), ny=640)
    if k > 14:                                                    # la ville monte vers eux
        S.fond('ville', 900 - 40 * k, base=kf(k, (14, 2000), (28, 1300, 'out')), ech=1.5, p=.5, teinte=((14, 50, 92), .45, .55))
    S.lignes(22, 180 + S.cam.r, 360, .6, coul=(255, 220, 190))
    x, y = kf(k, (0, 1010), (28, 800, 'lin')) + 10 * math.sin(t * .5), 520 + 8 * math.sin(t * .7)
    e = kf(k, (0, 16), (28, 13.5))
    S.cone(x + 2300, y - 40, x, y, 40, 21 * e, ORANGE, .85)
    S.aura(x, y, 23 * e, 18 * e, 'feu', .85, q=9, vent=1.6)
    X, Y = colle(S, EN, 'poings1' if t % 6 < 3 else 'poings2', x, y + 20, e, -1, TN, 'ventre2' if k % 14 < 7 else 'ventre1', prof=8, tr=3 * (t % 2))
    S.lumiere(X, Y, 260 + 30 * (t % 2), (255, 200, 120), .55, 'halo')
    S.titre('Erzo: ÇA, ÇA MARCHE AUSSI !', ERZO_C)


@M.plan(2, sons=[(0, 'dash', .9), (9, 'crash', .9), (14, 'crash', .9), (19, 'crash', 1.), (24, 'flamme', .8)])
def e15_traverse_la_ville(S):
    """Plan très large : la comète plonge, rase les toits, fait sauter les cheminées et vire vers l'horloge de l'école."""
    t = S.t
    S.cam.z = kf(t, (0, 1.), (S.n, 1.35, 'in2'))
    S.cam.x = kf(t, (0, 960), (S.n, 760))
    S.cam.y = kf(t, (0, 540), (S.n, 500))
    ville_horloge(S, 145, 300)
    P = lambda q: kf(q, (0, (1880, 60)), (9, (1570, 520), 'lin'), (14, (1410, 620), 'lin'), (19, (1290, 650), 'lin'), (S.n, (1116, 663), 'lin'))

    def pos(q):                                                   # trajectoire lissée : une plongée, puis elle vire vers la caméra
        a = [P(clamp(q + d, 0, S.n)) for d in (-3, -1.5, 0, 1.5, 3)]
        w = clamp((S.n - q) / 6)                                  # la dernière image tombe pile sur la première de e16
        return tuple(sum(p[i] for p in a) / 5 * w + P(min(q, S.n))[i] * (1 - w) for i in (0, 1))
    for i, h in enumerate((9, 14, 19)):
        k = t - h
        X, Y = pos(h)[0], pos(h)[1] + 90
        if 0 <= k < 24:
            S.fumee(X, Y, 120, k, 24, var=i, n=12)
            S.debris(X, Y - 20, k, 16, 24, var=i, dirn=-110, taille=(7, 24), coul=((150, 84, 66), (110, 58, 48), (90, 96, 116)))
            S.eclat(X, Y - 30, 150, k, 'feu', i, 9)
            S.secoue(k, 12, 6)
    x, y = pos(t)
    e = kf(t, (0, 3.4), (16, 4.2), (S.n, 12.6, 'in2'))
    S.arc_trainee([pos(t - 1.2 * j) for j in range(14, -1, -1)], 84 + 14 * (e - 3.4), ORANGE, .95)
    S.lumiere(x, y, 200 + 14 * e, (255, 150, 60), .7, 'halo')
    if e > 5:
        S.aura(x, y, 22 * e, 17 * e, 'feu', .8 * clamp((e - 5) / 3), q=8, vent=1.5)
    X, Y = colle(S, EN, 'poings1' if t % 6 < 3 else 'poings2', x, y, e, -1, TN, 'ventre2', prof=8)
    S.lumiere(X, Y, 14 * e, (255, 220, 150), .6, 'halo')


@M.plan(3, sons=[(0, 'dash', 1.), (24, 'mega', 1.3), (24, 'metal_gros', 1.4), (24, 'verre_gros', 1.), (36, 'dbz/divers/craquement_01', 1.)])
def e16_l_horloge(S):
    """Le cadran grossit, l'aiguille tombe sur l'heure — et Tango s'encastre dedans, les deux poings d'Erzo dans le ventre."""
    t = S.t
    h = 24
    if t < h:
        u = _e(t / h, 'in2')
        S.cam.x, S.cam.y = 760 + (XH - 760) * _e(t / h, 'out'), 500 + (YH - 500) * _e(t / h, 'out')
        S.cam.z = 1.35 * (6. / 1.35) ** u
        S.cam.r = kf(t, (0, 0), (h, 6))
        ville_horloge(S, 145 + 5 * t / h, 300 + 60 * _e(t / h, 'in2'))
        r = S.cam.r
        S.cam = Cam(960, 540, 1., r)
        e = kf(t, (0, 17), (h, 9, 's'))
        x, y = kf(t, (0, 1440), (h, 960 + 9 * 12, 's')), kf(t, (0, 760), (h, 556, 's'))
        S.cone(x + 1900, y + 200, x, y, 60, 20 * e, ORANGE, .75)
        S.aura(x, y, 22 * e, 17 * e, 'feu', .8, q=8, vent=1.5)
        colle(S, EN, 'poings1' if t % 6 < 3 else 'poings2', x, y, e, -1, TN, 'ventre2' if t % 14 < 7 else 'ventre1', prof=8)
        return
    if t == h:
        return S.blanc()
    if t == h + 1:
        return S.noir_etoile(960, 540, 760)
    k = t - h - 2
    z = kf(k, (0, 1.25), (5, 1., 'out'), (24, 1.08))
    S.cam = Cam(XH, YH, 4.4 * z, -3)
    ville_horloge(S, 150 + 9 * math.sin(k * 2.2) * math.exp(-k / 6), 359 + 14 * math.sin(k * 2.7) * math.exp(-k / 7))
    S.cam = Cam(960, 540, z, -3)
    S.fissures(960, 540, 900, 12, 16, 14, g=clamp(.4 + k / 12))
    e, xv, yv = 13, 860, 560
    trou(S, xv + 20, yv - 10, 230, 14, 1.)
    iT = 'incruste1' if k < 12 else 'incruste2'
    iE = 'poings1' if k % 6 < 3 else 'poings2'
    x, y, X, Y = contact(EN, iE, 0, 0, e, -1, TN, iT, 1, prof=6)
    xe, ye = xv - x, yv - y                                       # Erzo arrive exactement là où ses poings touchent
    S.cone(xe + 1500, ye - 60, xe, ye, 40, 230, ORANGE, .7 * clamp(1 - k / 14)) if k < 14 else None
    S.debris(xv + 40, 540, k, 26, 38, coul=((240, 236, 220), (200, 150, 60), (90, 80, 90)))
    S.perso(EN, iE, xe - 3 * (k % 2), ye, e, vers=-1)
    S.perso(TN, iT, xv - 3 * (k % 2), yv, e, vers=1)
    S.perso(EN, iE + '~p', xe - 3 * (k % 2), ye, e, vers=-1)             # le poing éloigné passe derrière Tango
    if k > 9:
        S.lumiere(xv + 40, 560, 200 + 70 * (k - 9), (255, 200, 90), clamp((k - 9) / 12), 'halo')
    impact_devant(S, k, xe + X, ye + Y, 330, A=56)
