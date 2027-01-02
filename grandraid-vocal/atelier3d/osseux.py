"""Un modèle articulé prêt à bouger : chaque os tourne autour de son point d'attache, la peau suit (jusqu'à 4 os par point).
Repère : -y = devant, z = haut, hauteur 4, pieds à z = -3,05. Les rotations sont données dans les axes du modèle au repos, pas dans ceux de l'os."""
import os, math, numpy as np
from scipy.sparse import csr_matrix
ICI = os.path.dirname(os.path.abspath(__file__))
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def axe(a, t):
    """Rotation de t radians autour de l'axe a."""
    a = unit(a); c, s = math.cos(t), math.sin(t); x, y, z = a; K = np.array(((0, -z, y), (z, 0, -x), (-y, x, 0))); return np.eye(3) + s * K + (1 - c) * K @ K
def vers(a, b):
    """Plus petite rotation qui amène la direction a sur b."""
    a, b = unit(a), unit(b); v = np.cross(a, b); c = float(a @ b); n = np.linalg.norm(v)
    return np.eye(3) if n < 1e-7 else axe(v, math.atan2(n, c))
def moitie(R):
    """Demi-rotation."""
    c = np.clip((np.trace(R) - 1) / 2, -1, 1); t = math.acos(c)
    return np.eye(3) if t < 1e-5 else axe((R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]), t / 2)
def mat(R=np.eye(3), t=(0, 0, 0)): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M
def ap(M, V): return V @ M[:3, :3].T + M[:3, 3]

class Corps:
    def __init__(s, cle, sans=()):
        """sans = matières à ne pas garder."""
        d = np.load(f'{ICI}/../modeles/{cle}/{cle}.npz'); s.cle = cle; s.mats = [str(m) for m in d['mats']]; s.os = [str(o) for o in d['os']]; s.i = {n: k for k, n in enumerate(s.os)}; s.pere = d['pere']; s.tete, s.bout, s.axes = d['tete'].astype(float), d['bout'].astype(float), d['axes'].astype(float)
        tri, mat_ = d['tri'], d['mat']; g = ~np.isin(mat_, list(sans)); tri = tri[g]; u, inv = np.unique(tri, return_inverse=True)
        s.tri = inv.reshape(tri.shape).astype(np.int32); s.uv = d['uv'][g]; s.mat = mat_[g]; s.P = d['P'][u].astype(float); s.ob = d['ob'][u]; s.wi, s.wv = d['wi'][u], d['wv'][u].astype(float); s.formes = {str(f): d['df'][k][u].astype(float) for k, f in enumerate(d['formes']) if f}
        s.regroupe(); s.ordre = []; faits = set()
        while len(s.ordre) < len(s.os):
            for k in range(len(s.os)):
                if k not in faits and (s.pere[k] < 0 or s.pere[k] in faits): s.ordre.append(k); faits.add(k)
    def regroupe(s): n = len(s.P); s.W = csr_matrix((s.wv.ravel(), (np.repeat(np.arange(n), 4), s.wi.ravel())), (n, len(s.os)))
    def poids(s, *noms): return np.asarray(s.W[:, [s.i[n] for n in noms]].sum(1)).ravel()
    def o(s, n): return s.tete[s.i[n]]
    def pose(s, rot, racine=np.eye(4), dep=None, demi=(), ech=None):
        """rot = {os: rotation 3×3 (axes du repos)}, dep = {os: décalage}, ech = {os: échelle} ; demi = [(os d'appoint, os plié)] qui ne prennent que la moitié du pli. Renvoie une matrice par os."""
        D = np.zeros((len(s.os), 4, 4)); dep = dep or {}; ech = ech or {}; demi = dict(demi)
        for k in s.ordre:
            n = s.os[k]; h = s.tete[k]; B = D[s.pere[k]] if s.pere[k] >= 0 else racine
            if n in demi and demi[n] in rot:                                   # os de coude / genou : à mi-chemin
                j = demi[n]; B = D[s.pere[s.i[j]]]; h = s.o(j); R = moitie(rot[j]); D[k] = B @ mat(R, h - R @ h); continue
            R = rot.get(n); t = dep.get(n); e = ech.get(n)
            if R is None and t is None and e is None: D[k] = B; continue
            R = np.eye(3) if R is None else R
            if e is not None: R = R @ np.diag(np.broadcast_to(e, 3))
            D[k] = B @ mat(R, h - R @ h + (0 if t is None else np.asarray(t, float)))
        return D
    def peau(s, V, D):
        """Points V (au repos, formes comprises) → points posés."""
        M = (s.W @ D[:, :3].reshape(len(D), 12)).reshape(-1, 3, 4); return np.einsum('nij,nj->ni', M[:, :, :3], V) + M[:, :, 3]
