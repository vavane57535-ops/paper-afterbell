"""Plan de la vallée : tracé de la route et des pistes, carte de hauteur, couleurs et matières du sol. Rien n'est posé ici : voir vallee.py.
x vers l'est, z vers le sud, terrain de -210 à 210. Toutes les fonctions sont vectorisées."""
import numpy as np, math
from scipy.spatial import cKDTree
from decor import coul, M
DEMI = 210.; PAS = 1.5; EAU = -.9
def s_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def drect(X, Z, r): return np.maximum(np.maximum(r[0] - X, X - r[2]), np.maximum(r[1] - Z, Z - r[3]))
class Trace:
    """Axe d'une route : points (x, z, y) lissés, échantillonnés tous les `pas` mètres."""
    def __init__(s, pts, ferme=False, pas=1., large=3.25):
        P = np.array(pts, float); n = len(P); s.ferme, s.large = ferme, large; Q = []
        for i in range(n if ferme else n - 1):
            a, b, c, d = [P[k % n] if ferme else P[min(max(k, 0), n - 1)] for k in (i - 1, i, i + 1, i + 2)]; t = np.linspace(0, 1, 24, endpoint=False)[:, None]; Q.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        Q = np.concatenate(Q + ([Q[0][:1]] if ferme else [P[-1:]])); L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))]; s.L = L[-1]; m = int(round(s.L / pas)); s.pas = s.L / m; u = np.linspace(0, s.L, m + 1); s.p = np.stack([np.interp(u, L, Q[:, k]) for k in range(3)], 1)
        k = 7; w = np.hanning(2 * k + 1); w /= w.sum(); y = s.p[:, 2]; y = np.convolve(np.r_[y[-k - 1:-1], y, y[1:k + 1]] if ferme else np.r_[np.full(k, y[0]), y, np.full(k, y[-1])], w, 'valid'); s.p[:, 2] = y; s.n = m + 1
        g = np.gradient(s.p[:, :2], axis=0)
        if ferme: g[0] = g[-1] = s.p[1, :2] - s.p[-2, :2]
        s.t = g / np.linalg.norm(g, axis=1, keepdims=True); s.g = np.stack([-s.t[:, 1], s.t[:, 0]], 1)      # g : vers la droite en avançant (repère x est, z sud)
        s.arbre = cKDTree(s.p[:, :2])
    def pres(s, X, Z):
        """Distance latérale signée, hauteur de l'axe, abscisse (m), distance réelle."""
        q = np.stack([np.ravel(X), np.ravel(Z)], 1); d, i = s.arbre.query(q); v = q - s.p[i, :2]; a = (v * s.t[i]).sum(1); b = (v * s.g[i]).sum(1); bout = np.abs(a) > s.pas * .6; e = np.where(bout, d, np.abs(b)) * np.sign(b + 1e-9); u = np.clip(i * s.pas + a, 0, s.L); return [r.reshape(np.shape(X)) for r in (e, np.interp(u, np.arange(s.n) * s.pas, s.p[:, 2]), u, d)]
    def en(s, u, lat=0.):
        """Point à l'abscisse u, décalé de lat vers la droite : x, y, z, cap (degrés, 0 = +z)."""
        u = u % s.L if s.ferme else min(max(u, 0), s.L); f = lambda A: np.interp(u, np.arange(s.n) * s.pas, A); t = np.array([f(s.t[:, 0]), f(s.t[:, 1])]); t /= np.linalg.norm(t); return f(s.p[:, 0]) - t[1] * lat, f(s.p[:, 2]), f(s.p[:, 1]) + t[0] * lat, math.degrees(math.atan2(t[0], t[1]))
    def ou(s, x, z): return float(s.pres(np.array([x]), np.array([z]))[2][0])
# ── la boucle goudronnée : de l'école vers l'est, le pont, le bourg, l'hôpital, le tunnel, la forêt, la ferme, la station ──
BOUCLE = Trace([(0, 113, 1.1), (30, 114, 1.1), (54, 121, 1.2), (72, 123, 1.7), (84, 118, 2.), (112, 103, 2.), (126, 92, 2.4), (135, 74, 3.7), (137, 52, 4), (137, 20, 4), (137, -14, 4), (135, -34, 4.6), (122, -52, 6.2), (102, -62, 7.8), (88, -78, 9.4), (92, -98, 11.), (90, -120, 12.6), (72, -138, 14.), (48, -149, 14.9), (27, -151, 15.), (0, -151, 15.), (-28, -151, 15.), (-48, -149, 14.7), (-70, -138, 13.2), (-84, -118, 11.2), (-90, -98, 9.2), (-106, -82, 7.), (-114, -62, 5.2), (-108, -40, 4.), (-95, -20, 3.2), (-98, 0, 2.8), (-114, 20, 2.6), (-119, 44, 2.5), (-118, 70, 2.3), (-114, 92, 2.), (-98, 108, 1.7), (-76, 114, 1.4), (-54, 110, 1.2), (-28, 111, 1.1)], True)
PONT = (BOUCLE.ou(80, 120.5), BOUCLE.ou(115, 101)); TUNNEL = (BOUCLE.ou(27, -151), BOUCLE.ou(-28, -151)); yt = 15.
# ── les pistes de terre ──
P_ = lambda *p, large=1.75: Trace(p, large=large)
PISTES = dict(
    ferme=P_((-117, 62, 2.3), (-128, 61, 2.4), (-141, 62, 2.4), (-149, 60, 2.4)),
    foret=P_((-112, -56, 4.8), (-124, -58, 4.4), (-138, -64, 4.2), (-152, -62, 4.4), (-166, -58, 4.8), (-179, -59, 5.4), (-194, -62, 7.), (-207, -66, 9.)),
    scierie=P_((-101, -30, 3.5), (-114, -24, 3.3), (-128, -22, 3.2), (-140, -26, 3.2), (-150, -38, 3.6), (-153, -50, 4.), (-152, -62, 4.4)),
    cabane=P_((-138, -64, 4.2), (-141, -76, 4.8), (-140, -86, 5.4), (-148, -97, 6.4), (-158, -102, 6.8)),
    montagne=P_((-50, -148.4, 14.6), (-57, -158, 16.2), (-55, -171, 18.6), (-43, -180, 21.), (-28, -179, 23.2), (-14, -174, 24.5), (2, -174, 24.6), (9, -183, 25.2), (12, -196, 27.), (14, -208, 29.)),
    hopital=P_((90, -104, 11.4), (101, -107, 11.9), (113, -114, 12.5), (124, -117, 12.5), (136, -117, 12.5), large=2.7),
    ecole=P_((0, 113, 1.1), (0, 119, 1.15), (0, 127, 1.2), large=2.6),
    lac=P_((58, 122, 1.2), (62, 131, .9), (68, 140, .5), (76, 146, .1)),
    cimetiere=P_((129, 87, 2.7), (140, 91, 3.1), (150, 98, 3.6), (156, 108, 4.4), (158, 120, 4.8)),
    centre=P_((14, 113, 1.1), (17, 98, 1.3), (12, 82, 1.6), (2, 66, 1.9), (0, 48, 2.2), (6, 30, 2.4), (6, 12, 2.5), (0, -4, 2.6), (-3, -22, 2.8), (-2, -40, 3.1), (-4, -54, 3.4)),
    ouest=P_((-98, 3, 2.8), (-84, 7, 2.7), (-64, 4, 2.6), (-42, 6, 2.5), (-20, 12, 2.4), (6, 12, 2.5)),
    est=P_((6, 12, 2.5), (28, 10, 2.7), (50, 3, 3.), (72, 0, 3.2), (94, 4, 3.6), (112, 5.6, 3.9), (137, 5.6, 4)),
    radio=P_((-2, -40, 3.1), (12, -46, 3.6), (26, -56, 5.), (38, -66, 7.2), (46, -78, 9.2), (62, -88, 9.8), (78, -92, 10.4), (91, -92, 10.6)),
    station=P_((-100, 107, 1.7), (-101, 116, 1.6), (-95, 124.5, 1.5), (-83, 125, 1.5), (-76, 122, 1.45), (-73, 113.5, 1.4), large=2.6),
    jeux=P_((12, 82, 1.6), (28, 84, 1.6), (44, 82, 1.5), (56, 88, 1.4), (58, 104, 1.3), (54, 121, 1.2)),
    caravane=P_((50, 3, 3.), (56, 20, 2.8), (62, 36, 2.6), (62, 52, 2.2), (52, 66, 1.8), (44, 82, 1.5)))
ROUTES = [BOUCLE] + list(PISTES.values())
RUIS = Trace([(-132, 8, 0), (-120, -1, 0), (-108, -9, 0), (-97.2, -11, 0), (-86, -13, 0), (-74, -21, 0), (-60, -24, 0)], large=1.2); DRAIN = float(BOUCLE.ou(-97, -11)); YD = BOUCLE.en(DRAIN)[1] - 2.62   # buse sous la route
SPUR = (-33., 32., -132., 24.6)                                                                     # éperon du tunnel : x0, x1, bord sud, sommet
LAC = [(104, 134, 44, 25, .1), (92, 112, 15, 17, .5), (126, 122, 22, 20, -.4)]
# terrasses : rectangle, hauteur, largeur du raccord
PADS = dict(ecole=((-36, 119, 36, 180), 1.2, 9), station=((-112, 118, -50, 160), 1.5, 8), ferme=((-172, 28, -124, 92), 2.4, 8), bourg=((108, -30, 180, 70), 4., 10), hopital=((104, -156, 172, -106), 12.5, 12), scierie=((-160, -36, -124, -10), 3.2, 6), cabane=((-139, -85, -128, -72), 4.7, 6), camp=((-30, -78, 16, -50), 3.4, 9), gare=((-18, -184, 24, -162), 24.6, 5), jeux=((22, 84, 50, 102), 1.5, 6), chantier=((62, -34, 92, -8), 3.3, 7), caravane=((62, 34, 80, 52), 2.5, 6), radio=((34, -92, 54, -76), 9.4, 7), crypte=((160, 96, 172, 110), 4.6, 4))
def dlac(X, Z):
    d = np.full(np.shape(X), 9.)
    for x, z, a, b, r in LAC: c, s = math.cos(r), math.sin(r); u, v = (X - x) * c + (Z - z) * s, -(X - x) * s + (Z - z) * c; d = np.minimum(d, np.hypot(u / a, v / b))
    return d + .05 * np.sin(np.arctan2(Z - 130, X - 104) * 7 + 1)
def bord(X, Z): return (np.abs(X) ** 7 + np.abs(Z) ** 7) ** (1 / 7) + 3.4 * np.sin(X * .061 + 1.) * np.cos(Z * .057) + 1.6 * np.sin(X * .17 + Z * .13)
def dpistes(X, Z, sauf=()): return np.min([np.abs(T.pres(X, Z)[0]) - T.large for k, T in PISTES.items() if k not in sauf], 0)
def droute(X, Z): return np.abs(BOUCLE.pres(X, Z)[0])
def surface(X, Z):
    """Relief avant routes : vallée, éperon, terrasses, lac, bords."""
    y = 1.9 + .8 * np.sin(.021 * X + 1.) * np.cos(.026 * Z) + .55 * np.sin(.052 * X - .043 * Z + 2.) + .2 * np.sin(.13 * X + .4) * np.sin(.11 * Z) + .07 * np.sin(.37 * X + 1.7 * np.sin(.19 * Z)); y = y + 20. * s_(-58, -188, Z) + 1.6 * s_(30, 110, X) * (1 - s_(70, 105, Z)) * (1 - s_(-30, -70, Z))
    y = y + 7.6 * np.exp(-((X - 44) ** 2 + (Z + 84) ** 2) / 420.) + 3. * np.exp(-((X + 46) ** 2 + (Z + 62) ** 2) / 700.) + 2.2 * np.exp(-((X + 20) ** 2 + (Z - 84) ** 2) / 260.) + 2.4 * np.exp(-((X - 84) ** 2 + (Z - 52) ** 2) / 380.) + 6. * s_(158, 184, X) * s_(76, 92, Z) * (1 - s_(136, 158, Z)); y = y + 5. * np.exp(-((X + 160) ** 2 + (Z + 114) ** 2) / 190.)
    for r, h, w in PADS.values(): y = y + (h - y) * (1 - s_(0, w, drect(X, Z, r)))
    a, b, c, h = SPUR; k = s_(a - 5, a + 1, X + 1.5 * np.sin(Z * .3)) * (1 - s_(b - 1, b + 5, X + 1.5 * np.sin(Z * .27))) * s_(c, c - 9, Z + 1.6 * np.sin(X * .31)); y = y + (np.maximum(h + .35 * np.sin(X * .3) * np.sin(Z * .33) * s_(-160, -150, Z), y) - y) * k
    e = dlac(X, Z); y = y + (np.minimum(y, EAU - .85 + .5 * np.exp(-((e - .55) * 6) ** 2) * np.sin(X * .2)) - y) * (1 - s_(.84, 1.2, e)); r = bord(X, Z); y = y + 15.5 * s_(186.5, 196.5, r) + 5. * s_(196, 212, r); return y
def haut(X, Z, tranchee=True):
    """Hauteur du sol, routes creusées comprises. tranchee=False : dessus de l'éperon (couvercle du tunnel)."""
    X, Z = np.asarray(X, float), np.asarray(Z, float); y = surface(X, Z)
    if tranchee:
        e, h, u, d = RUIS.pres(X, Z); a = np.abs(e); bo = np.minimum(u, RUIS.L - u); lit = YD + .85 * (1 - s_(0, 26, bo)) + np.maximum(a - 1.3, 0) * .62; y = np.minimum(y, np.where(bo > .5, lit + 3. * (1 - s_(0, 8, bo)), 99))
    for k, T in PISTES.items():
        e, h, u, d = T.pres(X, Z); a = np.abs(e); fin = 0 if k in ('foret', 'montagne') else 1; q = h - .16 * (1 - s_(T.large, T.large + .9, a)); w = 1 - s_(T.large + .5, T.large + (3.2 if k not in ('foret', 'montagne') else 2.6), a); y = y + (q - y) * w
    e, h, u, d = BOUCLE.pres(X, Z); a = np.abs(e); q = h - .22 * (1 - s_(3.7, 4.9, a)) - .16 * np.exp(-((a - 5.9) / .7) ** 2); w = 1 - s_(6.2, 11.5, a)
    w = w * (1 - s_(PONT[0] - 1, PONT[0] + 4, u) * (1 - s_(PONT[1] - 4, PONT[1] + 1, u)))
    if tranchee:
        t = (u > TUNNEL[0] - 14) & (u < TUNNEL[1] + 14); k = s_(TUNNEL[0] - 14, TUNNEL[0] - 2, u) * (1 - s_(TUNNEL[1] + 2, TUNNEL[1] + 14, u)); coupe = q + np.maximum(a - 7.6, 0) * 3.2; y = np.where(t & (y > coupe), y + (coupe - y) * np.maximum(k, w), y); w = np.where(t, w * (1 - k) + k * (a < 7.6), w)
    else: return y
    y = y + (q - y) * w; e, h, u2, d2 = RUIS.pres(X, Z); a2 = np.abs(e); return np.where((a < 9) & (a2 < 7) & (np.abs(u - DRAIN) < 14), np.minimum(y, YD - .04 + np.maximum(a2 - 2.9, 0) * np.where(a < 5.6, 2.6, .9)), y)
# ── hauteurs lues sur le maillage, donc exactement sur le sol affiché ──
_n = round(2 * DEMI / PAS); _g = np.linspace(-DEMI, DEMI, _n + 1); _X, _Z = np.meshgrid(_g, _g, indexing='ij'); H = haut(_X, _Z); PASR = 2 * DEMI / _n
def Y(x, z):
    a, b = (np.asarray(x, float) + DEMI) / PASR, (np.asarray(z, float) + DEMI) / PASR; i, j = np.clip(np.floor(a).astype(int), 0, _n - 1), np.clip(np.floor(b).astype(int), 0, _n - 1); u, v = a - i, b - j; h0, h1, h2, h3 = H[i, j], H[i + 1, j], H[i, j + 1], H[i + 1, j + 1]
    r = np.where(u > v, h0 + (h1 - h0) * u + (h3 - h1) * v, h0 + (h2 - h0) * v + (h3 - h2) * u); return float(r) if np.ndim(r) == 0 else r
def pente(x, z, e=1.2): return math.hypot(Y(x + e, z) - Y(x - e, z), Y(x, z + e) - Y(x, z - e)) / (2 * e)
# ── zones de végétation ──
CHAMP = (-104., 18., -34., 80.)                                                                      # le maïs
CLAIR = [(-135, -78, 9), (-160, -102, 8), (-142, -23, 18), (44, -84, 13), (-8, -64, 26), (36, 93, 16), (77, -21, 18), (70, 43, 12), (165, 104, 14), (5, 12, 8), (-84, 138, 30), (142, -128, 34), (4, -173, 22)]
def bois(X, Z):
    """Densité d'arbres 0 à 1."""
    f = np.sin(X * .043 + 1.3 * np.sin(Z * .031 + .5)) * np.cos(Z * .039 - .6 * np.sin(X * .027)) + .35 * np.sin(X * .11 + Z * .09); d = .5 * s_(.05, .55, f); d = np.maximum(d, s_(-84, -100, X + 7 * np.sin(Z * .07)) * s_(4, -10, Z) * 1.); d = np.maximum(d, s_(166, 182, bord(X, Z))); d = np.maximum(d, .75 * s_(-96, -118, Z)); d = np.maximum(d, .85 * np.exp(-((X + 46) ** 2 + (Z + 66) ** 2) / 1500.)); d = np.maximum(d, .7 * np.exp(-((X - 96) ** 2 + (Z - 48) ** 2) / 500.)); d = np.maximum(d, .7 * np.exp(-((X - 30) ** 2 + (Z - 46) ** 2) / 600.))
    for x, z, r in CLAIR: d = d * s_(r * .8, r * 1.15, np.hypot(X - x, Z - z))
    for n in ('ecole', 'station', 'bourg', 'ferme', 'hopital'): d = d * s_(-2, 5, drect(X, Z, PADS[n][0]))
    d = np.maximum(d, .9 * s_(181, 185, bord(X, Z))); return d * s_(-1, 5, drect(X, Z, CHAMP)) * s_(1.02, 1.2, dlac(X, Z))
# ── couleurs du sol ──
_h = lambda c: np.array(coul(c), float)
_mx = lambda a, b, t: a + (b - a) * np.asarray(t, float)[..., None]
def bruit(X, Z): return .5 + .25 * np.sin(X * .55 + 1.9 * np.sin(Z * .43)) + .25 * np.sin(Z * .71 + 1.6 * np.sin(X * .37 + 2))
def neige(X, Z): return s_(-104, -122, Z + 4 * np.sin(X * .09) + 2. * np.sin(X * .27 + Z * .2))
def couleur(X, Z, ny):
    b = bruit(X, Z); c = np.zeros(np.shape(X) + (3,)) + _h('#56664a'); c = _mx(c, _h('#6f6d48'), .6 * b); c = _mx(c, _h('#3f5446'), .5 * (.5 + .5 * np.sin(X * .13 - Z * .21 + 2))); c = _mx(c, _h('#7a6a4a'), .6 * s_(.35, .8, np.sin(X * .09 + 2) * np.sin(Z * .11 + .6)))
    f = _mx(np.zeros(np.shape(X) + (3,)) + _h('#3f4238'), _h('#54433a'), b); c = _mx(c, f, s_(.25, .7, bois(X, Z))); ch = 1 - s_(-1, 1.5, drect(X, Z, CHAMP)); c = _mx(c, _h('#5a4636'), ch * .85)
    for r, k, t in ((PADS['ferme'][0], '#7a6248', .75), (PADS['station'][0], '#5f5a5c', .7), (PADS['scierie'][0], '#8a7050', .7), (PADS['camp'][0], '#66583f', .6), (PADS['chantier'][0], '#7d6a52', .8), (PADS['jeux'][0], '#7f7258', .6), (PADS['bourg'][0], '#5c5f4c', .5), (PADS['cabane'][0], '#5c4c3c', .5), (PADS['caravane'][0], '#6a5a44', .5), (PADS['ecole'][0], '#5e594c', .55)): c = _mx(c, _h(k), t * (1 - s_(-3, 2.5, drect(X, Z, r) + 2.4 * (b - .5))))
    e = dlac(X, Z); c = _mx(c, _h('#4a4038'), 1 - s_(1.02, 1.3, e)); c = _mx(c, _h('#1e1f1f'), 1 - s_(.9, 1.04, e)); r = np.abs(RUIS.pres(X, Z)[0]); c = _mx(c, _h('#352c26'), .9 * (1 - s_(1., 3.4, r)))
    n = neige(X, Z); c = _mx(c, _h('#c4cbdd') * (.86 + .16 * b)[..., None], n * s_(.55, .75, ny)); c = _mx(c, _h('#5c5964') * (.8 + .4 * b)[..., None], s_(.80, .64, ny)); p = dpistes(X, Z); c = _mx(c, _h('#6a5442'), (1 - s_(-.2, 1.6, p)) * (1 - .55 * n)); d = droute(X, Z); c = _mx(c, _h('#55504c'), .85 * (1 - s_(3.6, 6.2, d + (b - .5)))); return c
def matiere(X, Z, ny):
    q = np.full(np.shape(X), M['herbe']); q[bois(X, Z) > .6] = M['terre']; q[drect(X, Z, CHAMP) < .5] = M['terre']; q[neige(X, Z) > .5] = M['neige']; q[dpistes(X, Z) < .7] = M['terre']; q[droute(X, Z) < 5.4] = M['gravier']; q[dlac(X, Z) < 1.1] = M['terre']
    for n in ('ferme', 'scierie', 'camp', 'chantier', 'jeux'): q[drect(X, Z, PADS[n][0]) < 0] = M['terre']
    q[drect(X, Z, PADS['station'][0]) < 0] = M['gravier']; q[ny < .68] = M['roche']; return q
def apercu(f, points=(), rects=(), k=3):
    from PIL import Image, ImageDraw
    g = np.arange(-DEMI, DEMI, 1 / k); X, Z = np.meshgrid(g, g); h = Y(X, Z); a, b = np.gradient(h, 1 / k); ny = 1 / np.sqrt(1 + a * a + b * b); I = couleur(X, Z, ny) * np.clip(.95 + .5 * (a * .6 - b * .6), .3, 1.4)[..., None]; I[ny < .62] = I[ny < .62] * .5 + np.array((120, 30, 30)); I[droute(X, Z) < 3.25] = (40, 40, 46); I[dpistes(X, Z) < 0] = (150, 110, 70); I[(h < EAU)] = (30, 50, 80); I[(np.abs(h % 4) < .08)] *= .8; bo = bois(X, Z); m = (bo > .35) & ((np.round(X * k) + np.round(Z * k)) % 4 == 0); I[m] = (20, 70, 40)
    im = Image.fromarray(np.clip(I, 0, 255).astype('u1')); d = ImageDraw.Draw(im); T = lambda x, z: ((x + DEMI) * k, (z + DEMI) * k)
    for r in rects: d.rectangle([T(r[0], r[1]), T(r[2], r[3])], outline=(255, 230, 120))
    for x, z, t in points: u, v = T(x, z); d.ellipse([u - 2, v - 2, u + 2, v + 2], fill=(255, 60, 60)); d.text((u + 3, v - 5), t, fill=(255, 255, 255))
    im.save(f); return im
if __name__ == '__main__':
    import sys; y = BOUCLE.p[:, 2]; print('boucle', round(BOUCLE.L), 'm, pente max', round(float(np.abs(np.diff(y)).max() / BOUCLE.pas) * 100, 1), '%'); [print(k, round(T.L), 'm', round(float(np.abs(np.diff(T.p[:, 2])).max() / T.pas) * 100, 1), '%') for k, T in PISTES.items()]; print('sol', H.min(), H.max(), 'buse', YD, 'pont', PONT, 'tunnel', TUNNEL); apercu(sys.argv[1], [(x, z, n) for n, x, z in (('ecole', 0, 130), ('station', -90, 140), ('ferme', -150, 72), ('grange', -160, 44), ('cabane', -138, -78), ('scierie', -142, -23), ('bunker', -160, -106), ('hopital', 140, -135), ('gare', 4, -172), ('camp', -8, -64), ('radio', 44, -84), ('chantier', 77, -21), ('caravane', 71, 43), ('jeux', 36, 93), ('crypte', 166, 103))], [r for r, _, _ in PADS.values()] + [CHAMP])
