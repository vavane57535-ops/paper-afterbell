"""Les sept autres peluches, chacune d'après son image. python outils/troupe.py lun|usayuko|ashura|miles|tirlot|lysia|frigy [sortie]
Même squelette que Simon : elles dansent toutes les danses. La tête se lit en points de l'image (t), le corps en unités."""
import sys
import couture
from couture import *
from scipy.spatial import Delaunay
class Path:                                           # un point est-il dans la forme ?
    def __init__(s, B): s.a, s.b = B, np.roll(B, -1, 0)
    def contains_points(s, p):
        p = np.reshape(p, (-1, 2)); a, b = s.a[None], s.b[None]; x, y = p[:, None, 0], p[:, None, 1]; c = (a[..., 1] > y) != (b[..., 1] > y); d = b[..., 1] - a[..., 1]; d = np.where(np.abs(d) < 1e-12, 1e-12, d); return (c & (x < a[..., 0] + (y - a[..., 1]) * (b[..., 0] - a[..., 0]) / d)).sum(1) % 2 == 1
couture.regle(JUSTE=True, CLAIR=True); QUI = sys.argv[1]; AV = (0, 0, 1); SA = lambda h: A([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)

# ── les écussons et les fils : une forme à plat, posée sur n'importe quelle surface. surf(points à plat, hauteur) -> places
def ecusson(poly, surf, c, ep=.05, poids=w_torse, pas=.15, poil=.35, lisere=None, vis=0.):
    poly = A(poly, float); B = []
    for a, b in zip(poly, np.roll(poly, -1, 0)): k = max(1, int(np.ceil(np.linalg.norm(b - a) / pas))); B += [a + (b - a) * i / k for i in range(k)]
    B = A(B); n = len(B); ch = Path(B); lo, hi = B.min(0), B.max(0); gx, gy = np.meshgrid(np.arange(lo[0] + pas / 2, hi[0], pas), np.arange(lo[1] + pas / 2, hi[1], pas * .87)); gx[::2] += pas / 2; G = np.c_[gx.ravel(), gy.ravel()]
    def bord(p): a, b = B, np.roll(B, -1, 0); ab = b - a; u = np.clip(np.einsum('pnk,nk->pn', p[:, None] - a[None], ab) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1); return np.linalg.norm(p[:, None] - a[None] - u[..., None] * ab[None], axis=2).min(1)
    G = G[ch.contains_points(G)] if len(G) else G; G = G[bord(G) > pas * .45] if len(G) else G; Q = np.vstack([B, G]); T = Delaunay(Q).simplices; T = T[ch.contains_points(Q[T].mean(1))]; d = Q[T[:, 1]] - Q[T[:, 0]]; e = Q[T[:, 2]] - Q[T[:, 0]]; cr = d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]; T = T[np.abs(cr) > 1e-7]; cr = cr[np.abs(cr) > 1e-7]; T[cr < 0] = T[cr < 0][:, ::-1]
    h = np.r_[np.full(n, ep * .55), ep * (.75 + .35 * lisse(bord(G) / .12))] if len(G) else np.full(n, ep * .8)
    V = np.vstack([surf(Q, h), surf(B, np.full(n, -.05))]); m = len(Q); F = [tuple(x) for x in T]; i = np.arange(n); j = (i + 1) % n; s = ((B[i][:, 0] * B[j][:, 1] - B[j][:, 0] * B[i][:, 1]).sum() > 0)
    for a, b in zip(i, j): F += [(a, m + a, m + b), (a, m + b, b)] if s else [(a, m + b, m + a), (a, b, m + b)]
    F = A(F); fn = np.cross(V[F[:len(T), 1]] - V[F[:len(T), 0]], V[F[:len(T), 2]] - V[F[:len(T), 0]]); hn = surf(Q[T[:, 0]], np.full(len(T), 1.)) - surf(Q[T[:, 0]], np.zeros(len(T)))
    if (fn * hn).sum() < 0: F = F[:, ::-1]
    if lisere: ecusson(B.mean(0) + (B - B.mean(0)) * (1 + 2 * lisere[1] / np.ptp(B, 0).mean()), surf, lisere[0], ep * .5, poids, pas, poil)
    piece(V, F, c, poids, poil, vis)
def fil(pts, surf, e, c, poids=w_torse, n=None, m=6, poil=.2, plus=.35, droit=False):
    q = A(pts, float); q = q if droit else courbe(q, n or max(6, int(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / .16))); C = surf(q, np.full(len(q), e * plus)); N = norme(surf(q, np.full(len(q), 1.)) - surf(q, np.zeros(len(q)))); U, W = reperes(C, N); V, F = tube(C, U, W, np.full(len(C), e), np.full(len(C), e), m); piece(V, F, c, poids, poil)
ventre = lambda q, h: np.c_[q[:, 0], q[:, 1], face(q[:, 0], q[:, 1]) + h]                  # le devant du buste
def tete_(plus=0.): return lambda q, h: np.c_[q[:, 0], q[:, 1] + TY, devant(q[:, 0], q[:, 1], plus) + h]
def dessus_tout(q, h):
    z = devant_de(q[:, 0], q[:, 1]); bon = z > -50; d = np.linalg.norm(q[:, None] - q[None][:, bon], axis=2).argmin(1); z = np.where(bon, z, z[bon][d]); return np.c_[q[:, 0], q[:, 1] + TY, z + h]
def T_(pts): return A([t(*p) for p in pts])
def hexa(cx, cy, r, k=1.12): a = np.arange(6) * np.pi / 3 + np.pi / 2; return np.c_[cx + r * np.cos(a) * 1.0, cy + r * k * np.sin(a)]
def rond(cx, cy, r, n=18): a = np.arange(n) / n * 2 * np.pi; return np.c_[cx + r * np.cos(a), cy + r * np.sin(a)]
def etoile(cx, cy, r, k=.45, n=5, a0=np.pi / 2): a = a0 + np.arange(2 * n) * np.pi / n; q = np.where(np.arange(2 * n) % 2, r * k, r); return np.c_[cx + q * np.cos(a), cy + q * np.sin(a)]

# ── la tête, le buste
def tete(peau, oreilles=False, rayons=(2.46, 2.14, 2.06), cy=2.12):
    V, F = sphere((0, TY + cy, 0), rayons, 52, 36, visage); piece(V, F, peau, 'tete', .55, 1.)
    for s in ((1, -1) if oreilles else ()): V, F = sphere((s * 2.66, TY + 1.16, -.05), (.44, .47, .24), 18, 12); piece(V, F, peau, 'tete', .55)
def tranche(ys, a, b, c, poids=w_torse, e=ETO, m=36, bouts=(0, 0), zc=0., poil=.9, bord=None):
    """un vêtement autour du buste : hauteurs, demi-largeurs, demi-épaisseurs ; « bord » déplace la dernière tranche (un ourlet en pointe, des crans)"""
    n = max(4, int(abs(ys[-1] - ys[0]) / .17) + 2); P_ = courbe(np.c_[ys, a, b], n); y, a, b = P_.T; C = np.c_[0 * y, y, np.full(n, zc)]; V, F = tube(C, np.tile([1., 0, 0], (n, 1)), np.tile([0, 0, 1.], (n, 1)), a, b, m, e, 0., bouts)
    if bord: d = bord(np.arctan2(V[:n * m, 2], V[:n * m, 0])); k = np.repeat(np.linspace(0, 1, n) ** 2, m); V[:n * m, 1] += d * k
    piece(V, F, c, poids, poil); return y, a, b
def buste(c, bas=3.72): y = courbe(np.c_[Y, Y], 17)[:, 0]; tranche(Y, AA, BB, c, bouts=(1, 1), m=32, poil=.8)
def w_jupe(V):                                        # ce qui tombe sur les cuisses les suit un peu
    o = w_torse(V); y, x = V[:, 1], V[:, 0]; k = .75 * lisse((3.35 - y) / 1.3); g = lisse(.5 + x / 1.1); b = o['bassin']; o['bassin'] = b * (1 - k); o['cuisse_G'] = b * k * g; o['cuisse_D'] = b * k * (1 - g); return o
def col(c, h=(0, .26), e=(.27, .24), c2=None, cotes=0):
    for i, (hh, ee) in enumerate(zip(h, e)):
        g = 1. - .03 * i; anneau([(.0, 5.98 + hh, 1.06 * g), (-.66, 6.06 + hh, .90 * g), (-1.16 * g, 6.20 + hh, .16), (-.80, 6.24 + hh, -.80 * g), (0, 6.24 + hh, -1.06 * g), (.80, 6.24 + hh, -.80 * g), (1.16 * g, 6.20 + hh, .16), (.66, 6.06 + hh, .90 * g), (.0, 5.98 + hh, 1.06 * g)], [ee] * 9, c2 if c2 is not None and i else c, 14, 40)

# ── les membres, par tronçons de couleur
class Membre:
    def __init__(s, cote, genre, rayons, n=30, extra=.34):
        s.x = 1 if cote == 'G' else -1; s.N = [q + cote for q in (('bras_', 'avant_', 'main_') if genre == 'bras' else ('cuisse_', 'jambe_', 'pied_'))]
        s.C, s.U, s.W, s.r, _, l1, l2 = boudin(*s.N, rayons, n, extra=(extra, 0)); s.pw = poids_membre(s.N, 'torse' if genre == 'bras' else 'bassin', l1, l2); s.n = n; s.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.C, axis=0), axis=1))]; s.cU = np.sign(s.U[:, :1]); s.cW = np.sign(s.W[:, 2:]); s.d = norme(s.C[-1] - s.C[-3])
    def troncons(s, bornes, couleurs, poil=1., m=20, fin=1):
        """bornes : de 0 à 1 le long du membre"""
        for i, (a, b, c) in enumerate(zip(bornes[:-1], bornes[1:], couleurs)):
            k = np.unique(np.r_[a * (s.n - 1), np.arange(int(np.ceil(a * (s.n - 1) + .15)), int(np.floor(b * (s.n - 1) - .15)) + 1), b * (s.n - 1)]); f = lambda q: np.stack([np.interp(k, np.arange(s.n), q[:, j]) for j in range(3)], 1); r = np.interp(k, np.arange(s.n), s.r); V, F = tube(f(s.C), norme(f(s.U)), norme(f(s.W)), r, r * .97, m, 2., 0., (int(i == 0), int(i == len(couleurs) - 1 and fin))); piece(V, F, c, s.pw, poil)
    def evase(s, c, cran=.0, ouvert=0., m=48, dedans=None, creux_=.7):                       # une manche ouverte : le bord, l'intérieur, et un cran en V au-dessus de la main
        V, F = tube(s.C, s.U, s.W, s.r, s.r * .97, m, 2., 0., (1, 0)); i = (s.n - 1) * m; a = np.arange(m) / m * 2 * np.pi; D = np.cos(a)[:, None] * s.U[-1] + np.sin(a)[:, None] * s.W[-1]; f = D @ (s.W[-1] * s.cW[-1]); o = D @ (s.U[-1] * s.cU[-1]) * s.x; g = np.clip(1 - np.abs(np.arctan2(o, f) - ouvert) / .30, 0, 1); bord = V[i:i + m] - s.d * (cran * g)[:, None]; V[i:i + m] = bord; V[i - m:i] -= s.d * (cran * .6 * g)[:, None]; piece(V, F, c, s.pw)
        R_ = [bord]; n0 = s.C[-1]
        for k, q in ((.25, .80), (.6, .62), (1., .55)): R_.append(n0 - s.d * (creux_ * k + cran * 1.05 * g * (1 - k) ** .5)[:, None] + D * s.r[-1] * q)
        W_ = np.vstack(R_ + [[n0 - s.d * creux_]]); F = [f_ for j in range(3) for k in range(m) for f_ in ((j * m + k, (j + 1) * m + (k + 1) % m, j * m + (k + 1) % m), (j * m + k, (j + 1) * m + k, (j + 1) * m + (k + 1) % m))] + [(3 * m + k, 4 * m, 3 * m + (k + 1) % m) for k in range(m)]; F = A(F); fn = np.cross(W_[F[0, 1]] - W_[F[0, 0]], W_[F[0, 2]] - W_[F[0, 0]]); F = F if fn @ (n0 - W_[F[0, 0]]) > 0 else F[:, ::-1]; piece(W_, F, c if dedans is None else dedans, s.N[2], .5)
    def surf(s, q, h):                                # q : longueur le long du membre, distance autour (0 : devant, + : vers l'extérieur)
        i = np.interp(q[:, 0], s.L, np.arange(s.n)); f = lambda a: np.stack([np.interp(i, np.arange(s.n), a[:, j]) for j in range(3)], 1); r = np.interp(i, np.arange(s.n), s.r); a = s.x * q[:, 1] / .8; return f(s.C) + (norme(f(s.W * s.cW)) * np.cos(a)[:, None] + norme(f(s.U * s.cU)) * np.sin(a)[:, None]) * (r + h)[:, None]
    def ecusson(s, poly, c, ep=.04, **o): ecusson(poly, s.surf, c, ep, s.pw, **o)
    def fil(s, pts, e, c, **o): fil(pts, s.surf, e, c, s.pw, **o)
    def bague(s, t0, e, l, c, plus=0., poids=None, carre=2.6, poil=.6):                       # un anneau autour du membre : place, épaisseur, demi-longueur
        i = t0 * (s.n - 1); f = lambda q: np.array([np.interp(i, np.arange(s.n), q[:, j]) for j in range(3)]); C, U, W = f(s.C), norme(f(s.U)), norme(f(s.W)); r = np.interp(i, np.arange(s.n), s.r) + plus; a = np.arange(26) / 26 * 2 * np.pi; D = np.cos(a)[:, None] * U + np.sin(a)[:, None] * W; T = norme(np.cross(U, W)); V, F = tube(C + D * r, D, np.tile(T, (26, 1)), np.full(26, e), np.full(26, l), 10, carre, ferme=True); piece(V, F, c, poids or s.pw, poil)
    def main(s, c, r=.60, poil=.55): s.cm = s.C[-1] + s.d * .34; V, F = sphere(s.cm, (r, r, r * .97), 20, 14); piece(V, F, c, s.N[2], poil); s.rm = r
    def bandes(s, c, traits, e=.016):                                                         # des fils sur la main : plans qui coupent la boule
        for nx, ny, nz, d0 in traits:
            k = norme(A([nx * s.x, ny, nz], float)); u = norme(np.cross(k, [0.02, .1, 1.])); v = np.cross(k, u); rr = np.sqrt(max(s.rm ** 2 - d0 ** 2, .01)); a = np.arange(28) / 28 * 2 * np.pi; C = s.cm + k * d0 + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) * rr; D = norme(C - s.cm); V, F = tube(C, k * np.ones((28, 1)), D, np.full(28, e), np.full(28, e), 5, ferme=True); piece(V, F, c, s.N[2], .1)
BANDES = [(.35, 1, .1, .22), (.35, 1, .1, -.12), (-.8, 1, .2, .05), (-.8, 1, .2, .34), (.9, .6, -.2, .30), (1, -.15, .3, -.05)]

# ── les pieds
ZZ = A([-1.02, -.94, -.70, -.25, .25, .75, 1.25, 1.70, 2.02, 2.14]); LA_ = A([.16, .56, .84, .92, .94, .98, 1.02, .97, .70, .22]); HA = A([.36, 1.00, 1.42, 1.66, 1.68, 1.58, 1.38, 1.20, .88, .36]); BA = A([.44, .10, .0, .0, .0, .0, .0, .02, .10, .38])
class Pied:
    def __init__(s, cote, c, large=1., haut=1., zz=ZZ, la=LA_, ha=HA, ba=BA, poil=.8, e=2.3):
        s.bn = 'pied_' + cote; s.x = 1 if cote == 'G' else -1; s.cx = place[s.bn][0]; s.k = 24; I = np.linspace(0, 1, len(zz)); s.z, s.l, s.h, s.lo = [courbe(np.c_[I, q], s.k)[:, 1] for q in (zz, la * large, ha * haut, ba)]; s.l = np.maximum(s.l, .03); s.e = e; s.coque(0., c, poil=poil)
    def coque(s, plus, c, z0=-9., z1=9., poil=.8, dz=0., bas=None):
        g = (s.z >= z0) & (s.z <= z1); n = g.sum(); C = np.c_[np.full(s.k, s.cx), s.lo + s.h * .5, s.z][g]; V, F = tube(C, np.tile([1., 0, 0], (n, 1)), np.tile([0, 1., 0], (n, 1)), (s.l + plus)[g], (s.h * .5 + plus)[g], 24, s.e); V[:, 2] += dz; V[:, 1] = np.maximum(V[:, 1], 0); piece(V, F, c, s.bn, poil)
    def tour(s, c, y, ep, demi, n=40, poil=.5, m=6, e=3.4, plus=.83, z0=None, z1=None):       # une bande tout autour de la semelle
        C = []; a_ = np.linspace(0, 2 * np.pi, n, endpoint=False) if z0 is None else np.linspace(z0, z1, n)
        for a in a_: q = np.sin(a); zc = .14 - 1.14 * np.cos(a); zc = .56 - 1.50 * np.cos(a); C.append([s.cx + np.interp(zc, s.z, s.l) * plus * np.sign(q) * abs(q) ** .5, y, zc])
        C = A(C); T = norme(np.roll(C, -1, 0) - np.roll(C, 1, 0)) if z0 is None else norme(np.gradient(C, axis=0)); W = np.tile([0, 1., 0], (n, 1)); U = norme(np.cross(T, W)); V, F = tube(C, U, W, np.full(n, ep), np.full(n, demi), m, e, ferme=z0 is None); V[:, 1] = np.maximum(V[:, 1], 0.); piece(V, F, c, s.bn, poil)
    def surf(s, q, h):                                # q : de gauche à droite (-1 à 1, + : vers l'extérieur), d'arrière en avant
        u = np.clip(q[:, 0] * s.x, -.995, .995); zq = q[:, 1]; c_ = np.interp(zq, s.z, s.l); hh = np.interp(zq, s.z, s.h) * .5; yc = np.interp(zq, s.z, s.lo) + hh; w = np.maximum(1 - np.abs(u) ** s.e, 0) ** (1 / s.e); nx, ny = np.sign(u) * np.abs(u) ** (s.e - 1) / c_, w ** (s.e - 1) / hh; m = np.hypot(nx, ny); return np.c_[s.cx + u * c_ + nx / m * h, yc + hh * w + ny / m * h, zq]
    def ecusson(s, poly, c, ep=.04, **o): ecusson(poly, s.surf, c, ep, s.bn, **o)
    def fil(s, pts, e, c, **o): fil(pts, s.surf, e, c, s.bn, **o)
def lacets(p, c, zs=(.56, .80, 1.04, 1.26), e=.06, large=.46):
    for zq in zs: p.fil([(u, zq + .06 * (u / large)) for u in np.linspace(-large, large, 7)], e, c, n=9, plus=.7)

def chaine(nom, parent, pts, ra, c, os_n, aplat=1., n=26, m=14, dehors=(0, 0, 1), k0=.12, bouts=(1, 1), poil=1., tt_c=None):
    """une queue, une natte : un tube dans l'espace et une file d'os ; rend les centres et le nom du dernier os"""
    C = courbe(pts, n); a = np.maximum(profil(ra, n), .012); U, W = reperes(C, np.broadcast_to(norme(A(dehors, float)), C.shape)); V, F = tube(C, U, W, a, a * aplat, m, 2., 0., bouts); tt = np.r_[np.repeat(np.linspace(0, 1, n), m), [0] * bouts[0], [1] * bouts[1]]; g = np.linspace(k0, 1, os_n + 1); par = parent; noms = []
    for j, q in enumerate(g): os_(f'{nom}_{j}', par, [np.interp(q * (n - 1), np.arange(n), C[:, i]) for i in range(3)]); par = f'{nom}_{j}'; noms.append(par)
    def poids_t(tt):
        o = {parent: np.ones(len(tt))}; pr = parent
        for j in range(os_n): l = .5 * (1 - k0) / os_n; k = lisse((tt - (g[j] - l)) / (2 * l)); av = o[pr]; o[noms[j]] = av * k; o[pr] = av * (1 - k); pr = noms[j]
        return o
    return C, (U, W), noms, poids_t, (V, F, tt)
def coud_chaine(ch, c, poil=1.): C, _, noms, pt, (V, F, tt) = ch; piece(V, F, c(tt) if callable(c) else c, lambda _: pt(tt), poil)

def degrade(a, b, t0, t1): a, b = A(a, float), A(b, float); return lambda tt: a + (b - a) * lisse((tt - t0) / (t1 - t0))[:, None]
def nuque(xs, haut, bas, larg, c=None, z=-2.34, ep=.48, souple=2, bout=3):                     # les mèches de derrière, du sommet au cou
    for x in xs:
        q = lambda u, yy: (couture.HX + u * couture.K, couture.PY - yy * couture.K); l = A(larg, float) * couture.K / 100; b = bas(x) if callable(bas) else bas; h = haut
        meche([q(x * .9, h), q(x, h * .62), q(x * 1.12, h * .22 + b * .2), q(x * 1.22, b)], [*l, bout], ep, (x * .5, 0, -1), z=[z + .36 + abs(x) * .42, z + abs(x) * .42, z + abs(x) * .46, z + .1 + abs(x) * .46], souple=souple, c=c)

def oreille(nm, C):                                   # l'écusson suit le pli de l'oreille
    def w(V): a, b = place[nm + '_0'], place[nm + '_1']; d = b - a; k = np.clip(((V - a) @ d) / (d @ d), -1, 1); k = lisse((k + .45) / .9); return {'tete': 1 - k, nm + '_0': k}
    return w

def voile(ch, pts, ra, aplat, c, nom=None, dehors=(0, 0, -1), n=22, m=16, plie=.55):
    """une mèche posée sur une chaîne d'os : elle la suit selon la hauteur, et sa pointe a son propre ressort"""
    C0, _, noms, pt, _ = ch; C = courbe(pts, n); a = np.maximum(profil(ra, n), .012); U, W = reperes(C, np.broadcast_to(norme(A(dehors, float)), C.shape)); V, F = tube(C, U, W, a, np.maximum(a * aplat, .012), m, 2., .2); tt = np.r_[np.repeat(np.linspace(0, 1, n), m), 0, 1]; y0, y1 = C0[0, 1], C0[-1, 1]
    if nom:
        i = int(n * plie); g = np.clip((y0 - C[i, 1]) / (y0 - y1), 0, 1); par = noms[min(len(noms) - 1, int(g * len(noms)))]; os_(nom + '_0', par, C[i]); os_(nom + '_1', nom + '_0', C[-1])
    def w(V_):
        o = pt(np.clip((y0 - V_[:, 1]) / (y0 - y1), 0, 1))
        if nom: k = lisse((tt - plie + .2) / .5); o = {q: v * (1 - k) for q, v in o.items()}; o[nom + '_0'] = k
        return o
    piece(V, F, c, w)

def lun():
    N, B, G = SA('#1b1a1e'), SA('#e0dcdc'), SA('#cbc6c6'); regle(HX=635., PY=697., K=98., CHEV=N, CC=A([0, 2.42, -.05]), CR=A([2.62, 2.50, 2.34]))
    M = lambda s, l: [(635 + s * (635 - x), y) for x, y in l]
    # les oreilles d'abord : le crâne passe devant leur pied, et coupe le blanc en suivant sa courbe
    for s in (-1, 1):
        nm = 'm9' + '12'[s > 0]; C = meche(M(s, [(470, 452), (460, 382), (447, 308), (428, 236), (404, 166), (376, 98), (349, 40)]), [250, 300, 292, 250, 190, 122, 14], .46, AV, z=[-.30, -.26, -.23, -.20, -.20, -.20, -.22], n=26, m=22, souple=1, nom=nm, k0=.34)
        ecusson(T_(M(s, [(354, 78), (497, 224), (508, 188), (543, 256), (520, 300), (470, 345), (415, 365), (354, 236), (402, 246)])), dessus_tout, B, .07, oreille(nm, C), .14, poil=.3)
    V, F = sphere((0, TY + 2.36, 0), (2.60, 2.46, 2.14), 56, 42, visage); piece(V, F, N, 'tete', .6, 1.)
    V, F = sphere((0, TY + 2.45, -.42), (2.42, 2.36, 2.06), 40, 26); piece(V, F, N, 'tete')                       # l'arrière du crâne, bien rond
    # les joues : une grande mèche qui part du crâne et rebique, puis deux petites dessous
    for s in (-1, 1):
        for p, l, e, z, so in (([(524, 424), (452, 470), (385, 508), (312, 524), (240, 476)], [60, 190, 164, 100, 3], .56, [.55, .62, .60, .50, .36], 1), ([(440, 540), (388, 590), (344, 616), (299, 606)], [110, 92, 52, 3], .36, [.72, .52, .36, .2], 1), ([(452, 630), (394, 690), (338, 726), (277, 710)], [150, 126, 74, 3], .42, [-.40, -.50, -.60, -.66], 1)): meche(M(s, p), l, e, AV, z=z, souple=so, n=20, m=16)
    # la longue masse de derrière : une seule forme ronde, large sous les épaules, qui finit en croissants
    y = lambda py: TY + (697 - py) / 98
    ch = chaine('p1', 'tete', [(0, TY + 1.0, -1.75), (0, TY - .4, -1.95), (0, TY - 1.9, -2.0), (0, TY - 3.3, -1.9)], [.1] * 4, N, 4, k0=.18); P_ = courbe([(TY + 4.5, 1.1, .75, -.60), (TY + 3.9, 1.86, 1.05, -.98), (TY + 2.9, 2.36, 1.20, -1.28), (TY + 1.7, 2.46, 1.20, -1.32), (TY + .5, 2.50, 1.14, -1.36), (TY - .6, 3.00, 1.02, -1.42), (TY - 1.5, 3.30, .88, -1.48), (TY - 2.1, 3.02, .66, -1.52), (TY - 2.55, 2.2, .34, -1.55)], 34); yy, a, b, z = P_.T
    V, F = tube(np.c_[0 * yy, yy, z], np.tile([1., 0, 0], (34, 1)), np.tile([0, 0, 1.], (34, 1)), a, b, 48, 2.2); V[:, 2] += .62 * (V[:, 0] / 3.3) ** 2 * lisse((TY + .6 - V[:, 1]) / 1.5); C0, _, _, pt, _ = ch; piece(V, F, N, lambda V_: pt(np.clip((C0[0, 1] - V_[:, 1]) / (C0[0, 1] - C0[-1, 1]), 0, 1)))
    for s in (-1, 1):
        voile(ch, [(s * 2.1, TY + .3, -1.15), (s * 2.95, TY - .75, -1.05), (s * 3.42, TY - 1.75, -1.02), (s * 3.34, TY - 2.55, -1.05), (s * 2.78, TY - 3.35, -1.10)], [.55, .78, .80, .52, .012], .70, N, 'm8' + '12'[s > 0])
        voile(ch, [(s * 1.45, TY - .9, -1.45), (s * 1.62, TY - 1.9, -1.52), (s * 1.50, TY - 2.6, -1.60), (s * 1.20, TY - 3.2, -1.62)], [.7, .95, .62, .012], .42, N, 'm8' + '34'[s > 0])
    voile(ch, [(0, TY - .9, -1.45), (0, TY - 1.9, -1.52), (0, TY - 2.5, -1.60), (0, TY - 2.95, -1.62)], [.8, 1.0, .62, .012], .40, N, 'm85')
    # la grande tunique, les manches ouvertes, le short, et le reste tout noir
    buste(B); tranche([6.72, 6.2, 5.3, 4.4, 3.6, 2.95, 2.62], [.62, 1.30, 1.72, 1.86, 1.98, 2.10, 2.16], [.52, .98, 1.26, 1.36, 1.44, 1.52, 1.56], B, w_jupe, bord=lambda a: -.16 * np.abs(np.cos(a)) + .05)
    anneau([(0, 6.34, 1.02), (-.80, 6.46, .72), (-1.06, 6.58, 0), (-.72, 6.62, -.78), (0, 6.64, -.98), (.72, 6.62, -.78), (1.06, 6.58, 0), (.80, 6.46, .72), (0, 6.34, 1.02)], [.13] * 9, B)
    for c in 'GD':
        m = Membre(c, 'bras', [.34, .60, .74, .86, .96, 1.02], extra=.42); m.evase(B, .42, -.10, dedans=G); m.main(N, .66)
        j = Membre(c, 'jambe', [.60, .92, .94, .84, .78, .76, .76, .74], extra=.5); j.troncons([0, .40, 1], [B, N], fin=0); j.bague(.40, .07, .16, B, .04); j.bague(.33, .05, .06, G, .02)
        Pied(c, N, 1.0, 1.0)
    V, F = sphere((0, 3.20, -.02), (1.66, 1.16, 1.20), 28, 14); piece(V, F, B, 'bassin')
    for s, nm in ((1, 'q1'), (-1, 'q2')):                 # deux queues ; leurs pointes sont détachées
        ch = chaine(nm, 'bassin', [(s * .35, 3.05, -.95), (s * 1.7, 1.75, -1.65), (s * 3.5, .78, -1.45), (s * 5.05, 1.05, -1.1), (s * 5.72, 2.45, -.9)], [.26, .46, .58, .60, .56], N, 5, n=44, m=18, k0=.10, bouts=(1, 1)); C, (U, W), noms, pt, (V, F, tt) = ch; d = norme(C[-1] - C[-2]); i = 43 * 18; q = (V[i:i + 18] - C[-1]) @ U[-1]; V[i:i + 18] += d * (np.abs(q)[:, None] * .55 - .12); V[-1] -= d * .26; coud_chaine((C, 0, noms, pt, (V, F, tt)), N)
        e = C[-1]; V, F = tube(A([e + A([s * .02, .34, 0]), e + A([0, .52, .0]), e + A([-s * .08, .98, .02]), e + A([-s * .24, 1.46, .04])]), np.tile([1., 0, 0], (4, 1)), np.tile([0, 0, 1.], (4, 1)), A([.26, .48, .25, .03]), A([.18, .32, .18, .03]), 14); piece(V, F, N, noms[-1])

def bandeau(y0, y1, c, x0=-1.9, x1=1.9, plus=.03, ep=.10): ecusson([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], tete_(plus), c, ep, 'tete', .2, .6)
def double(pts, larg, ep, dec, c2, c=None, **o):      # une mèche et sa doublure claire, qui dépasse d'un côté
    p2 = [(x + dec[0], y + dec[1]) for x, y in pts]; l2 = list(larg); q = dict(o)
    if 'plus' in q: q['plus'] = [v - .05 for v in q['plus']]
    if q.get('z') is not None: q['z'] = [v - .05 for v in q['z']]
    meche(p2, l2, ep, c=c2, **q); meche(pts, larg, ep, c=c, **o)

def usayuko():
    C1, B, P_, K_, R_, R2 = SA('#6a1f45'), SA('#efe9ee'), SA('#b7a9ca'), SA('#6b7034'), SA('#8c1a2b'), SA('#74121f'); PT, CE, ME, OC, OR, VE, LI, GS = SA('#40304a'), SA('#4a3d58'), SA('#8b8791'), SA('#c88a2a'), SA('#c9531f'), SA('#5f7333'), SA('#241a30'), SA('#54495c')
    regle(HX=628., PY=597., K=90., CHEV=C1, CC=A([0, 2.60, -.05]), CR=A([2.80, 2.80, 2.42])); tete(P_); calotte()
    bandeau(2.86, 4.30, K_, plus=.06)
    M = lambda s, l: [(628 + s * (628 - x) * -1 if s > 0 else x, y) for x, y in l]
    for s in (-1, 1):
        q = lambda l: [(x, y) if s < 0 else (1256 - x, y) for x, y in l]
        # les gros tentacules : du sommet, vers l'extérieur, puis tout droit vers le bas, bout coupé franc
        for p, l, e, z, so in (([(600, 190), (480, 120), (350, 190), (270, 330), (246, 455)], [70, 118, 128, 112, 46], .62, [-.5, -.5, -.55, -.6, -.6], 2), ([(590, 170), (500, 96), (400, 130), (325, 250), (300, 400), (296, 560)], [70, 120, 130, 130, 112, 48], .60, [-.1, .05, .05, .05, .0, -.05], 2),
                               ([(360, 480), (300, 600), (276, 690), (262, 768)], [110, 104, 92, 40], .46, [-.6, -.8, -.85, -.9], 2), ([(400, 520), (352, 640), (330, 745)], [110, 104, 44], .44, [-.3, -.45, -.5], 2), ([(610, 180), (560, 82), (478, 58), (420, 120)], [80, 128, 120, 60], .60, [-.4, -.5, -.7, -.9], 1)): meche(q(p), l, e, (s * .25, .1, 1), z=z, souple=so, m=14)
    meche([(626, 215), (626, 120), (626, 16)], [90, 132, 88], .62, AV, z=[.1, .0, -.3], souple=1, m=14)
    nuque((-2.0, -1.2, -.4, .4, 1.2, 2.0), 4.6, lambda x: -2.9 + abs(x) * .2, [120, 150, 128], None, -2.35, .44, 2, 60)
    # devant : les deux rangées anguleuses, doublées de blanc du côté du visage
    double([(400, 190), (362, 300), (344, 440), (402, 560), (436, 606)], [70, 120, 112, 74, 4], .40, (16, -4), B, z=[1.1, 1.35, 1.45, 1.55, 1.6], souple=1, n=18)
    double([(560, 176), (478, 184), (428, 262), (440, 350), (502, 414)], [50, 104, 118, 84, 4], .40, (16, -10), B, plus=[.05, .24, .34, .36, .40], n=18)
    double([(856, 190), (896, 310), (906, 420), (846, 540), (766, 626)], [70, 120, 112, 78, 4], .40, (-16, -6), B, z=[1.1, 1.35, 1.45, 1.55, 1.6], souple=1, n=18)
    double([(640, 180), (718, 184), (792, 262), (816, 352), (762, 418)], [50, 110, 124, 86, 4], .40, (-16, -8), B, plus=[.05, .24, .34, .36, .40], n=18)
    meche([(640, 330), (610, 372), (572, 416)], [66, 62, 4], .22, plus=[.06, .12, .16], souple=0); meche([(668, 330), (652, 396), (606, 464)], [66, 66, 4], .22, plus=[.10, .18, .22])
    double([(800, 560), (746, 640), (700, 752), (724, 872)], [90, 84, 84, 4], .34, (12, 10), B, z=[1.3, 1.62, 1.72, 1.60], souple=2, n=18)
    # le corps : col roulé sans manches, à côtes
    buste(R_); couture.regle(); col(R_, (0., .26, .46), (.30, .27, .22), None)
    for k in range(15):
        a = -1.15 + k * 2.3 / 14; p = [(1.34 * np.sin(a), yy, 1.30 * np.cos(a) + d_ - .10) for yy, d_ in ((5.90, .0), (6.16, .03), (6.44, -.02))]; C = courbe(p, 6); U, W = reperes(C, np.tile([np.sin(a), 0, np.cos(a)], (6, 1))); V, F = tube(C, U, W, np.full(6, .018), np.full(6, .03), 6); piece(V, F, R2, 'torse', .2)
    for s in (-1, 1):
        ecusson([(s * 1.50, 5.05), (s * .72, 4.52), (s * 1.42, 3.98)], ventre, B, .05); ecusson([(s * 1.36, 4.78), (s * 1.02, 4.52), (s * 1.34, 4.28)], ventre, R_, .05, lambda V: w_torse(V)) if False else ecusson([(s * 1.38, 4.80), (s * 1.00, 4.52), (s * 1.34, 4.24)], lambda q, h: ventre(q, h + .05), R_, .035)
    fil([(-.55, 4.98), (-.1, 4.92), (.45, 4.99)], ventre, .018, R2)
    tranche([4.02, 3.90, 3.72, 3.58], [1.68, 1.72, 1.72, 1.66], [1.28, 1.32, 1.32, 1.26], CE, m=40, poil=.4); ecusson(rect(.0, 3.80, .40, .28), lambda q, h: ventre(q, h + .12), LI, .05); ecusson(rect(.0, 3.80, .35, .23), lambda q, h: ventre(q, h + .15), ME, .06); ecusson(rect(.0, 3.80, .22, .12), lambda q, h: ventre(q, h + .20), SA('#77737d'), .03)
    for x in (-1.1, -.75, .75, 1.1): ecusson(rect(x, 3.80, .055, .24), lambda q, h: ventre(q, h + .11), LI, .05)
    for c in 'GD':
        m = Membre(c, 'bras', [.34, .58, .64, .64, .62, .56], extra=.3); m.troncons([0, 1], [P_], .6); m.main(B, .60); m.bandes(SA('#a9a3ac'), BANDES)
        if c == 'G':
            m.bague(.90, .08, .30, R_, .02); m.bague(.90, .09, .20, K_, .03)
            for a in (-1.0, -.35, .3, .95, 1.6, 2.3): m.ecusson(rond(m.L[-1] * .90, a * .8, .085, 12), B, .11, pas=.06); m.ecusson(rond(m.L[-1] * .90, a * .8, .035, 8), GS, .13, pas=.04)
            m.ecusson(etoile(m.L[-1] * .42, .12, .36, .5, 6), SA('#3d2c4f'), .03, pas=.10); m.fil([(m.L[-1] * .68, -.18), (m.L[-1] * .62, .28)], .022, SA('#3d2c4f'))
        else:
            for a, b in (((.38, -.1), (.30, .30)), ((.44, .02), (.36, .22)), ((.66, -.22), (.60, .12)), ((.62, -.12), (.70, .02))): m.fil([(m.L[-1] * a[0], a[1]), (m.L[-1] * b[0], b[1])], .022, SA('#3d2c4f'))
        m.bague(1., .05, .05, SA('#cfc8d2'), -.01)
        j = Membre(c, 'jambe', [.60, .94, 1.04, 1.04, 1.02, 1.02, 1.04, 1.02], extra=.5); tt = np.linspace(0, 1, j.n); j.r *= 1 + .045 * np.sin(np.clip(tt - .46, 0, 1) * 2 * np.pi * 5) * lisse((tt - .44) / .16); j.troncons([0, .93], [PT], fin=0)
        if c == 'D': j.ecusson(rect(j.L[-1] * .30, .30, .30, .42), LI, .05); j.ecusson(rect(j.L[-1] * .32, .30, .26, .37), CE, .07); j.ecusson(rect(j.L[-1] * .20, .30, .11, .42), SA('#564768'), .11)
        else:
            j.ecusson(rect(j.L[-1] * .20, .10, .17, .24), ME, .09)
            for q, cc, h in (([(.30, -.12), (.30, .12), (.95, -.02), (.85, -.24)], OR, .05), ([(.30, .05), (.30, .30), (1.15, .42), (1.02, .16)], OR, .08), ([(.05, .46), (.10, .76), (.72, .96), (.66, 1.45), (.98, 1.10), (.92, .70)], OC, .10)): j.ecusson([(j.L[-1] * .20 + a, b) for a, b in q], cc, h, pas=.12)
        p = Pied(c, R_, 1.04, 1.0); p.coque(.03, B, .95, dz=.02); p.ecusson([(-.50, .35), (.50, .35), (.42, 1.30), (-.42, 1.30)], B, .03); lacets(p, B, (.50, .74, .98, 1.2), .065)
        for sg in (-1, 1):
            p.ecusson([(sg * .97, .95), (sg * .62, 1.05), (sg * .50, 1.42), (sg * .0, 1.52), (sg * .0, 1.72), (sg * .60, 1.72), (sg * .97, 1.62)], VE, .07); p.ecusson([(sg * .97, -.80), (sg * .97, -.25), (sg * .78, -.45), (sg * .74, -.84)], VE, .05)
            for zq in (.56, .80, 1.04): c_ = p.surf(A([[sg * .55, zq]]), A([.03]))[0]; nn = norme(p.surf(A([[sg * .55, zq]]), A([1.]))[0] - p.surf(A([[sg * .55, zq]]), A([0.]))[0]); u_ = norme(np.cross(nn, [0, 0, 1.])); v_ = np.cross(nn, u_); a_ = np.arange(12) / 12 * 2 * np.pi; C = c_ + .085 * (np.cos(a_)[:, None] * u_ + np.sin(a_)[:, None] * v_); V, F = tube(C, norme(C - c_), np.tile(nn, (12, 1)), np.full(12, .034), np.full(12, .034), 5, ferme=True); piece(V, F, SA('#e0a63c'), p.bn, .1)
        p.tour(B, .33, .10, .24); p.tour(GS, .07, .12, .09); p.tour(R_, .28, .125, .10, 18, z0=.5, z1=1.9); p.tour(R_, .28, .125, .10, 18, z0=-1.9, z1=-.5)
    V, F = sphere((0, 3.20, -.02), (1.66, 1.14, 1.20), 28, 14); piece(V, F, PT, 'bassin')

def ashura():
    N, B, V1, V2, V3, MA, GC, GF = SA('#1d1b20'), SA('#e9e6e9'), SA('#6639b4'), SA('#45147e'), SA('#a99be4'), SA('#6c5f83'), SA('#c9cbce'), SA('#8b8b8d')
    regle(HX=615., PY=612., K=95., CHEV=N, CC=A([0, 2.50, -.05]), CR=A([2.72, 2.62, 2.40])); tete(N); calotte(); g = degrade(N, (226, 222, 228), .30, .84)
    for p, l, e, z, c, so in (([(400, 200), (436, 116), (492, 58), (548, 14)], [150, 170, 104, 3], .56, [.2, .1, .0, -.1], g, 1), ([(520, 150), (600, 70), (705, 32)], [150, 130, 3], .50, [-.2, -.3, -.4], None, 1), ([(540, 170), (660, 88), (780, 52), (892, 62)], [130, 170, 118, 3], .60, [.15, .05, -.05, -.10], g, 1), ([(690, 210), (810, 176), (930, 178), (1029, 218)], [180, 206, 140, 3], .66, [.0, -.1, -.15, -.2], g, 2),
                              ([(850, 300), (930, 290), (993, 258)], [90, 66, 3], .36, [-.4, -.5, -.6], None, 1), ([(800, 430), (890, 410), (960, 362), (1006, 300)], [210, 214, 130, 3], .66, [-.2, -.25, -.3, -.3], g, 2), ([(780, 570), (850, 556), (892, 520), (918, 480)], [90, 92, 58, 3], .36, [-.1, -.2, -.25, -.3], g, 1), ([(420, 250), (336, 240), (316, 180), (355, 118)], [150, 124, 84, 3], .50, [-.3, -.4, -.45, -.5], None, 1),
                              ([(480, 240), (408, 258), (356, 290), (323, 338)], [110, 122, 88, 3], .44, [.9, .75, .65, .6], g, 1), ([(400, 380), (316, 380), (274, 336), (255, 284)], [150, 116, 70, 3], .46, [-.2, -.3, -.35, -.4], None, 1), ([(450, 310), (380, 348), (328, 386), (288, 413)], [130, 118, 76, 3], .42, [1.1, 1.0, .9, .85], g, 1), ([(420, 400), (345, 430), (290, 443)], [70, 50, 3], .30, [.1, .0, -.1], None, 1), ([(410, 420), (366, 480), (347, 527)], [96, 66, 3], .36, [.5, .4, .35], None, 1)): meche(p, l, e, AV, z=z, c=c, souple=so, m=14)
    for p, l, c, pl in (([(560, 150), (470, 190), (440, 270), (500, 350)], [90, 150, 116, 3], None, [.0, .12, .18, .24]), ([(660, 170), (790, 230), (852, 340), (864, 462)], [110, 186, 130, 3], None, [.0, .10, .14, .18]), ([(560, 230), (500, 330), (430, 410), (358, 482)], [80, 110, 72, 3], g, [.05, .22, .34, .50]), ([(520, 270), (590, 350), (612, 430), (594, 506)], [70, 126, 92, 3], g, [.10, .22, .28, .32]), ([(540, 170), (540, 270), (660, 338), (850, 265)], [110, 196, 140, 3], g, [.10, .36, .48, .56])): meche(p, l, .34, plus=pl, c=c, n=18, m=14)
    nuque((-1.7, -.9, 0., .9, 1.7), 4.3, lambda x: -.35 + abs(x) * .2, [150, 210, 160]); nuque((-1.3, 0., 1.3), 4.7, lambda x: 1.0, [150, 190, 130], None, -2.6, .44, 1)
    for x, yy in ((-1.5, 250), (0., 180), (1.5, 250)): px = HX + x * 95; meche([(px * .8 + HX * .2, yy + 70), (px + x * 22, yy), (px + x * 50, yy - 90)], [200, 150, 3], .46, (x * .4, .5, -1), z=[-1.1, -1.8, -2.4], souple=1)
    # le casque autour du cou
    a = np.linspace(-.35, np.pi + .35, 22); C = np.c_[1.62 * np.cos(a), 6.30 + .05 * np.sin(a), -1.36 * np.sin(a) + .30]; D = norme(np.c_[C[:, 0], 0 * a, C[:, 2] - .3]); U, W = reperes(C, D); V, F = tube(C, U, W, np.full(22, .20), np.full(22, .13), 10, 3.); piece(V, F, GC, 'torse', .5)
    for s in (-1, 1):
        ax = norme(A([s * .62, .12, .78])); o = A([s * 1.30, 5.98, 1.16]); u = norme(np.cross(ax, [0, 1., 0])); v = np.cross(ax, u); k = A([-.40, -.30, -.05, .16]); V, F = tube(o + ax * k[:, None], np.tile(u, (4, 1)), np.tile(v, (4, 1)), A([.34, .60, .68, .62]), A([.36, .66, .76, .70]), 22); piece(V, F, N, 'torse', .7); k = A([.12, .17, .36, .44]); V, F = tube(o + ax * k[:, None], np.tile(u, (4, 1)), np.tile(v, (4, 1)), A([.60, .68, .66, .54]), A([.68, .76, .74, .62]), 22); piece(V, F, GC, 'torse', .5)
        b_ = np.arange(26) / 26 * 2 * np.pi; C = o + ax * .445 + (np.cos(b_)[:, None] * u * .40 + np.sin(b_)[:, None] * v * .47); V, F = tube(C, norme(C - o - ax * .445), np.tile(ax, (26, 1)), np.full(26, .022), np.full(26, .03), 5, ferme=True); piece(V, F, GF, 'torse', .1)
    # le sweat violet, et la veste ouverte par-dessus
    buste(V1); tranche([4.0, 3.80, 3.60], [1.68, 1.72, 1.64], [1.28, 1.31, 1.25], V1, m=40)
    for s in (-1, 1): ecusson([(s * .78, 5.98), (s * .62, 5.3), (s * .70, 4.5), (s * .84, 3.56), (s * 1.3, 3.50), (s * 1.64, 3.56), (s * 1.66, 4.4), (s * 1.57, 5.2), (s * 1.34, 5.85), (s * 1.0, 6.14)], ventre, N, .11, poil=.8, pas=.18); fil([(s * .76, 6.0), (s * .62, 5.3), (s * .70, 4.5), (s * .84, 3.58)], lambda q, h: ventre(q, h + .09), .042, B); fil([(s * 1.02, 4.62), (s * 1.10, 4.36), (s * 1.40, 4.24)], lambda q, h: ventre(q, h + .11), .034, B)
    dos = lambda V: w_torse(V); th = np.linspace(.02, np.pi - .02, 26); ys = np.linspace(3.5, 6.2, 16); aa, bb = demi(ys); V = []; F = []
    for i_, yy in enumerate(ys):
        for q in th: V.append([(aa[i_] + .09) * np.sign(np.cos(q)) * np.abs(np.cos(q)) ** (2 / ETO), yy, -(bb[i_] + .09) * np.abs(np.sin(q)) ** (2 / ETO) + .12])
    for i_ in range(15):
        for k in range(25): g0 = i_ * 26 + k; F += [(g0, g0 + 1, g0 + 27), (g0, g0 + 27, g0 + 26)]
    piece(V, A(F), N, dos, .8)
    for r0, c, h in ((.66, V2, .0), (.53, B, .03), (.37, V3, .055), (.20, SA('#141216'), .08)): ecusson(hexa(0, 4.86, r0, 1.16), (lambda h_: lambda q, h: ventre(q, h + h_))(h), c, .045, pas=.12)
    anneau([(-.12, 5.82, 1.20), (-.66, 6.12, 1.10), (-1.28, 6.36, .70), (-1.56, 6.38, .0), (-1.18, 6.34, -.95), (0, 6.20, -1.40), (1.18, 6.34, -.95), (1.56, 6.38, .0), (1.28, 6.36, .70), (.66, 6.12, 1.10), (.12, 5.82, 1.20)], [.10, .20, .28, .36, .50, .58, .50, .36, .28, .20, .10], V1); V, F = sphere((0, 5.80, -1.32), (1.06, .70, .48), 20, 12); piece(V, F, V1, 'torse')
    for c in 'GD':
        m = Membre(c, 'bras', [.34, .60, .72, .74, .76, .76, .62], extra=.34); m.troncons([0, .90, 1], [N, V1])
        for a in (.72, 1.0, 1.28): m.ecusson(rect(m.L[-1] * .48, a, m.L[-1] * .38, .055), B, .035, pas=.2)
        m.bague(.97, .10, .17, V1, -.06); m.main(B, .60); m.bandes(SA('#a6a3a8'), BANDES)
        j = Membre(c, 'jambe', [.60, .94, 1.02, 1.0, .97, .95, .94, .92], extra=.5); tt = np.linspace(0, 1, j.n); j.r *= 1 + .04 * np.sin(np.clip(tt - .46, 0, 1) * 2 * np.pi * 5) * lisse((tt - .44) / .16); j.troncons([0, .93], [N], fin=0)
        for a in (.80, 1.08, 1.36): j.ecusson(rect(j.L[-1] * .47, a, j.L[-1] * .42, .060), B, .035, pas=.2)
        p = Pied(c, N, 1.04, 1.0); p.coque(.035, B, .98, dz=.02); p.ecusson([(-.50, .35), (.50, .35), (.42, 1.2), (-.42, 1.2)], N, .03); lacets(p, B, (.44, .70, .96), .085, .50); p.tour(V1, .62, .06, .10); p.tour(B, .33, .11, .27); p.tour(GF, .06, .12, .07); p.tour(GF, .26, .135, .17, 12, z0=np.pi - .55, z1=np.pi + .55)
    V, F = sphere((0, 3.20, -.02), (1.64, 1.14, 1.19), 28, 14); piece(V, F, N, 'bassin')
    for s in (-1, 1): C = courbe([(s * .26, 3.62, 1.30), (s * .30, 3.25, 1.36), (s * .25, 2.86, 1.36), (s * .24, 2.66, 1.34)], 12); U, W = reperes(C, np.tile([0, 0, 1.], (12, 1))); V, F = tube(C, U, W, np.r_[np.full(8, .050), [.055, .105, .10, .06]], np.r_[np.full(8, .050), [.055, .105, .10, .06]], 8); piece(V, F, B, 'bassin', .3)


# ── de quoi coudre les quatre dernières
def plan(hx, py, kx, ky, y0=6.28): return lambda *l: [((x - hx) * kx, y0 - (y - py) * ky) for x, y in l]            # des points de l'image vers le devant du buste
def W3(pts, z): return [((x - couture.HX) / couture.K, TY + (couture.PY - y) / couture.K, zz) for (x, y), zz in zip(pts, z if np.ndim(z) else [z] * len(pts))]
def plume(ch, pts, larg, z, aplat, c, nom=None, n=18, m=12, plie=.5, dehors=(0, 0, 1)):                              # une mèche accrochée à une chaîne d'os, là où elle en part
    C0, _, noms, pt, _ = ch; C = courbe(W3(pts, z), n); a = np.maximum(profil(larg, n) / (2 * couture.K) * np.interp(np.linspace(0, 1, n), [0, .12, .34], [.12, .60, 1]), .012); U, W = reperes(C, np.broadcast_to(norme(A(dehors, float)), C.shape)); V, F = tube(C, U, W, a, np.maximum(a * aplat, .012), m, 2., .2); tt = np.r_[np.repeat(np.linspace(0, 1, n), m), 0, 1]; pres = lambda P: np.linalg.norm(P[:, None] - C0[None], axis=2).argmin(1) / (len(C0) - 1)
    if nom: i = int(n * plie); par = max(((v[0], q) for q, v in pt(pres(C[i:i + 1])).items()))[1]; os_(nom + '_0', par, C[i]); os_(nom + '_1', nom + '_0', C[-1])
    def w(V_):
        o = pt(pres(V_))
        if nom: k = lisse((tt - plie + .2) / .5); o = {q: v * (1 - k) for q, v in o.items()}; o[nom + '_0'] = k
        return o
    piece(V, F, c(tt) if callable(c) else c, w)
def masse(ch, prof, c, n=34, m=44, creux=.62, e=2.2):                                                                 # une grande masse de cheveux : (hauteur, centre, demi-largeur, demi-épaisseur, profondeur)
    P_ = courbe(prof, n); yy, cx, a, b, z = P_.T; C0, _, _, pt, _ = ch; V, F = tube(np.c_[cx, yy, z], np.tile([1., 0, 0], (n, 1)), np.tile([0, 0, 1.], (n, 1)), a, b, m, e); V[:, 2] += creux * (V[:, 0] / 3.3) ** 2 * lisse((TY + .6 - V[:, 1]) / 1.5)
    piece(V, F, c, lambda V_: pt(np.linalg.norm(V_[:, None] * [0, 1, 0] - C0[None] * [0, 1, 0], axis=2).argmin(1) / (len(C0) - 1)))
def sur_corps(q, h):
    z = devant_de(q[:, 0], q[:, 1] - TY); bon = z > -50; z = np.where(bon, z, z[bon].max() if bon.any() else 0.); return np.c_[q, z + h]
def subdivise(l, pas=.12): l = A(l, float); return np.vstack([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / pas) + 1))[:-1] for a, b in zip(l[:-1], l[1:])] + [l[-1:]])
def coeur(cx, cy, r): a = np.arange(26) / 26 * 2 * np.pi; return np.c_[cx + r * 16 * np.sin(a) ** 3 / 17, cy + r * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)) / 17]
def bandes_buste(ys, a, b, coupes, cs, bord=None, m=40, poids=w_jupe):                                                # un pull rayé : le même volume, coupé à ces hauteurs
    P_ = courbe(np.c_[ys, a, b], 40); f = lambda y: [np.interp(-y, -P_[:, 0], P_[:, j]) for j in (1, 2)]
    for i, (y0, y1, c) in enumerate(zip(coupes[:-1], coupes[1:], cs)):
        fin = i == len(cs) - 1; n = max(2, int((y0 - y1) / .17) + 2); y = np.linspace(y0, y1, n); aa, bb = f(y); V, F = tube(np.c_[0 * y, y, 0 * y], np.tile([1., 0, 0], (n, 1)), np.tile([0, 0, 1.], (n, 1)), aa, bb, m, ETO, 0., (int(i == 0), 0))
        g = np.clip((coupes[-2] + .25 - V[:, 1]) / (coupes[-2] + .25 - coupes[-1]), 0, 1) ** 1.3; V[:, 1] += (bord(np.arctan2(V[:, 2], V[:, 0])) * g if bord else 0); piece(V, F, c, poids, .9)
def chemise(B, N, M, ep=.035):                                                                                          # le col blanc et ses deux pointes
    ecusson(M((553, 590), (777, 590), (665, 742)), ventre, B, ep, pas=.14)
    for l in ([(553, 588), (640, 598), (634, 628), (600, 668)], [(777, 588), (690, 598), (696, 628), (730, 668)]): ecusson(M(*l), lambda q, h: ventre(q, h + .07), B, .06, lisere=None)

def miles():
    B, N, NV, G, GR, RO, R_, MT = SA('#eae6e9'), SA('#1b1a1e'), SA('#1e1d21'), SA('#3a383d'), SA('#6b6870'), SA('#e99a9c'), SA('#c9272b'), SA('#8b898e')
    regle(HX=650., PY=600., K=88., CHEV=B, CC=A([0, 2.56, -.05]), CR=A([2.74, 2.66, 2.42])); tete(B); calotte()
    # les oreilles, deux cônes noirs
    for nm, p in (('m91', [(520, 320), (482, 250), (440, 170), (398, 92), (360, 22)]), ('m92', [(806, 320), (836, 250), (872, 170), (906, 92), (938, 22)])): meche(p, [216, 212, 158, 86, 14], .78, AV, z=[.05, .10, .08, .04, .0], c=N, souple=1, nom=nm, k0=.34, m=18, n=20)
    # la grande queue de cheval : elle part du sommet, passe derrière et retombe jusqu'au sol
    ch = chaine('p1', 'tete', W3([(700, 180), (610, 92), (450, 76), (310, 180), (238, 350), (220, 540), (226, 740), (226, 920), (176, 1050), (52, 1078)], [-1.3, -1.55, -1.75, -1.9, -1.95, -1.95, -1.9, -1.75, -1.55, -1.35]), [.55, .80, 1.06, 1.42, 1.78, 1.98, 1.95, 1.62, .92, .02], B, 7, .52, 46, 22, k0=.16, bouts=(1, 1)); coud_chaine(ch, B)
    for i, (p, l, z) in enumerate((([(330, 110), (250, 130), (183, 194)], [120, 90, 3], -1.6), ([(260, 200), (180, 270), (114, 315)], [150, 110, 3], -1.7), ([(190, 330), (110, 470), (74, 614)], [190, 130, 3], -1.7), ([(150, 540), (86, 680), (34, 794)], [180, 120, 3], -1.65), ([(150, 740), (112, 860), (108, 966)], [150, 100, 3], -1.5), ([(180, 860), (130, 980), (82, 1053)], [150, 100, 3], -1.4))): plume(ch, p, l, z, .5, B, f'm8{i}')
    for p, l in (([(640, 120), (560, 78), (466, 24)], [110, 80, 3]), ([(690, 130), (670, 60), (601, 12)], [110, 84, 3]), ([(680, 160), (712, 124), (712, 76)], [90, 56, 3])): plume(ch, p, l, -1.2, .6, B)
    # la chevelure : la mèche de gauche, celle du sommet, la grande qui cache l'œil de droite (et porte la cible), et les longues devant les épaules
    nuque((-1.8, -1.0, -.2, .6, 1.4), 4.4, lambda x: -.3 + abs(x) * .2, [150, 200, 150])
    for p, l, z, so in (([(430, 380), (366, 430), (322, 468), (280, 472)], [110, 90, 56, 3], [.6, .4, .3, .2], 1), ([(410, 430), (376, 500), (372, 544), (378, 580)], [110, 84, 48, 3], [.6, .5, .45, .4], 1), ([(880, 250), (938, 320), (974, 368), (1018, 398)], [130, 116, 66, 3], [.3, .2, .1, .0], 1), ([(880, 300), (936, 400), (944, 480), (938, 558)], [130, 120, 74, 3], [.7, .6, .5, .5], 1),
                        ([(450, 560), (404, 620), (384, 656)], [80, 56, 3], [.7, .7, .7], 1), ([(870, 520), (894, 596), (897, 660)], [90, 60, 3], [.9, .95, .95], 1), ([(460, 440), (486, 560), (510, 700), (530, 830), (542, 938)], [100, 124, 126, 84, 3], [1.1, 1.35, 1.60, 1.66, 1.62], 2), ([(480, 560), (520, 640), (579, 694)], [90, 70, 3], [1.42, 1.72, 1.80], 1), ([(484, 600), (456, 690), (426, 756)], [100, 80, 3], [1.40, 1.55, 1.52], 1), ([(486, 680), (490, 780), (494, 862)], [80, 64, 3], [1.5, 1.6, 1.6], 1),
                        ([(850, 440), (826, 560), (802, 700), (780, 840), (768, 946)], [110, 130, 130, 88, 3], [1.1, 1.35, 1.60, 1.66, 1.62], 2), ([(840, 560), (874, 660), (926, 727)], [100, 76, 3], [1.40, 1.62, 1.66], 1), ([(806, 610), (762, 710), (720, 792)], [100, 78, 3], [1.5, 1.72, 1.74], 1), ([(808, 660), (812, 770), (806, 850)], [80, 62, 3], [1.5, 1.62, 1.62], 1)): meche(p, l, .40, AV, z=z, souple=so, m=12, n=16)
    meche([(446, 380), (448, 450), (478, 520), (530, 560)], [60, 104, 74, 3], .30, plus=[.02, .10, .18, .22], souple=1, n=16)
    meche([(660, 200), (560, 262), (454, 330), (380, 366), (304, 371)], [70, 142, 116, 56, 3], .42, plus=[.06, .18, .24, .30, .30], souple=1, n=18, m=14)
    meche([(700, 200), (772, 290), (822, 400), (842, 480), (900, 524)], [110, 250, 236, 140, 3], .40, plus=[.02, .14, .18, .22, .26], souple=1, n=20, m=16, vis=1.)
    meche([(650, 240), (664, 340), (712, 440), (790, 560)], [56, 104, 104, 3], .32, plus=[.10, .26, .32, .30], souple=1, n=18, m=12, vis=1.)
    meche([(600, 280), (612, 214), (680, 160), (776, 116)], [50, 104, 84, 3], .40, plus=[.20, .30, .30, .36], souple=1, n=16)
    # la veste, la chemise, la cravate rose
    M = plan(665, 592, .0091, .0093); buste(NV); chemise(B, N, M); up = lambda d: lambda q, h: ventre(q, h + d)
    for s in (-1, 1): X = lambda *l: [(665 + s * (x - 665), y) for x, y in l]; ecusson(M(*X((790, 585), (772, 590), (668, 728), (665, 772), (760, 720), (806, 660))), up(.03), NV, .08, pas=.14)
    for l, c, h in (([(634, 612), (697, 612), (692, 662), (640, 662)], N, .09), ([(641, 655), (690, 655), (703, 706), (665, 744), (627, 706)], N, .07), ([(640, 618), (691, 618), (687, 656), (645, 656)], RO, .12), ([(645, 662), (686, 662), (696, 703), (665, 735), (634, 703)], RO, .10)): ecusson(M(*l), up(h), c, .04, pas=.12)
    for a, b in (((646, 642), (688, 620)), ((640, 690), (686, 664)), ((640, 714), (696, 690))): fil(M(a, b), up(.15), .030, B, droit=True)
    for yy in (778, 815, 853): ecusson([((x - 665) * .0091, y) for x, y in zip(*[665 + rond(0, 0, 8.6, 12)[:, 0], 6.28 - (yy - 592) * .0093 + rond(0, 0, .078, 12)[:, 1]])], up(.0), B, .07, pas=.08)
    tranche([3.92, 3.80, 3.62, 3.50], [1.70, 1.74, 1.74, 1.68], [1.30, 1.34, 1.34, 1.28], B, m=40, poil=.4)
    for c in 'GD':
        m = Membre(c, 'bras', [.34, .60, .74, .78, .80, .78], extra=.24); m.troncons([0, 1], [NV]); m.bague(.90, .15, .27, N, .08)
        if c == 'D': m.main(B, .62); m.bandes(GR, [(1, 0, .0, .0), (1, 0, .0, -.26), (1, 0, .0, .26)], .018)
        else:                                          # la pince : une paume de métal et quatre doigts griffus
            m.main(MT, .44); la = norme(np.cross(m.d, [0, 0, 1.])); av = norme(np.cross(la, m.d)); av = av if av[2] > 0 else -av
            for a, k in ((-.44, .86), (-.16, 1.), (.14, 1.), (.42, .88)): C = courbe([m.cm + la * a * .7 + m.d * .12 + av * .10, m.cm + la * a * 1.15 + m.d * .42 * k + av * .24, m.cm + la * a * 1.35 + m.d * .72 * k + av * .18], 9); U, W = reperes(C, np.tile(av, (9, 1))); V, F = tube(C, U, W, *[np.interp(np.linspace(0, 1, 9), [0, .45, .52, 1], [.15, .16, .13, .14])] * 2, 10); piece(V, F, MT, m.N[2], .3); C = courbe([C[-1] - m.d * .05, C[-1] + m.d * .22 * k + av * .02, C[-1] + m.d * .52 * k - av * .10], 9); U, W = reperes(C, np.tile(av, (9, 1))); V, F = tube(C, U, W, *[np.maximum(profil([.16, .15, .015], 9), .012)] * 2, 10); piece(V, F, N, m.N[2], .4)
            l = m.L[-1]; ecusson([(l * .99, .25), (l * .76, .62), (l * .99, .98)], lambda q, h: m.surf(q, h + .26), B, .07, m.pw); m.ecusson([(l * .30, .46), (l * .30, .90), (l * .72, .98), (l * .72, .54)], B, .08, pas=.12)
            for q in range(5): m.fil([(l * (.37 + .075 * q), .50 + .012 * q), (l * (.37 + .075 * q), .72 + .012 * q)], .018, GR, plus=5.5)
        j = Membre(c, 'jambe', [.60, .94, 1.04, 1.06, 1.05, 1.06, 1.06, 1.00], extra=.5); j.troncons([0, .93], [G], fin=0); l = j.L[-1]; j.ecusson([(l * .04, .34), (l * .04, .56), (l * .82, .40), (l * .82, .18)], B, .035, pas=.16); j.bague(.90, .13, .24, N, .02)
        p = Pied(c, N, 1.02, 1.0); p.ecusson([(-.24, .30), (.20, .30), (.18, 1.22), (.0, 1.55), (-.42, 1.78), (-.62, 2.04), (-.86, 1.86), (-.58, 1.48), (-.24, 1.20)], B, .05)
        for z in (.50, .74, .98): p.fil([(-.24, z), (.19, z)], .020, N, plus=3.2)
        p.tour(B, .17, .12, .18)
    V, F = sphere((0, 3.20, -.02), (1.66, 1.16, 1.20), 28, 14); piece(V, F, G, 'bassin')
    # la queue du diable, et sa flèche
    ch = chaine('q1', 'bassin', [(-.35, 3.05, -.95), (-1.7, 1.9, -1.0), (-3.3, 1.55, -.7), (-4.6, 2.5, -.4), (-4.9, 3.9, -.2), (-4.1, 5.0, -.1)], [.20, .17, .16, .16, .15, .15], N, 5, n=40, m=12, k0=.10); coud_chaine(ch, N); C = ch[0]; d = norme(A([.72, .69, .05])); e = C[-1] - d * .10; la = norme(np.cross([0, 0, 1.], d)); k = np.linspace(0, 1, 10); V, F = tube(e + d * (k[:, None] * 1.32), np.tile(la, (10, 1)), np.tile(norme(np.cross(d, la)), (10, 1)), np.maximum(.80 * (1 - k) ** .9, .02), np.maximum(.26 * (1 - k) ** .6, .02), 18, 2.); V[:18] -= d * (np.abs((V[:18] - e) @ la)[:, None] * .55); piece(V, F, N, ch[2][-1])

def tirlot():
    H, P_, V1, V2, L, SH, S1, S2, PI = SA('#3b2a58'), SA('#f0e4dc'), SA('#5d4590'), SA('#6a509c'), SA('#2c1840'), SA('#8365ad'), SA('#85499a'), SA('#3a2240'), SA('#3c2540')
    regle(HX=630., PY=605., K=88., CHEV=H, CC=A([0, 2.46, -.05]), CR=A([2.72, 2.42, 2.40])); tete(P_); calotte()
    # la masse jusqu'au sol, avec toutes ses pointes
    ch = chaine('p1', 'tete', [(0, TY + 1.2, -1.9), (0, TY - .8, -2.0), (0, TY - 2.8, -2.05), (0, TY - 4.6, -2.0), (0, TY - 5.7, -1.95)], [.1] * 5, H, 5, k0=.16)
    masse(ch, [(TY + 4.2, 0, 1.2, .8, -.65), (TY + 3.65, 0, 1.95, 1.05, -1.0), (TY + 2.6, 0, 2.55, 1.15, -1.25), (TY + 1.2, 0, 2.75, 1.10, -1.35), (TY - .2, 0, 3.0, 1.0, -1.45), (TY - 1.6, .05, 3.35, .95, -1.55), (TY - 3.0, .1, 3.65, .92, -1.6), (TY - 4.4, .15, 3.75, .85, -1.6), (TY - 5.3, .15, 3.5, .62, -1.6), (TY - 5.9, .15, 2.7, .25, -1.6)], H, 38)
    for i, (p, l, z) in enumerate((([(430, 570), (330, 622), (232, 606), (165, 537)], [150, 190, 120, 3], -.95), ([(330, 660), (220, 760), (152, 870), (120, 992)], [210, 180, 110, 3], -1.1), ([(290, 880), (250, 1030), (170, 1092), (84, 1073)], [220, 180, 90, 3], -1.2), ([(880, 590), (972, 548), (1020, 484), (1044, 419)], [150, 130, 64, 3], -.9), ([(880, 610), (960, 676), (1017, 738)], [150, 116, 3], -.95), ([(890, 760), (1010, 822), (1080, 784), (1118, 714)], [210, 176, 92, 3], -1.1), ([(950, 860), (1030, 966), (1070, 1028), (1114, 1076)], [190, 140, 80, 3], -1.2), ([(930, 1000), (1010, 1086), (1080, 1112), (1149, 1099)], [200, 120, 64, 3], -1.15))): plume(ch, p, l, z, .55, H, f'm8{i}')
    for i, (p, l) in enumerate((([(420, 860), (380, 1010), (330, 1122)], [190, 170, 3]), ([(840, 860), (880, 1010), (900, 1122)], [190, 170, 3]), ([(480, 900), (470, 1030), (440, 1128)], [180, 150, 3]), ([(780, 900), (790, 1030), (790, 1128)], [180, 150, 3]))): plume(ch, p, l, [-1.0, -.95, -.95], .4, H)
    for i, (x, y) in enumerate(((430, 1118), (560, 1130), (700, 1130), (820, 1118))): plume(ch, [(x * .9 + 63, 860), (x, 1000), (x * 1.04 - 25, y)], [170, 150, 3], [-2.1, -2.3, -2.2], .45, H)
    # les mèches de la tête
    for p, l, e, z, so in (([(690, 214), (570, 196), (450, 234), (330, 286), (246, 270), (184, 216)], [70, 120, 138, 120, 76, 3], .60, [.1, .25, .25, .15, .05, .0], 2), ([(420, 330), (310, 380), (236, 450), (180, 498)], [150, 136, 84, 3], .50, [-.1, -.3, -.4, -.45], 1), ([(790, 240), (884, 370), (924, 460), (927, 525)], [180, 170, 84, 3], .5, [.3, .3, .3, .3], 1)): meche(p, l, e, AV, z=z, souple=so, n=18, m=14)
    meche([(640, 236), (520, 296), (404, 394), (368, 500), (430, 634)], [120, 236, 222, 160, 3], .44, plus=[.0, .14, .20, .26, .34], souple=1, n=22, m=18, vis=1.)
    meche([(740, 210), (822, 330), (842, 460), (866, 570), (943, 636)], [150, 262, 240, 150, 3], .46, plus=[.0, .12, .20, .30, .40], souple=1, n=22, m=18)
    meche([(700, 220), (718, 340), (692, 450), (612, 527)], [150, 200, 140, 3], .40, plus=[.06, .22, .28, .26], souple=1, n=18, m=14); meche([(660, 216), (640, 340), (604, 440), (545, 520)], [150, 184, 130, 3], .40, plus=[.10, .30, .36, .30], souple=1, n=18, m=14)
    meche([(736, 232), (816, 214), (872, 248), (876, 312), (812, 364)], [60, 84, 92, 70, 3], .44, plus=[.24, .56, .70, .74, .70], souple=1, n=18, m=12)
    meche([(686, 214), (738, 160), (738, 92), (674, 44), (576, 30)], [34, 92, 108, 72, 3], .40, AV, z=[.2, .15, .1, .05, .0], souple=2, nom='epi1', n=20, m=12)
    # la veste au grand col, ses coutures, le short et les bas rayés
    M = plan(617, 592, .0093, .0089); buste(V1); tranche([6.74, 6.50, 6.10, 5.72], [1.30, 1.36, 1.40, 1.34], [1.16, 1.22, 1.24, 1.18], V2, m=40, poil=.7); up = lambda q, h: ventre(q, h)
    for l in ([(487, 590), (498, 685), (440, 740), (485, 812), (525, 905)], [(748, 590), (734, 688), (781, 740), (746, 812), (706, 905)], [(484, 814), (434, 866)], [(746, 814), (784, 866)], [(530, 744), (610, 760), (706, 752)]): fil(subdivise(M(*l)) if len(l) != 3 else M(*l), sur_corps, .026, L, droit=len(l) != 3)
    tranche([3.86, 3.74, 3.52, 3.36], [1.70, 1.76, 1.76, 1.70], [1.30, 1.36, 1.36, 1.30], SH, m=40, poil=.6)
    for c in 'GD':
        m = Membre(c, 'bras', [.34, .62, .76, .84, .90, .92], extra=.26); m.troncons([0, 1], [V1]); m.bague(.91, .13, .28, V2, -.01); m.main(P_, .58)
        j = Membre(c, 'jambe', [.60, .95, .98, .92, .88, .86, .86, .86], extra=.5); j.troncons([0, .34, .44, .56, .67, .78, .89, 1], [SH, S1, S2, S1, S2, S1, S2], fin=0); j.bague(.33, .10, .16, SH, .05)
        p = Pied(c, PI, 1.04, 1.02); j.bague(.90, .16, .24, PI, .02)
    V, F = sphere((0, 3.20, -.02), (1.68, 1.18, 1.22), 28, 14); piece(V, F, SH, 'bassin')

def lysia():
    H, B, G, V1, V2, N, RO, GS = SA('#43354c'), SA('#ebe3ea'), SA('#a79fab'), SA('#554864'), SA('#5e5070'), SA('#1c1a20'), SA('#dd9dba'), SA('#8d8492')
    regle(HX=640., PY=562., K=90., CHEV=H, CC=A([0, 2.46, -.05]), CR=A([2.72, 2.46, 2.40])); tete(B); calotte(); nuque((-1.9, -1.1, -.3, .5, 1.3, 2.0), 4.5, lambda x: -.5 + abs(x) * .25, [150, 190, 150])
    for p, l, e, z, so in (([(630, 160), (516, 176), (436, 236), (368, 262), (312, 226)], [120, 140, 120, 70, 3], .56, [.2, .25, .2, .1, .0], 2), ([(430, 270), (352, 312), (308, 366), (285, 430)], [140, 130, 84, 3], .50, [.1, -.1, -.2, -.25], 1), ([(450, 380), (376, 436), (330, 474), (289, 480)], [150, 116, 62, 3], .46, [.6, .4, .3, .25], 1), ([(440, 430), (414, 520), (420, 582)], [120, 80, 3], .36, [.9, .9, .9], 1), ([(500, 470), (494, 570), (446, 644)], [120, 90, 3], .36, [1.25, 1.35, 1.35], 1),
                           ([(700, 160), (800, 210), (870, 296), (922, 344), (981, 344)], [150, 170, 140, 80, 3], .56, [.1, .1, .05, .0, -.05], 2), ([(850, 380), (908, 440), (921, 505)], [130, 84, 3], .44, [.5, .4, .35], 1), ([(830, 500), (806, 590), (844, 642)], [110, 84, 3], .38, [1.15, 1.25, 1.25], 1), ([(780, 540), (772, 600), (791, 645)], [70, 50, 3], .30, [1.2, 1.2, 1.2], 0)): meche(p, l, e, AV, z=z, souple=so, n=18, m=14)
    meche([(740, 180), (824, 280), (852, 390), (826, 470), (745, 474)], [140, 226, 190, 110, 3], .42, plus=[.02, .12, .18, .26, .22], souple=1, n=22, m=16, vis=1.)
    meche([(690, 160), (734, 230), (758, 290), (747, 337)], [90, 84, 48, 3], .30, plus=[.10, .22, .24, .20], souple=0, n=14, vis=1.)
    meche([(610, 150), (500, 226), (430, 330), (404, 430), (438, 508)], [110, 150, 146, 110, 3], .40, plus=[.02, .10, .14, .18, .20], souple=1, n=22, m=14); meche([(620, 156), (520, 244), (462, 350), (464, 440), (532, 503)], [110, 130, 128, 104, 3], .36, plus=[.04, .18, .26, .30, .28], souple=1, n=22, m=14); meche([(640, 162), (568, 244), (518, 344), (516, 430), (556, 498)], [110, 130, 128, 96, 3], .36, plus=[.08, .26, .36, .40, .36], souple=1, n=22, m=14); meche([(700, 150), (800, 204), (856, 300), (882, 400), (866, 482)], [60, 110, 116, 88, 3], .36, plus=[.06, .16, .22, .26, .24], souple=1, n=20, m=14); meche([(680, 166), (684, 280), (656, 372), (618, 428)], [110, 140, 100, 3], .36, plus=[.10, .24, .28, .24], souple=1, n=18, m=14); meche([(650, 160), (628, 290), (606, 380), (584, 462)], [120, 170, 120, 3], .36, plus=[.14, .30, .34, .30], souple=1, n=18, m=14); meche([(560, 220), (542, 310), (566, 394)], [70, 70, 3], .26, plus=[.24, .34, .32], souple=0, n=12)
    meche([(664, 106), (676, 70), (710, 40), (790, 30)], [8, 76, 70, 3], .34, AV, z=.15, souple=1, nom='epi1', n=14, m=12, k0=.1)
    # les deux nattes : des boudins croisés, un nœud rose, et la houppe
    for s, nm in ((-1, 'p1'), (1, 'p2')):
        pts = [(s * 2.55, TY + .75, -.35), (s * 3.05, TY - .55, -.30), (s * 3.60, TY - 1.8, -.25), (s * 4.10, TY - 3.0, -.2), (s * 4.45, TY - 4.15, -.15), (s * 4.5, TY - 4.9, -.1)]; ch = chaine(nm, 'tete', pts, [.3] * 6, H, 6, n=40, k0=.10); C, (U, W), noms, pt, _ = ch; T = norme(np.gradient(C, axis=0)); nb = 15
        for i in range(nb):
            g = .01 + .86 * i / (nb - 1); k = g * 39; f = lambda q: np.array([np.interp(k, np.arange(40), q[:, j]) for j in range(3)]); o, t_, la = f(C), norme(f(T)), norme(np.cross(f(T), [0, 0, 1.])); q = 1 if i % 2 else -1; r = .74 - .16 * g; ax = norme(la * q * .80 + t_ * .60); az = A([0, 0, 1.]); ay = norme(np.cross(az, ax)); V, F = sphere((0, 0, 0), (r, .44 * r / .7, .52 * r / .7), 16, 10); piece(o + la * q * .26 + az * .05 * q + V[:, :1] * ax + V[:, 1:2] * ay + V[:, 2:] * az, F, H, (lambda g_: lambda V_: pt(np.full(len(V_), g_)))(g))
        o = C[36]; d = norme(C[-1] - C[-4]); la = norme(np.cross(d, [0, 0, 1.])); der = noms[-2]
        for a, l_, e_ in ((-.62, 1.0, .0), (-.24, 1.28, .1), (.14, 1.32, .12), (.50, 1.12, .05)): Q = courbe([o, o + d * .55 + la * a * .7 + [0, 0, e_], o + d * l_ * .95 + la * a * 1.5 + [0, 0, e_]], 12); U_, W_ = reperes(Q, np.tile([0, 0, 1.], (12, 1))); V, F = tube(Q, U_, W_, np.maximum(profil([.28, .42, .02], 12), .012), np.maximum(profil([.28, .36, .02], 12), .012), 12); piece(V, F, H, der)
        for q in (-1, 1): h_ = A([1., 0, 0]) * q; Q = courbe([o + [0, .10, .42], o + h_ * .55 + [0, .18, .44], o + h_ * 1.10 + [0, .08, .30], o + h_ * 1.38 + [0, -.04, .22]], 12); U_, W_ = reperes(Q, np.tile([0, 0, 1.], (12, 1))); V, F = tube(Q, U_, W_, profil([.20, .44, .62, .46], 12), profil([.18, .30, .34, .22], 12), 16, 2.3); piece(V, F, RO, der, .7)
        V, F = sphere(o + [0, .08, .50], (.24, .25, .22), 14, 10); piece(V, F, RO, der, .6)
    # le gilet, la chemise, la cravate
    M = plan(632, 556, .0138, .0099); buste(V1); up = lambda d: lambda q, h: ventre(q, h + d); ecusson(M((560, 552), (706, 552), (680, 640), (586, 640)), ventre, B, .035, pas=.14)
    for s in (-1, 1): X = lambda *l: M(*[(632 + s * (x - 632), y) for x, y in l]); ecusson(X((714, 548), (650, 566), (694, 628), (716, 590)), up(.07), B, .06); ecusson(X((726, 560), (700, 618), (664, 700), (700, 676), (720, 656), (706, 640), (738, 620), (742, 580)), up(.03), V2, .07, pas=.14); fil(X((712, 690), (714, 760), (722, 800)), ventre, .018, V1 * .7); ecusson(X((636, 790), (738, 790), (744, 806), (688, 846), (640, 812)), up(.06), V1, .08, pas=.14)
    ecusson(M((690, 812), (735, 790), (752, 800), (752, 866)), up(.03), B, .05)
    for l, h in (([(604, 584), (660, 584), (652, 626), (612, 626)], .15), ([(612, 622), (652, 622), (676, 826), (634, 872), (592, 826)], .12)): ecusson(M(*l), up(h), N, .07, pas=.13)
    for c in 'GD':
        m = Membre(c, 'bras', [.34, .58, .62, .62, .60, .58], extra=.30); m.troncons([0, 1], [B], .6); m.bague(.90, .11, .32, B, .10); m.main(N, .60); ecusson(coeur(0, 0, .17)[:, ::-1] * [-1, 1] + [m.L[-1] * .905, .06], lambda q, h: m.surf(q, h + .21), N, .04, m.pw, pas=.06)
        j = Membre(c, 'jambe', [.60, .96, .96, .84, .84, 1.00, 1.08, 1.06], extra=.5); tt = np.linspace(0, 1, j.n); j.r *= 1 + .06 * np.sin((tt - .58) * 2 * np.pi * 5.) * lisse((tt - .58) / .08); j.troncons([0, .36, .60, .96], [V1, N, B], .7, fin=0); l = j.L[-1]; j.bague(.60, .07, .10, B, .0)
        for a in np.linspace(-2.1, 2.1, 9): j.fil([(l * .62, a), (l * .78, a), (l * .95, a)], .022, G, plus=.9)
        if c == 'D': j.bague(.35, .08, .10, B, .03); j.bague(.27, .03, .06, B, .02)
        p = Pied(c, N, 1.0, 1.0); p.ecusson([(-.78, 1.12), (0, .70), (.78, 1.12), (0, 2.06)], B, .05)
    V, F = sphere((0, 3.20, -.02), (1.66, 1.16, 1.20), 28, 14); piece(V, F, V1, 'bassin')
    # la demi-jupe plissée, du milieu du devant jusqu'au milieu du dos
    nu, nv = 96, 16; a = np.linspace(-np.pi / 2 - .10, np.pi / 2 + .05, nu); v = np.linspace(0, 1, nv); AG, VG = np.meshgrid(a, v, indexing='ij'); dent = ((AG / np.pi * 15) % 1.); R1 = 1.72 + .95 * VG ** .8; R2 = 1.34 + 1.05 * VG ** .8; pl = 1 + (.10 * dent - .03) * (.3 + .7 * VG); V = np.stack([R1 * pl * np.cos(AG), 3.86 - (1.95 + .45 * lisse((AG + .6) / 1.6)) * VG, -R2 * pl * np.sin(AG)], -1).reshape(-1, 3); F = []
    for i in range(nu - 1):
        for k in range(nv - 1): q = i * nv + k; F += [(q, q + 1, q + nv + 1), (q, q + nv + 1, q + nv)]
    F = A(F); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = F if (fn * (V[F[:, 0]] * [1, 0, 1])).sum() > 0 else F[:, ::-1]
    def wj(V_): o = w_torse(V_); k = .80 * lisse((3.45 - V_[:, 1]) / 1.2) * lisse((V_[:, 0] + .5) / .9); b = o['bassin']; o['bassin'] = b * (1 - k); o['cuisse_G'] = b * k; return o
    piece(V, F, V2, wj, .7); piece(V - .03 * norme(V * [1, 0, 1]), F[:, ::-1], V1 * .8, wj, .4)

def frigy():
    H, P_, S1, S2, V1, V2, RO, PA, N = SA('#e8dfd4'), SA('#f1e7df'), SA('#8a9b82'), SA('#3c4c47'), SA('#7b8a80'), SA('#718077'), SA('#d98c98'), SA('#43363f'), SA('#1c1b1e')
    regle(HX=640., PY=574., K=92., CHEV=H, CC=A([0, 2.48, -.05]), CR=A([2.72, 2.44, 2.40])); tete(P_); calotte(); nuque((-1.9, -1.1, -.3, .5, 1.3, 2.0), 4.5, lambda x: -.9 + abs(x) * .2, [150, 190, 140])
    for p, l, e, z, so in (([(690, 150), (576, 140), (462, 190), (372, 262), (300, 292), (256, 264), (267, 203)], [90, 130, 160, 140, 100, 64, 3], .62, [.35, .45, .4, .25, .05, -.05, -.1], 2), ([(380, 300), (296, 330), (256, 396), (287, 480)], [150, 130, 84, 3], .46, [-.1, -.3, -.4, -.4], 1), ([(440, 440), (424, 560), (499, 624)], [130, 104, 3], .38, [1.0, 1.15, 1.25], 1), ([(420, 470), (330, 552), (264, 517)], [130, 84, 3], .40, [.5, .3, .25], 1), ([(420, 520), (340, 592), (296, 664)], [120, 92, 3], .40, [.3, .2, .2], 1), ([(430, 540), (384, 640), (449, 687)], [120, 90, 3], .40, [.7, .8, .9], 1), ([(400, 560), (352, 650), (385, 706)], [110, 74, 3], .36, [.1, .1, .1], 1),
                           ([(720, 152), (806, 186), (862, 256), (916, 288), (952, 258), (940, 216)], [100, 140, 124, 84, 50, 3], .56, [.45, .5, .4, .25, .15, .1], 2), ([(840, 290), (900, 390), (950, 470), (1006, 448), (1018, 392)], [180, 180, 130, 70, 3], .54, [.2, .1, .0, -.05, -.1], 2), ([(860, 450), (900, 530), (956, 576)], [130, 100, 3], .42, [.5, .4, .35], 1), ([(850, 480), (880, 610), (863, 700)], [130, 104, 3], .40, [.5, .5, .5], 1), ([(868, 500), (840, 584), (757, 640)], [110, 110, 3], .38, [.9, 1.1, 1.25], 1)): meche(p, l, e, AV, z=z, souple=so, n=18, m=14)
    meche([(620, 130), (480, 210), (388, 320), (356, 430), (382, 506), (438, 532)], [90, 170, 170, 150, 92, 3], .40, plus=[.02, .12, .16, .22, .26, .26], souple=1, n=24, m=16)
    meche([(740, 170), (820, 250), (868, 360), (876, 450), (830, 512), (772, 512)], [90, 150, 140, 120, 80, 3], .38, plus=[.02, .10, .14, .18, .22, .22], souple=1, n=22, m=16); meche([(704, 168), (772, 190), (812, 264), (852, 322), (926, 352)], [50, 110, 92, 70, 3], .34, plus=[.10, .22, .28, .32, .38], souple=1, n=18, m=12)
    for p, l, c, pl, e in (([(690, 146), (612, 150), (552, 226), (518, 312), (440, 374), (406, 436), (442, 486)], [50, 86, 84, 86, 90, 74, 3], S1, [.12, .24, .30, .34, .38, .40, .38], .28), ([(694, 176), (606, 206), (576, 290), (510, 366), (452, 440), (478, 500), (524, 530)], [44, 92, 92, 100, 106, 76, 3], None, [.16, .28, .36, .42, .46, .46, .40], .30), ([(692, 196), (652, 194), (638, 272), (626, 360), (584, 424), (544, 470)], [20, 50, 50, 56, 56, 3], S1, [.18, .34, .38, .42, .40, .34], .24), ([(694, 200), (668, 240), (666, 324), (640, 398), (592, 450), (553, 496)], [30, 60, 62, 74, 56, 3], None, [.20, .32, .42, .46, .44, .36], .28),
                       ([(692, 228), (726, 202), (750, 246), (742, 318), (786, 372), (858, 404), (852, 466), (774, 506)], [3, 56, 60, 56, 60, 64, 54, 3], S2, [.24, .38, .44, .44, .46, .52, .56, .46], .28)): meche(p, l, e, c=c, plus=pl, souple=1, n=26, m=12)
    meche([(692, 130), (688, 72), (728, 32), (782, 42), (790, 92)], [34, 44, 46, 46, 8], .24, AV, z=.15, souple=2, nom='epi1', n=18, m=12)
    # le grand pull rayé à col roulé, qui tombe en pointe
    y = lambda py: 6.28 - (py - 580) * .0091; buste(V1); bandes_buste([6.20, 5.9, 5.2, 4.4, 3.8, 3.45], [1.00, 1.40, 1.68, 1.84, 1.98, 2.06], [.86, 1.12, 1.36, 1.46, 1.54, 1.60], [6.20, y(694), y(718), y(730), y(790), y(810), y(832), 3.45], [V1, RO, V1, RO, V1, RO, V1], lambda a: -.80 * np.clip(1 - np.abs((a - np.pi / 2) / 1.15), 0, 1) + .10 * np.abs(np.cos(a)))
    a = np.arange(72) / 72 * 2 * np.pi; n = 12; P = courbe([(6.56, 1.22, 1.08), (6.68, 1.46, 1.32), (6.46, 1.72, 1.62), (6.02, 1.76, 1.70), (5.66, 1.60, 1.58), (5.60, 1.30, 1.26)], n); pli = 1 - .085 * np.exp(-((a[:, None] - np.r_[.35, .95, 1.42, 1.95, 2.55, 3.3, 4.1, 4.9, 5.7][None]) / .07) ** 2).max(1); V = A([[p[1] * np.cos(q) * k, p[0] - .26 * max(0, np.sin(q)) ** 2 * (p[0] < 6.3), p[2] * np.sin(q) * k] for p in P for q, k in zip(a, pli)]); F = []
    for i in range(n - 1):
        for k in range(72): u, w = i * 72 + k, i * 72 + (k + 1) % 72; F += [(u, u + 72, w + 72), (u, w + 72, w)]
    F = A(F); i = len(F) // 2; fn = np.cross(V[F[i, 1]] - V[F[i, 0]], V[F[i, 2]] - V[F[i, 0]]); F = F if fn @ (V[F[i, 0]] * [1, 0, 1]) > 0 else F[:, ::-1]; piece(V, F, V2, 'torse', .9)
    for c in 'GD':
        m = Membre(c, 'bras', [.34, .64, .82, .94, 1.02, 1.00], extra=.30); m.troncons([0, .14, .24, .33, .52, .61, .68, 1], [V1, RO, V1, RO, V1, RO, V1]); m.bague(.95, .12, .20, V1, -.06); m.main(P_, .58)
        j = Membre(c, 'jambe', [.62, 1.02, 1.16, 1.20, 1.22, 1.26, 1.30, 1.26], extra=.5); tt = np.linspace(0, 1, j.n); j.r *= 1 + .05 * np.sin((tt - .3) * 2 * np.pi * 3.2) * lisse((tt - .3) / .2); j.troncons([0, .96], [PA]); Pied(c, N, 1.0, 1.0)
    V, F = sphere((0, 3.20, -.02), (1.72, 1.20, 1.26), 28, 14); piece(V, F, PA, 'bassin')

globals()[QUI]()
assemble(QUI, sys.argv[2] if len(sys.argv) > 2 else None)
