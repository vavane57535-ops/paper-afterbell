"""La montagne, décembre 2024 : la route et les trois bus, la forêt, le ravin, le télésiège abandonné, le lac gelé, l'entrée de la grotte."""
import sys; from ski_mobilier import *
m = Monde('montagne', 9, couches=('nuit', 'jour', 'aube', 'feux'), ciel={'nuit': (('#33457e', .20), ('#46558e', .15), ('#0a0c18', .0)), 'jour': (('#8fb0ee', .27), ('#dfe6f6', .22), ('#8a90a8', .04)), 'aube': (('#5a5f9e', .2), ('#f0a588', .22), ('#1a1626', .0))}, volume=(2.1, 1.6), nav=.5); P = Mobilier(m)
X0, X1, Z0, Z1 = -60., 60., -56., 48.; g = np.random.default_rng(12)
def s_(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
LAC = (-35., -27., 17., 11.); YL = 2.4
RAV = lambda x: -3.5 + 3. * np.sin(np.asarray(x, float) * .09)
PADS = [(-30., 7., 5.2, 'cabane'), (37., 13., 6.6, 'gare'), (11., -22., 4.6, 'abri'), (42., -37., 6.5, 'grotte'), (-11., -13., 3.6, 'arbre')]
def base(X, Z): return 6.4 * s_(31, -40, Z) + s_(29, 20, Z) * (.62 * np.sin(.21 * X + 1.3) * np.cos(.17 * Z) + .34 * np.sin(.39 * X - .31 * Z + 2.) + .14 * np.sin(.9 * X + .5 * Z) * np.cos(.7 * Z - .4 * X))
YP = {n: float(base(x, z)) for x, z, r, n in PADS}; YP['abri'] += .1
SENT = [[(0, 29), (-3, 23), (-7, 17), (-14, 11), (-22, 8), (-30, 7)], [(-7, 17), (0, 11), (9, 8), (16, 7), (20, 5), (20, -10), (17, -16), (11, -22)], [(12, 29), (18, 23), (27, 17), (37, 13)], [(37, 13), (43, 7), (44, 3), (44, -9), (43, -18), (42, -28), (42, -42)], [(-22, 8), (-22, 0), (-18, -6), (-11, -12), (-16, -18), (-21, -22)], [(-11, -12), (-3, -17), (4, -20), (11, -22), (22, -25), (33, -30), (42, -34)], [(-7, 17), (-8, 8), (-10, -2), (-11, -12)], [(20, 5), (28, 9), (37, 13)], [(43, -18), (32, -19), (22, -25)]]
def _dseg(X, Z, L):
    d = np.full(np.shape(X), 99.)
    for (a, b), (c, e) in zip(L[:-1], L[1:]): u, v = c - a, e - b; t = np.clip(((X - a) * u + (Z - b) * v) / (u * u + v * v), 0, 1); d = np.minimum(d, np.hypot(X - a - t * u, Z - b - t * v))
    return d
def dsent(X, Z): return np.min([_dseg(X, Z, L) for L in SENT], 0)
def dlac(X, Z): return np.sqrt(((X - LAC[0]) / LAC[2]) ** 2 + ((Z - LAC[1]) / LAC[3]) ** 2) + .05 * np.sin(np.arctan2(Z - LAC[1], X - LAC[0]) * 5 + 1)
def fosse(X, Z):
    """Profondeur du ravin (0 hors du ravin)."""
    d = np.abs(Z - RAV(X)) + .25 * np.sin(X * 1.1); return 4.7 * s_(1, 11, X) * s_(50.5, 41, X) * (1 - s_(2.1, 3.5, d))
def haut(X, Z):
    X, Z = np.asarray(X, float), np.asarray(Z, float); y = base(X, Z)
    for x, z, r, n in PADS: y = y + (YP[n] - y) * (1 - s_(r * .72, r * 1.35, np.hypot(X - x, Z - z)))
    y = y - .1 * (1 - s_(.7, 1.5, dsent(X, Z))) * s_(29, 25, Z) - fosse(X, Z)
    e = dlac(X, Z); kn = s_(-28, -34, Z); y = YL - .0 + (y - YL) * s_(1., 1.55 - .3 * kn, e)
    y = y + 5.4 * s_(-34.5, -38, Z) * s_(-13.5, -18, X) * s_(1.02, 1.2, e)                               # barre rocheuse sous le chalet
    ca = 1 - s_(2.2, 2.9, np.abs(X - 42)); y = y + 17 * s_(-46, -52, Z + 1.5 * np.sin(X * .23)) * (1 - ca) + 14 * s_(-52.4, -54.4, Z) * ca
    y = y + 15 * s_(-53, -58.6, X + 1.2 * np.sin(Z * .27)) + 15 * s_(53, 58.6, X + 1.2 * np.sin(Z * .31 + 2)) * (1 - (1 - s_(3.8, 4.6, np.abs(Z - 39.4))))
    for x0, z1, h in PONTS: y = np.maximum(y, np.where((Z > z1 - .9) & (Z < z1 + 9), h - .04 - .34 * np.maximum(0, Z - z1 - .3) - 1.5 * s_(1.35, 2.5, np.abs(X - x0)) - .5 * np.maximum(0, np.abs(X - x0) - 2.5), -9))   # rampes de neige au bout des ponts
    return y - 34 * s_(45.2, 48., Z)
Y = lambda x, z: float(haut(x, z))
PONTS = []; PONTS = [(x, float(RAV(x)) + 5.5, max(Y(x, RAV(x) - d), Y(x, RAV(x) + d)) + e) for x, d, e in ((20, 5, 0), (44, 4.8, .02))]
def couleur(X, Z, ny):
    c = np.zeros(X.shape + (3,)) + np.array(coul(NEIGE), float); f = lambda k, h: k[..., None] * (np.array(coul(h), float) - c)
    c += f(.35 * (.5 + .5 * np.sin(X * .5 + 1.7 * np.sin(Z * .4))) * s_(30, 22, Z), '#c3cbe6'); c += f(.62 * (1 - s_(.5, 1.5, dsent(X, Z))) * s_(30, 27, Z), '#a7afce'); r = s_(28.6, 30.4, Z) * s_(45, 44, Z); c += f(.55 * r, '#a3a7bd')
    for zz in (36.6, 38.2, 40.6, 42.2): c += f(.6 * (1 - s_(.2, 1.1, np.abs(Z - zz - .5 * np.sin(X * .08)))) * s_(19, 24, np.abs(X)), '#625f75')
    c += f((dlac(X, Z) < 1.03) * 1., '#a4c8e2'); c += f(s_(.8, .62, ny), '#837f98'); c += f(.5 * s_(.4, 2.5, fosse(X, Z)) * (ny > .8), '#93a2cc'); return c
def matiere(X, Z, ny): q = np.full(X.shape, M['neige']); q[ny < .72] = M['roche']; q[dlac(X, Z) < 1.03] = M['glace']; q[(np.abs(X - 42) < 2.4) & (Z < -45)] = M['roche']; return q
# ── zones ──
XS, ZS = (-60, -30, 0, 30, 60), (-56, -24, 6, 28, 48)
[m.zone(f'{"abcd"[j]}{i}', (XS[i], -3 if j else -1, ZS[j]), (XS[i + 1], 18 if j < 1 else 13, ZS[j + 1]), ext=True) for j in range(4) for i in range(4)]
m.terrain(X0, Z0, X1, Z1, haut, pas=.96, mat=matiere, col=couleur, dens=6.2)
# ── la route et les trois bus ──
BUS = [(1, -15., 37.2, -16, '#b9842f'), (2, -1., 38., 9, '#a8503e'), (3, 13.5, 37.2, -8, '#4a6a8e')]
for n, x, z, r, c in BUS: P('bus', (x, 0, z), 180 + r, num=n, col=c); a = R_(180 + r); m.repere(f'bus{n}', (x - math.sin(R_(r)) * 6.6, 0, z - math.cos(R_(r)) * 6.6), 180 + r); m.repere(f'porte{n}', (x + math.cos(a) * 2.4 + math.sin(a) * 3.9, 0, z - math.sin(a) * 2.4 + math.cos(a) * 3.9), 0); q = lambda u, v, w: (x + math.cos(a) * u + math.sin(a) * w, v, z - math.sin(a) * u + math.cos(a) * w); [m.lampe(q(s * .92, .95, 5.2), '#ffe9bd', 2.6, 'feux', 'spot', dir=(math.sin(a), -.16, math.cos(a)), cone=54, r=.08, halo=.5) for s in (-1, 1)]; m.lampe(q(1.9, 1.7, 3.9), '#ffb566', 1.5, 'feux', r=.25, halo=.5); m.lampe(q(-1.9, 2.1, -.5), '#ffb566', 1., 'feux', r=.3); m.lampe(q(1.9, 2.1, -1.5), '#ffb566', .9, 'feux', r=.3)
for x in np.arange(-58, 59, 4.05): P('glissiere', (x, 0, 44.4), 180)
m.bloc((0, 3, 45.1), (120, 8, .5)); P('tunnel', (53.6, 0, 39.4), -90); m.bloc((-53.4, 2, 39.4), (3, 6, 11)); P('panneau_route', (31, 0, 33.6), 200, img='danger'); P('panneau_route', (-34, 0, 33.4), 160, img='panneau_stop', inc=-9); P('bonhomme', (6.4, 0, 31.4), 200); P('lampadaire', (25.5, 0, 33.6), 180, allume=0)
for i, (x, z, l) in enumerate(((-30, 34, 5), (-42, 42, 6), (34, 42.6, 5), (45, 41, 7), (-48, 38, 8), (28, 34, 3.4), (-24, 32.6, 3), (20.6, 32, 3.2))): P('congere', (x, 0, z), g.uniform(-20, 20), l=l, h=.55 + .07 * l, graine=i)
F = m.fixe
def bande(L, w, col, dy=.012):
    """Traces de pneus sur la route (à plat)."""
    L = np.array(L, float); t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); o = np.stack([-t[:, 1], t[:, 0]], 1) * w / 2; V = np.concatenate([np.stack([L[:, 0] + s * o[:, 0], np.full(len(L), dy), L[:, 1] + s * o[:, 1]], 1) for s in (-1, 1)]); n = len(L); T = [t_ for i in range(n - 1) for t_ in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]; T = [t_ if np.cross(V[t_[1]] - V[t_[0]], V[t_[2]] - V[t_[0]])[1] > 0 else t_[::-1] for t_ in T]; F.brut(V, np.tile([0, 1, 0], (2 * n, 1)), V[:, [0, 2]], T, 'asphalte', col)
m.z = m._zone((0, 1, 36)); F = m.fixe
for n, x, z, r, _ in BUS:
    a = R_(r); d = np.array([math.sin(a), math.cos(a)])
    for s in (-1.03, 1.03): c0 = np.array([x, z]) + np.array([math.cos(a), -math.sin(a)]) * s; b1 = c0 + d * 4.4; P0, P1, P2 = c0 - d * 3.2, b1, np.array([x + 17, 41.4 + s * .8]); bande([c0 + d * k for k in np.linspace(-3.4, 2.5, 7)], .34, '#4a485a'); bande([(1 - t) ** 2 * (c0 + d * 2.5) + 2 * t * (1 - t) * (c0 + d * 4.6 + np.array([1.5, 0])) + t * t * np.array([x + 12, 42. + s * .7]) for t in np.linspace(0, 1, 11)], .3, '#5a586c', .01)
# ── foyers : quatre refuges ──
FEUX = {'camp': (-8., 33.4), 'cabane': (-30., 9.8), 'gare': (39.6, 15.2), 'abri': (11., -21.4)}
for n, (x, z) in FEUX.items(): y = Y(x, z) if n != 'camp' else 0; y += .2 if n == 'gare' else 0; P('foyer', (x, y, z), 0); m.repere(f'feu_{n}', (x, y, z), 0)
y = YP['cabane']; P('cabane', (-30, y, 5.6), 0); P('lit', (-32, y + .06, 4.3), 0, col='#5a4a6a'); P('caisse', (-28.2, y + .06, 4.2), 10, t=.6); P('tonneau', (-27.6, y + .06, 5.6)); P('tas_bois', (-34.6, y, 6.), 90); P('tas_bois', (-25.6, y, 4.8), 94, graine=2); P('souche', (-27.6, y, 9.6)); P('tronc', (-31.4, y, 12.2), 6, l=3.4, ray=.3); P('echelle', (-25.9, y, 7.9), 90) if 'echelle' in F_ else None; P('table_basse', (-30.2, y + .06, 4.), 0, l=1., prof=.6); P('bougie', (-30.4, y + .06 + .4, 4.)); m.lampe((-30, y + 1.6, 5.4), '#ff9d4e', .7, 'feux', r=.2)
y = YP['gare']; P('gare', (37, y, 12.4), 0); P('banc', (39.4, y + .2, 10.6), 180); P('caisse', (34.6, y + .2, 14.6), 14, t=.55); P('siege', (41.6, y, 17.4), 40, casse=1); P('siege', (32.2, y, 17.), -70, casse=1); P('panneau_route', (33, Y(33, 18.6), 18.6), 190, img='piste', inc=-8); P('baril', (41.8, y, 10.6)) if 'baril' in F_ else None
y = YP['abri']; P('tente', (13.6, y, -24.2), -30); P('tronc', (8.6, y, -20.), 64, l=2.8, ray=.28); P('caisse', (12.8, y, -19.4), 30, t=.45); P('tas_bois', (8., y, -23.8), 20, l=1.3, graine=5)
# câble, pylônes et sièges du télésiège
LIG = [(37., 11.4), (36., -9.8), (35., -28.), (34., -50.)]; HP = [3.3, 9., 9., 9.]; pt = []
for i, (x, z) in enumerate(LIG): y = Y(x, z) if i else YP['gare']; pt.append((x + (1.7 if not i else 0), y + HP[i], z)); i and P('pylone', (x, y, z), 0, h=HP[i], w=3.6)
m.z = m._zone((36, 3, 0)); F = m.fixe
for a, b, z_ in zip(pt[:-1], pt[1:], range(3)):
    for s in (-1, 1):
        A, B = np.array(a) + [s * 1.5, 0, 0], np.array(b) + [s * 1.8, -.4, 0]; f = lambda t: A + (B - A) * t - np.array([0, 1.1 * 4 * t * (1 - t), 0]); F.tube([f(t) for t in np.linspace(0, 1, 12)], .028, 5, 'metal', '#4a4658')
        for t in ((.3, .66) if s > 0 else (.18, .5, .84)): q = f(t); yb = Y(q[0], q[2]); q[1] - yb > 3.4 and P('siege', q, 0 if s > 0 else 180, h=2., casse=0)
# ── le ravin : deux passages, glace et rochers ──
yb = lambda x, z: (Y(x, z - 5.2) + Y(x, z + 5.2)) / 2
P('pont_tronc', (20, PONTS[0][2], float(RAV(20))), 0, l=11.); P('passerelle', (44, PONTS[1][2], float(RAV(44))), 0, l=11.)
for i, x in enumerate(np.arange(7, 53, 3.4)):
    for s in (-1, 1):
        if min(abs(x - 20), abs(x - 44)) < 2.6: continue
        z = float(RAV(x)) + s * g.uniform(3.5, 4.); t = g.uniform(.8, 1.5); P('rocher', (x + g.uniform(-.6, .6), Y(x, z) - .25 * t, z), g.uniform(0, 360), t=round(t, 1), graine=i % 5, neige=1); i % 2 or P('stalactite', (x + 1.4, Y(x + 1.4, z + s * .8) - .15, z - s * .7), 0, h=1.5, ray=.28, graine=i % 3, mat='glace', col='#a9d4ee')
# ── rochers uniques ──
def roc(c, r, gr, n=16, **k): v, f, q = roc_mail(r, gr, n, **k); m.mail(v + np.asarray(c, float), f, 'roche', q)
YG = YP['grotte']
roc((38.2, YG + 1.6, -47.4), (2.3, 3.6, 3.2), 1); roc((45.9, YG + 1.4, -47.6), (2.5, 3.4, 3.4), 2); roc((42., YG + 5.9, -48.4), (5.2, 2.3, 3.6), 3, 20); roc((42.4, YG + 10.4, -50.6), (5.4, 4.2, 3.6), 9, 18); roc((41.6, YG + 16, -52), (5.6, 4.4, 3.6), 10, 18); roc((35.2, YG + .8, -45.6), (1.9, 2., 1.7), 4); roc((48.6, YG + .6, -45.4), (1.7, 1.8, 1.8), 5); [P('stalactite', (42 + x, YG + 4.05, -46.1 - .3 * abs(x)), 0, h=h_, ray=.2, graine=i, mat='glace', col='#a9d4ee') for i, (x, h_) in enumerate(((-1.8, 1.2), (-.9, .7), (.6, .9), (1.7, 1.4)))]; [m.fixe.boule((42 + x, YG + .25, z), (.6, .3, .5), 9, 'roche', ROC, bruit=.3, graine=i) for i, (x, z) in enumerate(((-2.2, -45), (2.3, -44.6), (-1.9, -49)))] if False else None; P('os_foyer', (39.4, YG, -42.4), 30); m.fixe.boite((42, YG + 2, -52.2), (6, 6, .3), 'uni', '#05040a', .01)
roc((11, YP['abri'] + 2.2, -27.4), (5.2, 3.4, 2.6), 6, 20); roc((16., YP['abri'] + 1.2, -26.), (2.4, 2.4, 2.2), 7); roc((5.6, YP['abri'] + 1., -26.), (2.3, 2.1, 2.), 8)
for i, (x, z, r) in enumerate(((-4, 3, 1.5), (-18, 18, 1.7), (28, 0 + 4.6, 1.5), (-40, -6, 2.2), (0, -28, 1.8), (26, -34, 2.), (30, 24, 1.4), (-46, 14, 2.4), (52, -26, 2.4), (-26, -10, 1.6), (6, 20, 1.3), (52, 18, 2.2))): roc((x, Y(x, z) + r * .25, z), (r * 1.15, r * .95, r), 20 + i, 14)
for i, (x, z, r, l) in enumerate(((2.4, -1.2 + 4, 14, 3.), (5.6, 2., 14, 3.), (-1.4, 3.4 + .6, 20, 2.4), (-16, 1.4, 70, 3.), (-15.1, 4.5, 74, 2.6), (29, -23.6, -20, 3.), (-2., -10.4, -34, 3.), (-39, 14, 30, 3.))): P('muret', (x, Y(x, z) - .1, z), r, l=(3., 2.5)[l < 2.8], h=1.3, graine=i % 2)
for i, (x, z, r, l) in enumerate(((-12, 21.4, 24, 4.6), (12, 14.6, -30, 5.), (24, 12.4, 60, 4.6), (-24, -4, 10, 4.6), (32, -14.4, 32, 5.), (2, -13.4, 8, 4.6), (47, -31, 70, 4.6), (-44, 4, -30, 5.))): P('tronc', (x, Y(x, z) - .06, z), r, l=l, graine=i % 3)
# ── le chalet au loin, le lac ──
CH = (-46., -43.4); yc = Y(*CH); P('chalet_dehors', (CH[0], yc - .1, CH[1]), 28); m.lampe((CH[0] + 2.8, yc + 1.7, CH[1] + 2.6), '#ffab4e', 2.6, 'feux', r=.3, halo=.9); m.repere('chalet', (CH[0], yc, CH[1]), 28, hors=True)
for i, (x, z, l) in enumerate(((-28, -20, 3), (-41, -23, 4), (-34, -30, 5), (-24, -28, 2.6))): P('congere', (x, YL, z), g.uniform(0, 90), l=l, h=.14, graine=i)
[P('congere', (LAC[0] + math.cos(a) * LAC[2] * 1.03, YL + .02, LAC[1] + math.sin(a) * LAC[3] * 1.03), -math.degrees(a) + 90, l=(2.6, 3.4)[i % 2], h=.24, graine=i % 3) for i, a in enumerate(np.arange(-.5, 3.7, .135))]
P('caisse', (-23.4, YL, -21.6), 20, t=.4); P('souche', (-22.6, Y(-22.6, -19.6), -19.6))
# ── forêt ──
OQ = [(x, z, r * 1.12) for x, z, r, _ in PADS] + [(x, z, 2.6) for x, z in LIG] + [(-46, -43, 7.), (42, -46, 8)] + [(x, z, r + .8) for x, z, r in ((-4, 3, 1.5), (-18, 18, 1.7), (28, 4.6, 1.5), (-40, -6, 2.2), (0, -28, 1.8), (26, -34, 2.), (30, 24, 1.4), (-46, 14, 2.4), (52, -26, 2.4), (-26, -10, 1.6), (6, 20, 1.3), (52, 18, 2.2), (4, 2.6, 4), (-15.5, 3, 2.6), (29, -23.6, 1.8), (-2, -10.4, 1.8), (-39, 14, 2), (-12, 21.4, 2.4), (12, 14.6, 2.4), (24, 12.4, 2.4), (-24, -4, 2.4), (32, -14.4, 2.4), (2, -13.4, 2.4), (47, -31, 2.4), (-44, 4, 2.4))]; ARB = []
for _ in range(9000):
    x, z = g.uniform(-52, 52), g.uniform(-45, 27.4)
    if dsent(x, z) < 1.9 or dlac(x, z) < 1.28 or (abs(z - RAV(x)) < 5.2 and x > 1) or any(math.hypot(x - a, z - b) < r for a, b, r in OQ): continue
    if z < -33 and x < -12: continue
    d = 3.7 + 1.5 * (.5 + .5 * math.sin(x * .16 + 1) * math.cos(z * .19))
    if any((x - a) ** 2 + (z - b) ** 2 < d * d for a, b in ARB): continue
    ARB.append((x, z))
ARB = ARB[:200]
for i, (x, z) in enumerate(ARB):
    y = Y(x, z) - .12; k = i % 11
    if k == 10: P('mort', (x, y, z), g.uniform(0, 360), g.uniform(.9, 1.2), h=5., graine=i % 3)
    else: h = (5.4, 6.4, 7.6)[i % 3]; P('sapin_neige', (x, y, z), g.uniform(0, 360), g.uniform(.88, 1.18), h=h, graine=i % 3 + 3 * (i % 2), col=('#2f434c', '#344a48')[i % 2])
P('sapin_neige', (-11, YP['arbre'] - .1, -15.4), 20, 1., h=11., graine=7); m.repere('arbre', (-11, YP['arbre'], -12.6), 180); m.repere('tombe', (-9.3, YP['arbre'], -13.7), 200)
n = 0
for _ in range(3000):
    x, z = g.uniform(-60, 60), g.uniform(-56, 30)
    if n > 150 or (abs(x) < 54.6 and z > -48.5 and not (z < -39.5 and x < -18)) or math.hypot(x + 46, z + 43) < 6.5 or abs(x - 42) < 4: continue
    y = Y(x, z); n += 1; P('sapin_loin', (x, y - .3, z), g.uniform(0, 360), g.uniform(.8, 1.4), h=7., graine=n % 4, solide=False)
for i in range(46):
    x, z = g.uniform(-51, 51), g.uniform(-44, 27)
    if dsent(x, z) < 1.4 or dlac(x, z) < 1.2 or abs(z - RAV(x)) < 4.4 or any(math.hypot(x - a, z - b) < r * .8 for a, b, r in OQ): continue
    k = i % 4; P(*(('buisson', (x, Y(x, z) - .06, z), g.uniform(0, 360)) if k < 2 else ('congere', (x, Y(x, z), z), g.uniform(0, 360)) if k == 2 else ('rocher', (x, Y(x, z) - .1, z), g.uniform(0, 360))), **(dict(t=.8, neige=1, graine=i % 3, col='#4a5a58') if k < 2 else dict(l=2.6, h=.4, graine=i % 3) if k == 2 else dict(t=1.1, neige=1, graine=i % 5)))
def pente(x, z, r): return (math.degrees(math.atan2(Y(x, z - .3) - Y(x, z + .3), .6)), r, math.degrees(math.atan2(Y(x + .3, z) - Y(x - .3, z), .6)))
for L in (SENT[0], SENT[2], SENT[4], SENT[3], SENT[5]):
    for (a, b), (c, e) in zip(L[:-1], L[1:]):
        k = max(1, int(math.hypot(c - a, e - b) / 3.4))
        for i in range(k):
            t = (i + .5) / k; x, z = a + (c - a) * t + g.uniform(-.5, .5), b + (e - b) * t
            if fosse(x, z) > .1 or z > 28 or min(math.hypot(x - q[0], z - q[1]) for q in PADS) < 4: continue
            p = pente(x, z, 0); P('empreintes', (x, Y(x, z) + .015, z), (p[0], math.degrees(math.atan2(c - a, e - b)) + g.uniform(-8, 8), 0) if abs(p[0]) < 25 else 0, n=4)
# ── lumières ──
m.lampe((0, 0, 0), '#9db4ff', .72, 'nuit', 'soleil', r=.012, dir=(-.52, -.74, -.36)); m.lampe((0, 0, 0), '#fff0d6', 1.15, 'jour', 'soleil', r=.01, dir=(.56, -.52, -.5)); m.lampe((0, 0, 0), '#ff9a66', 1., 'aube', 'soleil', r=.02, dir=(-.86, -.2, -.24)); m.lampe((42, YG + 2.2, -49.6), '#c0283a', .9, 'nuit', r=.3)
# ── objets mobiles ──
for n, o in (('flammes', {}), ('branches', {}), ('couverture', {}), ('conserve', {}), ('bouteille', {}), ('sac_geant', {}), ('hachette', {}), ('pioche', {}), ('bonnet', {}), ('tertre', {}), ('porte_voix', {}), ('grenade', {}), ('lapin', {}), ('empreintes', {}), ('cerf', {})): P.cle(n, _nom=n, **o)
P.cle('mors', _nom='piege', ouvert=1); P.cle('mors', _nom='piege_ferme', ouvert=0); P.cle('empreintes', _nom='pas_nolan', n=4, col='#7f8ab8', t=.9)
# ── repères ──
R = lambda n, x, z, r=0., y=None, **k: m.repere(n, (x, Y(x, z) if y is None else y, z), r, **k)
R('depart', -4., 31., 180, 0); R('menu', 4, 27, 190); R('camp', -5, 31.6, 180, 0); R('lisiere', 0, 25, 180); R('lisiere2', 14, 26, 180); R('clairiere', -7, 17, 180); R('croix', 9, 8, 90); R('pont_s', 20, 6.6, 180); R('pont_n', 20, -10, 180); R('gare', 36, 16.8, 180); R('passerelle_s', 44, 5, 180); R('passerelle_n', 44, -10, 0); R('cabane', -30, 11.6, 180); R('lac', -21, -20.6, 230); R('lac2', -34, -20, 180, YL); R('lac3', -36, -31, 200, YL); R('ravin_o', 5, float(RAV(5)), 90); R('ravin', 28, float(RAV(28)), 90); R('ravin_e', 51, float(RAV(51)), 270); R('abri', 11, -19.6, 180); R('grotte', 42, -40, 0); R('grotte_in', 42, -47, 0); R('foret_o', -44, 9, 90); R('foret_e', 49, 24, 200); R('foret_n', -2, -34, 0); R('foret_ne', 28, -40, 200); R('col', 22, -26, 90); R('mur', 4, 4.6, 180); R('route_o', -44, 38, 90, 0); R('route_e', 44, 38.6, 270, 0)
if __name__ == '__main__' and 'plan' in sys.argv:
    from PIL import Image; from scipy import ndimage; k = 6; gx, gz = np.arange(X0, X1, 1 / k), np.arange(Z0, Z1, 1 / k); XX, ZZ = np.meshgrid(gx, gz); H = haut(XX, ZZ); a, b = np.gradient(H, 1 / k); ny = 1 / np.sqrt(1 + a * a + b * b); I = couleur(XX, ZZ, ny) * np.clip(.75 + .5 * (a * .6 - b * .6), .3, 1.15)[..., None]; I[ny < .62] = (150, 60, 60); L = lambda x, z, r, c: I.__setitem__((np.hypot(XX - x, ZZ - z) < r), c); [L(x, z, .5, (30, 90, 60)) for x, z in ARB]; [L(v['p'][0], v['p'][2], .6, (30, 40, 220)) for v in m.rep.values()]; [L(q['p'][0], q['p'][2], .8, (90, 80, 110)) for q in m.poses if q['o'].startswith(('rocher', 'muret', 'tronc'))]; Image.fromarray(np.clip(I, 0, 255).astype('u1')).save(sys.argv[-1]); print(len(ARB), 'sapins', len(m.poses), 'poses'); sys.exit()
m.cuire(apercu='apercu' in sys.argv)
