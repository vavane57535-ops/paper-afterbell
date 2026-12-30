"""Calque : des formes relevées point par point sur le dessin (en pixels), gonflées en vrais volumes fermés.
De face, le contour et les traits sont ceux du dessin ; l'épaisseur vient d'un gonflage lisse (équation de Poisson), donc ni arête parasite ni trou."""
from uniformes import *
from scipy.spatial import Delaunay
import scipy.sparse as sp, scipy.sparse.linalg as spl
class Repere:
    """Pixels du dessin -> mètres : x0 (pixel de l'axe du corps), y0 (pixel de la hauteur h0), k mètres par pixel."""
    def __init__(s, x0, y0, h0, k): s.x0, s.y0, s.h0, s.k = x0, y0, h0, k
    def __call__(s, p): p = np.asarray(p, float); return np.stack([(p[..., 0] - s.x0) * s.k, s.h0 - (p[..., 1] - s.y0) * s.k], -1)
def tour(P, pas=6., ferme=True):
    """Courbe lisse entre les points ; un point (x, y, 1) est une pointe franche. Échantillonnée tous les `pas` pixels."""
    P = [tuple(q) if len(q) > 2 else (*q, 0) for q in P]; i0 = next((i for i, q in enumerate(P) if q[2]), 0) if ferme else 0; P = P[i0:] + P[:i0] + ([P[i0]] if ferme else []); S, q = [], [P[0]]
    for a in P[1:]:
        q.append(a)
        if a[2]: S.append(q); q = [a]
    if len(q) > 1: S.append(q)
    o = []
    for q in S: A = np.array([[a[0], a[1], 0] for a in q], float); L = np.linalg.norm(np.diff(A, axis=0), axis=1).sum(); n = max(2, int(round(L / pas)) + 1); f = spline(A, n * 6)[:, :2]; D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; u = np.linspace(0, D[-1], n); o.append(np.stack([np.interp(u, D, f[:, i]) for i in (0, 1)], 1)[:-1])
    if not ferme: o.append(np.array([P[-1][:2]], float))
    return np.concatenate(o)
def dans(q, p):
    a, b = p, np.roll(p, -1, 0); x, y = q[:, :1], q[:, 1:]; c = (a[:, 1] > y) != (b[:, 1] > y); d = np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]); return ((c & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / d + a[:, 0])).sum(1) % 2) == 1
def ecart(q, p):
    a, b = p, np.roll(p, -1, 0); d = b - a; t = np.clip(((q[:, None] - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-9), 0, 1); return np.linalg.norm(q[:, None] - a - d * t[..., None], axis=-1).min(1)
def maille(p, pas):
    """Triangule l'intérieur du contour p avec des points réguliers ; renvoie sommets (le bord d'abord), faces, gonflage en pixels."""
    mn, mx = p.min(0), p.max(0); Y = np.arange(mn[1] + pas * .5, mx[1], pas * .866); g = np.concatenate([np.stack([np.arange(mn[0] + (i % 2) * pas / 2, mx[0], pas), np.full(len(np.arange(mn[0] + (i % 2) * pas / 2, mx[0], pas)), y)], 1) for i, y in enumerate(Y)]); g = g[dans(g, p)]; g = g[ecart(g, p) > pas * .5] if len(g) else g
    q = np.concatenate([p, g]); T = Delaunay(q + np.random.default_rng(1).uniform(-1e-5, 1e-5, q.shape)).simplices; f = T[dans(q[T].mean(1), p)]; a, b, c = q[f[:, 0]], q[f[:, 1]], q[f[:, 2]]; ar = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); f = np.where(ar[:, None] < 0, f[:, ::-1], f); ok = np.abs(ar) > 1e-2; f, ar = f[ok], np.abs(ar[ok]) / 2
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); bord = np.zeros(len(q), bool); bord[u[n == 1].ravel()] = True; bord[:len(p)] = True
    I, J, W = [], [], []
    for k in range(3): i, j, o = f[:, k], f[:, (k + 1) % 3], f[:, (k + 2) % 3]; x, y = q[i] - q[o], q[j] - q[o]; ct = (x * y).sum(1) / np.maximum(np.abs(x[:, 0] * y[:, 1] - x[:, 1] * y[:, 0]), 1e-6); ct = np.clip(ct, .02, 10) / 2; I += [i, j]; J += [j, i]; W += [ct, ct]
    n = len(q); A = sp.coo_matrix((np.concatenate(W), (np.concatenate(I), np.concatenate(J))), (n, n)).tocsr(); L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; m = np.bincount(f.ravel(), np.repeat(ar / 3, 3), n); it = np.flatnonzero(~bord); h = np.zeros(n)
    if len(it): h[it] = np.sqrt(4 * np.maximum(spl.spsolve(L[it][:, it].tocsc(), m[it]), 0))
    return q, f, h, bord
def souple(p, R, z, bouts, pere='tete', **reg):
    """Pointes souples : bouts = [(nom, (x, y) base, (x, y) bout, rayon)] en pixels ; deux os chacune. Renvoie l'attache."""
    B = []
    for nom, a, b, r in bouts: P = [np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t for t in (0, .5, 1)]; X = [V3(*R(q), z(*R(q))) for q in P]; B.append((p.chaine('m_' + nom, X, 2, pere, **{**dict(raide=125, amorti=8, max=.32, poids=.35), **reg}), X[0][:2], X[2][:2], r * R.k))
    noms = [pere] + [o for b in B for o in b[0]]
    def W(v):
        w = np.zeros((len(v), len(noms)))
        for i, (_, a, b, r) in enumerate(B): d = b - a; L = np.linalg.norm(d); d = d / L; q = v[:, :2] - a; t = q @ d / L; l = np.abs(q @ [-d[1], d[0]]); k = ss(.0, .8, t) * (1 - ss(r * .7, r * 1.3, l)) * (1 - ss(1.15, 1.6, t)); b1 = ss(.45, 1., t); w[:, 1 + 2 * i] = k * (1 - b1); w[:, 2 + 2 * i] = k * b1
        s = w.sum(1); w[:, 0] = np.maximum(1 - s, 0) + 1e-9; return w
    return Libre(noms, W)
def coussin(nom, poly, R, z, col, att, av=1., ar=1., hav=9., har=9., pas=12., bordpas=None, traits=(), dos=None, formes=(), enc=ENCRE, bord=9., mince=None, **k):
    """Volume gonflé. z(x, y) : nappe médiane ; av, ar : aplatissement devant / derrière ; hav, har : épaisseur maximale (m). traits = [(points, mm)], formes = [(points, couleur)] devant ; dos : idem derrière (traits). bord : trait du contour (mm). mince(x, y) : amincit par endroits."""
    p = tour(poly, bordpas or pas * .8); q, f, h, B = maille(p, pas); X = R(q); Z = z(X[:, 0], X[:, 1]); H = h * R.k * (mince(X[:, 0], X[:, 1]) if mince else 1.); mou = lambda t, m: m * np.tanh(t / m); n = len(q); a, b = Z + mou(H * av, hav), Z - mou(H * ar, har); v = np.concatenate([np.column_stack([X, a]), np.column_stack([X, b])]); F_ = np.concatenate([f[:, ::-1], f + n])
    mn, mx = q.min(0), q.max(0); s = mx - mn; u = (q - mn) / s; uv = np.concatenate([u * [.5, 1], u * [.5, 1] + [.5, 0]]); ff = np.cross(v[F_[:, 1]] - v[F_[:, 0]], v[F_[:, 2]] - v[F_[:, 0]]); F_ = F_[:, ::-1] if ff[:len(f), 2].sum() < 0 else F_
    def dess(c):
        c.fond(col)
        for o, TT in ((0, traits), (.5, dos if dos is not None else ())):
            K = lambda L: [((x - mn[0]) / s[0] * .5 + o, (y - mn[1]) / s[1]) for x, y in L]; c.c.save(); x0 = c.P((o, 0))[0]; c.c.clipRect(skia.Rect.MakeXYWH(x0 - (6 if not o else 0), c.y - 8, c.w / 2 + 6, c.h + 16))
            if not o:
                for P, cc in formes: c.forme(K(tour(P, 3)), cc)
            if bord: c.ligne(K(np.vstack([p, p[:1]])), bord)
            for t in TT: P, e = t[:2]; c.trait(K(tour(P, 3, False)), e, None, t[2] if len(t) > 2 else (.55, 1, 1, .45), lisse=False)
            c.c.restore()
    m = Morceau(nom, v, F_, None, uv, (2 * s[0] * R.k, s[1] * R.k), dess, att, a=(0, 1), **k); return m
def coque(cx, cy, cz, rx, ry, rz, k=.93, mx=1.2):
    """Dôme lisse sur lequel on pose les nappes de cheveux."""
    return lambda x, y: cz + rz * np.cos(np.pi / 2 * k * np.minimum(np.sqrt(((np.asarray(x) - cx) / rx) ** 2 + ((np.asarray(y) - cy) / ry) ** 2 + 1e-9), mx))
PLAT = .72
def visage_plat(p, peau, joue=.02, env=2.3, cou=(.050, .056)):
    """Tête au visage peu bombé : les traits du dessin restent lisibles jusqu'au bord."""
    t = boule('tete', p.Hc, p.R, peau, 'tete', n=28, m=17, deforme=lambda d: np.stack([1 + joue * np.exp(-((d[:, 1] + .25) / .35) ** 2), np.ones(len(d)), np.where(d[:, 2] > 0, np.maximum(d[:, 2], .02) ** (PLAT - 1), 1.)], 1)); t.face = (env, p.Hc[1] + p.R[1], p.R[1] * 2); p.plus(t)
    p.plus(tuyau('cou', [(0, p.ny + .05, -.01), (0, p.sy - .06, -.012)], [(0, cou[0], cou[0] * .96), (1, cou[1], cou[1] * .92)], peau, ['tete', 'cou', 'torse'], n=12, anneaux=4, plume=.5)); return t
def sur_visage(p, R, env=2.3):
    """Pixels du dessin -> coordonnées (0..1) du visage animé."""
    def f(q): x, y = R(q); d = (y - p.Hc[1]) / p.R[1]; a = x / p.R[0]; dz = math.sqrt(max(.02, 1 - a * a - d * d)); z = p.Hc[2] + p.R[2] * dz ** PLAT; return float(.5 + math.atan2(x, max(z - p.s.P['tete'][2] + .05 * p.s.hh, 1e-4)) / env), float((p.Hc[1] + p.R[1] - y) / (2 * p.R[1]))
    return f
