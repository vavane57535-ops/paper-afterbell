"""Outils du lot « voyage au ski » : nappes de tissu, sangles, fourrure en pointes, pattes griffues, poids libres. Ne contient aucun personnage."""
from trait import *
import trait as _t
class Libre(list):
    """Attache à poids libres : Libre([os…], f) où f(sommets) rend une colonne de poids par os."""
    def __init__(s, noms, f): super().__init__(noms); s.f = f
if not hasattr(_t, '_poids_ski'):
    _t._poids_ski = _t.poids
    def _p(sk, v, f, noms, *a, **k):
        if not hasattr(noms, 'f'): return _t._poids_ski(sk, v, f, noms, *a, **k)
        W = np.zeros((len(v), len(sk.n))); w = np.maximum(noms.f(np.asarray(v, float)), 0) + 1e-7
        for j, n in enumerate(noms): W[:, sk.i(n)] += w[:, j]
        return W / W.sum(1, keepdims=True)
    _t.poids = _p
def lame(nom, P, w, ep, dehors, peint, att, n=9, taille=None, **k):
    """Mèche massive dont le dessin garde sa vraie taille (traits nets, épaisseurs en vrais millimètres)."""
    m = _t.lame(nom, P, w, ep, dehors, peint, att, n=n, **k); L = np.linalg.norm(np.diff(np.asarray(P, float), axis=0), axis=1).sum(); m.taille = taille or (max(w) * 4.6, L); return m
_g = lambda n: n[:-2] + ('_D' if n.endswith('_G') else '_G') if n[-2:] in ('_G', '_D') else n
def miroite(m, feuille=None):
    """Symétrique, y compris les attaches libres et les chaînes nommées …_G0 / …_D0."""
    r = reflet(m, feuille)
    if isinstance(m.att, Libre): f = m.att.f; r.att = Libre([_g(x) for x in m.att], lambda v: f(v * [-1, 1, 1]))
    if isinstance(m.att, tuple): r.att = ('chaine', [x.replace('_G', '_#').replace('_D', '_G').replace('_#', '_D') for x in m.att[1]])
    return r
def chaine_os(s, nom, pts, pere='tete'):
    l = []; p = pere
    for i in range(len(pts) - 1): o = f'{nom}{i}'; s.os(o, p, pts[i], pts[i + 1]); p = o; l.append(o)
    return l
def le_long(P, u):
    f = spline(P, 300); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]; return np.stack([np.interp(np.asarray(u) * D[-1], D, f[:, i]) for i in range(3)], -1), D[-1]
def coupe_os(P, n): return le_long(P, np.linspace(0, 1, n + 1))[0]
def bouge(s, noms, dv):
    for n in noms: i = s.i(n); s.pos[i] += V3(*dv); s.bout[i] += V3(*dv)
def cheville(s, y):
    """Rehausse chevilles et orteils des grandes créatures."""
    for g in 'GD': s.pos[s.i('pied_' + g)][1] = y; s.bout[s.i('jambe_' + g)][1] = y; s.bout[s.i('pied_' + g)][1] = y * .3; s.pos[s.i('orteil_' + g)][1] = y * .3; s.bout[s.i('orteil_' + g)][1] = y * .3
def facette(m):
    t = m.v[m.f]; n = nz(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); m.uv = m.uv[m.f].reshape(-1, 2) if m.uv is not None else None; m.v = t.reshape(-1, 3); m.n = np.repeat(n, 3, 0); m.f = np.arange(len(m.v)).reshape(-1, 3); return m
def nappe(nom, G, e, peint, att, a=(0, 1), envers=None, **k):
    """Pan de tissu épais. G[t, a] : grille de points (t du haut vers le bas) ; la face visible regarde vers dG/dt x dG/da si envers est faux."""
    G = np.asarray(G, float); m, n = G.shape[:2]; du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); N = nz(np.cross(dv, du)); N = -N if envers else N; A, B = G + N * e / 2, G - N * e / 2; T, U_ = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n), indexing='ij'); uv = np.stack([U_, T], -1); vs, us, f = [], [], []; k0 = 0
    def pose(X, Y, uvx, inv):
        nonlocal k0
        r, c = X.shape[:2]; vs.append(X.reshape(-1, 3)); us.append(uvx.reshape(-1, 2))
        for i in range(r - 1):
            for j in range(c - 1): p, q, t, w = k0 + i * c + j, k0 + (i + 1) * c + j, k0 + (i + 1) * c + j + 1, k0 + i * c + j + 1; f.extend([(p, q, t), (p, t, w)] if not inv else [(p, t, q), (p, w, t)])
        k0 += r * c
    s = bool(envers); pose(A, None, uv, s); pose(B, None, uv, not s); pose(np.stack([A[:, 0], B[:, 0]], 1), None, np.stack([uv[:, 0]] * 2, 1), not s); pose(np.stack([A[:, -1], B[:, -1]], 1), None, np.stack([uv[:, -1]] * 2, 1), s); pose(np.stack([A[0], B[0]], 1), None, np.stack([uv[0]] * 2, 1), s); pose(np.stack([A[-1], B[-1]], 1), None, np.stack([uv[-1]] * 2, 1), not s)
    L = np.linalg.norm(np.diff(G, axis=0), axis=2).sum(0).mean(); W = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1).max(); return Morceau(nom, np.concatenate(vs), f, None, np.concatenate(us), (W, L), peint, att, a=a, **k)
def ellipse(a, rx, rz, sq=2.):
    r = np.radians(np.asarray(a, float)); c, s = np.cos(r), np.sin(r); q = (np.abs(c) ** sq + np.abs(s) ** sq) ** (-1 / sq); return s * q * rx, c * q * rz
def ouvert(nom, rangs, e, peint, att, n=24, sq=2.2, bas=None, net=.4, anneaux=None, **k):
    """Vêtement ouvert devant. rangs : [(y, rx, rz, dz, ouverture en degrés)] ; peint avec a de 0 à 360 (180 = dos). bas(a) : décalage vertical de l'ourlet."""
    R = np.array(rangs, float); t = np.linspace(0, 1, len(R)); u = np.linspace(0, 1, anneaux or len(R) * 3 - 2); C = np.stack([np.interp(u, t, R[:, i]) * net + _t._cub(u, t, R[:, i]) * (1 - net) for i in range(5)], 1); G = []
    for i, (y, rx, rz, dz, o) in enumerate(C): a = np.linspace(o, 360 - o, n + 1); x, z = ellipse(a, rx, rz, sq); yy = y + (bas(a) * u[i] ** 3 if bas else 0); G.append(np.stack([x, np.broadcast_to(yy, x.shape), z + dz], 1))
    return nappe(nom, G, e, peint, att, a=(0, 360), **k)
def sangle(nom, P, N, w, e, peint, att, m=None, ferme=False, net=0., **k):
    """Bande plate posée sur une surface. P, N : points et normales ; w : demi-largeur (nombre ou liste)."""
    P = np.asarray(P, float); N = np.broadcast_to(np.asarray(N, float), P.shape); m = m or len(P)
    if m != len(P): C = spline(P, m, net); N = nz(np.stack([np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(P)), N[:, i]) for i in range(3)], 1))
    else: C = P
    T = np.gradient(C, axis=0)
    if ferme: T[0] = T[-1] = C[1] - C[-2]
    T = nz(T); N = nz(N - T * (N * T).sum(1, keepdims=True)); X = np.cross(N, T); W = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, np.size(w)), np.atleast_1d(w))[:, None]; return nappe(nom, np.stack([C - X * W, C + X * W], 1), e, peint, att, **k)
def tour(c, R, n, h=0., k=1.03, a0=0., a1=360., m=25, ref=(0, 0, 1)):
    """Cercle tracé sur un ellipsoïde (centre c, rayons R) dans le plan de normale n décalé de h. Renvoie points et normales."""
    n = nz(np.asarray(n, float)); x = nz(np.asarray(ref, float) - n * np.dot(ref, n)); y = np.cross(n, x); P, N = [], []; R = np.asarray(R, float)
    for a in np.radians(np.linspace(a0, a1, m)):
        d = x * math.cos(a) + y * math.sin(a); o = n * h; A = ((d / R) ** 2).sum(); B = 2 * (o * d / R ** 2).sum(); C = ((o / R) ** 2).sum() - 1; t = (-B + math.sqrt(max(B * B - 4 * A * C, 0))) / 2 / A; p = o + d * t; P.append(np.asarray(c) + p * k); N.append(nz(p / R ** 2))
    return np.array(P), np.array(N)
def cone(nom, P, r, peint, att, n=6, bout=.001, ventre=None, **k):
    """Griffe, croc, pique."""
    P = np.asarray(P, float); q = [(0, r, r), (1, bout, bout)] if ventre is None else [(0, r, r), (.45, r * ventre, r * ventre), (1, bout, bout)]; return tuyau(nom, P, q, peint, att, n=n, anneaux=k.pop('anneaux', len(P) + 1), net=k.pop('net', 1), bouts=(True, False), lisse_chemin=1, **k)
def poil(nom, p, o, d, L, w, peint, att, ep=.42, ouvre=.30, n=6, c=6, feuille='poil', racine=.5, **k):
    """Pointe de fourrure massive : part de p, s'écarte selon o, file selon d."""
    p, o, d = V3(p), nz(V3(o)), nz(V3(d)); return lame(nom, [p - o * w * racine - d * L * .10, p + o * L * ouvre * .55 + d * L * .30, p + o * L * ouvre + d * L * .66, p + o * L * ouvre * 1.05 + d * L], [w * .72, w, w * .66, 0], ep, o, peint, att, n=n, c=c, feuille=feuille, **k)
def rang(M, nom, C, rx, rz, angles, L, w, peint, att, d=(0, -1, 0), X=(1, 0, 0), Z=(0, 0, 1), sq=2., **k):
    """Rangée de pointes autour d'une section. C : centre, X/Z : axes, angles en degrés (0 = devant)."""
    X, Z = nz(X), nz(Z); al = k.pop('alterne', 0.); cree = []
    for i, a in enumerate(angles):
        x, z = ellipse(a, rx, rz, sq); o = nz(X * x / rx ** 2 + Z * z / rz ** 2); l = (L[i % len(L)] if np.size(L) > 1 else L) * (1 - al * (i % 2)); cree.append(poil(nom, V3(C) + X * x + Z * z, o, d(a) if callable(d) else d, l, w, peint, att, **k))
    M += cree; return cree
def patte(s, g, col, griffe, att=True, doigts=3, taille=1., Lg=.55, plume=1., feuille=None, gros=1., courbe=.45, eventail=.22):
    """Main de créature : paume taillée, doigts massifs en deux segments, grandes griffes."""
    c = 1 if g == 'G' else -1; m = np.array([c, 1, 1]); W = s.P['main_G']; h = s.main * taille; d = s.d; z = V3(0, 0, 1); n = V3(-math.sin(ANG), -math.cos(ANG), 0); A = ['main_' + g, 'doigts_' + g]; M = []; X = nz(np.cross(n, d))
    q = tuyau('paume', [W - d * h * .30, W + d * h * .35, W + d * h * 1.0], [(0, h * .34, h * .26), (.35, h * .52, h * .27), (.8, h * .56, h * .24), (1, h * .44, h * .16)], col, A[:1], n=10, anneaux=6, devant=n, sq=2.8, net=.7, plume=plume); M.append(q)
    os_ = np.linspace(.40, -.40, doigts)
    for i, o in enumerate(os_):
        r = h * (.60 / doigts) * gros; a = W + d * h * .86 + z * o * h; e = z * o * h * eventail; b = a + d * h * .52 + e; k = b + d * h * .30 * (1 - courbe) + n * h * .42 * courbe + e * .4
        M.append(tuyau('doigt', [a, b, k], [(0, r * .92, r * .92), (.45, r * 1.06, r * 1.02), (.62, r * .90, r * .9), (1, r * .62, r * .62)], col, A[1:], n=7, anneaux=5, devant=n, net=.8, plume=plume * .8)); t = nz(nz(k - b) + z * o * eventail * .8); M.append(cone('griffe', [k - t * r * .5, k + t * h * Lg * .5 + n * h * .02, k + t * h * Lg + n * h * Lg * .40], r * .84, griffe, A[1:], n=6, plume=plume * .7, brille=.5))
    r = h * .20 * gros; a = W + d * h * .16 + z * h * .36; b = a + d * h * .36 + z * h * .34 + n * h * .08; k = b + d * h * .30 + z * h * .06 + n * h * .16; M.append(tuyau('pouce', [a, b, k], [(0, r, r), (.5, r * 1.05, r), (1, r * .62, r * .62)], col, ['pouce_' + g], n=7, anneaux=5, devant=n, net=.8, plume=plume * .8)); t = nz(k - b); M.append(cone('griffe', [k - t * r * .4, k + t * h * Lg * .45, k + t * h * Lg * .8 + n * h * Lg * .3], r * .72, griffe, ['pouce_' + g], n=6, plume=plume * .7, brille=.5))
    if c < 0:
        for q in M: q.v = q.v * m; q.f = q.f[:, ::-1]; q.n = q.n * m
    return M
def mains_s(s, col, ep=1.2, griffe=0., tris=2000, plume=.8, qui='GD', pas=1.):
    """Mains lisses à l'échelle du squelette (le gabarit commun est limité aux petites mains)."""
    o = []; w = s.P['main_G']; k = max(1., s.main / .085); lo, hi = V3(w[0] - .06 * k, w[1] - .26 * k, -.09 * k), V3(w[0] + .22 * k, w[1] + .07 * k, .14 * k); f0 = main_sdf(s, ep, griffe)
    for g in qui: c = 1 if g == 'G' else -1; A, B = (lo, hi) if c > 0 else (V3(-hi[0], lo[1], lo[2]), V3(-lo[0], hi[1], hi[2])); o.append(volume('main_' + g, lambda p, c=c: np.where(p[..., 0] * c > 0, f0(p), 1.), tuple(A), tuple(B), .0046 * k * pas, tris // 2, col, ['avant_' + g, 'main_' + g, 'doigts_' + g, 'pouce_' + g], dur=.012 * k, plume=plume))
    return o
def boule_tete(s, Hc, R, col, face=2.3, nom='tete', n=30, m=20, menton=0., joue=.03, plume=1., **k):
    t = boule(nom, Hc, R, col, 'tete', n=n, m=m, plume=plume, deforme=lambda d: np.stack([1 + joue * np.exp(-((d[:, 1] + .25) / .35) ** 2) - menton * np.maximum(-d[:, 1] - .25, 0), np.where(d[:, 1] < 0, .97, 1.), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1), **k); t.face = (face, Hc[1] + R[1], R[1] * 2); return t
def calotte(Hc, R, col, k=1.09, creux=.19, front=.30, **o): return boule('calotte', Hc + [0, .006, -.006], np.asarray(R) * [k - .01, k, k + .02], col, 'tete', n=o.pop('n', 24), m=o.pop('m', 15), deforme=lambda d: 1 - creux * ss(.0, .16, d[:, 2] - front - .62 * np.maximum(d[:, 1], 0) ** 1.4 + .35 * np.maximum(-d[:, 1], 0)), **o)
def sur(Hc, R):
    """Repère du crâne : az 0 = devant, 90 = sa gauche ; el 90 = sommet ; r = 1 à la surface."""
    def tp(az, el, r=1.): a, e = math.radians(az), math.radians(el); return Hc + R * r * V3(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
    return tp
def poids_jupe(y0, y1, k=.74, lx=.16, haut='bassin'):
    """Jupe ou pan de manteau : suit le bassin en haut, les cuisses en bas."""
    def f(v): t = np.clip((y0 - v[:, 1]) / (y0 - y1), 0, 1); x = np.clip(v[:, 0] / lx, -1, 1); q = ss(.05, 1., t) * k; g = .5 + .5 * np.sign(x) * np.abs(x) ** .8; return np.stack([1 - q, q * g, q * (1 - g)], 1)
    return Libre([haut, 'cuisse_G', 'cuisse_D'], f)
def fond_grad(col, bas=None, t0=.45, traits=(), enc=None, haut=None):
    """Dessin de mèche : aplat, dégradé vers la pointe, quelques traits de plume."""
    def f(c):
        c.fond(col)
        if haut: c.degrade(.0, .5, haut, .8, 0.)
        if bas: c.degrade(t0, 1., bas, 0., 1.)
        for a, e in traits: c.trait([(a, .18), (a + (90 - a) * .3, .56), (90 + (a - 90) * .25, .93)], e, enc, (.15, 1, .1))
        if traits: c.trait([(262, .2), (268, .6), (270, .9)], traits[0][1], enc)
    return f
# ───────────── corps humains ─────────────
def buste(s, y1=None, lx=.09, k=.80):
    """Attache d'un vêtement long : torse, colonne, bassin puis les deux cuisses jusqu'à l'ourlet y1."""
    hy = s.hy; yc, yt = s.P['colonne'][1], s.P['torse'][1]; e = max(yt - yc, .05); y1 = y1 if y1 is not None else hy - .4
    def f(v):
        y = v[:, 1]; a = ss(yt - e * .35, yt + e * .55, y); b = ss(yc - e * .55, yc + e * .45, y) * (1 - a); c = 1 - a - b; q = np.clip((hy + .02 - y) / max(hy + .02 - y1, .05), 0, 1); q = ss(.0, .9, q) * k; x = np.clip(v[:, 0] / lx, -1, 1); g = .5 + .5 * np.sign(x) * np.abs(x) ** .8; return np.stack([a, b, c * (1 - q), c * q * g, c * q * (1 - g)], 1)
    return Libre(['torse', 'colonne', 'bassin', 'cuisse_G', 'cuisse_D'], f)
def ourlet(m, n, bas, haut=0., p=6, irr=0.):
    """Ourlet en dents : une pièce tuyau à n = 2 x dents ; bas / haut : amplitude vers le bas et vers le haut."""
    q = np.round(m.uv[:, 0] * n).astype(int) % n; m.v[:, 1] -= m.uv[:, 1] ** p * np.where(q % 2, bas * (1 + irr * np.sin(q * 2.3)), -haut * (1 + irr * np.cos(q * 1.7))); m.n = norm_l(m.v, m.f); return m
def robe(nom, cles, peint, att, n=26, sq=2.35, net=.5, anneaux=16, bouts=(True, False), **k):
    """Vêtement enveloppant fermé. cles : [(y, rx, rz, dz)] de haut en bas."""
    c = np.array([[*q] + [0] * (4 - len(q)) for q in cles], float); L = c[0, 0] - c[-1, 0]; return tuyau(nom, [(0, c[0, 0], 0), (0, c[-1, 0], 0)], [((c[0, 0] - y) / L, rx, rz, 0, dz) for y, rx, rz, dz in c], peint, att, n=n, anneaux=anneaux, sq=sq, net=net, bouts=bouts, **k)
def manches(s, cles, peint, fin=-.004, haut=-.035, n=18, anneaux=18, net=.7, nom='manche', **k):
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; d = s.d; m = tuyau(nom + '_G', [a + d * haut + [0, .004, 0], a, b, w + d * fin], cles, peint, ['torse', 'epaule_G', 'bras_G', 'avant_G'], n=n, anneaux=anneaux, net=net, dur=k.pop('dur', .022), **k); return [m, miroite(m)]
def jambes(s, cles, peint, bas=.15, x=.012, n=18, anneaux=18, net=.7, sq=2.3, nom='jambe', haut=.06, **k):
    h, g, an = s.P['cuisse_G'], s.P['jambe_G'], s.P['pied_G']; m = tuyau(nom + '_G', [h + [-.006, haut, 0], h + [.006, -.05, .002], g + [x, 0, .006], an + [x, bas, .004]], cles, peint, ['bassin', 'cuisse_G', 'jambe_G'], n=n, anneaux=anneaux, sq=sq, net=net, dur=k.pop('dur', .03), **k); m.v[:, 0] = np.maximum(m.v[:, 0], .006); return [m, miroite(m)]
def plis_bras(c, e=4., enc=None):
    for A in (0, 175): c.trait([(A - 50, .50), (A - 8, .455), (A + 26, .50), (A + 58, .475)], e, enc, plein=(.1, 1, .8, .1)); c.trait([(A + 20, .555), (A + 48, .575)], e * .8, enc)
    c.trait([(-20, .80), (18, .83), (50, .80)], e, enc); c.trait([(130, .74), (158, .79), (178, .78)], e, enc); c.trait([(70, .16), (88, .24), (84, .34)], e * .85, enc)
def plis_jambe(c, e=4.4, enc=None):
    c.trait([(-52, .10), (-20, .16), (16, .14)], e, enc); c.trait([(-30, .45), (4, .50), (38, .46)], e, enc); c.trait([(-14, .555), (16, .585)], e * .8, enc); c.trait([(-60, .86), (-22, .72), (14, .70), (22, .80)], e, enc, plein=(.1, 1, .9, .2)); c.trait([(-40, .95), (-10, .89), (16, .91)], e, enc); c.trait([(140, .52), (172, .47), (180, .48)], e, enc); c.trait([(-180, .48), (-140, .54)], e, enc); c.trait([(130, .9), (160, .76), (180, .77)], e, enc); c.trait([(-180, .85), (-150, .92), (-120, .84)], e, enc)
def lunettes(Hc, R, x, y, r, col, face, k=1.10, ep=.0065, branche=True, **o):
    """Lunettes rondes : x, y en coordonnées du visage (écart au centre, hauteur), r rayon en mètres."""
    M = []; az = math.degrees(x * face); Y = Hc[1] + R[1] - y * R[1] * 2; el = math.degrees(math.asin(np.clip((Y - Hc[1]) / R[1], -1, 1))); tp = sur(Hc, R); C = []
    for g in (1, -1):
        c = tp(az * g, el, k); n = nz((c - Hc) * V3(.75, .2, 1.)); X = nz(np.cross((0, 1, 0), n)); Y_ = np.cross(n, X); C.append((c, n, X, Y_)); P = [c + X * math.cos(q) * r + Y_ * math.sin(q) * r for q in np.linspace(0, 2 * np.pi, 19)]; T = tuyau('monture', P, [(0, ep, ep), (1, ep, ep)], col, 'tete', n=5, anneaux=19, devant=n, lisse_chemin=1, bouts=(False, False), plume=.45, brille=.7, **o); M.append(T)
        if branche: a = c + X * g * r; M.append(tuyau('branche', [a, tp(72 * g, el + 2, k + .02), tp(98 * g, el + 3, 1.05)], [(0, ep * .8, ep), (1, ep * .8, ep)], col, 'tete', n=5, anneaux=6, lisse_chemin=1, plume=.45, brille=.7))
    a, b = C[0][0] - C[0][2] * r, C[1][0] + C[1][2] * r; M.append(tuyau('pont', [a, (a + b) / 2 + V3(0, .010, .010), b], [(0, ep, ep), (1, ep, ep)], col, 'tete', n=5, anneaux=6, devant=(0, 1, 0), lisse_chemin=1, plume=.45, brille=.7)); return M
def touffes(M, nom, P, N, L, w, peint, att, d, **k):
    """Fourrure en grosses touffes le long d'une ligne : P points, N dehors, d direction de chute (vecteur, liste ou fonction(i))."""
    r = []
    for i, (p, o) in enumerate(zip(P, N)): l = L[i % len(L)] if np.size(L) > 1 else L; r.append(poil(nom, p, o, d(i) if callable(d) else d, l, w, peint, att, **k))
    M += r; return r
def allege(M):
    """Chaussure du commun, version légère : moitié moins de lacets, pas d'œillets."""
    r = []; k = 0
    for m in M:
        if m.nom == 'oeillet': continue
        if m.nom == 'lacet':
            k += 1
            if (k - 1) // 2 % 2: continue
        r.append(m)
    return r
def fourrure(nom, P, cles, col, att, dents=9, bas=.03, haut=.004, ombre=None, traits=True, **k):
    """Manchon de fourrure à ourlet en grosses dents (P du haut vers le bas)."""
    n = dents * 2; d = nz(V3(P[-1]) - V3(P[0]))
    def pf(c):
        c.fond(col)
        if ombre: c.degrade(.45, 1., ombre, 0., .85)
        if traits:
            for i in range(dents): a = -180 + (i + .5) * 360 / dents; c.trait([(a + (i % 3 - 1) * 5, .30), (a + 4, .6), (a, .98)], 3.4); c.trait([(a + 180 / dents, .55), (a + 180 / dents - 3, .82)], 2.8)
    m = tuyau(nom, P, cles, pf, att, n=n, anneaux=k.pop('anneaux', 5), net=k.pop('net', .5), bouts=k.pop('bouts', (True, True)), **k); q = np.round(m.uv[:, 0] * n).astype(int) % n; m.v += d * (m.uv[:, 1] ** 4 * np.where(q % 2, bas * (1 + .35 * np.sin(q * 2.3)), -haut))[:, None]; m.n = norm_l(m.v, m.f); return m
