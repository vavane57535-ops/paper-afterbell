"""Atelier de sculpture : volumes implicites -> maillage -> dépliage -> textures cuites -> squelette -> GLB.
Repère : Y vers le haut, personnage tourné vers +Z, sa gauche en +X. Unités : mètres."""
import numpy as np, json, struct, io, math
from numba import njit, prange
from skimage import measure
from scipy import ndimage, sparse
from scipy.spatial import cKDTree
import fast_simplification, xatlas, embreex.rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from PIL import Image
F = np.float32
V = lambda *a: np.array(a, dtype=F)
# ───────────── volumes ─────────────
def ell(p, c, r):
    q = p - V(*c); r = V(*r); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1) + 1e-9
    return k0 * (k0 - 1) / k1
def cap(p, a, b, ra, rb=None):
    a, b = V(*a), V(*b); rb = ra if rb is None else rb; ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - a - h[..., None] * ab, axis=-1) - (ra + (rb - ra) * h)
def box(p, c, h, r=0., rot=None):
    q = p - V(*c)
    if rot is not None: q = q @ np.asarray(rot, F)
    q = np.abs(q) - (V(*h) - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
def tore(p, c, R, r, axe=1, sq=(1, 1, 1)):
    q = (p - V(*c)) / V(*sq); a = [0, 1, 2]; a.remove(axe); return np.hypot(np.hypot(q[..., a[0]], q[..., a[1]]) - R, q[..., axe]) - r
def tube(p, pts, rad, n=14):
    """Tube à rayon variable le long d'une courbe lisse."""
    P, R = courbe(pts, n), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rad)), rad); d = None
    for i in range(n - 1): e = cap(p, P[i], P[i + 1], R[i], R[i + 1]); d = e if d is None else np.minimum(d, e)
    return d
def U(a, b, k=0.):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6
def moins(a, b, k=0.):
    return -U(-a, b, k)
def inter(a, b, k=0.): return -U(-a, -b, k)
def rotx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], F)
def roty(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], F)
def rotz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], F)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    a, b = np.asarray(a, F), np.asarray(b, F); t = np.asarray(t, F)
    return a + (b - a) * (t[..., None] if a.ndim or b.ndim else t)
def hexa(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], F)
def courbe(pts, n):
    """Catmull-Rom passant par tous les points."""
    P = np.asarray(pts, float); m = len(P)
    if m == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for t in np.linspace(0, m - 1 - 1e-6, n):
        i = int(t); f = t - i; a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)
# ───────────── bruit ─────────────
@njit(cache=True, parallel=True, fastmath=True)
def _bruit(p, s):
    n = p.shape[0]; o = np.empty(n, np.float32)
    def h(x, y, z):
        v = (x * 374761393 + y * 668265263 + z * 2147483647 + s * 144665) & 0xffffffff; v = ((v ^ (v >> 13)) * 1274126177) & 0xffffffff; v = v ^ (v >> 16); return (v & 0xffff) / 32767.5 - 1.
    for i in prange(n):
        x, y, z = p[i, 0], p[i, 1], p[i, 2]; X, Y, Z = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); fx, fy, fz = x - X, y - Y, z - Z
        u, v, w = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10), fz * fz * fz * (fz * (fz * 6 - 15) + 10); r = 0.
        for a in range(2):
            for b in range(2):
                for c in range(2): r += h(X + a, Y + b, Z + c) * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
        o[i] = r
    return o
def bruit(p, f=1., s=0):
    q = np.ascontiguousarray((p * f).reshape(-1, 3).astype(F)); return _bruit(q, s).reshape(p.shape[:-1])
def fbm(p, f=1., o=4, s=0): return sum(bruit(p, f * 2 ** i, s + i) * .5 ** i for i in range(o)) / 1.8
def crete(p, f=1., s=0, o=2):
    """Plis : crêtes arrondies, creux fins."""
    return sum((1 - np.abs(bruit(p, f * 2 ** i, s + i)) * 2) * .5 ** i for i in range(o)) / 1.5
# ───────────── pièces ─────────────
class Piece:
    def __init__(s, nom, v, f, peint, att=None, os=None, n=None, ao=1.): s.nom, s.v, s.f, s.peint, s.att, s.os, s.n, s.ao = nom, np.asarray(v, F), np.asarray(f, np.int32), peint, att, os, n, ao
def sculpte(nom, sdf, lo, hi, pas, tris, peint, os, lisse=0, ao=1., garde=1):
    """Volume -> maillage réduit, normales prises sur le volume fin."""
    lo, hi = np.array(lo, F), np.array(hi, F); n = np.ceil((hi - lo) / pas).astype(int) + 1; ax = [lo[i] + np.arange(n[i], dtype=F) * pas for i in range(3)]; vol = np.empty(n, F)
    for i in range(0, n[0], 24): g = np.stack(np.meshgrid(ax[0][i:i + 24], ax[1], ax[2], indexing='ij'), -1); vol[i:i + 24] = sdf(g.reshape(-1, 3)).reshape(g.shape[:3])
    v, f, _, _ = measure.marching_cubes(vol, 0, spacing=(pas,) * 3); v = (v + lo).astype(F); f = f[:, ::-1].astype(np.int32)
    if garde:
        g = sparse.coo_matrix((np.ones(len(f) * 3), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(len(v),) * 2); nc, lab = sparse.csgraph.connected_components(g, False); t = np.bincount(lab); ok = t[lab] > max(30, t.max() * .004); f = f[ok[f].all(1)]; ix = np.cumsum(ok) - 1; v = v[ok]; f = ix[f].astype(np.int32)
    if len(f) > tris: v, f = fast_simplification.simplify(v, f, target_reduction=1 - tris / len(f), agg=4); v = v.astype(F); f = f.astype(np.int32)
    e = pas * .75; N = np.stack([sdf(v + V(*(e * np.eye(3)[i]))) - sdf(v - V(*(e * np.eye(3)[i]))) for i in range(3)], -1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; sens = np.einsum('ij,ij->i', np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), N[f[:, 0]]); f = f if sens.sum() > 0 else f[:, ::-1]; s = Piece(nom, v, f, peint, None, os, N, ao); s.sdf = sdf; s.eps = e; return s
def meche(pts, w, ep=.35, n=10, c=8, haut=(0, 1, 0), pointe=1., creux=0., tors=0., profil=None, aigu=.55):
    """Mèche / ruban / corne : section en lentille qui s'affine le long d'une courbe. Rend (sommets, faces, attributs t et u)."""
    P = courbe(pts, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); h = np.asarray(haut, float); v, at = [], []; t = np.linspace(0, 1, n); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    k = np.interp(t, np.linspace(0, 1, len(profil)), profil) if profil is not None else (1 - t ** (1.6 * pointe)) * (.72 + .55 * np.sin(np.pi * np.minimum(1, t * 1.5 + .12)))
    k = np.maximum(k, .02); B = None
    for i in range(n):
        b = np.cross(T[i], h) if B is None else B - T[i] * (B @ T[i]); b /= np.linalg.norm(b) + 1e-9; B = b; nn = np.cross(b, T[i]); a = tors * t[i]; b, nn = b * math.cos(a) + nn * math.sin(a), nn * math.cos(a) - b * math.sin(a)
        for j in range(c):
            q = 2 * math.pi * j / c; x = math.cos(q); y = math.sin(q); y = math.copysign(abs(y) ** (1 / aigu) if aigu < 1 else abs(y), y); y = y - creux * (1 - x * x)
            v.append(P[i] + b * x * w * k[i] + nn * y * w * k[i] * ep); at.append((t[i], j / c, L, w))
    f = []
    for i in range(n - 1):
        for j in range(c): a, b, d, e = i * c + j, i * c + (j + 1) % c, (i + 1) * c + j, (i + 1) * c + (j + 1) % c; f += [(a, d, b), (b, d, e)]
    v.append(P[0]); at.append((0, 0, L, w)); v.append(P[-1] + T[-1] * w * .05); at.append((1, 0, L, w)); m = len(v)
    for j in range(c): f += [(m - 2, j, (j + 1) % c), (m - 1, (n - 1) * c + (j + 1) % c, (n - 1) * c + j)]
    v, f = np.array(v, F), np.array(f, np.int32); s = np.einsum('ij,ij->i', np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), v[f].mean(1) - v.mean(0)).sum()
    return v, (f if s > 0 else f[:, ::-1]), np.array(at, F)
def assemble(nom, morceaux, peint, os, ao=1.):
    """Plusieurs mèches (v, f, att[, os]) en une pièce ; os par morceau possible."""
    v, f, a, o, n0 = [], [], [], [], 0
    for m in morceaux: v.append(m[0]); f.append(m[1] + n0); a.append(m[2]); o.append(m[3] if len(m) > 3 else None); n0 += len(m[0])
    p = Piece(nom, np.vstack(v), np.vstack(f), peint, np.vstack(a), os, None, ao); p.os_m = [(len(x), y) for x, y in zip(v, o)] if any(x is not None for x in o) else None; return p
def normales(v, f):
    n = np.zeros_like(v); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for i in range(3): np.add.at(n, f[:, i], c)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
# ───────────── squelette et poids ─────────────
class Squelette:
    def __init__(s): s.n, s.pere, s.pos, s.bout = [], [], [], []
    def os(s, nom, pere, pos, bout): s.n.append(nom); s.pere.append(s.n.index(pere) if pere else -1); s.pos.append(np.array(pos, float)); s.bout.append(np.array(bout, float)); return nom
    def i(s, n): return s.n.index(n)
def poids(sk, v, f, noms, dur=.035, lisse=6):
    ix = [sk.i(n) for n in noms]; D = np.stack([cap(v, sk.pos[i], sk.bout[i], 0.) for i in ix], 1)
    hj = sk.pos[sk.i('bassin')][1] if 'bassin' in sk.n else 0
    for j, n in enumerate(noms):  # pas de mélange gauche / droite
        if n.split('_')[0] in ('cuisse', 'jambe', 'pied', 'orteil'): D[:, j] += .5 * np.clip((hj - .07 - v[:, 1]) / .04, 0, 1) * ((v[:, 0] < 0) if n.endswith('_G') else (v[:, 0] > 0))
        if n[-1] in 'GD' and n[-2:] not in ('_G', '_D'): pass
        if n.endswith('_G'): D[:, j] += np.maximum(-v[:, 0], 0) * 3
        if n.endswith('_D'): D[:, j] += np.maximum(v[:, 0], 0) * 3
    W = np.exp(-(D - D.min(1, keepdims=True)) / dur)
    if lisse and len(f):
        e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); u, inv = np.unique(np.round(v, 5), axis=0, return_inverse=True); inv = inv.ravel(); e = inv[e]; m = len(u); A = sparse.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(m, m)).tocsr(); A.data[:] = 1; d = np.maximum(np.asarray(A.sum(1)).ravel(), 1); Wu = np.zeros((m, W.shape[1])); Wu[inv] = W / W.sum(1, keepdims=True)
        for _ in range(lisse): Wu = Wu * .4 + (A @ Wu) / d[:, None] * .6
        W = Wu[inv]
    full = np.zeros((len(v), len(sk.n))); full[:, ix] = W / W.sum(1, keepdims=True); return full
def chaine(sk, v, noms):
    """Poids en chaîne (cheveux, queues, pans) : chaque sommet suit les deux os les plus proches."""
    return poids(sk, v, np.zeros((0, 3), int), noms, .02, 0)
# ───────────── cuisson ─────────────
@njit(cache=True)
def _raster(uv, f, n, tri, bar):
    for t in range(f.shape[0]):
        a, b, c = uv[f[t, 0]], uv[f[t, 1]], uv[f[t, 2]]; x0, x1 = max(int(min(a[0], b[0], c[0]) - 1), 0), min(int(max(a[0], b[0], c[0]) + 2), n - 1); y0, y1 = max(int(min(a[1], b[1], c[1]) - 1), 0), min(int(max(a[1], b[1], c[1]) + 2), n - 1)
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; w1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d; w2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2
                if w0 > -.02 and w1 > -.02 and w2 > -.02: tri[y, x] = t; bar[y, x, 0] = w0; bar[y, x, 1] = w1; bar[y, x, 2] = w2
def occlusion(v, n, scene, rayons=96, portee=.35, seed=0):
    r = np.random.default_rng(seed); m = len(v); acc = np.zeros(m); d0 = r.normal(size=(rayons, 3)); d0 /= np.linalg.norm(d0, axis=1, keepdims=True)
    for d in d0:
        s = np.einsum('ij,j->i', n, d); D = np.where(s[:, None] < 0, d - 2 * s[:, None] * n, d); D = D + n * .6; D /= np.linalg.norm(D, axis=1, keepdims=True); t = scene.run((v + n * .004).astype(F), D.astype(F), query='DISTANCE'); acc += np.clip(t / portee, 0, 1) ** .6
    return acc / rayons
def cuit(pieces, sk, taille=1024, sol=True, visage=None):
    v, f, n, uva, W, pid = [], [], [], [], [], []; k = 0; att = []
    for i, p in enumerate(pieces):
        N = p.n if p.n is not None else normales(p.v, p.f); v.append(p.v); f.append(p.f + k); n.append(N); pid += [i] * len(p.v); att.append(p.att if p.att is not None else np.zeros((len(p.v), 4), F)); k += len(p.v)
        if getattr(p, 'os_m', None):
            w = []; j = 0
            for c, o in p.os_m: w.append((chaine if len(o or p.os) > 1 else poids)(sk, p.v[j:j + c], o or p.os) if len(o or p.os) > 1 else poids(sk, p.v[j:j + c], np.zeros((0, 3), int), o or p.os, .03, 0)); j += c
            W.append(np.vstack(w))
        elif callable(p.os): W.append(p.os(sk, p.v, p.f))
        else: W.append(poids(sk, p.v, p.f, p.os) if len(p.os) > 1 else poids(sk, p.v, p.f, p.os, .03, 0))
    v, f, n, W, pid, att = np.vstack(v), np.vstack(f), np.vstack(n).astype(F), np.vstack(W), np.array(pid), np.vstack(att)
    at = xatlas.Atlas(); at.add_mesh(v, f.astype(np.uint32), n); po = xatlas.PackOptions(); po.resolution = taille; po.padding = 3; po.bilinear = True; po.rotate_charts = True; co = xatlas.ChartOptions(); co.max_iterations = 2; at.generate(co, po, False); vm, nf, uv = at[0]
    # taille réelle de l'atlas
    f2 = nf.astype(np.int32); v2, n2, W2, pid2, att2 = v[vm], n[vm], W[vm], pid[vm], att[vm]; uv = uv * taille
    tri = np.full((taille, taille), -1, np.int32); bar = np.zeros((taille, taille, 3), F); _raster(uv.astype(np.float64), f2, taille, tri, bar); m = tri >= 0; T = f2[tri[m]]; B = bar[m]; P = np.einsum('ijk,ij->ik', v2[T], B); Nl = np.einsum('ijk,ij->ik', n2[T], B); Nl /= np.linalg.norm(Nl, axis=1, keepdims=True) + 1e-9; A = np.einsum('ijk,ij->ik', att2[T], B); pi = pid2[T[:, 0]]
    # repère tangent par triangle, comme le fait le rendu
    a, b, c = v2[f2[:, 0]], v2[f2[:, 1]], v2[f2[:, 2]]; ua, ub, uc = uv[f2[:, 0]], uv[f2[:, 1]], uv[f2[:, 2]]; d1, d2 = ub - ua, uc - ua; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]; Tg = ((b - a) * d2[:, 1:2] - (c - a) * d1[:, 1:2]) / det; Bt = ((c - a) * d1[:, 0:1] - (b - a) * d2[:, 0:1]) / det
    tt = tri[m]; Tx = Tg[tt]; Tx = Tx - Nl * np.einsum('ij,ij->i', Tx, Nl)[:, None]; Tx /= np.linalg.norm(Tx, axis=1, keepdims=True) + 1e-9; By = Bt[tt]; By = By - Nl * np.einsum('ij,ij->i', By, Nl)[:, None]; By /= np.linalg.norm(By, axis=1, keepdims=True) + 1e-9
    col, orm, nrm = np.zeros((len(P), 3), F), np.zeros((len(P), 3), F), np.zeros((len(P), 3), F)
    for i, p in enumerate(pieces):
        s = pi == i
        if not s.any(): continue
        q, NN, AA = P[s].astype(F), Nl[s].astype(F), A[s]; Nd = NN
        if hasattr(p, 'sdf'):  # relief fin du volume
            for _ in range(2): q = q - NN * np.clip(p.sdf(q), -.006, .006)[:, None]
            e = p.eps * .6; Nd = np.stack([p.sdf(q + V(*(e * np.eye(3)[j]))) - p.sdf(q - V(*(e * np.eye(3)[j]))) for j in range(3)], -1); Nd /= np.linalg.norm(Nd, axis=1, keepdims=True) + 1e-9
        R = p.peint(q, NN, AA); col[s] = R[0]; orm[s, 0] = 1; orm[s, 1] = R[1]; orm[s, 2] = R[2] if len(R) > 2 else 0
        if len(R) > 3 and R[3] is not None:  # relief peint
            e = 7e-4; hx = p.peint(q + Tx[s].astype(F) * e, NN, AA)[3] - R[3]; hy = p.peint(q + By[s].astype(F) * e, NN, AA)[3] - R[3]; Nd = Nd - (Tx[s] * (hx / e)[:, None] + By[s] * (hy / e)[:, None])
        nrm[s] = np.stack([np.einsum('ij,ij->i', Nd, Tx[s]), np.einsum('ij,ij->i', Nd, By[s]), np.maximum(np.einsum('ij,ij->i', Nd, NN), .15)], -1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    # occlusion ambiante, cuite en couleur douce
    vs, fs = v, f
    if sol: q = len(vs); vs = np.vstack([vs, [[-2, 0, -2], [2, 0, -2], [2, 0, 2], [-2, 0, 2]]]).astype(F); fs = np.vstack([fs, [[q, q + 2, q + 1], [q, q + 3, q + 2]]])
    sc = rs.EmbreeScene(); TriangleMesh(sc, vs[fs].astype(F)); ao_v = occlusion(v2, n2, sc); ao = np.einsum('ij,ij->i', ao_v[T], B); ao = np.clip(ao, 0, 1); orm[:, 0] = ao
    def image(x, fond):
        im = np.zeros((taille, taille, x.shape[1]), F); im[m] = x; i = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True); return im[tuple(i)]
    I = lambda x: Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)); C, O, Nn = I(image(col, 0)), I(image(orm, 1)), I(image(nrm * .5 + .5, 0))
    return dict(v=v2, n=n2, uv=uv / taille, f=f2, W=W2, C=C, O=O, N=Nn, pid=pid2, noms=[p.nom for p in pieces])
def glb(chemin, M, sk, extra=None, uv1=None, q=88):
    J = np.argsort(-M['W'], 1)[:, :4]; w = np.take_along_axis(M['W'], J, 1); w /= w.sum(1, keepdims=True); buf = bytearray(); bv, acc = [], []
    def vue(b, cible=None):
        while len(buf) % 4: buf.append(0)
        bv.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(b), **({'target': cible} if cible else {})}); buf.extend(b); return len(bv) - 1
    def ac(a, ct, ty, cible=34962, mm=False, norm=False):
        d = {'bufferView': vue(a.tobytes(), cible), 'componentType': ct, 'count': len(a), 'type': ty}
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        acc.append(d); return len(acc) - 1
    at = {'POSITION': ac(M['v'].astype('<f4'), 5126, 'VEC3', mm=True), 'NORMAL': ac(np.pad(np.round(M['n'] * 127).astype(np.int8), ((0, 0), (0, 1))), 5120, 'VEC3', norm=True), 'TEXCOORD_0': ac(M['uv'].astype('<f4'), 5126, 'VEC2'), 'JOINTS_0': ac(J.astype(np.uint8), 5121, 'VEC4')}
    bv[acc[at['NORMAL']]['bufferView']]['byteStride'] = 4; wq = np.round(w * 255).astype(int); wq[:, 0] += 255 - wq.sum(1); at['WEIGHTS_0'] = ac(wq.astype(np.uint8), 5121, 'VEC4', norm=True)
    if uv1 is not None: at['TEXCOORD_1'] = ac(uv1.astype('<f4'), 5126, 'VEC2')
    ind = ac(M['f'].astype('<u2' if len(M['v']) < 65536 else '<u4').ravel(), 5123 if len(M['v']) < 65536 else 5125, 'SCALAR', 34963); im = []
    for k, (qq, sans) in (('C', (q, False)), ('N', (92, False)), ('O', (85, False))): b = io.BytesIO(); M[k].save(b, 'WEBP', quality=qq, method=6); im.append({'bufferView': vue(b.getvalue()), 'mimeType': 'image/webp'})
    n = len(sk.n); nodes = [{'name': sk.n[i], 'translation': (sk.pos[i] - (sk.pos[sk.pere[i]] if sk.pere[i] >= 0 else 0)).tolist(), 'extras': {'bout': [round(float(x), 5) for x in sk.bout[i] - sk.pos[i]]}} for i in range(n)]
    for i in range(n):
        if sk.pere[i] >= 0: nodes[sk.pere[i]].setdefault('children', []).append(i)
    inv = np.tile(np.eye(4, dtype='<f4'), (n, 1, 1)); inv[:, 3, :3] = -np.array(sk.pos); ib = ac(inv.reshape(n, 16), 5126, 'MAT4', None); nodes.append({'name': 'corps', 'mesh': 0, 'skin': 0}); rac = [i for i in range(n) if sk.pere[i] < 0] + [n]
    tx = lambda i: {'index': i}
    js = {'asset': {'version': '2.0', 'generator': 'atelier'}, 'extensionsUsed': ['EXT_texture_webp'], 'scene': 0, 'scenes': [{'nodes': rac}], 'nodes': nodes, 'meshes': [{'primitives': [{'attributes': at, 'indices': ind, 'material': 0}]}], 'skins': [{'joints': list(range(n)), 'inverseBindMatrices': ib}], 'materials': [{'pbrMetallicRoughness': {'baseColorTexture': tx(0), 'metallicRoughnessTexture': tx(2)}, 'normalTexture': tx(1), 'occlusionTexture': tx(2)}], 'textures': [{'extensions': {'EXT_texture_webp': {'source': i}}, 'sampler': 0} for i in range(3)], 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}], 'images': im, 'bufferViews': bv, 'accessors': acc, 'buffers': [{'byteLength': 0}], 'extras': extra or {}}
    while len(buf) % 4: buf.append(0)
    js['buffers'][0]['byteLength'] = len(buf); j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(chemin, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
