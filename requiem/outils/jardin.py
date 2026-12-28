"""Le jardin arboré de Paper School, la nuit du 26 octobre 2025. Au nord le dortoir et ses fenêtres, à l'est l'école et sa grande porte,
à l'ouest le mur de la cantine (un pan peut céder), au sud la grille et la forêt. Une zone à part : le vide noir.
Couches : nuit, lampes, rouge, vide."""
import sys; from foret_mobilier import *; from foret_mobilier import _g
m = Monde('jardin', 8, couches=('nuit', 'lampes', 'rouge', 'vide'), ciel={'nuit': (('#24386e', .20), ('#5a5a92', .15), ('#0a0c18', .0)), 'rouge': (('#7a1424', .16), ('#e0304a', .20), ('#200408', .03)), 'vide': (('#0c1020', .02), ('#2a3050', .03), ('#000000', .0))}, volume=(2.1, 1.7), nav=.35); P = Mobilier(m); g = np.random.default_rng(26)
def s_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
XO, XE, ZN, ZS = -28., 28., -24., 27.; CHEM = [[(28, 0), (15, .5), (3, 2), (-10, 3), (-19, 9)], [(3, 2), (2, 12), (1, 27)], [(3, 2), (5, -9), (6, -24)], [(15, .5), (14, -11), (5, -9)], [(-10, 3), (-13, -11), (5, -9)]]
def dseg(X, Z, L):
    d = np.full(np.shape(X), 99.)
    for (a, b), (c, e) in zip(L[:-1], L[1:]): u, v = c - a, e - b; t = np.clip(((X - a) * u + (Z - b) * v) / (u * u + v * v), 0, 1); d = np.minimum(d, np.hypot(X - a - t * u, Z - b - t * v))
    return d
def dch(X, Z): return np.min([dseg(np.asarray(X, float), np.asarray(Z, float), L) for L in CHEM], 0)
def haut(X, Z):
    X, Z = np.asarray(X, float), np.asarray(Z, float); b = np.minimum(np.minimum(X - XO, XE - X), Z - ZN); y = (.22 * np.sin(.31 * X + .7) * np.cos(.27 * Z + .4) + .1 * np.sin(.7 * X - .5 * Z)) * s_(.5, 5, b) * s_(.6, 2.6, dch(X, Z)); y = y + .5 * np.exp(-((X + 15) ** 2 + (Z - 15) ** 2) / 18.) + s_(28.5, 46, Z) * (2.4 + .7 * np.sin(X * .2)) - .04 * (1 - s_(.7, 1.2, dch(X, Z))); return y
Y = lambda x, z: float(haut(x, z))
def couleur(X, Z, ny):
    h = lambda c: np.array(coul(c), float); mx = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]; e = dch(X, Z); c = np.zeros(X.shape + (3,)) + h('#5f8a5c'); c = mx(c, h('#8f9a58'), .55 * (.5 + .5 * np.sin(X * .5 + 1.7 * np.sin(Z * .39)))); c = mx(c, h('#3f6a5a'), .5 * (.5 + .5 * np.sin(X * .23 - Z * .31 + 2)))
    f = s_(.62, .9, np.sin(X * 1.1 + 2. * np.sin(Z * .6)) * np.sin(Z * .9 + 1.4 * np.sin(X * .5))); c = mx(c, h('#c0693a'), .75 * f); c = mx(c, h('#e0d2be'), 1 - s_(.9, 1.25, e + .12 * np.sin(X * 2.3) * np.sin(Z * 1.9))); c = mx(c, h('#4a4a50'), .6 * np.exp(-((e - 1.3) / .12) ** 2)); return mx(c, h('#2f4a48'), s_(29, 34, Z))
def matiere(X, Z, ny): q = np.full(X.shape, M['herbe']); q[dch(X, Z) < 1.1] = M['gravier']; return q
# ── zones ──
for i, x in enumerate((-28., -9.33, 9.33)):
    for j, (z0, z1) in enumerate(((-24., -7.), (-7., 10.), (10., 27.))): m.zone(f'j{i}{j}', (x, -.6, z0), (x + 18.67, 13, z1), ext=True)
m.zone('foret', (-40, -.6, 27), (40, 14, 50), ext=True); m.zone('chambre', (1.5, 0, -30.4), (10.5, 3.2, -24)); m.zone('cantine', (-39, 0, -8), (-28, 4.4, 12)); m.zone('hall', (28, 0, -4), (37, 5.4, 4)); m.zone('vide', (-30, -9, 66), (30, 20, 122), ext=True); Z = {z['nom']: i for i, z in enumerate(m.zones)}
def dans(n): m.z = Z[n]; return m.fixe
m.terrain(-40, ZN, 40, 50, haut, 1., matiere, couleur, 6.5)
BR, PI_, PL = '#a5677a', '#b9a7b6', '#5a4c66'
# ── meubles ──
@meuble(None, False, portee=110.)
def fen(l=1.7, h=1.7, allume=0., col='#ffcf8a', rid=''):
    """Fausse fenêtre posée sur une façade (face +z)."""
    F = Forme(); F.boite((0, 0, .02), (l, h, .03), 'uni' if allume else 'glace', col if allume else '#141a3c', 0, lueur=allume); allume and rid and [F.boite((s * l * .36, .02, .045), (l * .26, h - .04, .02), 'tissu', rid, 0, lueur=allume * .35) for s in (-1, 1)]; [F.boite(c, t, 'bois', '#e6dcea', .006) for c, t in (((0, h / 2, .07), (l + .2, .12, .12)), ((0, -h / 2, .1), (l + .3, .12, .2)), ((l / 2, 0, .07), (.12, h, .12)), ((-l / 2, 0, .07), (.12, h, .12)), ((0, 0, .07), (.07, h, .07)), ((0, h * .12, .07), (l, .06, .07)))]; return F
@meuble(None, False, portee=150.)
def vitre_rouge(l=1.7, h=1.7): F = Forme(); F.quad((-l / 2, -h / 2, .048), (l / 2, -h / 2, .048), (l / 2, h / 2, .048), (-l / 2, h / 2, .048), 'uni', '#ff2438', lueur=1.); return F
@meuble('propre', portee=120.)
def bassin():
    F = Forme(); F.tour((0, 0, 0), [(3.05, 0), (3.1, .34), (3.2, .4), (3.2, .52), (2.7, .52), (2.66, .3), (0, .3)], 28, 'pierre', PI_); F.cyl((0, .3, 0), (0, .4, 0), 2.68, n=28, mat='glace', col='#2a3a66'); F.tour((0, .3, 0), [(.7, 0), (.6, .3), (.26, .5), (.22, 1.3), (.9, 1.62), (.95, 1.72), (.2, 1.62), (.14, 2.3), (0, 2.34)], 16, 'pierre', nuance(PI_, 1.06))
    with F.la((0, 2.7, 0)): F.boule((0, .1, 0), (.26, .34, .24), 11, 'pierre', nuance(PI_, 1.12)); [F.tube([(s * .1, -.3, 0), (s * .46, .1, -.05), (s * .74, .62, -.12), (s * .6, .1, -.1)], [.05, .1, .02, .02], 6, 'pierre', nuance(PI_, 1.05)) for s in (-1, 1)]
    [F.solide((math.cos(a) * 2.9, .27, math.sin(a) * 2.9), (.62, .54, 2.4), (0, -math.degrees(a), 0)) for a in np.arange(0, 6.28, math.pi / 4)]; F.solide((0, .9, 0), (1.2, 1.8, 1.2)); return F
@meuble('propre', portee=120.)
def kiosque(r=3.1, h=3.1):
    F = Forme(); C = '#e2d6e0'; n = 8; an = [math.pi / 8 + i * math.pi / 4 for i in range(n)]; F.tour((0, 0, 0), [(r + .5, 0), (r + .5, .16), (r + .15, .16), (r + .15, .34), (0, .34)], 8, 'pierre', PI_, dur=10); F.cyl((0, .34, 0), (0, .36, 0), r + .02, n=8, mat='parquet', col='#a5806a')
    for i, a in enumerate(an): c, s = math.cos(a) * r, math.sin(a) * r; F.cyl((c, .34, s), (c, h, s), .075, .06, 9, 'bois', C); F.boule((c, h * .72, s), (.1, .06, .1), 7, 'bois', C)
    for i in range(n):
        if i in (1, 5): continue
        a, b = np.array([math.cos(an[i]) * r, 0, math.sin(an[i]) * r]), np.array([math.cos(an[(i + 1) % n]) * r, 0, math.sin(an[(i + 1) % n]) * r]); q = (a + b) / 2; L = np.linalg.norm(b - a); ry = -math.degrees(math.atan2(b[2] - a[2], b[0] - a[0]))
        with F.la(tuple(q), (0, ry, 0)): F.boite((0, 1.16, 0), (L, .07, .09), 'bois', C, .01); [F.boite((x, .75, 0), (.035, .8, .035), 'bois', C, 0) for x in np.linspace(-L / 2 + .2, L / 2 - .2, 7)]; F.solide((0, .75, 0), (L, .9, .14))
    V = [(0, h + 1.9, 0)] + [(math.cos(a) * (r + .55), h, math.sin(a) * (r + .55)) for a in an]; F.mail(V + [(x * .94, y - .12, z * .94) for x, y, z in V[1:]] + [(0, h - .05, 0)], [(0, 1 + (i + 1) % 8, 1 + i) for i in range(8)] + [t for i in range(8) for t in ((1 + i, 1 + (i + 1) % 8, 9 + (i + 1) % 8), (1 + i, 9 + (i + 1) % 8, 9 + i))] + [(17, 9 + i, 9 + (i + 1) % 8) for i in range(8)], 'tuile', '#6d3f5e', lisse=False); F.boule((0, h + 2., 0), .14, 8, 'metal', '#e0c27a'); F.solide((0, .17, 0), (2 * r, .34, 2 * r)); return F
@meuble('propre', portee=60.)
def haie(l=3.2, h=1.05, graine=0, col='#4a7a5a'):
    F = Forme(); q = _g(graine); F.boite((0, h * .45, 0), (l, h * .86, .7), 'feuille', nuance(col, .75), .06); [houppe(F, (x, h * q.uniform(.5, .82), q.uniform(-.14, .14)), (.42, h * .36, .46), nuance(col, q.uniform(.86, 1.2)), 7, graine * 9 + i, 8) for i, x in enumerate(np.linspace(-l / 2 + .2, l / 2 - .2, int(l / .5)))]; F.solide((0, h / 2, 0), (l, h, .78)); return F
@meuble('propre', portee=90.)
def balancoire():
    F = Forme(); B = '#8a5a4a'; [F.cyl((s * 1.5, 0, z), (s * 1.3, 2.5, 0), .06, n=7, mat='bois', col=B) for s in (-1, 1) for z in (-.7, .7)]; F.cyl((-1.6, 2.5, 0), (1.6, 2.5, 0), .06, n=8, mat='bois', col=B); [(F.tube([(x + s * .22, 2.48, 0), (x + s * .22, .5, z)], .012, 4, 'metal', '#8d86a0'), ) for x, z in ((-.65, .5), (.65, -.1)) for s in (-1, 1)]; [F.boite((x, .48, z), (.5, .04, .22), 'bois', '#c98a5a', .006) for x, z in ((-.65, .5), (.65, -.1))]; [F.solide((s * 1.4, 1.2, 0), (.2, 2.4, 1.2)) for s in (-1, 1)]; return F
@meuble(None, False, True, portee=45.)
def feuilles_sol(n=16, graine=0, t=1.7, cols='#e07a3a,#c9483a,#e0a84a,#8a4a5a'):
    F = Forme(); q = _g(graine); C = cols.split(',')
    for i in range(n):
        a, r = q.uniform(0, 6.28), t * math.sqrt(q.random())
        with F.la((math.cos(a) * r, .03 + .014 * q.random(), math.sin(a) * r), (q.uniform(-12, 12), q.uniform(0, 360), q.uniform(-12, 12))): F.brut([(0, 0, -.12), (.07, .01, 0), (0, 0, .12), (-.07, .01, 0)], [(0, 1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 3, 2), (0, 2, 1)], 'feuille', C[i % len(C)])
    return F
@meuble('propre', portee=120.)
def porte_battante(l=1.5, h=3.3):
    F = Forme(); F.boite((l / 2, h / 2, 0), (l - .02, h, .1), 'bois', '#7a4050', .014, bois=1); [F.boite((l / 2, y, s * .06), (l * .66, h * .34, .03), 'bois', '#985468', .012) for y in (h * .28, h * .7) for s in (-1, 1)]; [F.boule((l - .14, 1.1, s * .1), .05, 8, 'metal', '#e0c27a') for s in (-1, 1)]; F.solide((l / 2, h / 2, 0), (l, h, .12)); return F
@meuble('propre', portee=100.)
def pan_mur(l=4., h=3.1): F = Forme(); F.boite((0, h / 2, 0), (.3, h, l), 'brique', BR, 0, decoupe=.8); F.solide((0, h / 2, 0), (.3, h, l)); return F
@meuble(None, portee=90.)
def gravats(n=22, t=1.7, graine=0, col=BR):
    F = Forme(); q = _g(graine)
    for i in range(n): a, r = q.uniform(0, 6.28), t * math.sqrt(q.random()); k = q.uniform(.12, .46); F.boite((math.cos(a) * r, k * .3 + .18 * max(0, 1 - r / t), math.sin(a) * r), (k * 1.3, k * .7, k), 'brique' if i % 3 else 'platre', nuance(col if i % 3 else '#d8cdd6', q.uniform(.7, 1.1)), 0, (q.uniform(-35, 35), q.uniform(0, 90), q.uniform(-35, 35)))
    return F
@meuble(None, portee=60.)
def brique(): F = Forme(); F.boite((0, 0, 0), (.42, .2, .24), 'brique', BR, .01); return F
@meuble(None, portee=140.)
def lame_noire(h=3.4, r=.34):
    """Pique d'Alice : haute lame torsadée, arête rouge."""
    F = Forme(); F.tube([(0, -.4, 0), (.06, h * .35, .03), (-.05, h * .7, -.02), (.02, h, 0)], [r, r * .8, r * .42, .004], 6, 'encre', '#120a18'); [F.tube([(math.cos(a) * r * .9, 0, math.sin(a) * r * .9), (math.cos(a + .5) * r * .72 + .05, h * .4, math.sin(a + .5) * r * .72), (0, h * .98, 0)], [.035, .028, .003], 4, 'uni', '#ff2a44', lueur=.8) for a in (0, 2.1, 4.2)]; return F
@meuble(None, portee=60.)
def epee_noire():
    F = Forme(); F.prisme([(-.05, 0), (.05, 0), (.062, .9), (0, 1.18), (-.062, .9)], .018, 'encre', '#0e0914', 'z'); F.prisme([(-.012, .04), (.012, .04), (.012, .9), (0, 1.02), (-.012, .9)], .022, 'uni', '#ff2a44', 'z', lueur=.7); F.boite((0, -.02, 0), (.3, .05, .06), 'metal', '#2a1a2a', .012); F.cyl((0, -.28, 0), (0, -.03, 0), .022, n=8, mat='cuir', col='#3a1a2a'); return F
@meuble(None, portee=80.)
def collier():
    """Le collier d'Alice : anneau noir, delta rouge."""
    F = Forme(); A = [(math.cos(a) * .17, 0, math.sin(a) * .17) for a in np.linspace(0, 2 * math.pi, 25)]; F.tube(A, .018, 7, 'metal', '#1a0d16', bouts=False); [F.boule((math.cos(a) * .17, 0, math.sin(a) * .17), .026, 7, 'metal', '#5a1a2a') for a in np.arange(0, 6.2, .7854)]; F.prisme([(-.075, -.05), (.075, -.05), (0, -.19)], .03, 'uni', '#ff1f3a', 'z', lueur=1.)
    return F
@meuble(None, portee=60.)
def prothese(jambe=0):
    F = Forme(); c = '#c9ccd8'; L = .62 if jambe else .5; F.tube([(0, 0, 0), (.02, L * .5, .02), (0, L, 0)], [.05, .042, .062], 9, 'metal', c); F.boule((.02, L * .5, .02), .056, 9, 'metal', '#5a6078'); F.cyl((0, L, 0), (0, L + .06, 0), .07, n=10, mat='plastique', col='#2a2d3f'); (F.boite((.0, -.02, .06), (.09, .05, .22), 'metal', c, .02) if jambe else [F.tube([(x, 0, 0), (x * 1.5, -.08, .02), (x * 1.3, -.14, .05)], .012, 5, 'metal', c) for x in (-.03, -.01, .012, .033)]); return F
# ── le dortoir (nord) : façade à deux étages, une chambre ouverte ──
F = dans('j11'); HF = 8.6; FAC = ('brique', '#8f6a86'); SO = (.7, 'pierre', '#857a92'); x0, x1 = -28., 28.; FN = []
m.mur((x0, ZN), (x1, ZN), HF, A=None, B=FAC, bas=(None, SO), trous=[(6 - .9 - x0, 6 + .9 - x0, .95, 2.75)], ep=.3, cadre='#e6dcea')
for i, x in enumerate((-25, -21, -17, -13, -9, -5, -1, 13, 17, 21, 25)): FN.append((x, 1.85, ZN + .02, 0, 1 if i in (2, 6, 8) else 0))
for i, x in enumerate((-25, -21, -17, -13, -9, -5, -1, 3, 6, 9, 13, 17, 21, 25)): FN.append((x, 5.9, ZN + .02, 0, 1 if i in (1, 5, 9, 12) else 0))
TOIT = '#4f4468'; m.z = Z['j11']; F.prisme([(ZN + .7, HF - .1), (ZN + .7, HF + .12), (ZN - 5, HF + 4.2), (ZN - 9, HF + 4.2), (ZN - 9, HF)], 56.6, 'tuile', TOIT, 'x'); [F.boite((x, HF + 1.7, ZN - 1.), (1.9, 1.9, 2.2), 'platre', '#d5c6d6', .02) for x in ()]
for x in (-19, -7, 5, 17):
    with F.la((x, HF + 1.55, ZN - 1.1)): F.boite((0, 0, 0), (1.8, 1.8, 2.6), 'platre', '#c9b8cc', .02); F.prisme([(-1.2, .9), (1.2, .9), (0, 1.9)], 2.9, 'tuile', nuance(TOIT, .9), 'z'); F.boite((0, 0, 1.31), (1., 1.1, .03), 'uni', '#1d2440' if x != -7 else '#ffcf8a', 0, lueur=.0 if x != -7 else .8); [F.boite(c, t, 'bois', '#e6dcea', 0) for c, t in (((0, 0, 1.34), (.06, 1.1, .06)), ((0, 0, 1.34), (1., .06, .06)), ((0, -.58, 1.36), (1.3, .08, .12)), ((0, .58, 1.36), (1.2, .08, .1)))]
F.boite((0, 4.1, ZN + .2), (56, .22, .16), 'pierre', '#b9a9bc', .02, decoupe=2.5); F.boite((0, HF - .1, ZN + .3), (56, .3, .4), 'pierre', '#b9a9bc', .03, decoupe=2.5); [F.cyl((x, .1, ZN + .26), (x, HF - .2, ZN + .26), .07, n=7, mat='metal', col='#5a4c66') for x in (-15, -3, 11, 23)]
# la chambre de Bleuette
c = dans('chambre'); m.sol(1.5, -30.4, 10.5, -24, 0, 'parquet', '#a58a8a'); m.plafond(1.5, -30.4, 10.5, -24, 3.2, 'platre', '#cfc4d8'); MC = ('platre', '#c4b2dc'); BC = (1., 'bois', '#6a5284'); m.mur((1.5, ZN - .02), (10.5, ZN - .02), 3.2, A=MC, bas=BC, trous=[(3.6, 5.4, .95, 2.75)], cadre='#e6dcea'); m.mur((10.5, -30.4), (1.5, -30.4), 3.2, A=MC, bas=BC, trous=[(1., 1.95, 0, 2.12)]); m.mur((1.5, -30.4), (1.5, -24), 3.2, A=MC, bas=BC); m.mur((10.5, -24), (10.5, -30.4), 3.2, A=MC, bas=BC); P('cadre_porte', (9.02, 0, -30.4), 0, l=.95); c.boite((9.02, 1.05, -30.42), (.94, 2.1, .05), 'bois', '#7a4a6a', .01, bois=1)
[P('rideau', (6 + s * 1.3, 3.02, ZN - .28), 180, l=.8, h=2.35, col='#8a5ab0', solide=False) for s in (-1, 1)]; P('lit', (2.2, 0, -28.9), 0, col='#e08ac0', defait=1); P('lit', (4.9, 0, -29.2), 0, col='#6a5ac0'); P('table_nuit', (3.45, 0, -30.1), 0); P('lampe_table', (3.45, .56, -30.1)); P('armoire', (7., 0, -30.08), 0); P('bureau_eleve', (9.9, 0, -26.), -90); P('chaise_ecole', (9.2, 0, -26.), -90); P('decalque', (6, .008, -27.2), (-90, 0, 0), l=2.4, img='tapis_rond'); [P('affiche', (x, 1.75, z), r, img=i, l=l) for x, z, r, i, l in ((1.6, -26.4, 90, 'bal', .6), (1.6, -27.6, 90, 'dessin2', .45), (10.4, -28.4, -90, 'club', .55), (10.4, -27.5, -90, 'dessin4', .42))]; P('citrouille', (9.9, .76, -26.6), -60); P('pile_livres', (9.95, .76, -25.5)); m.lampe((3.45, 1.1, -30.), '#ffb878', 1.6, 'lampes', r=.08, halo=.3); m.lampe((9.7, 1.25, -26.6), '#ff9a3a', .8, 'lampes'); m.lampe((9., 1.2, -29.8), '#ff2438', 3., 'rouge', r=.2); m.lampe((5, 2.9, -27), '#ff3a4a', 1.2, 'rouge', r=.2)
# ── l'école (est) : grande porte et hall ──
F = dans('j21'); m.mur((XE, ZN), (XE, ZS), HF, A=None, B=FAC, bas=(None, SO), trous=[(0 - 1.6 - ZN, 1.6 - ZN, .3, 4.5)], ep=.3, cadre='#e6dcea')
for i, z in enumerate((-20, -16, -12, -8, 8, 12, 16, 20)): FN.append((XE - .02, 2.2, z, -90, 1 if i in (1, 6) else 0))
for i, z in enumerate((-20, -16, -12, -8, 8, 12, 16, 20)): FN.append((XE - .02, 6.1, z, -90, 1 if i in (3, 6) else 0))
F.mail([(XE - .7, HF, -29), (XE - .7, HF, 28), (XE + 6, HF + 4.6, 28), (XE + 6, HF + 4.6, -29), (XE + 11, HF, 28), (XE + 11, HF, -29)], [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5), (1, 4, 2), (0, 3, 5)], 'tuile', TOIT, lisse=False)
F.boite((XE - .2, 4.2, 1.5), (.16, .22, 51), 'pierre', '#b9a9bc', .02, decoupe=2.5); F.boite((XE - .3, HF - .1, 1.5), (.4, .3, 51), 'pierre', '#b9a9bc', .03, decoupe=2.5)
for i, y in enumerate((.1, .2)): F.boite((XE - 1.4 + i * .45, y - .05, 0), (2.4 - i * .9, .2 + .1 * i, 5.4 - i * .8), 'pierre', nuance(PI_, .95 + .06 * i), .02); m.bloc((XE - 1.4 + i * .45, y - .05, 0), (2.4 - i * .9, .2 + .1 * i, 5.4 - i * .8))
[P('pilier', (XE - 1.5, .1, s * 2.5), 0, h=5., t=.56, mat='pierre', col='#cbbdcb') for s in (-1, 1)]; TX = XE - .8
F.mail([(TX - 1.3, 5.1, -3.5), (TX - 1.3, 5.1, 3.5), (TX - 1.3, 6.9, 0), (TX, 5.1, -3.5), (TX, 5.1, 3.5), (TX, 6.9, 0)], [(0, 1, 2), (0, 2, 5), (0, 5, 3), (1, 4, 5), (1, 5, 2), (0, 3, 4), (0, 4, 1)], 'pierre', '#cbbdcb', lisse=False)
# la tour de l'horloge
F.boite((XE + 2.4, 10.6, 0), (6.4, 11., 7.2), 'brique', '#9a7490', 0, decoupe=2.5); [F.boite((TX + .1, y, 0), (.4, .34, 7.6), 'pierre', '#c4b4c6', .03) for y in (7.6, 15.4)]; [F.boite((TX, 5.8 if s else 0, s * 3.4), (.3, 19.2, .5), 'pierre', '#b5a3ba', .03) for s in (-1, 1)]; F.boite((TX + .04, 4.7, 0), (.1, .9, 6.6), 'brique', '#9a7490', 0); [F.boite((TX + .04, 2.2, s * 2.5), (.1, 4.5, 1.7), 'brique', '#9a7490', 0) for s in (-1, 1)]
F.mail([(TX - .5, 16.1, -4.1), (TX - .5, 16.1, 4.1), (TX + 7.3, 16.1, 4.1), (TX + 7.3, 16.1, -4.1), (TX + 3.4, 23.5, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 2, 1), (0, 3, 2)], 'tuile', '#4f4468', lisse=False); F.cyl((TX + 3.4, 23.3, 0), (TX + 3.4, 25.4, 0), .06, .02, 6, 'metal', '#e0c27a')
F.cyl((TX + .05, 11.6, 0), (TX - .16, 11.6, 0), 2.1, n=32, mat='pierre', col='#d5c6d6'); P('horloge', (TX - .2, 11.6, 0), -90, 10.6, solide=False); m.lampe((TX - 3.4, 9.6, 0), '#ffe0b0', 5., 'lampes', r=.3); m.lampe((TX - 3.6, 11.6, 0), '#ff2438', 14., 'rouge', r=.5)
F = dans('hall'); m.sol(28, -4, 37, 4, .3, 'carrelage', '#a596aa'); m.plafond(28, -4, 37, 4, 5.4, 'platre', '#8a7e94'); MH = ('platre', '#a08ca4'); BH = (1.3, 'bois', '#5a3a4a'); m.mur((28.02, 4), (28.02, -4), 5.1, y=.3, A=None, B=MH, trous=[(2.4, 5.6, 0, 4.2)]); m.mur((37, 4), (28, 4), 5.1, y=.3, A=MH, bas=BH) ; m.mur((28, -4), (37, -4), 5.1, y=.3, A=None, B=MH, bas=(None, BH)); m.mur((37, -4), (37, 4), 5.1, y=.3, A=None, B=MH, bas=(None, BH)); m.lampe((35.5, 2.6, 0), '#ff2034', 16., 'rouge', 'spot', dir=(-1, -.08, 0), cone=88, r=.25); m.lampe((32, 4.6, 0), '#ff3a4a', 2., 'rouge', r=.3); m.lampe((32, 4.6, 0), '#8aa0e0', .4, 'nuit', r=.3)
# ── le mur de la cantine (ouest) ──
F = dans('j01'); HC = 5.; m.mur((XO, ZN), (XO, ZS), HC, A=('brique', BR), B=None, bas=((.6, 'pierre', '#857a92'), None), trous=[(3.2 - 2 - ZN, 3.2 + 2 - ZN, 0, 3.1)], ep=.3, cadre=None); F.boite((XO + .1, HC, 1.5), (.7, .3, 51.4), 'pierre', '#b9a9bc', .03, decoupe=2.5); F.mail([(XO + .3, HC + .1, ZN), (XO + .3, HC + .1, ZS + 1), (XO - 6, HC + 2.6, ZS + 1), (XO - 6, HC + 2.6, ZN), (XO - 12, HC, ZS + 1), (XO - 12, HC, ZN)], [(0, 2, 1), (0, 3, 2), (3, 4, 2), (3, 5, 4), (1, 2, 4), (0, 5, 3)], 'tuile', '#5a4a5e', lisse=False)
for i, z in enumerate((-19, -14, -9, -4, 9, 14, 19)): FN.append((XO + .02, 2.4, z, 90, 1 if i in (1, 5) else 0))
F.boite((XO + .5, .06, 1.5), (.9, .12, 51), 'pierre', '#8a7f94', .02, decoupe=2.5)
F = dans('cantine'); m.sol(-39, -8, -28, 12, 0, 'carrelage', '#d0b096'); m.plafond(-39, -8, -28, 12, 4.4, 'dalle', '#cfc4c4'); CA = ('platre', '#e0c9a0'); BA = (1.1, 'metal_peint', '#b86a40'); m.mur((-28.02, -8), (-28.02, 12), 4.4, A=None, B=CA, bas=(None, BA), trous=[(9.2, 13.2, 0, 3.1)]); m.mur((-39, -8), (-39, 12), 4.4, A=CA, bas=BA); m.mur((-39, -8), (-28, -8), 4.4, A=None, B=CA, bas=(None, BA)); m.mur((-28, 12), (-39, 12), 4.4, A=None, B=CA, bas=(None, BA))
for x in (-36.4, -32.6):
    for z in (-4.6, -.4, 7.4): P('table', (x, 0, z), 90, l=2.4, prof=.8, col='#c9a27a'); [P('banc', (x + s * .75, 0, z), 90, l=2.2) for s in (-1, 1)]
P('table', (-33.2, 0, 3.6), (0, 74, 26), l=2.4, prof=.8, col='#c9a27a'); [P('chaise', (x, y, z), r) for x, y, z, r in ((-31.2, .22, 1.7, (80, 30, 10)), (-35.4, .2, 4.4, (-84, 60, 0)))]; [P('neon', (x, 4.36, z), 90) for x in (-36.4, -32.6) for z in (-4, 2, 8)]; [m.lampe((-34.5, 3.8, z), '#cfe0ff', .9, 'lampes', r=.2) for z in (-4, 8)]; P('affiche', (-38.9, 1.9, 2), 90, img='cantine', l=1., h=0.); m.lampe((-29.6, 2.2, 3.2), '#ff3a44', 4., 'rouge', r=.3)
# ── fenêtres des façades ──
dans('j11')
for i, (x, y, z, r, on) in enumerate(FN): P('fen', (x, y, z), r, l=1.7, h=1.7 if y < 5 else 1.8, allume=.72 if on else 0., rid=('#c9563a', '#7a5ab0', '#3f7a8a')[i % 3] if on else '', solide=False)
[m.lampe((x + (0 if r == 0 else .9 if r == 90 else -.9), y - .1, z + (.9 if r == 0 else 0)), '#ffb868', 1.6, 'lampes', r=.3) for x, y, z, r, on in FN if on and y < 5]
for i, (x, y, z, r, on) in enumerate(FN): m.repere(f'fen{i}', (x + (.03 if r == 90 else -.03 if r == -90 else 0), y, z + (.03 if r == 0 else 0)), r, hors=True)
[m.lampe((x + (0 if r == 0 else 1.4 if r == 90 else -1.4), y, z + (1.4 if r == 0 else 0)), '#ff2438', 3.4 if r == -90 else 2.2, 'rouge', r=.5) for i, (x, y, z, r, on) in enumerate(FN) if i % 2 == 0 or y < 4]
# ── la grille et la forêt (sud) ──
F = dans('j11'); GP = '#3a3150'
for x in np.arange(-26.6, 27, 2.8):
    if abs(x - 1.4) < 2: continue
    P('grille', (float(x), Y(x, ZS) - .05, ZS), 0, l=2.8, h=2.7, col=GP)
[P('pilier', (x, 0, ZS), 0, h=3.2, t=.6, mat='brique', col=BR) for x in (-.9, 3.4)]; m.bloc((-14.6, 2, ZS), (27.4, 5, .3)); m.bloc((16, 2, ZS), (25, 5, .3)); [m.bloc((x, 6, 11), (.4, 12, 80)) for x in (-40.2, 40.2)]; m.bloc((0, 6, 49), (80, 14, .5)); m.bloc((34, 4, 27), (12, 8, .3)); m.bloc((-34, 4, 27), (12, 8, .3))
for i in range(74):
    x, z = g.uniform(-39, 39), 29.5 + 19 * math.sqrt(g.random())
    if abs(x - 1.2) < 2.2 and z < 40: continue
    k = i % 4; P(*(('cime', (x, Y(x, z) - .2, z), g.uniform(0, 360), g.uniform(.9, 1.4)) if k else ('sapin_plie', (x, Y(x, z) - .2, z), g.uniform(0, 360), g.uniform(1., 1.5))), **(dict(h=8.4, col=('#2f5a5a', '#3a4a6a', '#4a3f66')[i % 3], graine=i % 3) if k else dict(h=7.5, col='#2c4a52', pointe='#4a7a80', graine=i % 2)))
# ── arbres du jardin ──
ARB = [(-20, -17, 0, 1.05), (-8.5, -18.5, 1, 1.1), (-1.5, -13, 2, 1.), (11, -17.6, 3, 1.12), (21, -19, 0, 1.), (22.5, -9, 1, 1.05), (9.6, -5.4, 4, .95), (-5.6, -5., 0, 1.05), (-21.6, -5.6, 3, 1.1), (-23.4, 6.2, 4, 1.), (-9.2, 9.6, 1, 1.05), (9.4, 8.4, 0, 1.08), (21.6, 9.4, 3, 1.08), (22.4, 19.4, 1, 1.), (10.8, 19.2, 2, 1.1), (-5.6, 20.4, 3, 1.05), (-24.2, 21.4, 0, 1.1)]
PAL = (('#e08a3a', '#c9502f'), ('#c9483f', '#8a2f4a'), ('#e6b04a', '#d97a35'), ('#a5466a', '#d9704a'))
for i, (x, z, k, e) in enumerate(ARB):
    y = Y(x, z) - .1; r = g.uniform(0, 360)
    if k == 4: P('arbre_sec', (x, y, z), r, e, h=7., graine=i % 3, col='#4a3a4e')
    else: P('feuillu', (x, y, z), r, e, h=7.4, col=PAL[k][0], col2=PAL[k][1], tronc='#5f4452', graine=i % 3, nb=7, large=1.1)
    P('feuilles_sol', (x + .6, Y(x, z), z + .5), r, graine=i % 3, t=2.2, n=20); m.repere(f'arbre{i}', (x, Y(x, z), z), 0, hors=True)
P('geant', (-15, Y(-15, 15) - .2, 15), 40, h=11.5, col='#d9673a', col2='#a53a4a', tronc='#6a4a50', graine=5, large=1.5); [P('feuilles_sol', (-15 + dx, Y(-15 + dx, 15 + dz), 15 + dz), 30, graine=1, t=2.6, n=24) for dx, dz in ((3, 1), (-2, -3), (1, 3.4), (-3.4, 1))]
P('bassin', (14.5, 0, -12.5)); P('kiosque', (-13.4, -.02, -12.2), 0); P('balancoire', (16.6, Y(16.6, 14.6) - .02, 14.6), 24); P('citrouille', (-13.4, .36, -12.2), 30)
for x, z, r in ((7.4, 3.6, 188), (-3.4, 4.5, 176), (9.4, -10.4, 60), (-9.2, -8., -30), (18.4, 3., 185), (4.6, 15.6, -90), (-11.6, 6.2, 150)): P('banc_public', (x, Y(x, z) - .01, z), r)
for x, z, r in ((-17.6, -1.4, 10), (-2.2, 10.4, -80), (15.4, -5.6, 4), (18.8, -4.9, 0), (-1.4, 15., 92), (14.2, 6.2, 4), (-20.4, 11.8, 60), (7.8, 24, 0), (-6, 24.4, 0), (-19.4, 23.8, 0), (18, 23.8, 0), (-5.2, -10.8, 60), (.6, -18.8, 90), (11.4, -21.4, 90), (24.4, -15, 90)): P('haie', (x, Y(x, z) - .05, z), r, graine=int(abs(x)) % 3)
LP = [(9.6, -1.6, 90), (-7, 5.6, 180), (3.6, 21.4, -90), (3.2, -12.6, 90), (22.6, 2.8, 180), (-16.4, 6., 90)]
for x, z, r in LP: P('lampadaire', (x, Y(x, z), z), r, h=4.2, col='#3a3350'); q = math.radians(r); m.lampe((x + math.sin(q) * .92, 3.7 + Y(x, z), z + math.cos(q) * .92), '#ffc27a', 5.2, 'lampes', r=.1, halo=.6); m.repere(f'lampe{LP.index((x, z, r))}', (x + math.sin(q) * .92, 3.7, z + math.cos(q) * .92), r, hors=True)
[P('buisson', (x, 0, z), 0, t=.9, graine=i % 3, col=('#5a7a4a', '#8a5a4a')[i % 2], solide=False) for i, (x, z) in enumerate(((-26.8, -11), (-26.8, 11.4), (-26.6, -21.5), (26.6, -14), (26.6, 13.4), (26.4, 21), (-11, -22.8), (3, -23), (9.4, -23), (15, -23), (-23, -22.8), (17.6, -14.8), (11.5, -14.6)))]
for i in range(70):
    x, z = g.uniform(-26.5, 26.5), g.uniform(-22.5, 26)
    if dch(x, z) < 1.4: continue
    P(*(('herbe', 'fleurs', 'feuilles_sol', 'herbe', 'feuilles_sol')[i % 5], (x, Y(x, z), z), g.uniform(0, 360)), **(dict(t=.7, n=16, graine=i % 2, col='#7a9a5c') if i % 5 in (0, 3) else dict(t=.7, graine=0) if i % 5 == 1 else dict(graine=i % 3)))
# ── lumières ──
m.lampe((0, 0, 0), '#9ab8ff', .95, 'nuit', 'soleil', dir=(.42, -.78, .5), r=.012); m.lampe((0, 0, 0), '#ff4a5a', .5, 'rouge', 'soleil', dir=(-.86, -.42, .12), r=.03)
[m.lampe(p, '#ff2438', f, 'rouge', r=.5) for p, f in (((14.5, 2.4, -12.5), 7.), ((-13.4, 2.6, -12.2), 5.), ((0, 5., 8), 6.), ((-12, 4.6, 8), 5.))]
# ── le vide noir ──
F = dans('vide'); CV = (0., 94.); R = 24.; F.quad((-60, -14, 61), (60, -14, 61), (60, 34, 61), (-60, 34, 61), 'uni', '#050408', double=True)
def ondes(X, Z_): r = np.hypot(X - CV[0], Z_ - CV[1]); return .045 * np.sin(r * 1.5) * np.exp(-r / 11.) - 6. * s_(R - 3, R + 4, r) ** 2
def noir(X, Z_, ny): r = np.hypot(X - CV[0], Z_ - CV[1]); h = lambda c: np.array(coul(c), float); q = (.5 + .5 * np.cos(r * 1.5))[..., None]; return h('#2c3150') + (h('#76809f') - h('#2c3150')) * q * np.exp(-r / 13.)[..., None]
m.terrain(-28, 66, 28, 122, ondes, .8, 'encre', noir, 5.)
[m.bloc((CV[0] + math.cos(a) * 21.6, 2, CV[1] + math.sin(a) * 21.6), (.6, 6, 5.8), (0, -math.degrees(a), 0)) for a in np.arange(0, 6.28, math.pi / 12)]
for i, (a, r, y, n, e, ro) in enumerate(((.5, 27, 8, 'feuillu', 1.1, (165, 0, 20)), (1.35, 29, 3.4, 'fen', 2.2, (0, 200, 18)), (2.1, 26, 10, 'banc_public', 1.6, (120, 40, 0)), (2.9, 29, 5.6, 'arbre_sec', 1.2, (190, 0, -20)), (3.6, 26.5, 11, 'fen', 2., (20, 20, -30)), (4.2, 28.5, 6, 'lampadaire', 1.4, (150, 60, 0)), (4.9, 28, 12, 'feuillu', 1., (200, 40, 0)), (5.5, 27, 4.6, 'fen', 2.4, (-14, -30, 12)), (6.05, 29, 9.4, 'balancoire', 1.5, (170, 30, 10)), (.95, 27, 13, 'arbre_sec', 1.1, (170, 80, 0)))): P(n, (CV[0] + math.cos(a) * r, y, CV[1] + math.sin(a) * r), ro, e, solide=False, **(dict(h=7.4, col='#6a7090', col2='#8a90b0', tronc='#3a3f5a', graine=0) if n == 'feuillu' else dict(h=7., graine=1, col='#4a4f70') if n == 'arbre_sec' else dict(l=1.7, h=1.7, allume=.8, col='#cfd8ff') if n == 'fen' else dict(h=4.2, col='#3a3350') if n == 'lampadaire' else {}))
m.lampe((0, 13, 94), '#dfe6ff', 260., 'vide', 'spot', dir=(0, -1, 0), cone=46, r=.6); m.lampe((0, 2.4, 84), '#8a9ae0', 2.4, 'vide', r=.5); m.lampe((0, 7., 112), '#ff2438', 22., 'rouge', r=.8); m.lampe((0, 14, 94), '#ff3a50', 70., 'rouge', 'spot', dir=(0, -1, 0), cone=70, r=.6)
# ── objets du script, repères ──
for a in (dict(nom='vitre_rouge'), dict(nom='pan_mur'), dict(nom='gravats'), dict(nom='brique'), dict(nom='lame_noire'), dict(nom='epee_noire'), dict(nom='collier'), dict(nom='prothese'), dict(nom='porte_battante', h=4.15)): (lambda n: P.cle(n, _nom=n, **a))(a.pop('nom'))
P.cle('prothese', _nom='prothese_jambe', jambe=1); P.cle('lame_noire', _nom='lame_courte', h=1.9, r=.24)
for n, p, r in (('depart', (6, 0, -26.6), 180), ('fenetre', (6, .95, -24), 180), ('sous_fenetre', (6, 0, -22.4), 180), ('kiosque', (-13.4, .36, -12.2), 0), ('vieil_arbre', (-11.6, .3, 13.4), 60), ('bassin', (14.5, 0, -12.5), 0), ('porte', (28, .3, 0), -90), ('hall', (32, .3, 0), -90), ('pelouse', (2, 0, 3), 0), ('grille', (1.25, 0, 25.6), 180), ('trou', (-28, 0, 3.2), 90), ('cantine', (-33.4, 0, 1.4), 90), ('vide', (0, .05, 102), 180), ('vide_centre', (0, .05, 94), 0)): m.repere(n, p, r)
m.cuire(apercu='apercu' in sys.argv)
