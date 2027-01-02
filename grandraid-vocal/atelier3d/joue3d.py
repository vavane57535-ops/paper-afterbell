"""Fait bouger le modèle 3D : mêmes ressorts et mêmes gestes que le moteur 2D (atelier/anim.py), mais en 3D.
joue3d.py CLE rendu FICHIER_LISTE DOSSIER LARGEUR HAUTEUR ECH part/parts   -> une image par ligne « scene i yeux bouche » différente"""
import sys, os, math, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, f'{ICI}/../atelier']
from corps3d import *
import anim
IPS = anim.IPS; VUE = .47
def rot(ax, a): c, s = math.cos(a), math.sin(a); return np.array({'x': ((1, 0, 0), (0, c, -s), (0, s, c)), 'y': ((c, 0, s), (0, 1, 0), (-s, 0, c)), 'z': ((c, -s, 0), (s, c, 0), (0, 0, 1))}[ax], float)
def mat(R=np.eye(3), t=(0, 0, 0)): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M
def ap(M, V): return V @ M[:3, :3].T + M[:3, 3]
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
def liss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
CH = ('x', 'y', 'z', 'f', 'g', 'h', 'p', 'q', 'r')
for c_ in 'DG':
    for n_ in CH: anim.VIF[f'm{c_}{n_}'] = 12.5; anim.AMOR[f'm{c_}{n_}'] = .64
# poignet (x, y, z), direction des doigts, direction de la paume — repère du corps, devant = -y
REP = {'D': None, 'G': None}
def M_(c, v, main=None, **k): d = {f'm{c}{n}': ('abs', a) for n, a in zip(CH, v)}; d.update(k); d.update({'=' + c: main} if main else {}); return d
def mir(v): return (-v[0], v[1], v[2], -v[3], v[4], v[5], -v[6], v[7], v[8])
HAUT = (.74, -.30, -.84, .30, -.25, 1., -.30, -1., -.1); BAS = (.84, -.36, -1.10, .85, -.55, .30, -.1, -.45, .9); POU = (.60, -.56, -.94, -.80, -.62, .06, -.62, .8, 0); PTE = (.84, -.46, -.86, .80, -.58, .25, -.30, -.20, -1.)
def var(v, dx=0, dy=0, dz=0, h=None): w = list(v); w[0] += dx; w[1] += dy; w[2] += dz; w[5] = h if h is not None else w[5]; return tuple(w)
GESTES = dict(
    explique=(1.7, [(0, M_('D', HAUT, 'ouverte', lacet=6, roul=3, tang=-3, penche=2, sourcil=.5, regx=2)), (.36, M_('D', BAS, 'ouverte', lacet=4, roul=-1, tang=5, ty=6)), (.66, M_('D', var(HAUT, .04, -.02, .05), 'ouverte', lacet=10, roul=4, tang=-2, sourcil=.7, ty=-5)), (.98, M_('D', BAS, 'ouverte', lacet=4, tang=4))]),
    pouce=(1.6, [(0, M_('D', POU, 'pouce', lacet=4, roul=-5, tang=2, sourcil=-.3, bx=4)), (.3, M_('D', var(POU, .05, -.10, .10), 'pouce', lacet=8, roul=-5, tang=-5, ty=-6, sourcil=.5)), (.75, M_('D', var(POU, .02, -.03, .02), 'pouce', lacet=5, roul=-6, tang=4, ty=4))]),
    pointe=(1.5, [(0, M_('D', PTE, 'pointe', lacet=9, roul=2, tang=-2, penche=3, bx=8, sourcil=-.5, regx=3)), (.28, M_('D', var(PTE, -.10, .06, -.10, .08), 'pointe', lacet=7, tang=6, ty=5, penche=2)), (.55, M_('D', var(PTE, .04, -.03, .04, .32), 'pointe', lacet=11, roul=3, tang=-2, penche=4, sourcil=-.6))]),
    hausse=(1.5, [(0, {**M_('D', (.78, -.30, -.98, .80, -.35, .55, -.2, -.45, .9), 'ouverte', roul=8, tang=-4, ty=-10, resp=1.5, sourcil=1, lacet=2, ecrase=.02), **M_('G', mir((.78, -.30, -.98, .80, -.35, .55, -.2, -.45, .9)), 'ouverte')}), (.55, {**M_('D', var(BAS, 0, 0, -.06), 'ouverte', roul=-5, tang=2, sourcil=.6, lacet=-4), **M_('G', mir(var(BAS, 0, 0, -.06)), 'ouverte')})]),
    hoche=(1.4, [(0, dict(tang=10, ty=8, lacet=5, penche=1, sourcil=-.2)), (.2, dict(tang=-7, ty=-6, lacet=6, sourcil=.5)), (.42, dict(tang=10, ty=7, lacet=4, penche=1)), (.64, dict(tang=-3, ty=-2, lacet=2, sourcil=.3))]),
    tourne=(1.6, [(0, dict(lacet=-26, roul=-4, tx=-8, bx=-10, penche=-2, regx=-4)), (.6, dict(lacet=18, roul=4, tx=8, bx=9, penche=2, regx=3, tang=-2)), (.95, dict(lacet=8, roul=2, tang=4, regx=1))]))
CRI_D = (.86, -.18, -.84, .85, -.30, .55, -.40, -1., .1)
CRI = {**M_('D', CRI_D, 'ouverte'), **M_('G', mir(CRI_D), 'ouverte'), 'tang': -14, 'roul': -4, 'ecrase': .03, 'penche': -4, 'ty': -6, 'sourcil': -.5, 'bx': -4, 'lacet': 3}
SOUFFLE = {'tang': -7, 'roul': 5, 'lacet': 10, 'tx': 8, 'penche': 5, 'bx': 8, 'sourcil': -.3}

class Jeu:
    def __init__(s, cle):
        s.c = c = Corps(cle); s.neutre = {}; P, L = c.P, c.il; s.hanche = np.array((0, .02, -1.21))
        for k, h in c.cote.items(): R = h['repere']; s.neutre[k] = (*h['os'][2], *R[:, 0], *R[:, 1]); h['l'] = (np.linalg.norm(h['os'][1] - h['os'][0]), np.linalg.norm(h['os'][2] - h['os'][1])); h['mains'] = {n: c.main(h, n) for n in MAINS}; h['iman'] = np.isin(L, (h['manch'],)); h['ipied'] = np.isin(L, h['pied'] + (h['chaussette'],))
        D = dict(sens=1, gestes={g: (d, [(t, s.rel(q)) for t, q in k]) for g, (d, k) in GESTES.items()}, cri=s.rel(CRI), souffler=SOUFFLE, calme=dict(mDz=.018, mDx=.012, mGz=.018, mGx=-.012))
        v, anim.traine = anim.traine, lambda M, R, b, w=1.: s.traine(R, b, w); m = type('F', (), {})(); m.D = D
        try: s.S = anim.scenes(m)
        finally: anim.traine = v
        # tronc et jambes : pieds plantés, hanches et buste suivent
        z = P[:, 2]; s.i_t = np.where(c.tronc)[0]; zt = z[s.i_t]; s.w_b = liss(-2.45, -1.30, zt)[:, None]; s.w_p = liss(-1.25, -.72, zt)[:, None]; s.w_t = (liss(-.62, -.47, zt) * .8)[:, None]
        # visage
        s.i_h = np.where(c.tete_v)[0]; oe = P[L == 7]; s.i_p = np.where(L == 10)[0]; s.i_l = np.where(L == 11)[0]; T = c.T[s.i_p]
        from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
        a, b = LinearNDInterpolator(T[:, [0, 2]], T[:, 1]), NearestNDInterpolator(T[:, [0, 2]], T[:, 1]); s.surf = lambda x, y: np.where(np.isnan(a(x, y)), b(x, y), a(x, y))
        xs = np.linspace(0, np.abs(T[:, 0]).max(), 15); lo, hi = [], []
        for x in xs: q = np.abs(np.abs(T[:, 0]) - x) < .05; lo.append(T[q, 2].min()); hi.append(T[q, 2].max())
        s.zlo, s.zhi = np.interp(np.abs(T[:, 0]), xs, lo), np.interp(np.abs(T[:, 0]), xs, hi)
        # arcade : bord haut des yeux sur la peau
        from scipy.spatial import cKDTree
        bx = np.abs(oe[:, 0]); haut = np.array([oe[np.abs(oe[:, 0] - x) < .06][oe[np.abs(oe[:, 0] - x) < .06][:, 2].argmax()] for x in np.linspace(oe[:, 0].min() + .03, oe[:, 0].max() - .03, 30)]); d = cKDTree(haut).query(P)[0]; s.w_s = np.where((L == 2) & (P[:, 1] < .05), np.exp(-(d / .13) ** 2), 0.) * liss(-.42, -.18, z)
        m = (L == 8); s.joue = np.where(m, np.exp(-((np.abs(P[:, 0]) - .29) / .15) ** 2 - ((z + .43) / .12) ** 2), 0.)
        u = c.uv[c.mat == 3]; s.uv_oeil = c.mat == 3
    def rel(s, q): return {k: (v[1] - s.neutre[k[1]][CH.index(k[2])] if isinstance(v, tuple) else v) for k, v in q.items()}
    def mats(s, p):
        """Repères : bassin, buste, tête (tourné de trois quarts)."""
        V = mat(rot('z', VUE)); e = 1 + p['ecrase']; h = s.hanche; B = mat(t=(p['bx'] / 300, 0, -p['by'] / 300 + p['ecrase'] * .9 - .012 * (1 - p['resp']))) @ V; iv = rot('z', VUE); pe = iv.T @ rot('y', math.radians(p['penche'])) @ iv @ rot('x', math.radians(-1. + .6 * p['resp']))
        U = B @ mat(t=h) @ mat(pe) @ mat(t=-h); k = s.c.cou; R = iv.T @ rot('y', math.radians(p['roul'])) @ iv @ rot('z', math.radians(p['lacet'] - 8)) @ rot('x', math.radians(p['tang'])); T = mat(t=(p['tx'] / 300, 0, -p['ty'] / 300)) @ U @ mat(t=k + (0, 0, .012 * p['resp'])) @ mat(R) @ mat(t=-k); return V, B, U, T
    def traine(s, R, boucle, vent=1.):
        L = s.c.meche; n, N = len(R), len(L); P = np.array([b + d * .5 for b, d, _ in L]); X = np.zeros((n, N, 3)); O = []
        for i, p in enumerate(R): T = s.mats(p)[3]; X[i] = ap(T, P); O.append(T[:3, :3])
        pq = np.array([g == 'pique' for *_, g in L]); k = np.where(pq, 62., 190.) * (1 + .15 * np.sin(np.arange(N) * 2.1)); c = np.sqrt(k) * .6; g = np.where(pq, 34., 24.); a = np.zeros((N, 3)); va = np.zeros((N, 3)); A = np.zeros((n, N, 3))
        for _ in range(3 if boucle else 1):
            for i in range(n):
                ac = (X[(i + 1) % n if boucle else min(i + 1, n - 1)] - 2 * X[i] + X[(i - 1) % n if boucle else max(i - 1, 0)]) * IPS * IPS; f = -(ac @ O[i]) * g[:, None] / 57.3
                for _ in range(6): va += (f - k[:, None] * a - c[:, None] * va) / (6 * IPS); a = a + va / (6 * IPS)
                A[i] = .24 * np.tanh(a / .24)
        if not boucle: A *= np.minimum(1, np.arange(n)[::-1] / 7.)[:, None, None]
        for i, p in enumerate(R):
            o = np.array([vent * .022 * (math.sin(2 * math.pi * i / n + j * .9) - math.sin(j * .9)) if boucle and n > 30 and pq[j] else 0 for j in range(N)]); p['_m'] = A[i] + np.stack([0 * o, 0 * o, o], 1)
        return R
    def image(s, nom, i, yeux, b):
        """Tous les points pour une image ; rend aussi le décalage des iris et les matrices utiles."""
        c = s.c; R, _ = s.S[nom]; p = R[i % len(R)]; V, B, U, T = s.mats(p); W = c.P.copy(); bo = bouche_de(nom, i, b)
        for f, k in BOUCHES[bo]: W += c.V[f] * k
        if bo.startswith('souffle'): W[:, 0] += np.sign(W[:, 0]) * s.joue * .09; W[:, 1] -= s.joue * .05; W[:, 2] += s.joue * .015
        W[:, 2] += s.w_s * (.075 * p['sourcil'] * (1 if p['sourcil'] > 0 else .8)); W[:, 1] -= s.w_s * .02 * abs(p['sourcil'])
        # paupières
        f = {0: 0., 1: .55, 2: 1.}[yeux]; f = max(f, .30 if bo.startswith('souffle') else 0.)
        if f > 0:
            t = c.T[s.i_p].copy(); zl = s.zhi + .03 - f * (s.zhi + .03 - s.zlo); t[:, 2] = np.maximum(t[:, 2], zl) if f < 1 else t[:, 2]; t[:, 1] = s.surf(t[:, 0], np.minimum(t[:, 2], s.zhi)) - .004; W[s.i_p] = t
            if f >= 1: W[s.i_l] = c.T[s.i_l]
        # piques, oreilles
        V0 = W[c.iq]; dl = np.zeros_like(V0)
        for j, (bs, d, g) in enumerate(c.meche): a = p['_m'][j]; lo = .9 if g == 'pique' else .55; dl += (c.mw[j] * c.mt[j] ** 1.5 * lo)[:, None] * (a - d * (a @ d))
        W[c.iq] = V0 + dl; W[s.i_h] = ap(T, W[s.i_h])
        q = W[s.i_t]; r = 1 + .016 * p['resp'] * s.w_p; q = np.hstack([q[:, :2] * r, q[:, 2:]]); pied = ap(V, q); bas = ap(B, q); ht = ap(U, q); x = pied * (1 - s.w_b) + (bas * (1 - s.w_p) + ht * s.w_p) * s.w_b; W[s.i_t] = x * (1 - s.w_t) + ap(T, q) * s.w_t
        for k, h in c.cote.items():
            W[h['ipied']] = ap(V, W[h['ipied']]); v = np.array([n + p.get(f'm{k}{a}', 0) for a, n in zip(CH, s.neutre[k])]); S = h['os'][0]; l1, l2 = h['l']; w = v[:3]; d = w - S; D = np.linalg.norm(d); et = max(1, D / ((l1 + l2) * .985)); l1, l2 = l1 * et, l2 * et; u = d / D; a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); hh = math.sqrt(max(l1 * l1 - a * a, 1e-5)); g = np.array((h['sx'] * .55, .75, -.55)); g0 = h['os'][1] - S; g = g if p.get('=' + k) or np.linalg.norm(w - h['os'][2]) > .12 else g0; g = unit(g - (g @ u) * u); E_ = S + u * a + g * hh
            W[h['ib']] = ap(U, c.suit(h['bras0'], S, E_, w)); f = unit(v[3:6]); q = v[6:9] - (v[6:9] @ f) * f; q = unit(q); Rm = np.stack([f, q, np.cross(f, q)], 1) @ h['repere'].T; M = U @ mat(t=w) @ mat(Rm) @ mat(t=-h['os'][2]); W[h['iman']] = ap(M, W[h['iman']]); W[h['ig']] = ap(M, h['mains'][p.get('=' + k, 'poing')])
        return W, p, T, bo
BOUCHES = dict(repos=[('Smile1', .95)], petite=[('Smile4', .9)], grande=[('Smile6', .78)], rond=[('O', .8), ('Surprise1', .55)], cri1=[('Smile6', 1.12), ('A', .45)], cri2=[('Smile6', 1.28), ('A', .6)], souffle1=[('Center_O', .8), ('Center_W', .5)], souffle2=[('Center_O', 1.05), ('Center_W', .3)])
def bouche_de(nom, i, b): return {'crie': ('cri1', 'cri2')[(i // 2) % 2], 'crie_debut': None if i < 3 else 'cri1' if i < 5 else 'cri2', 'souffle': ('souffle1', 'souffle2')[(i // 3) % 2], 'souffle_debut': None if i < 7 else 'souffle1'}.get(nom) or ('repos', 'petite', 'grande', 'rond')[b]

class Plateau:
    """Le modèle dans le studio, plus le souffle et les éclats de cri."""
    def __init__(s, cle, l, h, ech, regard=(.10, 0, -1.07), champ=4.42):
        import scene3d, bpy; s.bpy = bpy; s.j = Jeu(cle); s.st = scene3d.Studio(l, h, ech, regard=regard, champ=champ); s.o, s.me = scene3d.maillage(s.j.c, cle); s.uv0 = s.j.c.uv.astype(np.float32).copy(); s.ex = {}; x_ = s.j.c.P[s.j.c.tri[s.j.uv_oeil]][..., 0].mean(1); s.cote_o = np.sign(x_).astype(np.float32); s.iris = np.float32([.5, -.5])
        for n, (c, e) in dict(nuage=((.86, .93, 1.), .22), eclat=((1., .62, .05), .9)).items(): m = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .8; b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e; s.ex[n] = m
        def boules(nom, B):
            V, F = [], []
            for x, y, z, r in B:
                n0 = sum(len(v) for v in V); a = np.linspace(0, math.pi, 13); b = np.linspace(0, 2 * math.pi, 20, endpoint=False); V.append(np.array([(x + r * math.sin(u) * math.cos(w), y + r * math.sin(u) * math.sin(w), z + r * math.cos(u)) for u in a for w in b])); F += [(n0 + i * 20 + j, n0 + i * 20 + (j + 1) % 20, n0 + (i + 1) * 20 + (j + 1) % 20, n0 + (i + 1) * 20 + j) for i in range(12) for j in range(20)]
            me = bpy.data.meshes.new(nom); me.from_pydata(np.vstack(V).tolist(), [], [f[::-1] for f in F]); [setattr(q, 'use_smooth', True) for q in me.polygons]; me.materials.append(s.ex[nom]); return me
        s.mn = boules('nuage', [(0, 0, 0, 1.), (.85, .1, .25, .72), (-.85, 0, .1, .68), (.3, -.1, .75, .7), (-.35, .1, -.6, .66), (.5, 0, -.55, .6)]); s.mc = boules('eclat', [(0, 0, 0, 1.)]); s.extra = []
    def rend(s, nom, i, yeux, bouche, f):
        W, p, T, bo = s.j.image(nom, i, yeux, bouche); s.me.vertices.foreach_set('co', W.astype(np.float32).ravel()); u = s.uv0.copy(); k = s.j.uv_oeil; g = s.cote_o; t = .86 if bo.startswith('cri') else 1.16; u[k] = (u[k] - s.iris) / t + s.iris; u[k, :, 0] += (2 * (.035 * g + .02 * (g < 0) + .012 * p['regx'] - .012 * p['lacet'] / 10))[:, None]; u[k, :, 1] -= .03 + .012 * p['regy']; s.me.uv_layers[0].data.foreach_set('uv', u.ravel()); s.me.update(); L = []
        if nom == 'souffle' or (nom == 'souffle_debut' and i >= 8):
            n = len(s.j.S['souffle'][0])
            for j in range(6):
                q = ((i / n) * 2 + j / 6) % 1
                if nom == 'souffle_debut' and q > .25: continue
                e = (.045 + .15 * q ** .7) * (1 if q < .72 else max(.02, 1 - ((q - .72) / .28) ** 1.6)); o = np.array((.06, -.66, -.56)) + np.array((.30 + .12 * math.sin(j * 2.6), -1., -.05 + .12 * math.cos(j * 1.7))) * (.05 + 1.05 * q ** .8); L.append((s.mn, T @ mat(rot('z', j * 1.3) @ rot('x', q * .8) * e, o)))
        if nom == 'crie' or (nom == 'crie_debut' and i >= 4):
            for j in range(3): k = .5 + .5 * math.sin(2 * math.pi * i / 6 + j * 2); q = ap(T, np.array([(.22, -.80, -.42)]))[0]; g = math.radians((j - 1) * 30 + 2); L.append((s.mc, mat(rot('y', -g) @ np.diag([.15 + .05 * k, .032, .032]), q + np.array((math.cos(g), -.2, math.sin(g))) * (.34 + .07 * k))))
        from mathutils import Matrix
        while len(s.extra) < len(L): o = s.bpy.data.objects.new('x', L[0][0]); s.bpy.context.scene.collection.objects.link(o); s.extra.append(o)
        for o, q in zip(s.extra, L): o.data = q[0]; o.matrix_world = Matrix(q[1].tolist()); o.hide_render = False
        for o in s.extra[len(L):]: o.hide_render = True
        s.st.image(f)
if __name__ == '__main__':
    cle, mode, liste, dossier, l, h, ech, part = sys.argv[1:9]; a, b = map(int, part.split('/')); os.makedirs(dossier, exist_ok=True); L = list(dict.fromkeys(x.strip() for x in open(liste) if x.strip()))[a::b]; pl = Plateau(cle, int(l), int(h), int(ech))
    for x in L:
        f = f'{dossier}/{x.replace(" ", "_")}.png'
        if not os.path.exists(f): n, *q = x.split(); pl.rend(n, *map(int, q), f[:-4] + '.tmp.png'); os.rename(f[:-4] + '.tmp.png', f)
