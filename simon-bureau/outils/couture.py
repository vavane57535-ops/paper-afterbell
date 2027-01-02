"""La boîte à couture des peluches : tubes, mèches, coussins, écussons, membres, et l'assemblage final (normales, creux, poids).
Unité : 1 = un centième de l'image d'origine (la peluche debout en fait environ 13). Y vers le haut, Z vers celui qui regarde, +X à sa droite.
Chaque pièce est un tube de tranches (superellipses) ou un petit coussin plat ; les os ont tous la même orientation au repos."""
import struct, sys, os
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
A = np.array; ici = os.path.dirname(os.path.abspath(__file__))
HX, PY, K, TY = 605., 660., 100., 6.28                # l'image : milieu, menton, points par unité ; la tête commence à cette hauteur
CHEV = (45, 32, 46); CC, CR = A([0, 2.42, -.05]), A([2.74, 2.52, 2.40])   # les cheveux : couleur, centre et demi-tailles du crâne coiffé
def regle(**o): globals().update(o)                   # chaque peluche a son image et son crâne

# ── le squelette : nom, parent, place
OS = [('racine', None, (0, 0, 0)), ('bassin', 'racine', (0, 3.3, 0)), ('ventre', 'bassin', (0, 4.2, 0)), ('torse', 'ventre', (0, 5.2, 0)), ('tete', 'torse', (0, 6.3, 0))]
for s, x in (('G', 1), ('D', -1)):
    OS += [('bras_' + s, 'torse', (x * 1.38, 5.95, 0)), ('avant_' + s, 'bras_' + s, (x * 2.16, 5.28, .05)), ('main_' + s, 'avant_' + s, (x * 2.94, 4.61, .10)),
           ('cuisse_' + s, 'bassin', (x * .84, 3.1, 0)), ('jambe_' + s, 'cuisse_' + s, (x * .92, 1.95, .04)), ('pied_' + s, 'jambe_' + s, (x * .98, .80, 0))]
place = {n: A(p, float) for n, _, p in OS}
def os_(n, parent, p): OS.append((n, parent, tuple(np.round(p, 4).tolist()))); place[n] = A(p, float)

P = []                                                # les pièces : sommets, faces, couleur, poils, poids
def piece(V, F, c, poids, poil=1., visage=0., lustre=0.):
    V = np.asarray(V, float); n = len(V); C = np.broadcast_to(A(c, float), (n, 3)) if np.ndim(c) < 2 else A(c, float)
    if CLAIR: poil = np.where(C.mean(1) > 200, np.minimum(poil, .42), poil)
    w = poids(V) if callable(poids) else {poids: np.ones(n)}
    P.append(dict(V=V, F=np.asarray(F, int), C=np.array(C), W=w, poil=np.broadcast_to(poil, n).astype(float), vis=np.broadcast_to(visage, n).astype(float), lus=np.broadcast_to(lustre, n).astype(float)))

def lisse(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def courbe(pts, n):                                   # Catmull-Rom, pas régulier
    p = A(pts, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(len(p) - 1):
        a, b, c, d = q[i:i + 4]; t = np.linspace(0, 1, 24, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    o = np.vstack(o + [p[-1:]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; return A([np.interp(np.linspace(0, l[-1], n), l, o[:, k]) for k in range(o.shape[1])]).T
JUSTE = CLAIR = False                                 # réglages des peluches suivantes : largeurs régulières ; pas de peluchage sur les tissus clairs
def profil(v, n):
    t = np.linspace(0, 1, n)
    if JUSTE and len(v) > 2: from scipy.interpolate import PchipInterpolator; return PchipInterpolator(np.linspace(0, 1, len(v)), v)(t)
    return np.interp(t, np.linspace(0, 1, len(v)), v) if len(v) < 3 else courbe(np.c_[np.linspace(0, 1, len(v)), v], n)[:, 1]
def norme(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def tube(C, U, W, a, b, m=16, e=2., lentille=0., bouts=(1, 1), ferme=False):
    """anneaux : centre C, axes U (largeur) et W (épaisseur), demi-tailles a et b ; rend sommets, faces, (t, angle)"""
    n = len(C); th = np.arange(m) / m * 2 * np.pi; c, s = np.cos(th), np.sin(th); f = lambda x: np.sign(x) * np.abs(x) ** (2 / e); u, w = f(c), f(s) * np.abs(s) ** lentille
    V = C[:, None] + U[:, None] * (np.reshape(a, (n, -1)) * u)[..., None] + W[:, None] * (np.reshape(b, (n, -1)) * w)[..., None]; V = V.reshape(-1, 3); F = []
    for i in range(n if ferme else n - 1):
        j = (i + 1) % n
        for k in range(m): q = (k + 1) % m; F += [(i * m + k, i * m + q, j * m + q), (i * m + k, j * m + q, j * m + k)]
    V = list(V)
    if not ferme:
        for cote, i in ((0, 0), (1, n - 1)):
            if not bouts[cote]: continue
            V.append(C[i]); z = len(V) - 1
            for k in range(m): q = (k + 1) % m; F.append((z, i * m + q, i * m + k) if cote == 0 else (z, i * m + k, i * m + q))
    V, F = A(V), A(F); v0, v1, v2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]                                  # le volume doit être positif
    if np.einsum('ij,ij->', v0 - V.mean(0), np.cross(v1 - V.mean(0), v2 - V.mean(0))) < 0: F = F[:, ::-1]
    return V, F
def reperes(C, dehors):                               # largeur et épaisseur d'une mèche, « dehors » = le côté que l'on voit
    T = norme(np.gradient(C, axis=0)); D = norme(dehors - T * np.sum(dehors * T, 1, keepdims=True)); return norme(np.cross(T, D)), D

# ── la tête, en coordonnées de l'image
def t(px, py): return A([(px - HX) / K, (PY - py) / K])
def devant(x, y, plus=0.): q = 1 - (x / CR[0]) ** 2 - ((y - CC[1]) / CR[1]) ** 2; return CC[2] + CR[2] * np.sqrt(np.maximum(q, .0)) + plus
NM = 0
def meche(pts, larg, ep, dehors=None, plus=None, z=None, n=15, m=10, souple=1, c=None, nom=None, bouts=(1, 1), k0=.30, parent='tete', poil=1., vis=0.):
    """pts : points de l'image ; larg : largeurs (px) ; plus : hauteur au-dessus du crâne, ou z : profondeur donnée"""
    global NM; c = CHEV if c is None else c; p = A([t(*q) for q in pts]); h = len(p)
    if z is None: pl = A(plus if np.ndim(plus) else [plus] * h, float); zz = devant(p[:, 0], p[:, 1]) + pl
    else: zz = A(z if np.ndim(z) else [z] * h, float)
    C = courbe(np.c_[p, zz], n); a = np.maximum(profil(larg, n) / (2 * K) * (np.interp(np.linspace(0, 1, n), [0, .08, .20], [.42, .86, 1]) if JUSTE else 1), .012); b = np.maximum(ep * (a / a.max()) ** .75, .010)
    D = norme((C - CC) / CR ** 2) if dehors is None else np.broadcast_to(norme(A(dehors, float)), C.shape); U, W = reperes(C, D); V, F = tube(C + [0, TY, 0], U, W, a, b, m, 2., .30, bouts); tt = np.r_[np.repeat(np.linspace(0, 1, n), m), [0] * bouts[0], [1] * bouts[1]]
    if callable(c): c = c(tt)
    if souple:
        nm = nom or f'm{NM}'; NM += 1; i = [int(n * k) for k in np.linspace(k0, .92, souple + 1)[:-1]] + [n - 1]; par = parent; noms = []
        for j, q in enumerate(i): os_(f'{nm}_{j}', par, C[q] + [0, TY, 0]); par = f'{nm}_{j}'; noms.append(par)
        g = A(i) / (n - 1)
        def w(_):
            o = {parent: np.ones(len(tt))}
            for j in range(souple): k = lisse((tt - (g[j] - .22)) / (.44 if j == 0 else .30)); av = o[parent if j == 0 else noms[j - 1]]; o[noms[j]] = av * k; o[parent if j == 0 else noms[j - 1]] = av * (1 - k)
            return o
        piece(V, F, c, w, poil, vis)
    else: piece(V, F, c, parent, poil, vis)
    return C

def sphere(c, r, nu=40, nv=26, f=None):
    th = np.linspace(0, np.pi, nv + 1)[1:-1]; ph = np.arange(nu) / nu * 2 * np.pi; T, H = np.meshgrid(th, ph, indexing='ij'); d = np.stack([np.sin(T) * np.sin(H), np.cos(T), np.sin(T) * np.cos(H)], -1).reshape(-1, 3); d = np.vstack([d, [0, 1, 0], [0, -1, 0]])
    V = A(c, float) + d * A(r, float); V = f(V, d) if f else V; F = []; L = nv - 1
    for i in range(L - 1):
        for k in range(nu): q = (k + 1) % nu; F += [(i * nu + k, (i + 1) * nu + k, (i + 1) * nu + q), (i * nu + k, (i + 1) * nu + q, i * nu + q)]
    for k in range(nu): q = (k + 1) % nu; F += [(L * nu, k, q), (L * nu + 1, (L - 1) * nu + q, (L - 1) * nu + k)]
    return V, A(F)

def visage(V, d):                                     # des joues basses et pleines, un menton presque plat, le devant aplani pour la broderie
    y = V[:, 1] - TY; j = np.exp(-((y - 1.0) / 1.1) ** 2); V = V.copy(); V[:, 0] *= 1 + .075 * j; f = d[:, 2] > 0; V[f, 2] = np.where(True, V[f, 2], 0) ; z = V[:, 2]; V[:, 2] = np.where(z > 0, 2.06 * np.tanh(z / 2.06 * 1.16) / np.tanh(1.16), z); return V
# la calotte : elle couvre le dessus et l'arrière, et rentre sous les mèches devant
def calotte():
    nu, nv = 44, 17; V = []; ph = np.arange(nu) / nu * 2 * np.pi
    bas = np.interp(np.abs((ph + np.pi) % (2 * np.pi) - np.pi), [0, .6, .85, 1.1, 1.45, 1.9, np.pi], [1.06, 1.14, 1.40, 1.86, 2.02, 2.45, 2.62])  # jusqu'où descendent les cheveux, selon le côté
    for i in range(nv):
        for k in range(nu):
            q = (i + 1) / nv; th = bas[k] * q; d = A([np.sin(th) * np.sin(ph[k]), np.cos(th), np.sin(th) * np.cos(ph[k])]); g = 1 - .15 * lisse((q - .86) / .14); ar = max(0., -d[2]); V.append([0, TY + CC[1], CC[2]] + d * (CR * A([.99, 1., .985]) + [0, 0, .34 * ar]) * g)
    V.append([0, TY + CC[1] + CR[1], CC[2]]); F = []
    for i in range(nv - 1):
        for k in range(nu): q = (k + 1) % nu; F += [(i * nu + k, (i + 1) * nu + k, (i + 1) * nu + q), (i * nu + k, (i + 1) * nu + q, i * nu + q)]
    for k in range(nu): F.append((nv * nu, k, (k + 1) % nu))
    piece(V, F, CHEV, 'tete')
def devant_de(x, y):                                  # la hauteur de ce qui est déjà cousu, vu de face
    sc = rs.EmbreeScene(); [TriangleMesh(sc, p['V'][p['F']].astype('f4')) for p in P]; n = len(x); h = sc.run(np.c_[x, y + TY, np.full(n, 9.)].astype('f4'), np.tile([0, 0, -1.], (n, 1)).astype('f4'), np.full(n, 99, 'f4'), query='DISTANCE'); return 9. - h

# ── le corps
def w_torse(V): y = V[:, 1]; a = lisse((y - 3.6) / 1.2); b = lisse((y - 4.5) / 1.2); return {'bassin': 1 - a, 'ventre': a * (1 - b), 'torse': a * b}
Y = A([3.72, 3.95, 4.3, 4.8, 5.3, 5.75, 6.15, 6.45, 6.72]); AA = A([1.50, 1.60, 1.66, 1.64, 1.56, 1.42, 1.18, .86, .55]); BB = A([1.10, 1.20, 1.27, 1.26, 1.18, 1.05, .88, .68, .48]); ETO = 2.35
def demi(y): return np.interp(y, Y, AA), np.interp(y, Y, BB)
def face(x, y, plus=0.): a, b = demi(y); return b * np.maximum(1 - np.abs(x / a) ** ETO, .0) ** (1 / ETO) + plus
def coussin(poly, centre, ep, c, plus=.0, n=56, poids=w_torse, surf=face, poil=.35, lustre=0.):
    """un écusson cousu à plat sur le devant : contour (étoilé autour du centre), bombé"""
    q = np.vstack([poly, poly[:1]]).astype(float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s = np.linspace(0, l[-1], n, endpoint=False); s = np.unique(np.r_[s, l[:-1]]); n = len(s); B = np.c_[np.interp(s, l, q[:, 0]), np.interp(s, l, q[:, 1])]; centre = A(centre, float); V = []; k_ = [(1., -.05), (1., ep * .55), (.94, ep), (.72, ep * 1.06), (.40, ep * 1.08)]
    for k, z in k_: X = centre + (B - centre) * k; V += list(np.c_[X, surf(X[:, 0], X[:, 1]) + plus + z])
    V.append([*centre, surf(centre[0], centre[1]) + plus + ep * 1.08]); F = [f for i in range(len(k_) - 1) for k in range(n) for f in ((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n), (i * n + k, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))] + [((len(k_) - 1) * n + k, (len(k_) - 1) * n + (k + 1) % n, len(V) - 1) for k in range(n)]
    V, F = A(V), A(F); d = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2].sum(); piece(V, F if d > 0 else F[:, ::-1], c, poids, poil, 0., lustre)
rect = lambda cx, cy, w, h: A([[cx - w, cy - h], [cx + w, cy - h], [cx + w, cy + h], [cx - w, cy + h]])
def anneau(pts, r, c, m=12, n=32, e=2., poids='torse', poil=1.):
    C = courbe(pts, n); D = norme(np.c_[C[:, 0], 0 * C[:, 0] + .9, C[:, 2]]); U, W = reperes(C, D); q = profil(r, n); V, F = tube(C, U, W, q * 1.15, q, m, e); piece(V, F, c, poids, poil)

# ── les membres : des boudins mous, les poids glissent tout du long
def boudin(a, b_, c, ra, n, m=18, cou=None, extra=(0, 0), c2=None):
    a, b_, c = place[a], place[b_], place[c]; l1, l2 = np.linalg.norm(b_ - a), np.linalg.norm(c - b_); d1, d2 = (b_ - a) / l1, (c - b_) / l2; C = courbe([a - d1 * extra[0], a, b_, c, c + d2 * extra[1]] if extra[1] else [a - d1 * extra[0], a, b_, c], n); T = norme(np.gradient(C, axis=0)); ref = np.tile([0, 0, 1.], (n, 1)); U = norme(np.cross(T, ref)); W = norme(np.cross(U, T)); r = profil(ra, n) if len(ra) != n else A(ra); s = np.sum((C - a) * d1, 1); return C, U, W, r, s, l1, l2
def poids_membre(noms, haut, l1, l2):
    def f(V, h=noms):
        A0, B0, C0 = [place[x] for x in h]; d1 = (B0 - A0) / l1; d2 = (C0 - B0) / l2; s = np.sum((V - A0) * d1, 1) * .5 + .5 * (l1 + np.sum((V - B0) * d2, 1)); k0 = lisse((s + .28) / .62) if haut else np.ones(len(V)); k1 = lisse((s - l1 + .60) / 1.20); k2 = lisse((s - l1 - l2 + .18) / .40); o = {h[0]: k0 * (1 - k1), h[1]: k0 * k1 * (1 - k2), h[2]: k0 * k1 * k2}
        if haut: o[haut] = 1 - k0
        return o
    return f
def lacere(C, U, W, r, pw, L_, x, c=(24, 23, 25)):
    for i, a_, lg in L_:
        dv = lambda j, q: norme(W[j] * np.sign(W[j][2]) * np.cos(q) + U[j] * np.sign(U[j][0]) * np.sin(q)); K_, DD = [], []
        for k in np.linspace(-1, 1, 7): j = i + k * .9; j0 = int(np.clip(np.floor(j), 0, len(C) - 2)); f = j - j0; q = x * (a_ + k * lg * .55); d = norme(dv(j0, q) * (1 - f) + dv(j0 + 1, q) * f); K_.append(C[j0] * (1 - f) + C[j0 + 1] * f + d * ((r[j0] * (1 - f) + r[j0 + 1] * f) * .985 + .018)); DD.append(d)
        K_, DD = A(K_), A(DD); T_ = norme(np.gradient(K_, axis=0)); DD = norme(DD - T_ * np.sum(DD * T_, 1, keepdims=True)); V, F = tube(K_, norme(np.cross(T_, DD)), DD, A([.006, .03, .044, .046, .040, .026, .006]), np.full(7, .028), 6); piece(V, F, c, pw, .2)

# ── tout assembler : normales, creux, poids
def assemble(SKIN, sortie=None):
    noms = [o[0] for o in OS]; idx = {n: i for i, n in enumerate(noms)}; V = np.vstack([p['V'] for p in P]); nb = np.cumsum([0] + [len(p['V']) for p in P]); F = np.vstack([p['F'] + b0 for p, b0 in zip(P, nb)]); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V); [np.add.at(N, F[:, k], fn) for k in range(3)]; N = norme(N); N[np.linalg.norm(N, axis=1) < .5] = [0, 0, 1]
    def creux(V, N, portee=2.6, n=96):
        sc = rs.EmbreeScene(); TriangleMesh(sc, V[F].astype('f4')); r = np.random.default_rng(3); i = np.arange(n) + .5; z = np.sqrt(1 - i / n); ph = i * 2.399963; d = np.c_[np.sqrt(1 - z ** 2) * np.cos(ph), np.sqrt(1 - z ** 2) * np.sin(ph), z]; t_ = norme(np.cross(N, np.where(np.abs(N[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]))); b2 = np.cross(N, t_); o = np.zeros(len(V))
        for q in d: D = t_ * q[0] + b2 * q[1] + N * q[2]; h = sc.run((V + N * .035).astype('f4'), D.astype('f4'), np.full(len(V), portee, 'f4'), query='DISTANCE'); o += np.where(h < portee, 1 - (h / portee) ** .6, 0)
        return 1 - o / n
    ao = creux(V, N); W = np.zeros((len(V), len(OS)))
    for p, b0 in zip(P, nb):
        for n, w in p['W'].items(): W[b0:b0 + len(p['V']), idx[n]] += w
    ordre = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, ordre, 1); w4 /= w4.sum(1, keepdims=True); wi = np.round(w4 * 255).astype(int); wi[:, 0] += 255 - wi.sum(1)
    C = np.vstack([p['C'] for p in P]); poil, vis, lus = [np.concatenate([p[k] for p in P]) for k in ('poil', 'vis', 'lus')]; assert len(V) < 65536 and np.isfinite(V).all() and np.isfinite(ao).all()
    poilu = poil[F].min(1) > .45; F = np.vstack([F[poilu], F[~poilu]])
    sortie = sortie or os.path.join(ici, '..', 'res', SKIN + '.peluche')
    from visage import visage as brode
    img = np.asarray(brode(SKIN)); assert img.shape == (480, 640, 4)
    o = b'SIMP' + struct.pack('<4I', len(OS), len(V), F.size, int(poilu.sum()) * 3) + b''.join(n.encode().ljust(16, b'\0') + struct.pack('<i3f', idx[p] if p else -1, *place[n]) for n, p, _ in OS)
    som = np.zeros(len(V), dtype=[('p', '<f4', 3), ('n', 'i1', 4), ('c', 'u1', 4), ('m', 'u1', 4), ('o', 'u1', 4), ('w', 'u1', 4)])
    som['p'] = V; som['n'] = np.c_[np.round(N * 127), np.zeros(len(V))]; som['c'] = np.c_[C, np.round(ao * 255)].clip(0, 255); som['m'] = np.c_[poil * 255, vis * 255, lus * 255, 0 * poil].clip(0, 255); som['o'] = ordre; som['w'] = wi
    o += som.tobytes() + F.astype('<u2').tobytes() + img.tobytes(); open(sortie, 'wb').write(o)
    print(SKIN, len(P), 'pièces', int(poilu.sum()), 'triangles à poils,', len(V), 'sommets', len(F), 'triangles', len(OS), 'os', len(o) // 1024, 'Ko ; creux', ao.min().round(2), ao.mean().round(2), 'boîte', V.min(0).round(2), V.max(0).round(2))
