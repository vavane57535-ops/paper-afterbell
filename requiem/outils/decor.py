"""Atelier des décors : volumes simples biseautés, murs percés, terrains, objets répétés, lumières cuites."""
import numpy as np, math, json, os
R_ = math.radians; ICI = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(ICI, '..', 'res', 'lieux')
# couches de matière fabriquées dans js/matieres.js (même ordre)
MATS = ['uni', 'platre', 'carrelage', 'lino', 'parquet', 'bois', 'metal_peint', 'metal', 'beton', 'brique', 'tissu', 'moquette', 'cuir', 'papier', 'dalle', 'plastique', 'pierre', 'roche', 'neige', 'glace', 'ecorce', 'herbe', 'terre', 'asphalte', 'encre', 'faience', 'paille', 'tuile', 'chair', 'gravier', 'velours', 'feuille']
M = {n: i for i, n in enumerate(MATS)}; AFFICHE = 250; VERRE = 251
def coul(h):
    if isinstance(h, str): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(x) for x in h)
def nuance(c, k): c = coul(c); return tuple(int(np.clip(x * k, 0, 255)) for x in c)
def mel(a, b, t): a, b = coul(a), coul(b); return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def rot3(r):
    """r : angle autour de Y en degrés, ou (x, y, z) en degrés (ordre Y·X·Z)."""
    if r is None: return np.eye(3)
    if np.isscalar(r): r = (0, r, 0)
    x, y, z = [R_(a) for a in r]; cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
class Forme:
    """Maillage en construction. Chaque sommet : position, normale, uv en mètres, couleur, (couche, lueur, souplesse, —)."""
    def __init__(s): s.V, s.N, s.U, s.C, s.X, s.F = [], [], [], [], [], []; s.k = 0; s.pile = [(np.eye(3), np.zeros(3))]; s.boites = []; s.lampes = []
    # repère courant : with f.la((x,y,z), rot):
    def la(s, p=(0, 0, 0), r=None, e=1.):
        class C:
            def __enter__(c): A, o = s.pile[-1]; B = rot3(r) * (np.asarray(e, float) if np.isscalar(e) else np.asarray(e, float)[None]); s.pile.append((A @ B, A @ np.asarray(p, float) + o)); return s
            def __exit__(c, *a): s.pile.pop()
        return C()
    def brut(s, v, n, u, f, mat='uni', c='#ffffff', lueur=0, souple=0):
        A, o = s.pile[-1]; v = np.asarray(v, float); f = np.asarray(f, int).reshape(-1, 3); m = len(v); An = np.linalg.inv(A).T; n = np.asarray(n, float) @ An.T; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        if np.linalg.det(A) < 0: f = f[:, ::-1]
        s.V.append(v @ A.T + o); s.N.append(n); s.U.append(np.asarray(u, float).reshape(-1, 2)); c = np.asarray(c if not isinstance(c, str) and np.ndim(c) == 2 else [coul(c)] * m, float); s.C.append(np.concatenate([c[:, :3], np.full((m, 1), 255.)], 1)); mm = mat if isinstance(mat, (int, np.integer)) else M[mat]; X = np.zeros((m, 4)); X[:, 0] = mm; X[:, 1] = np.asarray(lueur) * 255 if np.ndim(lueur) == 0 else np.asarray(lueur) * 255; X[:, 2] = np.asarray(souple) * 255; s.X.append(np.clip(X, 0, 255)); s.F.append(f + s.k); s.k += m; return s
    def fini(s):
        if not s.V: return None
        return dict(v=np.concatenate(s.V), n=np.concatenate(s.N), u=np.concatenate(s.U), c=np.concatenate(s.C), x=np.concatenate(s.X), f=np.concatenate(s.F))
    def solide(s, c, t, r=None): A, o = s.pile[-1]; s.boites.append((A @ np.asarray(c, float) + o, np.abs(np.asarray(t, float)) / 2 * np.linalg.norm(A, axis=0), (A / np.linalg.norm(A, axis=0)) @ rot3(r))); return s
    # ── volumes ──
    def boite(s, c, t, mat='uni', col='#ffffff', b=.008, r=None, sauf='', decoupe=0, bois=None, lueur=0, solide=False):
        """Boîte biseautée. c : centre, t : tailles, sauf : faces absentes parmi 'x-,x+,y-,y+,z-,z+' ; decoupe : longueur max d'un pan (m)."""
        c, t = np.asarray(c, float), np.asarray(t, float); h = t / 2; b = min(b, h.min() * .8); R = rot3(r); V, N, U, F = [], [], [], []; k = 0; sauf = sauf.split(','); id_ = {}
        for a in range(3):
            i, j = (a + 1) % 3, (a + 2) % 3
            for sg in (-1, 1):
                nom = 'xyz'[a] + ('+' if sg > 0 else '-'); ni = max(1, math.ceil((t[i]) / decoupe)) if decoupe else 1; nj = max(1, math.ceil(t[j] / decoupe)) if decoupe else 1; gi, gj = np.linspace(-h[i] + b, h[i] - b, ni + 1), np.linspace(-h[j] + b, h[j] - b, nj + 1); n = np.zeros(3); n[a] = sg
                P = np.zeros(((ni + 1) * (nj + 1), 3)); P[:, a] = sg * h[a]; P[:, i] = np.repeat(gi, nj + 1); P[:, j] = np.tile(gj, ni + 1); uv = P[:, [i, j]] if a != 0 else P[:, [2, 1]]
                if a == 2: uv = P[:, [0, 1]]
                if a == 1: uv = P[:, [0, 2]]
                if bois is not None: L = bois; o = [z for z in range(3) if z != L]; q = [z for z in o if z != a]; uv = np.stack([P[:, L] if a != L else P[:, o[0]], P[:, q[0]] if a != L else P[:, o[1]]], 1)
                V.append(P); N.append(np.tile(n, (len(P), 1))); U.append(uv + (c[0] + c[2], c[1])); id_[nom] = (k, ni, nj)
                if nom not in sauf:
                    for x in range(ni):
                        for y in range(nj): q0, q1, q2, q3 = [k + z for z in (x * (nj + 1) + y, (x + 1) * (nj + 1) + y, (x + 1) * (nj + 1) + y + 1, x * (nj + 1) + y + 1)]; F += [(q0, q1, q2), (q0, q2, q3)] if sg > 0 else [(q0, q2, q1), (q0, q3, q2)]
                k += len(P)
        V, N, U = np.concatenate(V), np.concatenate(N), np.concatenate(U)
        if b > .0005:
            def coin(a, sg, x, y): kk, ni, nj = id_['xyz'[a] + ('+' if sg > 0 else '-')]; return kk + (ni if x > 0 else 0) * (nj + 1) + (nj if y > 0 else 0)
            def sommet(a, s3): i, j = (a + 1) % 3, (a + 2) % 3; return coin(a, s3[a], s3[i], s3[j])
            for a in range(3):  # arêtes parallèles à l'axe a
                i, j = (a + 1) % 3, (a + 2) % 3
                for si in (-1, 1):
                    for sj in (-1, 1):
                        S0, S1 = [0] * 3, [0] * 3; S0[a], S1[a] = -1, 1; S0[i] = S1[i] = si; S0[j] = S1[j] = sj; q = [sommet(i, S0), sommet(i, S1), sommet(j, S1), sommet(j, S0)]
                        if 'xyz'[i] + '+-'[si < 0] in sauf or 'xyz'[j] + '+-'[sj < 0] in sauf: continue
                        F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if si * sj < 0 else [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1): q = [sommet(a, (sx, sy, sz)) for a in range(3)]; F.append(tuple(q) if sx * sy * sz > 0 else tuple(q[::-1]))
        s.brut(V @ R.T + c, N @ R.T, U, F, mat, col, lueur)
        if solide: s.solide(c, t, r)
        return s
    def cyl(s, a, b, r0, r1=None, n=12, mat='uni', col='#ffffff', bouts=True, biseau=.0, lueur=0, plat=False):
        """Cylindre / cône de a à b."""
        a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1; L = np.linalg.norm(b - a); d = (b - a) / L; x = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); y = np.cross(d, x); pr = [(0, r0)] if not biseau else [(0, r0 - biseau), (biseau, r0)]; pr += [(L, r1)] if not biseau else [(L - biseau, r1), (L, r1 - biseau)]; V, N, U, F = [], [], [], []; an = np.linspace(0, 2 * np.pi, n + 1); k = 0; pente = (r0 - r1) / L
        for z, r in pr: q = np.cos(an)[:, None] * x + np.sin(an)[:, None] * y; V.append(a + d * z + q * r); N.append(q + d * pente); U.append(np.stack([an * max(r0, r1), np.full(n + 1, z)], 1))
        for i in range(len(pr) - 1):
            for j in range(n): p, q = i * (n + 1) + j, (i + 1) * (n + 1) + j; F += [(p, p + 1, q + 1), (p, q + 1, q)]
        V, N, U = np.concatenate(V), np.concatenate(N), np.concatenate(U); k = len(V)
        if bouts:
            for z, r, sg in ((0, pr[0][1], -1), (L, pr[-1][1], 1)):
                if r < 1e-4: continue
                q = np.cos(an[:-1])[:, None] * x + np.sin(an[:-1])[:, None] * y; V = np.vstack([V, a + d * z + q * r]); N = np.vstack([N, np.tile(d * sg, (n, 1))]); U = np.vstack([U, np.stack([np.cos(an[:-1]) * r, np.sin(an[:-1]) * r], 1)]); F += [(k, k + i, k + i + 1) if sg > 0 else (k, k + i + 1, k + i) for i in range(1, n - 1)]; k += n
        return s.brut(V, N, U, F, mat, col, lueur)
    def tube(s, P, r, n=8, mat='uni', col='#ffffff', bouts=True, lueur=0, souple=0):
        """Tuyau, câble, branche : suit les points P ; r : rayon ou liste."""
        P = np.asarray(P, float); m = len(P); r = np.full(m, r, float) if np.isscalar(r) else np.asarray(r, float); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); x = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x); an = np.linspace(0, 2 * np.pi, n + 1); V, N, U = [], [], []; L = 0
        for i in range(m):
            x = x - T[i] * (x @ T[i]); x /= np.linalg.norm(x); y = np.cross(T[i], x); q = np.cos(an)[:, None] * x + np.sin(an)[:, None] * y; L += np.linalg.norm(P[i] - P[i - 1]) if i else 0; V.append(P[i] + q * r[i]); N.append(q); U.append(np.stack([an * r.max(), np.full(n + 1, L)], 1))
        F = []; V, N, U = np.concatenate(V), np.concatenate(N), np.concatenate(U)
        for i in range(m - 1):
            for j in range(n): p, q = i * (n + 1) + j, (i + 1) * (n + 1) + j; F += [(p, p + 1, q + 1), (p, q + 1, q)]
        if bouts:
            for i, sg in ((0, -1), (m - 1, 1)):
                k = len(V); V = np.vstack([V, P[i][None]]); N = np.vstack([N, T[i][None] * sg]); U = np.vstack([U, [[0, 0]]]); F += [(k, i * (n + 1) + j + (sg < 0), i * (n + 1) + j + (sg > 0)) for j in range(n)]
        sp = np.repeat(np.broadcast_to(souple, m), n + 1) if np.ndim(souple) else np.full(m * (n + 1), souple); sp = np.r_[sp, [0] * (len(V) - len(sp))]
        return s.brut(V, N, U, F, mat, col, lueur, sp)
    def tour(s, c, profil, n=16, mat='uni', col='#ffffff', lueur=0, dur=40):
        """Objet tourné : profil = [(rayon, hauteur)…] de bas en haut."""
        c = np.asarray(c, float); pr = np.asarray(profil, float); seg = np.diff(pr, axis=0); nr = np.stack([seg[:, 1], -seg[:, 0]], 1); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9); an = np.linspace(0, 2 * np.pi, n + 1); V, N, U, F = [], [], [], []; k = 0; L = 0
        for i in range(len(seg)):
            def nm(o): return nr[i] if o < 0 or o >= len(nr) or nr[i] @ nr[o] < math.cos(R_(dur)) else (nr[i] + nr[o]) / np.linalg.norm(nr[i] + nr[o])
            l = np.linalg.norm(seg[i])
            for p, m, w in ((pr[i], nm(i - 1), L), (pr[i + 1], nm(i + 1), L + l)): V.append(np.stack([np.cos(an) * p[0], np.full(n + 1, p[1]), -np.sin(an) * p[0]], 1) + c); N.append(np.stack([np.cos(an) * m[0], np.full(n + 1, m[1]), -np.sin(an) * m[0]], 1)); U.append(np.stack([an * pr[:, 0].max(), np.full(n + 1, w)], 1))
            L += l
            for j in range(n): p, q = k + j, k + n + 1 + j; F += [(p, p + 1, q + 1), (p, q + 1, q)]
            k += 2 * (n + 1)
        return s.brut(np.concatenate(V), np.concatenate(N), np.concatenate(U), F, mat, col, lueur)
    def boule(s, c, r, n=12, mat='uni', col='#ffffff', lueur=0, bruit=0, graine=0, plat=1., souple=0):
        c = np.asarray(c, float); r = np.broadcast_to(np.asarray(r, float), 3); m = max(4, n // 2 + 1); th, ph = np.meshgrid(np.linspace(0, np.pi, m), np.linspace(0, 2 * np.pi, n + 1), indexing='ij'); d = np.stack([np.sin(th) * np.cos(ph), np.cos(th), -np.sin(th) * np.sin(ph)], -1).reshape(-1, 3); k = np.ones(len(d))
        if bruit: rg = np.random.default_rng(graine); w = rg.normal(size=(7, 3)) * 2.2; k = 1 + bruit * np.sin(d @ w.T + rg.uniform(0, 6.28, 7)).mean(1) * 2
        V = d * r * k[:, None]; F = []
        for i in range(m - 1):
            for j in range(n):
                p, q = i * (n + 1) + j, (i + 1) * (n + 1) + j
                if i: F.append((p, q + 1, p + 1))
                if i < m - 2: F.append((p, q, q + 1))
                if not i: pass
        F = [f for f in F] + [(j, n + 1 + j, n + 2 + j) for j in range(n)] if False else F
        F = []; 
        for i in range(m - 1):
            for j in range(n): p, q = i * (n + 1) + j, (i + 1) * (n + 1) + j; F += ([(p, q, q + 1)] if i < m - 1 and True else []) + ([(p, q + 1, p + 1)] if i else [])
        F = np.array(F); a, b, cc = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; ok = np.linalg.norm(np.cross(b - a, cc - a), axis=1) > 1e-12; F = F[ok]; nn = d / r; nn /= np.linalg.norm(nn, axis=1, keepdims=True)
        if bruit: nn = normales(V, F, soude=True)
        return s.brut(V + c, nn, np.stack([ph.ravel() * r.max(), th.ravel() * r.max()], 1), F, mat, col, lueur, souple)
    def quad(s, a, b, c, d, mat='uni', col='#ffffff', uv=None, lueur=0, double=False):
        P = np.array([a, b, c, d], float); n = np.cross(P[1] - P[0], P[3] - P[0]); n /= np.linalg.norm(n); L1, L2 = np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0]); uv = uv if uv is not None else [(0, 0), (L1, 0), (L1, L2), (0, L2)]; s.brut(P, np.tile(n, (4, 1)), uv, [(0, 1, 2), (0, 2, 3)], mat, col, lueur)
        if double: s.brut(P, np.tile(-n, (4, 1)), uv, [(0, 2, 1), (0, 3, 2)], mat, col, lueur)
        return s
    def affiche(s, a, b, c, d, nom, lueur=0, double=False): return s.quad(a, b, c, d, AFFICHE, '#ffffff', _uv_affiche(nom), lueur, double)
    def panneau_image(s, c, l, h, nom, r=None, lueur=0):
        """Image de l'atlas `affiches.py` posée en rectangle centré en c, tournée de r, regardant +Z."""
        with s.la(c, r): s.affiche((-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), (-l / 2, h / 2, 0), nom, lueur)
        return s
    def prisme(s, poly, h, mat='uni', col='#ffffff', axe='y', bouts=True, lueur=0):
        """Contour 2D (sens direct vu de dessus) extrudé de 0 à h le long de l'axe."""
        p = np.asarray(poly, float); m = len(p); ax = {'y': lambda x, z, y: np.stack([x, y, -z], -1), 'z': lambda x, y, z: np.stack([x, y, z], -1), 'x': lambda z, y, x: np.stack([x, y, -z], -1)}[axe]; V, N, U, F = [], [], [], []; k = 0; L = 0
        for i in range(m):
            a, b = p[i], p[(i + 1) % m]; e = b - a; l = np.linalg.norm(e); n = np.array([e[1], -e[0]]) / max(l, 1e-9); q = ax(np.array([a[0], b[0], b[0], a[0]]), np.array([a[1], b[1], b[1], a[1]]), np.array([0, 0, h, h], float)); V.append(q); N.append(np.tile(ax(np.array([n[0]]), np.array([n[1]]), np.zeros(1)), (4, 1))); U.append([(L, 0), (L + l, 0), (L + l, h), (L, h)]); F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; k += 4; L += l
        if bouts:
            T = _oreilles(p)
            for z, sg in ((h, 1), (0, -1)): V.append(ax(p[:, 0], p[:, 1], np.full(m, float(z)))); N.append(np.tile(ax(np.zeros(1), np.zeros(1), np.ones(1) * sg), (m, 1))); U.append(p); F += [tuple(k + i for i in (t if sg > 0 else t[::-1])) for t in T]; k += m
        return s.brut(np.concatenate(V), np.concatenate(N), np.concatenate([np.asarray(u, float) for u in U]), F, mat, col, lueur)
    def mail(s, v, f, mat='uni', col='#ffffff', lisse=True, angle=50, ech_uv=1., lueur=0, souple=0):
        """Maillage libre ; uv projetées par axe dominant."""
        v, f = np.asarray(v, float), np.asarray(f, int)
        if not lisse: c_ = np.asarray(col)[f].reshape(-1, 3) if not isinstance(col, str) and np.ndim(col) == 2 else col; v = v[f].reshape(-1, 3); f = np.arange(len(v)).reshape(-1, 3); col = c_
        n = normales(v, f); a = np.abs(n).argmax(1); u = np.where(a[:, None] == 0, v[:, [2, 1]], np.where(a[:, None] == 1, v[:, [0, 2]], v[:, [0, 1]])) * ech_uv; return s.brut(v, n, u, f, mat, col, lueur, souple)
def normales(v, f, soude=False):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); idx = np.arange(len(v))
    if soude: _, idx = np.unique(np.round(v, 5), axis=0, return_inverse=True); idx = idx.ravel()
    n = np.zeros((idx.max() + 1, 3)); [np.add.at(n, idx[f[:, i]], fn) for i in range(3)]; n = n[idx]; return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def _oreilles(p):
    idx = list(range(len(p))); T = []; aire = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    if aire < 0: idx = idx[::-1]
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); garde = 0
    while len(idx) > 3 and garde < 9999:
        garde += 1
        for i in range(len(idx)):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if cr(p[a], p[b], p[c]) <= 1e-12: continue
            if any(cr(p[a], p[b], p[q]) >= 0 and cr(p[b], p[c], p[q]) >= 0 and cr(p[c], p[a], p[q]) >= 0 for q in idx if q not in (a, b, c)): continue
            T.append((a, b, c)); idx.pop(i); break
        else: break
    T.append(tuple(idx[:3])); return T
_aff = None
def _uv_affiche(nom):
    global _aff
    if _aff is None: _aff = json.load(open(os.path.join(ICI, '..', 'res', 'affiches.json')))
    x, y, w, h = _aff[nom]; return [(x, y + h), (x + w, y + h), (x + w, y), (x, y)]
class Monde:
    """Un lieu complet. Les grandes surfaces (murs, sols, terrains) reçoivent une carte de lumière ; les objets un volume de lumière."""
    def __init__(s, nom, densite=9., couches=('normal',), ciel=None, volume=(.7, .8), nav=.25, brouillard=None):
        s.nom, s.dens, s.couches, s.vol, s.pasnav = nom, densite, list(couches), volume, nav; s.pans, s.zones, s.objets, s.poses, s.lampes, s.rep, s.fixes, s.solides, s.halos = [], [], {}, [], [], {}, {}, [], []; s.z = 0; s.ciel = ciel or {}; s.brouillard = brouillard; s.terrains = []; s.portes = []; s.decors = {}
    def zone(s, nom, a, b, ext=False, **k): s.zones.append(dict(nom=nom, a=[float(x) for x in a], b=[float(x) for x in b], ext=ext, **k)); s.z = len(s.zones) - 1; return s.z
    def _zone(s, p):
        """Zone la plus petite qui contient p."""
        m, k = 1e18, s.z
        for i, z in enumerate(s.zones):
            if all(z['a'][j] - .02 <= p[j] <= z['b'][j] + .02 for j in range(3)):
                v = np.prod([z['b'][j] - z['a'][j] for j in range(3)])
                if v < m: m, k = v, i
        return k
    @property
    def fixe(s): return s.fixes.setdefault(s.z, Forme())
    def pan(s, o, u, v, mat='uni', col='#ffffff', solide=True, uv0=(0, 0), dens=None, lueur=0, tour_uv=False, bord=None):
        """Rectangle : coin o, côtés u et v ; la face visible est du côté u×v."""
        o, u, v = [np.asarray(x, float) for x in (o, u, v)]; n = np.cross(u, v); n /= np.linalg.norm(n); s.pans.append(dict(o=o, u=u, v=v, n=n, mat=M[mat] if isinstance(mat, str) else mat, col=coul(col), uv0=uv0, dens=dens or s.dens, zone=s._zone(o + (u + v) / 2 + n * .1), solide=solide, lueur=lueur, tuv=tour_uv)); return s
    def _rects(s, L, H, trous):
        """Découpe [0,L]×[0,H] moins des trous (x0,x1,y0,y1) en rectangles."""
        xs = sorted({0., L, *[min(max(t[i], 0), L) for t in trous for i in (0, 1)]}); out = []
        for x0, x1 in zip(xs[:-1], xs[1:]):
            if x1 - x0 < 1e-4: continue
            m = (x0 + x1) / 2; bl = sorted([(max(t[2], 0), min(t[3], H)) for t in trous if t[0] < m < t[1]]); y = 0
            for a, b in bl:
                if a > y + 1e-4: out.append((x0, x1, y, a))
                y = max(y, b)
            if y < H - 1e-4: out.append((x0, x1, y, H))
        fus = []  # réunit les bandes voisines identiques
        for r in out:
            for i, q in enumerate(fus):
                if abs(q[1] - r[0]) < 1e-4 and abs(q[2] - r[2]) < 1e-4 and abs(q[3] - r[3]) < 1e-4: fus[i] = (q[0], r[1], q[2], q[3]); break
            else: fus.append(r)
        return fus
    def mur(s, a, b, h, y=0., ep=.16, trous=(), A=('platre', '#d9d3e2'), B=None, bas=None, plinthe='#4a4358', cadre=None, dessus=True, corniche=None):
        """Mur de a=(x,z) à b=(x,z), épaisseur ep centrée sur la ligne, trous = [(debut, fin, bas, haut)] en mètres le long du mur.
        A : (matière, couleur) du côté gauche en allant de a vers b ; B : côté droit. bas : (hauteur, matière, couleur) d'un soubassement (ou (coteA, coteB))."""
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; g = np.array([d[1], -d[0]]); B = A if B is None else B; bas = bas if isinstance(bas, tuple) and bas and (bas[0] is None or isinstance(bas[0], tuple)) else (bas, bas); P3 = lambda t, hh, c: np.array([a[0] + d[0] * t + g[0] * c, y + hh, a[1] + d[1] * t + g[1] * c]); D3 = np.array([d[0], 0, d[1]]); G3 = np.array([g[0], 0, g[1]])
        for c, mt, sb in ((1, A, bas[0]), (-1, B, bas[1])):
            if mt is None: continue
            bandes = [(0, h, mt)] if not sb else [(0, sb[0], (sb[1], sb[2])), (sb[0], h, mt)]
            for y0, y1, m in bandes:
                for x0, x1, z0, z1 in s._rects(L, y1 - y0, [(t[0], t[1], t[2] - y0, t[3] - y0) for t in trous]):
                    if c > 0: s.pan(P3(x0, y0 + z0, ep / 2), D3 * (x1 - x0), (0, z1 - z0, 0), m[0], m[1], uv0=(x0, y0 + z0)) if np.cross(D3, [0, 1, 0]) @ G3 > 0 else s.pan(P3(x1, y0 + z0, ep / 2), -D3 * (x1 - x0), (0, z1 - z0, 0), m[0], m[1], uv0=(-x1, y0 + z0))
                    else: s.pan(P3(x1, y0 + z0, -ep / 2), -D3 * (x1 - x0), (0, z1 - z0, 0), m[0], m[1], uv0=(-x1, y0 + z0)) if np.cross(D3, [0, 1, 0]) @ G3 > 0 else s.pan(P3(x0, y0 + z0, -ep / 2), D3 * (x1 - x0), (0, z1 - z0, 0), m[0], m[1], uv0=(x0, y0 + z0))
            z0_ = s.z; ouv = [(t[0], t[1]) for t in trous if t[2] < .1]
            if plinthe or sb:
                t = 0; seg = []
                for o in sorted(ouv) + [(L, L)]:
                    if o[0] > t + .02: seg.append((t, o[0]))
                    t = max(t, o[1])
                for t0, t1 in seg:
                    m_ = P3((t0 + t1) / 2, 0, c * (ep / 2 + .1)); s.z = s._zone(m_ + [0, .1, 0]); an = -math.degrees(math.atan2(d[1], d[0]))
                    if plinthe: s.fixe.boite(P3((t0 + t1) / 2, .05, c * (ep / 2 + .009)), (t1 - t0, .10, .022), 'bois', plinthe, .006, an, decoupe=.8, bois=0)
                    if sb and sb[0] < h - .3: s.fixe.boite(P3((t0 + t1) / 2, sb[0], c * (ep / 2 + .008)), (t1 - t0, .035, .02), 'bois', plinthe or nuance(sb[2], .7), .006, an, decoupe=.8, bois=0)
            s.z = z0_
        cm = cadre or nuance(A[1] if A else B[1], .82)
        for t0, t1, y0, y1 in trous:  # tableaux des ouvertures
            n_ = np.cross(D3, [0, 1, 0]) @ G3 > 0; W = G3 * ep; q = lambda o, u, v: s.pan(o, u, v, 'bois', cm)
            q(P3(t0, y0, -ep / 2), W, (0, y1 - y0, 0)) if not n_ else q(P3(t0, y0, ep / 2), -W, (0, y1 - y0, 0)); q(P3(t1, y0, ep / 2), -W, (0, y1 - y0, 0)) if not n_ else q(P3(t1, y0, -ep / 2), W, (0, y1 - y0, 0))
            if y1 < h - .02: q(P3(t0, y1, -ep / 2), D3 * (t1 - t0), W) if np.cross(D3, W)[1] < 0 else q(P3(t0, y1, ep / 2), D3 * (t1 - t0), -W)
            if y0 > .05: q(P3(t0, y0, -ep / 2), D3 * (t1 - t0), W) if np.cross(D3, W)[1] > 0 else q(P3(t0, y0, ep / 2), D3 * (t1 - t0), -W)
        if dessus: s.pan(P3(0, h, -ep / 2), D3 * L, G3 * ep, 'platre', '#332e3c') if np.cross(D3, G3)[1] > 0 else s.pan(P3(0, h, ep / 2), D3 * L, -G3 * ep, 'platre', '#332e3c')
        for t0, t1 in ((0, 0), (L, L)):  # bouts
            sg = -1 if t0 == 0 else 1; o, w = P3(t0, 0, -ep / 2), G3 * ep; ok = np.cross(w, [0, 1, 0]) @ D3 * sg > 0; m = A or B; s.pan(o if ok else o + w, w if ok else -w, (0, h, 0), m[0], m[1])
        return s
    def sol(s, x0, z0, x1, z1, y=0., mat='carrelage', col='#b9b3c6', trous=(), solide=True, uv0=None):
        for a, b, c, d in s._rects(x1 - x0, z1 - z0, [(t[0] - x0, t[2] - x0, t[1] - z0, t[3] - z0) for t in trous]): s.pan((x0 + a, y, z0 + d), (b - a, 0, 0), (0, 0, c - d), mat, col, solide, (x0 + a, -(z0 + d)))
        return s
    def plafond(s, x0, z0, x1, z1, y, mat='dalle', col='#cfcad8', trous=()):
        for a, b, c, d in s._rects(x1 - x0, z1 - z0, [(t[0] - x0, t[2] - x0, t[1] - z0, t[3] - z0) for t in trous]): s.pan((x0 + a, y, z0 + c), (b - a, 0, 0), (0, 0, d - c), mat, col, True, (x0 + a, z0 + c))
        return s
    def terrain(s, x0, z0, x1, z1, haut, pas=1., mat='neige', col='#d8d6e4', dens=None, solide=True, melange=None):
        """Sol vallonné : haut(x, z) vectorisé -> y. mat : nom ou fonction (x,z,ny)->indices ; col : couleur ou fonction (x,z,ny)->(n,3)."""
        nx, nz = max(1, round((x1 - x0) / pas)), max(1, round((z1 - z0) / pas)); gx, gz = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1); X, Z = np.meshgrid(gx, gz, indexing='ij'); Y = haut(X, Z); e = pas * .5; N = np.stack([haut(X - e, Z) - haut(X + e, Z), np.full(X.shape, 2 * e), haut(X, Z - e) - haut(X, Z + e)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
        s.terrains.append(dict(x0=x0, z0=z0, x1=x1, z1=z1, X=X, Y=Y, Z=Z, N=N, mat=(np.full(X.shape, M[mat]) if isinstance(mat, str) else mat(X, Z, N[..., 1])), col=(np.tile(np.array(coul(col), float), X.shape + (1,)) if isinstance(col, (str, tuple)) else col(X, Z, N[..., 1])), dens=dens or s.dens * .35, haut=haut, solide=solide)); return s
    def objet(s, nom, forme, solide='boite', ombre=True, double=False, portee=60.):
        """Déclare un objet répétable. solide : 'boite' (englobante), 'propre' (boîtes ajoutées avec solide=True / .solide), 'maille' ou None."""
        s.objets[nom] = dict(g=forme.fini(), boites=forme.boites, solide=solide, ombre=ombre, portee=portee, lampes=forme.lampes); return s
    def pose(s, nom, p, r=0., e=1., teinte='#ffffff', solide=True, zone=None): s.poses.append(dict(o=nom, p=np.asarray(p, float), r=rot3(r), rr=r, e=e, t=coul(teinte), s=solide, z=s._zone(np.asarray(p, float) + [0, .2, 0]) if zone is None else zone)); return len(s.poses) - 1
    def mail(s, v, f, mat='roche', col='#8b8696', solide=True, zone=None):
        """Grand maillage unique (grotte, rocher) éclairé sommet par sommet avec précision."""
        fm = Forme(); fm.mail(v, f, mat, col); g = fm.fini(); g['solide'] = solide; g['z'] = s._zone(g['v'].mean(0)) if zone is None else zone; s.decors[len(s.decors)] = g; return s
    def lampe(s, p, col='#fff1dc', force=1., couche='normal', type='point', r=.06, dir=(0, -1, 0), cone=60, taille=(1.2, .2), rot=0, portee=None, halo=None, nom=None, cuite=True):
        """type : point | spot | plaque (néon, regarde vers le bas) | soleil (dir). force ≈ éclairement reçu à 1 m (point) ou direct (soleil). halo : rayon de la lueur affichée."""
        s.lampes.append(dict(p=np.asarray(p, float), c=(np.array(coul(col)) / 255) ** 2.2 * force * (1. if type == 'soleil' else 2.6), couche=couche, type=type, r=r, d=np.asarray(dir, float) / np.linalg.norm(dir), cone=math.cos(R_(cone / 2)), t=taille, R=rot3(rot), portee=portee or max(3., math.sqrt(force * max((np.array(coul(col)) / 255) ** 2.2) / .004)), halo=halo, nom=nom, cuite=cuite)); return s
    def repere(s, nom, p, r=0., **k): s.rep[nom] = dict(p=[round(float(x), 3) for x in p], r=round(R_(r), 4), **k); return s
    def bloc(s, c, t, r=None): s.solides.append((np.asarray(c, float), np.asarray(t, float) / 2, rot3(r))); return s
    def cuire(s, **k): from cuisson import cuire; return cuire(s, **k)
