"""Yiero : papier découpé, noir, bord crème. Cheveux en éclats, visage en pointe à six yeux rouges, dents rouges, col et cravate, manteau en lambeaux, main géante.
Les contours sont relevés sur le dessin (repère image : largeur 1122, pieds vers 1560) puis posés en relief sur les volumes.
Fabrique : python tapes/outils/perso/yiero.py [dossier]   -> yiero.glb et yiero_main.glb (la main seule, qui s'abat)"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'))
import trait
from trait import *
from trait import _cub, poids as _poids, TriangleMesh as _TM
from sculpt import Squelette, cap
from scipy.spatial import ConvexHull
NOIR, CHARBON, CH2, GRIS, CREME, CREME2, ROUGE, SOMBRE, FENTE, ANTHRA, CRAV, PAPG = '#1c1819', '#352e2e', '#2a2525', '#514746', '#e8d8c7', '#c9b8a8', '#d0262a', '#4a1113', '#120c0d', '#403938', '#6b605c', '#6f6461'
X = lambda px: (px - 650) * .001
Y = lambda py: (1560 - py) * .001
class Att(list):  # poids calculés par une fonction
    fn = None
def att(fn): a = Att(); a.fn = fn; return a
trait.poids = lambda s, v, f, noms, dur=.035, lisse=6: noms.fn(s, v) if isinstance(noms, Att) else _poids(s, v, f, noms, dur, lisse)
# ───────────── papier : une feuille par teinte
def feuille(col):
    def f(c):
        c.fond(col); r = np.random.default_rng(int(col[1:], 16) % 9973); cl = col in (CREME, CREME2)
        for _ in range(900): a, t = r.uniform(0, 1, 2); l = r.uniform(.004, .014); g = r.uniform(0, 6.28); c.ligne([(a, t), (a + l * math.cos(g), t + l * math.sin(g))], r.uniform(.5, 1.3), nuance(col, r.uniform(.86, .95) if cl else r.uniform(.82, 1.3)))
        for _ in range(9 if cl else 5): a, t = r.uniform(0, 1, 2); g = r.uniform(0, 6.28); l = r.uniform(.12, .4); c.trait([(a, t), (a + l * .5 * math.cos(g), t + l * .5 * math.sin(g)), (a + l * math.cos(g + .3), t + l * math.sin(g + .3))], 1.6, nuance(col, .72 if cl else 1.35), a=.7)
    return f
def habille(m, col, lueur=None):
    """Planche m dans la feuille de cette teinte : coordonnées à plat, à l'échelle, décalées."""
    v = m.v; e = np.ptp(v, axis=0); i, j = np.argsort(-e)[:2]; h = abs(hash((m.nom, len(v)))) % 997 / 997 if False else (len(v) * 37 % 97) / 97; q = np.stack([v[:, i] - v[:, i].min(), v[:, j] - v[:, j].min()], 1); k = min(1 / .5, .96 / max(e[i], 1e-6)); u = q * k; s = u.max(0); u = u + (1 - s) * [h, 1 - h]
    m.uv, m.taille, m.peint, m.feuille, m.a, m.dens = u, (.5, .5), feuille(col), 'p' + col, (0, 1), .4
    if lueur is not None: m.lueur = lueur
    return m
def coque(m, e=.0075, col=CREME, att_=None):
    """Le trait crème : le volume gonflé et retourné, seul son bord dépasse. Il ne dépend donc d'aucun moteur."""
    n = norm_l(m.v, m.f); r = Morceau(m.nom + '_bord', m.v + n * e, m.f[:, ::-1], np.tile(nz(V3(0, .35, .94)), (len(m.v), 1)), None, None, col, att_ or m.att, 0, dur=m.dur, lueur=.12); r.uv = None; r.bord = True; return r
def plat(v, f):
    """Facettes franches : chaque triangle a ses sommets."""
    v = np.asarray(v, float); f = np.asarray(f, int); w = v[f].reshape(-1, 3); g = np.arange(len(w)).reshape(-1, 3); n = nz(np.cross(w[1::3] - w[0::3], w[2::3] - w[0::3])); return w, g, np.repeat(n, 3, 0)
def facettes(nom, P, col, at, **k):
    P = np.asarray(P, float); h = ConvexHull(P); f = []; c = P[h.vertices].mean(0)
    for t in h.simplices: a, b, d = P[t]; f.append(t if np.cross(b - a, d - a) @ (a - c) > 0 else t[::-1])
    v, f, n = plat(P, f); return habille(Morceau(nom, v, f, n, None, None, col, at, 0, **k), col)
def decoupe(nom, poly, surf, ep, col, at, maille=.035, dos=False, lueur=None, bascule=0., **k):
    """Feuille découpée (contour en mètres, vue de face) posée sur la surface z = surf(x, y)."""
    p = np.asarray(poly, float); a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p[::-1] if a < 0 else p; q = []
    for i in range(len(p)): b = p[(i + 1) % len(p)]; n = max(1, int(np.ceil(np.linalg.norm(b - p[i]) / maille))); q += [p[i] + (b - p[i]) * j / n for j in range(n)]
    v = [tuple(x) for x in q]; T = [t for t in oreilles(np.array(q))]; nb = len(v); mil = {}
    for _ in range(6):
        long_ = lambda i, j: np.hypot(v[i][0] - v[j][0], v[i][1] - v[j][1]) > maille * 1.5
        def m(i, j):
            e = (min(i, j), max(i, j))
            if e not in mil: mil[e] = len(v); v.append(((v[i][0] + v[j][0]) / 2, (v[i][1] + v[j][1]) / 2))
            return mil[e]
        N = []
        for t in T:
            c = [long_(t[i], t[(i + 1) % 3]) for i in range(3)]; s = sum(c)
            if not s: N.append(t); continue
            if s == 3: x, y, z = (m(t[i], t[(i + 1) % 3]) for i in range(3)); N += [(t[0], x, z), (x, t[1], y), (z, y, t[2]), (x, y, z)]; continue
            i = c.index(True) if s == 1 else (c.index(False) + 1) % 3; A, B, C = t[i], t[(i + 1) % 3], t[(i + 2) % 3]
            if s == 1: x = m(A, B); N += [(A, x, C), (x, B, C)]
            else: x, y = m(A, B), m(B, C); N += [(x, B, y), (A, x, y), (A, y, C)]
        if len(N) == len(T): break
        T = N
    # le bord d'origine garde ses points : recoller les demi-arêtes créées dessus
    from collections import Counter
    E = Counter((min(a, b), max(a, b)) for t in T for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))); bord = [(a, b) for t in T for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if E[(min(a, b), max(a, b))] == 1]
    xy = np.array(v); z = np.asarray(surf(xy[:, 0], xy[:, 1]), float); s = -1 if dos else 1; F_ = np.c_[xy, z + s * ep]; D = np.c_[xy, z - s * .004]; n = len(v); T = np.array(T); W = [F_, D]; f = [T if not dos else T[:, ::-1]] ; no = [None]
    v1, f1, _ = F_, f[0], 0; n1 = norm_l(v1, f1, False)
    if n1[:, 2].mean() * s < 0: f1 = f1[:, ::-1]; n1 = -n1
    v2 = []; f2 = []
    for a, b in bord: i = len(v2); v2 += [F_[a], F_[b], D[b], D[a]]; f2 += [(i, i + 2, i + 1), (i, i + 3, i + 2)]
    v2, f2 = np.array(v2), np.array(f2); c = np.array([p.mean(0)[0], p.mean(0)[1]]); fn = np.cross(v2[f2[:, 1]] - v2[f2[:, 0]], v2[f2[:, 2]] - v2[f2[:, 0]])
    f2 = f2 if s > 0 else f2[:, ::-1]; n2 = norm_l(v2, f2, False); V = np.vstack([v1, v2]); G = np.vstack([f1, f2 + n]); Nn = np.vstack([n1, n2]); return habille(Morceau(nom, V, G, Nn, None, None, col, at, 0, **k), col, lueur)
def lancer(M, signe=1, repli=0.):
    """Surface z(x, y) des volumes déjà faits, vue de face (signe 1) ou de dos."""
    t = np.concatenate([m.v[m.f] for m in M]).astype('f4'); sc = rs.EmbreeScene(); _TM(sc, t); pts = t.reshape(-1, 3)
    def f(x, y):
        x, y = np.atleast_1d(x), np.atleast_1d(y); o = np.stack([x, y, np.full(len(x), 3. * signe)], 1).astype('f4'); d = np.tile(np.array([[0, 0, -signe]], 'f4'), (len(x), 1)); r = sc.run(o, d, np.full(len(x), 6., 'f4'), query='DISTANCE'); z = 3 * signe - signe * r; ok = r < 5.9
        if not ok.all():
            if ok.any(): j = cKDTree(np.c_[x, y][ok]).query(np.c_[x, y][~ok])[1]; z[~ok] = z[ok][j] - signe * .004
            else: z[:] = repli
        return z
    return f
def amande(cx, cy, l, h, rot=0., n=7, plein=1.):
    u = np.linspace(-1, 1, n); up = [(x * l, h * (1 - abs(x) ** 1.75) ** plein) for x in u]; bas = [(x * l, -h * (1 - abs(x) ** 1.75) ** plein) for x in u[::-1][1:-1]]; c, s = math.cos(rot), math.sin(rot); return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in up + bas]
def oeil(nom, cx, cy, l, h, rot, surf, at, ep=.006, dos=False, lu=.55, cils=False):
    """Amande rouge, fente noire. Les mêmes partout sur le dessin."""
    r = [decoupe(nom, amande(cx, cy, l, h, rot), surf, ep, ROUGE, at, .03, dos, lu), decoupe(nom + '_f', amande(cx, cy, l * .10 + .0006, h * .86, rot, 5), surf, ep + .003, FENTE, at, .05, dos)]
    if cils: r += [decoupe(nom + '_c%d' % i, [(cx + l * a * math.cos(rot) - 0, cy + h * b), (cx + l * (a + .13), cy + h * b * .96), (cx + l * c, cy + h * d)], surf, ep, ROUGE, at, .06, dos, lu) for i, (a, b, c, d) in enumerate(((-.62, .72, -1.15, 1.6), (.18, 1.05, .30, 2.3), (.70, -.55, 1.15, -1.3), (-.15, -1.05, -.12, -2.4), (.80, .62, 1.35, 1.0), (-.75, -.45, -1.3, -.9)))]
    return r
def mange(nom, c0, axe, devant, r0, r1, L, dents, n, col, at, ep=.008, fond=(.50, .72), seg=2, g=1, **k):
    """Manchon déchiré : anneau en haut, dents inégales en bas ; fermé, avec une épaisseur."""
    r = np.random.default_rng(g); ax = nz(axe); ez = nz(np.asarray(devant, float) - ax * (np.asarray(devant, float) @ ax)); ex = np.cross(ez, -ax); m = dents * 2; an = np.arange(m) / m * 2 * np.pi; lo = np.array([L * (r.uniform(.80, 1.12) if i % 2 else r.uniform(*fond)) for i in range(m)]); R0 = np.atleast_1d(r0) * np.ones(2); R1 = np.atleast_1d(r1) * np.ones(2); V, f = [], []
    for e in (0, 1):
        for j in range(seg + 1): t = j / seg; rr = (R0 * (1 - t) + R1 * t) - e * ep * (.4 + .6 * (1 - t)); V += [np.asarray(c0) + ax * lo[i] * t + ex * math.sin(an[i]) * rr[0] + ez * math.cos(an[i]) * rr[1] for i in range(m)]
    q = lambda e, j, i: (e * (seg + 1) + j) * m + i % m
    for i in range(m):
        for j in range(seg): a, b, c, d = q(0, j, i), q(0, j + 1, i), q(0, j + 1, i + 1), q(0, j, i + 1); f += [(a, b, c), (a, c, d)]; a, b, c, d = q(1, j, i), q(1, j + 1, i), q(1, j + 1, i + 1), q(1, j, i + 1); f += [(a, c, b), (a, d, c)]
        f += [(q(0, seg, i), q(1, seg, i), q(1, seg, i + 1)), (q(0, seg, i), q(1, seg, i + 1), q(0, seg, i + 1)), (q(0, 0, i), q(0, 0, i + 1), q(1, 0, i + 1)), (q(0, 0, i), q(1, 0, i + 1), q(1, 0, i))]
    V, f = np.array(V), np.array(f); v = V[f[0]]; no = np.cross(v[1] - v[0], v[2] - v[0])
    if no @ (v.mean(0) - np.asarray(c0) - ax * ((v.mean(0) - c0) @ ax)) < 0: f = f[:, ::-1]
    v, f2, nn = plat(V, f); return habille(Morceau(nom, v, f2, nn, None, None, col, at, 0, **k), col)
def meche(nom, P, w, col, at, ep=.5, dehors=(0, 0, 1), n=8, net=.35, c=6, **k): m = lame(nom, P, w, ep, dehors, col, at, n=n, net=net, c=c, plume=0, **k); return habille(m, col)
def tube(nom, P, cles, col, at, n=8, **k): m = tuyau(nom, P, cles, col, at, n=n, net=1, plume=0, **k); m.v, m.f, m.n = plat(m.v, m.f); m.uv = None; return habille(m, col)
# ───────────── papier plié : un contour du dessin, bombé des deux côtés, et son liseré crème d'épaisseur constante
def biseau2(p, e):
    """Décale un contour de e vers l'extérieur ; les pointes restent des pointes."""
    p = np.asarray(p, float); a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p[::-1] if a < 0 else p; u = nz(np.roll(p, -1, 0) - p); n = np.stack([u[:, 1], -u[:, 0]], 1); n0 = np.roll(n, 1, 0); b = nz(n + n0); c = np.clip((b * n).sum(1), .20, 1); return p, p + b * (e / c)[:, None]
def bombe(nom, poly, rep, col, at, haut=.03, pente=.7, zf=None, maille=.045, bord=0., dz=0., ourle=CREME, dc=0., dessous=True, **k):
    """poly : contour (m) dans le plan du repère rep = (origine, x, y, z). Épaisseur = distance au bord × pente, plafonnée à haut. bord : largeur du liseré."""
    O, ex, ey, ez = rep; zf = zf or (lambda x, y: 0. * x); p = np.asarray(poly, float); m = decoupe(nom, p, lambda x, y: 0 * x, 0., col, at, maille); n = len(m.v); f = m.f; ok = m.n[f[:, 0], 2] > .5; f = f[ok]; i = np.unique(f); r = np.full(n, -1); r[i] = np.arange(len(i)); xy = m.v[i, :2]; f = r[f]
    a, b = p, np.roll(p, -1, 0); d = np.full(len(xy), 9.)
    for q, s in zip(a, b): e = s - q; w = np.clip(((xy - q) @ e) / max(e @ e, 1e-12), 0, 1)[:, None]; d = np.minimum(d, np.linalg.norm(xy - q - w * e, axis=1))
    h = np.minimum(d * pente, haut); z = zf(xy[:, 0], xy[:, 1]) + dz; W = lambda x, y, z: O + ex * x[:, None] + ey * y[:, None] + ez * z[:, None]
    A, B = W(xy[:, 0], xy[:, 1], z + h), W(xy[:, 0], xy[:, 1], z - h * float(dessous)); V, F_, N_ = plat(np.vstack([A, B]), np.vstack([f, f[:, ::-1] + len(xy)]))
    if np.linalg.det(np.stack([ex, ey, ez])) < 0: F_ = F_[:, ::-1]; N_ = -N_
    R = [habille(Morceau(nom, V, F_, N_, None, None, col, at, 0, **k), col)]
    if bord: R.append(cerne(nom + '_bord', p, rep, bord, at, zf, dz, ourle, dc=dc, **k))
    return R
def cerne(nom, poly, rep, l, at, zf=None, dz=0., col=CREME, ouvert=False, ep=.007, dc=0., **k):
    """Le trait crème : une bande de papier large de l, qui dépasse du contour."""
    O, ex, ey, ez = rep; zf = zf or (lambda x, y: 0. * x); q, ext = biseau2(poly, l * .85); _, itr = biseau2(poly, -l * .15); m = len(q); W = lambda p, z: O + ex * p[:, :1] + ey * p[:, 1:] + ez * z[:, None]; z = zf(q[:, 0], q[:, 1]) + dz + dc; v = np.vstack([W(itr, z + ep / 2), W(ext, z + ep / 2), W(ext, z - ep / 2), W(itr, z - ep / 2)]); f = []
    for i in range(m - (1 if ouvert else 0)):
        j = (i + 1) % m
        for a in range(3): f += [(a * m + i, (a + 1) * m + i, (a + 1) * m + j), (a * m + i, (a + 1) * m + j, a * m + j)]
    V, F_, N_ = plat(v, np.array(f)); c = v[m:2 * m].mean(0); t0 = np.array(f)[0]; no = np.cross(v[t0[1]] - v[t0[0]], v[t0[2]] - v[t0[0]])
    if no @ ez < 0: F_ = F_[:, ::-1]; N_ = -N_
    r = habille(Morceau(nom, V, F_, N_, None, None, col, at, 0, lueur=.12, **k), col); r.lueur = .12; r.bord = True; return r
FACE = (V3(0, 0, 0), V3(1, 0, 0), V3(0, 1, 0), V3(0, 0, 1))
def releve(L_, k=1., x0=0., y0=0.): return [(X(x0 + a * k), Y(y0 + b * k)) for a, b in L_]
tetc = lambda L_: releve(L_, .5, 280, 0)          # relevé sur la tête, agrandie 2 fois
def plan(dessin, axe, O, D, N, e=1.):
    """Repère qui pose un relevé (pixels, origine dessin, direction axe) sur un membre : origine O, direction D, face N."""
    D, N = nz(D), nz(N - nz(D) * (N @ nz(D))); T = np.cross(D, N); a = nz(np.array([axe[0], -axe[1]], float)); b = np.array([-a[1], a[0]]); f = lambda L_: [((lambda q: (q @ a * e * .001, q @ b * e * .001))(np.array([x - dessin[0], -(y - dessin[1])], float))) for x, y in L_]; return f, (np.asarray(O, float), D, -T if np.cross(D, -T) @ N > 0 else T, N)
# ───────────── la main géante, relevée morceau par morceau ; les doigts partent autour de l'œil et se referment
mainc = lambda L_: [(a / 1.6, 380 + b / 1.6) for a, b in L_]
PAUME = mainc([(235, 172), (330, 165), (425, 245), (515, 335), (620, 345), (715, 485), (830, 540), (720, 670), (612, 685), (530, 800), (480, 790), (420, 840), (330, 905), (205, 890), (150, 800), (130, 560), (120, 320)])
MAIN_G = [  # (nom, doigt, phalange, teinte, étage, contour)
    ('dos1', -1, 0, 'CHARBON', 1, [(422, 250), (470, 228), (532, 222), (585, 262), (618, 338), (520, 326)]),
    ('dos2', -1, 0, 'CHARBON', 2, [(478, 318), (520, 328), (622, 345), (710, 487), (828, 542), (722, 600), (714, 668), (602, 596), (590, 545), (587, 430), (512, 530), (500, 420)]),
    ('dos3', -1, 0, 'CH2', 1, [(360, 215), (425, 248), (490, 345), (400, 300), (358, 268)]),
    ('d_a', 3, 0, 'NOIR', -.6, [(56, 770), (180, 560), (330, 560), (330, 740), (190, 820), (92, 910), (14, 1010), (44, 880)]),
    ('a0', -1, 0, 'CHARBON', 2, [(235, 172), (330, 168), (356, 215), (350, 275), (272, 362), (128, 305)]),
    ('a1', 0, 0, 'CHARBON', 3, [(95, 315), (220, 291), (275, 360), (262, 420), (232, 520), (120, 540), (45, 520), (22, 450)]),
    ('a2', 0, 1, 'CHARBON', 4, [(45, 516), (160, 466), (225, 520), (200, 630), (186, 780), (110, 800), (28, 790), (4, 670), (40, 550)]),
    ('a3', 0, 2, 'NOIR', 5, [(26, 788), (125, 738), (185, 770), (206, 980), (266, 1352), (120, 1060), (52, 880)]),
    ('b1', 1, 1, 'CHARBON', 3, [(722, 600), (825, 550), (946, 698), (900, 760), (806, 780), (714, 668)]),
    ('b2', 1, 2, 'NOIR', 4, [(806, 775), (862, 696), (944, 696), (976, 985), (1011, 1178), (905, 965)]),
    ('c1', 2, 0, 'CHARBON', 3, [(238, 828), (310, 765), (382, 800), (420, 838), (520, 905), (470, 1000), (345, 1025), (244, 922)]),
    ('c2', 2, 1, 'CHARBON', 4, [(353, 945), (430, 893), (516, 906), (601, 1030), (560, 1090), (465, 1120), (345, 1022)]),
    ('c3', 2, 2, 'NOIR', 5, [(465, 1118), (515, 1040), (595, 1034), (682, 1270), (751, 1458), (600, 1292)])]
OS_G = [[(150, 330), (120, 500), (105, 770), (266, 1352)], [(640, 470), (770, 600), (870, 740), (1011, 1178)], [(310, 830), (440, 960), (530, 1080), (751, 1458)], [(110, 640), (100, 790), (75, 890), (14, 1004)]]
def main_geante(f, rep, os_, k=1., l=.0095, detail=True):
    """f : relevé → plan ; rep : repère ; os_(doigt, phalange) → os. Chaque plaque recouvre la précédente."""
    M = []; o = np.array(f([(294, 762)])[0]); zf = lambda x, y: .60 * k * np.maximum(np.hypot(x - o[0], y - o[1]) / k - .17, 0) ** 1.35
    M += bombe('paume', f(PAUME), rep, NOIR, os_(-1, 0), .042 * k, .6, None, .07, l)
    for n, d, j, col, et, L_ in MAIN_G: g = j == 2; M += bombe('grif' + n, f(mainc(L_)), rep, globals()[col], os_(d, j), .025 * k, .62 if g else .62, zf if d >= 0 else None, .10, 0 if n == 'dos3' else l, (.016 * et + (.012 if et > 0 else -.02)) * k, dc=(.010 if d >= 0 and d < 3 else .006) * k, dessous=1.9 if d >= 0 else 1)
    s_ = lancer_rep(M[:1] + [m for m in M if m.nom in ('grifdos2',)], rep); c = lambda x, y: s_(x, y) + .004
    def pose(nom, L_, col, ep=.006, lu=None, z=c): m = decoupe(nom, f(mainc(L_)), z, ep, col, os_(-1, 0), .05, lueur=lu); O, ex, ey, ez = rep; s = np.linalg.det(np.stack([ex, ey, ez])); m.v = O + ex * m.v[:, :1] + ey * m.v[:, 1:2] + ez * m.v[:, 2:]; m.n = ex * m.n[:, :1] + ey * m.n[:, 1:2] + ez * m.n[:, 2:]; m.f = m.f if s > 0 else m.f[:, ::-1]; return m
    if detail:
        M.append(pose('arc', [(352, 232), (360, 262), (348, 312), (282, 396), (326, 452), (376, 482), (452, 437), (486, 348), (490, 372), (462, 446), (378, 492), (320, 462), (268, 398), (338, 308)], CREME)); M.append(pose('ecl1', [(258, 663), (290, 654), (365, 674)], GRIS)); M.append(pose('ecl2', [(376, 706), (388, 795), (376, 795)], CREME))
    M.append(pose('fond_oeil', [(352, 670), (392, 612), (450, 572), (520, 560), (578, 573), (540, 625), (480, 662), (420, 668)], SOMBRE, .004)); M.append(pose('oeilp', [(383, 652), (410, 612), (455, 583), (505, 572), (556, 573), (528, 620), (485, 648), (435, 656)], ROUGE, .010, .72)); M.append(pose('oeilp_f', [(470, 582), (480, 602), (479, 628), (470, 646), (461, 628), (461, 602)], FENTE, .013))
    for i, L_ in enumerate(([(356, 558), (404, 592), (386, 602)], [(503, 514), (506, 556), (493, 556)], [(518, 648), (536, 644), (552, 678)], [(446, 680), (462, 679), (447, 734)], [(352, 670), (388, 640), (392, 652)], [(552, 572), (576, 574), (548, 588)])): M.append(pose('cil%d' % i, L_, ROUGE, .008, .6))
    # le dos : quatre plaques cernées qui partent du poignet vers les doigts
    for i, (col, L_) in enumerate(((CHARBON, [(330, 200), (240, 220), (128, 330), (170, 440), (290, 400), (392, 290)]), (GRIS, [(430, 230), (560, 290), (700, 490), (640, 610), (540, 500), (430, 350)]), (CHARBON, [(385, 330), (480, 450), (500, 700), (410, 850), (300, 790), (300, 470)]), (CH2, [(285, 420), (288, 640), (205, 760), (128, 690), (140, 470)]))): M += bombe('dosb%d' % i, f(mainc(L_)), rep, col, os_(-1, 0), .030 * k, .5, None, .10, l * .9, -.030 * k, dc=-.012 * k)
    return M
def lancer_rep(M, rep):
    """Hauteur au-dessus du plan du repère."""
    O, ex, ey, ez = rep; t = np.concatenate([(m.v[m.f] - O) for m in M]); t = np.stack([t @ ex, t @ ey, t @ ez], -1).astype('f4'); sc = rs.EmbreeScene(); _TM(sc, t)
    def f(x, y): x, y = np.atleast_1d(x), np.atleast_1d(y); r = sc.run(np.stack([x, y, np.full(len(x), 3.)], 1).astype('f4'), np.tile(np.array([[0, 0, -1]], 'f4'), (len(x), 1)), np.full(len(x), 6., 'f4'), query='DISTANCE'); return np.where(r < 5.9, 3 - r, .02)
    return f
def jointure(a, T, N, r, ep, at, haut=.45):
    """Le trait crème en chevron entre deux plaques."""
    T = nz(T); f = nz(N - T * (N @ T)); m = tube('joint', [a - T * ep, a + T * ep], [(0, r, r * .92), (1, r, r * .92)], CREME, at, n=8, anneaux=2, devant=N); m.v = m.v + T * ((m.v - a) @ f)[:, None] * haut; m.n = norm_l(m.v, m.f, False); m.lueur = .12; return m
def fabrique():
    s = rig(H=1.50, tete=.29, epaule=.205, hanche=.10, jambe=.455, bras=.235, avant=.225, main=.085, pied=.18, cou=.075); M = []; H_ = []; ny, sy, hy, d = s.ny, s.sy, s.hy, s.d
    # ── os en plus
    dD = d * [-1, 1, 1]; W = s.P['main_D']; k = .94; N = V3(0, 0, 1.); fg, rg = plan((345, 512), (-52, 250), W, dD, N, k); P2 = lambda q, z=0.: rg[0] + rg[1] * q[0] + rg[2] * q[1] + rg[3] * z
    s.pos[s.i('doigts_D')] = W + dD * .28; s.bout[s.i('doigts_D')] = W + dD * .45; s.bout[s.i('main_D')] = W + dD * .28; s.P['doigts_D'] = s.pos[s.i('doigts_D')]; noms = {}
    for i, L_ in enumerate(OS_G):
        Q = [P2(q, .03) for q in fg(mainc(L_))]; pere = 'doigts_D' if i in (1, 2) else 'main_D'
        for j in range(3): o = f'grand{i}{"abc"[j]}_D'; s.os(o, pere, Q[j], Q[j + 1]); noms[i, j] = o; pere = o
    s.os('aureole', 'torse', (0, 1.33, -.26), (0, 1.5, -.26))
    # ── tête
    Hc = V3(-.006, 1.338, -.012); R = V3(.120, .150, .120); surfT = lambda x, y: .150 - .80 * (np.sqrt((np.asarray(x, float) - X(655)) ** 2 + .022 ** 2) - .022) + .10 * np.clip(Hc[1] - np.asarray(y, float), -.10, .15); Pp = lambda L_: [(X(a), Y(b)) for a, b in L_]
    crane = boule('crane', Hc + [0, .004, -.012], R * [1.0, .94, 1.0], NOIR, 'tete', n=14, m=9, plume=0, deforme=lambda q: np.stack([1 - .45 * np.clip(-q[:, 1], 0, 1) ** 1.5, np.ones(len(q)), 1 - .10 * np.clip(-q[:, 1], 0, 1)], 1)); M.append(habille(crane, NOIR))
    VIS = [(594, 112), (639, 140), (666, 101), (770, 168), (738, 200), (728, 250), (716, 275), (660, 338), (585, 290), (554, 256), (530, 190), (500, 194)]; q_ = np.array(Pp(VIS))
    M.append(facettes('machoire', [(x, y, float(surfT(x, y)) - .010) for x, y in q_] + [(X(655), y, float(surfT(X(655), y)) - .012) for y in (Y(130), Y(200), Y(270), Y(330))] + [(Hc[0] + g * .085, y, -.03) for g in (1, -1) for y in (Hc[1] + .10, Hc[1] - .04)] + [(Hc[0] + g * .055, Y(84), .035) for g in (1, -1)] + [(Hc[0] + g * .035, Hc[1] - .055, -.02) for g in (1, -1)], NOIR, 'tete'))
    M.append(decoupe('visage', Pp([(594, 112), (639, 158), (666, 101), (770, 168), (738, 200), (728, 250), (716, 275), (660, 338), (585, 290), (554, 256), (530, 190), (500, 194)]), surfT, .016, NOIR, 'tete'))
    # le bord crème du visage : bandes de papier déchiré, avec leurs épines
    s1 = lambda x, y: surfT(x, y) + .018
    for i, q in enumerate(([(488, 197), (594, 109), (639, 151), (665, 98), (772, 167), (737, 160), (669, 109), (640, 160), (594, 117), (521, 183)], [(523, 187), (482, 268), (530, 210), (533, 284), (554, 260), (582, 327), (583, 296), (660, 343), (716, 270), (709, 306), (736, 208), (770, 251), (738, 161), (727, 158), (734, 196), (724, 232), (706, 274), (658, 332), (580, 283), (552, 251), (541, 262), (531, 186)])): M.append(decoupe('bord%d' % i, Pp(q), s1, .008, CREME, 'tete', .03))
    # six yeux, un os chacun : ils s'ouvrent un par un
    for i, (x, y, l, h, r) in enumerate(((586, 161, 32, 11.5, 0), (681, 150, 29, 12, .32), (587, 195, 36, 13, 0), (686, 182, 33, 13, .32), (591, 229, 37, 13.5, 0), (690, 215, 33, 13, .28))):
        o = f'oeil{i}'; z = float(surfT(np.array([X(x)]), np.array([Y(y)]))[0]) + .02; s.os(o, 'tete', (X(x), Y(y), z), (X(x), Y(y), z + .03)); M += oeil('oeil', X(x), Y(y), l * .001, h * .001, r, lambda a, b: surfT(a, b) + .016, o, .008, lu=.75)
    # le sourire : une gueule sombre, sept dents
    sg = lambda a, b: surfT(a, b) + .014
    M.append(decoupe('gueule', Pp([(583, 259), (605, 268), (625, 272), (655, 269), (675, 261), (689, 251), (704, 238), (697, 260), (684, 280), (668, 292), (650, 298), (625, 292), (603, 281)]), sg, .005, SOMBRE, 'tete', .03))
    for i, q in enumerate(([(582, 258), (603, 267), (602, 281)], [(604, 267), (619, 270), (614, 289)], [(620, 270), (635, 272), (632, 296), (625, 292)], [(637, 272), (656, 269), (653, 299), (645, 297)], [(657, 268), (675, 261), (669, 291), (664, 288)], [(676, 260), (688, 252), (681, 278)], [(690, 251), (704, 237), (692, 265)])): M.append(decoupe('dent%d' % i, Pp(q), lambda a, b: surfT(a, b) + .018, .006, ROUGE, 'tete', .04, lueur=.7))
    for i, q in enumerate(([(570, 238), (581, 240), (583, 268), (585, 336), (582, 336), (577, 272)], [(704, 220), (711, 217), (711, 250), (712, 314), (709, 314), (706, 262)])): M.append(decoupe('larme%d' % i, Pp(q), lambda a, b: surfT(a, b) + .028, .005, ROUGE, 'tete', .04, lueur=.6))
    # ── cheveux : des éclats noirs ; deux mèches géantes au sommet, l'une cernée de crème
    ch = {}
    def T3(L_): return [V3(X(a), Y(b), z) for a, b, z in L_]
    def eclat(nom, L_, w, ep=.55, bord=False, os_=True, n=7, net=.4):
        P = T3(L_); a = 'tete'
        if os_:
            l = []; p = 'tete'
            for i in range(1, len(P) - 1): o = f'ch_{nom}{i - 1}'; s.os(o, p, P[i], P[i + 1]); p = o; l.append(o)
            ch[nom] = l; a = ('chaine', ['tete', *l])
        m = meche(nom, P, w, NOIR, a, ep, (.02, .1, 1), n, net); M.append(m)
        if bord: M.append(coque(m, .006))
    M.append(habille(boule('masse', Hc + [0, .026, -.040], R * [1.16, .90, 1.10], NOIR, 'tete', n=14, m=9, plume=0), NOIR))
    CH = [ # (nom, étage z, hauteur, liseré, os : base → pointe, contour), relevé sur la tête agrandie
        ('corneG', -.030, .095, 0, [(380, 280), (430, 90), (600, -60)], [(196, 196), (300, 100), (440, -10), (560, -92), (770, -150), (652, -60), (556, 6), (500, 90), (436, 196), (490, 220), (620, 180), (760, 260), (560, 380), (376, 313), (318, 257), (258, 332)]),
        ('corneD', -.018, .090, .0055, [(900, 260), (1160, 130), (1610, 0)], [(700, 170), (878, 162), (1230, 23), (1612, 1), (1300, 122), (1122, 214), (996, 292), (900, 400), (740, 330)]),
        ('crete', .034, .044, 0, None, [(490, 222), (565, 140), (470, 160), (566, 102), (690, 158), (678, 57), (832, 138), (748, 135), (764, 166), (830, 160), (912, 107), (878, 164), (1000, 262), (985, 330), (770, 200), (718, 308), (628, 222), (500, 312)]),
        ('g1', -.012, .036, 0, [(440, 340), (320, 345), (155, 340)], [(540, 250), (376, 313), (258, 338), (155, 340), (312, 386), (440, 450), (560, 420)]),
        ('g2', .004, .040, 0, [(440, 420), (260, 440), (58, 572)], [(520, 330), (312, 385), (130, 467), (58, 573), (250, 486), (430, 520), (540, 480)]),
        ('g3', .016, .036, 0, [(430, 480), (330, 540), (310, 620)], [(430, 400), (300, 430), (250, 487), (232, 545), (219, 610), (275, 537), (309, 622), (313, 550), (376, 500), (386, 578), (421, 562), (520, 520), (540, 430)]),
        ('g4', .006, .034, 0, [(500, 540), (470, 610), (450, 686)], [(480, 470), (420, 562), (345, 637), (446, 611), (415, 672), (400, 690), (452, 684), (511, 633), (513, 702), (600, 722), (640, 600), (580, 500)]),
        ('d1', -.014, .036, 0, [(960, 330), (1060, 335), (1195, 308)], [(880, 260), (996, 292), (1115, 314), (1196, 308), (1040, 376), (930, 420), (860, 380)]),
        ('d2', .006, .040, 0, [(950, 420), (1080, 440), (1228, 538)], [(900, 330), (1040, 375), (1130, 470), (1229, 539), (1024, 480), (910, 500), (860, 440)]),
        ('d3', .014, .038, 0, [(930, 480), (1000, 540), (1090, 680)], [(900, 400), (1024, 480), (1060, 590), (1091, 682), (945, 580), (840, 560), (850, 470)]),
        ('d4', .000, .034, 0, [(890, 560), (910, 640), (940, 745)], [(850, 480), (945, 580), (952, 660), (956, 746), (912, 665), (886, 782), (851, 704), (836, 746), (800, 728), (770, 660), (790, 560)])]
    for nom, z, h, bo, axe, L_ in CH:
        if nom[0] in 'gd': c_ = np.array([745., 420.]); L_ = [tuple(c_ + (np.array(q) - c_) * (1.10 if np.hypot(*(np.array(q) - c_)) > 330 else 1.)) for q in L_]; axe = [tuple(c_ + (np.array(q) - c_) * (1.10 if np.hypot(*(np.array(q) - c_)) > 330 else 1.)) for q in axe]; h *= 1.35
        a = 'tete'
        if axe:
            q = [np.array([*tetc([p])[0], z]) for p in axe]; l = []; p = 'tete'
            for i in range(2): o = f'ch_{nom}{i}'; s.os(o, p, q[i], q[i + 1]); p = o; l.append(o)
            ch[nom] = l; a = ('chaine', ['tete', *l])
        M += bombe('ch_' + nom, tetc(L_), FACE, NOIR, a, h, 1.25 if nom.startswith('corne') else .95, (lambda x, y: -.9 * np.maximum(np.hypot(x - Hc[0], y - Hc[1]) - .10, 0) ** 1.5) if nom != 'crete' else (lambda x, y: .5 * np.maximum(Hc[1] + .15 - y, 0)), .055, bo, z)
    # derrière : la même masse d'éclats, vers l'arrière et le bas ; de profil, la tête reste hérissée
    for i, (az, el, l, w) in enumerate(((168, 48, .13, .075), (150, 34, .25, .085), (-146, 38, .21, .085), (180, 18, .25, .090), (118, 12, .19, .070), (-120, 4, .21, .070), (152, -10, .26, .085), (-155, -14, .28, .085), (176, -32, .29, .075), (124, -36, .28, .060), (-128, -40, .30, .060), (-165, 56, .12, .065), (122, 44, .12, .060), (-114, 36, .16, .065))):
        a, e = math.radians(az), math.radians(el); q = V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); b = Hc + [0, .02, -.03] + q * R * .75; t = b + q * l + V3(0, -.07 if el < 40 else -.02, 0); m = (b + t) / 2 + V3(0, .020, 0); P = [b, m, (m + t) / 2, t]; l_ = []; p = 'tete'
        for j in (1, 2): o = f'ch_ar{i:x}{j}'; s.os(o, p, P[j], P[j + 1]); p = o; l_.append(o)
        ch['ar%d' % i] = l_; M.append(meche('ar%d' % i, P, [w, w, w * .55, 0], NOIR, ('chaine', ['tete', *l_]), .7, q + [0, .5, 0], 5, 1.))
    for px, py, z, w in ((622, -14, -.03, .055), (672, 22, -.05, .046), (752, 24, -.03, .044), (520, 40, -.02, .048), (580, 26, -.09, .050), (716, 34, -.13, .048), (636, 16, -.16, .054)): b = V3(X(640 + (px - 640) * .45), Y(120), z * .6 - .02); tt = V3(X(px), Y(py), z); M.append(meche('touffe', [b, (b + tt) / 2 + V3(.006, .004, .006), tt], [w, w * .8, 0], NOIR, 'tete', .7, (0, .2, 1), 4, 1.))
    for P, w in (((V3(X(700), Y(140), -.03), V3(X(860), Y(82), -.055), V3(X(985), Y(40), -.10)), (.085, .050, 0)),): M.append(meche('socle', P, w, NOIR, 'tete', 1.1, (0, 0, 1), 5, 1.))
    # ── manteau : un cône noir, large au sol
    def fman(sk, v):
        y = v[:, 1]; w = np.zeros((len(v), len(sk.n))); a = ss(hy + .10, hy + .24, y); b = ss(sy - .22, sy - .10, y); w[:, sk.i('torse')] = a * b; w[:, sk.i('colonne')] = a * (1 - b); r = (1 - a); j = .30 * ss(hy, .10, y) * r; g = ss(-.16, .16, v[:, 0]); w[:, sk.i('bassin')] = r - j; w[:, sk.i('cuisse_G')] = j * g; w[:, sk.i('cuisse_D')] = j * (1 - g); return w
    AM = att(fman); cl = [(1.20, .055, .055, 0, -.02), (1.175, .135, .085, 0, -.015), (1.10, .205, .120, 0, -.01), (.98, .190, .130, 0, 0), (.80, .175, .128, -.005, 0), (.56, .300, .205, -.02, 0), (.32, .445, .300, -.03, 0), (.10, .530, .350, -.03, 0)]; Yh, Yb = cl[0][0], cl[-1][0]
    corps = tube('manteau', [(0, Yh, 0), (0, Yb, 0)], [((Yh - y) / (Yh - Yb), a, b, c, e) for y, a, b, c, e in cl], NOIR, AM, n=14, anneaux=2); M.append(corps); vu_ = tube('manteau', [(0, Yh, 0), (0, Yb, 0)], [((Yh - y) / (Yh - Yb), a, b, c, e) for y, a, b, c, e in cl], NOIR, AM, n=22, anneaux=2); M[-1] = vu_; b_ = vu_.v[:, 1] < Yb + .002; an_ = np.arctan2(vu_.v[b_, 0] + .03, vu_.v[b_, 2]); ce_ = np.hypot(vu_.v[b_, 0] + .03, vu_.v[b_, 2]) < .05; j_ = np.round(an_ / (2 * np.pi / 22)).astype(int) % 22; dy_ = np.random.default_rng(8).uniform(.02, .34, 22); dy_[::2] *= .25; q_ = np.where(ce_, .50, dy_[j_]); vu_.v[b_, 0] = -.03 + (vu_.v[b_, 0] + .03) * (1 - q_ * .55); vu_.v[b_, 2] *= 1 - q_ * .55; vu_.v[b_, 1] = np.maximum(vu_.v[b_, 1] - .085 + q_, .008); vu_.n = norm_l(vu_.v, vu_.f, False)
    bas = corps
    M.append(facettes('cou', [(a * .05, y, b * .05 - .01) for y in (1.17, 1.26) for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1))], CHARBON, ['cou', 'torse', 'tete']))
    # épaules : deux pointes, la sienne à droite plus haute et plus large
    AD, AG = att(lambda sk, v: _deux(sk, v, 'torse', 'epaule_D', ss(.12, .40, -v[:, 0]) * .75)), att(lambda sk, v: _deux(sk, v, 'torse', 'epaule_G', ss(.10, .32, v[:, 0]) * .75))
    pen = lambda x, y: -.55 * np.clip(y - Y(430), 0, .2) * ss(.12, .34, np.abs(x)); peg = lambda x, y: -.35 * np.clip(np.abs(x) - .16, 0, .3)
    ED = bombe('epaule_d', Pp([(200, 262), (420, 314), (600, 372), (680, 470), (600, 560), (470, 590), (330, 480), (243, 428)]), FACE, NOIR, AD, .125, .85, pen, .07); ED2 = bombe('cape_d', Pp([(133, 471), (243, 426), (420, 380), (560, 420), (600, 560), (505, 640), (400, 560), (290, 500), (203, 487), (236, 459)]), FACE, NOIR, AD, .110, .80, None, .07, 0, .012)
    EG = bombe('epaule_g', Pp([(690, 392), (742, 412), (984, 516), (922, 634), (868, 580), (800, 610), (720, 560), (640, 470)]), FACE, NOIR, AG, .115, .95, peg, .07, 0, .02); BO = [cerne('bord_ep', Pp(q), FACE, .011, a, zz, z, ouvert=True) for q, a, z, zz in (([(243, 428), (200, 262), (420, 314), (552, 356)], AD, 0., pen), ([(334, 372), (322, 402), (243, 426), (133, 471), (236, 459), (203, 487)], AD, .012, None), ([(742, 412), (984, 516), (922, 634), (900, 606)], AG, .02, peg))]; M += BO; M += ED + ED2 + EG; ED, EG = ED[0], EG[0]; ED2 = ED2[0]
    # ── les éclats gris du manteau, relevés un par un ; devant puis dos
    cen = lambda y: np.interp(y, [450, 800, 1000, 1240, 1400], [650, 640, 620, 505, 520]); dem = lambda y: np.interp(y, [450, 800, 1000, 1240, 1400], [178, 215, 320, 480, 520]); rx = lambda yy: np.interp(-yy, [-q[0] for q in cl], [q[1] for q in cl]) * .95
    def man(L_, sg=1): return [(sg * (px - cen(py)) / dem(py) * rx(Y(py)) - .012, Y(py)) for px, py in L_]
    E_ = [[(632, 445), (600, 455), (545, 505), (585, 520), (500, 690), (572, 640), (540, 800), (600, 690), (612, 560)], [(38, 1235), (190, 1075), (300, 900), (415, 850), (385, 975), (500, 870), (440, 1035), (230, 1165), (290, 1070)], [(180, 1350), (262, 1175), (218, 1195), (370, 1070), (500, 960), (610, 790), (572, 1005), (540, 1040), (330, 1240), (322, 1355), (285, 1255), (205, 1420)],
          [(536, 1010), (556, 1100), (574, 985), (584, 1300), (532, 1500), (500, 1330), (450, 1460), (520, 1200)], [(600, 960), (636, 762), (690, 950), (700, 905), (788, 1112), (690, 1040), (733, 1182), (655, 1070)], [(640, 1040), (752, 1292), (778, 1185), (965, 1410), (850, 1330), (890, 1500), (770, 1340), (700, 1500), (668, 1300)], [(722, 762), (832, 895), (850, 1000), (915, 1200), (845, 1132), (765, 990), (756, 905)], [(738, 552), (762, 510), (780, 640), (822, 594), (815, 660), (785, 735), (768, 690)]]
    base = lancer([corps]); dosb = lancer([corps], -1)
    for i, q in enumerate(E_): M.append(decoupe('eclat%d' % i, man(q), base, .010, GRIS if i % 3 != 1 else ANTHRA, AM, .07))
    for i, q in enumerate([E_[1], E_[2], E_[4], E_[5], E_[6], [(560, 470), (640, 560), (730, 455), (700, 700), (660, 640), (640, 860), (600, 650), (575, 700)]]): M.append(decoupe('eclatd%d' % i, man(q, -1), dosb, .010, GRIS if i % 2 else ANTHRA, AM, .07, dos=True))
    sED, sEG = lancer([ED, ED2, corps]), lancer([EG, corps]); M.append(decoupe('ep1', Pp([(262, 286), (430, 320), (572, 388), (568, 420), (490, 384), (504, 428), (400, 352)]), sED, .009, GRIS, AD, .06)); M.append(decoupe('ep2', Pp([(724, 513), (800, 452), (958, 521), (840, 514)]), sEG, .007, GRIS, AG, .06)); arc = lambda x, y: np.maximum.reduce([sED(x + a, y + b) for a, b in ((0, 0), (.02, 0), (-.02, 0), (0, .02), (0, -.02))]) + .004
    M.append(decoupe('ep3', Pp([(246, 502), (330, 425), (420, 400), (440, 420), (488, 466), (508, 628), (470, 562), (442, 486), (400, 446), (345, 446)]), arc, .010, GRIS, AD, .035))
    sEDd, sEGd = lancer([ED, corps], -1), lancer([EG, corps], -1); M.append(decoupe('ep4', Pp([(250, 300), (430, 340), (590, 400), (480, 400), (500, 440), (380, 360)]), sEDd, .007, GRIS, AD, .06, dos=True)); M.append(decoupe('ep5', Pp([(700, 440), (850, 480), (940, 530), (820, 520)]), sEGd, .007, GRIS, AG, .06, dos=True))
    # ── chemise, col, cravate
    buste = lancer([corps, ED, ED2, EG]); at_ = 'torse'; sh = lambda z: lambda x, y: np.maximum(buste(x, y), .080 + (1.17 - y) * .10) + z
    M.append(facettes('col_fond', [(X(a), Y(b), float(np.max(sh(-.004)(np.array([X(a)]), np.array([Y(b)]))))) for a, b in ((560, 354), (612, 344), (656, 368), (680, 366), (702, 374), (724, 418), (738, 478), (585, 452))] + [(g * .055, y, -.01) for g in (1, -1) for y in (1.10, 1.21)], NOIR, at_))
    M.append(decoupe('chemise', Pp([(618, 402), (720, 402), (716, 520), (655, 530), (640, 470)]), sh(.0), .010, CREME2, at_, .05))
    M.append(decoupe('col_d', Pp([(557, 353), (612, 342), (656, 366), (628, 405), (585, 457)]), sh(.012), .012, CREME, at_, .05)); M.append(decoupe('col_g', Pp([(680, 364), (702, 372), (724, 418), (741, 483), (712, 452), (692, 402)]), sh(.012), .012, CREME, at_, .05)); M.append(decoupe('col_v', Pp([(652, 366), (670, 398), (682, 366), (698, 400), (672, 416), (644, 400)]), sh(.010), .008, CREME2, at_, .05))
    M.append(decoupe('noeud', Pp([(641, 404), (664, 399), (694, 405), (691, 442), (676, 447), (656, 444)]), sh(.022), .014, CHARBON, at_, .05))
    # la cravate pend sur deux os ; déchirée, percée
    q = [V3(.02, Y(445), .13), V3(.03, Y(560), .145), V3(.045, Y(690), .150), V3(.058, Y(775), .150)]; cr = []; p = 'torse'
    for j in range(3): o = 'cravate%d' % j; s.os(o, p, q[j], q[j + 1]); p = o; cr.append(o)
    ch['cravate'] = cr; sc_ = lambda z: lambda x, y: np.interp(-y, [-Y(440), -Y(560), -Y(690), -Y(780)], [float(np.max(buste(np.array([.02, .04, .0]), np.full(3, Y(q_))))) + .004 for q_ in (440, 560, 690, 780)]) + z; ac = ('chaine', ['torse', *cr])
    M.append(decoupe('cravate', Pp([(660, 446), (686, 447), (712, 470), (718, 540), (716, 600), (733, 634), (719, 634), (717, 690), (708, 770), (694, 700), (683, 655), (664, 690), (662, 620), (645, 624), (652, 560), (652, 480)]), sc_(.016), .014, CRAV, ac, .05)); [M.append(decoupe('trou%d' % i, Pp(z), sc_(.030), .003, NOIR, ac, .05)) for i, z in enumerate(([(702, 543), (690, 556), (669, 580), (674, 586), (700, 570)], [(709, 640), (716, 650), (713, 664)]))]
    # un éclat clair au bord du manteau
    M.append(decoupe('lisere', Pp([(565, 423), (572, 426), (503, 560), (500, 556)]), sh(.006), .006, CREME2, at_, .06))
    # ── les yeux du manteau
    for i, (x, y, l, h, r) in enumerate(((545, 583, 19, 9, .5), (707, 873, 33, 12, -.9), (428, 965, 21, 10, .42), (783, 1155, 34, 12, -.75))): c_ = man([(x, y)])[0]; M += oeil('oeilm', c_[0], c_[1], l * .001, h * .001, r, lambda a, b: base(a, b) + .014, AM)
    for i, (x, y, l, h, r) in enumerate(((560, 700, 26, 11, .4), (760, 940, 34, 13, -.5), (470, 1130, 30, 12, .3))): c_ = man([(x, y)], -1)[0]; M += oeil('oeilmd', c_[0], c_[1], l * .001, h * .001, r, lambda a, b: dosb(a, b) - .014, AM, dos=True)
    # ── bras : manches noires cernées, épines de tissu, manchettes déchirées
    BRAS = [(220, 215), (305, 196), (384, 352), (441, 557), (336, 426), (396, 597), (470, 690), (518, 748), (503, 742), (553, 853), (446, 880), (352, 1008), (328, 830), (297, 634), (263, 743), (222, 450), (189, 560), (160, 470), (165, 330)]; bc = lambda L_: [(680 + a / 1.6, 420 + b / 1.6) for a, b in L_]
    BRAS_D = [(225, 235), (300, 230), (400, 400), (450, 560), (418, 556), (470, 690), (530, 790), (553, 853), (446, 890), (352, 1008), (328, 830), (297, 634), (263, 743), (240, 480), (165, 330)]
    def fbras(S):
        A, B, C = ['epaule_' + S, 'bras_' + S, 'avant_' + S]; a, b, w = s.P[B], s.P[C], s.P['main_' + S]; u = nz(w - a); L_ = np.linalg.norm(w - a); mi = ((b - a) @ u) / L_
        def g(sk, v): t = ((v - a) @ u) / L_; W_ = np.zeros((len(v), len(sk.n))); e = 1 - ss(-.12, .10, t); f = ss(mi - .10, mi + .10, t); W_[:, sk.i(A)] = e; W_[:, sk.i(B)] = (1 - e) * (1 - f); W_[:, sk.i(C)] = (1 - e) * f; return W_
        return att(g)
    def manche(c, S, gros):
        a, w = s.P['bras_' + S], s.P['main_' + S]; u = nz(w - a); at = fbras(S); f, r = plan((822, 548), (152, 412), a + u * .115, u, V3(0, 0, 1.), (np.linalg.norm(w - a) - .115) / .439); g = (lambda q: [(x, y * gros * c) for x, y in q]); r = r if r[2][0] * c < 0 or True else r; n0 = len(M)
        M.extend(bombe('manche_' + S, g(f(bc(BRAS if S == 'G' else BRAS_D))), r, NOIR, at, .058 * gros, .95, None, .06, .0105, dur=.025)); t0 = tube('bras_' + S, [a + u * .03, w - u * .04], [(0, .012 * gros, .020 * gros), (.25, .042 * gros, .058 * gros), (.5, .042 * gros, .056 * gros), (1, .038 * gros, .046 * gros)], NOIR, at, n=6, anneaux=5); M.append(t0); sv = lancer_rep([M[n0], t0], r); sa = lancer_rep([M[n0], t0], (r[0], r[1], r[2], -r[3]))
        def pose(nom, L_, col, ep, dos=False): m = decoupe(nom, g(f(bc(L_))), sa if dos else sv, ep, col, at, .035); z = r[3] * (-1 if dos else 1); s_ = np.linalg.det(np.stack([r[1], r[2], z])); m.v = r[0] + r[1] * m.v[:, :1] + r[2] * m.v[:, 1:2] + z * m.v[:, 2:]; m.n = r[1] * m.n[:, :1] + r[2] * m.n[:, 1:2] + z * m.n[:, 2:]; m.f = m.f if s_ > 0 else m.f[:, ::-1]; return m
        for i, L_ in enumerate(() if S == 'D' else ([(222, 278), (300, 335), (374, 402), (420, 508), (330, 415), (236, 332), (178, 466), (164, 394)], [(300, 560), (365, 590), (430, 700), (372, 650), (330, 720)])):
            for dos in (False, True): M.append(pose('pli', L_, GRIS if i == 0 else ANTHRA, .012, dos))
        # la manchette : un grand chevron crème, devant et derrière, qui coiffe le poignet
        for dos in (False, True) if S == 'G' else ():
            m = bombe('chevron_' + S, g(f(bc([(440, 765), (520, 850), (552, 850), (616, 962), (560, 915), (487, 850), (425, 905), (350, 1012), (346, 925), (384, 828)]))), r, CREME, 'avant_' + S, .012, .5, None, .06, 0, (-.074 if dos else .074) * gros); M.extend(m)
        return u, w
    u, w = manche(1, 'G', 1.15)
    # sa main gauche : longue, charbon, cernée ; un pouce, trois griffes qui pendent
    fm, rm = plan((478, 905), (70, 400), w - u * .015, u, V3(0, 0, 1.), 1.); q1 = lambda L_: fm([(a / 1.6 * 1.0 + 478 - 478 / 1.6, b / 1.6 + 905 - 905 / 1.6) for a, b in L_]); Lm = np.linalg.norm(s.B['main_G'] - s.P['main_G'])
    def fmain(sk, v): t = (v - w) @ u; W_ = np.zeros((len(v), len(sk.n))); k_ = ss(.11, .17, t); W_[:, sk.i('main_G')] = 1 - k_; W_[:, sk.i('doigts_G')] = k_; return W_
    AF = att(fmain); s.pos[s.i('doigts_G')] = w + u * .13; s.bout[s.i('doigts_G')] = w + u * .33; s.bout[s.i('main_G')] = w + u * .13
    M += bombe('main_g', q1([(432, 930), (478, 868), (520, 868), (565, 942), (655, 1130), (650, 1210), (664, 1300), (548, 1590), (556, 1420), (585, 1318), (462, 1560), (486, 1370), (530, 1260), (522, 1185), (490, 1100), (458, 1160), (470, 1450), (390, 1170), (420, 1040)]), rm, CHARBON, AF, .024, .60, None, .06, .0085)
    M += bombe('fente_g', q1([(590, 1140), (607, 1280), (583, 1322), (594, 1270)]), rm, CREME, AF, .003, .5, None, .06, 0, .022); M += bombe('fente_gd', q1([(590, 1140), (607, 1280), (583, 1322), (594, 1270)]), rm, CREME, AF, .003, .5, None, .06, 0, -.022)
    manche(-1, 'D', 1.30)
    M += main_geante(fg, rg, lambda i, j: 'main_D' if i < 0 else noms[i, j], k)
    M += bombe('chevron_m', fg(mainc([(408, 250), (446, 204), (520, 164), (613, 162), (677, 236), (712, 340), (620, 262), (546, 204), (478, 228)])), rg, CREME, 'main_D', .012, .5, None, .07, 0, .072); M += bombe('chevron_md', fg(mainc([(300, 215), (446, 184), (520, 144), (613, 162), (677, 236), (712, 340), (590, 262), (500, 214), (420, 268)])), rg, CREME, 'main_D', .012, .5, None, .07, 0, -.055)
    # ── le bas : de longs éclats inégaux qui partent de la taille et s'écartent ; ceux des flancs et du dos sont souples
    FORMES = [[(-.05, .0), (.26, .16), (.62, .42), (.40, .40), (1.0, 1.0), (.22, .66), (.06, .88), (-.18, .60), (-.62, .80), (-.42, .40)], [(.08, 0), (.30, .14), (.50, .34), (.95, .74), (.42, .58), (.30, 1.0), (-.12, .62), (-.42, .74), (-.40, .36)], [(-.10, 0), (.24, .20), (.40, .50), (.72, .62), (.40, .66), (.10, 1.0), (-.10, .70), (-.90, .92), (-.46, .44)], [(.05, 0), (.24, .13), (.34, .30), (.60, .52), (.30, .50), (.02, 1.0), (-.26, .48), (-.52, .56), (-.36, .26)]]
    KP = {97: 0, -99: 1, 128: 2, -131: 3, 158: 4, -161: 5}
    for i, (az, y0, l, wd, col, bo, fo, sg, e_) in enumerate(((12, .40, .385, .150, NOIR, 0, 0, 1, .012), (-24, .44, .430, .160, NOIR, 0, 2, 1, .012), (46, .52, .500, .170, NOIR, 0, 1, 1, .012), (-52, .56, .550, .170, NOIR, 0, 0, -1, .012), (74, .74, .735, .200, NOIR, 0, 2, 1, .010), (-72, .76, .750, .200, NOIR, 0, 0, -1, .010),
          (97, .82, .80, .160, GRIS, 0, 0, 1, .024), (-99, .84, .82, .170, GRIS, 0, 2, -1, .024), (108, .66, .640, .200, NOIR, 0, 1, 1, .010), (-112, .70, .690, .200, NOIR, 0, 3, -1, .010), (128, .92, .72, .150, ANTHRA, 0, 1, -1, .026), (-131, .86, .84, .160, GRIS, 0, 0, -1, .026), (146, .74, .730, .190, NOIR, .010, 2, 1, .010), (-150, .78, .770, .200, NOIR, .010, 0, 1, .010),
          (160, 1.00, .80, .130, GRIS, 0, 1, 1, .030), (-164, .92, .90, .150, GRIS, 0, 2, -1, .030), (180, .62, .610, .170, NOIR, .010, 1, 1, .016), (30, .36, .350, .110, GRIS, 0, 3, -1, .022), (-8, .30, .290, .100, ANTHRA, 0, 1, -1, .022), (62, .60, .600, .120, ANTHRA, 0, 3, 1, .022), (-40, .50, .490, .110, GRIS, 0, 1, 1, .022))):
        a = math.radians(az); dr = V3(math.sin(a), 0, math.cos(a)); yy = np.linspace(y0, y0 - l, 7); rr_ = lambda y: (np.interp(-y, [-q[0] for q in cl], [q[1] for q in cl]) * 1.0, np.interp(-y, [-q[0] for q in cl], [q[2] for q in cl]) * 1.0); pt = lambda y: V3(dr[0] * rr_(y)[0] * 1.02 - .012, y, dr[2] * rr_(y)[1] * 1.02)
        H_, B_ = pt(y0) + dr * .004, pt(y0 - l) + dr * V3(.12, 0, .06); ey = nz(H_ - B_); ex = nz(np.cross(ey, dr)); ez = np.cross(ex, ey); Lg = np.linalg.norm(H_ - B_); at_p = AM
        if az in KP:
            j = KP[az]; P = [H_ - ey * Lg * u for u in (0, .34, .68, 1.)]; l_ = []; p = 'bassin'
            for q in range(3): o_ = f'pan{j}{q}'; s.os(o_, p, P[q], P[q + 1]); p = o_; l_.append(o_)
            ch['pan%d' % j] = l_; at_p = ('chaine', ['bassin', *l_])
        so_ = lambda x, y, H_=H_, ex=ex, ey=ey, ez=ez, dr=dr: np.array([max(0., float(np.interp(-(H_ + ex * a_ + ey * b_)[1], [-q[0] for q in cl], [q[1] for q in cl])) * 0 + _creux(H_ + ex * a_ + ey * b_, dr, rr_) ) for a_, b_ in zip(x, y)])
        M += bombe('pan%d' % i, [(x * wd * sg, -y * Lg) for x, y in FORMES[fo]], (H_, ex, ey, ez), col, at_p, .008, .5, so_, .11, bo, e_, dessous=True)
    for m in M:
        if m.nom.startswith('pan'): m.v[:, 1] = np.maximum(m.v[:, 1], .006)
    # ── derrière lui : le papier du ciel, déchiré en trois feuilles
    n_ = 132; th = np.linspace(0, 2 * np.pi, n_, endpoint=False); c0 = (X(640), Y(200))
    def bord_(k_, g, am, dech, m=17):
        r = np.random.default_rng(g); u = np.sort(np.r_[0, np.cumsum(r.uniform(.5, 1.5, m))]); u = u / u[-1] * n_; a = r.uniform(-am, am, m); return k_ + np.interp(np.arange(n_), u, np.r_[a, a[:1]]) + r.uniform(-dech, dech, n_)
    B0, B1, B2 = bord_(.385, 21, .055, .008, 13), bord_(.470, 14, .068, .009, 14), bord_(.530, 9, .085, .010, 13); re = np.random.default_rng(3)
    for i, (q, col, z, px, py) in enumerate(((B2 + .008 + re.uniform(0, .010, n_), PAPG, -.385, .05, .03), (B2, CH2, -.378, .05, .03), (B1 + .045 + bord_(0, 31, .035, .006), CREME, -.345, -.05, .02), (B1 + .008 + re.uniform(0, .010, n_), CREME2, -.318, .04, -.04), (B1, PAPG, -.311, .04, -.04), (B0 + .010 + re.uniform(0, .012, n_), CREME2, -.272, -.03, .03), (B0, CREME, -.265, -.03, .03))):
        if i == 2: q = np.where(np.sin(th + 2.6) > -.10, q, B1 - .03)  # l'anneau clair ne fait pas tout le tour
        M.append(decoupe('ciel%d' % i, [(c0[0] + math.cos(t) * a * 1.12, c0[1] + math.sin(t) * a * .88) for t, a in zip(th, q)], lambda x, y, z=z, px=px, py=py: z + (x - c0[0]) * px + (y - c0[1]) * py, .004, col, 'aureole', 9.)); m = M[-1]; k_ = m.n[m.f[:, 0], 2] > .5; m.f = m.f[k_]
    # ── les yeux qui flottent autour, un os chacun
    YF = [(68, 95, 66, 28), (165, 21, 23, 9), (62, 201, 22, 9), (65, 351, 18, 7), (90, 449, 55, 22), (58, 532, 13, 6), (40, 1060, 22, 9), (1053, 170, 23, 10), (1049, 384, 41, 16), (1024, 599, 58, 24), (1066, 531, 19, 7), (1013, 785, 27, 11), (1085, 850, 65, 27), (1037, 1015, 14, 6), (1100, 264, 22, 9), (930, 1130, 15, 6)]
    YP = [(1094, 36, 22, 8), (1022, 120, 15, 6), (994, 91, 8, 3), (19, 235, 17, 7), (35, 409, 19, 8), (94, 381, 8, 4), (16, 517, 13, 5), (966, 444, 14, 6), (18, 599, 13, 6), (1107, 642, 16, 8), (975, 692, 16, 6), (950, 646, 11, 5), (1086, 728, 14, 6), (1110, 702, 10, 5), (1056, 756, 13, 6), (979, 818, 13, 5), (1107, 793, 10, 4), (1038, 916, 14, 6), (1104, 938, 11, 5), (1070, 963, 11, 5), (1112, 990, 10, 4), (164, 1046, 14, 6), (1090, 1010, 12, 5), (1112, 1045, 11, 5), (24, 1110, 24, 10), (904, 1110, 14, 6), (42, 1177, 20, 8), (76, 1145, 13, 5), (1108, 1168, 8, 4), (1106, 1261, 9, 4), (1110, 1300, 15, 6), (1087, 1330, 15, 6), (924, 1082, 9, 4), (872, 998, 7, 3), (12, 208, 8, 3), (12, 182, 7, 3), (8, 940, 8, 4), (1098, 1073, 11, 5), (12, 1208, 7, 3)]
    rf = np.random.default_rng(12); DF = [(math.copysign(.10 + .30 * abs(rf.uniform(0, 1)) ** .8, a - 640) * (1. if l_ < 40 else .75), rf.uniform(-.10, .16) if l_ < 40 else (.02, -.10, .14, -.05)[i % 4]) for i, (a, _, l_, _) in enumerate(YF)]; pf = lambda i: (X(YF[i][0]) + DF[i][0], Y(YF[i][1]) + DF[i][1], -.17 - .05 * (i % 3))
    for i, (x, y, l, h) in enumerate(YF): s.os(f'flotte{i:x}', 'racine', pf(i), np.add(pf(i), (0, .03, 0)))
    for x, y, l, h in YF + YP:  # les petits suivent le grand le plus proche
        i = int(np.argmin([math.hypot(x - a, y - b) for a, b, *_ in YF])); z = pf(i)[2]; gp = (x, y, l, h) in YF; x_, y_ = X(x) + DF[i][0] + (0 if gp else rf.uniform(-.17, .17)), Y(y) + DF[i][1] + (0 if gp else rf.uniform(-.13, .13)); gr = 1.55 if l > 20 else 1.35; k_ = l * .001 * gr; g_ = 9 if l > 30 else 7
        A_ = np.array(amande(x_, y_, k_, h * .001 * gr, 0., g_)); F1 = np.array(amande(x_, y_, max(k_ * .11, .0009), h * .00088 * gr, 0., 5))
        for P_, e_, col, lu in ((A_, .002, ROUGE, .6), (F1, .004, FENTE, None)):
            T = np.array([(0, j, j + 1) for j in range(1, len(P_) - 1)])
            for sg in (1, -1): v = np.c_[P_, np.full(len(P_), z + sg * e_)]; n1 = np.cross(v[T[0][1]] - v[0], v[T[0][2]] - v[0])[2]; f_ = T if n1 * sg > 0 else T[:, ::-1]; M.append(habille(Morceau('oeilf', v, f_, np.tile([0, 0, float(sg)], (len(v), 1)), None, None, col, f'flotte{i:x}', 0), col, lu))
    so = {ch[n_][0]: (dict(raide=190, amorti=11, max=.20) if n_ == 'corne' or n_ == 'boucle' else dict(raide=70, amorti=7, max=.55) if n_.startswith('pan') or n_ == 'cravate' else dict(raide=150, amorti=9, max=.35)) for n_ in ch}
    return s, M, dict(nom='Yiero', chaines=list(ch.values()), souples=so, encre=NOIR)
def _creux(P, dr, rr_):
    """De combien pousser un point pour qu'il reste posé sur le cône du manteau."""
    a, b = rr_(P[1]); x, z = P[0] + .012, P[2]; q = math.hypot(x / a, z / b); return max(0., (1.02 - q)) * math.hypot(x, z) / max(q, .2) if q < 1.02 else 0.
def _deux(sk, v, a, b, k): w = np.zeros((len(v), len(sk.n))); w[:, sk.i(a)] = 1 - k; w[:, sk.i(b)] = k; return w
def fabrique_main():
    """La main qui s'abat : mêmes os que le jeu (paume, a1…a5 le bras, d<doigt><phalange>, t1…t3). Posée à plat, doigts vers +Z, dos en l'air. Unité : la paume fait 1."""
    s = Squelette(); D_ = [(x, z, e, a, b, c) for x, z, e, a, b, c in DOIGTS_M]; s.os('paume', None, (0, 0, 0), (0, 0, .9)); y = [(-.10), -2.0, -4.1, -6.5, -9.1]; p = 'paume'
    for i, z in enumerate(y): s.os(f'a{i + 1}', p, (0, 0, z), (0, 0, y[i + 1] if i < 4 else -9.9)); p = f'a{i + 1}'
    M = []; J = {}
    for i, (x, z, e, a, b, c) in enumerate(D_):
        Q = V3(x, 0, z); p = 'paume'; u = V3(-math.sin(e), 0, math.cos(e))
        for j, l in enumerate((a, b, c * 1.35)): s.os(f'd{i}{j + 1}', p, Q, Q + u * l); p = f'd{i}{j + 1}'; Q = Q + u * l
    T = [V3(.30, -.02, .22), V3(.70, -.05, .56), V3(.96, -.07, .96)]; T4 = T[2] + V3(.26, -.05, .62)
    for j in range(3): s.os(f't{j + 1}', 'paume' if j == 0 else f't{j}', T[j], (T + [T4])[j + 1])
    s.hh = 1.; s.H = 1.; s.ny = 1.; b = .026
    H3 = lambda O, u, w_=1.: (np.asarray(O, float), np.cross(V3(0, 1, 0), u), np.asarray(u, float), V3(0, 1, 0)); R0 = H3((0, 0, 0), V3(0, 0, 1.)); c1 = .030
    paume = [(-.24, -.16), (.22, -.16), (.31, .10), (.55, .27), (.56, .60), (.46, 1.00), (.17, .90), (.03, 1.10), (-.16, .92), (-.44, 1.03), (-.58, .64), (-.50, .33), (-.31, .12)]
    M += bombe('paume', paume, R0, NOIR, 'paume', .17, .62, None, .3, c1); haut = lancer_y([M[0]])
    # dos en plaques : une par doigt, et l'éclat gris du dessin
    for i, q in enumerate(([(-.56, .60), (-.40, .70), (-.18, .76), (-.20, 1.00), (-.46, 1.08), (-.62, .80)], [(-.17, .80), (0, .72), (.18, .80), (.20, 1.06), (0, 1.16), (-.18, 1.06)], [(.18, .76), (.40, .70), (.58, .58), (.62, .80), (.46, 1.06), (.20, 1.00)])): M += bombe('dos%d' % i, q, R0, CHARBON, 'paume', .06, .5, None, .3, c1 * .9, .12, dc=.02)
    M += bombe('dos4', [(-.20, -.12), (.20, -.12), (.34, .16), (.12, .24), (-.02, .12), (-.16, .26), (-.33, .16)], R0, CHARBON, 'paume', .06, .5, None, .3, c1 * .9, .12, dc=.02)
    M += plaque_y('ecl', [(-.50, .40), (-.34, .34), (-.26, .56), (-.44, .52)], haut, .014, GRIS, 'paume'); cx, cz, ke = 0., .47, .0031
    oe = lambda L_: [(cx + (a - 470) * ke, cz - (b - 616) * ke) for a, b in L_]
    for nom, L_, col, ep, lu in (('fond', [(352, 640), (392, 592), (455, 566), (520, 568), (590, 612), (545, 655), (480, 676), (400, 664)], SOMBRE, .040, None), ('oeilm', [(378, 624), (410, 596), (455, 578), (505, 580), (564, 612), (528, 640), (480, 656), (425, 648)], ROUGE, .055, .72), ('oeilm_f', [(470, 580), (481, 602), (481, 630), (470, 654), (459, 630), (459, 602)], FENTE, .068, None), ('cil0', [(356, 548), (404, 584), (386, 596)], ROUGE, .05, .6), ('cil1', [(490, 500), (500, 560), (482, 560)], ROUGE, .05, .6), ('cil2', [(526, 658), (544, 650), (566, 700)], ROUGE, .05, .6), ('cil3', [(446, 674), (464, 674), (452, 742)], ROUGE, .05, .6), ('cil4', [(336, 676), (384, 640), (396, 656)], ROUGE, .05, .6), ('cil5', [(556, 588), (606, 560), (570, 604)], ROUGE, .05, .6)): M += plaque_y(nom, oe(L_), haut, ep, col, 'paume', lueur=lu)
    # l'œil est dressé sur les phalanges, tourné vers celui qu'elle vient chercher
    qx = math.radians(64); C0, C1 = V3(0, .20, .47), V3(-.13, .84, .52); K = 1.6; Ro = np.array([[1, 0, 0], [0, math.cos(qx), -math.sin(qx)], [0, math.sin(qx), math.cos(qx)]])
    for m in M:
        if m.nom.startswith(('fond', 'oeilm', 'cil')): m.v = C1 + ((m.v - C0) * K) @ Ro.T; m.n = m.n @ Ro.T
    M += [facettes('socle', [C1 + Ro @ V3(x * K, y_, z * K) for x, z, y_ in ((-.44, 0, -.05), (-.22, .20, -.03), (.2, .22, -.03), (.46, .02, -.05), (.24, -.20, -.04), (-.24, -.18, -.04))] + [(-.40, .02, .20), (.40, .02, .20), (-.50, .02, .74), (.50, .02, .74), (-.30, .10, -.10), (.30, .10, -.10)], NOIR, 'paume')]; M.append(coque(M[-1], b))
    def ph(P, r, at, col, griffe=False, cour=0.):
        a, z = P; T_ = z - a; q = nz(np.cross(V3(0, 1, 0), T_)) * cour * r; m = tube('griffe', [a - T_ * .06, a + T_ * .26 + [0, r * .22, 0] + q, a + T_ * .60 + [0, r * .20, 0] + q * 1.2, z + [0, -.05, 0]], [(0, r * .80, r * .74), (.10, r * 1.0, r * .90), (.42, r * .70, r * .66), (.75, r * .32, r * .32), (1, .004, .004)], NOIR, at, n=6, anneaux=2, devant=(0, 1, 0)) if griffe else tube('ph', [a - T_ * .12, (a + z) / 2 + q + [0, r * .10, 0], z + T_ * .14], [(0, r * .62, r * .58), (.12, r * 1.0, r * .92), (.45, r * 1.06, r * .98), (.84, r * .94, r * .88), (1, r * .60, r * .55)], col, at, n=7, anneaux=2, devant=(0, 1, 0)); return [m, coque(m, b * 1.15)]
    for i, (x, z, e, a, b_, c) in enumerate(D_):
        Q = V3(x, 0, z); u = V3(-math.sin(e), 0, math.cos(e)); r = (.265, .215, .250)[i]; s_ = (1, 0, -1)[i]
        for j, l in enumerate((a, b_, c * 1.35)):
            M += ph((Q, Q + u * l), r * (1, .95, .92)[j], f'd{i}{j + 1}', (GRIS, CHARBON)[j % 2], j == 2, s_ * (.35, .25, .8)[j])
            if j: M.append(jointure(Q - u * r * .08, u, V3(0, 1, 0), r * (1.16, 1.12)[j - 1], .018, f'd{i}{j}'))
            Q = Q + u * l
    for j, (P, r) in enumerate((((T[0], T[1]), .18), ((T[1], T[2]), .165), ((T[2], T4), .15))):
        M += ph(P, r, f't{j + 1}', GRIS, j == 2, -.5)
        if j: u = nz(P[1] - P[0]); M.append(jointure(P[0] - u * r * .05, u, V3(0, 1, 0), r * 1.15, .016, f't{j}'))
    # le bras : une manche noire sans fin, épines et manchette crème
    N_ = ['a1', 'a2', 'a3', 'a4', 'a5']; m = tube('manche', [(0, 0, -.75), (0, 0, -9.9)], [(0, .30, .24), (.05, .40, .33), (.16, .34, .28), (.24, .40, .34), (.45, .36, .32), (.62, .44, .40), (.80, .42, .40), (1, .5, .48)], NOIR, N_, n=8, anneaux=16, devant=(0, 1, 0), dur=.25); M += [m, coque(m, b * 1.1)]
    CV = [(-.62, -.02), (-.50, -.62), (-.16, -1.02), (.12, -1.06), (.44, -.70), (.64, .06), (.30, -.36), (.04, -.52), (-.24, -.34)]
    for sg in (1, -1): M += bombe('chevron', CV if sg > 0 else [(-x, y + .08) for x, y in CV], R0, CREME, 'a1', .05, .5, None, .4, 0, .27 * sg)
    av = tube('poignet', [(0, 0, -1.0), (0, 0, .02)], [(0, .20, .16), (.6, .17, .13), (1, .24, .14)], CHARBON, ['a1', 'paume'], n=7, anneaux=4, devant=(0, 1, 0), dur=.10); M += [av, coque(av, b)]
    r = np.random.default_rng(6)
    for i in range(14):
        z = -1.7 - i * .56; an = r.uniform(0, 6.28); q = V3(math.cos(an), math.sin(an), 0); l = r.uniform(.9, 1.5); o = N_[min(4, int(np.searchsorted([1.0, 2.0, 4.1, 6.5], -z - .001)))]; o = 'a1' if z > -2 else 'a2' if z > -4.1 else 'a3' if z > -6.5 else 'a4'; e_ = meche('epine', [V3(0, 0, z) + q * .20, V3(0, 0, z + l * .4) + q * .46, V3(0, 0, z + l) + q * .72], [.03, .17, 0], NOIR if i % 3 else GRIS, o, .4, q, 4, 1, 5); M.append(e_)
        if i % 3: M.append(coque(e_, b * .8))
    return s, M, dict(nom='Main de Yiero', encre=NOIR)
DOIGTS_M = [(.31, .86, -.34, .52, .47, .92), (.0, .98, .0, .57, .52, 1.0), (-.31, .86, .34, .52, .47, .92)]
def lancer_y(M):
    """Comme lancer, vu de dessus : renvoie y(x, z)."""
    t = np.concatenate([m.v[m.f] for m in M]).astype('f4'); sc = rs.EmbreeScene(); _TM(sc, t)
    def f(x, z): o = np.stack([x, np.full(len(x), 3.), z], 1).astype('f4'); r = sc.run(o, np.tile(np.array([[0, -1, 0]], 'f4'), (len(x), 1)), np.full(len(x), 6., 'f4'), query='DISTANCE'); return np.where(r < 5.9, 3 - r, .1)
    return f
def _couche(m): m.v = m.v[:, [0, 2, 1]] * 1.; m.n = m.n[:, [0, 2, 1]] * 1.; m.f = m.f[:, ::-1]; return m  # face (x, y, z) → dessus (x, z, y)
def plaque_y(nom, poly, s_, ep, col, at, lueur=None): return [_couche(decoupe(nom, poly, s_, ep, col, at, .15, lueur=lueur))]
def oeil_y(nom, x, z, l, h, s_, at):
    r = oeil(nom, x, z, l, h, 0., lambda a, b: s_(a, b) + .02, at, .02, cils=True); return [_couche(m) for m in r]
def assemble(s, M, x, d):
    pleins = [m for m in M if not getattr(m, 'bord', False)]; M = pleins + [m for m in M if getattr(m, 'bord', False)]; n = sum(len(m.f) for m in pleins); trait.TriangleMesh = lambda sc, t: _TM(sc, t[:n]); assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, d, 2048, NOIR); trait.TriangleMesh = _TM
if __name__ == '__main__':
    D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'res', 'perso'); q = sys.argv[2:] or ['corps', 'main']
    if 'corps' in q: assemble(*fabrique(), os.path.join(D, 'yiero.glb'))
    if 'main' in q: assemble(*fabrique_main(), os.path.join(D, 'yiero_main.glb'))
