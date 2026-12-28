"""La campagne du monde coloré : la ferme de Daniel (maison et grange visitables, enclos, champ, barrière à lanternes), le grand chemin,
la maison de Claire, le village abandonné à la statue brisée, la forêt, l'arbre à l'affût, l'église en ruine de Xister. Nord = z négatif."""
import sys; from foret_mobilier import *; from foret_mobilier import _g
m = Monde('campagne', 9, couches=('jour', 'soir', 'nuit', 'lanternes'), ciel={'jour': (('#a9c8f4', .30), ('#f2ecdf', .25), ('#8a8e88', .05)), 'soir': (('#6a5aa8', .2), ('#ff9468', .26), ('#1c1626', .0)), 'nuit': (('#2a3a72', .15), ('#38508a', .11), ('#06080f', .0))}, volume=(2.4, 1.7), nav=.55); P = Mobilier(m)
X0, X1, Z0, Z1 = -62., 62., -62., 60.; g = np.random.default_rng(21)
def s_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ── plan ──
FERME = (-54., -26., -14., 22.); PORTAIL = (-14., 4.)                                                                    # x0 z0 x1 z1 ; la barrière s'ouvre à l'est
MAIS = (-29.5, -19., -19.5, -11.); GRAN = (-52., -15., -38., -4.); CLAI = (-4., -52., 5., -45.); HOPI = (42., -24., 53., -16.); EGLI = (-54., 35., -36., 46.)
ETANG = (-46.5, -21., 5., 3.); PLACE = (35., -3., 11.); AFFUT = (24., 41.)
CHEM = [[(2, 58), (3, 48), (0, 38), (-2, 28), (-1, 16), (0, 4), (1, -10), (0, -24), (.5, -36), (.5, -44)], [(0, 4), (-7, 4.6), (-14, 4), (-22, 3.5), (-30, 1), (-37, -3), (-38, -8)], [(-22, 3.5), (-24, -4), (-24.5, -10)], [(-30, 1), (-33, 9), (-36, 14)], [(0, -4), (10, -6), (20, -4), (27, -3)], [(0, 38), (9, 41), (17, 40), (24, 43)], [(3, 48), (-8, 49), (-20, 45), (-30, 41), (-36, 40.5)], [(-2, 28), (-12, 32), (-20, 45)], [(24, 43), (34, 38), (38, 28), (36, 14), (35, 8)]]
def _dseg(X, Z, L):
    d = np.full(np.shape(X), 99.)
    for (a, b), (c, e) in zip(L[:-1], L[1:]): u, v = c - a, e - b; t = np.clip(((X - a) * u + (Z - b) * v) / (u * u + v * v), 0, 1); d = np.minimum(d, np.hypot(X - a - t * u, Z - b - t * v))
    return d
def dch(X, Z, S=CHEM): return np.min([_dseg(X, Z, L) for L in S], 0)
def drect(X, Z, r): return np.maximum(np.maximum(r[0] - X, X - r[2]), np.maximum(r[1] - Z, Z - r[3]))
def detang(X, Z): return np.sqrt(((X - ETANG[0]) / ETANG[2]) ** 2 + ((Z - ETANG[1]) / ETANG[3]) ** 2) + .05 * np.sin(np.arctan2(Z - ETANG[1], X - ETANG[0]) * 4)
def dplace(X, Z): return np.hypot(X - PLACE[0], Z - PLACE[1])
def haut(X, Z):
    X, Z = np.asarray(X, float), np.asarray(Z, float); y = .42 * np.sin(.17 * X + .8) * np.cos(.15 * Z) + .26 * np.sin(.35 * X - .27 * Z + 1.) + .9 * s_(24, 40, Z)
    y = y * s_(-1, 9, drect(X, Z, FERME)) + .12 * np.sin(X * .3) * np.sin(Z * .27) * (1 - s_(-1, 9, drect(X, Z, FERME)))
    for r, k in ((MAIS, 0), (GRAN, 0), (CLAI, .15), (HOPI, .25)): y = y + (k - y) * (1 - s_(.6, 3.2, drect(X, Z, r)))
    y = y + (1.2 - y) * (1 - s_(1., 4., drect(X, Z, EGLI))); y = y + (.25 - y) * (1 - s_(17, 22, dplace(X, Z))); y = y + (1.0 - y) * (1 - s_(3.4, 6., np.hypot(X - AFFUT[0], Z - AFFUT[1])))
    y = y - .07 * (1 - s_(.9, 1.8, dch(X, Z))); y = y - .75 * (1 - s_(.55, 1.12, detang(X, Z)))
    return y + 7. * s_(53.5, 61, np.abs(X) + 1.1 * np.sin(Z * .25)) + 7. * s_(-54.5, -61, Z + np.sin(X * .23)) + 7. * s_(52., 59.5, Z + np.sin(X * .23)) * s_(3., 5., np.abs(X - 2))
Y = lambda x, z: float(haut(x, z))
def couleur(X, Z, ny):
    h = lambda c: np.array(coul(c), float); mx = lambda a, b, t: a + (b - a) * np.asarray(t, float)[..., None]; fo = s_(24, 34, Z + 2.5 * np.sin(X * .21)); fe = 1 - s_(-1, 1.5, drect(X, Z, FERME))
    c = np.zeros(X.shape + (3,)) + h('#78b058'); c = mx(c, h('#b4c85a'), .6 * (.5 + .5 * np.sin(X * .23 + 1.4 * np.sin(Z * .19 + 1)))); c = mx(c, h('#4f9a6a'), .45 * (.5 + .5 * np.sin(X * .13 - Z * .21 + 2))); c = mx(c, h('#d9b45c'), .75 * s_(.3, .75, np.sin(X * .11 + 2) * np.sin(Z * .13 + .6)) * (1 - fe) * (1 - fo))
    f = np.zeros(X.shape + (3,)) + h('#496a50'); f = mx(f, h('#6f5470'), .6 * (.5 + .5 * np.sin(X * .41 + 1.6 * np.sin(Z * .33)))); c = mx(c, f, fo); c = mx(c, h('#8a5a4a'), s_(.84, .66, ny) * .8)
    co = np.maximum.reduce([1 - s_(5.5, 8., np.hypot(X + 32.5, Z + 2.5)), 1 - s_(.4, 1.8, drect(X, Z, GRAN)), 1 - s_(.4, 1.6, drect(X, Z, MAIS))]); c = mx(c, h('#c99a66'), co * .85); ch = ((X > -34.5) & (X < -18.5) & (Z > 10.5) & (Z < 20)) * 1.; c = mx(c, h('#7a5240'), ch * .9); c = mx(c, h('#a8764e'), ch * (.5 + .5 * np.sin(Z * 4.2)) * .8)
    v = 1 - s_(10.5, 18, dplace(X, Z) + 1.4 * np.sin(np.arctan2(Z + 3, X - 35) * 6)); c = mx(c, h('#a08a8c'), v * .85); c = mx(c, h('#c4b4a6'), (1 - s_(9.6, 10.6, dplace(X, Z))) * (.75 + .25 * np.sign(np.sin(dplace(X, Z) * 3.2)))); c = mx(c, h('#cf9c62'), 1 - s_(.9, 1.9, dch(X, Z))); e = detang(X, Z); c = mx(c, h('#d9c08a'), 1 - s_(1.05, 1.3, e)); c = mx(c, h('#3f6f8a'), 1 - s_(.8, 1., e)); return c
def matiere(X, Z, ny): q = np.full(X.shape, M['herbe']); q[dch(X, Z) < 1.3] = M['terre']; q[(X > -34.5) & (X < -18.5) & (Z > 10.5) & (Z < 20)] = M['terre']; q[dplace(X, Z) < 10.3] = M['pierre']; q[ny < .7] = M['roche']; return q
# ── zones ──
XS, ZS = (-62, -34, -8, 24, 62), (-62, -28, 0, 28, 60)
[m.zone(f'{"abcd"[j]}{i}', (XS[i], -2, ZS[j]), (XS[i + 1], 14, ZS[j + 1]), ext=True) for j in range(4) for i in range(4)]
SOLH = .06; HM, HG, HC, HH = 2.7, 3.6, 2.6, 3.
m.zone('maison', (MAIS[0], 0, MAIS[1]), (MAIS[2], HM + SOLH, MAIS[3])); m.zone('grange', (GRAN[0], 0, GRAN[1]), (GRAN[2], 7.4, GRAN[3])); m.zone('claire', (CLAI[0], .1, CLAI[1]), (CLAI[2], HC + .3, CLAI[3])); m.zone('hopital', (HOPI[0], .2, HOPI[1]), (HOPI[2], HH + .4, HOPI[3])); ZN = {z['nom']: i for i, z in enumerate(m.zones)}
m.terrain(X0, Z0, X1, Z1, haut, pas=1.22, mat=matiere, col=couleur, dens=5.4); [m.bloc(c, t) for c, t in (((0, 4, -57.6), (124, 14, 1)), ((0, 4, 56.6), (124, 14, 1)), ((-57.4, 4, 0), (1, 14, 124)), ((57.4, 4, 0), (1, 14, 124)))]
def batisse(r, h, y=0., n=(), s=(), e=(), o=(), dehors=('bois', '#b5483c'), dedans=('bois', '#a8764e'), sol=('parquet', '#9a7258'), plaf='#8a6a58', bas=None, toit='#5a4a66', faite=2.2, axe='x', deb=.6, plinthe='#4a332f'):
    """Bâtiment rectangulaire ; trous en coordonnées absolues (début, fin, bas, haut). faite : hauteur du toit au-dessus des murs."""
    x0, z0, x1, z1 = r; k = dict(y=y, A=dehors, B=dedans, plinthe=plinthe, bas=(bas, None)); m.mur((x0, z0), (x1, z0), h, trous=[(a - x0, b - x0, c, d) for a, b, c, d in n], **k); m.mur((x1, z1), (x0, z1), h, trous=[(x1 - b, x1 - a, c, d) for a, b, c, d in s], **k); m.mur((x0, z1), (x0, z0), h, trous=[(z1 - b, z1 - a, c, d) for a, b, c, d in o], **k); m.mur((x1, z0), (x1, z1), h, trous=[(a - z0, b - z0, c, d) for a, b, c, d in e], **k)
    if sol: m.sol(x0, z0, x1, z1, y, *sol)
    if plaf: m.plafond(x0, z0, x1, z1, y + h, 'bois', plaf)
    if not faite: return
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; L, W = (x1 - x0, z1 - z0) if axe == 'x' else (z1 - z0, x1 - x0); m.z = m._zone((cx, y + h + 1, cz + 60)) if False else m._zone((cx, y + h + .6, z1 + 3)); F = m.fixe; a = math.degrees(math.atan2(faite, W / 2)); lg = math.hypot(faite, W / 2) + deb
    with F.la((cx, y + h, cz), 0 if axe == 'x' else 90):
        for sg in (-1, 1):
            with F.la((0, faite + .05, 0), (sg * a, 0, 0)):
                F.boite((0, 0, sg * lg / 2), (L + 2 * deb, .12, lg), 'tuile', toit, .02, decoupe=2.2); F.boite((0, .1, sg * (lg - .06)), (L + 2 * deb + .05, .1, .14), 'bois', nuance(toit, 1.4), .02, decoupe=2.2, bois=0)
            F.solide((0, faite / 2 + .1, sg * W / 4), (L + deb, .14, lg), (sg * a, 0, 0))
            nn = max(3, int(faite / .34)); [F.boite((sg * (L / 2 - .06), (i + .5) * faite / nn, 0), (.14, faite / nn, W * (1 - (i + .5) / nn) + .1), 'bois', nuance(dehors[1], .96 + .08 * (i % 2)), .008, bois=2, decoupe=2.4) for i in range(nn)]
        F.boite((0, faite + .1, 0), (L + 2 * deb, .16, .26), 'bois', nuance(toit, 1.4), .03, decoupe=2.4, bois=0)
def fen(x, y, z, r, l=1.6, h=1.3, rid='#e8b86a', **k): fenetre_mur(m, P, x, y, z, r, l, h, rid, col='#f0e6d6', vitre='#ffe2b0', **k)
@meuble(None, portee=110.)
def volets(l=1.6, h=1.3, col='#4f6f9a'): F = Forme(); [(F.boite((s * (l / 2 + .32), 0, .03), (.56, h + .1, .05), 'bois', col, .01, bois=1), [F.boite((s * (l / 2 + .32), y, .06), (.5, .07, .02), 'bois', nuance(col, .8), .004, bois=0) for y in (-h * .32, 0, h * .32)]) for s in (-1, 1)]; F.boite((0, -h / 2 - .12, .14), (l + .2, .2, .26), 'bois', '#8a5a44', .015, bois=0); [F.boule((-l / 2 + .15 + i * .22, -h / 2 + .06, .16), (.09, .1, .08), 6, 'papier', c) for i, c in enumerate(('#ff8fb4', '#ffd45a', '#ffffff', '#ff8fb4', '#b48cff', '#ffd45a', '#ff8fb4')[:int(l / .23)])]; return F
# ═══ la maison de Daniel ═══
BL, BOI = ('platre', '#efe2cc'), ('bois', '#b08a6a'); x0, z0, x1, z1 = MAIS
batisse(MAIS, HM, SOLH, s=[(-25.05, -23.95, 0, 2.12), (-28.6, -27., .95, 2.25), (-22.2, -20.6, .95, 2.25)], e=[(-16.2, -14.6, .95, 2.25)], n=[(-26., -24.4, .95, 2.25)], dehors=BL, dedans=('platre', '#e6cfa8'), bas=(.75, 'pierre', '#9a8a94'), toit='#4a6a94', plaf='#a07a5c', faite=2.7, plinthe='#6a4a3c')
yf = SOLH + 1.6; [(fen(x, yf, z, r), P('volets', (x + dx, yf, z + dz), r2)) for x, z, r, r2, dx, dz in ((-27.8, z1, 180, 0, 0, .1), (-21.4, z1, 180, 0, 0, .1), (x1, -15.4, -90, 90, .1, 0), (-25.2, z0, 0, 180, 0, -.1))]
porte_mur(m, P, -24.5, z1, 'x', 1.1, col='#7a5240'); m.repere('p_maison', (-25.05, SOLH, z1), 0); E = lambda *a, **k: P(*a, **k); m.z = ZN['maison']
E('cheminee', (x0 + .34, SOLH, -15), 90, l=1.9); E('decalque', (-26.6, SOLH + .006, -15), (-90, 0, 90), l=2.8, h=1.9, img='tapis'); E('fauteuil', (-26.9, SOLH, -16.6), 40, col='#a8764e'); E('fauteuil', (-26.7, SOLH, -13.4), 140, col='#6a8a6a'); E('table', (-22.8, SOLH, -13.6), 0, l=2., prof=.95); [E('chaise', (-22.8 + x, SOLH, -13.6 + z), r) for x, z, r in ((-.5, .85, 180), (.5, .85, 180), (-.5, -.85, 0), (.55, -.9, 8))]; E('lampe_table', (-22.2, SOLH + .775, -13.7)); E('cuisiniere', (-20.3, SOLH, -18.5)); E('comptoir', (-21.9, SOLH, -18.55), 0, l=2.2, col='#6a8a94'); E('etagere', (-23.6, SOLH, -18.72), 0, l=1., h=1.9, graine=3, n=4); E('lit', (-28.6, SOLH, -17.8), 0, col='#c9803a'); E('table_nuit', (-27.6, SOLH, -18.6)); E('bougie', (-27.6, SOLH + .56, -18.6)); E('armoire', (x1 - .34, SOLH, -12.2), -90, col='#a07a5c'); E('plante', (-20.2, SOLH, -13.9), h=1., graine=3); E('cadre', (-20.6 + .98, 1.7, -17.2), -90, img='photo', l=.6, h=.46); E('horloge', (-26.9, 2.3, z1 - .1), 180); E('commode', (-28.8, SOLH, -11.5), 180, l=.9); E('pile_livres', (-28.7, SOLH + .85, -11.5)); E('suspension', (-22.8, HM + SOLH, -13.6), h=.75, col='#c9803a')
for x, z, y, f in ((-22.8, -13.6, 1.62, 1.1), (x0 + .95, -15, .6, 1.35), (-27.5, -18.4, 1.05, .32)): m.lampe((x, y, z), '#ffb868', f, 'lanternes', r=.12, halo=.3)
# porche
m.z = m._zone((-24.5, .5, -9)); F = m.fixe; F.boite((-24.5, .0, -10.1), (4.4, .12, 1.7), 'bois', '#a07a5c', .02, bois=0, decoupe=1.2); [F.boite((-24.5 + s * 2., 1.2, -9.45), (.14, 2.4, .14), 'bois', '#7a5240', .02, bois=1) for s in (-1, 1)]; F.boite((-24.5, 2.48, -10.1), (4.8, .12, 2.), 'tuile', '#4a6a94', .02, (10, 0, 0), decoupe=1.6); F.boite((-22.5 - 7.5 + .8, HM + 2.2, -17.), (.9, 2.6, .9), 'brique', '#a8604e', .03); F.solide((-24.5, .0, -10.1), (4.4, .12, 1.7)); P('banc', (-26., .06, -10.6), 0, l=1.2); P('lanterne_main', (-22.9, .06, -10.3), 20)
# ═══ la grange ═══
x0, z0, x1, z1 = GRAN; RO, HE = ('bois', '#b5483c'), 3.1
batisse(GRAN, HG, SOLH, e=[(-11.2, -7.6, 0, 3.2)], s=[(-49.9, -48.8, 0, 2.12), (-45.6, -44.4, 1.6, 2.5), (-41.4, -40.2, 1.6, 2.5)], n=[(-46.6, -45.4, 1.6, 2.5)], dehors=RO, dedans=('bois', '#a8805e'), sol=('terre', '#b08a62'), plaf=None, toit='#5f4a5c', faite=3.6, deb=.8)
m.repere('p_grange', (x1, SOLH, -11.2), -90); m.repere('p_grange_b', (x1, SOLH, -7.6), 90); m.repere('p_grange_s', (-49.9, SOLH, z1), 0); porte_mur(m, P, -49.35, z1, 'x', 1.1, col='#f0e6d6'); m.z = m._zone((-36, 2, -9)); F = m.fixe
for z in (-11.36, -7.44): F.boite((x1 + .1, 1.7, z), (.1, 3.4, .22), 'bois', '#f0e6d6', .01, bois=1)
F.boite((x1 + .1, 3.34, -9.4), (.1, .2, 4.4), 'bois', '#f0e6d6', .01, bois=2); [F.boite((x1 + .1, 1.75, z), (.08, 3.5, .16), 'bois', '#f0e6d6', .01, bois=1) for z in (z0 + .1, z1 - .1)]; F.boite((x1 + .12, 5., -9.5), (.12, 1.3, 1.5), 'uni', '#2a1a22', .01); [F.boite((x1 + .16, 5. + dy, -9.5 + dz), (.1, a, b), 'bois', '#f0e6d6', .01) for dy, dz, a, b in ((.7, 0, .14, 1.7), (-.7, 0, .14, 1.7), (0, .8, 1.5, .14), (0, -.8, 1.5, .14))]
m.z = ZN['grange']; F = m.fixe; ME = -43.6; F.boite(((x0 + ME) / 2, HE - .07, (z0 + z1) / 2), (ME - x0 - .1, .14, z1 - z0 - .16), 'bois', '#a07a5c', .01, bois=0, decoupe=1.4); F.solide(((x0 + ME) / 2, HE - .07, (z0 + z1) / 2), (ME - x0, .14, z1 - z0))
for x in (-51.7, -47.8, -43.7): [F.boite((x, HE / 2, z), (.2, HE, .2), 'bois', '#7a5240', .02, bois=1) for z in (-12.4, -6.6)]; [F.solide((x, HE / 2, z), (.22, HE, .22)) for z in (-12.4, -6.6)]; F.boite((x, HE - .22, -9.5), (.18, .2, 10.8), 'bois', '#7a5240', .02, bois=2, decoupe=1.6)
for z in (-12.4, -6.6): F.boite((-38.4, 2.2, z), (.2, 4.4, .2), 'bois', '#7a5240', .02, bois=1)
for x in (-51.2, -47.8, -44.4, -41): F.boite((x, HG + .1, -9.5), (.2, .24, 10.9), 'bois', '#7a5240', .02, bois=2, decoupe=1.8); F.boite((x, HG + 1.8, -9.5), (.16, 3.4, .16), 'bois', '#7a5240', .02, bois=1); [F.tube([(x, HG + .1, -9.5 + s * 2.6), (x, HG + 2.3, -9.5 + s * .3)], .08, 6, 'bois', '#7a5240') for s in (-1, 1)]
[F.boite((ME, HE + y, (z0 + -7.1) / 2 + .8), (.07, .1, 6.3), 'bois', '#7a5240', .01, bois=2, decoupe=1.4) for y in (.5, .98)]; [F.boite((ME, HE + .5, z), (.1, 1.04, .1), 'bois', '#7a5240', .01, bois=1) for z in np.linspace(-13.4, -6.9, 5)]; F.solide((ME, HE + .5, -10.15), (.12, 1.1, 6.6))
# escalier le long du mur sud, vers l'ouest
N_ = 15; [F.boite((-39.2 - i * .3, (i + .5) * HE / N_ + SOLH / 2, -4.75), (.32, .06, 1.2), 'bois', '#a07a5c', .01, bois=2) for i in range(N_)]; [F.boite((-41.35, HE / 2, -4.75 + s * .62), (5.4, .2, .07), 'bois', '#7a5240', .01, (0, 0, -34.6), bois=0) for s in (-1, 1)]; F.solide((-41.36, HE / 2 - .1, -4.75), (5.45, .16, 1.24), (0, 0, -34.6)); F.boite((-41.35, HE / 2 + 1.05, -5.36), (5.4, .08, .08), 'bois', '#7a5240', .01, (0, 0, -34.6), bois=0)
@meuble('propre', portee=45.)
def couchage(col='#c9803a', graine=0): F = Forme(); g = _g(graine); coussin(F, (0, .1, 0), (.86, .2, 1.9), 'paille', '#d9b868', .35, 4); coussin(F, (0, .24, -.68), (.6, .13, .34), 'tissu', '#f4ecdc', .7, 4); coussin(F, (g.uniform(-.04, .04), .23, .3), (.9, .12, 1.3), 'tissu', col, .4, 4, (0, g.uniform(-6, 6), 0)); F.solide((0, .12, 0), (.8, .24, 1.8)); return F
LITS = [(x, z) for z, xs in ((-13.9, (-51.2, -50., -48.8, -47.6, -46.4, -45.2)), (-10.6, (-51.2, -50., -48.8, -47.6, -46.4)), (-7.6, (-51.2, -50., -48.8, -47.6, -46.4)), (-5.1, (-51.2,))) for x in xs]
for i, (x, z) in enumerate(LITS): P('couchage', (x, HE, z), 0 if z < -13 else 0, col=('#c9803a', '#6a8a94', '#a85a5a', '#7a6aa0')[(i * 7) % 4], graine=i % 2)
P('caisse', (-49.8, HE, -4.9), 8, t=.5); P('bougie', (-49.8, HE + .5, -4.9)); P('pile_livres', (-48.9, HE, -5.)); P('tapis_', (0, 0, 0)) if False else None; P('decalque', (-46.6, HE + .006, -9.1), (-90, 0, 0), l=2.2, img='tapis_rond')
# rez-de-chaussée : box, foin, établi, longue table
@meuble('propre', portee=60.)
def meule(t=1.6, graine=0): F = Forme(); [F.boule((x * t, y * t, z * t), np.array(r) * t, 13, 'paille', nuance('#d9b45c', k), bruit=.13, graine=graine + i) for i, (x, y, z, r, k) in enumerate(((0, .2, 0, (.62, .46, .56), 1.), (.08, .56, .04, (.4, .3, .36), 1.1), (-.42, .08, .3, (.3, .2, .26), .9)))]; F.solide((0, .35 * t, 0), (1. * t, .8 * t, .9 * t)); return F
P('meule', (-50.4, SOLH, -13.4), 20, t=1.7); P('meule', (-39.6, SOLH, -13.6), 70, t=1.4, graine=3); [P('ballot', p, r) for p, r in (((-48.2, SOLH, -14.3), 4), ((-47., SOLH, -14.2), -6), ((-47.6, SOLH + .48, -14.3), 2), ((-39.2, SOLH, -12.), 88), ((-46., SOLH, -14.3), 10))]; [P('barriere', (-49.9, SOLH, z), 0, 1., l=3.4) for z in (-10.6,)]; P('barriere', (-48.1, SOLH, -13.9), 90, l=1.6) if False else None; P('table', (-46.4, SOLH, -8.4), 90, l=3., prof=.9, col='#a07a5c'); [P('banc', (-46.4 + s * .85, SOLH, -8.4), 90, l=2.6, col='#8a6248') for s in (-1, 1)]; P('lanterne_main', (-46.4, SOLH + .775, -8.9)); P('tonneau', (-42.7, SOLH, -14.4)); P('tonneau', (-42., SOLH, -14.2), 40); P('caisse', (-44.6, SOLH, -14.3), 12, t=.7); P('carton', (-43.6, SOLH, -4.6), 5) if False else None
@meuble('propre', portee=60.)
def outils_ferme():
    F = Forme(); F.boite((0, 1.35, .03), (2., .1, .05), 'bois', '#7a5240', .01, bois=0)
    for i, x in enumerate((-.8, -.35, .1, .55)): F.cyl((x, .1, .1), (x + .04, 1.5, .08), .02, n=6, mat='bois', col='#b0906a'); [lambda: [F.tube([(x + d, .1, .1), (x + d, -.0 + .02, .14)], .012, 4, 'metal', '#8a859c') for d in (-.09, -.03, .03, .09)] and F.boite((x, .16, .1), (.22, .03, .03), 'metal', '#8a859c', .004), lambda: F.boite((x, .16, .1), (.22, .3, .03), 'metal', '#8a859c', .01), lambda: F.boite((x + .1, .1, .1), (.3, .06, .05), 'metal', '#8a859c', .01), lambda: F.tube([(x + .02, .2, .1), (x + .2, .12, .1), (x + .42, .22, .1)], [.02, .016, .005], 5, 'metal', '#8a859c')][i]()
    F.solide((0, .7, .08), (2., 1.4, .16)); return F
P('outils_ferme', (-41.8, SOLH, z0 + .1), 0)
@meuble('propre', portee=90.)
def pantin():
    """Mannequin d'entraînement en paille."""
    F = Forme(); F.cyl((0, 0, 0), (0, 1.9, 0), .06, n=7, mat='bois', col='#7a5240'); F.boite((0, 1.35, 0), (1.3, .08, .08), 'bois', '#7a5240', .01, bois=0); F.boule((0, 1.1, 0), (.26, .4, .22), 11, 'paille', '#d9b45c', bruit=.08); F.boule((0, 1.68, 0), (.19, .2, .19), 10, 'paille', '#e0c070', bruit=.06); [F.boule((s * .6, 1.35, 0), (.14, .09, .09), 8, 'paille', '#d9b45c', bruit=.1) for s in (-1, 1)]; F.tour((0, .98, 0), [(.27, 0), (.28, .05), (.27, .1)], 12, 'tissu', '#a85a5a'); F.tour((0, 1.8, 0), [(.3, 0), (.28, .02), (.15, .04), (.12, .16), (0, .17)], 12, 'paille', '#c99a4a'); [F.boite((s * .07, 1.7, .185), (.04, .04, .01), 'encre', '#1d1b24', .001, (0, 0, 45)) for s in (-1, 1)]; F.solide((0, .9, 0), (.5, 1.8, .45)); return F
P('pantin', (-34.4, Y(-34.4, 5.4), 5.4), 150); P('pantin', (-36.4, Y(-36.4, 3.2), 3.2), 120)
for x, y, z, f in ((-40.8, 3., -9.5, 2.3), (-46.4, 2.5, -9.5, 1.5), (-47.6, HE + 2.1, -9.4, 2.7), (-50.4, 2.4, -6., .8)): P('lanterne_main', (x, y - .3, z)); m.lampe((x, y - .12, z), '#ffb45e', f, 'lanternes', r=.16, halo=.35); F.cyl((x, y + .1, z), (x, y + (.5 if y < 3 else 1.6), z), .012, n=4, mat='tissu', col='#4a332f')
# ═══ la cour, l'enclos, le champ ═══
x0, z0, x1, z1 = FERME; LF = []
def cote(a, b, trou=None):
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = round(L / 3.05); an = -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for i in range(n):
        t = (i + .5) * L / n; x, z = a[0] + u[0] * t, a[1] + u[1] * t
        if trou and math.hypot(x - trou[0], z - trou[1]) < 2.2: continue
        P('barriere', (x, Y(x, z) - .08, z), an, l=3., graine=i % 3); i % 3 == 1 and LF.append((x - u[1] * .0 + u[0] * 1.5, z + u[1] * 1.5, an))
cote((x0, z0), (x1, z0)); cote((x1, z0), (x1, z1), PORTAIL); cote((x1, z1), (x0, z1)); cote((x0, z1), (x0, z0))
for x, z, an in LF:
    ux, uz = math.sin(R_(an + 180)), math.cos(R_(an + 180)); P('lanterne', (x, Y(x, z) - .05, z), an + 180, h=2.); m.lampe((x + ux * .5, Y(x, z) + 1.62, z + uz * .5), '#ffb45e', 1.75, 'lanternes', r=.1, halo=.42)
@meuble('propre', portee=130.)
def arche_ferme():
    """Entrée de la ferme : deux poteaux, une poutre fleurie, deux lanternes. Le long de X, passage de 3,6 m."""
    F = Forme(); [F.boite((s * 1.95, 1.6, 0), (.26, 3.3, .26), 'bois', '#8a6248', .03, bois=1) for s in (-1, 1)]; F.boite((0, 3.2, 0), (4.9, .26, .24), 'bois', '#8a6248', .03, bois=0); F.boite((0, 2.72, .02), (2., .5, .08), 'bois', '#c9a06a', .02, bois=0); [F.boite((-.7 + i * .16, 2.74 + .02 * ((i * 5) % 3), .07), (.09, .05 + .06 * ((i * 7) % 3), .01), 'encre', '#3a2420', .002) for i in range(10)]; g = _g(4)
    for i in range(26): t = i / 25; F.boule((-2.4 + 4.8 * t, 3.34 + g.uniform(-.06, .1), g.uniform(-.16, .16)), g.uniform(.09, .16), 6, 'papier' if i % 3 else 'feuille', ('#ffffff', '#ff8fb4', '#6fae54', '#ffd45a', '#ffffff')[i % 5], bruit=.15, graine=i)
    for s in (-1, 1): F.boite((s * 1.95, 2.3, .3), (.07, .07, .5), 'bois', '#7a5240', .01, bois=2); cage(F, (s * 1.95, 1.72, .5), 1); F.solide((s * 1.95, 1.5, 0), (.3, 3., .3))
    return F
P('arche_ferme', (PORTAIL[0], Y(*PORTAIL), PORTAIL[1]), 90); [m.lampe((PORTAIL[0] + .5, 1.95 + Y(*PORTAIL), PORTAIL[1] + s * 1.95), '#ffb45e', 2.1, 'lanternes', r=.1, halo=.5) for s in (-1, 1)]; m.repere('portail', (PORTAIL[0], Y(*PORTAIL), PORTAIL[1]), 90)
[P('pre', (PORTAIL[0] + dx, Y(PORTAIL[0] + dx, PORTAIL[1] + dz), PORTAIL[1] + dz), 40 * i, t=1.6, graine=i % 3, cols='#ffffff,#ffd9e8,#ffe9a0') for i, (dx, dz) in enumerate(((1.4, -3.4), (1.6, 4.), (-1.6, -3.6), (-1.8, 3.9), (3.6, -4), (4, 4.8), (-3.8, -4.4), (-4, 6)))]
# enclos des chevaux (sud-ouest), poulailler (nord), champ (sud-est)
for a, b in (((-52.5, 4.6), (-39.2, 4.6)), ((-39.2, 4.6), (-39.2, 16.5))): cote(a, b, (-39.2, 9)) if False else None
for i in range(4): P('barriere', (-51. + i * 3.05, Y(-51 + i * 3.05, 4.6) - .08, 4.6), 0, l=3., graine=i % 3, col='#c9a480')
for z in (6.1, 12.6, 15.7, 18.7): P('barriere', (-40.2, Y(-40.2, z) - .08, z), 90, l=3., graine=1, col='#c9a480')
@meuble('propre', portee=80.)
def abreuvoir(): F = Forme(); [F.boite((0, .3, s * .34), (1.9, .5, .07), 'bois', '#8a6248', .01, bois=0) for s in (-1, 1)]; [F.boite((s * .93, .3, 0), (.07, .5, .7), 'bois', '#8a6248', .01, bois=2) for s in (-1, 1)]; F.boite((0, .44, 0), (1.8, .02, .62), 'glace', '#5fa0c0', .002); F.solide((0, .3, 0), (1.95, .6, .76)); return F
P('abreuvoir', (-51.6, Y(-51.6, 10), 10), 90); P('meule', (-43., Y(-43, 18.6), 18.6), 10, t=1.7, graine=5); P('botte_paille', (-47., Y(-47, 19.4), 19.4), 30); P('botte_paille', (-36.4, Y(-36.4, 18.6), 18.6), -50)
@meuble('propre', portee=110.)
def poulailler():
    F = Forme(); [F.boite((s * .95, .35, z), (.1, .7, .1), 'bois', '#7a5240', .01, bois=1) for s in (-1, 1) for z in (-.7, .7)]; F.boite((0, 1.25, 0), (2.2, 1.2, 1.7), 'bois', '#d98a4a', .02, bois=1, decoupe=1.1); F.boite((-.4, 1.15, .86), (.55, .7, .02), 'uni', '#2a1a22', .004); F.boite((.55, 1.4, .86), (.5, .4, .02), 'uni', '#ffcf7a', .004, lueur=.35); F.boite((-.4, .45, 1.35), (.5, .05, 1.3), 'bois', '#a07a5c', .01, (32, 0, 0), bois=2); [F.boite((0, 2.12, s * .5), (2.6, .08, 1.3), 'tuile', '#5a8a6a', .01, (s * 32, 0, 0)) for s in (-1, 1)]; [F.boite((s * 1.05, 2.05, 0), (.08, .5, .8), 'bois', '#d98a4a', .01, bois=2) for s in (-1, 1)]; F.solide((0, 1., 0), (2.3, 2.2, 1.8)); return F
P('poulailler', (-33.6, Y(-33.6, -21.6), -21.6), 10); P('barriere', (-35.6, Y(-35.6, -17.6) - .1, -17.6), 4, l=3., graine=2); P('tonneau', (-31.4, Y(-31.4, -22.6), -22.6)); P('caisse', (-36.6, Y(-36.6, -21.4), -21.4), 20, t=.6)
@meuble(None, portee=60.)
def chou(col='#6fb06a', graine=0): F = Forme(); g = _g(graine); houppe(F, (0, .17, 0), (.24, .2, .24), nuance(col, 1.2), 6, graine, 4); [F.mail([(math.cos(a) * .12, .04, math.sin(a) * .12), (math.cos(a - .5) * .34, .12, math.sin(a - .5) * .34), (math.cos(a) * .46, .24, math.sin(a) * .46), (math.cos(a + .5) * .34, .12, math.sin(a + .5) * .34)], [(0, 2, 1), (0, 3, 2), (0, 1, 2), (0, 2, 3)], 'feuille', nuance(col, g.uniform(.8, 1.1)), lisse=False, souple=6) for a in np.arange(6) * 1.047]; return F
@meuble(None, False, True, portee=60.)
def ble(n=22, graine=0, h=1.1):
    F = Forme(); g = _g(graine)
    for i in range(n): x, z = g.uniform(-.8, .8), g.uniform(-.3, .3); L = h * g.uniform(.8, 1.1); d = g.uniform(-.16, .16, 2); w = .03; F.mail([(x - w, 0, z), (x + w, 0, z + .01), (x + d[0], L, z + d[1]), (x + d[0] - .06, L, z + d[1]), (x + d[0] + .06, L, z + d[1]), (x + d[0] * 1.3, L + .3, z + d[1] * 1.3)], [(0, 1, 2), (3, 4, 5)], 'paille', '#e0b850', lisse=False, souple=26)
    return F
for j, z in enumerate((11.4, 12.9, 14.4, 15.9, 17.4, 18.9)):
    for i, x in enumerate(np.arange(-33.6, -19.2, .95 if j < 3 else 1.5)):
        if j < 3: P('chou', (x + g.uniform(-.08, .08), Y(x, z), z), g.uniform(0, 360), g.uniform(.85, 1.2), col=('#6fb06a', '#8a6ab0', '#7fc070')[j], graine=i % 2)
        else: P('ble', (x, Y(x, z), z), g.uniform(-8, 8), graine=i % 3)
@meuble('propre', portee=110.)
def epouvantail(): F = Forme(); F.cyl((0, -.2, 0), (0, 2.3, 0), .06, n=7, mat='bois', col='#7a5240'); F.cyl((-.95, 1.62, 0), (.95, 1.7, 0), .045, n=6, mat='bois', col='#7a5240'); coussin(F, (0, 1.35, 0), (.66, .8, .36), 'tissu', '#6a4a7a', .4, 5); [coussin(F, (s * .56, 1.64, 0), (.6, .24, .24), 'tissu', '#6a4a7a', .45, 4) for s in (-1, 1)]; F.boule((0, 2.05, 0), (.24, .26, .23), 11, 'tissu', '#e6c89a', bruit=.05); F.tour((0, 2.2, 0), [(.46, 0), (.44, .03), (.22, .06), (.17, .36), (0, .42)], 13, 'paille', '#c9963e'); [F.boite((s * .09, 2.08, .22), (.07, .07, .02), 'encre', '#1d1b24', .002, (0, 0, 45)) for s in (-1, 1)]; F.tube([(-.13, 1.95, .2), (-.05, 1.9, .235), (.05, 1.9, .235), (.13, 1.96, .2)], .012, 5, 'encre', '#1d1b24'); [F.tube([(s * .82, 1.66, .02), (s * (.98 + .05 * k), 1.6 - .05 * k, .05 * (k - 1))], [.02, .005], 4, 'paille', '#e0b850') for s in (-1, 1) for k in range(3)]; F.solide((0, 1., 0), (.4, 2.2, .4)); return F
P('epouvantail', (-26.4, Y(-26.4, 15.1), 15.1), 160)
@meuble('propre', portee=110.)
def puits():
    F = Forme(); [F.boite((math.cos(a) * .78, .45, math.sin(a) * .78), (.36, .92, .52), 'pierre', nuance('#a89aa8', .88 + .24 * ((i * 5) % 4) / 4), .04, -math.degrees(a)) for i, a in enumerate(np.arange(10) * .6283)]; F.cyl((0, .1, 0), (0, .5, 0), .7, n=14, mat='uni', col='#120f1c'); [F.boite((s * .8, 1.35, 0), (.12, 1.9, .12), 'bois', '#7a5240', .02, bois=1) for s in (-1, 1)]; F.cyl((-.86, 1.75, 0), (.98, 1.75, 0), .06, n=7, mat='bois', col='#8a6248'); [F.boite((0, 2.5, s * .42), (2.2, .07, 1.05), 'tuile', '#a85a4a', .01, (s * 36, 0, 0)) for s in (-1, 1)]; F.cyl((.1, 1.72, 0), (.1, 1.15, 0), .012, n=4, mat='tissu', col='#d9c49a'); F.tour((.1, .88, 0), [(.11, 0), (.15, .26)], 10, 'bois', '#8a6248'); F.solide((0, .5, 0), (1.9, 1., 1.9)); return F
P('puits', (-31.4, Y(-31.4, -8.6), -8.6), 20)
@meuble('propre', portee=100.)
def charrette(): F = Forme(); F.boite((0, .8, 0), (1.5, .1, 2.6), 'bois', '#a07a5c', .02, bois=2); [F.boite((s * .74, 1.05, 0), (.06, .42, 2.6), 'bois', '#8a6248', .01, bois=2) for s in (-1, 1)]; F.boite((0, 1.05, -1.28), (1.5, .42, .06), 'bois', '#8a6248', .01, bois=0); [(F.tour((0, 0, 0), [(0, 0)] * 2, 6) if False else F.tube([(s * .92, .62 + math.sin(a) * .58, .1 + math.cos(a) * .58) for a in np.linspace(0, 6.283, 17)], .05, 6, 'bois', '#7a5240'), [F.cyl((s * .92, .62, .1), (s * .92, .62 + math.sin(a) * .56, .1 + math.cos(a) * .56), .03, n=5, mat='bois', col='#7a5240') for a in np.arange(8) * .785]) for s in (-1, 1)]; [F.cyl((s * .5, .8, 1.3), (s * .42, .1, 3.), .05, n=6, mat='bois', col='#7a5240') for s in (-1, 1)]; [F.boule((x, 1.12, z), (.4, .34, .5), 9, 'paille', '#d9b45c', bruit=.15, graine=i) for i, (x, z) in enumerate(((-.3, -.6), (.3, -.3), (-.1, .4)))]; F.solide((0, .8, 0), (2., 1.3, 2.7)); return F
P('charrette', (-35.4, Y(-35.4, -13.4), -13.4), 200); P('tas_rondins', (0, 0, 0)) if False else None
@meuble('propre', True, True, portee=100.)
def linge(l=5., cols='#f4ecdc,#e8a0a8,#f4ecdc,#a0c4d8'):
    """Corde à linge et draps, le long de X."""
    F = Forme(); C = cols.split(','); [(F.boite((s * l / 2, 1.05, 0), (.1, 2.2, .1), 'bois', '#7a5240', .02, bois=1), F.boite((s * l / 2, 2.05, 0), (.08, .08, .9), 'bois', '#7a5240', .01, bois=2), F.solide((s * l / 2, 1., 0), (.14, 2., .14))) for s in (-1, 1)]
    for z in (-.38, .38): F.tube([(-l / 2, 2.05, z), (0, 1.96, z), (l / 2, 2.05, z)], .01, 4, 'tissu', '#d9c49a')
    for i, c in enumerate(C):
        z = -.38 if i % 2 else .38; x = -l / 2 + .7 + i * (l - 1.) / len(C); w, h = .98, 1.45; V, T = [], []
        for j in range(6): V += [(x + w * k / 5 - w * .02 * j * math.sin(k), 1.98 - h * j / 5, z + .05 * math.sin(k * 1.7 + j * .8) * j / 5) for k in range(6)]
        for j in range(5):
            for k in range(5): a = j * 6 + k; T += [(a, a + 7, a + 6), (a, a + 1, a + 7)]
        F.mail(V, T, 'tissu', c, souple=np.repeat(np.arange(6) * 16, 6))
    return F
P('linge', (-21.4, Y(-21.4, -6.4), -6.4), 14); P('linge', (-21.8, Y(-21.8, -4.6), -4.6), 14, l=4., cols='#f4ecdc,#f0d08a,#f4ecdc')
# étang
m.z = m._zone((ETANG[0], 0, ETANG[1])); m.fixe.prisme([(math.cos(a) * ETANG[2] * .98, math.sin(a) * ETANG[3] * .98) for a in np.linspace(0, 6.283, 25)[:-1]], .02, 'glace', '#4f94b4', 'y') if False else None
with m.fixe.la((ETANG[0], -.16, ETANG[1])): m.fixe.prisme([(math.cos(a) * ETANG[2] * .99, math.sin(a) * ETANG[3] * .99) for a in np.linspace(0, 6.283, 25)[:-1]], .02, 'glace', '#4f94b4', 'y')
m.bloc((ETANG[0], 0, ETANG[1]), (ETANG[2] * 1.5, 1.2, ETANG[3] * 1.4))
@meuble(None, False, True, portee=60.)
def roseaux(n=9, graine=0): F = Forme(); g = _g(graine); [(F.mail([(x - .025, -.2, z), (x + .025, -.2, z), (x + d, h, z)], [(0, 1, 2)], 'feuille', '#6f9a54', lisse=False, souple=20), i % 3 == 0 and F.cyl((x + d * .7, h * .72, z), (x + d * .9, h * .9, z), .035, n=5, mat='tissu', col='#7a4a34')) for i, (x, z, h, d) in enumerate(zip(g.uniform(-.5, .5, n), g.uniform(-.3, .3, n), g.uniform(.8, 1.4, n), g.uniform(-.15, .15, n)))]; return F
for i, a in enumerate(np.arange(0, 6.28, .62)): i % 4 != 1 and P('roseaux', (ETANG[0] + math.cos(a) * 5.1, -.15, ETANG[1] + math.sin(a) * 3.1), a * 57, graine=i % 2)
# ═══ la maison de Claire ═══
x0, z0, x1, z1 = CLAI; yc = .16
batisse(CLAI, HC, yc, s=[(0., 1.1, 0, 2.12), (-3.1, -1.5, .9, 2.1), (2.6, 4.2, .9, 2.1)], e=[(-49.4, -47.8, .9, 2.1)], dehors=('platre', '#cdb8dc'), dedans=('platre', '#f0dcd0'), bas=(.6, 'pierre', '#8a7a94'), toit='#7a4a6a', faite=3., plaf='#b08a78', plinthe='#6a4a5a'); porte_mur(m, P, .55, z1, 'x', 1.1, col='#6a4a5a'); m.repere('p_claire', (0, yc, z1), 0); [(fen(x, yc + 1.5, z, r, 1.6, 1.2, '#c98aa8'), P('volets', (x + dx, yc + 1.5, z + dz), r2, h=1.2, col='#8a5a80')) for x, z, r, r2, dx, dz in ((-2.3, z1, 180, 0, 0, .1), (3.4, z1, 180, 0, 0, .1), (x1, -48.6, -90, 90, .1, 0))]
m.z = ZN['claire']; P('canape', (-2.4, yc, -48.4), 90, l=2.1, col='#8a5a80'); P('table_basse', (-.9, yc, -48.4), 90, l=1.2, prof=.6); P('decalque', (-1., yc + .006, -48.4), (-90, 0, 90), l=2.8, h=1.9, img='tapis'); P('cheminee', (.4, yc, z0 + .34), 0, l=1.7); P('etagere', (-2.6, yc, z0 + .24), 0, l=1.6, h=2., graine=12); P('comptoir', (4.5, yc, -50.4), -90, l=2., col='#a07a94'); P('table_ronde', (3., yc, -46.8), 0); [P('chaise', (3 + math.cos(a) * .85, yc, -46.8 + math.sin(a) * .85), -90 - math.degrees(a)) for a in (.6, 2.6, 4.4)]; P('plante', (-3.4, yc, -45.7), h=1.1, graine=6); P('lampe_table', (-3.4, yc + .55, -50.2)); P('table_nuit', (-3.4, yc, -50.2)); P('suspension', (.5, yc + HC, -48.4), h=.6, col='#c98aa8'); P('pile_livres', (-.9, yc + .41, -48.8))
@meuble(None, portee=40.)
def chat(): F = Forme(); n = '#1c1824'; F.boule((0, .12, 0), (.2, .13, .26), 11, 'velours', n, bruit=.03); F.boule((.04, .2, .24), (.1, .09, .1), 9, 'velours', n); [F.cyl((.04 + s * .055, .26, .24), (.04 + s * .07, .35, .23), .03, .004, 4, 'velours', n) for s in (-1, 1)]; F.tube([(-.1, .1, -.22), (-.28, .08, -.08), (-.3, .1, .12)], [.035, .03, .02], 6, 'velours', n); [F.boule((.04 + s * .04, .22, .335), (.018, .012, .006), 6, 'uni', '#ffd45a', .8) for s in (-1, 1)]; return F
P('chat', (-2.4, yc + .5, -49.), 70)
for x, z, y, f in ((.5, -48.4, yc + 1.68, 1.05), (.4, -51.1, yc + .5, 1.1)): m.lampe((x, y, z), '#ffb868', f, 'lanternes', r=.12, halo=.3)
P('lanterne', (2., Y(2, -43.4), -43.4), 0); m.lampe((2., Y(2, -43.4) + 1.65, -42.95), '#ffb45e', 1.8, 'lanternes', r=.1, halo=.42); [P('pre', (x, Y(x, z), z), 30 * i, t=1.5, graine=i % 3, cols='#b48cff,#ffd9e8,#ffffff') for i, (x, z) in enumerate(((-2.4, -43.4), (4, -43.2), (-4.6, -44), (6.4, -46), (6.6, -49)))]
# ═══ le village abandonné ═══
MUR_V = ('#c9b0a0', '#a8a0b8', '#b8b49a', '#c49a94')
@meuble('propre', portee=140.)
def maison_vide(l=7., prof=6., h=4.6, col='#c9b0a0', toit='#6a5468', graine=0, etage=1, trou=1):
    """Façade abandonnée : volets de travers, planches, toit crevé."""
    F = Forme(); g = _g(graine); p = prof; F.boite((0, h / 2, 0), (l, h, p), 'platre', col, .03, decoupe=1.8); F.boite((0, .35, 0), (l + .1, .8, p + .1), 'pierre', '#7f7488', .03, decoupe=1.8); a = 34; f = p / 2 * math.tan(R_(a))
    for s in (-1, 1):
        with F.la((0, h + f + .05, 0), (s * a, 0, 0)): lg = p / 2 / math.cos(R_(a)) + .5; [F.boite((-l / 2 - .3 + (l + .6) * (i + .5) / 4, 0, s * lg / 2), ((l + .6) / 4 - .02, .12, lg), 'tuile', nuance(toit, g.uniform(.85, 1.12)), .02) for i in range(4) if not (trou and s > 0 and i == graine % 4)]
        n = 6; [F.boite((s * (l / 2 - .08), h + (i + .5) * f / n, 0), (.16, f / n, p * (1 - (i + .5) / n) + .06), 'platre', nuance(col, .94), .01) for i in range(n)]
    F.boite((0, h + .02, 0), (l - .3, .06, p - .3), 'bois', '#3a2c38', .01); z = p / 2 + .02; dx = (-1, 1, 0)[graine % 3] * l * .24; F.boite((dx, 1.05, z), (1.05, 2.1, .06), 'bois', '#4a3644', .01, bois=1); F.boite((dx, 1.05, z + .02), (1.25, 2.25, .04), 'bois', '#6a5060', .01, bois=1) if False else None; F.boite((dx, 2.2, z + .1), (1.5, .12, .3), 'pierre', '#8a7f94', .02)
    for y in ((1.5, 3.4) if etage else (1.5,)):
        for x in (-l * .32, 0, l * .32):
            if y < 2 and abs(x - dx) < 1.1: continue
            F.boite((x, y, z), (1., 1.25, .05), 'uni', '#191423', .01); [F.boite((x + s * .52, y, z + .03), (.08, 1.35, .08), 'bois', '#7a6478', .01, bois=1) for s in (-1, 1)]; F.boite((x, y - .68, z + .06), (1.2, .1, .2), 'pierre', '#8a7f94', .01); k = g.integers(4)
            if k == 0: [F.boite((x, y + d, z + .07), (1.3, .16, .04), 'bois', '#8a6a5a', .01, (0, 0, g.uniform(-16, 16)), bois=0) for d in (-.3, .25)]
            elif k == 1: F.boite((x - .72, y, z + .05), (.46, 1.2, .04), 'bois', '#5a6a80', .01, (0, 0, g.uniform(-3, 9)), bois=1)
            elif k == 2: F.mail([(x - .4, y - .5, z + .04), (x + .1, y - .5, z + .04), (x - .35, y + .1, z + .04)], [(0, 1, 2)], 'glace', '#8fa6b8', lisse=False)
    F.solide((0, h / 2, 0), (l, h + 1, p)); return F
def vers(x, z, r): return (x, Y(x, z) - .06, z), r
for i, (x, z, r, l, p, h, c, t) in enumerate(((24.5, -15., 40, 7., 6., 4.6, 0, '#6a5468'), (35., -20., 0, 6.4, 6., 5., 2, '#5a6a6a'), (51., -6., -90, 8., 6., 4.8, 1, '#7a5458'), (48., 8., -135, 6.4, 6., 4.6, 3, '#6a5468'), (24., 9.6, 140, 6.4, 5.6, 4.4, 1, '#5a5a78'))): q = vers(x, z, r); P('maison_vide', *q, l=l, prof=p, h=h, col=MUR_V[c], toit=t, graine=i)
# le théâtre
@meuble('propre', portee=140.)
def theatre():
    F = Forme(); l, p, h = 10., 7., 6.4; F.boite((0, h / 2, 0), (l, h, p), 'platre', '#a86a72', .03, decoupe=2.); F.prisme([(-l / 2 - .3, h), (l / 2 + .3, h), (0, h + 2.2)], p + .4, 'platre', '#c98a84', 'z') if False else [F.boite((0, h + (i + .5) * .32, 0), ((l + .4) * (1 - (i + .5) / 7), .32, p + .3), 'platre', nuance('#c98a84', .94 + .06 * (i % 2)), .01) for i in range(7)]; z = p / 2
    [(F.cyl((x, 0, z + .9), (x, 4.2, z + .9), .28, .23, 12, 'pierre', '#e0d0c4'), F.boite((x, .12, z + .9), (.8, .26, .8), 'pierre', '#c4b0a8', .03), F.solide((x, 2., z + .9), (.6, 4., .6))) for x in (-3.6, -1.2, 1.2, 3.6)]; F.boite((0, 4.45, z + .7), (8.8, .5, 1.6), 'pierre', '#e0d0c4', .04, decoupe=2.); F.boite((0, 5.4, z + .06), (4.4, 1.2, .12), 'uni', '#2a1a2a', .02); [F.boule((-2.1 + i * .42, y, z + .16), .07, 7, 'uni', '#ffcf7a' if (i * 7 + int(y * 3)) % 5 else '#4a4048', .6 if (i * 7 + int(y * 3)) % 5 else 0) for i in range(11) for y in (4.85, 5.95)]; F.panneau_image((0, 5.4, z + .13), 2.6, .8, 'bal') if False else [F.boite((-1.5 + i * .5, 5.4, z + .14), (.3, .14 + .4 * ((i * 5) % 3) / 2, .03), 'uni', '#e8d0a0', .01) for i in range(7)]
    [F.boite((x, 1.3, z + .02), (1.5, 2.6, .06), 'bois', '#5a2a3a', .02, bois=1) for x in (-2.4, 0, 2.4)]; [F.boite((x + s * .3, 1.3, z + .06), (.05, .5, .05), 'metal', '#d9b45c', .01) for x in (-2.4, 0, 2.4) for s in (-1, 1)]; F.solide((0, h / 2, 0), (l, h, p)); return F
P('theatre', *vers(36.4, 16., 180)); m.repere('theatre', (36.4, Y(36.4, 10.6), 10.6), 0)
# l'hôpital, ouvert et visitable
x0, z0, x1, z1 = HOPI; yh = .3; BLC = ('platre', '#c4ccd0'); batisse(HOPI, HH, yh, s=[(46., 47.6, 0, 2.3), (43., 44.8, .9, 2.2), (49., 51.8, .9, 2.2)], o=[(-21.4, -19., .9, 2.2)], dehors=('platre', '#b8c0c8'), dedans=('platre', '#a9bcc0'), sol=('carrelage', '#a8b4b8'), bas=(.9, 'pierre', '#7f7a8c'), toit='#5a6470', faite=1.6, plaf=None, plinthe='#5a6470'); m.plafond(x0, z0, x1, z1, yh + HH, 'platre', '#9aa8ac', trous=[(48.6, -21.6, 51.4, -18.6)]); m.repere('p_hopital', (46., yh, z1), 0); porte_mur(m, P, 46.8, z1, 'x', 1.6, col='#7a8a94'); m.z = ZN['hopital']
P('lit_hopital', (43.4, yh, -22.4), 90); P('lit_hopital', (43.4, yh, -20.2), 90); P('paravent', (45.4, yh, -21.3), 90); P('perfusion', (42.6, yh, -23.4)); P('comptoir', (50.8, yh, -17.6), 180, l=2.4, col='#7a8a94'); P('armoire', (49., yh, -23.6), 0, col='#8a9aa0'); P('lit_hopital', (51.6, yh, -22.2), 20); P('lavabo', (46.6, yh, -23.9), 0); [P('racine', (x, yh - .05, z), r, l=l, h=h, ray=.17, graine=i, solide=False) for i, (x, z, r, l, h) in enumerate(((50.2, -20.4, 30, 4.4, .7), (47.4, -21.6, -50, 3.6, .5), (52.2, -18.4, 80, 3., 1.6)))]; P('decalque', (47.6, yh + .006, -19.8), (-90, 0, 20), l=1.6, img='encre1'); m.z = m._zone((46, 3, -15)); P('enseigne', (46.8, yh + 2.72, z1 + .16), 0, img='croix', l=.62, h=.62, lueur=.5)
# place, fontaine rouge, statue
@meuble('propre', portee=110.)
def fontaine():
    F = Forme(); n = 12; [F.boite((math.cos(a) * 2.1, .36, math.sin(a) * 2.1), (.36, .74, 1.14), 'pierre', nuance('#b0a4b0', .9 + .2 * ((i * 5) % 4) / 4), .04, -math.degrees(a)) for i, a in enumerate(np.arange(n) * 6.283 / n)]; F.cyl((0, .2, 0), (0, .52, 0), 1.98, n=24, mat='glace', col='#a01c30'); F.tour((0, 0, 0), [(.5, .4), (.36, .7), (.24, 1.3), (.3, 1.62), (1.0, 1.86), (1.06, 2.), (.96, 2.), (0, 1.9)], 16, 'pierre', '#b0a4b0'); F.cyl((0, 1.92, 0), (0, 1.95, 0), .94, n=16, mat='glace', col='#a01c30'); F.tour((0, 1.9, 0), [(.16, 0), (.12, .4), (.2, .56), (0, .7)], 10, 'pierre', '#b0a4b0'); [F.tube([(math.cos(a) * 1.0, 1.98, math.sin(a) * 1.0), (math.cos(a) * 1.16, 1.75, math.sin(a) * 1.16), (math.cos(a) * 1.24, .5, math.sin(a) * 1.24)], [.05, .045, .07], 5, 'glace', '#c22a40') for a in (.4, 1.7, 3.1, 4.6)]; [F.solide((math.cos(a) * 1.9, .4, math.sin(a) * 1.9), (.7, .84, 1.2), (0, -math.degrees(a), 0)) for a in np.arange(n) * 6.283 / n]; F.solide((0, 1., 0), (1., 2., 1.)); F.solide((0, .1, 0), (3.6, .3, 3.6)); return F
yp = Y(PLACE[0], PLACE[1]); P('fontaine', (31., yp, 2.4), 10); m.repere('fontaine', (31., yp, 2.4), 0)
PI_ = '#cfc6d4'
@meuble('propre', portee=110.)
def st_socle(): F = Forme(); [F.boite((0, y, 0), (w, h, w), 'pierre', nuance('#9a90a2', k), .05) for y, w, h, k in ((.12, 2.6, .3, .9), (.42, 2.1, .32, 1.), (.95, 1.5, .8, 1.06), (1.4, 1.8, .16, .95))]; F.boite((0, .95, .76), (1., .5, .04), 'pierre', '#7f7488', .01); [F.boite((-.34 + i * .1, .98 + .02 * ((i * 3) % 2), .785), (.05, .06 + .1 * ((i * 5) % 3), .01), 'encre', '#2a2030', .001) for i in range(8)]; F.solide((0, .7, 0), (1.8, 1.5, 1.8)); F.solide((0, .15, 0), (2.6, .36, 2.6)); return F
@meuble('propre', portee=90.)
def st_bas(): F = Forme(); F.tour((0, 0, 0), [(.56, 0), (.6, .1), (.44, .7), (.34, 1.2), (.3, 1.32), (0, 1.28)], 14, 'pierre', PI_); [F.tube([(math.cos(a) * .55, .04, math.sin(a) * .55), (math.cos(a) * .42, .7, math.sin(a) * .42), (math.cos(a) * .3, 1.24, math.sin(a) * .3)], [.07, .05, .03], 5, 'pierre', nuance(PI_, .9)) for a in np.arange(9) * .698]; F.solide((0, .6, 0), (.9, 1.2, .9)); return F
@meuble(None, portee=90.)
def st_torse(): F = Forme(); F.tour((0, 0, 0), [(.0, 0), (.3, .02), (.3, .3), (.36, .62), (.3, .84), (.13, .92), (.11, 1.02), (0, 1.)], 14, 'pierre', PI_); F.tube([(-.32, .74, 0), (-.5, .42, .14), (-.24, .28, .4)], [.12, .1, .07], 7, 'pierre', PI_); F.boule((.34, .74, 0), .13, 7, 'pierre', nuance(PI_, .8)); [F.tube([(-.3, .1 + .2 * i, .28), (0, .02 + .2 * i, .36), (.3, .12 + .2 * i, .28)], .03, 5, 'pierre', nuance(PI_, .9)) for i in range(3)]; return F
@meuble(None, portee=90.)
def st_tete(): F = Forme(); F.boule((0, .26, 0), (.2, .25, .22), 13, 'pierre', PI_); F.tour((0, .3, -.02), [(.27, 0), (.28, .12), (.2, .26), (0, .3)], 12, 'pierre', nuance(PI_, .92)); [F.boite((s * .08, .27, .2), (.08, .018, .02), 'encre', '#4a4252', .002, (0, 0, s * -8)) for s in (-1, 1)]; F.tube([(-.05, .15, .2), (0, .14, .21), (.05, .15, .2)], .01, 4, 'encre', '#4a4252'); [F.boule((math.cos(a) * .25, .47, math.sin(a) * .25 - .02), .06, 6, 'pierre', '#e8e0ec', bruit=.2, graine=i) for i, a in enumerate(np.arange(9) * .698)]; return F
@meuble(None, portee=90.)
def st_bras(): F = Forme(); F.tube([(0, 0, 0), (.24, -.12, .2), (.36, .1, .5)], [.12, .09, .06], 8, 'pierre', PI_); F.boule((.38, .15, .55), (.08, .06, .09), 7, 'pierre', PI_); [F.tube([(.38, .16, .58), (.38 + d, .22, .7)], [.022, .012], 4, 'pierre', PI_) for d in (-.05, 0, .05)]; return F
ST = (35., -11.); P('st_socle', (ST[0], yp - .04, ST[1]), 0); m.repere('statue', (ST[0], yp + 1.44, ST[1]), 0); m.repere('devant_statue', (ST[0], yp, ST[1] + 2.6), 180); m.repere('derriere_statue', (ST[0], yp, ST[1] - 2.5), 0)
for i, (x, z, r, l, h, ra) in enumerate(((29.6, -8.6, 24, 6., .7, .22), (40.4, -8, -30, 6.4, 1., .24), (38.6, 3.4, 70, 5.4, .6, .2), (27, -2, 96, 4.6, .55, .18), (43.6, -1, 10, 5.6, 2.8, .26), (33.2, 7.6, -14, 5., .6, .2), (36.8, -13.4, 40, 4.6, .8, .2), (28.6, -13., -44, 5.6, 2.4, .24))): P('racine', (x, Y(x, z) - .08, z), r, l=l, h=h, ray=ra, graine=i % 4, col='#5a3a40', solide=h < 1.5)
[P('lampadaire', (x, Y(x, z) - .05, z), r, h=4., allume=0, col='#4a4456') for x, z, r in ((27.6, -7.4, 60), (42.6, 4.4, 220), (41.4, -11.6, -40))]; P('banc_public', (39.6, yp, 0.4), -60); P('banc_public', (30.4, yp, -6.), 120); P('benne', (28., Y(28, 13.4), 13.4), 50, col='#5a6a5a'); P('caisse', (43.6, yp, -13.), 20, t=.8); P('caisse', (44.4, yp, -12.2), -8, t=.6); P('tombe', (22.4, Y(22.4, 2.6), 2.6), 80) if False else None; P('panneaux', (18.6, Y(18.6, -7), -7), 80, n=2)
# ═══ l'église en ruine ═══
x0, z0, x1, z1 = EGLI; ye = 1.24; PE = ('pierre', '#8f88a4'); PI2 = ('pierre', '#a098b4'); m.z = m._zone(((x0 + x1) / 2, 2, (z0 + z1) / 2)); m.sol(x0, z0, x1, z1, ye, 'dalle', '#8a8298')
for a, b, h, t in (((x0, z0), (x0 + 7, z0), 5.4, [(2., 3.4, 1.4, 4.2), (4.8, 6.2, 1.4, 4.2)]), ((x0 + 7, z0), (x0 + 11.5, z0), 3.8, [(1.2, 2.6, 1.4, 3.8)]), ((x0 + 11.5, z0), (x0 + 14.4, z0), 1.7, []), ((x0 + 14.4, z0), (x1, z0), 4.6, [(1.2, 2.5, 1.4, 4.)]), ((x1, z1), (x1 - 5, z1), 4.9, [(1.6, 3., 1.4, 4.2)]), ((x1 - 5, z1), (x1 - 8, z1), 1.3, []), ((x1 - 8, z1), (x1 - 13, z1), 3.4, [(1.6, 3., 1.4, 3.4)]), ((x1 - 13, z1), (x0, z1), 5.4, [(1.6, 3., 1.4, 4.2)]), ((x0, z1), (x0, z0), 6.6, [(4., 7., 2.6, 5.6)]), ((x1, z0), (x1, z1), 5.8, [(4.1, 6.9, 0, 3.6), (4.6, 6.4, 4.2, 5.4)])): m.mur(a, b, h, y=ye - .3, ep=.5, trous=t, A=PE, B=PI2, plinthe=None)
@meuble('propre', portee=90.)
def banc_eglise(): F = Forme(); F.boite((0, .46, .02), (2.6, .06, .4), 'bois', '#5a4048', .01, bois=0); F.boite((0, .8, -.2), (2.6, .5, .05), 'bois', '#5a4048', .01, (-6, 0, 0), bois=0); [F.boite((s * 1.27, .5, -.04), (.07, 1., .5), 'bois', '#4a333c', .02, bois=1) for s in (-1, 1)]; F.solide((0, .4, -.04), (2.7, .9, .5)); return F
@meuble('propre', portee=110.)
def autel(): F = Forme(); F.boite((0, .12, 0), (4.4, .26, 2.6), 'pierre', '#7f7894', .03, decoupe=1.6); F.boite((0, .72, 0), (2.4, .94, .9), 'pierre', '#b0a8c0', .04); F.boite((0, 1.22, 0), (2.8, .1, 1.1), 'pierre', '#cfc6d8', .03); F.boite((0, 1.28, .1), (.9, .012, 1.2), 'velours', '#7a1c34', .004); F.boite((0, 1.0, .665), (.9, .5, .012), 'velours', '#7a1c34', .004); F.solide((0, .7, 0), (2.8, 1.3, 1.1)); F.solide((0, .12, 0), (4.4, .26, 2.6)); return F
@meuble(None, portee=130.)
def grande_croix(h=4.4): F = Forme(); F.boite((0, h / 2, 0), (.34, h, .22), 'bois', '#3f2c34', .03, bois=1); F.boite((0, h * .7, 0), (h * .56, .34, .22), 'bois', '#3f2c34', .03, bois=0); [F.boite((0, h * .7, s * .13), (.5, .5, .03), 'metal', '#d9b45c', .02, (0, 0, 45)) for s in (-1, 1)]; return F
@meuble(None, False, portee=90.)
def vitrail(l=2.9, h=2.9):
    F = Forme(); C = ('#c2304a', '#3f6fc2', '#e0a83a', '#4a9a6a', '#7a4ab0', '#e0703a'); n = 10; g = _g(2)
    for k, (a, b) in enumerate(((.0, .34), (.34, .68), (.68, 1.))):
        for i in range(n):
            t0, t1 = i / n * 6.283 + .02, (i + 1) / n * 6.283 - .02; g.random() > .2 and F.quad(*[(math.cos(t) * r * l / 2, math.sin(t) * r * h / 2, 0) for t, r in ((t0, a + .015), (t0, b - .015), (t1, b - .015), (t1, a + .015))], 'uni', C[(i * (k + 2) + k) % 6], None, .32, True)
    [F.tube([(math.cos(t) * r * l / 2, math.sin(t) * r * h / 2, 0) for t in np.linspace(0, 6.283, 25)], .035, 5, 'metal', '#2a2532') for r in (.34, .68, 1.)]; return F
P('autel', (x0 + 2.8, ye, 40.5), 90); P('grande_croix', (x0 + .7, ye, 40.5), 90); P('vitrail', (x0, ye - .3 + 4.1, 40.5), 90); [P('banc_eglise', (x, ye, z), -90 + d) for x, z, d in ((-47., 38.4, 0), (-47., 42.6, 0), (-44.8, 38.3, 5), (-44.9, 42.7, -4), (-42.6, 38.2, 0), (-42.4, 43., 24), (-40.2, 38., -10))]; [P('bougie', (x0 + 2.8 + a, ye + 1.27, 40.5 + b)) for a, b in ((-.2, -1.), (.1, 1.05), (-.1, .55))]; [P('bougie', (x, ye, z), 40) for x, z in ((-50.4, 37.2), (-50.2, 43.8), (-45.8, 40.), (-43.6, 41.2), (-41.4, 39.8))]; P('decalque', (-44.6, ye + .006, 40.5), (-90, 0, 90), l=6.4, h=1.7, img='tapis'); P('racine', (-39.4, ye - .05, 45), 20, l=5.4, h=1.6, ray=.24, graine=1, col='#5a3a40', solide=False); P('racine', (-48, ye - .05, 36.4), 8, l=5., h=.9, ray=.2, graine=2, col='#5a3a40', solide=False); [P('rocher', (x, ye - .1, z), 40 * i, t=t, col='#9a92ac', graine=i) for i, (x, z, t) in enumerate(((-41.2, 35.8, .9), (-42.2, 45.4, .8), (-38.4, 36.2, .6), (-46, 45.6, .7)))]; P('tour_cloche', (0, 0, 0)) if False else None
for x, y, z, f, c in ((x0 + 2.8, ye + 1.7, 40.5, 1.9, '#ffb868'), (-45.8, ye + .4, 40., .9, '#ffb868'), (-50.3, ye + .4, 37.2, .9, '#ffb868'), (-50.2, ye + .4, 43.8, .9, '#ffb868'), (-41.4, ye + .4, 39.8, .8, '#ffb868'), (x0 + 1., ye + 3.8, 40.5, 1., '#c04a7a')): m.lampe((x, y, z), c, f, 'lanternes', r=.15, halo=.3)
[P('tombe', (x, Y(x, z) - .04, z), r, graine=0) for x, z, r in ((-33.4, 36.4, 84), (-31.6, 37., 96), (-33.6, 45.2, 80), (-31., 46.4, 100), (-34., 47.6, 92))]; P('grille', (-33.8, Y(-33.8, 43.4), 43.4), 84, l=2.4, h=1.7, col='#3a3040')
# ═══ l'arbre à l'affût ═══
xa, za = AFFUT; ya = Y(xa, za); P('geant', (xa, ya - .1, za), 40, h=12.5, col='#3f6a7a', col2='#5a4a8a', tronc='#4f3a44', graine=9)
@meuble('propre', portee=110.)
def affut():
    """Plate-forme de guet autour du tronc, à 2,5 m, échelle côté +Z."""
    F = Forme(); y = 2.5
    for i in range(8): F.boite((-1.5 + .43 * i, y, 0), (.4, .08, 3.4) if not 2 <= i <= 5 else (.4, .08, .9), 'bois', nuance('#8a6248', .88 + .24 * ((i * 5) % 3) / 3), .01, bois=2) if not 2 <= i <= 5 else [F.boite((-1.5 + .43 * i, y, s * 1.24), (.4, .08, .95), 'bois', nuance('#8a6248', .88 + .24 * ((i * 5) % 3) / 3), .01, bois=2) for s in (-1, 1)]
    [F.tube([(a * 1.4, y - .05, b * 1.4), (a * .5, .9, b * .5)], .07, 6, 'bois', '#6a4a3c') for a in (-1, 1) for b in (-1, 1)]; [F.boite((a * 1.62, y + .45, b * 1.62), (.08, .95, .08), 'bois', '#6a4a3c', .01, bois=1) for a in (-1, 1) for b in (-1, 1)]; [F.boite((s * 1.62, y + .85, 0), (.06, .08, 3.3), 'bois', '#6a4a3c', .01, bois=2) for s in (-1, 1)]; F.boite((0, y + .85, -1.62), (3.3, .08, .06), 'bois', '#6a4a3c', .01, bois=0); [F.boite((s * .3, y / 2, 1.95), (.07, y + .3, .07), 'bois', '#6a4a3c', .01, (12, 0, 0), bois=1) for s in (-1, 1)]; [F.boite((0, .3 + i * .36, 2.2 - i * .076), (.6, .06, .07), 'bois', '#8a6248', .01, bois=0) for i in range(7)]; F.solide((0, y, 0), (3.4, .1, 3.4)); return F
P('affut', (xa, ya, za), 25); m.repere('affut', (xa, ya, za), 25); m.repere('affut_haut', (xa + .55, ya + 2.55, za + 1.25), 25)
# ═══ forêt, prairie, lointains ═══
ARB = []; ROCS = [(12, 34, 1.7), (-24, 36, 1.9), (30, 47, 2.), (-8, 41, 1.4), (12, 50, 1.8), (-14, 52, 2.), (44, 40, 2.2), (45, 30, 1.8), (12, -18, 1.6), (-9, -34, 1.9), (18, -34, 2.3), (-20, -42, 2.2), (30, -40, 2.4), (9, 14, 1.3), (-8, 14, 1.), (14, 22, 1.5)]
INT = [(x, z, r + .9) for x, z, r in ROCS] + [(xa, za, 4.4), (18.6, -7, 1.2)]
def roc(c, r, gr, n=14, **k): v, f, q = roc_col(r, gr, n, **k); m.mail(v + np.asarray(c, float), f, 'roche', q)
for i, (x, z, r) in enumerate(ROCS): roc((x, Y(x, z) + r * .2, z), (r * 1.15, r * .95, r), 10 + i, col=('#b3a7c4', '#c9a99a', '#9aa8bc')[i % 3] if z < 26 else '#7d7a96', k=.8)
def libre(x, z, d, ds): return not (dch(x, z) < ds or drect(x, z, FERME) < 1.2 + d * .3 or dplace(x, z) < 21 or drect(x, z, CLAI) < 4.5 or drect(x, z, EGLI) < 3 or drect(x, z, HOPI) < 4 or any(math.hypot(x - a, z - b) < r for a, b, r in INT) or any((x - a) ** 2 + (z - b) ** 2 < d * d for a, b in ARB))
def seme(n, a, b, c, e, d, ds, si=lambda x, z: True, garde=True):
    out = []
    for _ in range(n * 40):
        if len(out) >= n: break
        x, z = g.uniform(a, b), g.uniform(c, e)
        if si(x, z) and libre(x, z, d, ds): out.append((x, z)); garde and ARB.append((x, z))
    return out
FC = (('#2f6b62', '#3f8a72'), ('#4a3f7a', '#7a56a0'), ('#8a3f52', '#c2584a'), ('#2a5570', '#3a7a90'))
for i, (x, z) in enumerate(seme(150, -54, 54, 25.5, 53, 3.1, 2.1)):
    k = i % 6; y = Y(x, z) - .12; r = g.uniform(0, 360); e = g.uniform(.92, 1.25); c = FC[int((math.sin(x * .11 + 2) + math.sin(z * .13 + 1) + 2) * .99) % 4]
    if k in (0, 3): P('sapin_plie', (x, y, z), r, e * (.9, 1.1)[i % 2], h=7.6, graine=0, col=c[0], pointe=c[1], tronc='#3f2e38')
    elif k == 5: P('arbre_sec', (x, y, z), r, e, graine=i % 3)
    else: P('feuillu', (x, y, z), r, e * (.93, 1.07)[i % 2], h=7.5, graine=i % 2, col=c[0], col2=c[1], tronc='#3f2e38', large=1.15)
for i, (x, z) in enumerate(seme(34, -52, 52, -54, 24, 6.5, 2.8)): P('feuillu', (x, Y(x, z) - .1, z), g.uniform(0, 360), g.uniform(.9, 1.25), h=6.1, graine=i % 2, col=('#ff9ac0', '#ffc24a', '#8fd06a', '#ff7f66')[i % 4], col2=('#ffd0e0', '#ff9a3a', '#4fb878', '#ffb03a')[i % 4], tronc='#8a5a4a')
[P('feuillu', (x, Y(x, z) - .1, z), 60 * i, e, h=6.1, graine=i % 2, col=('#ffc24a', '#ff7f66', '#8fd06a')[i % 3], col2=('#ff9a3a', '#ffb03a', '#4fb878')[i % 3], tronc='#8a5a4a') for i, (x, z, e) in enumerate(((-17.6, -21.4, 1.1), (-39.6, -21.8, 1.2), (-51.6, 20., 1.), (-17., 17.4, .95), (-29.4, 6.6, .9)))]
for i, (x, z) in enumerate(seme(70, -52, 52, 25, 53, 1.4, 1.5, garde=False)): k = i % 6; P(*((('fougere', 'touffe', 'fougere', 'champignons', 'racine', 'fourre')[k]), (x, Y(x, z) - .05, z), g.uniform(0, 360), g.uniform(.85, 1.3)), **(dict(col=('#4f9a7a', '#7a6ab0')[i % 2], graine=0, t=1.) if k in (0, 2) else dict(col='#3a6a5a', graine=i % 2) if k == 1 else dict(col=('#6fe0d0', '#e08ae8')[i % 2], lueur=.9, graine=0, t=1.5) if k == 3 else dict(l=2.6, h=.75, graine=i % 2) if k == 4 else dict(col='#34584e', graine=i % 2, h=1.5)))
n = 0
for _ in range(2600):
    x, z = g.uniform(-53, 53), g.uniform(-53, 26)
    if n >= 170 or not libre(x, z, .5, 1.7) and not (drect(x, z, FERME) < -1 and dch(x, z) > 1.5 and drect(x, z, MAIS) > 1.4 and drect(x, z, GRAN) > 1.4 and not (-35.5 < x < -17.5 and z > 9.6) and math.hypot(x + 32.5, z + 2.5) > 7.5 and detang(x, z) > 1.35 and g.random() < .35) or math.sin(x * .2 + 1) * math.cos(z * .24) + .4 * math.sin(x * .6) < 0: continue
    c = int((math.sin(x * .13) + math.sin(z * .17 + 2) + 2) * .99) % 4; n += 1; P('pre', (x, Y(x, z), z), g.uniform(0, 360), g.uniform(.9, 1.35), t=1.6, graine=n % 3, cols=('#ff8fb4,#ffd45a,#ffffff', '#b48cff,#ff8fb4,#ffffff', '#ffd45a,#ff9a4a,#ffffff', '#7fc8ff,#b48cff,#ffffff')[c])
for i, (x, z, r) in enumerate(((8, 8.6, 30), (-6, 21, -20), (14, -26, 60), (6, 30.4, 20), (-26, 48, -30), (34, 45, 70))): P('tronc_couche', (x, Y(x, z) - .05, z), r, l=(4.2, 5.)[i % 2], graine=i % 2, mousse='#8fc85a' if z < 26 else '#4fae8a')
P('panneaux', (2.6, Y(2.6, 1.4), 1.4), 0, n=4, graine=1); P('panneaux', (1.8, Y(1.8, 31.6), 31.6), 180, n=4, graine=3); P('panneaux', (-12.6, Y(-12.6, 46.4), 46.4), 60, n=2, graine=2); [P('lampadaire', (0, 0, 0))] if False else None
n = 0
for _ in range(5000):
    x, z = g.uniform(-62, 62), g.uniform(-62, 60)
    if n > 190 or not (abs(x) > 56 or z < -56.5 or z > 55) or abs(x - 2) < 3 and z > 50: continue
    n += 1; P('cime', (x, Y(x, z) - .4, z), g.uniform(0, 360), g.uniform(.95, 1.5), h=7.4, graine=n % 3, col=('#6fae6a', '#e0925a', '#5fa08a')[n % 3] if z < 22 else ('#2a5650', '#43396a', '#6a3a50')[n % 3], solide=False)
for i, (x, y, z, t) in enumerate(((-34, 21, -34, 1.5), (10, 24, -48, 1.7), (40, 20, -36, 1.3), (-50, 20, 6, 1.2), (24, 23, 14, 1.4), (-10, 25, 6, 1.6), (52, 21, 24, 1.3), (-28, 22, 34, 1.4), (8, 24, 44, 1.5))): P('nuage', (x, y, z), g.uniform(-30, 30), t, graine=i % 3, solide=False)
# ── lanternes du grand chemin : posées et allumées par le jeu (lan0 = près de la ferme) ──
LAN = [(-9.4, 6.6, 180), (-3.2, 2., 90), (-3.8, 10.4, 90), (1.2, 17., -90), (-4.4, 23.4, 90), (.8, 29.4, -90), (-2.8, 35.6, 90), (3., 41.4, 200), (5.4, 47.4, -90), (3.2, -7.6, -30), (10.4, -8.4, 0), (18.4, -1.6, 180), (-2., -14.4, 90), (3.2, -21.6, -90), (-2.2, -29.6, 90), (3., -37., -90)]
[m.repere(f'lan{i}', (x, Y(x, z) - .04, z), r) for i, (x, z, r) in enumerate(LAN)]
# ── lumières ──
m.lampe((0, 0, 0), '#fff0d2', 1.25, 'jour', 'soleil', r=.012, dir=(.46, -.7, -.42)); m.lampe((0, 0, 0), '#ff8f58', 1.2, 'soir', 'soleil', r=.02, dir=(.9, -.25, -.2)); m.lampe((0, 0, 0), '#9db8ff', .5, 'nuit', 'soleil', r=.012, dir=(-.42, -.76, -.4))
# ── objets mobiles ──
@meuble('propre', portee=90.)
def battant_grange(l=1.8, h=3.16): F = Forme(); F.boite((l / 2, h / 2, 0), (l - .02, h, .08), 'bois', '#b5483c', .01, bois=1, decoupe=1.6); [F.boite((l / 2, y, s * .05), (l - .06, .16, .03), 'bois', '#f0e6d6', .006, bois=0) for y in (.14, h / 2, h - .14) for s in (-1, 1)]; [F.boite((l / 2, h * q, s * .05), (math.hypot(l, h / 2) - .3, .13, .025), 'bois', '#f0e6d6', .006, (0, 0, math.degrees(math.atan2(h / 2 - .2, l)) * k), bois=0) for q, k in ((.26, 1), (.74, -1)) for s in (-1, 1)]; return F
@meuble(None, portee=90.)
def cheval(col='#8a5a44', crin='#3a2430'):
    F = Forme(); F.boule((0, 1.2, 0), (.32, .36, .72), 14, 'velours', col); F.boule((0, 1.24, -.5), (.31, .36, .34), 11, 'velours', col); F.tube([(0, 1.35, .5), (0, 1.75, .85), (0, 1.98, 1.02)], [.24, .17, .13], 10, 'velours', col); F.tube([(0, 2.02, .98), (0, 1.86, 1.28), (0, 1.76, 1.46)], [.15, .12, .09], 9, 'velours', col); F.boule((0, 1.75, 1.47), (.09, .08, .08), 8, 'velours', '#4a3038'); [F.cyl((s * .08, 2.1, .96), (s * .1, 2.27, .93), .045, .005, 5, 'velours', col) for s in (-1, 1)]; [F.boule((s * .125, 1.96, 1.12), .03, 7, 'uni', '#17121f') for s in (-1, 1)]
    [F.tube([(s * .19, 1.05, z), (s * .2, .55, z + (.05 if z > 0 else -.06)), (s * .2, .08, z)], [.13, .075, .06], 7, 'velours', col) for s in (-1, 1) for z in (.48, -.56)]; [F.cyl((s * .2, 0, z), (s * .2, .11, z), .085, .07, 7, 'cuir', '#2a2028') for s in (-1, 1) for z in (.48, -.56)]; [F.boule((0, 2.1 - .1 * i, .86 - .1 * i), (.05, .14, .1), 7, 'velours', crin, bruit=.15, graine=i, souple=10) for i in range(6)]; F.tube([(0, 1.35, -.8), (0, 1.2, -1.02), (.04, .6, -1.04)], [.07, .1, .03], 7, 'velours', crin, souple=[0, 14, 40]); return F
@meuble(None, portee=70.)
def poule(col='#f4ecdc'): F = Forme(); F.boule((0, .2, 0), (.13, .13, .18), 10, 'papier', col); F.mail([(0, .24, -.12), (.05, .4, -.26), (-.05, .4, -.26), (0, .3, -.3)], [(0, 1, 2), (0, 2, 1), (1, 3, 2), (1, 2, 3)], 'papier', nuance(col, .85), lisse=False); F.tube([(0, .24, .12), (0, .36, .17)], [.07, .05], 7, 'papier', col); F.boule((0, .39, .18), .058, 8, 'papier', col); F.cyl((0, .385, .22), (0, .375, .3), .022, .003, 5, 'uni', '#e8a03a'); [F.boule((0, .455, .2 - .03 * i), (.012, .03, .025), 5, 'uni', '#d93a4a') for i in range(3)]; [F.boule((s * .05, .4, .2), .01, 5, 'uni', '#17121f') for s in (-1, 1)]; [F.cyl((s * .05, 0, .0), (s * .05, .1, .0), .01, n=4, mat='uni', col='#e8a03a') for s in (-1, 1)]; return F
@meuble(None, portee=60.)
def fleur_blanche(): F = Forme(); F.tube([(0, 0, 0), (.03, .22, .02), (0, .42, 0)], .012, 5, 'feuille', '#5f9a5a'); [F.boule((math.cos(a) * .075, .44, math.sin(a) * .075), (.06, .022, .05), 7, 'papier', '#ffffff', .15) for a in np.arange(6) * 1.047]; F.boule((0, .455, 0), .035, 7, 'uni', '#ffd45a', .3); F.mail([(0, .14, 0), (.1, .22, .03), (.16, .2, 0), (.08, .15, -.03)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], 'feuille', '#6fb06a', lisse=False); return F
@meuble(None, portee=60.)
def huile(): F = Forme(); F.tour((0, 0, 0), [(.13, 0), (.14, .02), (.14, .26), (.05, .34), (.04, .4), (0, .4)], 12, 'metal', '#c98a3a'); F.tube([(.12, .1, 0), (.24, .24, 0), (.3, .34, 0)], [.03, .02, .012], 6, 'metal', '#c98a3a'); F.tube([(-.12, .08, 0), (-.23, .18, 0), (-.12, .28, 0)], .014, 6, 'metal', '#a86a2a'); F.cyl((0, .06, 0), (0, .2, 0), .143, n=12, mat='papier', col='#f4ecdc'); return F
@meuble(None, portee=80.)
def planche(): F = Forme(); [F.boite((0, .04 + .07 * i, .03 * i), (2.4, .06, .16), 'bois', nuance('#c9a06a', .92 + .08 * i), .01, (0, 5 * i - 4, 0), bois=0) for i in range(3)]; return F
[P.cle(k, _nom=k) for k in ('battant_grange', 'poule', 'fleur_blanche', 'huile', 'planche', 'lanterne_main', 'st_bas', 'st_torse', 'st_tete', 'st_bras', 'portail', 'caillou', 'cheval', 'pantin', 'crochet')]; P.cle('cheval', _nom='cheval2', col='#d9b48a', crin='#f4ecdc'); P.cle('lanterne', _nom='lanterne_on', allume=1); P.cle('lanterne', _nom='lanterne_off', allume=0); P.cle('barriere', _nom='barriere_neuve', l=3., graine=1); P.cle('porte', _nom='porte_ferme', l=1.1, col='#8a5a44'); P.cle('porte', _nom='porte_hopital', l=.8, col='#9ab0b4', vitre=1); P.cle('porte', _nom='porte_mauve', l=1.1, col='#8a5a80')
# ── repères ──
R = lambda n, x, z, r=0., y=None, **k: m.repere(n, (x, Y(x, z) if y is None else y, z), r, **k)
R('depart', -4, 8, 90); R('menu', -9.5, 7.6, 250); R('cour', -31, -2, 0); R('cour_n', -30, -7, 180); R('cour_s', -30, 6, 0); R('devant_maison', -24.5, -8.6, 0); R('maison', -25, -14, 90, SOLH); R('cuisine', -21.8, -17.4, 180, SOLH); R('devant_grange', -35.6, -9.4, -90); R('grange', -41, -9.4, 90, SOLH); R('grange_fond', -48.6, -8.6, 90, SOLH); R('etage', -45.6, -9., 90, HE); R('escalier', -38.9, -5.8, 0, SOLH); R('enclos', -46, 11, 0); R('poulailler', -33.6, -19.2, 180); R('champ', -26, 9.6, 0); R('etang', -44, -17, 200); R('puits', -30, -7, 200)
R('croisee', 0, 2, 180); R('chemin_s', -1, 24, 180); R('oree', 0, 34, 180); R('chemin_n', .5, -24, 180); R('devant_claire', .5, -41.6, 180); R('claire', .6, -47.4, 180, yc); R('village', 21, -4, 90); R('place', 35, -3, 180); R('hopital', 47, -19.4, 180, yh); R('devant_hopital', 46.8, -13.8, 180); R('ecole_morte', 46, -5.4, 90); R('boutique', 27.4, -11.6, 220); R('foret', 6, 44, 180); R('devant_affut', 23.4, 45, 200); R('foret_e', 38, 30, 0); R('eglise', -38.4, 40.5, -90, ye); R('nef', -44, 40.5, -90, ye); R('autel', -49.6, 40.5, 90, ye); R('devant_eglise', -33, 40.4, -90); R('sortie_s', 2.4, 54, 180)
for i, (x, z, _) in enumerate(LF): R(f'barr{i}', x, z, 0)
# points de la barrière que Fen vient tester (dehors), milieu de panneau
for i, (x, z, r) in enumerate(((-12.6, -14, 90), (-12.6, 14, 90), (-26, 23.4, 0), (-43, 23.4, 0), (-55.2, 10, -90), (-55.2, -8, -90), (-44, -27.4, 180), (-24, -27.4, 180))): R(f'essai{i}', x, z, r)
if __name__ == '__main__' and 'plan' in sys.argv:
    from PIL import Image; k = 6; gx_, gz_ = np.arange(X0, X1, 1 / k), np.arange(Z0, Z1, 1 / k); XX, ZZ = np.meshgrid(gx_, gz_); H = haut(XX, ZZ); a, b = np.gradient(H, 1 / k); ny = 1 / np.sqrt(1 + a * a + b * b); I = couleur(XX, ZZ, ny) * np.clip(.75 + .5 * (a * .6 - b * .6), .3, 1.15)[..., None]; I[ny < .62] = (150, 60, 60); L = lambda x, z, r, c: I.__setitem__((np.hypot(XX - x, ZZ - z) < r), c); [L(x, z, .5, (30, 90, 60)) for x, z in ARB]; [L(q['p'][0], q['p'][2], .8, (90, 40, 110)) for q in m.poses if not q['o'].startswith(('cime', 'pre', 'chou', 'ble', 'feuillu', 'sapin', 'arbre', 'nuage'))]; [I.__setitem__((np.abs(drect(XX, ZZ, r)) < .15), (20, 20, 20)) for r in (MAIS, GRAN, CLAI, HOPI, EGLI)]; [L(v['p'][0], v['p'][2], .5, (30, 40, 220)) for v in m.rep.values()]; Image.fromarray(np.clip(I, 0, 255).astype('u1')).save(sys.argv[-1]); print(len(ARB), 'arbres', len(m.poses), 'poses', sum(len(m.objets[q['o']]['g']['f']) for q in m.poses), 'triangles', len(m.lampes), 'lampes'); sys.exit()
m.cuire(apercu='apercu' in sys.argv)
