"""Lecture des captures CMU et passage sur notre squelette."""
import numpy as np, os, functools
D = os.environ.get('CMU', '/home/user/una-dinosauria/cmu-mocap/data')
def q_axe(ax, a): s = np.sin(a / 2); q = np.zeros(a.shape + (4,)); q[..., 3] = np.cos(a / 2); q[..., ax] = s; return q
def qm(a, b): x1, y1, z1, w1 = np.moveaxis(a, -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0); return np.stack([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2], -1)
def qi(a): return a * np.array([-1, -1, -1, 1.])
def qv(q, v): u = q[..., :3]; w = q[..., 3:]; t = 2 * np.cross(u, np.broadcast_to(v, u.shape)); return v + w * t + np.cross(u, t)
def qn(q): return q / np.linalg.norm(q, axis=-1, keepdims=True)
def slerp(a, b, t):
    d = np.sum(a * b, -1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); t = np.asarray(t); t = t[..., None] if t.ndim else t; th = np.arccos(d); s = np.sin(th); k = s < 1e-4; s = np.where(k, 1, s); return qn(np.where(k, a + (b - a) * t, (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / s))
def euler(x, y, z, deg=True): f = np.pi / 180 if deg else 1; x, y, z = (np.asarray(v, float) * f for v in (x, y, z)); return qm(qm(q_axe(1, y), q_axe(0, x)), q_axe(2, z))
@functools.lru_cache(24)
def lit(nom, fps=30):
    """-> noms, parents, positions monde [t,j,3] et rotations monde [t,j,4] à fps, image 0 = pose en T."""
    g, n = nom.split('_'); L = open(next(q for q in (f'{D}/{g.zfill(3)}/{nom}.bvh', f'{D}/{g}/{nom}.bvh') if os.path.exists(q))).read().split('\n'); noms, par, off, pile, can = [], [], [], [], []; i = 0
    while not L[i].startswith('MOTION'):
        w = L[i].split(); i += 1
        if not w: continue
        if w[0] in ('ROOT', 'JOINT'): noms.append(w[1]); par.append(pile[-1] if pile else -1); cur = len(noms) - 1
        elif w[0] == 'End': noms.append(noms[-1] + '_fin'); par.append(pile[-1]); cur = len(noms) - 1; can.append((cur, 0))
        elif w[0] == '{': pile.append(cur)
        elif w[0] == '}': pile.pop()
        elif w[0] == 'OFFSET': off.append([float(x) for x in w[1:4]])
        elif w[0] == 'CHANNELS': can.append((cur, int(w[1])))
    dt = float(L[i + 2].split()[2]); M = np.fromstring(' '.join(L[i + 3:]), sep=' ').reshape(int(L[i + 1].split()[1]), -1); pas = max(1, round(1 / fps / dt)); M = np.concatenate([M[:1], M[1:][::pas]]); T = len(M); J = len(noms); R = np.zeros((T, J, 4)); P = np.zeros((T, J, 3)); off = np.array(off); c = 0; loc = {}
    for j, k in can:
        if k == 6: P[:, j] = M[:, c:c + 3]; c += 3; k = 3; racine = True
        if k == 3: a = np.radians(M[:, c:c + 3]); loc[j] = qm(qm(q_axe(2, a[:, 0]), q_axe(1, a[:, 1])), q_axe(0, a[:, 2])); c += 3
    for j in range(J):
        p = par[j]
        if p < 0: R[:, j] = loc[j]; continue
        R[:, j] = qm(R[:, p], loc[j]) if j in loc else R[:, p]; P[:, j] = P[:, p] + qv(R[:, p], off[j])
    return noms, par, P, R
