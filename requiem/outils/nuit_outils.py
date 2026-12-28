"""Atelier de la trousse « nuit » : tôles percées et cabossées, taches, chaînes, sculptures implicites, usure peinte sommet par sommet, ombre de contact."""
from mobilier import *
import sculpt as Sc
from scipy import sparse
from scipy.spatial import Delaunay, cKDTree
A3 = lambda *p: np.array(p, float)
C3 = lambda c: np.array(coul(c), float)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
fbm = lambda p, f=1., o=3, s=0: Sc.fbm(np.asarray(p, 'f4').reshape(-1, 3), f, o, s).astype(float)
NOIR, FER, ACIER, ROUILLE, BOUE, SANG, SANG_SEC = '#0d0c0f', '#4b4a50', '#8d9096', '#6e3a1e', '#4a3c2c', '#5a0a0c', '#34100d'
def melc(a, b, t): return a + (b - a) * np.asarray(t, float)[:, None]
_Forme = Forme
class Forme(_Forme):
    """Comme decor.Forme, sans biseau sur les toutes petites pièces."""
    def boite(s, c, t, mat='uni', col='#ffffff', b=.008, r=None, **k): return _Forme.boite(s, c, t, mat, col, b if min(t) > .0255 else 0, r, **k)
# ── maillages : arêtes vives gardées, uv propres, couleur et matière par fonction ──
def pose(F, v, f, mat='uni', col='#ffffff', n=None, angle=40, lueur=0, ech=1.):
    """col : couleur, tableau (n,3) ou fonction (p, n) ; mat : nom ou fonction (centre, normale) -> indices par face."""
    v, f = np.asarray(v, float), np.asarray(f, int).reshape(-1, 3); fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); l = np.linalg.norm(fn, axis=1); ok = l > 1e-11; f, fn, l = f[ok], fn[ok], l[ok]
    if not len(f): return F
    u_ = fn / l[:, None]; c = f.ravel(); k = np.arange(len(c)); axe = np.abs(u_).argmax(1)
    if n is None:
        _, w = np.unique(np.round(v, 5), axis=0, return_inverse=True); M_ = sparse.csr_matrix((np.ones(len(c)), (k, w.ravel()[c]))); q = (M_ @ M_.T).tocoo(); g = np.einsum('ij,ij->i', u_[q.row // 3], u_[q.col // 3]) > math.cos(R_(angle)); N = np.zeros((len(c), 3)); [np.add.at(N[:, i], q.row[g], fn[q.col[g] // 3, i]) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    else: N = np.asarray(n, float)[c]
    m = np.full(len(f), mat if isinstance(mat, (int, np.integer)) else M[mat]) if not callable(mat) else np.asarray(mat(v[f].mean(1), u_), int); a = np.repeat(axe, 3); K = np.concatenate([c[:, None], np.rint(N * 60), a[:, None], np.repeat(m, 3)[:, None]], 1); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); p, nn, a = v[c[ix]], N[ix], a[ix]; uv = np.where(a[:, None] == 0, p[:, [2, 1]], np.where(a[:, None] == 1, p[:, [0, 2]], p[:, [0, 1]])) * ech; cc = col(p, nn) if callable(col) else np.asarray(col)[c[ix]] if not isinstance(col, str) and np.ndim(col) == 2 else np.tile(C3(col), (len(p), 1)); t = inv.reshape(-1, 3); lu = np.asarray(lueur)[c[ix]] if np.ndim(lueur) else lueur
    for j in np.unique(m): q = t[m == j]; i, r = np.unique(q, return_inverse=True); F.brut(p[i], nn[i], uv[i], r.reshape(-1, 3), int(j), np.clip(cc[i], 0, 255), lu[i] if np.ndim(lu) else lu)
    return F
def dans(q, P):
    q = np.asarray(q, float); x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool)
    for (a, b), (c, d) in zip(q, np.roll(q, -1, 0)): k = (b > y) != (d > y); r ^= k & (x < (c - a) * (y - b) / (d - b if abs(d - b) > 1e-12 else 1e-12) + a)
    return r
def pasa(q, pas, ferme=True):
    """Rééchantillonne un contour (les sommets restent)."""
    q = np.asarray(q, float); o = []
    for a, b in zip(q, np.roll(q, -1, 0)) if ferme else zip(q[:-1], q[1:]): n = max(1, math.ceil(np.linalg.norm(b - a) / pas)); o += [a + (b - a) * i / n for i in range(n)]
    return np.array(o if ferme else o + [q[-1]])
def rond(q, r=.04, n=3):
    """Arrondit les coins d'un polygone."""
    q = np.asarray(q, float); o = []
    for i in range(len(q)):
        a, b, c = q[i - 1], q[i], q[(i + 1) % len(q)]; u, w = a - b, c - b; lu, lw = np.linalg.norm(u), np.linalg.norm(w); k = min(r, lu * .45, lw * .45); p0, p1 = b + u / lu * k, b + w / lw * k; o += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1 for t in np.linspace(0, 1, n + 1)]
    return np.array(o)
def cercle(c, r, a0=0, a1=2 * math.pi, n=16, bout=False): return [(c[0] + math.cos(a) * r, c[1] + math.sin(a) * r) for a in np.linspace(a0, a1, n + (1 if bout else 0), endpoint=bout)]
def decoupe(contour, trous=(), pas=.1, bord=None, plus=None):
    """Triangule un contour 2D percé. Rend points, triangles, boucles de bord."""
    bord = bord or pas * .7; B = [pasa(contour, bord)] + [pasa(t, bord) for t in trous]; S_ = np.concatenate(B); q = np.asarray(contour, float); lo, hi = q.min(0), q.max(0); h = pas * .87; g = np.array([(lo[0] + (i + .5 * (j % 2)) * pas, lo[1] + (j + .5) * h) for j in range(max(1, math.ceil((hi[1] - lo[1]) / h))) for i in range(math.ceil((hi[0] - lo[0]) / pas) + 1)]); g = g[dans(q, g)]
    for t in trous: g = g[~dans(t, g)]
    if plus is not None: plus = np.asarray(plus, float); plus = plus[dans(q, plus)]; plus = plus[cKDTree(S_).query(plus)[0] > pas * .12]; S2 = np.concatenate([S_, plus])
    else: S2 = S_
    if len(g): g = g[cKDTree(S2).query(g)[0] > pas * .55]
    P = np.concatenate([S2, g]); T = Delaunay(P, qhull_options='QJ Pp').simplices; c = P[T].mean(1); k = dans(q, c)
    for t in trous: k &= ~dans(t, c)
    T = T[k]; a = np.cross(np.c_[P[T[:, 1]] - P[T[:, 0]], np.zeros(len(T))], np.c_[P[T[:, 2]] - P[T[:, 0]], np.zeros(len(T))])[:, 2]; T = np.where(a[:, None] < 0, T[:, ::-1], T)[np.abs(a) > 1e-8]; L, k = [], 0
    for b in B: L.append(np.arange(k, k + len(b))); k += len(b)
    return P, T, L
def nf(f, P, vers, e=.004):
    P = np.asarray(P, float); n = np.cross(f(P + [e, 0]) - f(P - [e, 0]), f(P + [0, e]) - f(P - [0, e])); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); return n * np.where(n @ np.asarray(vers, float) < 0, -1, 1)[:, None]
def tole(F, contour, trous, f, vers, pas=.11, col='#ffffff', mat='metal_peint', ep=0., bord='#1a191d', dedans=None, plus=None, angle=38, recto=True):
    """Tôle : contour et trous 2D, f(P2) -> P3, vers : dehors. ep : rebord ; dedans : dict(ep, mat, col, pas) habillage intérieur."""
    if recto:
        P, T, L = decoupe(contour, trous, pas, plus=plus); V = f(P); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T[:, ::-1] if (fn @ np.asarray(vers, float)).sum() < 0 else T; pose(F, V, T, mat, col, angle=angle)
        if ep:
            N = nf(f, P, vers)
            for l in L: a, b = V[l], V[l] - N[l] * ep; m = len(l); i = np.arange(m); j = (i + 1) % m; pose(F, np.concatenate([a, b]), np.concatenate([np.c_[i, j, j + m], np.c_[i, j + m, i + m]]), 'metal_peint' if isinstance(mat, str) and mat != 'verre' else mat, bord, angle=30)
    if dedans:
        d = dict(ep=.04, mat='plastique', col='#6a665e', pas=.22, contour=contour, trous=trous); d.update(dedans); P, T, _ = decoupe(d['contour'], d['trous'], d['pas']); V = f(P) - nf(f, P, vers) * d['ep']; fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T[:, ::-1] if (fn @ np.asarray(vers, float)).sum() > 0 else T; pose(F, V, T, d['mat'], d['col'])
    return F
def vitre(F, contour, f, vers, ep=.012, pas=.3, col='#c8d4d0'): P, T, _ = decoupe(contour, (), pas); V = f(P) - nf(f, P, vers) * ep; return pose(F, V, T, VERRE, col, angle=60)
def ruban(F, f, pts, w, vers, col=NOIR, mat='uni', off=.0016, pas=.07, ferme=False, lueur=0):
    """Joint, éraflure, baguette plate qui épouse la tôle."""
    P = pasa(pts, pas, ferme); P = np.vstack([P, P[:1]]) if ferme else P; V = f(P); N = nf(f, P, vers); T = np.gradient(V, axis=0)
    if ferme: T[0] = T[-1] = V[1] - V[-2]
    B = np.cross(N, T); B /= np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-12); w = np.broadcast_to(np.asarray(w, float), len(V))[:, None] / 2; a, b = V + B * w + N * off, V - B * w + N * off; m = len(V); i = np.arange(m - 1); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=1))]; return F.brut(np.concatenate([a, b]), np.concatenate([N, N]), np.concatenate([np.c_[u, np.zeros(m)], np.c_[u, w[:, 0] * 2]]), np.concatenate([np.c_[i, i + m, i + m + 1], np.c_[i, i + m + 1, i + 1]]), mat, col, lueur)
def tache(F, f, c, r, vers, col=(ROUILLE, '#3a2016'), mat='metal', graine=0, n=11, off=.0014, coule=0., dents=.35):
    """Tache irrégulière plaquée (rouille, boue, sang) : couleurs (bord, centre) ; coule : bavure vers le bas (m)."""
    q = np.random.default_rng(graine); r = np.broadcast_to(np.asarray(r, float), 2); a = np.arange(n) / n * 2 * math.pi; k = 1 + dents * (.55 * np.sin(a * 2 + q.uniform(0, 6.3)) + .5 * np.sin(a * 3 + q.uniform(0, 6.3)) + (.45 if n < 20 else .3) * np.sin(a * 5 + q.uniform(0, 6.3)) + q.uniform(-.13, .13, n) * (1 if n < 20 else .35)); P = np.stack([np.cos(a) * k * r[0], np.sin(a) * k * r[1]], 1)
    if coule:  # coulures fines, goutte au bout
        for i in range(int(np.clip(r[0] * 45, 2, 6))):
            x = c[0] + r[0] * q.uniform(-.68, .68); y0 = c[1] - r[1] * .45; l = r[1] * .5 + coule * q.uniform(.25, 1) ** 1.3; w = float(np.clip(r[0] * .13, .0014, .008)) * q.uniform(.6, 1.2); yy = y0 - l * np.array([0, .3, .55, .8, .93, 1.]); xx = x + w * .5 * np.cumsum(q.uniform(-.6, .6, 6)); d = nuance(col[1], q.uniform(.9, 1.5)); ruban(F, f, np.c_[xx, yy], w * np.array([1.5, 1., .85, .9, 1.35, .3]), vers, d, mat, off * 1.2, 9.)
    Q = np.concatenate([[(0, 0)], P * q.uniform(.5, .74, n)[:, None], P]) + c; V = f(Q) + nf(f, Q, vers) * np.r_[[off * 1.6], np.full(n, off * 1.4), np.full(n, off * .5)][:, None]; i = np.arange(n); j = (i + 1) % n; T = np.concatenate([np.c_[np.zeros(n, int), 1 + i, 1 + j], np.c_[1 + i, 1 + n + i, 1 + n + j], np.c_[1 + i, 1 + n + j, 1 + j]]); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); T = T[:, ::-1] if (fn @ np.asarray(vers, float)).sum() < 0 else T; e, d = C3(col[0]), C3(col[1]); cc = np.concatenate([[d], np.array([mel(d, e, .3 + .4 * q.random()) for _ in range(n)]), np.array([nuance(e, q.uniform(.75, 1.2)) for _ in range(n)])]); return pose(F, V, T, mat, cc, n=nf(f, Q, vers))
plan_y = lambda y=0.: lambda P: np.stack([P[:, 0], np.full(len(P), y), P[:, 1]], 1)
plan_z = lambda z=0.: lambda P: np.stack([P[:, 0], P[:, 1], np.full(len(P), z)], 1)
def flaque_(F, c, r, col=('#4a0b0c', '#2a0606'), graine=0, mat='encre', y=.004, n=44, dents=.24): return tache(F, plan_y(y), c, r, (0, 1, 0), col, mat, graine, n, dents=dents)
def eclab(F, f, c, r, vers, k=14, col=('#4a100e', '#2c0a09'), graine=0, mat='uni', t=.02):
    """Gouttes éparpillées autour de c."""
    q = np.random.default_rng(graine)
    for i in range(k): a, d = q.uniform(0, 6.28), r * q.random() ** .7; tache(F, f, (c[0] + math.cos(a) * d, c[1] + math.sin(a) * d), t * q.uniform(.3, 1.3), vers, col, mat, graine * 31 + i, 6, off=.002)
    return F
# ── peintures ──
def peinture(base, rouille=.3, sale=.5, bas=.25, haut=.95, graine=0, ecaille=.1, boue=BOUE):
    """Peinture fatiguée : décolorée, coulures, boue au bas, rouille diffuse. base : couleur ou fonction (p) -> (n,3)."""
    def g(p, n):
        C = base(p) if callable(base) else np.tile(C3(base), (len(p), 1)); a = fbm(p, 1.1, 3, graine); b = fbm(p, 7, 2, graine + 9); C = C * (1 + ecaille * a + .07 * b)[:, None]; co = fbm(p * [7, .7, 7], 1., 2, graine + 4); C = melc(C, C * .55, ss(.25, .75, co) * sale * (1 - np.abs(n[:, 1])))
        r = ss(.42, .75, fbm(p, 2.3, 3, graine + 21) + .35 * rouille + .25 * ss(.6, .3, p[:, 1])) * rouille * 2; C = melc(C, np.where((b > 0)[:, None], C3('#7a4526'), C3('#4a2716')), np.clip(r, 0, .9)); m = ss(haut, bas, p[:, 1] + .30 * fbm(p, 2.7, 3, graine + 5)) * sale; return melc(C, C3(boue) * (1 + .25 * b)[:, None], np.clip(m * 1.35, 0, .92))
    return g
def use(base, f=9., amp=.16, sombre=None, seuil=.3, graine=0):
    """Couleur nuancée avec zones plus sombres (bois, cuir, tissu, plastique)."""
    def g(p, n): b = fbm(p, f, 3, graine); C = C3(base) * (1 + amp * b)[:, None]; return melc(C, C3(sombre or nuance(base, .45)), ss(seuil, seuil + .45, fbm(p, f * .35, 3, graine + 3)) * .8)
    return g
def tachee(fonc, zones, col=SANG_SEC, f=14., graine=0):
    """Ajoute du sang : zones = [(centre, rayon, force)]."""
    def g(p, n):
        C = fonc(p, n) if callable(fonc) else np.tile(C3(fonc), (len(p), 1)); b = fbm(p, f, 3, graine + 40); k = np.zeros(len(p))
        for c, r, w in zones: k = np.maximum(k, ss(1.15, .55, np.linalg.norm((p - A3(*c)) / np.asarray(r, float), axis=1) + .35 * b) * w)
        return melc(C, C3(col) * (1 + .5 * b)[:, None], np.clip(k, 0, 1))
    return g
def salit(F, haut=.5, col=BOUE, force=.6, graine=0, amp=.12, bas=0.):
    """Passe finale de saleté sur tout ce qui n'est ni vitre ni lumière."""
    for i in range(len(F.V)):
        x = F.X[i]
        if x[0, 0] == VERRE or x[:, 1].max() > 5: continue
        p = F.V[i]; b = fbm(p, 6, 3, graine); C = F.C[i][:, :3] * (1 + amp * b)[:, None]; k = ss(haut, bas, p[:, 1] + .35 * haut * fbm(p, 4, 2, graine + 2)) * force; F.C[i][:, :3] = np.clip(melc(C, C3(col) * (1 + .3 * b)[:, None], k), 0, 255)
    return F
# ── volumes sculptés ──
def sculpte(F, sdf, lo, hi, pas, tris, col, mat='uni', garde=1, lueur=0, ech=1.):
    q = Sc.sculpte('x', lambda p: sdf(p).astype('f4'), lo, hi, pas, tris, None, None, garde=garde); return pose(F, q.v, q.f, mat, col, n=q.n, lueur=lueur, ech=ech)
def rebord(F, c, r, t, n=16, axe='y', m=6, **k):
    """Tore."""
    a = np.linspace(0, 2 * math.pi, n + 1); P = {'y': lambda: np.stack([np.cos(a) * r, 0 * a, np.sin(a) * r], 1), 'x': lambda: np.stack([0 * a, np.cos(a) * r, np.sin(a) * r], 1), 'z': lambda: np.stack([np.cos(a) * r, np.sin(a) * r, 0 * a], 1)}[axe]() + A3(*c); return anneau(F, P, t, m, **k)
def anneau(F, P, r, m=6, mat='metal', col=FER, lueur=0):
    """Tube fermé (premier point = dernier)."""
    P = np.asarray(P, float)[:-1]; n = len(P); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); c = P.mean(0); w = np.cross(P - c, T).sum(0); w /= np.linalg.norm(w) + 1e-12; X = np.cross(T, w); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-12; Y = np.cross(T, X); a = np.arange(m + 1) / m * 2 * math.pi; N = np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None]; r = np.broadcast_to(np.asarray(r, float), n); V = P[:, None] + N * r[:, None, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, N = np.concatenate([V, V[:1]]), np.concatenate([N, N[:1]]); u = np.stack(np.broadcast_arrays(a[None] * r.max(), np.r_[L, L[-1] + np.linalg.norm(P[0] - P[-1])][:, None]), -1); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij'); p = (i * (m + 1) + j).ravel(); q = p + m + 1; return F.brut(V.reshape(-1, 3), N.reshape(-1, 3), u.reshape(-1, 2), np.concatenate([np.c_[p, p + 1, q + 1], np.c_[p, q + 1, q]]), mat, col, lueur)
def maillon(F, c, d, l=.06, e=.009, tour=0., mat='metal', col=FER, n=10, m=5, ouvert=0):
    """Maillon ovale centré en c, allongé selon d, tourné autour de d."""
    d = np.asarray(d, float); d /= np.linalg.norm(d); x = np.cross(d, (0, 1., 0) if abs(d[1]) < .9 else (1., 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); w = x * math.cos(tour) + y * math.sin(tour); L, W = l / 2, l * .32; a = np.linspace(0, 2 * math.pi, n + 1); sq = lambda t: np.sign(t) * np.abs(t) ** .75; P = np.asarray(c, float) + np.outer(sq(np.cos(a)) * L, d) + np.outer(sq(np.sin(a)) * W, w)
    return F.tube(P[1 + ouvert:], e, m, mat, col) if ouvert else anneau(F, P, e, m, mat, col)
def chaine(F, pts, l=.06, e=.009, col=FER, mat='metal', n=10, m=5, graine=0, rouille=.4):
    """Chaîne dont les maillons suivent la courbe lissée pts."""
    q = np.random.default_rng(graine); P = Sc.courbe(pts, 200); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; pas = l - 2.3 * e; k = max(2, round(s[-1] / pas)); X = np.stack([np.interp(np.linspace(0, s[-1], k + 1), s, P[:, i]) for i in range(3)], 1)
    for i in range(k): maillon(F, (X[i] + X[i + 1]) / 2, X[i + 1] - X[i], l, e, (i % 2) * math.pi / 2 + q.uniform(-.25, .25), mat, mel(nuance(col, q.uniform(.8, 1.15)), ROUILLE, rouille * q.random()), n, m)
    return F
def cadenas(F, c, r=None, t=.09, col='#6a5a34', ouvert=0):
    """Gros cadenas : corps de largeur t, anse vers le haut, face +z."""
    with F.la(c, r):
        F.boite((0, 0, 0), (t, t * .82, t * .36), 'metal', col, t * .09); F.boite((0, -t * .02, t * .18), (t * .8, t * .62, t * .03), 'metal', nuance(col, .72), t * .015); F.cyl((0, -t * .02, t * .19), (0, -t * .02, t * .215), t * .13, n=12, mat='metal', col=nuance(col, 1.2)); F.boite((0, -t * .05, t * .217), (t * .035, t * .13, t * .008), 'uni', NOIR, 0); [F.cyl((x * t * .4, y * t * .3, t * .18), (x * t * .4, y * t * .3, t * .205), t * .04, n=6, mat='metal', col=nuance(col, .6)) for x in (-1, 1) for y in (-1, 1)]
        h = t * .38; an = np.linspace(0, math.pi, 9); P = [(h * .8, t * .36, 0)] + [(math.cos(a) * h * .8, t * .62 + math.sin(a) * h * .8, 0) for a in an] + [(-h * .8, t * (.36 if not ouvert else .56), 0)]
        with F.la((h * .8, 0, 0), (0, 70 if ouvert else 0, 0)):
            with F.la((-h * .8, t * .16 if ouvert else 0, 0)): F.tube(P, t * .075, 7, 'metal', '#7d7f86')
    return F
def rouleau(F, a, b, r, mat='tissu', col='#cfc6b4', spire='#a89f8c', n=14):
    F.cyl(a, b, r, n=n, mat=mat, col=col); a, b = A3(*a), A3(*b); d = (b - a) / np.linalg.norm(b - a); x = np.cross(d, (0, 1., 0) if abs(d[1]) < .9 else (1., 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); [F.tube([p + s * d * .0015 + (x * math.cos(t) + y * math.sin(t)) * r * (.15 + .82 * t / 15.7) for t in np.linspace(0, 15.7, 34)], r * .02, 3, 'uni', spire) for p, s in ((a, -1), (b, 1))]; return F
# ── roues ──
def pneu_(F, R, L, r, col='#1b1a1d', paves=26, sculp=.010, n=26, rang=(-1, 1)):
    """Pneu centré à l'origine, axe x. R : rayon dehors, L : largeur, r : rayon de jante."""
    h = L / 2; e = R - r; k = R - sculp
    with F.la((0, 0, 0), (0, 0, -90)): F.tour((0, 0, 0), [(r, -h * .62), (r + e * .12, -h * .86), (r + e * .45, -h), (r + e * .72, -h * .96), (k - .004, -h * .80), (k, -h * .62), (k, h * .62), (k - .004, h * .80), (r + e * .72, h * .96), (r + e * .45, h), (r + e * .12, h * .86), (r, h * .62)], n, 'plastique', col, dur=62)
    q = np.random.default_rng(3); w = 2 * math.pi * R / max(paves, 1)
    for i in range(paves):
        for j, c in enumerate(rang):
            a = (i + .5 * (j % 2)) / paves * 2 * math.pi
            with F.la((0, 0, 0), (math.degrees(a), 0, 0)): F.boite((c * h * (.5 if len(rang) == 2 else .62), R - sculp * .5, 0), (h * (.86 if len(rang) == 2 else .52), sculp * 1.5, w * .62), 'plastique', nuance(col, q.uniform(.85, 1.3)), 0, (0, 14 * (1 if j % 2 else -1), 0), sauf='y-')
    return F
# ── sièges ──
def assise(F, p, l=.5, pr=.5, h=.62, col='#4c4a44', mat='moquette', r=None, dossier=16, tete=1, base=.28, n=3, sang=None, epais=.13, fin=1):
    """Siège : p = centre du dessus de l'assise ; regarde +z."""
    with F.la(p, r):
        c1 = nuance(col, .8); coussin(F, (0, -epais / 2, 0), (l, epais, pr), mat, col, .3, n); [F.boite((s * l * .47, -epais / 2 - .005, 0), (.05, epais * .9, pr * .94), 'moquette', c1, .02 * fin) for s in (-1, 1)]
        base and F.boite((0, -epais - base / 2, 0), (l * .86, base, pr * .8), 'metal_peint', '#26252a', .01)
        with F.la((0, -.04, -pr / 2 + .04), (-dossier, 0, 0)):
            coussin(F, (0, h / 2, -.03), (l * .96, h, .13), mat, col, .3, n); [F.boite((s * l * .45, h * .46, -.025), (.05, h * .8, .135), 'moquette', c1, .02 * fin) for s in (-1, 1)]; F.boite((0, h * .48, -.105), (l * .84, h * .82, .02), 'plastique', '#2b2a2e', .006)
            if tete: [F.cyl((s * .06, h - .02, -.03), (s * .06, h + .07, -.03), .007, n=5, mat='metal', col=ACIER, bouts=False) for s in (-1, 1)]; coussin(F, (0, h + .13, -.03), (l * .52, .15, .10), mat, col, .4, n)
            if sang: [tache(F, plan_z(.040), (x * l, y * h), (a * l, b * h), (0, 0, 1), ('#4a0f0d', '#230707'), 'uni', g, 13, .004, coule=.12) for x, y, a, b, g in sang]
    return F
# ── ombre de contact, déclaration ──
def ombre(ob, sol=True, force=.42):
    """Cuit l'ombre de contact dans l'objet (canal alpha) et un peu dans sa couleur (visible sous la lampe)."""
    from cuisson import _ao; g = ob['g']; op = g['f'][g['x'][g['f'][:, 0], 0] != VERRE]; a = _ao(g['v'], g['n'], op, sol); a[g['x'][:, 0] == VERRE] = 1; g['ao'] = a; k = np.where(g['x'][:, 1] > 5, 1., 1 - force + force * a); g['c'][:, :3] *= k[:, None]; return ob
OBJ = {}
def obj(*noms, sol=True, solide=None, portee=60., force=.42, **o):
    """Déclare un objet de la trousse ; plusieurs noms : la fonction reçoit le numéro de la variante."""
    def d(f):
        for i, n in enumerate(noms): OBJ[n] = dict(f=(lambda i=i: f(i)) if len(noms) > 1 else f, sol=sol, solide=solide, portee=portee, force=force)
        return f
    return d
def trousse(nom, noms=None, **k):
    """Fabrique et cuit la trousse (petite pièce vide autour, jamais affichée)."""
    m = Monde(nom, 6, couches=('normal',), volume=(2., 1.5)); m.zone('a', (-6, 0, -6), (6, 3, 6)); m.sol(-6, -6, 6, 6, 0, 'beton', '#8a8a92'); m.plafond(-6, -6, 6, 6, 3.); [m.mur(a, b, 3.) for a, b in (((-6, 6), (-6, -6)), ((-6, -6), (6, -6)), ((6, -6), (6, 6)), ((6, 6), (-6, 6)))]; m.lampe((0, 2.7, 0), force=2.); L = []
    for n, d in OBJ.items():
        if noms and n not in noms: continue
        F = d['f'](); m.objet(n, F, d['solide'], True, False, d['portee']); o = m.objets[n]; o['garde'] = True; ombre(o, d['sol'], d['force']); g = o['g']; L.append((n, len(g['f']), len(g['v']) * 32 + len(g['f']) * 6, g['v'].min(0), g['v'].max(0)))
    m.repere('depart', (0, 0, 0), 0); m.cuire(**k); return L
def balaye(F, prof, x0, x1, nx=1, mat='plastique', col='#2a292e', bouts=True, angle=38, f=None, ferme=True, axe='x', lueur=0):
    """Profil [(z, y)…] tiré le long de x (ou [(x, y)…] le long de z si axe='z'), déformé par f(V)."""
    q = np.asarray(prof, float); m = len(q); X = np.linspace(x0, x1, nx + 1); V = np.concatenate([np.c_[np.full(m, x), q[:, 1], q[:, 0]] if axe == 'x' else np.c_[q[:, 0], q[:, 1], np.full(m, x)] for x in X]); T = []; a = sum(q[i][0] * q[(i + 1) % m][1] - q[(i + 1) % m][0] * q[i][1] for i in range(m)) * (1 if axe == 'x' else -1)
    for k in range(nx):
        for i in range(m if ferme else m - 1): j = (i + 1) % m; p, r, s, t = k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i; T += [(p, s, r), (p, t, s)] if a < 0 else [(p, r, s), (p, s, t)]
    if bouts and ferme:
        from decor import _oreilles
        for k, sg in ((0, -1), (nx, 1)):
            for t in _oreilles(q): t = t if (sg > 0) == (a < 0 if axe == 'x' else a < 0) else t[::-1]; T.append(tuple(k * m + i for i in t))
    V = f(V) if f else V; return pose(F, V, T, mat, col, angle=angle, lueur=lueur)
def fissure(F, f, c, r, vers, graine=0, k=7, col='#cfd6d8', w=.0022, off=.002):
    """Étoile d'impact dans une vitre."""
    q = np.random.default_rng(graine); A = np.sort(q.uniform(0, 6.28, k))
    for a in A:
        P = [np.asarray(c, float)]; L = r * q.uniform(.35, 1); n = 4
        for _ in range(n): a += q.uniform(-.35, .35); P.append(P[-1] + np.array([math.cos(a), math.sin(a)]) * L / n)
        ruban(F, f, P, np.linspace(w, w * .3, len(pasa(P, .07, False))), vers, col, 'uni', off)
    for e in (.18, .34): ruban(F, f, [(c[0] + math.cos(a) * r * e * q.uniform(.8, 1.2), c[1] + math.sin(a) * r * e * q.uniform(.8, 1.2)) for a in A[:-2]], w * .6, vers, col, 'uni', off)
    return F
def passage(F, z, y, r, y0, x0, x1, col='#19181b', n=12):
    """Passage de roue : voûte et joue intérieure."""
    A = arche_(z, y, r, y0, n); m = len(A); sg = 1 if x1 > x0 else -1; V = [(x, b, a) for x in (x0, x1) for a, b in A] + [(x0, y0, z)]; T = [t for i in range(m - 1) for t in ((i, i + 1, i + 1 + m), (i, i + 1 + m, i + m))] + [(2 * m, i, i + 1) for i in range(m - 1)]; return pose(F, V, T, 'metal_peint', use(col, 5, .3, BOUE))
def arche_(z, y, r, y0, n=9): a = math.asin(np.clip((y0 - y) / r, -1, 1)); return cercle((z, y), r, math.pi - a, a, n, True)
def plaque(F, c, r=None, l=.50, h=.11, col='#b5ad90', txt='AB 471 NX'):
    """Plaque d'immatriculation rouillée : caractères en relief plat."""
    G = {'A': '0111 1001 1111 1001 1001', 'B': '1110 1001 1110 1001 1110', 'N': '1001 1101 1011 1001 1001', 'X': '1001 0110 0110 0110 1001', 'L': '1000 1000 1000 1000 1111', 'K': '1001 1010 1100 1010 1001', '0': '0110 1001 1001 1001 0110', '1': '0010 0110 0010 0010 0111', '4': '1001 1001 1111 0001 0001', '7': '1111 0001 0010 0100 0100', '3': '1110 0001 0110 0001 1110', '9': '0111 1001 0111 0001 1110', '5': '1111 1000 1110 0001 1110', '6': '0110 1000 1110 1001 0110', '2': '1110 0001 0110 1000 1111'}
    with F.la(c, r):
        F.boite((0, 0, 0), (l, h, .008), 'metal', col, .003); w = l * .92 / len(txt); q = h * .62 / 5; u = w * .78 / 4
        for i, k in enumerate(txt):
            for j, li in enumerate(G.get(k, '').split()):
                e = [m for m in range(4) if li[m] == '1']
                while e: a = e.pop(0); b = a; b = [b := e.pop(0) for _ in range(len(e)) if e and e[0] == b + 1][-1] if e and e[0] == a + 1 else a; F.quad(*[(-l * .46 + i * w + x * u, h * .31 - y * q, .0048) for x, y in ((a, j + 1), (b + 1, j + 1), (b + 1, j), (a, j))], 'uni', '#1c1a1c')
        tache(F, plan_z(.0055), (l * .3, -h * .2), (.06, .03), (0, 0, 1), graine=5, off=.0008); tache(F, plan_z(.0055), (-l * .42, h * .25), (.03, .025), (0, 0, 1), graine=6, off=.0008)
    return F
