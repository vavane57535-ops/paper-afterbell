"""Met un modèle articulé (Ink, Luna, Erzo) dans la pose d'une image et la calcule. Mêmes commandes que joue3d.py :
joue_os.py CLE rendu LISTE DOSSIER LARGEUR HAUTEUR ECH part/parts   |   joue_os.py CLE fiche SORTIE.json   |   joue_os.py CLE planche SORTIE.png COLONNES scene:debut:fin:pas[:bouche] …"""
import sys, os, math, json, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from osseux import *
from anim3d import IPS, PLI
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
VUE = .47; rd = math.radians; COTE = dict(D='L', G='R')                        # D = côté x > 0 (loin de la caméra), G = côté caméra
def rot(ax, a): return axe({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax], a)
def liss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def base(f, p): f = unit(f); p = unit(p - (p @ f) * f); return np.stack([f, p, np.cross(f, p)], 1)

SANS = dict(ink=(5, 6, 7, 8, 9, 10), luna=(0, 17, 18, 19, 20, 21, 22, 23, 24, 25), erzo=(7,))
class JeuOs:
    def __init__(s, cle, anim=None):
        import persos_os; s.cle = cle; s.K = K = persos_os.PERSOS[cle]; s.c = c = Corps(cle, K.sans if hasattr(K, 'sans') else SANS[cle]); K.prepare(c); s.V = mat(rot('z', VUE)); s.iv = rot('z', VUE); o = c.o
        # bras
        B = {}
        for k, x in COTE.items():
            S, E_, W = o('UpperArm_' + x), o('ForeArm_' + x), o('Hand_' + x); f0 = unit((o('Index1_' + x) + o('Pinky1_' + x)) / 2 - W); la = o('Index1_' + x) - o('Pinky1_' + x); p0 = np.cross(f0, la) * (1 if k == 'D' else -1); p0 = unit(p0 - (p0 @ f0) * f0)
            B[k] = dict(S=S, l1=np.linalg.norm(E_ - S), l2=np.linalg.norm(W - E_), u0=unit(E_ - S), f0=unit(W - E_), h0=f0, p0=p0, U=unit(E_ - S), F=unit(W - E_), H=f0, P=p0)
        s.B = B; s.a = (anim or K.Anim)(B); s.S = s.a.S
        # jambes
        s.J = {k: dict(T=o('Thigh_' + x), C=o('Calf_' + x), F=o('Foot_' + x)) for k, x in COTE.items()}
        for j in s.J.values(): j['l1'] = np.linalg.norm(j['C'] - j['T']); j['l2'] = np.linalg.norm(j['F'] - j['C']); j['b1'] = base(j['C'] - j['T'], np.array((0, -1., 0))).T; j['b2'] = base(j['F'] - j['C'], np.array((0, -1., 0))).T
        # doigts
        s.D = {}
        for k, x in COTE.items():
            b = B[k]; cu = unit(np.cross(b['h0'], b['p0'])); L = []
            for d, n in enumerate(('Index', 'Middle', 'Ring', 'Pinky')):
                if f'{n}1_{x}' in c.i: L.append((n, d, cu))
            t = [o(f'Thumb{i}_{x}') for i in (1, 2, 3)]; t0 = unit(t[2] - t[0]); ver = unit(b['p0'] * K.pouce[0] + unit(o('Pinky1_' + x) - o('Index1_' + x)) * K.pouce[1]); L.append(('Thumb', 4, unit(np.cross(t0, ver)))); s.D[k] = L
        # mèches, oreilles, queue : chaînes souples
        s.ch = []
        for noms, raideur, poids, amp, amorti in K.chaines:
            L = [n for n in noms if n in c.i]; P0 = o(L[0]); d = unit(c.bout[c.i[L[-1]]] - P0) if len(L) == 1 else unit(o(L[-1]) - P0); s.ch.append(dict(os=L, d=d, p=P0 + d * .35, k=raideur, g=poids, a=amp, z=amorti))
        if hasattr(s.a, 'pose_mains'): s.a.pose_mains(s)
        for n, R in s.S.items(): s.traine(R, n in s.a.boucles)
        s.yeux_prets()
    # ---- corps
    def bras(s, k, p):
        """Directions finales du bras : le poignet ne plie pas plus que PLI degrés."""
        U, F, H, P = (unit(p[n + k]) for n in 'UFHP'); a = math.degrees(math.acos(np.clip(F @ H, -1, 1))); a1 = PLI * math.tanh(a / PLI); ax = H - (H @ F) * F
        if a > .1 and np.linalg.norm(ax) > 1e-6: H = math.cos(rd(a1)) * F + math.sin(rd(a1)) * unit(ax)
        return U, F, H, P
    def corps(s, p, souple=True):
        """Une matrice par os."""
        c, K, V, iv = s.c, s.K, s.V, s.iv; g = lambda n: float(p[n][0]); R, dep, ech = {}, {}, {}; e = .5 * K.taille
        # bassin et colonne : les penchés sont donnés face à l'écran
        pli = lambda q: iv.T @ rot('y', rd(g('pen') * q)) @ iv @ rot('x', rd((g('av') - .6 * g('resp')) * q)); R['Hips'] = rot('z', rd(-g('tor') * .25)) @ pli(.25) @ rot('x', rd(g('bas_x'))); R['Spine'] = rot('z', rd(-g('tor') * .35)) @ pli(.35); R['Spine1'] = rot('z', rd(-g('tor') * .40)) @ pli(.40)
        dep['Hips'] = V[:3, :3].T @ (p['bas'] + (0, 0, g('vol'))) + (0, 0, -.16 * g('gen') * e - .025 + .008 * g('resp'))
        y, t, r = p['tete']; H = iv.T @ rot('y', rd(r)) @ iv @ rot('z', rd(y - 8 + g('tor') * .7)) @ rot('x', rd(t - .5 * g('av'))); R['Neck'] = pli(0) if 0 else moitie(H) @ np.eye(3); R['Neck'] = moitie(moitie(H)); R['Head'] = R['Neck'].T @ H; dep['Head'] = V[:3, :3].T @ p['to']
        for n, r_ in K.pose_base.items(): R[n] = (R[n] @ r_) if n in R else r_
        # épaules, bras, mains
        for k, x in COTE.items():
            b = s.B[k]; U, F, Hd, P = s.bras(k, p); ep = g('ep' + k); dep['UpperArm_' + x] = (0, 0, .085 * ep * K.taille); Ru = vers(b['u0'], U); R['UpperArm_' + x] = Ru; Rf = vers(Ru @ b['f0'], F) @ Ru; R['ForeArm_' + x] = Ru.T @ Rf; Rh = base(Hd, P) @ base(b['h0'], b['p0']).T
            # l'avant-bras prend une partie de la torsion de la main (sinon le poignet vrille)
            R['Hand_' + x] = Rf.T @ Rh; m = base(unit(.72 * F + .28 * Hd), P) @ base(b['h0'], b['p0']).T; w = 'Wrist_' + x
            if w in c.i: R[w] = (Rh if s.c.os[c.pere[c.i[w]]].startswith('Hand') else Rf).T @ m
            o, a = np.clip(p['o' + k], 0, 1.05), p['e' + k]
            for n, d, cu in s.D[k]:
                q = 1 - (o[1:4].mean() if n == 'Pinky' and len(s.D[k]) == 3 else o[d]); th = d == 4; A = K.plis_pouce if th else K.plis
                for j in (1, 2, 3):
                    z = axe(cu, rd(A[j - 1]) * q); R[f'{n}{j}_{x}'] = (axe(b['p0'], rd(-a[d]) * (1 if k == 'D' else -1) * min(1, max(0, o[d] * 1.5))) @ z) if j == 1 else z
        if souple and '_m' in p:
            for j, h in enumerate(s.ch):
                m = p['_m'][j]; n = len(h['os'])
                for i, b in enumerate(h['os']): q = vers(h['d'], h['d'] + m * (.55 + .45 * i) * (1.3 if n > 1 else 1.) / max(1, n - 1) ** .5); R[b] = q @ R[b] if b in R else q
        K.os_en_plus(s, p, R, dep, ech)
        demi = K.demi; D = c.pose(R, V, dep, demi, ech)
        # jambes : les pieds restent où ils sont
        h = D[c.i['Hips']]; av = V[:3, :3] @ np.array((0, -1., 0))
        for k, x in COTE.items():
            j = s.J[k]; A = ap(h, j['T'][None])[0]; sx = 1 if k == 'D' else -1; C = ap(V, j['F'][None])[0] + V[:3, :3] @ (p['j' + k] * (sx, 1, 1)) + (0, 0, g('vol')); d = C - A; L = np.linalg.norm(d); m = (j['l1'] + j['l2']) * .998; u = d / L; L = min(L, m); C = A + u * L; a = (j['l1'] ** 2 - j['l2'] ** 2 + L * L) / (2 * L); hh = math.sqrt(max(j['l1'] ** 2 - a * a, 1e-8)); gn = av + V[:3, :3] @ np.array((.25 * sx, 0, 0)); gn = unit(gn - (gn @ u) * u); Kn = A + u * a + gn * hh
            R1 = base(Kn - A, gn) @ j['b1']; R2 = base(C - Kn, gn) @ j['b2']; R['Thigh_' + x] = h[:3, :3].T @ R1; R['Calf_' + x] = R1.T @ R2; pi, ya = p['c' + k]; R['Foot_' + x] = R2.T @ V[:3, :3] @ rot('z', rd(ya * sx)) @ rot('x', rd(pi))
        return c.pose(R, V, dep, demi, ech)
    def traine(s, R, boucle):
        """Mèches, oreilles, queue, jupe : ressorts poussés par l'accélération de leur racine."""
        n, N = len(R['pen']), len(s.ch); c = s.c; X = np.zeros((n, N, 3)); O = np.zeros((n, N, 3, 3)); pe = [c.pere[c.i[h['os'][0]]] for h in s.ch]; P = np.array([h['p'] for h in s.ch])
        for i in range(n):
            D = s.corps({k: v[i] for k, v in R.items()}, souple=False)
            for j in range(N): X[i, j] = ap(D[pe[j]], P[j][None])[0]; O[i, j] = D[pe[j], :3, :3]
        k = np.array([h['k'] for h in s.ch], float) * (1 + .12 * np.sin(np.arange(N) * 2.1)); g = np.array([h['g'] for h in s.ch], float); am = np.array([h['a'] for h in s.ch])[:, None]; z = 2 * np.sqrt(k) * np.array([h['z'] for h in s.ch]); a = np.zeros((N, 3)); va = np.zeros((N, 3)); A = np.zeros((n, N, 3))
        for _ in range(3 if boucle else 1):
            for i in range(n):
                ac = (X[(i + 1) % n if boucle else min(i + 1, n - 1)] - 2 * X[i] + X[(i - 1) % n if boucle else max(i - 1, 0)]) * IPS * IPS; f = -np.einsum('jk,jkl->jl', ac, O[i]) * g[:, None] / 57.3
                for _ in range(6): va += (f - k[:, None] * a - z[:, None] * va) / (6 * IPS); a = a + va / (6 * IPS)
                A[i] = am * np.tanh(a / am)
        if not boucle: A *= np.minimum(1, np.arange(n)[::-1] / 8.)[:, None, None]
        if boucle and n > 60: w = 2 * np.pi * np.arange(n) / n; j = np.arange(N); q = np.minimum(am[:, 0], .2) * .16; A[:, :, 2] += q * (np.sin(w[:, None] + j * .9) - np.sin(j * .9)); A[:, :, 0] += q * .7 * (np.sin(2 * w[:, None] + j * 1.3) - np.sin(j * 1.3))
        R['_m'] = A
    # ---- visage
    def yeux_prets(s):
        c, K = s.c, s.K; m = np.isin(c.mat, K.oeil); t = c.tri[m]; X = c.P[t].mean(1); s.uv_oeil = m; u = c.uv[m].mean(1); s.Juv = np.zeros((len(t), 2, 2)); s.cote_o = np.sign(X[:, 0])
        for sg in (-1, 1): q = s.cote_o == sg; A = np.hstack([X[q][:, [0, 2]], np.ones((q.sum(), 1))]); M = np.linalg.lstsq(A, u[q], rcond=None)[0]; s.Juv[q] = M[:2].T
        if K.paupiere:                                                          # points des paupières (fermées au repos) : on les relève jusqu'à une ligne
            s.ip = K.paupiere(c); T = c.P[s.ip]; xs = np.linspace(0, np.abs(T[:, 0]).max(), 15); lo, hi = [], []; l = (xs[1] - xs[0]) * 1.5
            for x in xs: q = np.abs(np.abs(T[:, 0]) - x) < l; lo.append(T[q, 2].min() if q.any() else np.nan); hi.append(T[q, 2].max() if q.any() else np.nan)
            v = np.isin(s.c.tri, s.ip); s.coin = np.nonzero(np.isin(s.ip, s.c.tri[v.any(1) & ~v.all(1)]))[0]            # bord de la paupière relié à la joue : rentré derrière l'œil quand elle se lève
            lo, hi = np.array(lo), np.array(hi); ok = ~np.isnan(lo); s.plo = lambda x: np.interp(np.abs(x), xs[ok], lo[ok]); s.phi = lambda x: np.interp(np.abs(x), xs[ok], hi[ok]); a, b = LinearNDInterpolator(T[:, [0, 2]], T[:, 1]), NearestNDInterpolator(T[:, [0, 2]], T[:, 1]); s.surf = lambda x, y: np.where(np.isnan(a(x, y)), b(x, y), a(x, y))
    def ligne(s, x, f, pente):
        """Bord bas de la paupière : f = 0 ouverte, 1 fermée ; pente > 0 = énervé (bas au milieu), < 0 = inquiet."""
        hi, lo = s.phi(x) + .02, s.plo(x); l = np.abs(x) / .42; f = s.K.paup0 + (1 - s.K.paup0) * f if f > 0 or pente else 0.; return np.maximum(lo, hi - f * (hi - lo) - pente * (.5 - l) * .22 * (1 if f < .98 else 0))
    def image(s, nom, i, yeux, b):
        """Tous les points pour une image."""
        c, K = s.c, s.K; R = s.S[nom]; n = len(R['pen']); p = {k: v[i % n] for k, v in R.items()}; bo = K.bouche_de(nom, i, b); W = c.P.copy(); g = lambda n: float(p[n][0]); ferme = {0: 0., 1: .55, 2: 1.}[yeux]; ferme = 0. if K.yeux_ouverts(nom, i) else ferme
        W += K.souffle_poitrine[:, None] * (W - K.axe_poitrine) * (1, 1, .3) * .022 * g('resp'); dep, rt, formes = K.visage(bo, p, ferme); s._face = (dep, rt)
        for f, w in formes.items(): W += c.formes[f] * w
        if K.paupiere:
            f = max(ferme, g('pau')); q = W[s.ip].copy(); zl = s.ligne(q[:, 0], f, g('pente')); z = np.maximum(q[:, 2], zl); q[:, 1] = s.surf(q[:, 0], np.minimum(z, s.phi(q[:, 0]))) - .004; q[:, 2] = z
            if f < .98: q[s.coin, 1] += .13; W[s.ip] = q
            K.cils(s, W, f, g('pente'))
        W = K.retouche(s, W, p, bo); s._p = p; D = s.corps({**p, '_face': (dep, rt)}); return c.peau(W, D), p, D, bo
    def uv(s, p):
        """L'iris suit le regard (et reste tourné vers nous quand la tête tourne)."""
        u = s.c.uv.copy(); k = s.uv_oeil; r = p['reg']; dx = (s.K.regard0[0] + s.K.ecart_cri * (1 - min(float(p['pup'][0]), 1.))) * s.cote_o + .030 * r[0] - .0016 * p['tete'][0]; dz = np.full(len(dx), s.K.regard0[1] + .030 * r[1] + s.K.baisse_cri * (1 - min(float(p['pup'][0]), 1.))); t = s.K.pupille * float(p['pup'][0]); v = u[k] - s.K.iris - np.einsum('nij,nj->ni', s.Juv, np.stack([dx, dz], 1))[:, None]; u[k] = s.K.iris + np.clip(v / t, -.49, .49); return u
    # ---- passages d'un mouvement à l'autre (même principe que joue3d.py)
    def traits(s, nom):
        R = s.S[nom]; n = len(R['pen']); X = []; c = s.c; nz = ('Head', 'Hips', 'ForeArm_L', 'ForeArm_R', 'Hand_L', 'Hand_R', 'Foot_L', 'Foot_R')
        for i in range(n):
            p = {k: v[i] for k, v in R.items()}; D = s.corps(p); q = [ap(D[c.i[b]], c.o(b)[None])[0] for b in nz] + [ap(D[c.i['Head']], (c.o('Head') + (0, -.7, .1))[None])[0]]
            for k, x in COTE.items(): q.append(ap(D[c.i['Hand_' + x]], (c.o('Hand_' + x) + .5 * s.B[k]['h0'] + .15 * s.B[k]['p0'] * (1 - p['o' + k][:3].mean()))[None])[0])
            X.append(np.concatenate([np.ravel(q), p['x'] * s.K.poids_x]))
        X = np.array(X); v = np.gradient(X, axis=0) if nom not in s.a.boucles else (np.roll(X, -1, 0) - np.roll(X, 1, 0)) / 2; return np.hstack([X, v * 3.5])
    def fiche(s):
        X = {n: s.traits(n) for n in s.S if not n.startswith('souffle')}; sc = {n: dict(images=len(x), boucle=n in s.a.boucles) for n, x in X.items()}; pas = {}
        for a in X:
            pas[a] = {}
            for b in [*s.a.gestes, 'crie_debut', 'repos']:
                if a == b or a == 'crie' and b != 'repos': continue
                m = len(X[b]) if b == 'repos' else 7 if b == 'crie_debut' else 14; d = np.linalg.norm(X[a][:, None] - X[b][None, :m], axis=-1); j = d.argmin(1); pas[a][b] = [[int(u), round(float(e), 2)] for u, e in zip(j, d.min(1))]
            if a in s.a.gestes:
                n = len(X[a]); q = []
                for i in range(n): J = np.arange(i + 4, n - 6); d = np.linalg.norm(X[a][i] - X[a][J], axis=1) if len(J) else np.array([9.]); ok = np.where(d < .30)[0]; q.append([int(J[ok[-1]]), round(float(d[ok[-1]]), 2)] if len(ok) else [i, 9.])
                pas[a]['fin'] = q
        return dict(ips=IPS, scenes=sc, gestes=s.a.gestes, passages=pas)

class Plateau:
    """Le perso dans le studio, avec ses accessoires (objets qui flottent, flamme, cailloux…)."""
    def __init__(s, cle, l, h, ech, regard=None, champ=None, jeu=None):
        import rend, matieres_os, bpy; s.bpy = bpy; s.j = jeu or JeuOs(cle); K = s.j.K; s.st = rend.Studio(l, h, ech, regard=regard or K.regard_cam, champ=champ or K.champ); s.st.sc.cycles.transparent_max_bounces = 8; s.o, s.me = matieres_os.maillage(s.j.c); s.acc = K.accessoires(s)
    def rend(s, nom, i, yeux, bouche, f):
        W, p, D, bo = s.j.image(nom, i, yeux, bouche); s.me.vertices.foreach_set('co', W.astype(np.float32).ravel()); s.me.uv_layers[0].data.foreach_set('uv', s.j.uv(p).astype(np.float32).ravel()); s.me.update(); s.j.K.place(s, nom, i, p, D, bo, len(s.j.S[nom]['pen'])); s.st.image(f)
if __name__ == '__main__':
    cle, mode = sys.argv[1:3]
    if mode == 'fiche': json.dump(JeuOs(cle).fiche(), open(sys.argv[3], 'w')); sys.exit()
    if mode == 'planche':
        import cv2; sortie, col, part = sys.argv[3], int(sys.argv[4]), os.environ.get('PART', '0/1'); a, b = map(int, part.split('/')); G = os.environ.get('GROS'); c_ = JeuOs(cle).c.o('Head') if G else 0; pl = Plateau(cle, 280, 300, int(os.environ.get('ECH', 3)), *(((.25, 0, c_[2] + float(G.split(',')[0])), float(G.split(',')[1])) if G else ())); T = []
        for x in sys.argv[5:]: q = x.split(':'); n = q[0]; lo, hi, pas, bo, yy = (list(map(int, q[1:])) + [0, 999, 4, -1, 0][len(q) - 1:])[:5]; T += [(n, i, bo, yy) for i in range(lo, min(hi, len(pl.j.S[n]['pen'])), pas)]
        for k, (n, i, bo, yy) in list(enumerate(T))[a::b]:
            f = f'{sortie}.{k:03}.png'; pl.rend(n, i, yy, (0, 1, 2, 1)[(i // 4) % 4] if bo < 0 and n in pl.j.a.gestes else max(bo, 0), f); q = cv2.imread(f, -1).astype(np.float32); al = q[..., 3:] / 255; q = (q[..., :3] * al + np.float32([92, 74, 66]) * (1 - al)).astype(np.uint8).copy(); cv2.putText(q, f'{n} {i}', (4, 13), 0, .42, (255, 255, 255), 1, 16); cv2.imwrite(f, q)
        sys.exit()
    liste, dossier, l, h, ech, part = sys.argv[3:9]; a, b = map(int, part.split('/')); os.makedirs(dossier, exist_ok=True); L = list(dict.fromkeys(x.strip() for x in open(liste) if x.strip()))[a::b]; pl = Plateau(cle, int(l), int(h), int(ech))
    for x in L:
        f = f'{dossier}/{x.replace(" ", "_")}.png'
        if not os.path.exists(f): n, *q = x.split(); pl.rend(n, *map(int, q), f[:-4] + '.tmp.png'); os.rename(f[:-4] + '.tmp.png', f)
