"""Découpes communes à Elly et Frigy : oreille pliée (ruban), frange découpée d'après le dessin (plaque)."""
from uniformes import *
def ruban(nom, C, W, w, ep, peint, att, n=14, c=10, net=.25, taille=(.2, .4), **k):
    """Oreille : bande épaisse le long de C, large selon W (constant, ou un par point), demi-largeurs w ; elle peut se plier en gardant son pli net."""
    P = spline(np.asarray(C, float), n, net); u = np.linspace(0, 1, n); T = nz(np.gradient(P, axis=0)); W = np.asarray(W, float); W = np.broadcast_to(W, (len(C), 3)) if W.ndim == 1 else W; X = np.stack([np.interp(u, np.linspace(0, 1, len(C)), W[:, i]) for i in range(3)], 1); X = nz(X - T * (X * T).sum(1, keepdims=True)); D = np.cross(T, X); h = np.interp(u, np.linspace(0, 1, len(w)), w); e = np.interp(u, np.linspace(0, 1, np.size(ep)), np.atleast_1d(ep)); an = np.linspace(0, 2 * np.pi, c + 1); vs, us = [], []
    for i in range(n): x = np.sign(np.cos(an)) * np.abs(np.cos(an)) ** .8; y = np.sin(an); vs.append(P[i] + X[i] * (x * h[i])[:, None] + D[i] * (y * e[i])[:, None]); us.append(np.stack([an / 2 / np.pi, np.full(c + 1, u[i])], 1))
    v, uv, f, m = np.concatenate(vs), np.concatenate(us), [], c + 1
    for i in range(n - 1):
        for j in range(c): a, b = i * m + j, (i + 1) * m + j; f += [(a, b, b + 1), (a, b + 1, a + 1)]
    for i, s in ((0, -1), (n - 1, 1)): k0 = len(v); v = np.vstack([v, P[i]]); uv = np.vstack([uv, [.25, u[i]]]); f += [(k0, i * m + j, i * m + j + 1)[::s] for j in range(c)]
    return oriente(Morceau(nom, v, f, None, uv, taille, peint, att, a=(0, 360), **k))

def lisse(*S, n=6):
    """Contour fait de courbes qui se rejoignent en pointes franches."""
    o = []
    for q in S: o += [tuple(x[:2]) for x in spline(np.array([[*a, 0] for a in q], float), max(2, n if len(q) > 2 else 2))[:-1]]
    return o
def plaque(nom, poly, pos, r, r_in, peint, att, taille, fin=2, **k):
    """Frange découpée comme sur le dessin : contour (azimut, élévation) posé sur une coque autour de la tête. pos(az, el, rayon) ; r(az, el) : rayon dehors ; tranche rentrée jusqu'à r_in."""
    p = np.array(poly, float); aire = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p[::-1] if aire < 0 else p; f = np.array(oreilles(p)); q = p; B = [(i, (i + 1) % len(p)) for i in range(len(p))]
    for _ in range(fin):
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel() + len(q); D = {tuple(a): len(q) + i for i, a in enumerate(u)}; B = [x for a, b in B for x in ((a, D[tuple(sorted((a, b)))]), (D[tuple(sorted((a, b)))], b))]; q = np.vstack([q, (q[u[:, 0]] + q[u[:, 1]]) / 2]); m = len(f); a, b, c = inv[:m], inv[m:2 * m], inv[2 * m:]; f = np.concatenate([np.stack([f[:, 0], a, c], 1), np.stack([a, f[:, 1], b], 1), np.stack([c, b, f[:, 2]], 1), np.stack([a, b, c], 1)])
    v = pos(q[:, 0], q[:, 1], r(q[:, 0], q[:, 1])); n = norm_l(v, f); f, n = (f[:, ::-1], -n) if ((v - pos(q[:, 0], q[:, 1], 0 * q[:, 0])) * n).sum() < 0 else (f, n); mn, mx = p.min(0), p.max(0); uv = (q - mn) / (mx - mn); uv[:, 1] = 1 - uv[:, 1]
    vs, ns, us, fs, o = [v], [n], [uv], [f], len(v); b = np.array(B); a0, a1 = v[b[:, 0]], v[b[:, 1]]; i0, i1 = [pos(q[b[:, j], 0], q[b[:, j], 1], np.full(len(b), r_in)) for j in (0, 1)]; nn = nz(np.cross(a1 - a0, i0 - a0)); c = (a0 + a1) / 2; m = len(b); k_ = np.arange(m); w = np.concatenate([a0, a1, i1, i0]); g = np.concatenate([np.stack([k_, k_ + m, k_ + 2 * m], 1), np.stack([k_, k_ + 2 * m, k_ + 3 * m], 1)])
    T = cKDTree(v[np.setdiff1d(np.arange(len(v)), np.unique(b))]); dedans = T.data[T.query(c)[1]]; sg = ((c - dedans) * nn).sum(1) < 0; nn = np.where(sg[:, None], -nn, nn); h = np.cross(w[g[:, 1]] - w[g[:, 0]], w[g[:, 2]] - w[g[:, 0]]); g = np.where(((h * nn[g[:, 0] % m]).sum(1) < 0)[:, None], g[:, ::-1], g); vs.append(w); ns.append(np.tile(nn, (4, 1))); us.append(np.concatenate([uv[b[:, 0]], uv[b[:, 1]], uv[b[:, 1]], uv[b[:, 0]]])); fs.append(g + o)
    M = Morceau(nom, np.concatenate(vs), np.concatenate(fs), np.concatenate(ns), np.concatenate(us), taille, peint, att, a=(0, 1), **k); M.cadre = (mn, mx); return M
