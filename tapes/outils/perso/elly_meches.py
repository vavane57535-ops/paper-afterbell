"""Tignasses d'Elly et de Frigy : un fond de cheveux de bonne forme sur tout le tour, recouvert de couches de mèches larges qui rebiquent.
Tout est pensé en (azimut, hauteur, rayon relatif) : 0 = devant, 90 = sa gauche, 180 = derrière."""
from uniformes import *
from calque import coussin as _coussin
def coussin(*a, **k):
    """Comme calque.coussin, mais chaque face garde sa propre lumière au bord : les pointes très fines ne virent plus au gris."""
    m = _coussin(*a, **k); m.n = nz(.45 * m.n + .55 * norm_l(m.v, m.f, False)); return m
class Tignasse:
    def __init__(t, p, Y, RX, RZ, CZ, col, enc, chaines, y0, y1, ep=5., reg=None, lisere=0.):
        """Y décroissant : demi-largeur, demi-profondeur et centre à chaque hauteur. chaines = [(nom, azimut)] ; y0..y1 : zone où les cheveux deviennent souples."""
        t.p, t.Y, t.RX, t.RZ, t.CZ, t.col, t.enc, t.ep, t.lis = p, *[np.array(q, float) for q in (Y, RX, RZ, CZ)], col, enc, ep, lisere; t.C = []
        for n, a in chaines: t.C.append((p.chaine('m_' + n, [t.pos(a, y0 + (y1 - y0) * u, 1.0 + .06 * u) for u in (0, .5, 1)], 2, 'tete', **{**dict(raide=125, amorti=8, max=.28, poids=.35), **(reg or {})}), a))
        noms = ['tete'] + [o for c in t.C for o in c[0]]
        def W(v):
            k = ss(y0, y1, v[:, 1]) * .92; b = ss(.30, .95, (y0 - v[:, 1]) / (y0 - y1)); az = np.degrees(np.arctan2(v[:, 0], v[:, 2] - np.interp(-v[:, 1], -t.Y, t.CZ))); w = np.zeros((len(v), len(noms))); g = np.stack([np.exp(-((((az - a) + 180) % 360 - 180) / 26) ** 2) for _, a in t.C], 1) + 1e-6; m = np.sort(g, 1)[:, -2][:, None]; g = np.where(g >= m, g, 0); g /= g.sum(1, keepdims=True)
            w[:, 0] = 1 - k + 1e-9
            for i in range(len(t.C)): w[:, 1 + 2 * i] = k * g[:, i] * (1 - b); w[:, 2 + 2 * i] = k * g[:, i] * b
            return w
        t.att = Libre(noms, W)
    def pos(t, az, y, r=1.):
        a = math.radians(az); f = lambda K: np.interp(-y, -t.Y, K); return V3(math.sin(a) * f(t.RX) * r, y, f(t.CZ) + math.cos(a) * f(t.RZ) * r)
    def fond(t, k=.95, avant=.03, n=20, anneaux=12, peint=None, **q):
        H = t.Y[0] - t.Y[-1]; m = tuyau('fond', [(0, t.Y[0], 0), (0, t.Y[-1], 0)], [((t.Y[0] - y) / H, a * k, b * k, 0, c) for y, a, b, c in zip(t.Y, t.RX, t.RZ, t.CZ)], peint or t.col, t.att, n=n, anneaux=anneaux, net=.3, **q)
        z = (lambda y: avant(y)) if callable(avant) else (lambda y: avant); m.v[:, 2] = np.minimum(m.v[:, 2], z(m.v[:, 1])); m.n = norm_l(m.v, m.f); t.p.plus(m); return m
    def meche(t, az, y0, y1, w, sens=0., flip=.2, lift=.015, r0=.94, n=9, c=6, ep=.30, plis=1, larg=(.45, .95, 1., .66, 0), lame_=None, plume=.8, nom='meche'):
        """Une mèche plaquée puis retroussée : azimut, haut, bas, demi-largeur ; sens : dérive en degrés vers la pointe ; flip : écartement ; lift : remontée de la pointe."""
        P = [t.pos(az, y0, r0), t.pos(az + sens * .08, y0 + (y1 - y0) * .32, 1.02), t.pos(az + sens * .32, y0 + (y1 - y0) * .70, 1.05), t.pos(az + sens * .68, y1, 1.07 + flip * .36), t.pos(az + sens * 1.15, y1 + lift, 1.08 + flip)]
        e = t.ep
        def peint(k): k.fond(t.col); [k.trait([(a, .10), (a + (90 - a) * .22, .5), (90 + (a - 90) * .35, .86)], x * e, t.enc, (.05, 1, .15)) for a, x in ((58, 1.), (120, .8))[:plis]]; [k.trait([(a, .16), (a, .6), (a + (90 - a) * .1, .985)], t.lis, t.enc, (.1, 1, 1)) for a in (4, 176) if t.lis]
        m = lame(nom, P, [q * w for q in larg], ep, ('c', V3(0, (y0 + y1) / 2, np.interp(-(y0 + y1) / 2, -t.Y, t.CZ))), peint if plis else t.col, t.att, n=n, c=c, feuille='meche%d' % plis, plume=plume); m.taille = (.12, .24); t.p.M.append(m); return m
def anneau(t, y0, y1, az, w, sens, flip, lift, alea=0., graine=1, **k):
    """Une couche : mêmes hauteurs, azimuts donnés, petites irrégularités."""
    r = np.random.default_rng(graine)
    for i, a in enumerate(az): s = sens * (1 if i % 2 else -1) if np.isscalar(sens) else sens[i]; t.meche(a + r.uniform(-4, 4) * bool(alea), y0 + r.uniform(-1, 1) * alea * .4, y1 + r.uniform(-1, 1) * alea, w * r.uniform(.88, 1.14), s, flip * r.uniform(.6, 1.35), lift * r.uniform(.5, 1.5), **k)
