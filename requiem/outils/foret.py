"""La frontière de couleur : la forêt de papier en noir et blanc derrière l'école, la ligne où le monde se colore, la grande plaine,
la forêt profonde en chemin creux, la clairière à la table de goûter, le portail. L'école est au sud (z > 0), le portail au nord."""
import sys; from foret_mobilier import *; from foret_mobilier import _g
m = Monde('foret', 9, couches=('jour', 'soir', 'nuit', 'lueurs'), ciel={'jour': (('#a9c8f4', .30), ('#f2ecdf', .25), ('#8a8e88', .05)), 'soir': (('#6a62a8', .2), ('#ff9a78', .24), ('#1c1626', .0)), 'nuit': (('#2c3f7a', .17), ('#3d5a86', .13), ('#070a14', .0))}, volume=(2.1, 1.6), nav=.5); P = Mobilier(m)
X0, X1, Z0, Z1 = -48., 48., -84., 66.; g = np.random.default_rng(5)
def s_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
FR = lambda x: 9. + 2.2 * np.sin(np.asarray(x, float) * .13 + .6)                                                   # la frontière
DOIGT = lambda x: FR(x) + 2.1 * np.sin(np.asarray(x, float) * .83) * np.sin(np.asarray(x, float) * .31 + 1) + 1.3 * np.sin(np.asarray(x, float) * 1.7 + 2)   # langues de couleur
TACHES = [(-23., 31., 2.9, '#4fae4a'), (25., 33., 2.6, '#ff6f9c'), (1.5, 21.5, 2.3, '#4aa6e8')]
CL = (9., -66.)                                                                                                       # la clairière
SENT = [[(0, 62), (0, 52), (-5, 45), (-14, 39), (-23, 31), (-20, 20), (-10, 14), (-2, 9), (-3, -2), (-7, -12), (-5, -23), (-10, -28)], [(-5, 45), (6, 40), (17, 40), (25, 33), (22, 22), (11, 15), (-2, 9)], [(6, 40), (3, 30), (1.5, 21.5), (-10, 14)], [(3, 30), (-10, 29), (-23, 31)], [(1.5, 21.5), (11, 15)],
        [(-10, -28), (-20, -33), (-25, -42), (-16, -49), (-6, -45), (0, -36), (-10, -28)], [(0, -36), (11, -33), (22, -38), (24, -48), (13, -51), (3, -49), (-6, -45)], [(-16, -49), (-15, -58), (-5, -61), (3, -49)], [(24, -48), (21, -58), (12, -58.6)], [(-5, -61), (3, -58), (9, -59)], [(9, -59), (9, -66), (9, -75)]]
NB = SENT[:5]; FD = SENT[5:]
def _dseg(X, Z, L):
    d = np.full(np.shape(X), 99.)
    for (a, b), (c, e) in zip(L[:-1], L[1:]): u, v = c - a, e - b; t = np.clip(((X - a) * u + (Z - b) * v) / (u * u + v * v), 0, 1); d = np.minimum(d, np.hypot(X - a - t * u, Z - b - t * v))
    return d
def dsent(X, Z, S=SENT): return np.min([_dseg(X, Z, L) for L in S], 0)
def dcl(X, Z): return np.sqrt(((X - CL[0]) / 6.6) ** 2 + ((Z - CL[1]) / 5.6) ** 2)
def haut(X, Z):
    X, Z = np.asarray(X, float), np.asarray(Z, float); nb = s_(2, 15, Z - FR(X) + 9); nu = s_(-26.5, -30, Z)
    y = 2.6 * nb + (.34 * np.sin(.23 * X + 1.3) * np.cos(.19 * Z) + .2 * np.sin(.43 * X - .33 * Z + 2.)) * s_(60, 52, Z)      # plateau de papier, puis descente vers la plaine
    y = y + (1 - nb) * (1 - nu) * (.75 * np.exp(-((X + 20) ** 2 + (Z + 8) ** 2) / 60) + 1.1 * np.exp(-((X - 21) ** 2 + (Z + 14) ** 2) / 70) - .25 * np.exp(-((X - 3) ** 2 + (Z + 8) ** 2) / 90))
    e = dsent(X, Z, FD); cr = 1.9 + .5 * np.sin(X * .3 + Z * .21); y = y + nu * (cr * s_(1.75, 3.3, np.minimum(e, 4.6 * dcl(X, Z) - 2.2)) + .55 * s_(-30, -60, Z))            # chemins creux
    y = y - .07 * (1 - s_(.6, 1.4, dsent(X, Z))) * (1 - nu)
    c = dcl(X, Z); y = y + (.62 + .1 - y) * (1 - s_(1.02, 1.3, c)) * nu
    b = 7.5 * s_(38.5, 46, np.abs(X) + 1.2 * np.sin(Z * .27)) + 7. * s_(-74, -82, Z) * (1 - (1 - s_(2.2, 3.4, np.abs(X - 9))) * s_(-80, -78, Z)); return y + b
Y = lambda x, z: float(haut(x, z))
VERT, CHEM, FEUIL = '#74ad55', '#cf9c62', '#4b6b54'
def couleur(X, Z, ny):
    e = dsent(X, Z); k = s_(-.7, .7, Z - DOIGT(X)); nu = s_(-22, -31, Z + 2 * np.sin(X * .4)); h = lambda c: np.array(coul(c), float); mx = lambda a, b, t: a + (b - a) * t[..., None]
    gr = np.zeros(X.shape + (3,)) + h('#cfced3'); gr = mx(gr, h('#a7a6ae'), .55 * (.5 + .5 * np.sin(X * .55 + 1.9 * np.sin(Z * .43)))); gr = mx(gr, h('#8f8d98'), .8 * (1 - s_(.75, 1.35, e + .18 * np.sin(X * 2.1) * np.sin(Z * 1.7)))); gr = mx(gr, h('#4c4a55'), .55 * np.exp(-((e - 1.42) / .16) ** 2)); gr = mx(gr, h('#6f6d78'), .7 * s_(.55, .8, np.sin(X * .9 + 2.3 * np.sin(Z * .37)) * np.sin(Z * .8 + 1.7 * np.sin(X * .41)))); gr = mx(gr, h('#6d6b76'), s_(.86, .66, ny)); gr = mx(gr, h('#7f7d88'), s_(60.5, 62, Z))
    co = np.zeros(X.shape + (3,)) + h(VERT); co = mx(co, h('#a5c45a'), .6 * (.5 + .5 * np.sin(X * .34 + 1.4 * np.sin(Z * .31 + 1)))); co = mx(co, h('#4f9a6a'), .5 * (.5 + .5 * np.sin(X * .19 - Z * .27))); fo = np.zeros(X.shape + (3,)) + h(FEUIL); fo = mx(fo, h('#7a5a78'), .55 * (.5 + .5 * np.sin(X * .47 + 1.6 * np.sin(Z * .37)))); fo = mx(fo, h('#8a5a4a'), s_(.84, .66, ny)); co = mx(co, fo, nu); co = mx(co, h(CHEM) * .95, (1 - s_(.55, 1.55, e)) * (1 - .35 * nu)); co = mx(co, h('#d9b07a'), (1 - s_(.7, 1.1, dcl(X, Z))) * .8)
    r = mx(co, gr, k); f = np.exp(-((Z - DOIGT(X)) / .8) ** 2); r = mx(r, h('#ffffff'), .5 * f)
    for x, z, t, c in TACHES: d = np.hypot(X - x, Z - z) + .55 * np.sin(np.arctan2(Z - z, X - x) * 5 + x); r = mx(r, h(c), 1 - s_(t * .7, t * .98, d))
    return r
def matiere(X, Z, ny): q = np.full(X.shape, M['herbe']); q[(Z > DOIGT(X))] = M['papier']; q[dsent(X, Z) < 1.] = M['terre']; q[(Z > DOIGT(X)) & (dsent(X, Z) < 1.)] = M['papier']; q[ny < .7] = M['roche']; return q
# ── zones ──
XS, ZS = (-48, -16, 16, 48), (-84, -54, -26, 4, 34, 66)
[m.zone(f'{"abcde"[j]}{i}', (XS[i], -2, ZS[j]), (XS[i + 1], 15, ZS[j + 1]), ext=True) for j in range(5) for i in range(3)]
m.terrain(X0, Z0, X1, Z1, haut, pas=1., mat=matiere, col=couleur, dens=5.6); [m.bloc(c, t) for c, t in (((0, 4, 65.4), (96, 14, 1)), ((-43.6, 5, -9), (1, 16, 150)), ((43.6, 5, -9), (1, 16, 150)), ((0, 5, -79.6), (96, 16, 1)))]
NOIR, GRIS = '#25232c', ('#d9d8de', '#8d8b95', '#f1f0f4', '#5b5963')
# ── lisière de l'école ──
[P('grillage', (x, Y(x, 61.6), 61.6), 0) for x in (-34.5, -31.5, -28.5, -25.5, -22.5, -19.5, -16.5, -13.5, -10.5, -7.5, -4.5, 4.5, 7.5, 10.5, 13.5, 16.5, 19.5, 22.5, 25.5, 28.5, 31.5, 34.5)]; [P('grillage', (x, Y(x, 62.6), 62.6), r, l=1.4) for x, r in ((-2.9, 78), (2.9, 102))]
[P('pilier', (x, Y(x, 61.6) - .1, 61.6), 0, h=2.7, t=.42, mat='brique', col='#a3a1ab') for x in (-3., 3.)]; P('lampadaire', (-4.4, Y(-4.4, 60.4), 60.4), 90, col='#2f2e38'); m.lampe((-3.5, 4.1 + Y(-4, 60), 60.4), '#fff1d8', 2.4, 'nuit', r=.12, halo=.5); P('banc_public', (6.2, Y(6.2, 59.6), 59.6), 196); P('poubelle', (8.2, Y(8.2, 60.2), 60.2)); P('panneaux', (3.4, Y(3.4, 53.4), 53.4), 20, n=3, col='#b9b7c0'); P('panneaux', (-7.2, Y(-7.2, 43.2), 43.2), -40, n=4, col='#c9c7cf', graine=2)
m.bloc((-24, 3, 61.6), (43, 8, .3)); m.bloc((24, 3, 61.6), (43, 8, .3))
# ── placement des arbres : refus si trop près d'un chemin, d'une chose ou d'un autre arbre ──
ARB, INT = [], [(x, z, t + 1.) for x, z, t, _ in TACHES] + [(3.4, 53.4, 1), (-7.2, 43.2, 1.2), (6.2, 59.6, 1.5), (-20, -8, 5.4)]
def seme(n, x0, x1, z0, z1, d, ds, si=lambda x, z: True, essais=40):
    out = []
    for _ in range(n * essais):
        if len(out) >= n: break
        x, z = g.uniform(x0, x1), g.uniform(z0, z1)
        if not si(x, z) or dsent(x, z) < ds or any(math.hypot(x - a, z - b) < r for a, b, r in INT) or any((x - a) ** 2 + (z - b) ** 2 < d * d for a, b in ARB): continue
        ARB.append((x, z)); out.append((x, z))
    return out
# rochers uniques
def roc(c, r, gr, n=14, **k): v, f, q = roc_col(r, gr, n, **k); m.mail(v + np.asarray(c, float), f, 'roche', q); INT.append((c[0], c[2], max(r[0], r[2]) + .7))
for i, (x, z, r) in enumerate(((-12, 48.5, 1.5), (12.5, 47, 1.2), (-31, 38, 1.9), (12, 27, 1.8), (-13, 23.4, 1.3), (33, 26, 2.1), (-5.5, 35, 1.2), (31, 44, 1.6))): roc((x, Y(x, z) + r * .22, z), (r * 1.15, r * .92, r), 30 + i, col='#b7b5bf', k=0)
for i, (x, z, r) in enumerate(((-15, -2.4, 1.5), (-10.4, -17.6, 1.6), (4, -15, 1.4), (12, -4, 1.9), (17.4, -20, 1.6), (27, -7, 2.2), (-28, -16, 2.), (6.5, 1.5, 1.1), (-29, 0, 1.6), (1.5, -21.4, 1.05))): roc((x, Y(x, z) + r * .22, z), (r * 1.15, r * .95, r), 50 + i, col=('#b3a7c4', '#c9a99a', '#9aa8bc')[i % 3], k=.7)
for i, (x, z, r) in enumerate(((-16, -38, 1.9), (-5, -53, 1.8), (13, -43, 2.2), (-26, -51, 1.7), (29, -42, 1.9), (17, -63, 1.6), (-9, -66, 2.))): roc((x, Y(x, z) + r * .1, z), (r * 1.15, r * 1.05, r), 70 + i, col='#7d7a96', k=.8)
# ── forêt de papier ──
for i, (x, z) in enumerate(seme(118, -39, 39, 13, 58.4, 3.1, 1.55, lambda x, z: z > DOIGT(x) + 1.2 and not (abs(x) < 7 and z > 50))):
    k = i % 7; y = Y(x, z) - .1; r = g.uniform(0, 360); e = g.uniform(.9, 1.2)
    if k in (0, 2, 5): P('bouleau', (x, y, z), r, e * (.86, 1., 1.12)[i % 3], h=7.4, graine=i % 3, col=GRIS[(i // 7) % 2])
    elif k in (1, 4): P('sapin_plie', (x, y, z), r, e * (.86, 1.12)[i % 2], h=6.2, graine=i % 2, col='#5d5b66', pointe='#e9e8ee', tronc=NOIR)
    elif k == 3: P('arbre_sec', (x, y, z), r, e, graine=i % 3, col='#2f2d37')
    else: P('feuillu', (x, y, z), r, e * (.9, 1.08)[i % 2], h=6.1, graine=i % 2, col='#bdbbc5', col2='#f0eff3', tronc=NOIR)
for i, (x, z) in enumerate(seme(60, -39, 39, 12, 58, 1.5, 1.15, lambda x, z: z > DOIGT(x) + .6)): k = i % 5; P(*((('fougere', 'touffe', 'fougere', 'fourre', 'souche')[k]), (x, Y(x, z) - .04, z), g.uniform(0, 360), g.uniform(.8, 1.25)), **(dict(col='#77757f' if i % 2 else '#dddce2', graine=0) if k in (0, 2) else dict(col='#9c9aa4', graine=i % 2) if k == 1 else dict(col='#62606b', graine=i % 2, h=1.4) if k == 3 else dict(col='#4a4852')))
for i, (x, z, r) in enumerate(((-9, 39.4, 30), (14, 34, -40), (-17, 26, 70), (30, 38, 12), (6, 25.6, 100), (-28, 24, -20))): P('tronc_couche', (x, Y(x, z) - .05, z), r, l=(4.2, 5.)[i % 2], graine=i % 2, col='#4a4852', mousse='#d9d8de')
# feuilles de papier au sol
@meuble(None, False, True, portee=40.)
def feuillets(n=9, graine=0, col='#ffffff', t=1.4):
    F = Forme(); g = _g(graine)
    for i in range(n):
        a = g.uniform(0, 6.28); r = t * math.sqrt(g.random()); l, w = g.uniform(.12, .2), g.uniform(.08, .14)
        with F.la((math.cos(a) * r, .02 + .012 * i / n, math.sin(a) * r), (g.uniform(-9, 9), g.uniform(0, 360), g.uniform(-9, 9))): F.brut([(-w, 0, -l), (w, 0, -l), (w, .02, l), (-w, .0, l)], [(0, 1, 0)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 3, 2), (0, 2, 1)], 'papier', nuance(col, g.uniform(.72, 1.)))
    return F
for i in range(46): x, z = g.uniform(-30, 30), g.uniform(13, 58); P('feuillets', (x, Y(x, z), z), g.uniform(0, 360), graine=i % 4)
# ── les trois taches : la seule couleur du monde de papier ──
for i, (x, z, t, c) in enumerate(TACHES):
    pal = ('#ffffff,#ffe25a,#b6f06a', '#ff8fb4,#ff4f86,#ffe0ea', '#6fc4ff,#3f86e8,#e6f6ff')[i]; [P('pre', (x + math.cos(a) * t * .55, Y(x + math.cos(a) * t * .55, z + math.sin(a) * t * .55), z + math.sin(a) * t * .55), a * 57, cols=pal, t=.95, n=8, herbes=7, vert=c, graine=i) for a in (.4, 2.5, 4.6)]; P('champignons', (x - t * .5, Y(x - t * .5, z + t * .4), z + t * .4), 40 * i, col=c, graine=i, lueur=.35, t=1.2); m.lampe((x, Y(x, z) + 1.2, z), nuance(c, 1.2), 1.3, 'lueurs', r=.3, halo=.8); m.repere(f'tache{i}', (x, Y(x, z), z), 0)
P('feuillu', (-26.4, Y(-26.4, 33.2), 33.2), 0, h=4.6, col='#5fbf52', col2='#8fd65a', graine=4)
# ── la frontière : d'un côté l'encre, de l'autre la couleur ──
for i, x in enumerate(np.arange(-36, 37, 4.4)):
    x = float(x + g.uniform(-.8, .8)); z = float(DOIGT(x)) + g.uniform(-3.4, -1.6)
    if dsent(x, z) < 1.7: continue
    P('feuillu', (x, Y(x, z) - .1, z), g.uniform(0, 360), g.uniform(.7, .98), h=6.1, graine=i % 2, col=('#ff9ac0', '#ffc24a', '#8fd06a', '#ff7f66')[i % 4], col2=('#ffd0e0', '#ff9a3a', '#4fb878', '#ffb03a')[i % 4], tronc='#8a5a4a'); ARB.append((x, z))
for i, x in enumerate(np.arange(-37, 38, 1.75)):
    x = float(x); z = float(DOIGT(x)) - g.uniform(.9, 2.6); P('pre', (x, Y(x, z), z), g.uniform(0, 360), t=1.6, graine=i % 3, cols=('#ff8fb4,#ffd45a,#ffffff', '#b48cff,#ff8fb4,#ffffff', '#ffd45a,#ff9a4a,#ffffff', '#7fc8ff,#b48cff,#ffffff')[i % 4])
# ── la grande plaine ──
P('geant', (-20, Y(-20, -8) - .1, -8), 30); m.repere('arbre', (-16.6, Y(-16.6, -7.2), -7.2), 258); m.repere('gravure', (-19.02, Y(-20, -8) + 1.42, -7.35), 56)
for i, (x, z) in enumerate(seme(13, -38, 38, -24, 4, 6.4, 2.6, lambda x, z: abs(x) > 14 or z < -20)): P('feuillu', (x, Y(x, z) - .1, z), g.uniform(0, 360), g.uniform(.95, 1.25), h=6.1, graine=i % 2, col=('#ff9ac0', '#ffc24a', '#8fd06a', '#ff7f66')[i % 4], col2=('#ffd0e0', '#ff9a3a', '#4fb878', '#ffb03a')[i % 4], tronc='#8a5a4a')
n = 0
for i in range(900):
    x, z = g.uniform(-37, 37), g.uniform(-25, 6.5)
    if n >= 150 or dsent(x, z) < 1.1 or z > DOIGT(x) - 1.4 or math.sin(x * .3 + 1) * math.cos(z * .36) + .35 * math.sin(x * .9) < -.12 or any(math.hypot(x - a, z - b) < r - .6 for a, b, r in INT): continue
    c = int((math.sin(x * .17) + math.sin(z * .21 + 2) + 2) * .99) % 4; n += 1; P('pre', (x, Y(x, z), z), g.uniform(0, 360), g.uniform(.9, 1.3), t=1.6, graine=n % 3, cols=('#ff8fb4,#ffd45a,#ffffff', '#b48cff,#ff8fb4,#ffffff', '#ffd45a,#ff9a4a,#ffffff', '#7fc8ff,#b48cff,#ffffff')[c])
for i, (x, z, r) in enumerate(((9, -11, 24), (-6.5, 2.6, -30), (22, -2, 80), (-26, -19.6, 15))): P('tronc_couche', (x, Y(x, z) - .05, z), r, l=(4.2, 5.)[i % 2], graine=i % 2, mousse='#8fc85a'); INT.append((x, z, 2.4))
for i, (x, z, r) in enumerate(((15.4, -12, 8), (18.4, -11.4, 14), (24, -15.6, -50), (-12.5, 3.6, -14))): P('barriere', (x, Y(x, z) - .1, z), r, l=3., graine=i % 2)
P('panneaux', (-1.4, Y(-1.4, -23.6), -23.6), 10, n=4, graine=1); P('panneaux', (-13.2, Y(-13.2, -26.8), -26.8), 60, n=3, graine=3)
# ── la forêt profonde ──
FC = (('#2f6b62', '#3f8a72'), ('#4a3f7a', '#7a56a0'), ('#8a3f52', '#c2584a'), ('#2a5570', '#3a7a90'))
for i, (x, z) in enumerate(seme(150, -39, 39, -79, -28, 2.75, 2.15, lambda x, z: dcl(x, z) > 1.24)):
    k = i % 6; y = Y(x, z) - .15; r = g.uniform(0, 360); e = g.uniform(.95, 1.25); c = FC[int((math.sin(x * .13) + math.sin(z * .11 + 1) + 2) * .99) % 4]
    if k in (0, 3): P('sapin_plie', (x, y, z), r, e * (.9, 1.1)[i % 2], h=7.6, graine=0, col=c[0], pointe=c[1], tronc='#3f2e38')
    elif k == 5: P('arbre_sec', (x, y, z), r, e, graine=i % 3)
    else: P('feuillu', (x, y, z), r, e * (.93, 1.07)[i % 2], h=7.5, graine=i % 2, col=c[0], col2=c[1], tronc='#3f2e38', large=1.15)
for i, (x, z) in enumerate(seme(92, -36, 36, -77, -28, 1.3, 1.6, lambda x, z: dcl(x, z) > 1.12)): k = i % 6; P(*((('fougere', 'touffe', 'fougere', 'champignons', 'racine', 'fourre')[k]), (x, Y(x, z) - .05, z), g.uniform(0, 360), g.uniform(.85, 1.3)), **(dict(col=('#4f9a7a', '#7a6ab0')[i % 2], graine=0, t=1.) if k in (0, 2) else dict(col='#3a6a5a', graine=i % 2) if k == 1 else dict(col=('#6fe0d0', '#e08ae8')[i % 2], lueur=.9, graine=0, t=1.5) if k == 3 else dict(l=2.6, h=.75, graine=i % 2) if k == 4 else dict(col='#34584e', graine=i % 2, h=1.5)))
# champignons-lucioles le long du chemin : ils guident vers la clairière
GUIDE = [(-8.2, -29.7), (-1.2, -32.4), (1.8, -38.6), (-8., -43.6), (-13.6, -50.4), (-16.6, -56.4), (-9.4, -61.9), (-.6, -59.4), (4.6, -56.6), (6.9, -60.2), (12.6, -34.6), (20.4, -35.6), (25.6, -45), (19.4, -51.4), (22.8, -56), (15., -60.2), (-22.2, -34.4), (-26.6, -40.6), (-20.6, -46.4)]
for i, (x, z) in enumerate(GUIDE): c = '#6fe0d0' if i < 10 else '#e08ae8'; P('champignons', (x, Y(x, z) - .02, z), 40 * i, 1.25, col=c, lueur=.9, graine=0, t=1.5); m.lampe((x, Y(x, z) + .55, z), c, 1.15, 'lueurs', r=.15, halo=.35)
for i, (x, z, r, h) in enumerate(((-17.6, -31.6, 62, 2.7), (5.4, -35.2, 95, 2.9), (23.4, -43, 10, 2.8), (-15.4, -54, 6, 2.7), (-1, -60.4, 92, 2.8))): P('racine', (x, Y(x, z) - .1, z), r + 90, l=5.6, h=h, ray=.24, graine=i, solide=False)
for i, (x, z, r) in enumerate(((-24, -37.6, 80), (12, -52.4, 14), (17, -34.8, -60))): P('tronc_couche', (x, Y(x, z) - .05, z), r, l=3.4, ray=.3, graine=i % 2, mousse='#4fae8a', col='#5a4048')
# ── la clairière au goûter ──
yc = Y(*CL); P('table_gouter', (CL[0], yc, CL[1]), 8, 1.12); [P('pre', (CL[0] + math.cos(a) * 5.7, Y(CL[0] + math.cos(a) * 5.7, CL[1] + math.sin(a) * 4.8), CL[1] + math.sin(a) * 4.8), a * 57, t=1.3, n=9, graine=i % 2, cols='#ffd9e8,#fff2b0,#d9c4ff', vert='#5a9a6a') for i, a in enumerate(np.arange(.35, 6.4, .62)) if abs(math.cos(a)) > .3]
CLT = []
for i, a in enumerate(np.linspace(0, 6.283, 17)[:-1]):
    x, z = CL[0] + math.cos(a) * 7.7, CL[1] + math.sin(a) * 6.7
    if abs(x - CL[0]) < 2.1: continue
    CLT.append((x, z)); P('sapin_plie' if i % 2 else 'feuillu', (x, Y(x, z) - .1, z), 60 * i, 1.05, h=7.6, graine=i % 3, col='#2f6b62' if i % 2 else '#8a3f6a', **(dict(pointe='#5fae90') if i % 2 else dict(col2='#c25a7a')), tronc='#4a3440')
for i, (a, b, l) in enumerate((((4.2, -62.4), (13.8, -62.6), 0), ((3.2, -68.2), (14.9, -68), 0))): (x0, z0), (x1, z1) = a, b; P('lampions', ((x0 + x1) / 2, yc + 3.5, (z0 + z1) / 2), -math.degrees(math.atan2(z1 - z0, x1 - x0)), l=round(math.hypot(x1 - x0, z1 - z0), 1), n=7); [P('pieu', (q[0], yc, q[1]), 0, 1., h=3.5) for q in (a, b)]
for x, z, f in ((6, -62.5, 1.7), (12, -62.6, 1.7), (6, -68.2, 1.7), (12, -68, 1.7), (9, -65.4, 1.2)): m.lampe((x, yc + 2.7, z), '#ffb964', f, 'lueurs', r=.25, halo=.5 if f > 1.5 else None)
# le passage vers l'école, entre deux arbres noués
for s in (-1, 1): m.fixe.tube([(9 + s * 2.1, Y(9, -76.4) - .4, -76.4), (9 + s * 2.3, yc + 1.4, -76.5), (9 + s * 1.7, yc + 3., -76.4), (9 + s * .3, yc + 4., -76.4), (9 - s * .7, yc + 4.2, -76.3)], [.42, .3, .24, .17, .06], 10, 'ecorce', '#5a4048'); m.bloc((9 + s * 2.2, yc + 1.2, -76.4), (.7, 3, .7)); P('champignons', (9 + s * 1.7, Y(9 + s * 1.7, -75.4), -75.4), 30, 1.2, col='#ffe08a', lueur=.9, t=1.4)
m.lampe((9, yc + 1.8, -75.6), '#fff0c8', 1.6, 'lueurs', r=.4, halo=.9)
# ── lointains ──
n = 0
for _ in range(4000):
    x, z = g.uniform(-48, 48), g.uniform(-84, 62)
    if n > 175 or not (abs(x) > 41 or z < -78.5) or abs(x - 9) < 3 and z < -70: continue
    n += 1; nb = z > DOIGT(x); P('cime', (x, Y(x, z) - .4, z), g.uniform(0, 360), g.uniform(.95, 1.5), h=7.4, graine=n % 3, col=('#a9a7b2', '#6d6b76', '#d5d4da')[n % 3] if nb else ('#6fae6a', '#e0925a', '#5fa08a')[n % 3] if z > -26 else ('#2a5650', '#43396a', '#6a3a50')[n % 3], solide=False)
for i, (x, y, z, t) in enumerate(((-30, 19, -30, 1.3), (14, 22, -40, 1.6), (34, 18, -14, 1.2), (-10, 24, -52, 1.8), (-36, 21, 6, 1.1), (30, 23, 14, 1.4), (4, 25, 30, 1.5), (-24, 22, 44, 1.2), (28, 24, 46, 1.3), (2, 21, -70, 1.2))): P('nuage', (x, y, z), g.uniform(-30, 30), t, graine=i % 3, solide=False)
# ── lumières ──
m.lampe((0, 0, 0), '#fff0d2', 1.25, 'jour', 'soleil', r=.012, dir=(.5, -.66, .42)); m.lampe((0, 0, 0), '#ff8f58', 1.15, 'soir', 'soleil', r=.02, dir=(.86, -.27, -.3)); m.lampe((0, 0, 0), '#9db8ff', .62, 'nuit', 'soleil', r=.012, dir=(-.42, -.78, .34))
# ── objets mobiles ──
@meuble(None, portee=60.)
def gravure():
    """« Elle était là avant », taillé dans l'écorce."""
    F = Forme(); F.boite((0, 0, 0), (.86, .56, .05), 'bois', '#d9b48e', .02); g = _g(4)
    for j, L in enumerate((5, 5, 5)): [F.boite((-.32 + .62 * (i + .5) / L + g.uniform(-.01, .01), .16 - j * .16, .03), (.018, .09, .01), 'encre', '#2a1a20', .002, (0, 0, g.uniform(-30, 30))) for i in range(L)]; [F.boite((-.28 + .62 * (i + .5) / L, .16 - j * .16 + g.uniform(-.03, .03), .03), (.06, .014, .01), 'encre', '#2a1a20', .002, (0, 0, g.uniform(-30, 30))) for i in range(L)]
    return F
gx, gz = -19.02, -7.35; P('gravure', (gx, Y(-20, -8) + 1.42, gz), (-8, 56, 0))
for k in ('petards', 'caillou', 'cliche', 'crochet', 'pieu', 'portail'): P.cle(k, _nom=k)
for i, n_ in enumerate((1, 2, 3)):
    def _num(n=n_):
        F = Forme(); F.boite((0, 0, 0), (.62, .8, .04), 'papier', '#f7f2ea', .008); F.boite((0, .3, .022), (.5, .03, .006), 'encre', '#c2303e', .001); B = dict(a=(0, .17, .26, .06), g=(0, -.02, .26, .06), d=(0, -.21, .26, .06), b=(.13, .075, .06, .2), c=(.13, -.115, .06, .2), f=(-.13, .075, .06, .2), e=(-.13, -.115, .06, .2)); [F.boite((B[s][0], B[s][1], .024), (B[s][2], B[s][3], .01), 'encre', '#1d1b24', .003) for s in {1: 'bc', 2: 'abged', 3: 'abgcd'}[n]]; F.tube([(-.28, .4, 0), (0, .62, -.06), (.28, .4, 0)], .012, 5, 'tissu', '#c2303e'); return F
    F_[f'numero{n_}'] = (_num, None, True, False, 70.); P.cle(f'numero{n_}', _nom=f'numero{n_}')
# ── repères ──
R = lambda n, x, z, r=0., y=None, **k: m.repere(n, (x, Y(x, z) if y is None else y, z), r, **k)
R('depart', 0, 57, 180); R('menu', -3, 4, 200); R('grille', 0, 60, 180); R('panneau', 3.4, 52, 200); R('croise', -5, 45, 180); R('foret_o', -30, 34, 90); R('foret_e', 31, 34, 270); R('foret_c', 3, 30, 180); R('seuil', -2, 15, 180); R('frontiere', -2, 9.5, 180); R('passe', -3, 4, 180); R('plaine', -3, -4, 180); R('duel_a', -6, -6, 90); R('duel_b', 11, -8, 270); R('plaine_e', 24, -12, 270); R('plaine_o', -26, -12, 90); R('oree', -5, -23, 180); R('entree', -10, -28.6, 180)
for i, (x, z) in enumerate(((-10, -29), (-20, -33), (-25, -42), (-16, -49), (-6, -45), (0, -36), (11, -33), (22, -38), (24, -48), (13, -51), (3, -49), (-15, -57), (-5, -61), (3, -58.4))): R(f'n{i}', x, z)
R('goulot', 9, -59, 180); R('clairiere', 9, -62, 180); R('table', CL[0], CL[1], 0, yc); R('portail', 9, -75.8, 0); [R(f'pieu{i}', x, z) for i, (x, z) in enumerate(((3.6, -65.2), (14.2, -64.6), (9.6, -71.)))]; R('fond', 4, -69, 40)
for i, (x, z) in enumerate(((-14, 39), (-23, 26), (-10, 21), (8, 21), (19, 28), (17, 40), (-2, 36), (27, 40))): R(f'ombre{i}', x, z)
if __name__ == '__main__' and 'plan' in sys.argv:
    from PIL import Image; k = 6; gx_, gz_ = np.arange(X0, X1, 1 / k), np.arange(Z0, Z1, 1 / k); XX, ZZ = np.meshgrid(gx_, gz_); H = haut(XX, ZZ); a, b = np.gradient(H, 1 / k); ny = 1 / np.sqrt(1 + a * a + b * b); I = couleur(XX, ZZ, ny) * np.clip(.75 + .5 * (a * .6 - b * .6), .3, 1.15)[..., None]; I[ny < .62] = (150, 60, 60); L = lambda x, z, r, c: I.__setitem__((np.hypot(XX - x, ZZ - z) < r), c); [L(x, z, .5, (30, 90, 60)) for x, z in ARB]; [L(v['p'][0], v['p'][2], .6, (30, 40, 220)) for v in m.rep.values()]; Image.fromarray(np.clip(I, 0, 255).astype('u1')).save(sys.argv[-1]); print(len(ARB), 'arbres', len(m.poses), 'poses', sum(len(m.objets[q['o']]['g']['f']) for q in m.poses), 'triangles'); sys.exit()
m.cuire(apercu='apercu' in sys.argv)
