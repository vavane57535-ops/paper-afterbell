"""7 décembre 2025. La chambre d'Alice, la grande nef de l'école qu'elle prend pour un royaume, et, à part, la façade vue de la rue avant et après l'effondrement.
Plafond, colonnes, pans de façade et figures de papier sont des objets : le script les pose, les fait tomber. Couches : nuit, or, rouge, cendre."""
import sys; from foret_mobilier import *; from foret_mobilier import _g
m = Monde('ruine', 8, couches=('nuit', 'or', 'rouge', 'cendre'), ciel={'nuit': (('#24386e', .16), ('#4a4a86', .12), ('#0a0c18', .0)), 'or': (('#5a3a1a', .03), ('#8a5a2a', .04), ('#1a1008', .02)), 'rouge': (('#7a1424', .15), ('#e0304a', .19), ('#200408', .02)), 'cendre': (('#4a4684', .17), ('#d0607a', .15), ('#1a1220', .02))}, volume=(1.7, 1.4), nav=.3); P = Mobilier(m); g = np.random.default_rng(712)
H, HN = 3.6, 9.; PAP, ENC, ROU = '#efe6ea', '#140c18', '#ff2a44'
m.zone('chambre', (-5.6, 0, 0), (5.6, H, 9.6)); m.zone('nef', (-10, 0, -38), (10, 14, 0), ext=True); DX = 92.; m.zone('dehors', (DX - 40, -1, -34), (DX + 40, 30, 40), ext=True); Z = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = Z[n]; return m.fixe
# ══ la chambre ══
F = dans('chambre'); MU, BA = ('platre', '#9a8698'), (1., 'bois', '#4a3648'); m.sol(-5.6, 0, 5.6, 9.6, 0, 'parquet', '#7a6068'); m.plafond(-5.6, 0, 5.6, 9.6, H, 'platre', '#7f7284')
m.mur((-5.6, 0), (5.6, 0), H, A=None, B=MU, bas=(None, BA), trous=[(4.2, 7., 0, 2.9)], ep=.3, cadre='#5a3a4a'); m.mur((5.6, 9.6), (-5.6, 9.6), H, A=MU, bas=BA, trous=[]) if False else m.mur((-5.6, 9.6), (5.6, 9.6), H, A=MU, B=None, bas=(BA, None), trous=[(1.6, 3.4, 1., 2.7), (7.8, 9.6, 1., 2.7)], cadre='#5a3a4a')
m.mur((-5.6, 0), (-5.6, 9.6), H, A=MU, B=None, bas=(BA, None)); m.mur((5.6, 0), (5.6, 9.6), H, A=None, B=MU, bas=(None, BA))
for x in (-3.1, 3.1): fenetre_mur(m, P, x, 1.85, 9.6, 180, 1.8, 1.7, '#5a2a44')
P('lit', (-4.3, 0, 7.9), 180, 1.15, col='#7a2a48', tete='#2f2130'); P('table_nuit', (-3., 0, 9.2), 180, col='#4a3040'); P('bougie', (-3., .56, 9.2)); P('armoire', (4.9, 0, 6.4), -90, 1.05, col='#4a3040'); P('commode', (5.2, 0, 3.6), -90, col='#4a3040', l=1.3); P('miroir', (5.48, 1.7, 3.6), -90, l=.9, h=1.2); P('fauteuil', (-4.6, 0, 4.6), 80, col='#5a2a44'); P('piano', (-5.2, 0, 2.1), 90); P('tabouret', (-4.2, 0, 2.1), h=.5, col='#5a2a44'); P('tapis' if False else 'decalque', (0, .008, 5.2), (-90, 0, 0), l=4.6, h=3., img='tapis'); P('table_ronde', (2.4, 0, 7.6), ray=.6, col='#4a3040'); P('chaise', (1.5, 0, 7.8), 80, col='#4a3040', assise='#5a2a44'); P('pile_livres', (2.6, .76, 7.5)); P('horloge', (0, 2.75, 9.47), 180, 1.3)
[P('affiche', (x, y, z), r, img=f'dessin{i % 6}', l=.4) for i, (x, y, z, r) in enumerate(((-5.48, 1.7, 3.9, 90), (-5.48, 2.2, 4.6, 90), (-5.48, 1.6, 5.3, 90), (5.48, 1.7, 1.4, -90), (5.48, 2.2, 2., -90), (-2.6, 1.8, .18, 0), (-3.4, 2.1, .18, 0), (2.7, 1.9, .18, 0), (3.5, 1.7, .18, 0)))]
[P('affiche', (-.6 + i * .42, 1.5, 9.48), 180, img=i_, l=.36) for i, i_ in enumerate(('dessin3', 'tableau_alice', 'dessin1', 'dessin5'))]
m.lampe((-3., .9, 9.1), '#ffb060', 1., 'nuit', r=.05, halo=.25); m.lampe((-3.1, 2.4, 9.0), '#8fa8ff', 5., 'nuit', 'spot', dir=(.35, -.7, -1), cone=60, r=.3); m.lampe((3.1, 2.4, 9.0), '#8fa8ff', 5., 'nuit', 'spot', dir=(-.35, -.7, -1), cone=60, r=.3); m.lampe((0, 3.2, 4.8), '#ffc870', 3.2, 'or', r=.3); m.lampe((0, 3.2, 4.8), '#ff2a40', 3.6, 'rouge', r=.3); m.lampe((0, 3., 5), '#ff9a6a', 1., 'cendre', r=.3)
# ══ la nef : hall d'école, ou salle du trône ══
F = dans('nef'); MN = ('platre', '#b8a6b4'); BN = (1.4, 'bois', '#5a3a4a')
for i in range(10):
    for j in range(19): m.sol(-10 + 2 * i, -38 + 2 * j, -8 + 2 * i, -36 + 2 * j, 0, 'carrelage', '#ded3da' if (i + j) % 2 else '#4a3f58')
m.mur((-10, 0), (10, 0), HN, A=MN, B=None, bas=(BN, None), trous=[(8.6, 11.4, 0, 2.9)], ep=.3, cadre='#5a3a4a'); FV = [(z - .95 + 38, z + .95 + 38, 3.4, 7.8) for z in (-32, -26, -20, -14, -8)]
m.mur((-10, -38), (-10, 0), HN, A=MN, B=('brique', '#94798a'), bas=(BN, None), trous=FV, cadre='#d5c8cc'); m.mur((10, -38), (10, 0), HN, A=('brique', '#94798a'), B=MN, bas=(None, BN), trous=FV, cadre='#d5c8cc'); m.mur((-10, -38), (10, -38), HN, A=None, B=MN, bas=(None, BN), trous=[(6.6, 13.4, 3., 8.4)], cadre='#d5c8cc')
@meuble(None, False, True, portee=90.)
def vitrail_ecole(l=1.9, h=4.4, cols='#c9a04a,#8a2f4a,#3a4a8a,#e0b060', graine=0):
    F = Forme(); q = _g(graine); C = cols.split(','); n, k = max(2, round(l / .62)), max(3, round(h / .72)); a, b = l / n, h / k; [F.quad((-l / 2 + i * a, -h / 2 + j * b, 0), (-l / 2 + (i + 1) * a, -h / 2 + j * b, 0), (-l / 2 + (i + 1) * a, -h / 2 + (j + 1) * b, 0), (-l / 2 + i * a, -h / 2 + (j + 1) * b, 0), 'glace', C[(i + j * 2 + int(q.integers(2))) % len(C)], lueur=.16, double=True) for i in range(n) for j in range(k)]; [F.boite((-l / 2 + i * a, 0, 0), (.05, h, .06), 'metal', '#2a2030', 0) for i in range(n + 1)]; [F.boite((0, -h / 2 + j * b, 0), (l, .04, .06), 'metal', '#2a2030', 0) for j in range(k + 1)]; return F
for z in (-32, -26, -20, -14, -8): [P('vitrail_ecole', (s * 10, 5.6, z), 90, graine=int(-z) % 3, solide=False) for s in (-1, 1)]
P('vitrail_ecole', (0, 5.7, -38), 0, l=6.8, h=5.4, graine=4, solide=False, cols='#c9a04a,#8a1f3a,#5a1a3a,#e0b060,#d0304a')
F.boite((0, .16, -33.4), (8.4, .32, 6.6), 'pierre', '#b9a9bc', .03, decoupe=2.1); F.boite((0, .48, -34.2), (6.4, .32, 5.), 'pierre', '#c4b4c6', .03, decoupe=2.1); m.bloc((0, .16, -33.4), (8.4, .32, 6.6)); m.bloc((0, .48, -34.2), (6.4, .32, 5.))
for s in (-1, 1):
    for z0 in (-35.4, -29, -17.2, -11): [P('casier', (s * 9.72, 0, z0 + i * .42), 90 if s < 0 else -90, num=(1 if i % 5 == 2 else 0), col='#7f8fb4') for i in range(7)]
    P('banc', (s * 9.3, 0, -23.6), 90, l=2.2); P('horloge', (s * 9.86, 2.6, -23), -90 * s, 1.1)
[P('enseigne', (s * 9.86, 2.3, z), -90 * s, img=i, l=.6, h=.24, lueur=.05) for s, z, i in ((-1, -20.4, 'biblio'), (1, -20.4, 'infirmerie'), (1, -5.4, 'sortie'))]; [P('affiche', (s * 9.88, 1.7, z), -90 * s, img=i, l=.55) for s, z, i in ((-1, -5.6, 'bal'), (-1, -4.4, 'courir'), (1, -4., 'disparu'), (1, -21.4, 'cantine'), (-1, -21.4, 'maths'))]
F.boite((0, 3.9, -.4), (20, .3, .5), 'bois', '#5a3a4a', .02, bois=0); [F.boite((s * 9.7, HN - .1, -19), (.7, .35, 38), 'pierre', '#c4b4c6', .03, decoupe=3) for s in (-1, 1)]
for z in (-32, -26, -20, -14, -8): m.lampe((-13, 11, z), '#8fa8ff', 46., 'nuit', 'spot', dir=(1, -.85, 0), cone=30, r=.2); m.lampe((13, 8.5, z), '#ffb85a', 34., 'or', 'spot', dir=(-1, -.7, 0), cone=34, r=.2); m.lampe((13, 9, z), '#ff2a40', 26., 'rouge', 'spot', dir=(-1, -.6, 0), cone=36, r=.25)
m.lampe((0, 8.2, -31), '#ffd9a0', 30., 'or', 'spot', dir=(0, -1, -.25), cone=62, r=.3); [m.lampe((0, 7., z), '#ffc060', 6., 'or', r=.4) for z in (-7, -17, -25)]; m.lampe((0, 7.5, -45), '#ff3a4a', 60., 'rouge', 'spot', dir=(0, -.35, 1), cone=52, r=.4); [m.lampe((0, 6.5, z), '#ff2a40', 4., 'rouge', r=.5) for z in (-10, -24)]; m.lampe((0, 8, -46), '#7f98ff', 40., 'nuit', 'spot', dir=(0, -.4, 1), cone=50, r=.4); m.lampe((0, 0, 0), '#ff9a6a', .9, 'cendre', 'soleil', dir=(-.6, -.55, .4), r=.03)
[m.bloc((s * 10.3, 9, -19), (.3, 10, 38)) for s in (-1, 1)]; m.bloc((0, 9, -38.3), (20, 14, .3))
# ══ dehors : la rue, la façade (en objets), et ce qu'il en reste ══
def s_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def haut(X, Z_):
    X, Z_ = np.asarray(X, float) - DX, np.asarray(Z_, float); y = .06 * np.sin(X * .5) * np.cos(Z_ * .4) + .035 * np.sin(X * 1.9 - Z_ * 1.3) + .02 * X * .4 * 0 + .012 * Z_ + .05; e = np.sqrt((X / 23.) ** 2 + ((Z_ + 14) / 9.5) ** 2); y = y + (2.5 + .7 * np.sin(X * .6) * np.sin(Z_ * .8) + .5 * np.sin(X * 1.7 + Z_)) * (1 - s_(.35, 1.02, e)); return y
Y = lambda x, z: float(haut(x + DX, z))
def coulr(X, Z_, ny):
    h = lambda c: np.array(coul(c), float); mx = lambda a, b, t: a + (b - a) * np.asarray(t, float)[..., None]; x = X - DX; c = np.zeros(X.shape + (3,)) + h('#6a7a68'); c = mx(c, h('#8a86a0'), (np.abs(x) < 3.2) * (Z_ > -4) * .95); c = mx(c, h('#5d5866'), s_(15, 15.6, Z_)); c = mx(c, h('#efe6ea'), (np.abs(Z_ - 21) < .12) * ((X % 4) < 2.2)); e = np.sqrt((x / 23.) ** 2 + ((Z_ + 14) / 9.5) ** 2); return mx(c, h('#8f8594'), 1 - s_(.75, 1.1, e))
def matr(X, Z_, ny): q = np.full(X.shape, M['herbe']); q[(np.abs(X - DX) < 3.2) & (Z_ > -4)] = M['dalle']; q[Z_ > 15.4] = M['asphalte']; e = np.sqrt(((X - DX) / 23.) ** 2 + ((Z_ + 14) / 9.5) ** 2); q[e < .95] = M['beton']; return q
F = dans('dehors'); m.terrain(DX - 40, -34, DX + 40, 40, haut, 1., matr, coulr, 5.)
@meuble(None, portee=140.)
def tas(n=26, t=2.4, graine=0):
    F = Forme(); q = _g(graine)
    for i in range(n): a, r = q.uniform(0, 6.28), t * math.sqrt(q.random()); k = q.uniform(.2, .9); F.boite((math.cos(a) * r, k * .3 + .6 * max(0, 1 - r / t), math.sin(a) * r), (k * 1.4, k * .7, k), ('beton', 'brique', 'platre')[i % 3], nuance(('#9a8f9c', '#94798a', '#d8cdd6')[i % 3], q.uniform(.75, 1.1)), 0, (q.uniform(-35, 35), q.uniform(0, 90), q.uniform(-35, 35)))
    [F.tube([(x, .2, z), (x + q.uniform(-.4, .4), 1.6, z), (x + q.uniform(-1, 1), 2.4, z + q.uniform(-.6, .6))], .03, 4, 'metal', '#5a3a3a') for x, z in q.uniform(-t * .7, t * .7, (4, 2))]; return F
for i in range(34): a = i * 2.4; r = math.sqrt((i + .5) / 34); x, z = math.cos(a) * r * 21, -14 + math.sin(a) * r * 8.6; P('tas', (DX + x, Y(x, z) - .2, z), g.uniform(0, 360), g.uniform(.8, 1.5), graine=i % 4)
for x, z, h, l, c in ((-15, -17, 7.5, 5, '#94798a'), (-13, -11, 4.6, 3.4, '#a08a92'), (12, -18, 9., 4.6, '#94798a'), (16.5, -12, 5.4, 4., '#a08a92'), (-4, -21, 5.6, 6., '#8a7484')):
    q = _g(int(x + 40)); n = 7; top = [(-l / 2 + l * i / n, h * q.uniform(.45, 1.) if 0 < i < n else h * q.uniform(.2, .5)) for i in range(n + 1)]
    with F.la((DX + x, 0, z), (0, q.uniform(-16, 16), q.uniform(-5, 5))): F.prisme([(-l / 2, -.5), (l / 2, -.5)] + top[::-1], .45, 'brique', c, 'z'); [F.quad((-l * .22 + d, 2., .24), (-l * .22 + d + 1.1, 2., .24), (-l * .22 + d + 1.1, 3.6, .24), (-l * .22 + d, 3.6, .24), 'glace', '#120f24') for d in (0,)]
[P('grille', (DX + x, 0, 14.6), 0, l=2.8, h=2.7, col='#3a3150', solide=False) for x in np.arange(-36, 37, 2.8) if abs(x) > 3.6]; [P('pilier', (DX + s * 3.4, 0, 14.6), 0, h=3.2, t=.7, mat='brique', col='#94798a') for s in (-1, 1)]; [P('lampadaire', (DX + x, 0, 16.4), r, h=5.) for x, r in ((-13, 0), (13, 0))]
for i, (x, z, e) in enumerate(((-26, 4, 1.), (27, 6, 1.1), (-31, -8, 1.2), (32, -6, 1.1), (-20, 9, .9), (19.5, 10, .95), (-36, 12, 1.2), (36, 10, 1.1))): P('arbre_sec', (DX + x, 0, z), i * 47, e, h=7.4, graine=i % 3, col='#3a3044')
for i in range(26): x = -38 + i * 3.05; P('cime', (DX + x, -.4, -30 - 3 * (i % 2)), i * 50, g.uniform(1., 1.6), h=8.4, col=('#2f3a4e', '#3a3458', '#2c3044')[i % 3], graine=i % 3)
m.lampe((DX, 0, 0), '#9ab8ff', .9, 'nuit', 'soleil', dir=(.42, -.7, -.5), r=.012); [m.lampe((DX + x, 5, z), '#ff2438', f, 'rouge', r=.8, portee=50) for x, z, f in ((0, -8, 90.), (-16, -6, 30.), (16, -6, 30.))]; [m.lampe((DX + x, 4.7, 17.3), '#ffc27a', 7., 'nuit', r=.1, halo=.6) for x in (-13, 13)]
# ── objets du script ──
@meuble('propre', portee=120.)
def colonne(h=8.6):
    F = Forme(); C = '#cdbdca'; F.boite((0, .2, 0), (1.5, .4, 1.5), 'pierre', C, .04); F.tour((0, .4, 0), [(.62, 0), (.6, .16), (.46, .3), (.44, h * .5), (.4, h - 1.1), (.52, h - .95), (.66, h - .7)], 14, 'pierre', C); F.boite((0, h - .1, 0), (1.5, .5, 1.5), 'pierre', nuance(C, 1.06), .05); [F.cyl((0, y, 0), (0, y + .1, 0), .49, n=14, mat='metal', col='#c9a04a') for y in (1.1, h - 1.6)]; F.solide((0, h / 2, 0), (1., h, 1.)); return F
@meuble('propre', portee=120.)
def colonne_brisee(): F = Forme(); C = '#cdbdca'; F.boite((0, .2, 0), (1.5, .4, 1.5), 'pierre', C, .04); F.tour((0, .4, 0), [(.62, 0), (.6, .16), (.46, .3), (.45, 1.2)], 14, 'pierre', C); F.mail([(math.cos(a) * .45, 1.55 + .5 * ((i * 7) % 5) / 4, math.sin(a) * .45) for i, a in enumerate(np.linspace(0, 6.28, 9)[:-1])] + [(math.cos(a) * .45, 1.5, math.sin(a) * .45) for a in np.linspace(0, 6.28, 9)[:-1]] + [(0, 1.5, 0)], [t for i in range(8) for t in ((i, (i + 1) % 8, 8 + (i + 1) % 8), (i, 8 + (i + 1) % 8, 8 + i), (i, 16, (i + 1) % 8))], 'pierre', PAP, lisse=False); F.solide((0, .7, 0), (1., 1.4, 1.)); return F
@meuble(None, portee=120.)
def troncon(): F = Forme(); F.cyl((0, -1.1, 0), (0, 1.1, 0), .46, .43, 12, 'pierre', '#cdbdca'); [F.cyl((0, s * 1.1, 0), (0, s * 1.16, 0), .4, n=10, mat='papier', col=PAP) for s in (-1, 1)]; return F
@meuble(None, portee=120.)
def dalle_plafond(l=9.9, p=6.2):
    F = Forme(); F.boite((0, .2, 0), (l, .4, p), 'platre', '#a595a5', 0, decoupe=2.); [F.boite((x, -.12, 0), (.3, .3, p), 'bois', '#5a3a4a', 0, bois=2) for x in np.linspace(-l * .4, l * .4, 4)]; [F.boite((0, -.1, z), (l, .22, .24), 'bois', '#5a3a4a', 0, bois=0) for z in (-p * .33, p * .33)]; return F
@meuble(None, portee=120.)
def debris(k=0): F = Forme(); q = _g(k + 9); [F.boite((q.uniform(-.7, .7), q.uniform(-.3, .3), q.uniform(-.5, .5)), (q.uniform(.7, 1.6), q.uniform(.3, .6), q.uniform(.6, 1.2)), ('platre', 'brique', 'pierre')[i % 3], ('#b8a6b4', '#94798a', '#cdbdca')[i % 3], 0, (q.uniform(-30, 30), q.uniform(0, 90), q.uniform(-30, 30))) for i in range(3 + k)]; return F
@meuble(None, False, portee=100.)
def banniere(l=1.7, h=5.): F = Forme(); n = 9; V = [(x, -h * i / n - (.5 if x == 0 and i == n else 0), .07 * math.sin(i * 1.1 + x)) for i in range(n + 1) for x in (-l / 2, 0, l / 2)]; F.mail(V, [t for i in range(n) for j in range(2) for a in (3 * i + j,) for t in ((a, a + 3, a + 4), (a, a + 4, a + 1), (a, a + 4, a + 3), (a, a + 1, a + 4))], 'velours', '#7a1530', souple=12); F.boite((0, .04, 0), (l + .3, .08, .08), 'metal', '#e0b85a', .02); [F.prisme([(-.34 * k, -h * .36), (.34 * k, -h * .36), (0, -h * .36 - .62 * k)], .03 * (2 - k), 'metal', '#e0b85a' if k == 1 else '#7a1530', 'z') if False else None for k in (1,)]; [F.mail([(-.36, -h * .34, s * .1), (.36, -h * .34, s * .1), (0, -h * .34 - .66, s * .1)], [(0, 2, 1), (0, 1, 2)], 'metal', '#e8c46a', lisse=False) for s in (-1, 1)]; return F
@meuble(None, False, portee=100.)
def tapis_royal(l=2.6, L=30.): F = Forme(); F.boite((0, .012, 0), (l, .02, L), 'velours', '#8a1830', 0, decoupe=2.6); [F.boite((s * (l / 2 - .14), .018, 0), (.1, .02, L), 'metal', '#e0b85a', 0, decoupe=3) for s in (-1, 1)]; return F
@meuble('propre', portee=100.)
def trone():
    F = Forme(); O, V = '#e0b85a', '#8a1830'; F.boite((0, .3, 0), (1.5, .6, 1.1), 'bois', '#3a2030', .04); F.boite((0, .66, .04), (1.2, .16, .95), 'velours', V, .06); F.boite((0, 1.7, -.48), (1.5, 2.4, .16), 'bois', '#3a2030', .04); F.boite((0, 1.7, -.39), (1.1, 1.9, .06), 'velours', V, .05); [F.boite((s * .7, 1.0, .02), (.16, .14, 1.), 'metal', O, .04) for s in (-1, 1)]; [F.boule((s * .7, 1.02, .55), .11, 9, 'metal', O) for s in (-1, 1)]; [F.cyl((s * .72, 0, -.5), (s * .72, 3.1, -.5), .07, n=9, mat='metal', col=O) for s in (-1, 1)]
    [F.mail([(x - .16, 2.9, -.5), (x + .16, 2.9, -.5), (x, 2.9 + h, -.46), (x, 2.9, -.4)], [(0, 1, 2), (1, 0, 2), (0, 3, 2), (3, 1, 2)], 'metal', O, lisse=False) for x, h in ((-.5, .5), (-.25, .7), (0, 1.), (.25, .7), (.5, .5))]; F.mail([(-.2, 2.7, -.36), (.2, 2.7, -.36), (0, 2.34, -.34)], [(0, 2, 1), (0, 1, 2)], 'uni', ROU, lueur=.9); F.solide((0, .4, 0), (1.5, .8, 1.1)); F.solide((0, 1.6, -.48), (1.5, 2.6, .2)); return F
@meuble('propre', portee=90.)
def figure(k=0):
    """Figures de papier découpé, debout sur un socle : 0 roi, 1 servante, 2 chevalier, 3 bouffon, 4 pianiste, 5 jardinier, 6 majordome."""
    F = Forme(); C = ('#7a1f3a', '#3a3350', '#5a6078', '#a5466a', '#2a2438', '#4a6a4a', '#33283f')[k]; O = '#e8c46a'; pr = lambda pts, col, e=.05, z=0.: F.la((0, 0, z)).__enter__() and None
    def pi(pts, col, z=0., mat='papier', lu=0.):
        with F.la((0, 0, z)): F.prisme(pts, .035, mat, col, 'z', lueur=lu)
    F.boite((0, .03, 0), (.9, .06, .5), 'bois', '#3a2030', .01); robe = [(-.42, .05), (.42, .05), (.2, 1.02), (.24, 1.36), (-.24, 1.36), (-.2, 1.02)]
    if k in (0, 1): pi(robe, C)
    else: pi([(-.2, .05), (-.05, .05), (0, .7), (.05, .05), (.2, .05), (.2, .8), (.26, 1.36), (-.26, 1.36), (-.2, .8)], C)
    pi([(-.15, 1.4), (.15, 1.4), (.17, 1.6), (.1, 1.74), (-.1, 1.74), (-.17, 1.6)], PAP, .002); [pi([(s * .24, 1.33), (s * .48, .92 if k != 6 else 1.05), (s * .4, .88 if k != 6 else 1.0), (s * .16, 1.2)][::s], nuance(C, 1.25), .03) for s in (-1, 1)]
    [pi([(s * .035, 1.58), (s * .1, 1.6), (s * .09, 1.55)][::s], ENC if k else ROU, .03) for s in (-1, 1)]; pi([(-.07, 1.47), (0, 1.445), (.07, 1.48), (0, 1.465)], ENC, .03)
    if k == 0: pi([(-.2, 1.72), (.2, 1.72), (.24, 2.02), (.1, 1.86), (0, 2.08), (-.1, 1.86), (-.24, 2.02)], O, .02, 'metal', .12); pi([(-.44, .05), (.44, .05), (.42, .16), (-.42, .16)], '#efe6ea', .03)
    if k == 1: pi([(-.2, .3), (.2, .3), (.14, .98), (-.14, .98)], PAP, .03); pi([(-.18, 1.7), (.18, 1.7), (.1, 1.84), (-.1, 1.84)], PAP, .02)
    if k == 2: pi([(-.2, 1.42), (.2, 1.42), (.22, 1.66), (0, 1.9), (-.22, 1.66)], '#a9a4b8', .02, 'metal'); pi([(-.14, 1.56), (.14, 1.56), (.14, 1.6), (-.14, 1.6)], ENC, .045); pi([(.46, .1), (.5, .1), (.52, 2.1), (.48, 2.3), (.44, 2.1)], '#c9c5d3', .04, 'metal')
    if k == 3: [pi([(s * .02, 1.7), (s * .17, 1.66), (s * .42, 1.86), (s * .3, 1.52) if False else (s * .3, 2.0), (s * .1, 1.96)][::s], ('#e0b85a', '#3a6a9a')[s > 0], .02) for s in (-1, 1)]; pi([(-.2, .8), (0, .8), (0, 1.36), (-.26, 1.36)], O, .03)
    if k == 4: pi([(-.08, 1.36), (.08, 1.36), (0, .98)], PAP, .03); pi([(-.05, 1.36), (.05, 1.36), (0, 1.28)], ROU, .045)
    if k == 5: pi([(-.3, 1.7), (.3, 1.7), (.14, 1.78), (.12, 1.92), (-.12, 1.92), (-.14, 1.78)], '#c9a05a', .02); pi([(.4, .05), (.44, .05), (.46, 1.7), (.6, 1.98), (.36, 1.98), (.4, 1.7)], '#8a6248', .04)
    if k == 6: pi([(-.08, 1.36), (.08, 1.36), (0, 1.02)], PAP, .03); pi([(.3, 1.02), (.66, 1.02), (.66, 1.06), (.3, 1.06)], O, .05, 'metal'); pi([(.4, 1.06), (.5, 1.06), (.48, 1.22), (.42, 1.22)], PAP, .05)
    F.solide((0, .9, 0), (.7, 1.8, .4)); return F
@meuble(None, portee=60.)
def couronne_papier(): F = Forme(); n = 7; V = [(math.cos(i * math.pi / n) * .13, (.02 if i % 2 == 0 else .16), math.sin(i * math.pi / n) * .13) for i in range(2 * n)] + [(math.cos(i * math.pi / n) * .125, 0, math.sin(i * math.pi / n) * .125) for i in range(2 * n)]; F.mail(V, [t for i in range(2 * n) for j in ((i + 1) % (2 * n),) for t in ((i, j, 2 * n + j), (i, 2 * n + j, 2 * n + i), (i, 2 * n + j, j), (i, 2 * n + i, 2 * n + j))], 'papier', '#f0c860', lisse=False, lueur=.35); return F
@meuble('propre', portee=100.)
def battant_alice(l=1.4, h=2.86): F = Forme(); F.boite((l / 2, h / 2, 0), (l - .02, h, .12), 'bois', '#4a2436', .015, bois=1); [F.boite((l / 2, y, s * .07), (l * .66, h * .34, .03), 'bois', '#6a344c', .012) for y in (h * .28, h * .72) for s in (-1, 1)]; [F.mail([(l / 2 - .2, 1.7, s * .1), (l / 2 + .2, 1.7, s * .1), (l / 2, 1.34, s * .1)], [(0, 1, 2), (0, 2, 1)], 'uni', '#c2203a', lisse=False, lueur=.4) for s in (-1, 1)]; F.solide((l / 2, h / 2, 0), (l, h, .14)); return F
@meuble(None, portee=150.)
def pan_ecole(k=0, l=4., h=3.6):
    """Pan de façade : 0 mur, 1 fenêtre, 2 porte, 3 toit, 4 horloge. Origine en bas au centre."""
    F = Forme(); C = '#94798a'
    if k == 3: F.mail([(-l / 2, 0, .5), (l / 2, 0, .5), (l / 2, 2.6, -3.4), (-l / 2, 2.6, -3.4), (l / 2, 0, -6), (-l / 2, 0, -6)], [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5), (0, 5, 4), (0, 4, 1)], 'tuile', '#4f4468', lisse=False); return F
    F.boite((0, h / 2, 0), (l, h, .4), 'brique', C, 0, decoupe=1.4); F.boite((0, h - .1, .1), (l, .2, .4), 'pierre', '#b9a9bc', 0)
    if k == 1: F.boite((0, 1.9, .21), (2.1, 2.1, .06), 'bois', '#e6dcea', .01); F.boite((0, 1.9, .25), (1.8, 1.8, .03), 'uni', '#2a3358', 0, lueur=.14); [F.boite(c, t, 'bois', '#e6dcea', 0) for c, t in (((0, 1.9, .27), (.08, 1.8, .04)), ((0, 2.1, .27), (1.8, .08, .04)), ((0, .84, .32), (2.4, .12, .24)))]
    if k == 2: F.boite((0, 1.6, .21), (3., 3.2, .08), 'pierre', '#cbbdcb', .02); [F.boite((s * .64, 1.45, .27), (1.2, 2.8, .06), 'bois', '#6a344c', .02, bois=1) for s in (-1, 1)]
    if k == 4: F.cyl((0, 1.8, .2), (0, 1.8, .34), 1.5, n=24, mat='pierre', col='#d5c6d6'); F.panneau_image((0, 1.8, .35), 2.3, 2.3, 'horloge', None, .35)
    F.mail([(-l / 2, h, .16), (-l / 4, h + .3, .16), (0, h + .1, .16), (l / 4, h + .34, .16), (l / 2, h, .16)], [(0, 2, 1), (2, 4, 3), (0, 1, 2), (2, 3, 4)], 'papier', PAP, lisse=False); return F
for n in ('colonne', 'colonne_brisee', 'troncon', 'dalle_plafond', 'banniere', 'tapis_royal', 'trone', 'couronne_papier', 'battant_alice'): P.cle(n, _nom=n)
[P.cle('figure', _nom=f'figure{k}', k=k) for k in range(7)]; [P.cle('pan_ecole', _nom=f'pan{k}', k=k) for k in range(5)]; [P.cle('debris', _nom=f'debris{k}', k=k) for k in range(3)]; P.cle('lit', _nom='lit_vide', l=.9) if False else None; P.cle('suspension', _nom='lustre', h=2.2)
@meuble(None, portee=80.)
def lustre_or(r=1.1): F = Forme(); O = '#e0b85a'; F.cyl((0, 0, 0), (0, 2.4, 0), .02, n=5, mat='metal', col=O); F.tube([(math.cos(a) * r, 0, math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 21)], .035, 5, 'metal', O, bouts=False); [F.tube([(math.cos(a) * r, 0, math.sin(a) * r), (0, 1.1, 0)], .014, 4, 'metal', O) for a in np.arange(0, 6.2, 1.0472)]; [(F.cyl((math.cos(a) * r, .03, math.sin(a) * r), (math.cos(a) * r, .24, math.sin(a) * r), .035, n=7, mat='uni', col='#efe6d2'), F.boule((math.cos(a) * r, .3, math.sin(a) * r), (.03, .07, .03), 7, 'uni', '#ffd06a', lueur=1.)) for a in np.arange(0, 6.2, .5236)]; return F
P.cle('lustre_or', _nom='lustre_or')
for n, p, r in (('depart', (-2.6, 0, 6.6), 160), ('chambre', (0, 0, 4.8), 180), ('porte', (0, 0, 0), 0), ('nef', (0, 0, -4), 180), ('trone', (0, .64, -34.6), 0), ('devant_trone', (0, .64, -32.), 180), ('fond', (0, 0, -28), 0), ('rue', (DX, 0, 21), 180), ('facade', (DX, 0, -5), 0)): m.repere(n, p, r)
m.cuire(apercu='apercu' in sys.argv)
