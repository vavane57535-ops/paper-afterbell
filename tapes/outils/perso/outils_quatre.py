"""Outils communs à simon, lysia, usayuko et daniel : on relève un contour sur le dessin, on le gonfle et on le galbe autour de la tête.
Les ateliers communs (trait, patrons…) sont lus dans requiem/outils, sans jamais y écrire."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(ICI, '..', '..', '..', 'requiem', 'outils'))
from patrons import *
from trait import _cub
from lysia import Libre, natte, noeud, le_long  # versions de requiem/outils
from scipy.spatial import Delaunay
import scipy.sparse as sp, scipy.sparse.linalg as spl
_tuyau = tuyau
def tuyau(nom, P, cles, peint, att, n=20, anneaux=None, net=.35, **k):
    """Comme trait.tuyau, sans anneaux presque confondus (ils laissaient des lignes sombres sur le tissu)."""
    c = np.array([list(q) + [0] * (5 - len(q)) for q in cles], float); ts = c[:, 0]; N = anneaux or max(len(c) * 3, 8); g = np.linspace(0, 1, N); g = g[np.abs(g[:, None] - ts).min(1) > .45 / max(N - 1, 1)]; u = np.unique(np.r_[ts, g]); tab = [np.interp(u, ts, c[:, i]) * net + _cub(u, ts, c[:, i]) * (1 - net) for i in range(1, 5)]; return _tuyau(nom, P, [tuple(q) for q in np.stack([u, *tab], 1)], peint, att, n=n, anneaux=2, net=1., **k)
class _Path:
    """Point dans un polygone (parité des croisements)."""
    def __init__(s, B): s.B = np.asarray(B, float)
    def contains_points(s, Q):
        Q = np.asarray(Q, float); A, C = s.B, np.roll(s.B, -1, 0); x, y = Q[:, :1], Q[:, 1:2]; t = (A[:, 1] > y) != (C[:, 1] > y); d = np.where(C[:, 1] == A[:, 1], 1e-12, C[:, 1] - A[:, 1]); return ((t & (x < (C[:, 0] - A[:, 0]) * (y - A[:, 1]) / d + A[:, 0])).sum(1) % 2) == 1
def releve(cx, cy, k, C):
    """Pixels du dessin -> mètres dans le plan de face ; (cx, cy) tombe sur le centre C de la tête."""
    return lambda P: np.array([(C[0] + (x - cx) * k, C[1] - (y - cy) * k) for x, y in P])
def bord(P, pas, lisse=True, vif=42):
    """Contour fermé rééchantillonné : courbe entre les points, angles vifs gardés."""
    P = np.asarray(P, float); n = len(P); a = nz(P - np.roll(P, 1, 0)); b = nz(np.roll(P, -1, 0) - P); vifs = [i for i in range(n) if np.degrees(np.arccos(np.clip((a[i] * b[i]).sum(), -1, 1))) > vif]
    if not vifs: vifs = [0]
    out = []
    for q, i in enumerate(vifs):
        j = vifs[(q + 1) % len(vifs)]; m = (j - i) % n or n; S = P[[(i + r) % n for r in range(m + 1)]]; L = np.linalg.norm(np.diff(S, axis=0), axis=1).sum(); N = max(2, int(math.ceil(L / pas)) + 1); r = spline(np.c_[S, np.zeros(len(S))], N, 0. if lisse else 1.)[:, :2]; out.append(r[:-1])
    return np.concatenate(out)
def pointes(B, pa, K, pas, g):
    """Points sur la bissectrice des angles aigus : sans eux, le bout des mèches serait plat et avalé par le contour."""
    a, b = nz(np.roll(B, 1, 0) - B), nz(np.roll(B, -1, 0) - B); o = []
    for p, u, v in zip(B, a, b):
        if u @ v > .15:
            for k in (.45, .9, 1.4, 2., 2.7):
                q = p + nz(u + v) * k * pas
                if pa.contains_points(q[None])[0] and K.query(q)[0] > pas * .07 and (not len(g) or np.linalg.norm(g - q, axis=1).min() > pas * .45): o.append(q)
    return np.array(o).reshape(-1, 2)
def gonfle(Q, t, nb):
    """Bosse lisse sur un contour (équation de Poisson) : demi-cercle sur une bande, sans crête ni pli ; nb premiers points = bord."""
    n = len(Q); K = sp.lil_matrix((n, n)); I, J, V = [], [], []; b = np.zeros(n)
    for a, u, w in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        p, q, r = Q[t[:, a]], Q[t[:, u]], Q[t[:, w]]; e, f = q - p, r - p; cr = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]) + 1e-12; ct = np.clip((e * f).sum(1) / cr, -3, 12) / 2; i, j = t[:, u], t[:, w]; I += [i, j, i, j]; J += [j, i, i, j]; V += [-ct, -ct, ct, ct]; np.add.at(b, t[:, a], cr / 6)
    K = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (n, n)); h = np.zeros(n); d = np.arange(nb, n)
    if len(d): h[d] = spl.spsolve(K[d][:, d].tocsc() + 1e-9 * sp.eye(len(d)).tocsc(), b[d])
    return np.sqrt(2 * np.maximum(h, 0))
def galbe(nom, P, z0, T, peint, att, pas=.020, larg=None, dos=.45, lisse=True, vif=42, arete=0., plat=.85, **k):
    """Mèche ou pièce relevée sur le dessin : contour P (x, y), gonflé d'une épaisseur T, posé sur la surface z0(x, y). peint reçoit une toile en (x, y) réduits : utilise .plan pour convertir."""
    B = bord(P, pas * .8, lisse, vif); pa = _Path(B); mn, mx = B.min(0), B.max(0); g = np.array([(x + (j % 2) * pas / 2, y) for j, y in enumerate(np.arange(mn[1], mx[1], pas * .87)) for x in np.arange(mn[0], mx[0], pas)]); A = np.concatenate([B, (B + np.roll(B, -1, 0)) / 2]); K = cKDTree(np.concatenate([B * (1 - u) + np.roll(B, -1, 0) * u for u in (0, .25, .5, .75)]))
    g = g[pa.contains_points(g)]; g = g[K.query(g)[0] > pas * .55] if len(g) else g; g = np.concatenate([g.reshape(-1, 2), pointes(B, pa, K, pas, g)]); Q = np.concatenate([B, g]); t = Delaunay(Q).simplices; t = t[pa.contains_points(Q[t].mean(1))]; a_, b_ = Q[t[:, 1]] - Q[t[:, 0]], Q[t[:, 2]] - Q[t[:, 0]]; ar = a_[:, 0] * b_[:, 1] - a_[:, 1] * b_[:, 0]; t = np.where((ar < 0)[:, None], t[:, ::-1], t); t = t[np.abs(ar) > 1e-9]
    d = K.query(Q)[0]; d[:len(B)] = 0; W = larg or max(d.max(), 1e-6); u = np.clip(d / W, 0, 1); s_ = gonfle(Q, t, len(B)) * plat; e = (1 - arete) * T * s_ / np.sqrt(s_ ** 2 + T * T) * 1.15 + arete * T * u; z = np.asarray(z0(Q[:, 0], Q[:, 1]), float); v = np.concatenate([np.c_[Q, z + e], np.c_[Q, z - e * dos]]); f = np.concatenate([t, t[:, ::-1] + len(Q)]); s = mx - mn; uv = np.tile((Q - mn) / s, (2, 1)); uv[:, 1] = 1 - uv[:, 1]
    m = Morceau(nom, v, f, norm_l(v, f), uv, tuple(s), peint, att, a=(0, 1), **k); m.n = lisse_n(norm_l(v, f), t, len(Q), len(B)); return m
def lisse_n(n, t, q, nb, tours=3):
    """Normales adoucies face par face : le bord des mèches ne fripe plus."""
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); A = sp.coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(q, q)).tocsr(); A.data[:] = 1; A = A + 1.5 * sp.eye(q); o = []
    for g in (n[:q], n[q:]):
        for _ in range(tours): g = nz(A @ g)
        o.append(g)
    return np.concatenate(o)
def plan(P, D=None):
    """Convertit des points du dessin en coordonnées de la toile d'une pièce faite par galbe (contour P, en mètres)."""
    mn, mx = np.asarray(P, float).min(0), np.asarray(P, float).max(0); return lambda Q: [((x - mn[0]) / (mx[0] - mn[0]), 1 - (y - mn[1]) / (mx[1] - mn[1])) for x, y in (D(Q) if D else Q)]
def casque(C, a, b, c, bas=-9., pente=1.):
    """Surface du crâne vue de face, prolongée en arrière au-delà du contour."""
    def f(x, y):
        r = np.sqrt(((x - C[0]) / a) ** 2 + ((y - C[1]) / b) ** 2); r0 = .86; z = np.where(r < r0, np.sqrt(np.maximum(1 - r * r, 0)), math.sqrt(1 - r0 * r0) - (r - r0) * r0 / math.sqrt(1 - r0 * r0) * .62 * pente); return C[2] + c * np.maximum(z, bas)
    return f
def tete_ronde(Hc, R, peau, menton=0., joue=.03, n=32, m=22, pointu=0., bas=.97):
    """Tête du dessin : ovale large ; menton > 0 : bas plus carré ; pointu > 0 : mâchoire qui se resserre."""
    def de(d):
        y = d[:, 1]; b = np.clip(-y / .7, 0, 1); q = 2 + 1.6 * menton * b; e = (np.abs(np.hypot(d[:, 0], d[:, 2])) ** q + np.abs(y) ** q + 1e-9) ** (-1 / q); w = 1 - pointu * np.clip((-y - .10) / .8, 0, 1) ** 1.2; return np.stack([w * e * (1 + joue * np.exp(-((y + .25) / .35) ** 2)), np.where(y < 0, bas, 1.) * e, (.5 + .5 * w) * e * (1 - .05 * np.maximum(d[:, 2], 0) ** 4)], 1)
    t = boule('tete', Hc, R, peau, 'tete', n=n, m=m, deforme=de, ao=1.6); t.face = (2.3, Hc[1] + R[1], R[1] * 2); return t
# ───────────── visage relevé sur le dessin ─────────────
def vers_visage(s, t, D):
    """Points du dessin -> (u, v) du visage animé, lus sur la vraie surface de la tête vue de face."""
    sc = rs.EmbreeScene(); TriangleMesh(sc, t.v[t.f].astype('f4')); z0 = s.P['tete'][2] - .05 * s.hh
    def f(P):
        q = D(P); C = q.mean(0) * 0 + [0, t.face[1] - t.face[2] / 2]; o = []
        for x, y in q:
            for k in np.linspace(1, .5, 26):
                a, b = C + (np.array([x, y]) - C) * k; h = float(sc.run(np.array([[a, b, 1.]], 'f4'), np.array([[0, 0, -1.]], 'f4'), query='DISTANCE')[0])
                if h < 5: break
            o.append((round(.5 + math.atan2(a, max(1. - h - z0, 1e-4)) / t.face[0], 4), round((t.face[1] - b) / t.face[2], 4)))
        return o
    return f
def fin(P, n=26, net=0.): return [tuple(map(float, q[:2])) for q in spline(np.array([[*p, 0.] for p in P], float), n, net)]
def oeil_trace(U, haut, bas, eh, eb, c, pup=(), masque=(), fond=(), dans=(), sur=(), ph=(.4, 1, 1, .5), pb=(.4, 1, 1, .5), pend=0):
    """haut, bas : paupières (points du dessin, de gauche à droite). Les autres : dict(p=points, col=, l=épaisseur, h=1 si ça suit la paupière, lisse=1)."""
    def g(q): q = dict(q); li = q.pop('lisse', 0); q['p'] = U(fin(q['p'], 22) if li else q['p']); return q
    return dict(haut=U(fin(haut)), bas=U(fin(bas)), eh=eh, eb=eb, ph=list(ph), pb=list(pb), c=U([c])[0], pend=pend, pup=[g(q) for q in pup], masque=[g(q) for q in masque], fond=[g(q) for q in fond], dans=[g(q) for q in dans], sur=[g(q) for q in sur])
def bandeau_pose(cibles, P, w, peint, att, leve=.004, ep=.006, n=30, nom='arceau', **k):
    """Ruban mince posé sur les cheveux, vu de face : hauteur lue sur les pièces déjà faites."""
    sc = rs.EmbreeScene(); [TriangleMesh(sc, m.v[m.f].astype('f4')) for m in cibles]; C = spline(np.c_[P, np.zeros(len(P))], n); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)
    def z(x, y): h = sc.run(np.array([[x, y, 1.]], 'f4'), np.array([[0, 0, -1.]], 'f4'), query='DISTANCE')[0]; return 1. - float(h) if h < 3 else -9.
    Z = np.array([max(z(c[0] + a * v, c[1] + b * v) for a in (-.7, 0, .7) for b in (-.7, 0, .7)) for c, v in zip(C, W)]); Z = np.where(Z < -1, np.interp(np.arange(n), np.flatnonzero(Z > -1), Z[Z > -1]), Z); Z = np.array([Z[max(0, i - 2):i + 3].max() for i in range(n)]); [Z.__setitem__(slice(1, -1), (Z[:-2] + Z[1:-1] * 2 + Z[2:]) / 4) for _ in range(4)]; C[:, 2] = Z + leve
    return tuyau(nom, C, [(t, max(v, .0005), ep) for t, v in zip(np.linspace(0, 1, n), W)], peint, att, n=8, anneaux=n, sq=3., net=1, **k)
# ───────────── chevelure d'un seul tenant, plis en relief, pose du dessin ─────────────
def chevelure(nom, Hc, R, L, peint, att, haut=16., k0=1.06, k=1.14, nt=9, ep=.016, creux=.055, tuck=.10, plume=1., sup=2.2, **o):
    """Nappe de cheveux continue autour de la tête. L : creux et pointes alternés [(azimut, y sous le centre, rayon, dévers)…], du premier creux au dernier ; azimuts croissants (180 = derrière). Aucune couture : les mèches se partagent leurs bords."""
    c = np.array([list(q) + [0] * (4 - len(q)) for q in L], float); n = len(c); I = np.arange((n - 1) * 2 + 1) / 2; g = [np.interp(I, np.arange(n), c[:, j]) for j in range(4)]; mi = np.arange(len(I)) % 2 == 1; g[1] = g[1] + mi * .10 * np.abs(np.gradient(g[1])) * -np.sign(1); r_ = np.stack([Hc[0] + 0 * I, 0 * I], 1); val = np.interp(I % 2, [0, .5, 1, 1.5, 2], [1, .30, 0, .30, 1]); Rm = R.mean()
    def S(A, T):
        j = np.clip(np.round(A).astype(int), 0, len(I) - 1); az, y, r, dv, v = g[0][j], g[1][j], g[2][j], g[3][j], val[j]; t0 = math.radians(haut); yk = y / R[1]; te = np.where(yk < 0, math.pi / 2, np.arccos(np.clip(yk / k, -1, 1))); la = k * (te - t0); ld = np.maximum(-yk, 0); s_ = T * (la + ld); th = t0 + np.minimum(s_, la) / k; de = np.maximum(s_ - la, 0); kk = k0 + (k - k0) * np.clip(T / .3, 0, 1) ** .7; f = de / np.maximum(ld, 1e-6)
        ro = kk * np.sin(th) - tuck * f * (1 - f) * 2 + (r - k) * T ** sup - creux * v * ss(.12, .6, T); a = np.radians(az + dv * T ** 2.2); return np.stack([Hc[0] + np.sin(a) * ro * R[0], Hc[1] + kk * np.cos(th) * R[1] - de * R[1], Hc[2] + np.cos(a) * ro * R[2]], -1)
    M = nappe(nom, S, 0, len(I) - 1, len(I) - 1, nt, ep, peint, att, plume=plume, **o); m = M[0]; b = (nt + 1) * len(I); e = np.arange(nt * len(I), b); X, Y = m.v[e].copy(), m.v[e + b].copy(); k_ = cKDTree(np.concatenate([X, Y])); q = np.flatnonzero(m.uv[:, 1] > .999); q = q[q < len(m.v)]; mi_ = (X + Y) / 2; m.v[q] = mi_[k_.query(m.v[q])[1] % len(e)]  # bouts effilés
    return M, (lambda i, t: S(np.array(float(i)), np.array(float(t))))
def chev_peint(col, n, encre, ep=6., haut=.45, extra=()):
    """Fond uni, un trait d'encre dans chaque creux."""
    def f(c): c.fond(col); [c.trait([(i * 4 + .0, haut + .1 * (i % 2)), (i * 4 + .15, .75), (i * 4, 1.)], ep, encre, (.1, .8, 1)) for i in range(1, n)]; [c.trait(q, e, encre, pr) for q, e, pr in extra]
    return f
def plis3d(m, L):
    """Plis francs en relief : (a0, t0, a1, t1, hauteur, largeur[, creux]) sur une pièce faite par tuyau ; une arête, puis une ombre creusée dessous."""
    a = m.uv[:, 0] * 360 - 180; t = m.uv[:, 1]; W, H = m.taille; d = np.zeros(len(a))
    for q in L:
        a0, t0, a1, t1, h, w = q[:6]; cr = q[6] if len(q) > 6 else .7; x = ((a - a0 + 180) % 360 - 180) * W / 360; y = (t - t0) * H; ux, uy = (a1 - a0) * W / 360, (t1 - t0) * H; l = math.hypot(ux, uy); ux, uy = ux / l, uy / l; s_ = x * ux + y * uy; e = -x * uy + y * ux; f = np.clip(1 - np.maximum(np.maximum(-s_, s_ - l), 0) / (w * 1.3), 0, 1) * np.clip(.35 + np.minimum(s_, l - s_) / (l * .35), 0, 1); d += f * h * (np.clip(1 - np.abs(e) / w, 0, 1) - cr * np.clip(1 - np.abs(e - 1.5 * w) / w, 0, 1))
    m.v = m.v + m.n * d[:, None]; m.n = norm_l(m.v, m.f); return m
def _rep(y, z): y = nz(y); z = np.asarray(z, float); z = nz(z - y * (z @ y)); return np.stack([np.cross(y, z), y, z], 1)
def pose_monde(s, corps, vise=None, ik=None, sol=((-.10, 0), (.24, 0)), appuis=('pied_G', 'pied_D'), xz=(0, 0)):
    """Pose tenue du dessin, rangée dans extras.poses : corps {os: (penche, tourne, incline) en degrés, dans le monde} ; vise {os: (direction, côté qui regarde devant)} ; ik {'G' | 'D': dict(p=point du corps au repos, ref=os porteur, coude=direction, main=direction)}. Le pied le plus bas touche le sol. Rend dict(bassin=place, q={os: quaternion local})."""
    from scipy.spatial.transform import Rotation as Ro
    A, W = {}, {}; vise, ik = dict(vise or {}), ik or {}; D = lambda n: nz(s.B[n] - s.P[n])
    for n in s.n:
        if n != 'racine' and n not in noms_base: continue
        i = s.pere[s.i(n)]; p = s.n[i] if i >= 0 else None; W[n] = W[p] + A[p] @ (s.P[n] - s.P[p]) if p else np.array(s.P[n], float); S = n[-1]
        if n[:-1] == 'bras_' and S in ik:
            q = ik[S]; r = q.get('ref', 'bassin'); T = W[r] + A[r] @ (np.array(q['p'], float) - s.P[r]); a, b, w = [s.P[o + S] for o in ('bras_', 'avant_', 'main_')]; l1, l2 = np.linalg.norm(b - a), np.linalg.norm(w - b); v = T - W[n]; L = min(np.linalg.norm(v), (l1 + l2) * .995); u = nz(v); k = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - k * k)); c = np.array(q['coude'], float); c = nz(c - u * (c @ u)); E = u * k + c * h; de = q.get('devant', (0, 0, 1)); vise[n] = (E, de); vise['avant_' + S] = (v - E, de)
            if 'main' in q: vise['main_' + S] = (q['main'], q.get('dmain', de))
        if n in corps: t, l, r = corps[n]; A[n] = Ro.from_euler('YXZ', [l, t, r], degrees=True).as_matrix()
        elif n in vise: y, z = vise[n]; A[n] = _rep(y, z) @ _rep(D(n), (0, 0, 1)).T
        else: A[n] = A[p] if p else np.eye(3)
    bas = min(float((W[n] + A[n] @ np.array([x, -s.P[n][1], z]))[1]) for n in appuis for z, x in sol); b = np.array(s.P['bassin'], float); b[1] -= bas; b[0] += xz[0]; b[2] += xz[1]; o = {}
    for n in s.n:
        if n == 'racine' or n not in noms_base: continue
        p = s.n[s.pere[s.i(n)]]; o[n] = [round(float(x), 4) for x in Ro.from_matrix(A[p].T @ A[n]).as_quat()]
    return dict(bassin=[round(float(x), 4) for x in b], q=o)
def facettes(m):
    """Arêtes vives : chaque face garde sa propre normale."""
    f = m.f; v = m.v[f].reshape(-1, 3); fn = nz(np.cross(m.v[f[:, 1]] - m.v[f[:, 0]], m.v[f[:, 2]] - m.v[f[:, 0]])); uv = None if m.uv is None else m.uv[f].reshape(-1, 2); m.v, m.uv, m.f, m.n = v, uv, np.arange(len(f) * 3).reshape(-1, 3), np.repeat(fn, 3, 0); return m
def echelle(s, M, k, poses=None):
    """Change la taille de tout le personnage fini (squelette, pièces, visage, poses)."""
    s.pos = [np.asarray(p, float) * k for p in s.pos]; s.bout = [np.asarray(p, float) * k for p in s.bout]; s.P = {n: np.asarray(p, float) * k for n, p in s.P.items()}; s.B = {n: np.asarray(p, float) * k for n, p in s.B.items()}
    for a in ('H', 'hh', 'hy', 'ny', 'sy', 'ep', 'ha', 'main', 'pied'): setattr(s, a, getattr(s, a) * k)
    for m in M:
        m.v = m.v * k; m.dur = m.dur * k
        if getattr(m, 'face', False): m.face = (m.face[0], m.face[1] * k, m.face[2] * k)
        if hasattr(m.att, 'f'): m.att.f = (lambda f: lambda v: f(v / k))(m.att.f)
    for p in (poses or {}).values(): p['bassin'] = [round(x * k, 4) for x in p['bassin']]
def amincit(P, k):
    """Affine une forme longue sans la raccourcir (resserre autour de son axe)."""
    P = np.asarray(P, float); c = P.mean(0); u, s_, v = np.linalg.svd(P - c); a = v[0]; q = (P - c) @ a; o = np.argsort(q); n = np.array([-a[1], a[0]]); h = (P - c) @ n; m = np.interp(q, *(lambda x: (x, np.convolve(np.pad(h[o], 2, mode='edge'), np.ones(5) / 5, 'valid')))(q[o])); return [tuple(z) for z in c + np.outer(q, a) + np.outer(m + (h - m) * k, n)]
noms_base = {'bassin', 'colonne', 'torse', 'cou', 'tete'} | {a + g for a in ('epaule_', 'bras_', 'avant_', 'main_', 'doigts_', 'pouce_', 'cuisse_', 'jambe_', 'pied_', 'orteil_') for g in 'GD'}
# ───────────── souliers ─────────────
class Pied:
    """Soulier relevé sur le dessin. z : 0 talon -> 1 bout ; tourné vers l'extérieur de `ouv` degrés, décalé de dx."""
    def __init__(s, sk, L, l, dx=0., ouv=20., talon=.28): s.L, s.l, s.o, s.dx, s.q, s.t = L, l, sk.P['pied_G'], dx, math.radians(ouv), talon
    def pose(s, m):
        x, z = m.v[:, 0].copy(), m.v[:, 2] - s.t * s.L; c, n = math.cos(s.q), math.sin(s.q); m.v = np.stack([s.o[0] + s.dx + x * c + z * n, m.v[:, 1], s.o[2] + z * c - x * n], 1); m.v[:, 0] = np.maximum(m.v[:, 0], .004); m.n = norm_l(m.v, m.f); return m
    def a(s, z, g, p=3.6): q = 2 * np.clip(z, 0, 1) - 1; return g * math.degrees(math.acos(math.copysign(abs(q) ** (p / 2), q)))
    def semelle(s, wz, wx, yt, yb, niveaux, peint, dessous, n=30, p=3.6, bombe=0., **k):
        """wz, wx : demi-largeur le long du pied ; yt, yb : dessus et dessous [(z, y)] ; niveaux [(t, élargissement)] du haut vers le bas."""
        an = np.radians(np.linspace(-180, 180, n + 1)); cx, sx = np.cos(an), np.sin(an); z = .5 + .5 * np.sign(cx) * np.abs(cx) ** (2 / p); x = np.sign(sx) * np.abs(sx) ** (2 / p) * _cub(z, wz, np.array(wx) * s.l); Y = lambda T: np.interp(z, *np.array(T).T); a, b = Y(yt), Y(yb); a = a - bombe * (a - b) * np.abs(x / s.l) ** 2.4 * ss(.5, .85, z); vs, us = [], []; m = n + 1
        for t, e in niveaux: vs.append(np.stack([x * e, a + (b - a) * t, (.5 + (z - .5) * (1 + (e - 1) * .5)) * s.L], 1)); us.append(np.stack([np.linspace(0, 1, m), np.full(m, t)], 1))
        v, uv = np.concatenate(vs), np.concatenate(us); f = [q for i in range(len(vs) - 1) for j in range(n) for q in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]; k0 = len(v); v = np.vstack([v, vs[0][:n].mean(0)]); uv = np.vstack([uv, [.5, 0]]); f += [(k0, j, j + 1) for j in range(n)]; A = ['pied_G', 'orteil_G']; o = [s.pose(oriente(Morceau('semelle', v, f, None, uv, (s.L * 2.3, max(a.max() - b.min(), .02)), peint, A, dur=.02, **k)))]
        w = vs[-1]; q = np.vstack([w[:n], [0, float(w[:, 1].mean()), s.L / 2]]); g = [(n, j + 1 if j + 1 < n else 0, j) for j in range(n)]; u2 = np.stack([.5 + q[:, 0] / (2 * s.l), 1 - q[:, 2] / s.L], 1); d = Morceau('dessous', q, g, None, u2, (2 * s.l, s.L), dessous, A, a=(0, 1), plume=0, dur=.02); s.pose(d); nn = np.cross(d.v[d.f[:, 1]] - d.v[d.f[:, 0]], d.v[d.f[:, 2]] - d.v[d.f[:, 0]]).sum(0)
        if nn[1] > 0: d.f = d.f[:, ::-1]
        d.n = np.tile([[0., -1., 0.]], (len(d.v), 1)); o.append(d); return o
    def dessus(s, z, w, h, base, peint, n=16, p=2.5, ang=112, nom='basket', **k):
        """Dessus du pied : sections en arche ; h = hauteur au-dessus de base(z)."""
        s.z, s.w, s.h, s.p, s.base = np.array(z, float), np.array(w) * s.l, np.array(h, float), p, lambda q: np.interp(q, *np.array(base).T); m = n + 1; an = np.radians(np.linspace(-ang, ang, m)); vs, us = [], []
        for i in range(len(z)): c, sn = np.cos(an), np.sin(an); q = (np.abs(c) ** p + np.abs(sn) ** p) ** (-1 / p); vs.append(np.stack([sn * q * s.w[i], s.base(z[i]) + np.maximum(c * q, -.3) * s.h[i], np.full(m, z[i] * s.L)], 1)); us.append(np.stack([np.full(m, (z[i] - z[0]) / (z[-1] - z[0])), np.linspace(0, 1, m)], 1))
        v, uv = np.concatenate(vs), np.concatenate(us); f = [q for i in range(len(z) - 1) for j in range(n) for q in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]
        for i in (0, len(z) - 1): k0 = len(v); v = np.vstack([v, v[i * m:i * m + m].mean(0)]); uv = np.vstack([uv, [min(1, i), .5]]); f += [(k0, i * m + j, i * m + j + 1)[::1 if i == 0 else -1] for j in range(n)] + [(k0, i * m + n, i * m)[::1 if i == 0 else -1]]
        return s.pose(oriente(Morceau(nom, v, f, None, uv, (s.L * .95, s.l * 3.), peint, ['pied_G', 'orteil_G'], a=(0, 1), dur=.02, **k)))
    def sur(s, z, x, e=.003): b, h = np.interp(z, s.z, s.w), np.interp(z, s.z, s.h); return V3(x * b, float(s.base(z)) + (1 - min(1, abs(x)) ** s.p) ** (1 / s.p) * h + e, z * s.L)
    def lacets(s, zs, xs, col, r=.0075, plume=.6, att='pied_G'):
        """Croisillons serrés tout le long du cou-de-pied."""
        o = []
        for j in range(len(zs) - 1):
            for g in (1, -1): a, b, c = s.sur(zs[j], -xs[j] * g), s.sur((zs[j] + zs[j + 1]) / 2, 0, .008 + .003 * g), s.sur(zs[j + 1], xs[j + 1] * g); o.append(s.pose(tuyau('lacet', [a - [0, .008, 0], (a + b) / 2 + [0, .005, 0], b, (b + c) / 2 + [0, .005, 0], c - [0, .008, 0]], [(0, r, r * .7), (1, r, r * .7)], col, att, n=5, anneaux=5, plume=plume, bouts=(False, False))))
        return o
    def col(s, y1, y0, r1, r0, peint, z=.0, n=16, **k): m = tuyau('col_basket', [(0, y1, s.t * s.L + z), (0, y0, s.t * s.L + z * .6)], [(0, r1[0] * .92, r1[1] * .92), (.14, r1[0], r1[1]), (1, r0[0], r0[1])], peint, 'pied_G', n=n, anneaux=4, bouts=(True, False), net=.6, **k); return s.pose(m)
    def langue(s, P, w, ep, peint, **k): m = lame('langue', [(0, y, z * s.L) for z, y in P], w, ep, (0, .35, 1), peint, 'pied_G', n=7, c=10, dos=.5, feuille='langue', **k); return s.pose(m)
# ───────────── mains ─────────────
def mains_dessin(s, peint, doigt=None, larg=1., gros=1., long=1., courbe=.35, pointe=.8, ecart=1., pouce=1., plume=.8, n=7):
    """Mains lisibles : paume épaisse, quatre doigts séparés et pliés, pouce franc. peint / doigt : couleurs ou dessins (a autour, t le long)."""
    W, d, m = s.P['main_G'], s.d, s.main; z, N = V3(0, 0, 1), V3(-math.sin(ANG), -math.cos(ANG), 0); doigt = doigt or peint; o = []; dr = lambda q, y=0.: nz(d * math.cos(q) + N * math.sin(q) + z * y)
    o.append(tuyau('paume_G', [W - d * m * .30, W + d * m * .15, W + d * m * .62, W + d * m * 1.02 + N * m * .06], [(0, m * .20 * gros, m * .24 * gros), (.3, m * .23 * gros, m * .32 * larg), (.7, m * .25 * gros, m * .46 * larg), (.93, m * .22 * gros, m * .45 * larg), (1, m * .13, m * .36 * larg)], peint, ['avant_G', 'main_G'], n=12, anneaux=7, sq=2.6, net=.3, lisse_chemin=1, plume=plume, dur=.012))
    for i, (u, l, r) in enumerate(((.335, .90, .122), (.112, 1., .128), (-.112, .95, .124), (-.33, .78, .112))):
        r *= m * gros; A = W + d * m * .86 + z * u * m * larg; k = u * .22 * ecart; P = [A]; q = courbe * .5
        for e in (.44, .40, .34): P.append(P[-1] + dr(q, k) * m * e * l * long); q += courbe
        o.append(tuyau(f'doigt{i}_G', P, [(0, r * .92, r * .98), (.30, r, r * 1.05), (.62, r * .94, r), (.86, r * pointe * .98, r * pointe), (.96, r * pointe * .7, r * pointe * .72), (1, r * pointe * .25, r * pointe * .25)], doigt, ['main_G', 'doigts_G'], n=n, anneaux=8, net=.2, lisse_chemin=.8, plume=plume, dur=.012, feuille='doigt'))
    r = .135 * m * gros * pouce; A = W + d * m * .22 + z * m * .24 * larg; o.append(tuyau('pouce_G', [A, A + dr(.1, .85) * m * .42, A + dr(.1, .85) * m * .42 + dr(.35, .18) * m * .46 * long], [(0, r * 1.05, r * 1.1), (.45, r, r), (.85, r * pointe, r * pointe), (1, r * pointe * .3, r * pointe * .3)], doigt, ['main_G', 'pouce_G'], n=n, anneaux=7, net=.2, lisse_chemin=.8, plume=plume, dur=.012, feuille='doigt')); return o + [reflet(q) for q in o]
def sortie(fabrique, nom, encre=None):
    s, M, x = fabrique(); d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, '..', '..', 'res', 'perso', nom + '.glb'); assemble_perso(s, M, {**x, 'H': s.H, 'hh': s.hh, 'ny': s.ny}, d, 2048, x.get('encre', '#1b1424'))
