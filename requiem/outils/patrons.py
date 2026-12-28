"""Patrons complémentaires : nappes de tissu (jupe, pans, cols, couronne), chaînes d'os, cônes, tête."""
from trait import *
from trait import _cub
def tri(x): return 2 * np.abs(x - np.floor(x + .5))  # onde triangulaire 0..1, minimum aux entiers
def nappe(nom, S, a0, a1, na, nt, ep, peint, att, doublure=None, ferme=False, sens=None, **k):
    """Tissu : S(A en degrés, T) -> points (…, 3). ep : épaisseur vers l'intérieur (0 : simple feuille, l'envers paraît noir). doublure : couleur ou dessin de l'envers. ferme : la nappe fait le tour. Renvoie une liste de morceaux."""
    A, T = np.meshgrid(np.linspace(a0, a1, na + 1), np.linspace(0, 1, nt + 1)); P = np.asarray(S(A, T), float); m = na + 1; sh = P.reshape(-1, 3); q = np.arange((nt + 1) * m).reshape(nt + 1, m); a, b, c, d = q[:-1, :-1].ravel(), q[1:, :-1].ravel(), q[1:, 1:].ravel(), q[:-1, 1:].ravel(); f = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); n = norm_l(sh, f); C = P.mean(1, keepdims=True).repeat(m, 1).reshape(-1, 3)
    if (sens or ((sh - C) * n).sum()) < 0: f, n = f[:, ::-1], -n
    uv = np.stack([(A - a0) / (a1 - a0), T], -1).reshape(-1, 2); L = np.linalg.norm(np.diff(P, axis=0), axis=-1).sum(0).max(); W = np.linalg.norm(np.diff(P, axis=1), axis=-1).sum(1).max(); inn = sh - n * ep; v, nn, uu, F_, base = [sh], [n], [uv], [f], len(sh)
    if ep:
        if doublure is None: v.append(inn); nn.append(-n); uu.append(uv); F_.append(f[:, ::-1] + base); base *= 2
        for e, prox in [(q[-1], P[-2]), (q[0], P[1])] + ([] if ferme else [(q[:, 0], P[:, 1]), (q[:, -1], P[:, -2])]):
            x, l = sh[e], len(e); no = nz(np.cross(np.gradient(x, axis=0), n[e])); no = np.where(((x - prox) * no).sum(1, keepdims=True) < 0, -no, no); r = np.concatenate([x, inn[e]]); i = np.arange(l - 1); g = np.concatenate([np.stack([i, i + 1, i + 1 + l], 1), np.stack([i, i + 1 + l, i + l], 1)]); w = (np.cross(r[g[:, 1]] - r[g[:, 0]], r[g[:, 2]] - r[g[:, 0]]) * no[g[:, 0] % l]).sum(1); v.append(r); nn.append(np.concatenate([no, no])); uu.append(np.concatenate([uv[e], uv[e]])); F_.append(np.where(w[:, None] < 0, g[:, ::-1], g) + base); base += 2 * l
    M = [Morceau(nom, np.concatenate(v), np.concatenate(F_), np.concatenate(nn), np.concatenate(uu), (W, L), peint, att, a=(a0, a1), **k)]
    if doublure: M.append(Morceau(nom + '_dbl', inn, f[:, ::-1], -n, uv, (W, L), doublure, att, a=(a0, a1), **{**k, 'plume': 0.}))
    return M
def meche(nom, P, w, ep, dehors, peint, att, taille, n=14, dens=1., feuille='cheveux', **k): m = lame(nom, P, w, ep, dehors, peint, att, n=n, feuille=feuille, **k); m.taille = taille; m.dens = dens; return m
def chaine_os(s, nom, pere, pts, n, suf=''):
    """n os répartis le long d'une courbe ; renvoie leurs noms."""
    C = spline(np.array(pts, float), n + 1) if len(pts) != n + 1 else np.array(pts, float); l = []; p = pere
    for i in range(n): o = f'{nom}{i}{suf}'; s.os(o, p, C[i], C[i + 1]); p = o; l.append(o)
    return l
def corde(nom, P, r, peint, att, n=12, anneaux=None, sq=2., profil=None, devant=(0, 0, 1), fin=1., **k):
    """Tentacule, queue, corne : r = rayons le long ; fin > 1 resserre les anneaux vers le bout."""
    r = np.atleast_1d(np.array(r, float)); t = 1 - (1 - np.linspace(0, 1, anneaux or 24)) ** fin; q = _cub(t, np.linspace(0, 1, len(r)), r); return tuyau(nom, P, [(a, max(b, .0006), max(b * (profil or 1.), .0006)) for a, b in zip(t, q)], peint, att, n=n, anneaux=2, devant=devant, sq=sq, net=1., lisse_chemin=1, **k)
def crane(Hc, R): 
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    return tp
def cercle(x, y, r, n=18, ry=None, a0=0., a1=360.): return [(x + math.cos(math.radians(q)) * r, y + math.sin(math.radians(q)) * (ry or r)) for q in np.linspace(a0, a1, n, endpoint=a1 - a0 < 359)]
