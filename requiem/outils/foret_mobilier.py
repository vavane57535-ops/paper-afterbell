"""Mobilier du monde coloré (chapitres 5 et 6) : partagé par foret.py et campagne.py. Arbres de papier plié, fleurs, lanternes, barrières."""
from mobilier import *
TRONC, FEU_CHAUD = '#6b4a44', '#ffc46a'
_g = np.random.default_rng
def roc_col(r, graine=0, n=14, col='#8a8494', mousse='#7fa06a', k=.0):
    """Rocher unique pour m.mail, mousse sur le dessus."""
    F = Forme(); F.boule((0, 0, 0), r, n, 'roche', col, bruit=.26, graine=graine); q = F.fini(); u = np.clip((q['n'][:, 1] - .5) * 3, 0, 1)[:, None] * k; c = np.array(coul(col), float) * (.78 + .34 * np.clip(q['n'][:, 1:2], 0, 1)); return q['v'], q['f'], c * (1 - u) + np.array(coul(mousse), float) * u
# ── arbres ──
def houppe(F, c, r, col, n=9, graine=0, souple=30, plis=1.):
    """Boule de feuillage en papier plié : facettes nettes, dessus clair."""
    g = _g(graine); m = max(3, n // 2); V, C = [], []; ca = np.array(coul(col), float)
    for i in range(m + 1):
        t = i / m * math.pi; k = n if 0 < i < m else 1
        for j in range(k): a = 6.283 * (j + .5 * (i % 2)) / n; q = 1 + plis * g.uniform(-.2, .14); V.append((math.sin(t) * math.cos(a) * q, math.cos(t) * q, math.sin(t) * math.sin(a) * q)); C.append(ca * np.clip(.72 + .42 * math.cos(t) + g.uniform(-.1, .1), .4, 1.35))
    ix = lambda i, j: 0 if i == 0 else 1 + (i - 1) * n + j % n if i < m else 1 + (m - 1) * n; T = []
    for i in range(m):
        for j in range(n):
            if i == 0: T.append((0, ix(1, j + 1), ix(1, j)))
            elif i == m - 1: T.append((ix(i, j), ix(i, j + 1), ix(m, 0)))
            else: d = i % 2; a, b, c_, e = ix(i, j), ix(i, j + 1), ix(i + 1, j), ix(i + 1, j + 1); T += [(a, b, c_), (b, e, c_)] if not d else [(a, e, c_), (a, b, e)]
    V = np.array(V) * np.broadcast_to(np.asarray(r, float), 3) + c; C = np.clip(np.array(C), 0, 255); T = np.array(T); n_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); inv = (n_ * (V[T].mean(1) - np.asarray(c, float))).sum(1) < 0; T[inv] = T[inv][:, ::-1]; F.mail(V, T, 'feuille', C, lisse=False, souple=souple); return F
@meuble('propre', portee=120.)
def feuillu(h=6., col='#5f9a5a', col2='', tronc=TRONC, graine=0, nb=6, large=1.):
    """Arbre rond de papier plié."""
    F = Forme(); g = _g(graine); F.solide((0, .9, 0), (.42, 1.8, .42)); b = [g.uniform(-.05, .05) * h for _ in range(2)]; P_ = [(0, -.25, 0), (b[0] * .3, h * .16, b[1] * .3), (b[0], h * .34, b[1]), (b[0] * .6, h * .56, b[1] * .6)]; F.tube(P_, [.052 * h, .036 * h, .03 * h, .014 * h], 7, 'ecorce', tronc); [F.tube([(math.cos(a) * .02 * h, .1 * h * .4, math.sin(a) * .02 * h), (math.cos(a) * .085 * h, -.02 * h, math.sin(a) * .085 * h)], [.026 * h, .008 * h], 5, 'ecorce', tronc) for a in g.uniform(0, 1) + np.arange(4) * 1.57]
    for i in range(nb):
        a = i * 2.4 + g.uniform(-.3, .3); q = 0 if i == 0 else h * .17 * large * g.uniform(.8, 1.15); y = h * (.84 if i == 0 else g.uniform(.58, .74)); c = (b[0] * .6 + math.cos(a) * q, y, b[1] * .6 + math.sin(a) * q); i and i < 5 and F.tube([P_[2], ((c[0] + P_[2][0]) / 2, y - h * .1, (c[2] + P_[2][2]) / 2), c], [.017 * h, .011 * h, .005 * h], 5, 'ecorce', tronc); r = h * (.2 if i == 0 else g.uniform(.13, .18)) * (.5 + .5 * large); houppe(F, c, (r, r * .8, r), nuance(col2 if col2 and i % 3 == 1 else col, g.uniform(.88, 1.14)), 8 if i else 9, graine * 7 + i, 26)
    return F
@meuble('propre', portee=120.)
def bouleau(h=7., col='#d9d8de', graine=0, feuilles=1, tronc='#eeecf0', encre='#1d1b24'):
    """Tronc de papier blanc rayé d'encre, rares feuillages."""
    F = Forme(); g = _g(graine + 90); F.solide((0, .9, 0), (.36, 1.8, .36)); d = g.uniform(-.06, .06, 2) * h; P_ = np.array([(d[0] * t * t, -.2 + (h * .92 + .2) * t, d[1] * t * t) for t in np.linspace(0, 1, 6)]); R_t = np.linspace(.028 * h, .009 * h, 6); F.tube(P_, R_t, 8, 'papier', tronc)
    for i in range(9):
        t = g.uniform(.06, .8); k = t * 5; j = int(k); c = P_[j] + (P_[j + 1] - P_[j]) * (k - j); r = np.interp(t, np.linspace(0, 1, 6), R_t) * 1.02; a = g.uniform(0, 6.28); s = g.uniform(.4, 1.); e = g.uniform(.02, .05) * (1.4 - t); an = np.linspace(a - s, a + s, 6); V = [(c[0] + math.cos(q) * r, c[1] + sg * e * math.cos((q - a) / s * 1.4), c[2] + math.sin(q) * r) for sg in (-1, 1) for q in an]; F.brut(V, [(math.cos(q), 0, math.sin(q)) for _ in (0, 1) for q in an], [(0, 0)] * 12, [t_ for q in range(5) for t_ in ((q, q + 6, q + 7), (q, q + 7, q + 1))], 'encre', encre)
    for i in range(6): t = .42 + .09 * i; k = t * 5; j = min(4, int(k)); c = P_[j] + (P_[j + 1] - P_[j]) * (k - j); a = i * 2.4 + g.uniform(-.4, .4); L = h * g.uniform(.12, .2) * (1.3 - t); e = c + (math.cos(a) * L, L * .75, math.sin(a) * L); F.tube([c, (c + e) / 2 + (0, -L * .06, 0), e], [.008 * h, .005 * h, .002 * h], 5, 'encre', encre, souple=[0, 14, 34]); feuilles and houppe(F, e, np.array((1, .55, 1)) * h * g.uniform(.06, .1), nuance(col, g.uniform(.6, 1.05)), 7, graine * 5 + i, 34)
    return F
@meuble('propre', portee=120.)
def sapin_plie(h=6., col='#3f6a5a', graine=0, tronc=TRONC, pointe=''):
    """Conifère en cônes pliés ; pointe : couleur du bout des plis."""
    F = Forme(); g = _g(graine + 11); F.cyl((0, -.2, 0), (0, h * .7, 0), .034 * h, .012 * h, 7, 'ecorce', tronc); F.solide((0, .9, 0), (.36, 1.8, .36)); n = 5; m = 8; ca = np.array(coul(col), float); cp = np.array(coul(pointe), float) if pointe else ca * 1.28
    for i in range(n):
        t = i / (n - 1); y = h * (.2 + .6 * t); R = h * .24 * (1 - t) ** .8 + .05 * h; hc = h * .24 * (1 - .2 * t); a0 = g.uniform(0, 6); q = [(math.cos(a0 + j * math.pi / m) * R * (1 if j % 2 == 0 else .74), y - (R * .3 if j % 2 == 0 else R * .06), math.sin(a0 + j * math.pi / m) * R * (1 if j % 2 == 0 else .74)) for j in range(2 * m)]; k = 2 * m; V = [(0, y + hc, 0)] + q + [(x * .3, y + R * .06, z * .3) for x, _, z in q]; T = [(0, 1 + (j + 1) % k, 1 + j) for j in range(k)] + [u for j in range(k) for u in ((1 + j, 1 + (j + 1) % k, 1 + k + (j + 1) % k), (1 + j, 1 + k + (j + 1) % k, 1 + k + j))]; F.mail(V, T, 'feuille', np.clip(np.array([ca * 1.1] + [cp * g.uniform(.9, 1.1) if j % 2 == 0 else ca * .72 for j in range(k)] + [ca * .42] * k), 0, 255), lisse=False, souple=int(6 + 28 * t))
    return F
@meuble(None, portee=150.)
def cime(h=7., col='#33524e', graine=0):
    """Arbre lointain très léger."""
    F = Forme(); g = _g(graine); F.cyl((0, -1, 0), (0, h * .5, 0), .03 * h, .02 * h, 5, 'ecorce', nuance(col, .55)); [houppe(F, (g.uniform(-.1, .1) * h, h * y, g.uniform(-.1, .1) * h), np.array((1, .9, 1)) * h * r, nuance(col, g.uniform(.85, 1.15)), 6, graine + i, 10) for i, (y, r) in enumerate(((.5, .25), (.74, .2)))]; return F
@meuble('propre', portee=120.)
def geant(h=11., col='#e0913e', col2='#d9604a', tronc='#7a5548', graine=3, large=1.35):
    """Vieil arbre isolé, tronc creusé de racines."""
    F = Forme(); g = _g(graine); F.tube([(0, -.3, 0), (.1, h * .12, .05), (-.12, h * .28, .1), (.1, h * .46, 0)], [.085 * h, .06 * h, .052 * h, .03 * h], 11, 'ecorce', tronc); [F.tube([(math.cos(a) * .3, h * .07, math.sin(a) * .3), (math.cos(a) * h * .1, .16, math.sin(a) * h * .1), (math.cos(a + .2) * h * .18, -.1, math.sin(a + .2) * h * .18)], [.035 * h, .024 * h, .008 * h], 7, 'ecorce', tronc) for a in np.arange(7) * .9 + .3]
    for i in range(9): a = i * 2.4; q = 0 if i == 0 else h * .24 * large * (.6 + .4 * (i % 3) / 2); y = h * (.86 if i == 0 else g.uniform(.56, .76)); c = np.array((math.cos(a) * q, y, math.sin(a) * q)); i and F.tube([(-.05, h * .32, .05), (c[0] * .5, y * .72, c[2] * .5), c], [.026 * h, .017 * h, .006 * h], 6, 'ecorce', tronc); r = h * (.2 if i == 0 else g.uniform(.13, .18)); houppe(F, c, (r, r * .72, r), nuance(col2 if i % 3 == 1 else col, g.uniform(.86, 1.16)), 9, i + graine, 22)
    F.solide((0, 1.2, 0), (h * .15, 2.8, h * .15)); return F
@meuble('propre', portee=110.)
def arbre_sec(h=5.8, col='#4d4250', graine=0):
    """Arbre nu, branches d'encre."""
    F = Forme(); g = _g(graine + 5); F.solide((0, .9, 0), (.36, 1.8, .36)); P_ = [np.array([0, -.2, 0.])]; d = np.array([0, 1., 0])
    for _ in range(5): d = d + g.normal(0, .15, 3); d /= np.linalg.norm(d); P_.append(P_[-1] + d * h * .15)
    F.tube(P_, np.linspace(.038 * h, .014 * h, 6), 7, 'ecorce', col)
    for i in (2, 3, 3, 4, 4, 5, 5, 5):
        d = np.array([g.normal(0, 1), g.uniform(.3, 1.), g.normal(0, 1)]); d /= np.linalg.norm(d); L = h * g.uniform(.22, .38); a = P_[i]; b = a + d * L * .5; c = b + (d + g.normal(0, .35, 3) + [0, .2, 0]) * L * .5; F.tube([a, b, c], [.016 * h, .009 * h, .002 * h], 5, 'ecorce', col, bouts=False, souple=[0, 12, 30])
        for _ in range(2): e = d + g.normal(0, .8, 3); e /= np.linalg.norm(e); F.tube([b, b + e * L * .45], [.007 * h, .0015 * h], 4, 'ecorce', col, bouts=False, souple=[12, 34])
    return F
@meuble('propre', portee=110.)
def grillage(l=3., h=2.3, col='#3a3944'): F = Forme(); [F.boite((x, h / 2, 0), (.03, h, .03), 'metal_peint', col, .0) for x in np.linspace(-l / 2 + .15, l / 2 - .15, int(l / .3))]; [F.boite((0, y, 0), (l, .05, .04), 'metal_peint', col, .0) for y in (.2, h - .25)]; F.boite((l / 2, h / 2 + .08, 0), (.08, h + .16, .08), 'metal_peint', col, .01); F.solide((0, h / 2, 0), (l, h, .12)); return F
@meuble(None, False, portee=260.)
def nuage(t=5., graine=0, col='#ffffff'):
    """Nuage de papier pendu à ses fils."""
    F = Forme(); g = _g(graine); [houppe(F, ((i - 1.6) * t * .36, abs(math.sin(i * 1.3 + graine)) * t * .12, g.uniform(-.1, .1) * t), np.array((1., .62, .7)) * t * g.uniform(.24, .36), nuance(col, g.uniform(.93, 1.05)), 8, graine * 9 + i, 4, .6) for i in range(4)]; [F.boite((x * t, t * 2.2, 0), (.05, t * 4, .05), 'uni', '#e8e4f0', .0) for x in (-.4, .35)]; return F
# ── sol de la forêt ──
@meuble('propre', portee=90.)
def tronc_couche(l=4.4, ray=.38, graine=0, col=TRONC, mousse='#7fa85a'):
    F = Forme(); g = _g(graine); F.tube([(-l / 2 + l * t, ray * .86 + .05 * math.sin(t * 5), .06 * math.sin(t * 4)) for t in np.linspace(0, 1, 6)], np.linspace(ray, ray * .74, 6), 10, 'ecorce', col); [F.cyl((s * (l / 2 - .01), ray * .86 + (.05 * math.sin(5) if s > 0 else 0), 0 if s < 0 else .06 * math.sin(4)), (s * (l / 2 + .012), ray * .86 + (.05 * math.sin(5) if s > 0 else 0), 0 if s < 0 else .06 * math.sin(4)), ray * (.8 if s < 0 else .6), n=10, mat='bois', col='#c9a88a') for s in (-1, 1)]; [F.tube([(x, ray, z * .5), (x + .2, ray + .45, z), (x + .1, ray + .8, z * 1.3)], [.06, .04, .012], 6, 'ecorce', col) for x, z in ((-l * .1, .3), (l * .24, -.32))]; mousse and [F.boule((-l * .3 + l * .3 * i, ray * 1.62, g.uniform(-.1, .1)), (l * .13, .1, ray * .6), 9, 'herbe', nuance(mousse, g.uniform(.85, 1.15)), bruit=.2, graine=graine + i) for i in range(3)]; F.solide((0, ray, 0), (l, ray * 2.1, ray * 1.8)); return F
@meuble(None, True, True, portee=60.)
def fougere(t=.8, col='#5f9a5a', n=8, graine=0):
    F = Forme(); g = _g(graine)
    for i in range(n):
        a = i * 6.283 / n + g.uniform(-.25, .25); L = t * g.uniform(.75, 1.1); u = np.array((math.cos(a), 0, math.sin(a))); s = np.array((-math.sin(a), 0, math.cos(a))); P_ = [u * L * k + np.array((0, L * (1.05 * k - .95 * k * k), 0)) for k in (0, .35, .7, 1.)]; W = (.02, .17 * t, .13 * t, 0.); V = [p + s * w * sg + (0, -.25 * w, 0) if sg else p for p, w in zip(P_, W) for sg in (-1, 0, 1)]; T = [q for k in range(3) for j in (0, 1) for q in ((k * 3 + j, k * 3 + j + 1, k * 3 + j + 4), (k * 3 + j, k * 3 + j + 4, k * 3 + j + 3))]; T = [q[::-1] for q in T]; c = np.array(coul(col), float) * g.uniform(.8, 1.2); F.mail(V, T, 'feuille', np.array([c * (.62 + .2 * k) * (1.15 if sg == 0 else 1) for k in range(4) for sg in (-1, 0, 1)]), lisse=False, souple=np.repeat(0, 1)[0] + 24)
    return F
@meuble(None, False, True, portee=55.)
def pre(t=1.6, cols='#ff8fb4,#ffd45a,#b48cff,#ffffff', n=11, herbes=9, vert='#7fc25e', graine=0, h=.46):
    """Touffe de fleurs et d'herbes (rayon t)."""
    F = Forme(); g = _g(graine); C = cols.split(','); V, N, U, Co, T, S = [], [], [], [], [], []
    def aj(v, c, so, f): k = len(V); V.extend(v); N.extend([(0, 1, 0)] * len(v)); U.extend([(p[0], p[2]) for p in v]); Co.extend([np.clip(np.array(coul(c), float) * q, 0, 255) for q in (np.linspace(.6, 1.2, len(v)) if so[-1] and len(v) == 3 else [1.] * len(v))]); S.extend(so); T.extend([tuple(k + i for i in q) for q in f])
    for i in range(herbes): a, r = g.uniform(0, 6.28), t * math.sqrt(g.random()); x, z = math.cos(a) * r, math.sin(a) * r; b = g.uniform(0, 6.28); L = h * g.uniform(.5, 1.1); w = np.array((math.cos(b), 0, math.sin(b))) * .075; p = np.array((x, -.02, z)); aj([p - w, p + w, p + (g.uniform(-.14, .14), L, g.uniform(-.14, .14))], nuance(vert, g.uniform(.8, 1.2)), [0, 0, 40], [(0, 2, 1)])
    for i in range(n):
        a, r = g.uniform(0, 6.28), t * math.sqrt(g.random()); x, z = math.cos(a) * r, math.sin(a) * r; L = h * g.uniform(.55, 1.05); c = C[g.integers(len(C))]; p = np.array((x, 0, z)); q = p + (g.uniform(-.06, .06), L, g.uniform(-.06, .06)); aj([p - (.035, .02, 0), p + (.035, -.02, 0), q], nuance(vert, .8), [0, 0, 30], [(0, 2, 1)]); k = 5; R = g.uniform(.13, .21); d = g.uniform(-.3, .3, 2); aj([q + (0, .012, 0)] + [q + (math.cos(j * 6.283 / 10) * R * (1 if j % 2 == 0 else .45), .045 + math.cos(j * 6.283 / 10) * R * d[0] + math.sin(j * 6.283 / 10) * R * d[1], math.sin(j * 6.283 / 10) * R * (1 if j % 2 == 0 else .45)) for j in range(10)], c, [30] * 11, [(0, 1 + (j + 1) % 10, 1 + j) for j in range(10)]); aj([q + (.05, .05, 0), q + (-.03, .05, .045), q + (-.03, .05, -.045)], '#ffcf4a' if c.lower() != '#ffd45a' else '#d9702a', [30] * 3, [(0, 2, 1)])
    F.brut(V, N, U, T, 'feuille', np.array(Co), .07, S); return F
@meuble(None, portee=60.)
def champignons(col='#e0503e', n=5, graine=0, lueur=0., t=1.):
    F = Forme(); g = _g(graine)
    for i in range(n): a, r = i * 2.4, .1 + .1 * i * t; x, z = math.cos(a) * r, math.sin(a) * r; h = g.uniform(.12, .3) * t; R = h * g.uniform(.42, .6); F.cyl((x, -.02, z), (x + .01, h, z), R * .3, R * .2, 6, 'papier', '#f0e6d8'); F.tour((x + .01, h - .02, z), [(R, 0), (R * .86, R * .4), (R * .45, R * .72), (0, R * .8)], 9, 'papier' if not lueur else 'uni', nuance(col, g.uniform(.85, 1.15)), lueur); i % 2 or [F.boule((x + math.cos(b) * R * .6, h + R * .5, z + math.sin(b) * R * .6), R * .13, 5, 'uni', '#fff4e6', lueur) for b in (0, 2.1, 4.2)]
    return F
@meuble('propre', portee=100.)
def fourre(l=2.6, h=1.7, col='#3f6a4a', graine=0):
    """Buisson haut : barrière végétale."""
    F = Forme(); g = _g(graine); [houppe(F, (-l / 2 + l * (i + .5) / 4, h * g.uniform(.34, .5), g.uniform(-.2, .2)), (l * .19, h * g.uniform(.42, .56), l * .19), nuance(col, g.uniform(.8, 1.2)), 7, graine * 3 + i, 14) for i in range(4)]; F.solide((0, h * .45, 0), (l * .92, h * .9, l * .28)); return F
@meuble(None, portee=70.)
def touffe(t=.7, col='#4f7a4a', graine=0): F = Forme(); g = _g(graine); [houppe(F, (math.cos(i * 2.1) * t * .35 * (i > 0), t * g.uniform(.3, .42), math.sin(i * 2.1) * t * .35 * (i > 0)), t * g.uniform(.34, .46), nuance(col, g.uniform(.8, 1.2)), 6, graine + i, 16) for i in range(4)]; return F
@meuble('propre', portee=90.)
def racine(l=3., h=1.1, ray=.16, graine=0, col='#4f3a3c'): F = Forme(); g = _g(graine); P_ = [(-l / 2 + l * t, h * math.sin(t * math.pi) ** .8 - .15, g.uniform(-.18, .18) * l * .3) for t in np.linspace(0, 1, 8)]; F.tube(P_, ray * (.6 + .6 * np.sin(np.linspace(.3, 2.9, 8))), 8, 'ecorce', col); F.tube([P_[2], np.array(P_[2]) + (.3, .1, .5), np.array(P_[2]) + (.5, -.5, .9)], [ray * .6, ray * .4, ray * .15], 6, 'ecorce', col); [F.solide((x * l * .36, h * .3, 0), (l * .3, h * .9, ray * 2.4)) for x in (-1, 1)]; h < .8 and F.solide((0, h * .5, 0), (l * .6, h * .8, ray * 2)); return F
@meuble('propre', portee=100.)
def panneaux(n=3, graine=0, col='#a5805e'):
    """Poteau aux flèches contradictoires."""
    F = Forme(); g = _g(graine); F.boite((0, 1.15, 0), (.12, 2.6, .12), 'bois', nuance(col, .7), .02, (0, 0, 2), bois=1)
    for i in range(n):
        y = 2.15 - i * .42; a = (12, 168, 60, 210, 300)[(i + graine) % 5]
        with F.la((0, y, 0), (0, a, g.uniform(-6, 6))): F.prisme([(.1, -.14), (.86, -.14), (1.06, 0), (.86, .14), (.1, .14)], .04, 'bois', nuance(col, g.uniform(.9, 1.15)), 'z'); [F.boite((.2 + .13 * k, .01 * ((k * 7) % 3 - 1), .046), (.09, .02 + .03 * ((k * 5) % 3), .006), 'encre', '#231b26', .001) for k in range(5)]
    F.solide((0, 1.1, 0), (.18, 2.3, .18)); return F
# ── le goûter ──
@meuble('propre', portee=110.)
def table_gouter(l=2.6):
    """Table de pique-nique dressée, bancs attachés."""
    F = Forme(); b = '#a87a56'; [F.boite((0, .76, (i - 2) * .19), (l, .05, .18), 'bois', nuance(b, .92 + .05 * (i % 3)), .01, bois=0) for i in range(5)]; [[F.boite((0, .46, s * .82 + z), (l, .05, .15), 'bois', nuance(b, .95), .01, bois=0) for z in (-.08, .08)] for s in (-1, 1)]
    for x in (-l * .34, l * .34): [F.boite((x, .38, s * .42), (.09, .9, .09), 'bois', nuance(b, .7), .01, (s * 30, 0, 0), bois=1) for s in (-1, 1)]; F.boite((x, .42, 0), (.08, .08, 1.8), 'bois', nuance(b, .7), .01, bois=2)
    n = 9; [F.boite((-l * .36 + l * .72 * (i + .5) / n, .792, -.36 + .72 * (j + .5) / 5), (l * .72 / n, .008, .72 / 5), 'tissu', '#f7eedd' if (i + j) % 2 else '#e0646a', .001) for i in range(n) for j in range(5)]; [F.boite((0, .7, s * .372), (l * .72, .19, .008), 'tissu', '#e0646a', .002) for s in (-1, 1)]
    F.tour((-.1, .8, .02), [(.2, 0), (.21, .015), (.03, .03), (.03, .1), (.23, .115), (.235, .13), (0, .13)], 18, 'faience', '#f4eef6'); F.tour((-.1, .93, .02), [(0, 0), (.17, 0), (.18, .03), (.175, .14), (0, .145)], 18, 'uni', '#f7d9a8'); F.tour((-.1, 1.02, .02), [(.182, 0), (.186, .05), (.12, .065), (0, .066)], 18, 'uni', '#e8607a'); [F.boule((-.1 + math.cos(a) * .12, 1.1, .02 + math.sin(a) * .12), .026, 7, 'uni', '#d02a3e') for a in np.arange(0, 6.2, 1.05)]
    for x, z, a in ((-.86, .24, 0), (-.86, -.24, 1), (.5, .24, 2), (.5, -.24, 3), (.92, .02, 4)): F.tour((x, .797, z), [(.11, 0), (.125, .012), (.09, .01), (0, .008)], 14, 'faience', ('#bfe0f0', '#f7d0dc', '#e6f0c0', '#e0d0f7', '#fbe6b4')[a]); mug(F, (x + .19, .797, z * .9 + .03), ('#8fc4e0', '#f0a0b8', '#a8cc80', '#b8a0e6', '#f0c060')[a]); a % 2 or F.boite((x, .83, z), (.09, .05, .07), 'uni', '#f2c890', .012, 20 * a)
    F.tour((.24, .797, -.05), [(.075, 0), (.12, .05), (.125, .11), (.07, .17), (.04, .18), (0, .21)], 14, 'faience', '#6fb0c8'); F.boule((.24, 1.02, -.05), .02, 7, 'faience', '#ffd45a'); F.tube([(.35, .86, -.05), (.43, .9, -.05), (.46, .98, -.05)], [.022, .016, .012], 7, 'faience', '#6fb0c8'); F.tube([(.13, .93, -.05), (.05, .92, -.05), (.06, .85, -.05), (.13, .84, -.05)], .011, 6, 'faience', '#6fb0c8')
    F.solide((0, .55, 0), (l, .5, .95)); F.solide((0, .3, 0), (l, .5, 1.95)); return F
@meuble(None, False, portee=70.)
def lampions(l=6., n=7, cols='#ffb45a,#ff7f7a,#ffe08a', fleche=.8):
    """Fil de lampions de papier entre deux points distants de l, le long de X."""
    F = Forme(); C = cols.split(','); f = lambda t: (-l / 2 + l * t, -4 * fleche * t * (1 - t), 0); F.tube([f(t) for t in np.linspace(0, 1, 15)], .008, 5, 'tissu', '#3a2f3a')
    for i in range(n): x, y, _ = f((i + .7) / (n + .4)); F.tour((x, y - .36, 0), [(.05, 0), (.13, .06), (.155, .15), (.13, .24), (.05, .3)], 10, 'uni', C[i % len(C)], .95, dur=80); F.cyl((x, y - .06, 0), (x, y, 0), .008, n=4, mat='tissu', col='#3a2f3a')
    return F
# ── lumière ──
def cage(F, c, allume, h=.34):
    """Lanterne de métal ; c : centre du dessous."""
    x, y, z = c; m = '#3a3240'; F.boite((x, y + .02, z), (.24, .04, .24), 'metal_peint', m, .01); F.boite((x, y + .04 + h / 2, z), (.17, h - .02, .17), 'uni', '#ffd48a' if allume else '#4a4658', .015, lueur=1. if allume else 0); [F.boite((x + a * .1, y + .04 + h / 2, z + b * .1), (.022, h, .022), 'metal_peint', m, .004) for a in (-1, 1) for b in (-1, 1)]; F.tour((x, y + h + .04, z), [(.17, 0), (.15, .03), (.05, .12), (.02, .14)], 8, 'metal_peint', m); F.tube([(x - .05, y + h + .16, z), (x, y + h + .23, z), (x + .05, y + h + .16, z)], .01, 5, 'metal', m)
@meuble('propre', portee=130.)
def lanterne(allume=1, h=2.1, col='#8a6248'):
    """Poteau de bois et sa lanterne suspendue, côté +Z."""
    F = Forme(); F.boite((0, h / 2, 0), (.13, h + .3, .13), 'bois', col, .02, bois=1); F.boite((0, h + .02, .26), (.08, .08, .62), 'bois', nuance(col, .85), .015, bois=2); F.tube([(0, h - .34, .06), (0, h - .02, .34)], .025, 5, 'bois', nuance(col, .8)); F.boule((0, .02, 0), (.2, .12, .2), 8, 'roche', '#7f7a8c', bruit=.25); cage(F, (0, h - .62, .46), allume); F.solide((0, 1., 0), (.2, 2., .2)); return F
@meuble(None, portee=60.)
def lanterne_main(allume=1): F = Forme(); cage(F, (0, 0, 0), allume, .28); return F
@meuble('propre', portee=100.)
def barriere(l=3., col='#a5805e', graine=0):
    """Barrière de ferme : deux poteaux, trois lisses."""
    F = Forme(); g = _g(graine); [F.boite((x, .62, 0), (.13, 1.36, .13), 'bois', nuance(col, .85), .02, (0, 0, a), bois=1) for x, a in ((-l / 2, 1.5), (l / 2, -1))]; [F.boite((0, y, .07), (l + .12, .13, .045), 'bois', nuance(col, g.uniform(.92, 1.12)), .012, (0, 0, g.uniform(-1.2, 1.2)), bois=0) for y in (.36, .72, 1.08)]; F.solide((0, .7, 0), (l + .1, 1.5, .18)); return F
@meuble(None, portee=60.)
def pave(t=.5, graine=0, col='#b3a596'): F = Forme(); g = _g(graine); F.prisme([(math.cos(a) * t * .5 * g.uniform(.8, 1.1), math.sin(a) * t * .42 * g.uniform(.8, 1.1)) for a in np.linspace(0, 6.283, 8)[:-1]], .07, 'pierre', nuance(col, g.uniform(.85, 1.12)), 'y'); return F
# ── objets du jeu ──
@meuble(None, False, portee=90.)
def portail(t=1.9):
    """Déchirure lumineuse, debout, teintée par le jeu ; origine au bas."""
    F = Forme(); n = 26; c = (0, t * .78, 0)
    for k, (r0, r1, z, a0) in enumerate(((0, .42, 0, 0), (.42, .74, .02, .3), (.74, 1., -.02, .7))):
        an = np.linspace(0, 6.283, n + 1); V, C = [], []
        for r in (r0, r1): V += [(math.cos(a + a0 + r * 1.6) * r * t * .56 * (1 + .1 * math.sin(a * 5 + k)), c[1] + math.sin(a + a0 + r * 1.6) * r * t * .78 * (1 + .1 * math.sin(a * 5 + k)), z) for a in an]; C += [np.array((255, 255, 255.)) * (1. if (r < .1 or r > .9) else .72 if j % 2 else .5) for j in range(n + 1)]
        T = [u for j in range(n) for u in ((j, j + 1, n + 2 + j), (j, n + 2 + j, n + 1 + j))]; T += [q[::-1] for q in T]; F.brut(V, [(0, 0, 1)] * len(V), [(0, 0)] * len(V), T, 'uni', np.array(C), .95, 6)
    [F.mail([(x, y, .03), (x + .07 * s, y + .16, .05), (x - .05, y + .1, .0)], [(0, 1, 2), (0, 2, 1)], 'papier', '#ffffff', lisse=False, lueur=.8) for i in range(12) for s in (1,) for a in (i * .5236,) for x, y in ((math.cos(a) * t * .66, c[1] + math.sin(a) * t * .9),)]; return F
@meuble(None, portee=60.)
def petards(): F = Forme(); [F.cyl((x, .06, z), (x, .3, z), .035, n=9, mat='papier', col=c) for x, z, c in ((-.05, 0, '#e0503e'), (.04, .04, '#d93a4a'), (.03, -.05, '#e8703a'))]; F.cyl((0, .14, 0), (0, .2, 0), .1, n=12, mat='tissu', col='#f0d9a0'); F.tube([(.0, .3, 0), (.03, .4, .02), (.1, .44, 0)], .008, 4, 'tissu', '#3a2f3a'); F.boule((.1, .44, 0), .02, 6, 'uni', '#ffd45a', 1.); return F
@meuble(None, portee=60.)
def caillou(t=.16, col='#9a94a8', graine=0): F = Forme(); F.boule((0, 0, 0), (t, t * .8, t * .9), 8, 'roche', col, bruit=.22, graine=graine); return F
@meuble(None, portee=40.)
def cliche(): F = Forme(); F.boite((0, .006, 0), (.24, .01, .2), 'papier', '#f7f2ea', .002); F.quad((-.1, .013, .07), (.1, .013, .07), (.1, .013, -.08), (-.1, .013, -.08), AFFICHE, '#ffffff', __import__('decor')._uv_affiche('photo')); return F
@meuble(None, portee=60.)
def crochet(): F = Forme(); F.cyl((0, 0, -.12), (0, 0, .06), .028, n=8, mat='metal', col='#c9ccd6'); [F.tube([(0, 0, .05), (math.cos(a) * .1, math.sin(a) * .1, .1), (math.cos(a) * .13, math.sin(a) * .13, .0)], [.018, .014, .005], 6, 'metal', '#c9ccd6') for a in (0, 2.1, 4.2)]; return F
@meuble(None, portee=60.)
def pieu(h=1.1): F = Forme(); F.cyl((0, -.3, 0), (0, h, 0), .07, .06, 8, 'bois', '#8a6248'); F.cyl((0, h * .72, 0), (0, h * .8, 0), .085, n=8, mat='metal', col='#8a859c'); return F
if __name__ == '__main__':
    for n in ('feuillu', 'bouleau', 'sapin_plie', 'cime', 'geant', 'pre', 'fougere', 'fourre', 'table_gouter', 'lanterne', 'barriere', 'portail', 'panneaux', 'champignons', 'tronc_couche', 'racine', 'touffe', 'lampions', 'petards', 'caillou', 'cliche', 'crochet', 'pieu', 'pave', 'lanterne_main'): f = F_[n][0]().fini(); print(n, len(f['f']), 'triangles', np.isfinite(f['v']).all(), np.isfinite(f['n']).all())
