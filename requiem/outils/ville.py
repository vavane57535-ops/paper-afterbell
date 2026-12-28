"""La ville en ruine, de papier et d'encre, sous un crépuscule de cendre. L'avenue monte du sud (débarquement) vers la grande place au nord,
où un cratère attend. Rues, hôtel éventré qu'on traverse, toits, terrasses et passerelle : tout est praticable.
Couches : cendre (crépuscule), projecteurs, rouge, aube."""
import sys; from foret_mobilier import *; from foret_mobilier import _g
m = Monde('ville', 5.5, couches=('cendre', 'projecteurs', 'rouge', 'aube'), ciel={'cendre': (('#4a4684', .19), ('#d0607a', .13), ('#1a1220', .02)), 'projecteurs': (('#0e1428', .02), ('#1a2038', .02), ('#000000', .0)), 'rouge': (('#5a0c1e', .12), ('#d02a44', .16), ('#1a0206', .02)), 'aube': (('#b8c4e8', .42), ('#f0dcd6', .40), ('#3a3a4a', .06))}, volume=(3.6, 2.8), nav=.4); P = Mobilier(m); g = np.random.default_rng(1230)
def s_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
X0, X1, Z0, Z1 = -46., 46., -54., 82.; CR = (0., -20.); RP = 21.; TER = 5.5
MONTS = [(-5.6, 41, 2.6, 1.5), (4.5, 55, 2.4, .9), (-6, 66, 2., .5), (12, 2, 3.2, 1.3), (-13, -33, 3.6, 1.6), (15, -36, 4., 1.8), (-17, 6, 3., 1.2), (6.4, 12.4, 2.6, 1.1), (-6.6, 14, 2.2, .8)]
def haut(X, Z):
    X, Z = np.asarray(X, float), np.asarray(Z, float); r = np.hypot(X - CR[0], Z - CR[1]); y = .05 * np.sin(X * .7 + 1.) * np.cos(Z * .53) + .03 * np.sin(X * 1.9 - Z * 1.3); y = y - 3.4 * (1 - s_(2.5, 7.2, r)) + .85 * np.exp(-((r - 8.2) / 1.3) ** 2) * (.7 + .3 * np.sin(np.arctan2(Z - CR[1], X) * 7))
    for a, b, t, h in MONTS: y = y + h * np.exp(-((X - a) ** 2 + (Z - b) ** 2) / (t * t * .5))
    return y
Y = lambda x, z: float(haut(x, z))
FENTES = [[(0, -13), (1.4, -8), (-.6, -3), (1.2, 3), (.2, 10)], [(4, -14), (9, -9), (12, -7), (17, -2)], [(-4, -14), (-8, -8), (-14, -5), (-18, 1)], [(6.5, -21), (13, -22), (20, -26)], [(-6.5, -21), (-12, -24), (-20, -23)], [(1, 20), (-1.4, 28), (.8, 38), (-.6, 50)]]
def dseg(X, Z, L):
    d = np.full(np.shape(X), 99.)
    for (a, b), (c, e) in zip(L[:-1], L[1:]): u, v = c - a, e - b; t = np.clip(((X - a) * u + (Z - b) * v) / (u * u + v * v), 0, 1); d = np.minimum(d, np.hypot(X - a - t * u, Z - b - t * v))
    return d
def couleur(X, Z, ny):
    h = lambda c: np.array(coul(c), float); mx = lambda a, b, t: a + (b - a) * np.asarray(t, float)[..., None]; r = np.hypot(X - CR[0], Z - CR[1]); c = np.zeros(X.shape + (3,)) + h('#77717f'); pl = (Z < 7) & (Z > -36) & (np.abs(X) < 22.4)
    c = mx(c, h('#c4b4b4'), pl * (.8 + .2 * (np.sin(r * 2.1) > .3))); c = mx(c, h('#8f7f92'), pl * (np.abs((r + .2) % 5. - 2.5) < .35) * .8); c = mx(c, h('#e6dfe0'), (np.abs(X) < .14) * ((Z % 4.4) < 2.4) * (Z > 9) * .85); c = mx(c, h('#a59aa4'), (np.abs(X) > 7) * (Z > 8) * .9)
    c = mx(c, h('#ded6d8'), .5 * s_(.45, .9, np.sin(X * .6 + 2 * np.sin(Z * .31)) * np.sin(Z * .44 + 1.3))); c = mx(c, h('#2a1c2c'), 1 - s_(3., 9.5, r)); d = np.min([dseg(X, Z, L) for L in FENTES], 0); c = mx(c, h('#1c1220'), 1 - s_(.12, .34, d + .1 * np.sin(X * 4) * np.sin(Z * 3.6))); return c
def matiere(X, Z, ny): q = np.full(X.shape, M['asphalte']); q[(Z < 7) & (np.abs(X) < 22.4)] = M['pierre']; q[np.hypot(X - CR[0], Z - CR[1]) < 7.5] = M['encre']; q[(np.abs(X) > 7) & (Z > 8)] = M['dalle']; return q
XS, ZS = (-46, -10, 10, 46), (-54, -30, -8, 20, 48, 82)
[m.zone(f'{"abcde"[j]}{i}', (XS[i], -4, ZS[j]), (XS[i + 1], 34, ZS[j + 1]), ext=True) for j in range(5) for i in range(3)]; m.zone('hotel', (-24, 0, 20.5), (-10, 10.8, 43)); ZI = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = ZI[n]; return m.fixe
m.terrain(X0, Z0, X1, Z1, haut, 1., matiere, couleur, 5.)
# ── façades ──
PAP, ENC, BR_ = '#efe6ea', '#140c18', '#ff2a44'
def vitres(F, o, u, L, y0, y1, col, graine, allume=.06, pas=2.4, et=3.4, bas=1):
    """Fenêtres d'une façade : o coin bas gauche vu de dehors, u direction unitaire (x, z), normale à gauche tournée vers dehors."""
    q = _g(graine); n = np.array([-u[1], u[0]], float); nb = int((L - .8) / pas); d0 = (L - nb * pas) / 2; ne = int((y1 - y0) / et)
    def quad(d, y, l, h, e, mat, c, lu=0): a = np.array(o) + np.array(u) * (d - l / 2) + n * e; b = a + np.array(u) * l; F.quad((a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + h, b[1]), (a[0], y + h, a[1]), mat, c, lueur=lu)
    for j in range(ne):
        y = y0 + j * et
        for i in range(nb):
            d = d0 + pas * (i + .5); k = q.random()
            if j == 0 and bas: quad(d, y + .25, pas - .3, 2.5, .02, 'bois', nuance(col, .55)); quad(d, y + .4, pas - .6, 1.9, .05, 'glace', '#100e20'); continue
            quad(d, y + .82, 1.5, 1.9, .02, 'pierre', nuance(col, 1.3)); lu = k < allume; quad(d, y + .92, 1.26, 1.7, .04, 'uni' if lu else 'glace', '#ffb060' if lu else ('#15132a' if k < .8 else '#2a2038'), .9 if lu else 0)
            if not lu: c = np.array(o) + np.array(u) * d + n * .06; quad(d, y + 1.72, 1.26, .07, .06, 'bois', nuance(col, 1.25)); k > .55 and quad(d + .02, y + .92, .07, 1.7, .06, 'bois', nuance(col, 1.25))
            if k > .86: a = np.array(o) + np.array(u) * d + n * .07; F.mail([(a[0] - u[0] * .5, y + 1.9, a[1] - u[1] * .5), (a[0] + u[0] * .3, y + 2.5, a[1] + u[1] * .3), (a[0] + u[0] * .12, y + 1.1, a[1] + u[1] * .12)], [(0, 2, 1), (0, 1, 2)], 'papier', PAP, lisse=False)
def dechire(F, a, b, y, h, graine, col=PAP, e=.03, n=None):
    """Bord de papier déchiré, blanc, le long de ab à la hauteur y."""
    q = _g(graine); a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = n or max(4, int(L / .55)); V = []; nn = np.array([-(b - a)[1], (b - a)[0]]) / L * e
    for i in range(n + 1): p = a + (b - a) * i / n + nn; V += [(p[0], y - .06, p[1]), (p[0], y + h * q.uniform(.15, 1.) * (1 if i % 2 else .5), p[1])]
    F.mail(V, [t for i in range(n) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1), (2 * i, 2 * i + 3, 2 * i + 2), (2 * i, 2 * i + 1, 2 * i + 3))], 'papier', col, lisse=False)
def creneaux(F, a, b, y, hm, graine, col, mat, ep=.34):
    """Haut de façade arraché : pans dentelés, embrasures vides, fers tordus."""
    q = _g(graine); a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); r = -math.degrees(math.atan2((b - a)[1], (b - a)[0])); n = max(5, int(L / .9)); hh = np.abs(np.convolve(np.cumsum(q.normal(0, .62, n + 3)), [.25, .5, .25], 'valid'))[:n + 1] % hm + q.uniform(0, .5, n + 1); hh = np.minimum(hh, hm)
    with F.la((a[0], y, a[1]), (0, r, 0)):
        k = 0
        while k < n:
            e = min(n, k + int(q.integers(3, 7))); top = [(L * (i + (q.uniform(-.3, .3) if k < i < e else 0)) / n, max(.2, hh[i])) for i in range(k, e + 1)]; F.prisme([(L * e / n, 0)] + top[::-1] + [(L * k / n, 0)] if False else [(L * k / n, -.05), (L * e / n, -.05)] + top[::-1], ep, mat, nuance(col, q.uniform(.9, 1.06)), 'z')
            for i in range(k + 1, e):
                if hh[i] > 1.7 and hh[i - 1] > 1.2: x = L * i / n; [F.quad((x - .42, .5, s * (ep / 2 + .012)), (x + .42, .5, s * (ep / 2 + .012)), (x + .42, 1.35, s * (ep / 2 + .012)), (x - .42, 1.35, s * (ep / 2 + .012)), 'glace', '#120f24', double=True) for s in (-1, 1)]; break
            k = e
        [F.tube([(x, max(.2, float(np.interp(x / L * n, range(n + 1), hh))) - .15, 0), (x + q.uniform(-.2, .2), float(np.interp(x / L * n, range(n + 1), hh)) + .5, q.uniform(-.2, .2)), (x + q.uniform(-.6, .6), float(np.interp(x / L * n, range(n + 1), hh)) + q.uniform(.7, 1.3), q.uniform(-.5, .5))], .022, 4, 'metal', '#5a3a3a') for x in q.uniform(.3, L - .3, max(1, int(L / 3)))]
def immeuble(x0, z0, x1, z1, h, col, faces='sn', mat='brique', graine=0, casse=3., allume=.05, y0=0., toit=True, bas=1, bloc=True):
    """Bloc plein ; faces : façades détaillées (n, s, e, o)."""
    m.z = m._zone(((x0 + x1) / 2 if abs(x0 + x1) > 20 else x0, 2, (z0 + z1) / 2)); F = m.fixe; f = dict(s=((x0, z1), (1, 0), x1 - x0), n=((x1, z0), (-1, 0), x1 - x0), e=((x1, z1), (0, -1), z1 - z0), o=((x0, z0), (0, 1), z1 - z0))
    for k in 'snoe':
        o, u, L = f[k]; m.pan((o[0], y0, o[1]), (u[0] * L, 0, u[1] * L), (0, h - y0, 0), mat, col, solide=False)
        if k in faces: vitres(F, o, u, L, y0, h, col, graine + ord(k), allume, bas=bas); e = (o[0] + u[0] * L, o[1] + u[1] * L); [F.boite(((o[0] + e[0]) / 2, y, (o[1] + e[1]) / 2), (abs(u[0]) * L + .24, .2, abs(u[1]) * L + .24), 'pierre', nuance(col, 1.22), 0) for y in ((y0 + 3.3, h - .1) if h - y0 > 5 else (h - .1,))]
        if k in faces and casse: e = (o[0] + u[0] * L, o[1] + u[1] * L); creneaux(F, o, e, h, casse, graine * 3 + ord(k), col, mat); dechire(F, o, e, h - .1, .8, graine + ord(k), e=.2)
    if toit: m.pan((x0, h, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), 'beton', '#8a8290', solide=False)
    bloc and m.bloc(((x0 + x1) / 2, h / 2, (z0 + z1) / 2), (x1 - x0, h, z1 - z0))
def bloc(F, c, t, mat, col, r=None, b=.03, solide=True, **k): F.boite(c, t, mat, col, b, r, **k); solide and m.bloc(c, t, r)
def dalle(c, t, r, col='#a79eac', mat='beton'):
    """Dalle tombée, praticable, bord de papier déchiré et fers tordus."""
    m.z = m._zone(np.array(c, float)); F = m.fixe; F.boite(c, t, mat, col, .03, r, decoupe=2.2); m.bloc(c, t, r)
    with F.la(c, r): q = _g(int(abs(c[0] * 7 + c[2] * 3))); [F.tube([(s * t[0] / 2, 0, z), (s * (t[0] / 2 + q.uniform(.3, .9)), q.uniform(-.4, .3), z + q.uniform(-.2, .2))], .022, 4, 'metal', '#6a4038') for s in (-1, 1) for z in np.linspace(-t[2] * .4, t[2] * .4, max(2, int(t[2] / .8)))]
def rampe(a, b, l, ep=.4, **k):
    """Plan incliné de a à b (bords hauts du dessus), largeur l."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; H = math.hypot(d[0], d[2]); L = np.linalg.norm(d); ry = -math.degrees(math.atan2(d[2], d[0])); rz = math.degrees(math.atan2(d[1], H)); R = rot3((0, ry, 0)) @ rot3((0, 0, rz)); c = (a + b) / 2 - R @ np.array([0, ep / 2, 0])
    m.z = m._zone(np.array(c, float) + [0, 1, 0]); F = m.fixe; col = k.get('col', '#a79eac'); q = _g(int(abs(a[0] * 7 + b[2] * 5)))
    F.pile.append((R, c)); F.boite((0, 0, 0), (L, ep, l), k.get('mat', 'beton'), col, .03, decoupe=2.); [F.boite((x, ep / 2 + .012, 0), (.07, .02, l - .2), 'uni', PAP, 0) for x in np.arange(-L / 2 + 1, L / 2, 2.4)] if k.get('traits') else None; [F.tube([(s * L / 2, 0, z), (s * (L / 2 + q.uniform(.3, .8)), q.uniform(-.4, .3), z)], .022, 4, 'metal', '#6a4038') for s in (-1, 1) for z in np.linspace(-l * .4, l * .4, max(2, int(l / .7)))]; F.pile.pop(); m.solides.append((c, np.array([L, ep, l]) / 2, R))
def veine(F, pts, r=.14, n=6): Q = np.array(pts, float); R = np.linspace(r, r * .25, len(Q)); F.tube([tuple(p) for p in Q], list(R), n, 'encre', ENC); F.tube([tuple(p + [0, r * .6, 0]) for p in Q], list(R * .3), 4, 'uni', BR_, lueur=.75)
# ── meubles ──
@meuble(None, portee=70.)
def gravats(n=20, t=1.6, graine=0, col='#9a8f9c'):
    F = Forme(); q = _g(graine)
    for i in range(n): a, r = q.uniform(0, 6.28), t * math.sqrt(q.random()); k = q.uniform(.14, .6); F.boite((math.cos(a) * r, k * .3 + .3 * max(0, 1 - r / t), math.sin(a) * r), (k * 1.3, k * .7, k), ('beton', 'brique', 'platre')[i % 3], nuance((col, '#a5677a', '#d8cdd6')[i % 3], q.uniform(.75, 1.1)), 0, (q.uniform(-35, 35), q.uniform(0, 90), q.uniform(-35, 35)))
    return F
@meuble(None, False, True, portee=45.)
def papiers(n=14, graine=0, t=1.8):
    F = Forme(); q = _g(graine)
    for i in range(n):
        a, r = q.uniform(0, 6.28), t * math.sqrt(q.random()); l, w = q.uniform(.12, .22), q.uniform(.09, .15)
        with F.la((math.cos(a) * r, .05 + .02 * q.random(), math.sin(a) * r), (q.uniform(-14, 14), q.uniform(0, 360), q.uniform(-14, 14))): F.brut([(-w, 0, -l), (w, 0, -l), (w, .03, l), (-w, 0, l)], [(0, 1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 3, 2), (0, 2, 1)], 'papier', nuance('#ffffff', q.uniform(.7, 1.)))
    return F
@meuble('propre', portee=110.)
def camion(col='#4d5a4a'):
    F = Forme(); F.boite((0, 1.1, 2.5), (2.2, 1.5, 1.7), 'metal_peint', col, .08); F.boite((0, 2.05, 2.3), (2.1, .7, 1.2), 'metal_peint', nuance(col, .92), .08); F.boite((0, 2.1, 2.92), (1.8, .5, .06), 'glace', '#1a1e30', .01, (-8, 0, 0)); F.boite((0, .8, -.9), (2.3, .3, 5.), 'metal_peint', nuance(col, .7), .03)
    F.mail([(math.cos(a) * 1.18, 1. + (math.sin(a) * 1.5 if 0 < i < 8 else 0), z) for z in (-3.35, 1.45) for i, a in enumerate(np.linspace(0, math.pi, 9))], [t for i in range(8) for t in ((i, i + 1, i + 10), (i, i + 10, i + 9))], 'tissu', '#6a6e58', lisse=True); F.boite((0, 1.6, 1.44), (2.2, 1.6, .04), 'tissu', '#55593f', 0)
    [(F.cyl((s * .95, .5, z), (s * 1.2, .5, z), .5, n=14, mat='plastique', col='#1d1b26'), F.cyl((s * 1.2, .5, z), (s * 1.23, .5, z), .22, n=10, mat='metal', col='#8a879a')) for s in (-1, 1) for z in (2.5, -1., -2.4)]; [F.boite((s * .8, 1.2, 3.37), (.3, .24, .05), 'uni', '#fff4d8', .02, lueur=.9) for s in (-1, 1)]; F.boite((0, .55, 3.4), (2.2, .24, .16), 'metal', '#3a3848', .03); F.solide((0, 1.2, -.3), (2.3, 2.4, 7.)); return F
@meuble('propre', portee=80.)
def sacs(l=2.4, graine=0):
    F = Forme(); q = _g(graine); [F.boule((x + (.18 if j % 2 else 0), .14 + j * .24, q.uniform(-.05, .05)), (.27, .15, .2), 7, 'tissu', nuance('#a59a7c', q.uniform(.85, 1.1))) for j in range(4) for x in np.arange(-l / 2 + .2, l / 2 - .1 * j, .46)]; F.solide((0, .5, 0), (l, 1., .5)); return F
@meuble('propre', portee=130.)
def projecteur(h=3.4, allume=0):
    """Grand projecteur militaire sur trépied, faisceau vers +z."""
    F = Forme(); [F.tube([(0, h - .8, 0), (math.cos(a) * .9, 0, math.sin(a) * .9)], .05, 6, 'metal_peint', '#4a5148') for a in (.5, 2.6, 4.7)]; F.cyl((0, h - 1.1, 0), (0, h - .5, 0), .09, n=9, mat='metal', col='#77748a'); F.cyl((0, h, -.42), (0, h, .3), .5, .66, 18, 'metal_peint', '#4a5148'); F.cyl((0, h, .3), (0, h, .36), .7, n=20, mat='metal', col='#8a879a'); F.cyl((0, h, .36), (0, h, .38), .6, n=20, mat='uni' if allume else 'glace', col='#fffbe8' if allume else '#3a405c', lueur=1. if allume else 0); [F.boite((x, h, .4), (.04, 1.1, .03), 'metal', '#5a5870', 0) for x in (-.25, .25)]; F.boite((.0, .35, -.9), (.7, .55, .5), 'metal_peint', '#5a6250', .03); F.solide((0, .9, 0), (.9, 1.8, .9)); return F
@meuble('propre', portee=110.)
def bus_renverse(col='#b98a3f'):
    F = Forme()
    with F.la((0, 1.25, 0), (0, 0, 86)): F.boite((0, 0, 0), (2.7, 2.5, 9.), 'metal_peint', col, .12, decoupe=2.4); [F.boite((s * 1.36, .35, z), (.02, .9, 1.1), 'glace', '#1a1a2e', 0) for s in (-1, 1) for z in np.arange(-3.6, 4, 1.35)]; F.boite((0, .3, 4.52), (2.2, 1.2, .03), 'glace', '#1a1a2e', 0); F.boite((0, -1.27, 0), (2.4, .1, 8.6), 'metal', '#3a3445', 0); [F.cyl((s * 1.0, -1.1, z), (s * 1.36, -1.1, z), .46, n=12, mat='plastique', col='#1d1b26') for s in (-1, 1) for z in (-2.9, 2.9)]
    F.solide((0, 1.3, 0), (2.7, 2.6, 9.)); return F
@meuble('propre', portee=130.)
def feu_rouge(h=4.6): F = Forme(); F.tube([(0, 0, 0), (.1, h * .6, 0), (.5, h, .1), (2.2, h + .1, .1)], [.09, .08, .06, .05], 8, 'metal_peint', '#3a3848'); F.boite((2.1, h - .45, .1), (.32, .95, .24), 'plastique', '#1d1b26', .03); [F.boule((2.1, h - .16 - i * .29, .23), .1, 9, 'uni', c, lueur=l) for i, (c, l) in enumerate((('#ff3a3a', .9), ('#5a4a2a', 0), ('#2a4a3a', 0)))]; F.solide((0, 1.2, 0), (.24, 2.4, .24)); return F
@meuble('propre', portee=140.)
def cadre_ecran(l=7., h=4.): F = Forme(); F.boite((0, 0, 0), (l + .5, h + .5, .4), 'metal_peint', '#1d1b26', .05); F.boite((0, 0, .21), (l, h, .03), 'uni', '#0c0a14', 0); [F.boite((x, -h / 2 - 1.1, -.1), (.22, 2., .22), 'metal', '#5a5870', 0) for x in (-l * .3, l * .3)]; F.solide((0, 0, 0), (l + .5, h + .5, .4)); return F
@meuble(None, False, portee=160.)
def image_ecran(img='mire', l=7., h=4.): F = Forme(); F.panneau_image((0, 0, .24), l, h, img, None, .9); return F
@meuble(None, portee=160.)
def bras_seg(ray=.62, bout=.72, graine=0):
    """Segment de bras géant, long de 1 (étiré par le script le long de +z), peau d'encre fissurée de braise."""
    F = Forme(); T = np.linspace(0, 1, 7); q = _g(graine); K = np.array([1.12, 1.2, .98, .84, .8, .86, 1.]) * (1 + (bout - 1) * T); F.tube([(q.uniform(-.03, .03) * (0 < t < 1), q.uniform(-.03, .03) * (0 < t < 1), t) for t in T], list(ray * K), 9, 'encre', '#1a0c18'); return F
@meuble(None, portee=160.)
def bras_fente(ray=.62, bout=.72, graine=0):
    F = Forme(); q = _g(graine + 40)
    for a in (.2, 1.5, 2.7, 3.9, 5.2):
        V = []
        for i, t in enumerate(np.linspace(.03, .97, 9)): k = ray * np.interp(t, np.linspace(0, 1, 7), [1.12, 1.2, .98, .84, .8, .86, 1.]) * (1 + (bout - 1) * t) * 1.015; b = a + (.16 if i % 2 else -.16) * q.uniform(.5, 1.4); e = .075 * (1 if 0 < i < 8 else .1); V += [(math.cos(b - e) * k, math.sin(b - e) * k, t), (math.cos(b + e) * k, math.sin(b + e) * k, t)]
        F.mail(V, [t for i in range(8) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2), (2 * i, 2 * i + 3, 2 * i + 1), (2 * i, 2 * i + 2, 2 * i + 3))], 'uni', '#ff3048', lisse=False, lueur=1.)
    return F
@meuble(None, portee=160.)
def bras_epine(h=1.5): F = Forme(); F.tube([(0, -.2, 0), (0, h * .5, -.12), (0, h, -.5)], [.24, .15, .005], 6, 'encre', '#1a0c18'); F.tube([(0, h * .45, -.1), (0, h * .8, -.3), (0, h * 1.02, -.52)], [.12, .09, .004], 5, 'uni', '#ff3a50', lueur=.9); return F
@meuble(None, portee=160.)
def coude_geant(r=.78): F = Forme(); F.boule((0, 0, 0), (r, r, r), 12, 'encre', '#1a0c18', bruit=.1, graine=2); [F.tube([(math.cos(a) * r * .6, math.sin(a) * r * .6, -.1), (math.cos(a) * r * 1.1, math.sin(a) * r * 1.1, -.3), (math.cos(a) * r * 1.7, math.sin(a) * r * 1.7, -.9)], [.2, .13, .004], 5, 'uni', '#ff3a50', lueur=.8) for a in (.6, 1.6, 2.6)]; return F
@meuble(None, portee=160.)
def main_geante(ouverte=1):
    """Main d'encre de 4 m : paume vers -y, doigts vers +z, griffes rouges."""
    F = Forme(); C = '#1a0c18'; F.boule((0, 0, .55), (.92, .42, 1.0), 13, 'encre', C, bruit=.07, graine=4); F.mail([(-.34, -.44, .35), (.34, -.44, .35), (0, -.46, 1.1)], [(0, 1, 2), (0, 2, 1)], 'uni', '#ff3048', lueur=1.)
    for i, x in enumerate((-.66, -.24, .22, .64)):
        L = (1.5, 1.85, 1.8, 1.45)[i]; dx = x * (.7 if ouverte else .25); y = (.35, -.2, -.75) if ouverte else (.25, -.5, -1.3); Q = [(x, 0, 1.2), (x + dx * .4, y[0], 1.2 + L * .42), (x + dx * .8, y[1], 1.2 + L * .8)]; F.tube(Q, [.27, .23, .17], 7, 'encre', C); [F.boule(p, .25, 7, 'encre', C) for p in Q[1:]]; F.tube([Q[2], (x + dx, y[1] - .28, 1.2 + L * 1.08), (x + dx * 1.15, y[2], 1.2 + L * 1.3)], [.18, .12, .004], 6, 'uni', '#ff3a50', lueur=.85)
    F.tube([(.75, 0, .4), (1.35, .1, .8), (1.7, -.3, 1.3)], [.3, .24, .17], 7, 'encre', C); F.tube([(1.7, -.3, 1.3), (1.82, -.55, 1.6), (1.8, -.95, 1.85)], [.18, .11, .004], 6, 'uni', '#ff3a50', lueur=.85); return F
@meuble(None, portee=90.)
def fusil_lumiere(): F = Forme(); F.boite((0, 0, 0), (.07, .1, .5), 'metal_peint', '#4a5148', .015); F.cyl((0, .02, .25), (0, .02, .62), .022, n=8, mat='metal', col='#8a879a'); F.boite((0, -.12, -.08), (.05, .16, .07), 'plastique', '#1d1b26', .01); F.boite((0, -.03, -.36), (.05, .13, .24), 'plastique', '#1d1b26', .02); F.cyl((0, .02, .6), (0, .02, .68), .036, n=9, mat='uni', col='#fff6c8', lueur=1.); F.boite((0, .085, .02), (.03, .05, .16), 'uni', '#8fe8ff', .008, lueur=.7); return F
@meuble(None, portee=90.)
def caisse_lumiere(): F = Forme(); F.boite((0, .22, 0), (.9, .42, .55), 'metal_peint', '#5a6250', .03); F.boite((0, .46, 0), (.94, .07, .59), 'metal_peint', '#4a5148', .02); [F.boite((x, .24, .285), (.2, .16, .02), 'uni', '#fff0b0', .005, lueur=.9) for x in (-.26, .26)]; F.boite((0, .24, .285), (.12, .1, .03), 'metal', '#c9c5d3', .01); return F
@meuble(None, portee=80.)
def collier_geant():
    """Le collier de la Final Form : l'anneau, la pointe rouge."""
    F = Forme(); F.tube([(math.cos(a) * .62, 0, math.sin(a) * .54) for a in np.linspace(0, 2 * math.pi, 29)], .085, 8, 'metal', '#2a0e1c', bouts=False); [F.boule((math.cos(a) * .62, 0, math.sin(a) * .54), .12, 7, 'metal', '#8a2038') for a in np.arange(0, 6.2, .5236)]; F.prisme([(-.34, .02), (.34, .02), (0, -.74)], .16, 'uni', '#ff1f3a', 'z', lueur=1.) if False else None
    with F.la((0, -.12, .62)): F.prisme([(-.36, .04), (.36, .04), (0, -.72)], .16, 'uni', '#ff1f3a', 'z', lueur=1.); F.prisme([(-.14, -.06), (.14, -.06), (0, -.38)], .19, 'uni', '#fff0ea', 'z', lueur=1.)
    return F
@meuble(None, portee=60.)
def eclat_collier(k=0): F = Forme(); F.prisme(([(-.2, 0), (.24, .06), (.05, -.42)], [(-.12, .1), (.2, .02), (.0, -.26)], [(-.24, -.02), (.06, .14), (.14, -.18)])[k], .12, 'uni', '#ff2a44', 'z', lueur=.9); return F
@meuble(None, portee=60.)
def patins():
    """Une paire de patins posée côte à côte."""
    F = Forme()
    for x, r in ((-.09, 4), (.1, -14)):
        with F.la((x, 0, 0), (0, r, 0)): F.boite((0, .1, .02), (.08, .05, .26), 'cuir', '#f4eef6', .02); F.boite((0, .19, -.06), (.085, .17, .11), 'cuir', '#f4eef6', .025); F.boite((0, .255, -.06), (.09, .03, .115), 'cuir', '#5a7ae0', .008); F.boite((0, .068, .02), (.05, .02, .27), 'metal', '#8a879a', .004); [F.cyl((s * .035 - .012, .032, z), (s * .035 + .012, .032, z), .032, n=10, mat='plastique', col='#5a7ae0') for s in (-1, 1) for z in (-.07, .1)]; [F.boite((0, .13 + i * .035, .045 - i * .02), (.05, .008, .01), 'tissu', '#5a7ae0', 0) for i in range(4)]
    return F
@meuble(None, portee=60.)
def bouquet(): F = Forme(); q = _g(3); [(F.tube([(0, .02, 0), (math.cos(a) * r * .6, .03, .16 + r * .2), (math.cos(a) * r, .06 + .04 * (i % 2), .34 + math.sin(a) * r * .5)], .006, 4, 'feuille', '#4a6a50'), F.boule((math.cos(a) * r, .07 + .04 * (i % 2), .34 + math.sin(a) * r * .5), (.045, .035, .045), 7, 'papier', ('#ffffff', '#cfe0ff', '#5a7ae0')[i % 3])) for i, (a, r) in enumerate(zip(np.arange(9) * 2.4, np.linspace(.02, .16, 9)))]; F.boite((0, .03, .08), (.09, .05, .1), 'papier', '#e6dfe8', .02); return F
@meuble(None, portee=140.)
def morceau(k=0, t=1.6):
    """Bloc de façade qui vole ou tombe."""
    F = Forme(); q = _g(k + 60); c = ('#a5677a', '#8f8aa5', '#c9a58a', '#77718a')[k % 4]; F.boite((0, 0, 0), (t * 1.4, t, t * .5), 'brique', c, 0, (q.uniform(-8, 8), 0, q.uniform(-10, 10))); F.boite((0, 0, t * .26), (t * .5, t * .6, .06), 'pierre', nuance(c, 1.3), 0); F.boite((0, 0, t * .3), (t * .4, t * .5, .04), 'glace', '#15132a', 0); F.mail([(-t * .72, t * .5, .2), (t * .72, t * .5, .2), (t * .4, t * .8, .1), (0, t * .6, .1), (-t * .4, t * .86, .1)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 2, 1), (0, 3, 2), (0, 4, 3)], 'papier', PAP, lisse=False); return F
# ══ l'avenue ══
W1, W2, W4 = ('#8f7f9a', 'platre'), ('#b98a86', 'brique'), ('#8a96a8', 'brique'); E1, E2, E4 = ('#a5677a', 'brique'), ('#b5a58c', 'platre'), ('#7f7a9a', 'brique')
immeuble(-26, 62, -10, 82, 17.5, W1[0], 'es', W1[1], 1, 4.); immeuble(-24, 45, -10, 60, 12., W2[0], 'esn', W2[1], 2, 3.6); immeuble(10, 60, 26, 82, 14.5, E1[0], 'on', E1[1], 3, 5.); immeuble(10, 7.5, 25, 20, 8.6, E4[0], 'ons', E4[1], 6, 0, .1)
F = dans('d0'); P('enseigne', (-9.8, 3.7, 52), 90, img='cafe', l=3.6, h=1.2, lueur=.35, solide=False); [F.prisme([(-10, 3.1), (-8.3, 2.5), (-10, 2.5)], 4.4, 'tissu', c, 'z') if False else F.mail([(-10, 3.2, z - 2.1), (-8.4, 2.5, z - 2.1), (-8.4, 2.5, z + 2.1), (-10, 3.2, z + 2.1)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], 'tissu', c, lisse=False) for z, c in ((48.4, '#c9483f'), (56, '#c9483f'))]
P('table_ronde', (-8.4, Y(-8.4, 50), 50.4)); P('chaise', (-7.5, Y(-7.5, 51), 51), 200); P('chaise', (-9.2, .2, 49.4), (80, 30, 0))
# pharmacie traversable (est, z 40-58) : rez-de-chaussée ouvert, étage plein
F = dans('d2'); EP = ('platre', '#cfd8d4'); m.z = ZI['d2']
for a, b, tr in (((10, 58), (10, 40), [(2, 5.4, 0, 2.9), (11.6, 15., 0, 2.9)]), ((22, 58), (10, 58), []), ((10, 40), (22, 40), []), ((22, 40), (22, 58), [])): m.mur(a, b, 3.5, A=None, B=(E2[1], E2[0]) if False else None, cadre='#8a7a68') if False else m.mur(b, a, 3.5, A=(E2[1], E2[0]) if False else EP, B=(E2[1], E2[0]), trous=[(math.dist(a, b) - q1, math.dist(a, b) - q0, *r) for q0, q1, *r in tr], ep=.3, plinthe=None, cadre='#8a7a68')
m.sol(10, 40, 22, 58, .02, 'carrelage', '#b9c4c0'); m.plafond(10, 40, 22, 58, 3.45, 'dalle', '#a5a0ac'); immeuble(10, 40, 22, 58, 11.5, E2[0], 'on', E2[1], 5, 4., y0=3.5, bas=0, bloc=False); m.bloc((16, 7.6, 49), (12, 7.9, 18)); P('enseigne', (9.8, 3.75, 49), -90, img='pharmacie', l=3.6, h=1.2, lueur=.7, solide=False); m.lampe((8.8, 3.6, 49), '#7dffb8', 2.6, 'cendre', r=.3)
[P('rayonnage' if False else 'etagere', (x, 0, z), r, l=2.4, h=2.1, graine=i, livres=.5) for i, (x, z, r) in enumerate(((14.4, 45.4, 90), (14.4, 49, 90), (14.4, 52.6, 90), (18.4, 47, 90), (18.4, 51, 90), (21.6, 44, -90), (21.6, 54, -90)))]; P('comptoir', (17, 0, 41.6), 0, l=5.); P('carton', (12, .02, 41.4), 20); P('carton', (20.6, .02, 57), 50, t=.6); m.lampe((16, 3., 49), '#a8f0d0', 1.6, 'cendre', r=.3); m.lampe((16, 3., 49), '#e8f4ff', 2., 'projecteurs', r=.3)
# tour E3 tombée en travers de l'avenue : la barricade
immeuble(12, 22, 27, 38, 5.4, '#8f8a9a', 'ons', 'beton', 7, 5.); m.z = ZI['d1']; F = m.fixe
def couche(c, t, r, col, graine, mat='beton'):
    """Pan de tour couché, fenêtres comprises."""
    F.boite(c, t, mat, col, 0, r, decoupe=3.5); m.bloc(c, t, r); q = _g(graine)
    with F.la(c, r):
        for s in (-1, 1):
            for x in np.arange(-t[0] / 2 + 1.4, t[0] / 2 - .6, 2.5):
                for y in np.arange(-t[1] / 2 + 1., t[1] / 2 - .4, 2.1): z = s * (t[2] / 2 + .03); F.quad(*[(x + a * s, y + b, z) for a, b in ((-.75, -.6), (.75, -.6), (.75, .6), (-.75, .6))], 'pierre', nuance(col, 1.3)); F.quad(*[(x + a * s, y + b, z + s * .03) for a, b in ((-.62, -.5), (.62, -.5), (.62, .5), (-.62, .5))], 'glace', '#15132a' if q.random() < .8 else '#3a2a4a')
couche((2.2, 2.7, 29.5), (22, 7.6, 9.), (0, 6, -9), '#97909f', 3); dechire(F, (-9, 34.4), (9.6, 32.4), 6.3, 1.8, 12); dechire(F, (-9.4, 25.6), (9., 24.2), 6.6, 1.5, 13)
[P('gravats', (x, Y(x, z), z), g.uniform(0, 360), e, graine=i % 3) for i, (x, z, e) in enumerate(((-3, 35.5, 1.5), (3, 35.4, 1.3), (6.4, 36, 1.2), (-6.6, 24, 1.2), (2, 23.4, 1.4), (6.8, 23, 1.), (-2.5, 24.2, 1.), (8.4, 39, .9)))]; m.bloc((8.8, 3, 35), (3, 6, 6)); m.bloc((9, 3, 25), (3, 6, 8))
# ══ l'hôtel éventré (ouest) : on y entre par la rampe de gravats, on en sort sur la place ══
HX, HZ0, HZ1, E = -10., 20.5, 43., 3.6; HC = ('platre', '#c9a9a0'); HB_ = (1.1, 'bois', '#6a3f4a'); HF_ = ('brique', '#a87a80'); m.z = ZI['hotel']
m.sol(-24, HZ0, HX, HZ1, .03, 'moquette', '#6a3040'); m.sol(-24, HZ0, HX, HZ1, E, 'parquet', '#9a7260', trous=[(-22.5, 24, -18, 28)]); m.plafond(-24, HZ0, HX, HZ1, E - .24, 'platre', '#9a8a90', trous=[(-22.5, 24, -18, 28)]); m.sol(-24, HZ0, HX, HZ1, 2 * E, 'parquet', '#8a6a5c', trous=[(-22.5, 33, -10, 43), (-16, 28.5, -12, 33)]); m.plafond(-24, HZ0, HX, HZ1, 2 * E - .24, 'platre', '#9a8a90', trous=[(-22.5, 33, -10, 43), (-16, 28.5, -12, 33)])
m.mur((-24, HZ0), (-24, HZ1), 10.8, A=HC, B=None, bas=(HB_, None)); m.mur((-10, HZ1), (-24, HZ1), 10.8, A=HC, B=HF_, bas=(HB_, None)); m.mur((-24, HZ0), (HX, HZ0), 10.8, A=HF_, B=HC, bas=(None, HB_), trous=[(8.6, 12.4, E, E + 2.7), (3, 6, 2 * E, 2 * E + 2.6), (9, 12.6, .03, 2.9)], ep=.3, cadre='#6a5060')
# façade éventrée côté avenue : il reste des trumeaux
for z0, z1, y0, y1 in ((20.5, 24, 0, 10.8), (24, 31, 0, 3.4), (24, 28, 3.4, 7.), (31, 34.5, 0, 6.4), (41, 43, 0, 9.4), (34.5, 36, 0, 3.2)): m.mur((HX, z0), (HX, z1), y1 - y0, y=y0, A=HF_, B=HC, ep=.3, plinthe=None)
F = m.fixe; F = dans('d0'); vitres(F, (-10, 24), (0, -1), 3.5, 0, 10.8, '#a87a80', 40); vitres(F, (-10, 31), (0, -1), 7, 0, 3.4, '#a87a80', 41); vitres(F, (-24, 43), (1, 0), 14, 0, 10.8, '#a87a80', 43); [dechire(F, a, b, y, h, i) for i, (a, b, y, h) in enumerate((((-9.8, 28), (-9.8, 24), 7., 1.6), ((-9.8, 31), (-9.8, 24), 3.4, .9), ((-9.8, 34.5), (-9.8, 31), 6.4, 1.5), ((-9.8, 43), (-9.8, 41), 9.4, 1.4), ((-24, 43.2), (-10, 43.2), 10.8, 2.), ((-9.8, 24), (-9.8, 20.5), 10.8, 1.8)))]; P('enseigne', (-9.6, 8.6, 22.3), 90, img='hotel', l=3., h=.85, lueur=.8, solide=False); m.lampe((-8.6, 8.4, 22.3), '#ff9a6a', 3., 'cendre', r=.3)
rampe((-4.2, .1, 38.8), (-10.6, E, 38.), 4.2); dalle((-7.6, .8, 41.4), (4, .4, 2.4), (14, 20, 24)); [P('gravats', (x, Y(x, z), z), 40 * i, 1.4, graine=i % 3) for i, (x, z) in enumerate(((-6, 42.6), (-9, 36.2), (-3.4, 41.6), (-4, 36.4)))]
rampe((-15.6, E, 38.4), (-22.6, 2 * E, 37.6), 2.2, .24, col='#8a6a5c', mat='bois') if False else rampe((-20.8, E, 40.5), (-20.8, 2 * E, 32.6), 2.4, .24, col='#8a6a5c', mat='parquet'); F = dans('hotel')
m.mur((-24, 31), (-16, 31), 3.36, y=E, A=HC, B=HC, bas=HB_, trous=[(2.4, 3.5, 0, 2.2)]); m.mur((-16, 20.5), (-16, 25.), 3.36, y=E, A=HC, B=HC, bas=HB_); m.mur((-24, 28.5), (-18, 28.5), 3.5, y=2 * E, A=HC, B=HC, bas=HB_, trous=[(3, 4.2, 0, 2.2)])
P('comptoir', (-20, .03, 24), 0, l=4.6, col='#6a3a3a'); P('canape', (-13, .03, 26), -90, col='#7a3a4a'); P('table_basse', (-14.6, .03, 26), 90); P('fauteuil', (-16.4, .03, 27.4), 30); P('plante', (-22.8, .03, 41), h=1.6); P('horloge', (-23.86, 2.4, 32), 90); [P('lit', (-22.6, E, z), 90, col=c, defait=1) for z, c in ((22.4, '#5a7a9a'), (34, '#9a5a6a'))]; P('armoire', (-19., E, 20.9), 0); P('table_nuit', (-23.5, E, 24.4), 90); P('lampe_table', (-23.5, E + .56, 24.4)); P('commode', (-23.6, E, 36), 90); P('cadre', (-23.88, E + 1.7, 34), 90, img='photo'); P('baignoire' if False else 'fauteuil', (-14, E, 22), 200); P('armoire', (-17.2, E, 30.6), (0, 180, 76), solide=False); P('lit', (-22.6, 2 * E, 24), 90, col='#7a9a7a', defait=1); P('table', (-14, 2 * E, 23), 10); P('chaise', (-13, 2 * E, 24.2), 160); P('tele_vieille', (-14, 2 * E + .78, 23), 200); [P('affiche', (-15.9, E + 1.7, 23), 90, img='affiche_ville', l=.7), P('affiche', (-16.1, E + 1.7, 22.4), -90, img='journal', l=.5)]
P('suspension', (-13.6, E - .24, 30), h=.7); P('suspension', (-13, 2 * E - .24, 26), h=.8)
for p, f in (((-13.4, 2.2, 28), 1.3), ((-13, E + 2.3, 26), 1.5), ((-22.6, E + 1.2, 24.4), .7), ((-14, 2 * E + 1.6, 23.6), 1.3)): m.lampe(p, '#ffb070', f, 'cendre', r=.12, halo=.3)
[m.lampe(p, '#eaf2ff', 2., 'projecteurs', r=.3) for p in ((-13, E + 2.6, 34), (-13, 2 * E + 2.4, 26))]
# passerelle de l'hôtel vers la place : dalle qui descend, et planche vers le toit W4
rampe((-13.5, E, 20.5), (-13.2, .1, 9.4), 3.4, traits=1); immeuble(-26, 7.4, -15.4, 19.4, 2 * E, W4[0], 'es', W4[1], 8, 0, .08); rampe((-19.4, 2 * E + .02, 20.6), (-19.4, 2 * E + .02, 19.2), 1.6, .14, mat='bois', col='#a5806a')
F = dans('c0'); [F.boite(c, t, 'platre', '#9aa2b4', .02) for c, t in (((-20.7, 2 * E + .45, 7.6), (10.6, .9, .3)), ((-15.6, 2 * E + .45, 9.4), (.3, .9, 4)), ((-25.8, 2 * E + .45, 13.4), (.3, .9, 12)))]; [m.bloc(c, t) for c, t in (((-20.7, 2 * E + .45, 7.6), (10.6, .9, .3)), ((-25.8, 2 * E + .45, 13.4), (.3, .9, 12)))]; P('caisse', (-22, 2 * E, 9.4), 20); P('sacs', (-18, 2 * E, 8.6), 0); [F.boite((x, 2 * E + .6, z), (1.4, 1.2, 1.4), 'metal_peint', '#6a7080', .05) for x, z in ((-24, 17), (-24, 11))]; [m.bloc((x, 2 * E + .6, z), (1.4, 1.2, 1.4)) for x, z in ((-24, 17), (-24, 11))]
rampe((-16.6, 2 * E, 9.2), (-10.4, 2.6, 6.4), 2.2, .3) ; rampe((-10.6, 2.65, 6.6), (-6.2, .05, 4.2), 2.6, .3)
# ══ la grande place ══
# terrasse ouest (cinéma) à 5,5 m, second niveau à 10 m
immeuble(-40, -34, -22, 3, TER, '#9a7f92', 'esn', 'brique', 9, 0, .1); immeuble(-40, -34, -30.5, -14.6, 10.2, '#8a7f9a', 'esn', 'platre', 10, 0, .12, y0=TER, bas=0); rampe((-20.4, .05, 5.2), (-20.6, TER, -7.4), 2.6, .4, traits=1); m.bloc((-21.9, 2.4, -1), (.3, 1, 1)) if False else None
rampe((-28.8, TER, -10.6), (-28.8, 10.2, -21.4), 2.4, .4, traits=1); F = dans('b0'); bloc(F, (-30, 10.12, -23.2), (2.6, .2, 2.8), 'beton', '#a79eac')
# bras de grue : passerelle à 10 m vers la poitrine du monstre
F = dans('b0'); GX0, GX1, GZ = -29.4, -12.4, -23.; m.bloc(((GX0 + GX1) / 2, 10.12, GZ), (GX1 - GX0, .2, 1.5)); F.boite(((GX0 + GX1) / 2, 10.16, GZ), (GX1 - GX0, .1, 1.4), 'metal', '#8a7a5a', 0, decoupe=2.); J_ = '#e0a83a'
for s in (-1, 1): F.boite(((GX0 + GX1) / 2, 9.9, GZ + s * .72), (GX1 - GX0, .14, .14), 'metal_peint', J_, 0); F.boite(((GX0 + GX1) / 2, 8.7, GZ + s * .3), (GX1 - GX0, .12, .12), 'metal_peint', J_, 0); [F.tube([(x, 9.9, GZ + s * .72), (x + .85, 8.7, GZ + s * .3), (x + 1.7, 9.9, GZ + s * .72)], .045, 4, 'metal_peint', J_) for x in np.arange(GX0, GX1 - 1.6, 1.7)]
F.tube([(-34, 19.4, GZ), (-22, 14.4, GZ), (GX1 + .4, 10.2, GZ)], .05, 4, 'metal', '#5a5870'); [F.tube([(-34 + s * .7, 10.2, GZ + d), (-34, 20, GZ)], .09, 5, 'metal_peint', J_) for s in (-1, 1) for d in (-.7, .7)]; [F.boite((-34, y, GZ), (1.3 * (20 - y) / 9.8 + .1, .08, 1.3 * (20 - y) / 9.8 + .1), 'metal_peint', J_, 0) for y in (12, 14, 16, 18)]; [F.cyl((x, 10.2, GZ + s * .72), (x, 11.1, GZ + s * .72), .03, n=5, mat='metal', col='#8a879a') for x in np.arange(GX0 + 1, GX1, 2.6) for s in (-1, 1)]
# terrasse est (grand magasin), tour penchée derrière
immeuble(22, -34, 40, 3, TER, '#a59078', 'osn', 'platre', 11, 0, .1); rampe((20.4, .05, -34.5), (20.6, TER, -22.2), 2.6, .4, traits=1); rampe((20.4, .05, 5.4), (20.5, TER, -6.4), 2.6, .4) ; F = dans('b2'); m.z = ZI['b2']
F = m.fixe; couche((33.5, 13, -20), (15, 24, 10), (0, 8, 13), '#847c94', 9, 'brique'); dechire(F, (24, -15.2), (36, -15.6), 5.5, 2.4, 21)
F = dans('b2'); P('cadre_ecran', (24.6, 9.6, -3), -62, l=8., h=4.6); m.repere('ecran', (24.6, 9.6, -3), -62, hors=True); m.lampe((22.4, 9.4, -2), '#9ab8ff', 9., 'projecteurs', r=1.)
# nord : l'hôtel de ville brisé, colonnes et fronton
immeuble(-22, -54, 22, -40, 15., '#b5a5a8', 's', 'pierre', 12, 6., .04); F = dans('a1')
for i, x in enumerate(np.linspace(-16, 16, 9)): h = (11, 4.2, 11, 11, 6.5, 2.4, 11, 8, 11)[i]; F.tour((float(x), 0, -38.4), [(1., 0), (1., .5), (.72, .7), (.66, h * .5), (.6, h)], 14, 'pierre', '#d5c8cc'); m.bloc((float(x), h / 2, -38.4), (1.7, h, 1.7)); h > 10 and F.boite((float(x), h + .25, -38.4), (1.8, .5, 1.8), 'pierre', '#d5c8cc', .04)
bloc(F, (-12.4, 11.9, -38.4), (10.6, 1.2, 2.4), 'pierre', '#c4b6bc'); bloc(F, (13, 11.6, -38.2), (9., 1.2, 2.4), 'pierre', '#c4b6bc', (0, 0, -7)); bloc(F, (3.4, 1.2, -35.4), (6., 1.7, 1.7), 'pierre', '#d5c8cc', (12, 24, 8)); [F.boite((0, .16 + i * .16, -36.6 - i * .5), (36 - i, .32, 1.2), 'pierre', nuance('#b5a5a8', .9 + .05 * i), 0) for i in range(3)]
# mobilier de la place : couverts épais contre le regard
COUV = [((-7.6, 1.1, -2.6), (4.4, 2.4, .7), (0, 18, 4)), ((8.6, 1.1, -3.2), (4.2, 2.4, .7), (0, -24, -5)), ((-3.4, 1., 3.6), (3.4, 2.2, .7), (0, 24, 3)), ((-15.4, 1.1, -13.), (.7, 2.4, 4.2), (0, 12, 0)), ((15.6, 1.1, -14.2), (.7, 2.4, 4.4), (0, -10, 0)), ((14.4, 1.1, -27.4), (3.8, 2.4, .7), (0, 40, 0)), ((-13.8, 1.1, -27.8), (3.8, 2.4, .7), (0, -40, 0))]
for i, (c, t, r) in enumerate(COUV): m.z = m._zone(np.array(c)); F = m.fixe; F.boite((c[0], c[1] + Y(c[0], c[2]), c[2]), t, 'beton', '#b9afba', .05, r); m.bloc((c[0], c[1] + Y(c[0], c[2]), c[2]), t, r); P('gravats', (c[0], Y(c[0], c[2]), c[2] + .8), 30 * i, .8, graine=i % 3); m.repere(f'couvert{i}', (c[0], 0, c[2]), 0, hors=True)
P('bus_renverse', (11.4, Y(11.4, 9.) - .1, 4.4), 70); [P('voiture', (x, Y(x, z) + dy, z), r, col=c) for x, z, dy, r, c in ((-4.6, 58.6, 0, 14, '#5a6a8a'), (4.2, 47, 0, 170, '#8a4a4a'), (-3.2, 50.4, 0, 60, '#c9a05a'), (5.2, 65.4, 0, 6, '#6a5a7a'), (-16.4, 2.4, .1, 100, '#4a6a6a'), (17.4, -8.6, 0, -20, '#8a7a5a'), (3.4, 16.4, 0, 120, '#5a5a6a'))]; P('voiture', (-5.6, 1.4, 45.4), (28, 30, 160), col='#4a5a4a')
[P('lampadaire', (x, Y(x, z), z), r, h=5., col='#2f2b3a') for x, z, r in ((-7.6, 62.4, 90), (7.6, 56.6, -90), (-7.6, 46.4, 90))]; P('lampadaire', (5.6, .3, 43), (0, 40, 68), h=5.); P('feu_rouge', (-7.4, 0, 8.4), 0); P('feu_rouge', (7.6, 0, 21.2), 190); P('feu_rouge', (7.2, .2, 59.4), (0, 150, 24))
[P('panneau_stop' if False else 'benne', (x, 0, z), r) for x, z, r in ((8.8, 38.6, 90), (-8.8, 60.9, 0))]; [P('banc_public', (x, Y(x, z), z), r) for x, z, r in ((-10.8, 0.6, 40), (5, -1.4, 190))]
# débarquement : camions, sacs, tentes, projecteurs
P('camion', (-3.9, 0, 75.4), 184); P('camion', (4.1, 0, 74.2), 171); [P('sacs', (x, Y(x, z), z), r, graine=i % 2) for i, (x, z, r) in enumerate(((-5.4, 68.6, 6), (-2.7, 68.9, -4), (3.4, 69, 5), (6.1, 68.4, -8), (-6.8, 57.4, 12), (3.6, 40.4, -6), (-3.4, 10.4, 8), (5.6, 9.4, -20)))]; P('projecteur', (-7.8, .05, 70.6), 158, allume=1); m.lampe((-7.5, 3.4, 69.9), '#f0f6ff', 60., 'projecteurs', 'spot', dir=(.3, -.12, -1), cone=34, r=.25, halo=1.); [P('caisse', (x, 0, z), r, t=t) for x, z, r, t in ((7.8, 72, 12, .8), (7.6, 73.1, 40, .6), (-7.9, 73, 0, .8))]; P('baril', (8.4, .05, 70.8)); P('baril', (8.6, .05, 70.1), col='#8a4a4a'); m.bloc((0, 4, 80), (20, 10, .5))
m.lampe((0, 3.4, 77), '#ffd9a0', 7., 'projecteurs', r=.3)
# toits : couverts et silhouettes
@meuble('propre', portee=130.)
def citerne(): F = Forme(); [F.cyl((s * .9, 0, z), (s * .8, 2.2, z * .9), .08, n=6, mat='metal', col='#5a5870') for s in (-1, 1) for z in (-.9, .9)]; F.cyl((0, 2.2, 0), (0, 4.6, 0), 1.35, n=14, mat='bois', col='#8a6248'); F.tour((0, 4.6, 0), [(1.5, 0), (0, .95)], 14, 'metal_peint', '#4f4a66'); [F.cyl((0, y, 0), (0, y + .08, 0), 1.38, n=14, mat='metal', col='#5a5870') for y in (2.7, 3.9)]; F.solide((0, 1.6, 0), (2.1, 3.2, 2.1)); return F
@meuble('propre', portee=110.)
def clim(l=2.4): F = Forme(); F.boite((0, .85, 0), (l, 1.6, 1.3), 'metal_peint', '#8a90a2', .04); [F.cyl((x, 1.65, 0), (x, 1.72, 0), .46, n=14, mat='metal', col='#3a3848') for x in (-l * .25, l * .25)]; [F.boite((0, .4 + i * .22, .66), (l - .3, .06, .02), 'metal', '#5a5f74', 0) for i in range(5)]; F.solide((0, .85, 0), (l, 1.7, 1.3)); return F
for i, (x, z, r) in enumerate(((-25.2, -13.4, 74), (-25.6, -19.6, 96), (-24.6, -29.4, 60), (-33, -4.4, 10), (25.2, -13.4, -80), (25.4, -28.4, -60), (26.6, -1.6, 20), (31.4, -8.6, 0))): P('clim', (x, TER, z), r); m.repere(f'clim{i}', (x, TER, z), r, hors=True)
P('citerne', (-37, TER, -6.4)); P('citerne', (36.6, TER, -1.4)); P('citerne', (-37.6, 10.2, -18)); P('clim', (-31.6, 10.2, -28.8), 80); [P('papiers', (x, y + .01, z), 50 * i, graine=i % 4) for i, (x, y, z) in enumerate(((-27, TER, -5), (-31, TER, -8), (-26, TER, -24), (28, TER, -6), (26, TER, -31), (33, TER, -5), (-34, 10.2, -26), (-21, 2 * E, 15), (-13, E, 36)))]; [P('gravats', (x, TER, z), 70 * i, .9, graine=i % 3) for i, (x, z) in enumerate(((-35, -11), (-23.6, -23.6), (30, -30.4), (24.6, .8)))]
# socles des quatre projecteurs de l'arène
PROJ = [(-24.6, TER, -2.4), (24.4, TER, -9.6), (-17, 0, -31.5), (17.4, 0, 1.6)]
for i, p in enumerate(PROJ): m.repere(f'proj{i}', (p[0], p[1] if p[1] else Y(p[0], p[2]), p[2]), math.degrees(math.atan2(CR[0] - p[0], CR[1] - p[2])), hors=True); m.lampe((p[0] * .92, p[1] + 3.4, p[2]), '#eef4ff', 26., 'projecteurs', 'spot', dir=(CR[0] - p[0], 5 - p[1], CR[1] - p[2]), cone=40, r=.3)
# ── encre d'Alice : racines qui rampent vers le cratère ──
for i, L in enumerate(FENTES[:5]): m.z = m._zone((L[0][0], 1, L[0][1])); F = m.fixe; Q = L[::-1]; veine(F, [(x + .5, Y(x, z) + .02 + .12 * (k % 2), z) for k, (x, z) in enumerate([(CR[0] + (L[0][0] - CR[0]) * .5, CR[1] + (L[0][1] - CR[1]) * .5), *L])], .24)
F = dans('b0'); [veine(F, [(-21.9, .2, z), (-21.75, 2., z + .8), (-21.8, 3.6, z - .5), (-21.7, 5.3, z + .6)], .2) for z in (-13, -18, -27)]; F = dans('b2'); [veine(F, [(21.9, .2, z), (21.75, 2.2, z - .8), (21.8, 3.7, z + .5), (21.7, 5.4, z - .3)], .2) for z in (-12, -17.4, -30)]; F = dans('d0'); veine(F, [(-9.8, .2, 48), (-9.75, 3.6, 49.6), (-9.7, 6.4, 47.6), (-9.75, 10.6, 50)], .22); F = dans('d2'); veine(F, [(9.8, 3.8, 54), (9.75, 6., 52.6), (9.7, 8.4, 55), (9.75, 11., 53)], .2)
# ── papiers, gravats épars ──
for i in range(64):
    x, z = (g.uniform(-9.4, 9.4), g.uniform(37, 78)) if i % 2 else (g.uniform(-21, 21), g.uniform(-35, 18))
    if abs(x) < 9.6 or z < 7: P('papiers', (x, Y(x, z), z), g.uniform(0, 360), graine=i % 4)
[P('gravats', (x, Y(x, z) - .05, z), g.uniform(0, 360), g.uniform(.7, 1.5), graine=i % 3) for i, (x, z, t, h) in enumerate(MONTS)]; [P('gravats', (float(x), Y(x, z), float(z)), g.uniform(0, 360), g.uniform(.5, 1.1), graine=i % 3) for i, (x, z) in enumerate(((-9, 57.6), (8.6, 64), (-8.4, 45), (18.8, -20), (-18.6, -10), (-19, -21.6), (18.6, -31), (9.6, -33.4), (-7.4, -33.8), (-3, 12.6), (19, 4.6), (-24.4, -30), (30, -4)))]
# ── horizon : la ville qui brûle au loin ──
def loin(x, z, l, h, c, k, r=0):
    m.z = m._zone((float(np.clip(x, X0 + 1, X1 - 1)), 5, float(np.clip(z, Z0 + 1, Z1 - 1)))); F = m.fixe; q = _g(k)
    with F.la((x, 0, z), (0, r, 0)): F.boite((0, h / 2 - 1, 0), (l, h + 2, l * .8), 'uni', c, 0, (0, 0, q.uniform(-5, 5) if k % 3 == 0 else 0)); F.prisme([(-l / 2, h - .1), (l / 2, h - .1), (l * .3, h + q.uniform(.5, 4)), (l * .05, h + q.uniform(0, 1.6)), (-l * .25, h + q.uniform(1, 5))], l * .7, 'uni', c, 'z'); [F.boite((q.uniform(-l * .4, l * .4), q.uniform(3, h - 1), s * l * .405), (.9, 1.2, .05), 'uni', '#ff9a50' if q.random() < .7 else '#ff4a5a', 0, lueur=.8) for s in (-1, 1) for _ in range(3)]
k = 0
for x, z, l, h in [(sx * (44 + 9 * (i % 3) + g.uniform(0, 4)), -56 + i * 11.5 + g.uniform(-3, 3), g.uniform(9, 14), g.uniform(12, 34)) for sx in (-1, 1) for i in range(13)] + [(-44 + i * 12.5, -66 - 8 * (i % 2), g.uniform(9, 14), g.uniform(18, 40)) for i in range(8)] + [(-30 + i * 13, 96 + 6 * (i % 2), g.uniform(9, 13), g.uniform(12, 26)) for i in range(5)]: loin(x, z, l, h, ('#4a3f5e', '#5a4560', '#3f3a58', '#66506a')[k % 4], k, 90 if abs(x) > 42 else 0); k += 1
# murs invisibles
[m.bloc(c, t) for c, t in (((-30, 6, 0 - 48), (.1, .1, .1)), ((0, 8, -37.2 + .0), (44, .1, .1)), ((-18, 8, 5.9), (.1, .1, .1)))]; m.bloc((-24.5, 6, 4.6), (4, 12, 3.4)) if False else None; [m.bloc((s * 30, 14, 3.2), (18, 18, .4)) for s in (-1, 1)]; [m.bloc((s * 30, 14, -34.2), (18, 18, .4)) for s in (-1, 1)]; [m.bloc((s * 40.2, 14, -16), (.4, 18, 38)) for s in (-1, 1)]; m.bloc((23.6, 3, 5.4), (6, 6, 4)); m.bloc((-23.8, 3, 5.4), (4, 6, 4)); m.bloc((-9.9, 6, 61), (.3, 12, 2.4)); m.bloc((9.9, 6, 59), (.3, 12, 2.4)); m.bloc((9.9, 6, 39), (.3, 12, 2.2)); m.bloc((-9.9, 6, 44), (.3, 12, 2.2)); m.bloc((9.8, 6, 6.6), (24, .1, .1)) if False else None; m.bloc((0, 8, -37.6), (46, 16, .3))
# ── lumières ──
m.lampe((0, 0, 0), '#ffa06a', 1.55, 'cendre', 'soleil', dir=(-.72, -.42, -.42), r=.02); m.lampe((0, 0, 0), '#e6ecff', 1.1, 'aube', 'soleil', dir=(.4, -.8, .35), r=.06)
[m.lampe(p, '#ff2438', f, 'rouge', r=1., portee=60) for p, f in (((0, 11, -15.5), 130.), ((0, 1.2, -16), 14.), ((-14, 7, -20), 22.), ((14, 7, -20), 22.))]; [m.lampe((x, y, z), '#ff7a3a', f, 'cendre', r=.4, halo=.8) for x, y, z, f in ((-17, 1.4, 5, 7.), (7.4, 1.2, 60, 5.), (30, 7, -26, 14.), (-6.6, 1., 32.6, 4.))]
[P('feu_camp', (x, y, z), 0, 1.3, solide=False) for x, y, z in ((-17.4, Y(-17.4, 6.) + .1, 6.), (7.8, .1, 60.6), (28, TER, -27))]
# ── objets du script ──
for n, k in (('projecteur', {}), ('bras_seg', {}), ('bras_fente', {}), ('bras_epine', {}), ('coude_geant', {}), ('main_geante', {}), ('fusil_lumiere', {}), ('caisse_lumiere', {}), ('collier_geant', {}), ('patins', {}), ('bouquet', {}), ('gravats', {})): P.cle(n, _nom=n, **k) if n != 'gravats' else P.cle('gravats', _nom='tas', n=26, t=2.2)
P.cle('projecteur', _nom='projecteur_on', allume=1); P.cle('main_geante', _nom='poing_geant', ouverte=0); P.cle('bras_seg', _nom='avant_seg', ray=.5, bout=.8, graine=3); P.cle('bras_fente', _nom='avant_fente', ray=.5, bout=.8, graine=3); [P.cle('eclat_collier', _nom=f'eclat{k}', k=k) for k in range(3)]; [P.cle('morceau', _nom=f'morceau{k}', k=k, t=(1.4, 2.4, 1., 3.4)[k]) for k in range(4)]; [P.cle('image_ecran', _nom=f'ecran_{i}', img=i, l=8., h=4.6) for i in ('mire', 'tele', 'cameras', 'journal', 'lune_sang')]
for n, p, r in (('depart', (0, 0, 71), 180), ('avenue', (0, 0, 60), 180), ('carrefour', (0, 0, 44), 180), ('rampe', (-3.4, 0, 39), -90), ('hotel1', (-13, E, 34), 180), ('hotel2', (-14, 2 * E, 24), 180), ('sortie', (-13.2, .1, 8.6), 180), ('toit', (-20, 2 * E, 13), 180), ('place', (0, 0, 7.6), 180), ('cratere', (0, -3, -20), 0), ('terrasse_o', (-26, TER, -8), 110), ('terrasse_e', (26, TER, -8), -110), ('haut_o', (-34, 10.2, -24), 90), ('grue', (-14, 10.22, -23), 90), ('mairie', (0, 0, -34.6), 0), ('pharmacie', (16, .02, 43.4), 0)): m.repere(n, p, r)
m.cuire(apercu='apercu' in sys.argv)
