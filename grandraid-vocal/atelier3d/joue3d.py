"""Met le modèle 3D dans la pose d'une image (anim3d.py) et la calcule.
joue3d.py CLE rendu LISTE DOSSIER LARGEUR HAUTEUR ECH part/parts   -> une image par ligne « scene i yeux bouche » différente
joue3d.py CLE fiche SORTIE.json                                     -> scènes, longueurs et passages d'un mouvement à l'autre, pour l'appli"""
import sys, os, math, json, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from corps3d import *
from anim3d import Anim, CAN, IPS, PLI, unit
VUE = .47
def rot(ax, a): c, s = math.cos(a), math.sin(a); return np.array({'x': ((1, 0, 0), (0, c, -s), (0, s, c)), 'y': ((c, 0, s), (0, 1, 0), (-s, 0, c)), 'z': ((c, -s, 0), (s, c, 0), (0, 0, 1))}[ax], float)
def mat(R=np.eye(3), t=(0, 0, 0)): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M
def ap(M, V): return V @ M[:3, :3].T + M[:3, 3]
def liss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def base(f, p): f = unit(f); p = unit(p - (p @ f) * f); return np.stack([f, p, np.cross(f, p)], 1)
rd = math.radians
class Jeu:
    def __init__(s, cle, anim=None):
        s.c = c = Corps(cle); P, L = c.P, c.il; s.hanche = np.array((0, .02, -1.21)); B = {}
        for k, h in c.cote.items():
            S, E_, W = h['os']; R = h['repere']; B[k] = dict(S=S, l1=np.linalg.norm(E_ - S), l2=np.linalg.norm(W - E_), U=unit(E_ - S), F=unit(W - E_), H=R[:, 0], P=R[:, 1]); h['iman'] = L == h['manch']; h['ipied'] = np.isin(L, h['pied'] + (h['chaussette'],)); q = (h['ouverte'] - W) @ R[:, 0]; h['wm'] = liss(-.04, .17, q)[:, None]; h['R0h'] = base(B[k]['H'], B[k]['P']).T; h['R0c'] = base(s.manche(B[k]['F'], B[k]['H']), B[k]['P']).T
        s.B = B; s.a = (anim or Anim)(B); s.S = s.a.S; s.a.pose_mains(s) if hasattr(s.a, 'pose_mains') else None; [s.traine(R, n in s.a.boucles) for n, R in s.S.items()]
        # tronc et jambes : pieds plantés, hanches et buste suivent
        z = P[:, 2]; s.i_t = np.where(c.tronc)[0]; zt = z[s.i_t]; s.w_b = liss(-2.45, -1.30, zt)[:, None]; s.w_p = liss(-1.25, -.72, zt)[:, None]; s.w_t = (liss(-.62, -.47, zt) * .8)[:, None]; g = np.exp(-((zt + 1.72) / .30) ** 2); s.w_g = np.stack([.03 * np.sign(P[s.i_t, 0]) * g, -.13 * g, 0 * g], 1); s.w_e = (liss(-.95, -.62, zt) * liss(.06, .22, np.abs(P[s.i_t, 0])))
        # visage
        s.i_h = np.where(c.tete_v)[0]; oe = P[L == 7]; s.i_p = np.where(L == 10)[0]; s.i_l = np.where(L == 11)[0]; T = c.T[s.i_p]
        from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
        a, b = LinearNDInterpolator(T[:, [0, 2]], T[:, 1]), NearestNDInterpolator(T[:, [0, 2]], T[:, 1]); s.surf = lambda x, y: np.where(np.isnan(a(x, y)), b(x, y), a(x, y))
        xs = np.linspace(0, np.abs(T[:, 0]).max(), 15); lo, hi = [], []
        for x in xs: q = np.abs(np.abs(T[:, 0]) - x) < .05; lo.append(T[q, 2].min()); hi.append(T[q, 2].max())
        s.zlo, s.zhi = np.interp(np.abs(T[:, 0]), xs, lo), np.interp(np.abs(T[:, 0]), xs, hi)
        from scipy.spatial import cKDTree
        haut = np.array([oe[np.abs(oe[:, 0] - x) < .06][oe[np.abs(oe[:, 0] - x) < .06][:, 2].argmax()] for x in np.linspace(oe[:, 0].min() + .03, oe[:, 0].max() - .03, 30)]); d = cKDTree(haut).query(P)[0]; s.w_s = np.where((L == 2) & (P[:, 1] < .05), np.exp(-(d / .13) ** 2), 0.) * liss(-.42, -.18, z)
        s.w_i = np.where((L == 2) & (P[:, 1] < -.30), np.exp(-(P[:, 0] / .15) ** 2), 0.) * liss(-.46, -.16, z) * liss(.62, .20, z)
        m = L == 8; s.museau = np.where(m)[0]; s.joue = np.where(m, np.exp(-((np.abs(P[:, 0]) - .29) / .15) ** 2 - ((z + .43) / .12) ** 2), 0.); s.uv_oeil = c.mat == 3
        s.V = dict(c.V); s.V['Terreur'] = s.terreur()
    def terreur(s):
        """Bouche de terreur : grande ouverte vers le bas, coins tombants (les formes du modèle crient toutes en souriant)."""
        V = s.c.V; return TERREUR(s, V)
    @staticmethod
    def manche(F, H): return unit(.72 * np.asarray(F) + .28 * np.asarray(H))
    def bras(s, k, p):
        """Directions finales : le poignet ne plie pas plus que PLI degrés."""
        U, F, H, P = (unit(p[n + k]) for n in 'UFHP'); a = math.degrees(math.acos(np.clip(F @ H, -1, 1))); a1 = PLI * math.tanh(a / PLI); ax = H - (H @ F) * F
        if a > .1 and np.linalg.norm(ax) > 1e-6: H = math.cos(rd(a1)) * F + math.sin(rd(a1)) * unit(ax)
        b = s.B[k]; S = b['S'] + np.array((0, 0, .075)) * p['ep' + k][0]; E_ = S + U * b['l1']; return S, E_, E_ + F * b['l2'], F, H, P
    def mats(s, p):
        """Repères : sol, bassin, buste, tête (tourné de trois quarts)."""
        g = lambda n: float(p[n][0]); V = mat(rot('z', VUE)); h = s.hanche; iv = rot('z', VUE); B = mat(t=p['bas'] + (0, 0, -.045 * g('gen') - .012 + .012 * g('resp'))) @ V; U = B @ mat(t=h) @ mat(iv.T @ rot('y', rd(g('pen'))) @ iv @ rot('z', rd(-g('tor') * .35)) @ rot('x', rd(-1. + .6 * g('resp') + g('av')))) @ mat(t=-h); k = s.c.cou
        y, t, r = p['tete']; T = mat(t=p['to']) @ U @ mat(t=k + (0, 0, .012 * g('resp'))) @ mat(iv.T @ rot('y', rd(r)) @ iv @ rot('z', rd(y - 8 + g('tor') * .35)) @ rot('x', rd(t - .6 * g('av')))) @ mat(t=-k); return V, B, U, T
    def traine(s, R, boucle):
        """Piques et oreilles : ressorts poussés par l'accélération de leur racine."""
        L = s.c.meche; n, N = len(R['pen']), len(L); P = np.array([b + d * .5 for b, d, _ in L]); X = np.zeros((n, N, 3)); O = []; q = [{c: v[i] for c, v in R.items()} for i in range(n)]
        for i in range(n): T = s.mats(q[i])[3]; X[i] = ap(T, P); O.append(T[:3, :3])
        pq = np.array([g == 'pique' for *_, g in L]); k = np.where(pq, 55., 190.) * (1 + .15 * np.sin(np.arange(N) * 2.1)); c = np.sqrt(k) * .55; g = np.where(pq, 34., 24.); a = np.zeros((N, 3)); va = np.zeros((N, 3)); A = np.zeros((n, N, 3))
        for _ in range(3 if boucle else 1):
            for i in range(n):
                ac = (X[(i + 1) % n if boucle else min(i + 1, n - 1)] - 2 * X[i] + X[(i - 1) % n if boucle else max(i - 1, 0)]) * IPS * IPS; f = -(ac @ O[i]) * g[:, None] / 57.3
                for _ in range(6): va += (f - k[:, None] * a - c[:, None] * va) / (6 * IPS); a = a + va / (6 * IPS)
                A[i] = .24 * np.tanh(a / .24)
        if not boucle: A *= np.minimum(1, np.arange(n)[::-1] / 8.)[:, None, None]
        j = np.arange(N); R['_m'] = A
        if boucle and n > 60: w = 2 * np.pi * np.arange(n) / n; R['_m'][:, :, 2] += .022 * (np.sin(w[:, None] + j * .9) - np.sin(j * .9)) * pq
    def image(s, nom, i, yeux, b):
        """Tous les points pour une image."""
        c = s.c; R = s.S[nom]; n = len(R['pen']); p = {k: v[i % n] for k, v in R.items()}; V, B, U, T = s.mats(p); W = c.P.copy(); bo = bouche_de(nom, i, b); g = lambda n: float(p[n][0])
        for f, k in BOUCHES[bo]: W += s.V[f] * k
        if bo.startswith('souffle'): W[:, 0] += np.sign(W[:, 0]) * s.joue * .09; W[:, 1] -= s.joue * .05; W[:, 2] += s.joue * .015
        so, si = g('src'), g('sri'); W[:, 2] += s.w_s * .075 * (so if so > 0 else .8 * so); W[:, 1] -= s.w_s * .02 * abs(so)
        if si: W[:, 2] += s.w_i * .30 * si - s.w_s * .10 * si * liss(.15, .42, np.abs(c.P[:, 0])); W[:, 1] += s.w_i * .015 * si
        # paupières
        f = {0: 0., 1: .55, 2: 1.}[yeux]; f = 0. if nom == 'crie' or (nom == 'crie_debut' and i > 3) else max(f, .30 if bo.startswith('souffle') else 0.)
        if f > 0:
            t = c.T[s.i_p].copy(); zl = s.zhi + .03 - f * (s.zhi + .03 - s.zlo); t[:, 2] = np.maximum(t[:, 2], zl) if f < 1 else t[:, 2]; t[:, 1] = s.surf(t[:, 0], np.minimum(t[:, 2], s.zhi)) - .004; W[s.i_p] = t
            if f >= 1: W[s.i_l] = c.T[s.i_l]
        # piques (hérissées par la peur), oreilles
        V0 = W[c.iq]; dl = np.zeros_like(V0); he = g('her')
        for j, (bs, d, gr) in enumerate(c.meche):
            a = p['_m'][j].copy(); lo = .9 if gr == 'pique' else .55
            if he: e = np.array((np.sign(round(bs[0], 2)) * .30, -.05, .20)) if gr == 'pique' else np.array((np.sign(bs[0]) * .22, .35, -.10)); a = a + e * he
            dl += (c.mw[j] * c.mt[j] ** 1.5 * lo)[:, None] * (a - d * (a @ d))
        W[c.iq] = V0 + dl; W[s.i_h] = ap(T, W[s.i_h])
        # tronc : épaules, genoux
        q = W[s.i_t]; r = 1 + .016 * g('resp') * s.w_p; q = np.hstack([q[:, :2] * r, q[:, 2:]]); x0 = P0 = c.P[s.i_t, 0]; q[:, 2] += s.w_e * .05 * np.where(x0 > 0, g('epD'), g('epG')); pied = ap(V, q); bas = ap(B, q); ht = ap(U, q); x = pied * (1 - s.w_b) + (bas * (1 - s.w_p) + ht * s.w_p) * s.w_b + (s.w_g * g('gen')) @ V[:3, :3].T; W[s.i_t] = x * (1 - s.w_t) + ap(T, q) * s.w_t
        for k, h in c.cote.items():
            W[h['ipied']] = ap(V, W[h['ipied']]); S, E_, w, F, H, Pa = s.bras(k, p); W[h['ib']] = ap(U, c.suit(h['bras0'], S, E_, w)); o = h['os'][2]; Mh = U @ mat(t=w) @ mat(base(H, Pa) @ h['R0h']) @ mat(t=-o); Mc = U @ mat(t=w) @ mat(base(s.manche(F, H), Pa) @ h['R0c']) @ mat(t=-o)
            W[h['iman']] = ap(Mc, W[h['iman']]); G = c.main(h, p['o' + k], p['e' + k]); W[h['ig']] = ap(Mc, G) * (1 - h['wm']) + ap(Mh, G) * h['wm']
        return W, p, T, bo
    # ---- passages : où reprendre dans un mouvement pour que la pose et la vitesse collent
    def traits(s, nom):
        R = s.S[nom]; n = len(R['pen']); X = []
        for i in range(n):
            p = {k: v[i] for k, v in R.items()}; V, B, U, T = s.mats(p); q = [ap(T, np.array([(0, -.6, -.4), (.0, .5, .5)])), ap(B, s.hanche[None])]
            for k in 'DG': S, E_, w, F, H, Pa = s.bras(k, p); q.append(ap(U, np.stack([E_, w, w + .5 * H + .15 * Pa * (1 - p['o' + k][:3].mean())])))
            X.append(np.vstack(q).ravel())
        X = np.array(X); v = np.gradient(X, axis=0) if nom not in s.a.boucles else (np.roll(X, -1, 0) - np.roll(X, 1, 0)) / 2; return np.hstack([X, v * 3.5])
    def fiche(s):
        X = {n: s.traits(n) for n in s.S}; sc = {n: dict(images=len(x), boucle=n in s.a.boucles) for n, x in X.items()}; pas = {}
        for a in X:
            pas[a] = {}
            for b in [*s.a.gestes, 'crie_debut', 'souffle_debut', 'repos']:
                if a == b or a in ('crie', 'souffle') and b != 'repos': continue
                m = len(X[b]) if b == 'repos' else 7 if b in ('crie_debut', 'souffle_debut') else 14; d = np.linalg.norm(X[a][:, None] - X[b][None, :m], axis=-1); j = d.argmin(1); pas[a][b] = [[int(u), round(float(e), 2)] for u, e in zip(j, d.min(1))]
            if a in s.a.gestes:                                                 # finir plus vite : sauter à un endroit ressemblant, plus près de la fin
                n = len(X[a]); q = []
                for i in range(n):
                    J = np.arange(i + 4, n - 6); d = np.linalg.norm(X[a][i] - X[a][J], axis=1) if len(J) else np.array([9.]); ok = np.where(d < .30)[0]; q.append([int(J[ok[-1]]), round(float(d[ok[-1]]), 2)] if len(ok) else [i, 9.])
                pas[a]['fin'] = q
        return dict(ips=IPS, scenes=sc, gestes=s.a.gestes, passages=pas)
def TERREUR(s, V):
    """Part de la grande bouche ouverte du modèle et la retourne : lèvre du haut en arche, coins vers le bas, mâchoire décrochée."""
    P, L = s.c.P, s.c.il; Q = P + V['Smile6']; x, z = Q[:, 0], Q[:, 2]; mx, w = -.168, .215; u = (x - mx) / w
    def bord(i, bas): q = Q[L == i]; X = np.linspace(-.37, .02, 14); Z = np.array([(lambda v: v.min() if bas else v.mean())(q[np.abs(q[:, 0] - a) < .035][:, 2]) for a in X]); return np.polyval(np.polyfit(X, Z, 4), np.clip(x, -.38, .045))
    zu, zl = bord(13, 1) + .012, bord(14, 0) - .012; v = np.clip(np.abs(u), 0, 1.15); nu = -.375 - .115 * v ** 2.4; nl = -.655 + .150 * v ** 4; zl = np.minimum(zl, zu - .004); nl = np.minimum(nl, nu - .012); haut = -.255
    r = np.where(z > zu, nu + (z - zu) * np.clip((haut - nu) / np.maximum(haut - zu, .03), .3, 3), np.where(z > zl, nl + (z - zl) * (nu - nl) / (zu - zl), nl + (z - zl) * .9)); k = np.isin(L, (8, 13, 14, 17)) * liss(1.55, 1.05, np.abs(u)) * np.where(L == 8, liss(.02, -.05, z - haut + .02) * 1., 1.)
    D = V['Smile6'].copy(); D[:, 2] += (r - z) * k; D[:, 1] -= .17 * k * liss(-.44, -.64, r); return D
BOUCHES = dict(repos=[('Smile1', .95)], entre=[('Smile4', .5)], petite=[('Smile4', .95)], grande=[('Smile6', .52)], rond=[('O', .72)], cri1=[('Terreur', 1.)], cri2=[('Terreur', .93)], souffle1=[('Center_O', .8), ('Center_W', .5)], souffle2=[('Center_O', 1.05), ('Center_W', .3)], halete=[('A2', .9)])
def bouche_de(nom, i, b): return {'crie': ('cri1', 'cri2')[(i // 3) % 2], 'crie_debut': 'rond' if i < 2 else 'cri1' if i < 6 else 'cri2', 'crie_fin': 'halete' if i < 18 else None, 'souffle': ('souffle1', 'souffle2')[(i // 4) % 2], 'souffle_debut': 'rond' if 2 < i < 8 else None if i < 9 else 'souffle1'}.get(nom) or ('repos', 'entre', 'petite', 'grande', 'rond')[b]

class Plateau:
    """Le modèle dans le studio, plus le nuage du souffle et les gouttes de peur."""
    def __init__(s, cle, l, h, ech, regard=(.10, 0, -1.07), champ=4.42, jeu=None):
        import scene3d, bpy; s.bpy = bpy; s.j = jeu or Jeu(cle); s.st = scene3d.Studio(l, h, ech, regard=regard, champ=champ); s.o, s.me = scene3d.maillage(s.j.c, cle); s.uv0 = s.j.c.uv.astype(np.float32).copy(); x_ = s.j.c.P[s.j.c.tri[s.j.uv_oeil]][..., 0].mean(1); s.cote_o = np.sign(x_).astype(np.float32); s.iris = np.float32([.5, -.5]); s.ex = {}
        for n, (c, e, r) in dict(nuage=((.86, .93, 1.), .22, .8), goutte=((.35, .72, 1.), .25, .12)).items(): m = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e; s.ex[n] = m
        def boules(nom, B, pointe=0):
            V, F = [], []
            for x, y, z, r in B:
                n0 = sum(len(v) for v in V); a = np.linspace(0, math.pi, 13); b = np.linspace(0, 2 * math.pi, 20, endpoint=False); V.append(np.array([(x + r * math.sin(u) * math.cos(w) * (1 - pointe * max(0, math.cos(u)) ** .7), y + r * math.sin(u) * math.sin(w) * (1 - pointe * max(0, math.cos(u)) ** .7), z + r * math.cos(u) * (1 + pointe * (u < 1.57))) for u in a for w in b])); F += [(n0 + i * 20 + j, n0 + i * 20 + (j + 1) % 20, n0 + (i + 1) * 20 + (j + 1) % 20, n0 + (i + 1) * 20 + j) for i in range(12) for j in range(20)]
            me = bpy.data.meshes.new(nom); me.from_pydata(np.vstack(V).tolist(), [], [f[::-1] for f in F]); [setattr(q, 'use_smooth', True) for q in me.polygons]; me.materials.append(s.ex[nom]); return me
        s.mn = boules('nuage', [(0, 0, 0, 1.), (.85, .1, .25, .72), (-.85, 0, .1, .68), (.3, -.1, .75, .7), (-.35, .1, -.6, .66), (.5, 0, -.55, .6)]); s.mg = boules('goutte', [(0, 0, 0, 1.)], .85); s.extra = []
    def extras(s, nom, i, T):
        """Nuage du souffle, gouttes de sueur froide : [(maillage, matrice)]."""
        L = []; n = len(s.j.S[nom]['pen'])
        if nom == 'souffle' or (nom == 'souffle_debut' and i >= n - 4):
            for j in range(6):
                q = ((i / n if nom == 'souffle' else 0.) * 2 + j / 6) % 1
                if nom == 'souffle_debut' and q > .1 * (i - n + 5): continue
                e = (.045 + .15 * q ** .7) * (1 if q < .72 else max(.02, 1 - ((q - .72) / .28) ** 1.6)); o = np.array((.06, -.66, -.56)) + np.array((.30 + .12 * math.sin(j * 2.6), -1., -.05 + .12 * math.cos(j * 1.7))) * (.05 + 1.05 * q ** .8); L.append((s.mn, T @ mat(rot('z', j * 1.3) @ rot('x', q * .8) * e, o)))
        if nom == 'crie' or (nom == 'crie_debut' and i >= 7):
            for j in range(6):
                q = ((i / n if nom == 'crie' else 0.) * 2 + j * .41) % 1
                if nom == 'crie_debut' and q > .5: continue
                cx = 1 if j % 2 else -1; an = (.86 + .26 * (j // 2)) * cx; d = np.array((math.sin(an), 0, math.cos(an))); c0 = ap(T, np.array([(0, 0, .15)]))[0]; o = c0 + d * (.98 + .40 * q) + (0, -.35, -.45 * q * q); v = d * .55 - np.array((0, 0, 1.1 * q)); g = math.atan2(-v[0], -v[2]); k = .062 * min(1, q * 7 + .3) * min(1, (1 - q) * 4); L.append((s.mg, mat(rot('y', g) @ np.diag([k, k, k * 1.25]), o)))
        return L
    def uv(s, p, nom):
        u = s.uv0.copy(); k = s.j.uv_oeil; g = s.cote_o; a = float(p['sri'][0]); u[k] = (u[k] - s.iris) / (1.16 * float(p['pup'][0])) + s.iris; u[k, :, 0] += (2 * (.035 * g + .02 * (g < 0) + .025 * a * g + .012 * p['reg'][0] - .0012 * p['tete'][0]))[:, None]; u[k, :, 1] -= .03 + .02 * p['reg'][1] + .10 * a; u[k] = s.iris + np.clip(u[k] - s.iris, -.49, .49); return u
    def rend(s, nom, i, yeux, bouche, f):
        from mathutils import Matrix
        W, p, T, bo = s.j.image(nom, i, yeux, bouche); s.me.vertices.foreach_set('co', W.astype(np.float32).ravel()); s.me.uv_layers[0].data.foreach_set('uv', s.uv(p, nom).astype(np.float32).ravel()); s.me.update(); L = s.extras(nom, i, T)
        while len(s.extra) < len(L): o = s.bpy.data.objects.new('x', L[0][0]); s.bpy.context.scene.collection.objects.link(o); s.extra.append(o)
        for o, q in zip(s.extra, L): o.data = q[0]; o.matrix_world = Matrix(q[1].tolist()); o.hide_render = False
        for o in s.extra[len(L):]: o.hide_render = True
        s.st.image(f)
if __name__ == '__main__':
    cle, mode = sys.argv[1:3]
    if mode == 'fiche': json.dump(Jeu(cle).fiche(), open(sys.argv[3], 'w')); sys.exit()
    liste, dossier, l, h, ech, part = sys.argv[3:9]; a, b = map(int, part.split('/')); os.makedirs(dossier, exist_ok=True); L = list(dict.fromkeys(x.strip() for x in open(liste) if x.strip()))[a::b]; pl = Plateau(cle, int(l), int(h), int(ech))
    for x in L:
        f = f'{dossier}/{x.replace(" ", "_")}.png'
        if not os.path.exists(f): n, *q = x.split(); pl.rend(n, *map(int, q), f[:-4] + '.tmp.png'); os.rename(f[:-4] + '.tmp.png', f)
