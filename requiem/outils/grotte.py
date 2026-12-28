"""La grotte de Werewolf, nuit du 23 au 24 décembre : la tanière, deux galeries en boucle, le rideau de glace de l'entrée."""
import sys; from ski_mobilier import *
m = Monde('grotte', 9, couches=('cristal', 'lune', 'rouge'), ciel={'lune': (('#3a4c86', .3), ('#2a3460', .2), ('#05060c', .0))}, volume=(.95, .9), nav=.3); P = Mobilier(m); g = np.random.default_rng(5)
def s_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# salles (x, z, rayon, hauteur) et galeries (salle, salle, demi-largeur)
SALLES = {'entree': (0, 19, 4.2, 4.6), 'carrefour': (0, 9, 5.4, 5.2), 'ouest': (-14, 7, 5.6, 5.4), 'est': (14, 9, 5.4, 5.), 'taniere': (0, -10, 8.4, 7.4), 'fond_o': (-16, -7, 4.8, 4.8), 'fond_e': (16, -5, 5.2, 5.2)}
GAL = [('entree', 'carrefour', 2.2), ('carrefour', 'ouest', 1.9), ('carrefour', 'est', 1.9), ('ouest', 'fond_o', 1.9), ('est', 'fond_e', 1.9), ('fond_o', 'taniere', 2.), ('fond_e', 'taniere', 2.), ('entree', 'dehors', 2.4)]
C = {**{k: v[:2] for k, v in SALLES.items()}, 'dehors': (0, 29)}; COUDE = {('ouest', 'fond_o'): (-17.6, .4), ('est', 'fond_e'): (18.2, 2.), ('carrefour', 'ouest'): (-7., 5.4), ('carrefour', 'est'): (7.4, 11.), ('fond_o', 'taniere'): (-9.6, -12.), ('fond_e', 'taniere'): (9.4, -8.6)}
def libre(X, Z):
    """Distance signée au rocher (> 0 : air) et hauteur de voûte."""
    X, Z = np.asarray(X, float), np.asarray(Z, float); b = .42 * np.sin(X * 1.05 + 1.2 * np.sin(Z * .7)) * np.cos(Z * .95) + .2 * np.sin(X * 2.3 - Z * 1.9); d = np.full(X.shape, -99.); h = np.full(X.shape, 3.4); pl = np.zeros(X.shape)
    for x, z, r, hh in SALLES.values(): e = r - np.hypot(X - x, (Z - z) * 1.06); d = np.maximum(d, e); w = s_(-1.5, 2.5, e); h = h + (hh - h) * w
    for a, c, l in GAL:
        q = [C[a], *([COUDE[(a, c)]] if (a, c) in COUDE else []), C[c]]
        for (x0, z0), (x1, z1) in zip(q[:-1], q[1:]): u, v = x1 - x0, z1 - z0; t = np.clip(((X - x0) * u + (Z - z0) * v) / (u * u + v * v), 0, 1); d = np.maximum(d, l - np.hypot(X - x0 - t * u, Z - z0 - t * v))
    return d + b * .7, h
LACS = [(-15.2, 7.6, 3.), (15.4, -5.4, 2.4)]
def sol(X, Z): X, Z = np.asarray(X, float), np.asarray(Z, float); y = .9 * s_(4, -8, Z) * -1 + .13 * np.sin(X * .8) * np.cos(Z * .9) + .5 * s_(-9, -15, X) - .3 * s_(9, 15, X); return y
YL = [float(sol(x, z)) - .06 for x, z, r in LACS]
def haut(X, Z):
    d, h = libre(X, Z); y = sol(X, Z)
    for (x, z, r), yl in zip(LACS, YL): y = yl + (y - yl) * s_(r * .85, r * 1.25, np.hypot(X - x, Z - z))
    return y + (h + 1.4) * s_(.55, -.55, d) ** 1.0
def couleur(X, Z, ny):
    d, h = libre(X, Z); c = np.zeros(X.shape + (3,)) + np.array(coul('#5f5a76'), float); f = lambda k, q: k[..., None] * (np.array(coul(q), float) - c); c += f(s_(17, 24, Z), '#cfd6ec'); c += f(.5 * (.5 + .5 * np.sin(X * 1.7 + 2 * np.sin(Z))), '#4d4866'); c += f(s_(.8, .55, ny), '#6b6688')
    for x, z, r in LACS: c += f((np.hypot(X - x, Z - z) < r * 1.02) * 1., '#8fc4e0')
    c += f(.75 * s_(4.2, 1.4, np.hypot(X, Z + 13)), '#4a3a44'); return c
def matiere(X, Z, ny):
    q = np.full(X.shape, M['roche']); q[(Z > 21.5) & (ny > .7)] = M['neige']
    for x, z, r in LACS: q[np.hypot(X - x, Z - z) < r * 1.02] = M['glace']
    return q
for n, a, b in (('taniere', (-9, -3, -20), (9, 9, -1)), ('fond_o', (-24, -3, -14), (-9, 8, -.5)), ('fond_e', (9, -3, -14), (25, 8, -.5)), ('ouest', (-24, -3, -.5), (-6, 8, 15)), ('est', (6, -3, -.5), (25, 8, 17)), ('carrefour', (-6, -3, -.5), (6, 8, 14)), ('entree', (-6, -3, 14), (6, 8, 32))): m.zone(n, a, b)
X0, X1, Z0, Z1, PAS = -24., 25., -20., 31., .425
m.terrain(X0, Z0, X1, Z1, haut, pas=PAS, mat=matiere, col=couleur, dens=9)
# voûte : même grille, vue du dessous ; trous de lune
TROUS = [(-14., 5.2, 1.3), (13.2, 9.6, 1.2), (2.4, -13.4, 1.7), (-16.4, -6.4, .9)]
nx, nz = int((X1 - X0) / PAS), int((Z1 - Z0) / PAS); XX, ZZ = np.meshgrid(np.linspace(X0, X1, nx + 1), np.linspace(Z0, Z1, nz + 1), indexing='ij'); d, h = libre(XX, ZZ); YY = sol(XX, ZZ) + h * np.sqrt(np.clip(s_(-.7, 3.4, d), 0, 1)) + .35 * np.sin(XX * 1.3 + 2) * np.sin(ZZ * 1.6) * s_(0, 1.5, d)
for x, z, r in TROUS: YY = YY + 4.5 * s_(r * 1.5, r * .8, np.hypot(XX - x, ZZ - z))
V = np.stack([XX, YY, ZZ], -1).reshape(-1, 3); i = (np.arange(nx)[:, None] * (nz + 1) + np.arange(nz)).ravel(); T = np.concatenate([np.stack([i, i + nz + 2, i + 1], 1), np.stack([i, i + nz + 1, i + nz + 2], 1)]); dv = d.reshape(-1); ct = V[T].mean(1); ok = dv[T].max(1) > -.9
for x, z, r in TROUS: ok &= np.hypot(ct[:, 0] - x, ct[:, 2] - z) > r * .82
T = T[ok]; cz = ct[ok]
for n_, z in enumerate(m.zones):  # un morceau de voûte par zone
    k = (cz[:, 0] >= z['a'][0]) & (cz[:, 0] < z['b'][0]) & (cz[:, 2] >= z['a'][2]) & (cz[:, 2] < z['b'][2])
    if not k.any(): continue
    u, inv = np.unique(T[k], return_inverse=True); vv = V[u]; bruit = np.sin(vv[:, 0] * 1.9) * np.cos(vv[:, 2] * 1.7); m.mail(vv, inv.reshape(-1, 3), 'roche', (np.array(coul('#5a5572'), float)[None] * (1 + .12 * bruit[:, None])), zone=n_)
Yh = lambda x, z: float(haut(x, z)); Yp = lambda x, z: float(sol(x, z) + libre(x, z)[1] * math.sqrt(float(s_(-.7, 3.4, libre(x, z)[0])))); dl = lambda x, z: float(libre(x, z)[0])
# ── cristaux : le point chaud de chaque salle ──
for i, (x, z, t, c) in enumerate(((-17.8, 9.6, 1.5, '#7fd0e6'), (-11.2, 10.6, 1., '#8ab4f0'), (17.6, 11.4, 1.6, '#c9a0f0'), (10.6, 5.9, 1.1, '#a890f0'), (-19.2, -8.2, 1.2, '#7fd0e6'), (19.6, -7.6, 1.5, '#7fe6c8'), (13., -8.2, .9, '#8ae0d0'), (4.2, 11.6, .9, '#8ab4f0'), (-3.9, 6.2, 1., '#7fd0e6'), (-6.6, -14.4, 1.2, '#8ab4f0'), (6.9, -7., .9, '#c9a0f0'), (3., 20.6, .8, '#8ab4f0'), (7.4, -14., 1.5, '#7fd0e6'), (-5.6, -5.4, 1.1, '#c9a0f0'), (-2.6, 17.2, .7, '#7fd0e6'))):
    y = Yh(x, z) - .1; P('cristaux', (x, y, z), g.uniform(0, 360), t=t, col=c, graine=i % 3); m.lampe((x, y + t * .9, z), c, 2.1 * t, 'cristal', r=.25, halo=.4)
    [P('cristaux', (x + dx, Yh(x + dx, z + dz) - .05, z + dz), g.uniform(0, 360), t=.45, col=c, graine=(i + 1) % 3, solide=False) for dx, dz in ((.7, .4), (-.5, .7)) if dl(x + dx, z + dz) > .3]
for x, z, r in TROUS: m.lampe((x + .4, 9.6, z + .3), '#a9c0ff', 34. * r, 'lune', 'spot', dir=(-.05, -1, -.04), cone=30, r=.25); m.lampe((x, Yh(x, z) + 2.6, z), '#8fa8ff', 1.5 * r, 'lune', r=.6)
m.lampe((0, 3.2, 27.5), '#a9c0ff', 5., 'lune', r=.6); m.lampe((0, 2.4, -12.), '#e0304a', 5.5, 'rouge', r=.5); m.lampe((0, 2.6, 9), '#e0304a', 3.6, 'rouge', r=.5); m.lampe((-14, 2.6, 6), '#e0304a', 3.3, 'rouge', r=.5); m.lampe((14, 2.6, 8), '#e0304a', 3.3, 'rouge', r=.5); m.lampe((-16, 2.6, -7), '#e0304a', 3.2, 'rouge', r=.5); m.lampe((16, 2.6, -5), '#e0304a', 3.2, 'rouge', r=.5); m.lampe((0, 2.2, 18.5), '#e0304a', 1., 'rouge', r=.5)
# ── concrétions ──
def tas(n, f, dmin, dmax, ec):
    pris = []
    for _ in range(4000):
        if len(pris) >= n: break
        x, z = g.uniform(-22, 23), g.uniform(-18, 22); q = dl(x, z)
        if not dmin < q < dmax or any(math.hypot(x - a, z - b) < ec for a, b in pris): continue
        pris.append((x, z)); f(len(pris), x, z)
tas(46, lambda i, x, z: P('stalagmite', (x, Yh(x, z) - .1, z), g.uniform(0, 360), g.uniform(.7, 1.25), h=(1.5, 2.2, 1.)[i % 3], ray=(.34, .46, .3)[i % 3], graine=i % 2), .12, .75, 1.7)
tas(60, lambda i, x, z: P('stalactite', (x, Yp(x, z) + .1, z), g.uniform(0, 360), g.uniform(.7, 1.4), h=(1.1, 1.7, .8)[i % 3], ray=(.26, .34, .22)[i % 3], graine=i % 2, solide=False), .5, 6., 1.5)
tas(26, lambda i, x, z: P('rocher', (x, Yh(x, z) - .1, z), g.uniform(0, 360), t=(.5, .8, 1.1)[i % 3], graine=i % 2, col='#6a6582'), .3, .9, 2.2)
for x, z in ((-3.4, 9.6), (3.2, 7.4), (-12.4, 3.6), (12.2, 11.2), (-3.4, -6.4), (3.6, -5.4), (-14.2, -9.), (14.4, -2.4)): P('stalagmite', (x, Yh(x, z) - .1, z), g.uniform(0, 360), 1.35, h=2.2, ray=.46, graine=int(abs(x)) % 2); P('stalactite', (x + .2, Yp(x, z) + .1, z), 0, 1.5, h=1.7, ray=.34, graine=1, solide=False)
for (x, z, r), yl in zip(LACS, YL): [P('rocher', (x + math.cos(a) * r * 1.02, yl - .06, z + math.sin(a) * r * 1.02), a * 90, t=(.32, .44)[k % 2], graine=k % 2, col='#7a7596', solide=False) for k, a in enumerate(np.arange(0, 6.2, .3)) if dl(x + math.cos(a) * r, z + math.sin(a) * r) > .1]
# ── la tanière : un nid, des jouets perdus, des comptes gravés ──
@meuble('propre')
def nid():
    F = Forme(); gg = np.random.default_rng(2); [F.boule((math.cos(a) * 1.5, .16, math.sin(a) * 1.25), (.62, .3, .5), 11, 'tissu', c, bruit=.18, graine=int(a * 5)) for a, c in zip(np.arange(0, 6.2, .7), ('#6a4a52', '#5a5570', '#7a6a58', '#4a4a62', '#6a5a4a', '#5a4a5e', '#74606a', '#4f5a70', '#6a4a52'))]; F.boule((0, .06, 0), (1.4, .16, 1.15), 14, 'paille', '#8a7452', bruit=.1); F.boule((.3, .2, .2), (.7, .14, .5), 10, 'tissu', '#a8484e', bruit=.2, graine=4); F.solide((0, .1, 0), (2.4, .22, 2.)); return F
@meuble(None)
def ballon(): F = Forme(); F.boule((0, .15, 0), .15, 16, 'cuir', '#c8553d'); F.tour((0, .15, 0), [(.152, -.02), (.154, 0), (.152, .02)], 18, 'uni', '#f1ecf4'); return F
@meuble(None)
def sac_dos(col='#4f6a5a'): F = Forme(); coussin(F, (0, .22, 0), (.36, .44, .2), 'tissu', col, .3, 5, (-14, 0, 0)); coussin(F, (0, .16, .13), (.26, .2, .08), 'tissu', nuance(col, .8), .3, 4, (-14, 0, 0)); [F.tube([(s * .1, .4, -.12), (s * .16, .3, -.24), (s * .12, .06, -.16)], .02, 6, 'tissu', nuance(col, .7)) for s in (-1, 1)]; return F
y = Yh(-2.6, -14.); P('nid', (-2.6, y, -14.), 20); P('ballon', (-.2, Yh(-.2, -12.6), -12.6)); P('os_foyer', (4.6, Yh(4.6, -12.4), -12.4), 40); P('os_foyer', (-5.2, Yh(-5.2, -8.4), -8.4), 200, graine=3); P('sac_dos', (5.2, Yh(5.2, -14.8) + .02, -14.8), 210); P('sac_dos', (4.2, Yh(4.2, -15.4) + .02, -15.4), 130, col='#8a5a4a')
for x, z, r, n in ((-4.2, -16.6, 24, 'dessin2'), (-1.2, -17.6, 6, 'dessin0'), (1.6, -17.5, -8, 'griffes'), (4.4, -16.6, -28, 'dessin5')):
    dz = 0
    while dl(x, z + dz) > .18 and dz > -3: dz -= .05
    P('affiche', (x, Yh(x, z + dz + .5) + 1.35, z + dz + .02), r, img=n, l=.7)
[P('decalque', (x, Yh(x, z) + .03, z), (-90, 0, r), l=l, h=l * .7, img=n) for x, z, r, l, n in ((1.4, -8., 30, 1.6, 'griffes'), (-8.2, 5.6, 100, 1.4, 'griffes'), (0, 14.6, 10, 1.5, 'griffes'))]
# ── le rideau de glace (objet mobile) et ses morceaux ──
@meuble('propre', portee=70.)
def rideau_glace(cran=0):
    F = Forme(); gg = np.random.default_rng(9); [F.cyl((x, -.2, .25 * math.sin(x * 2.1)), (x + gg.uniform(-.12, .12), 4.4, .3 * math.sin(x * 2.1)), .34 + .08 * math.sin(x * 5), .26, 7, 'glace', nuance('#a9d4ee', gg.uniform(.82, 1.1)), lueur=.1) for x in np.arange(-2.7, 2.8, .46)]
    if cran: [F.tube([(x0, y0, .52), (x0 + .5 * a, y0 + .5, .54), (x0 + .3 * a, y0 + 1., .54), (x0 + 1. * a, y0 + 1.5, .52)], .022, 5, 'encre', '#141024') for x0, y0, a in ((0, .5, 1), (.1, .9, -1), (-.6, 1.4, 1), (.7, .4, 1), (-.2, 1.8, -1), (-1.3, .6, -1), (1.3, 1.5, 1))[:cran * 3]]
    F.solide((0, 2., 0), (5.6, 4.4, .7)); return F
@meuble(None)
def eclats_glace(): F = Forme(); gg = np.random.default_rng(3); [F.boite((gg.uniform(-2.2, 2.2), .1 + gg.uniform(0, .12), gg.uniform(-.8, .9)), tuple(gg.uniform(.16, .5, 3)), 'glace', nuance('#a9d4ee', gg.uniform(.85, 1.1)), .02, tuple(gg.uniform(0, 90, 3)), lueur=.1) for _ in range(20)]; return F
for n, k in (('rideau', 0), ('rideau1', 1), ('rideau2', 2)): P.cle('rideau_glace', _nom=n, cran=k)
for n in ('hachette', 'lapin', 'aiguille', 'eclats_glace', 'pioche', 'flammes'): P.cle(n, _nom=n)
P.cle('sac_dos', _nom='sac_koshi', col='#c8803a')
# ── repères ──
R = lambda n, x, z, r=0., **k: m.repere(n, (x, Yh(x, z), z), r, **k)
R('depart', 1.2, -9.4, 170); R('menu', 1, -4.4, 200); R('hache', 3.4, -13., 150); R('nid', -2.2, -11.6, 200); R('entree', 0, 18.4, 180); R('rideau', 0, 22.6, 180); R('sortie', 0, 26.4, 0); R('carrefour', 0, 9, 180); R('ouest', -12., 6.4, 90); R('est', 13, 8, 270); R('fond_o', -15, -5.6, 90); R('fond_e', 14.4, -4, 270); R('taniere', 0, -7, 180); R('loup', 0, 20.4, 180); R('coin_o', -6.4, -10.6, 60); R('coin_e', 6.8, -11.6, 300); R('souffle_o', -14., 5.2, 0); R('souffle_e', 13.2, 9.6, 0); R('souffle_f', -16.4, -6.4, 0)
for i, (x, z) in enumerate(((0, 6.4), (-8., 5.7), (8.2, 10.6), (-17.6, 1.), (18., 2.2), (-10.4, -11.4), (10.2, -8.4), (0, 14.4))): R(f'aig{i}', x, z)
m.cuire(apercu='apercu' in sys.argv)
