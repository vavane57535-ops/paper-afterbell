"""Le modèle reçu, prêt à bouger : points fusionnés, pièces repérées, squelette refait. Repère : -y = devant, z = haut, hauteur du perso = 4, centre de la tête vers z = 0. Retourné gauche-droite pour que la bouche soit du côté de la caméra."""
import os, math, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ICI = os.path.dirname(os.path.abspath(__file__)); E, Z0 = 4., 3.05
DOIGTS = ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')
def rep(P): return P * (-E, E, E) - (0, 0, Z0)
class Corps:
    def __init__(s, cle):
        d = np.load(f'{ICI}/../modeles/{cle}/{cle}.npz'); C = d['co']; s.formes = [str(f) for f in d['formes']]; P, T = C[0], C[s.formes.index('Default')]
        _, pr, inv = np.unique(np.round(np.hstack([P, T]) * 1e5).astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); s.P, s.T = rep(P[pr]), rep(T[pr]); s.tri = inv[d['tri']][:, ::-1].astype(np.int32); s.uv = d['uv'][:, ::-1]; s.mat = d['mat']; ok = (s.tri[:, 0] != s.tri[:, 1]) & (s.tri[:, 1] != s.tri[:, 2]) & (s.tri[:, 0] != s.tri[:, 2]); s.tri, s.uv, s.mat = s.tri[ok], s.uv[ok], s.mat[ok]
        s.V = {f: (C[i][pr] - T[pr]) * (-E, E, E) for i, f in enumerate(s.formes) if i}; n = len(s.P); t = s.tri; _, s.il = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)), directed=False)
        s.os = {str(a): rep(p) for a, p in zip(d['os_nom'], d['os_pos'])}
        s.squelette()
    def squelette(s):
        P, T, O, L = s.P, s.T, s.os, s.il; s.cote = {'D': dict(bras=6, manch=4, gant=3, chaussette=5, pied=(0, 1), o='R', sx=1), 'G': dict(bras=18, manch=19, gant=20, chaussette=16, pied=(15, 21), o='L', sx=-1)}; s.tete_v = np.isin(L, (2, 7, 8, 10, 11, 12, 13, 14, 17)); s.paup = np.isin(L, (10, 11)); s.tronc = L == 9; s.cou = O['Neck'] + (0, .05, .0)
        for c in s.cote.values():
            o = c['o']; c['os'] = [O[f'UpperArm_{o}'], O[f'ForeArm_{o}'], O[f'Hand_{o}']]; c['jambe'] = [O[f'Thigh_{o}'], O[f'Calf_{o}'], O[f'Foot_{o}']]; i = np.where(L == c['bras'])[0]; c['ib'] = i; c['bras0'] = s.long(P[i], *c['os'])
            # main ouverte (pose bras écartés) ramenée au repère de la main baissée : la manchette est rigide, elle donne la rotation
            m = L == c['manch']; a, b = T[m], P[m]; U, _, W = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0))); R = W.T @ np.diag([1, 1, np.sign(np.linalg.det(W.T @ U.T))]) @ U.T; g = np.where(L == c['gant'])[0]; c['ig'], c['im'] = g, np.where(m)[0]; c['ouverte'] = (T[g] - a.mean(0)) @ R.T + b.mean(0); c['pliee'] = P[g]
            K = {n: O[f'{n}1_{o}'] for n in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')}; w = c['os'][2]; f = (K['Middle'] + K['Ring']) / 2 - w; f /= np.linalg.norm(f); la = K['Index'] - K['Pinky']; p = np.cross(f, la); p /= np.linalg.norm(p); d = c['pliee'] - c['ouverte']; p *= np.sign((d @ p).sum()); c['repere'] = np.stack([f, p, np.cross(f, p)], 1)
            # quel doigt ? (main ouverte : les doigts sont écartés)
            l = np.cross(f, p); l *= np.sign(l @ la); q = c['ouverte'] - w; x, y = q @ f, q @ l; KK = {n: np.array(((k - w) @ f, (k - w) @ l)) for n, k in K.items()}; B_ = dict(Index=(.73, .43), Middle=(.90, .20), Ring=(.87, -.16), Pinky=(.68, -.41), Thumb=(.22, .60)); dd = []; tt = []
            for n in DOIGTS:
                k = KK[n] if n != 'Thumb' else np.array((.12, .26)); e = np.array(B_[n]) - k; lo = np.linalg.norm(e); e /= lo; u = np.stack([x, y], 1) - k; a = u @ e; r = np.hypot(np.abs(u @ np.array((-e[1], e[0]))), np.maximum(0, -a) * .8 + np.maximum(0, a - lo)); dd.append(r); tt.append(np.clip((a + .05) / .22, 0, 1))
            g_ = np.exp(-(np.array(dd) / .085) ** 2 * .5) + 1e-6; c['doigt'] = g_ / g_.sum(0); tt = np.array(tt); tt = tt * tt * (3 - 2 * tt); c['plan'] = (f, p, l); c['Kd'] = [w + KK[n][0] * f + KK[n][1] * l for n in DOIGTS]; c['tt'] = tt
        # piques et oreilles
        i = np.where(L == 2)[0]; s.iq = i; V = P[i]; s.meche = []
        for n in ('U_C', 'U_R', 'U_L', 'B_R', 'B_L', 'B_C'): b, d = O[f'Needle_{n}'], O[f'Needle1_{n}'] - O[f'Needle_{n}']; d /= np.linalg.norm(d); s.meche.append((b, d, 'pique'))
        for n in 'RL': b = O[f'Ear_{n}']; d = np.array([.55 * np.sign(b[0]), .05, .9]); d /= np.linalg.norm(d); s.meche.append((b, d, 'oreille'))
        W = []
        for b, d, g in s.meche:
            q = V - b; a = q @ d; r = np.linalg.norm(q - a[:, None] * d, axis=1); rayon = .30 if g == 'pique' else .17; ok = a > 0; e = np.exp(-(r / rayon) ** 2) * ok
            if g == 'oreille': e = e * (V[:, 2] > b[2] + .02) * (np.abs(V[:, 1] - b[1]) < .25)
            lo = np.percentile(a[(e > .3)], 99) if (e > .3).any() else 1.; W.append((e, np.clip(a / lo, 0, 1.1)))
        e = np.array([w[0] for w in W]); e = e ** 2 / np.maximum((e ** 2).sum(0), .12); s.mw = e; s.mt = np.array([w[1] for w in W])
    @staticmethod
    def axe(A, B, C, n=80, k=.34):
        """Ligne du bras, pli arrondi : points, tangentes, normale du plan."""
        A, B, C = (np.asarray(v, float) for v in (A, B, C)); a, b = np.linalg.norm(B - A), np.linalg.norm(C - B); p1, p2 = B + (A - B) * k * min(1, b / a), B + (C - B) * k * min(1, a / b); t = np.linspace(-.25, 1.25, n); R = []; u1 = np.linalg.norm(p1 - A) / (a + b); u2 = 1 - np.linalg.norm(C - p2) / (a + b)
        for u in t:
            if u < u1: R.append(A + (p1 - A) * u / u1)
            elif u > u2: R.append(p2 + (C - p2) * (u - u2) / (1 - u2))
            else: v = (u - u1) / (u2 - u1); R.append((1 - v) ** 2 * p1 + 2 * v * (1 - v) * B + v * v * p2)
        R = np.array(R); d = np.gradient(R, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; N = np.cross(B - A, C - B); N = N / (np.linalg.norm(N) + 1e-9); return R, d, N
    def long(s, V, *os_): R, d, N = s.axe(*os_); i = np.linalg.norm(V[:, None] - R[None], axis=-1).argmin(1); q = V - R[i]; b = np.cross(d, N); return i, np.stack([(q * d[i]).sum(1), q @ N, (q * b[i]).sum(1)], 1)
    def suit(s, r, *os_): R, d, N = s.axe(*os_); i, q = r; b = np.cross(d, N); return R[i] + q[:, :1] * d[i] + q[:, 1:2] * N + q[:, 2:] * b[i]
    def doigts(s, c):
        """Chaque doigt tendu : axe, points le long de l'axe, épaisseur, côté (pour le plier phalange par phalange)."""
        f, p, l = c['plan']; W = c['os'][2]; q = c['ouverte'] - W; c['dg'] = []; g = c['doigt']
        for j, n in enumerate(DOIGTS):
            bout = {'Index': (.73, .43), 'Middle': (.90, .20), 'Ring': (.87, -.16), 'Pinky': (.68, -.41), 'Thumb': (.22, .60)}[n]; k = np.array(((c['Kd'][j] - W) @ f, (c['Kd'][j] - W) @ l)) if n != 'Thumb' else np.array((.10, .24)); e2 = np.array(bout) - k; L = np.linalg.norm(e2); e2 /= L; e = e2[0] * f + e2[1] * l; t = -e2[1] * f + e2[0] * l
            w = np.clip((g[j] - .40) / .25, 0, 1); d = q - k[0] * f - k[1] * l; a = d @ e; dans = (w > .9) & (a > .12); p0 = np.median(d[dans] @ p); c['dg'].append(dict(w=w, a=a, n=d @ p - p0, t=d @ t, e=e, tt=t, o=W + k[0] * f + k[1] * l + p0 * p, L=L))
    def main(s, c, o, ang):
        """Gant pour une ouverture donnée de chaque doigt (0 plié, 1 tendu), dans le repère de la main baissée."""
        if 'dg' not in c: s.doigts(c)
        f, p, l = c['plan']; V = c['ouverte'].copy(); o = np.clip(np.asarray(o, float), 0, 1.05)
        for j, h in enumerate(c['dg']):
            x = 1 - o[j]; z = np.radians(ang[j]) * min(1, max(0, o[j] * 1.5)); pouce = j == 4; L = h['L']; T = np.radians((34, 40, 0) if pouce else (72, 88, 52)) * x; A = np.array((.06, .20, 9.) if pouce else (.03, .40 * L + .03, .72 * L + .03)); u = np.linspace(-.05, L + .12, 60); ph = sum(t * (lambda v: v * v * (3 - 2 * v))(np.clip((u - a0) / .07 + .5, 0, 1)) for t, a0 in zip(T, A)); du = u[1] - u[0]; cx = np.r_[0, np.cumsum(np.cos(ph[:-1]) * du)] + u[0]; cy = np.r_[0, np.cumsum(np.sin(ph[:-1]) * du)]
            a = np.clip(h['a'], u[0], u[-1]); P_ = np.interp(a, u, ph); X = np.interp(a, u, cx) + (h['a'] - a) - np.sin(P_) * h['n']; Y = np.interp(a, u, cy) + np.cos(P_) * h['n']; e = math.cos(z) * h['e'] + math.sin(z) * h['tt']; t = -math.sin(z) * h['e'] + math.cos(z) * h['tt']
            R = h['o'] + X[:, None] * e + Y[:, None] * p + h['t'][:, None] * t; r = np.clip(h['a'] / .10 + .3, 0, 1)[:, None] * h['w'][:, None]; V = V + (R - c['ouverte']) * r
        k = (np.clip(o / .34, 0, 1)[:, None] * c['doigt']).sum(0)[:, None]; k = k * k * (3 - 2 * k); return c['pliee'] * (1 - k) + V * k
