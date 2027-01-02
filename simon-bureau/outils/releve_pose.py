"""D'un relevé de squelette humain (33 points par image, MediaPipe) à une suite de poses de la peluche.
Rien n'est copié tel quel : on garde la direction de chaque os, on la rejoue avec les proportions de la peluche, et ses pieds restent au sol."""
import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.spatial.transform import Rotation as R, Slerp
NP = 42; HX, HY, HZ, BY, BX, BZ, TY, TX, TZ, NY, NX, NZ = range(12); PG, PD, MG, MD, KG, KD, GG, GD = 12, 18, 24, 27, 30, 33, 36, 39
ANG = (BY, PG + 4, PD + 4)                            # les angles qui peuvent faire un tour complet
MIROIR = [0, 2, 1, 4, 3, 6, 5, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15, 18, 17, 20, 19, 22, 21, 24, 23, 26, 25, 28, 27, 30, 29, 32, 31]; MIROIR = [0, 4, 5, 6, 1, 2, 3, 8, 7, 10, 9] + MIROIR[11:]
n_ = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def passe_bas(x, f, fe, o=2): return sosfiltfilt(butter(o, min(f / (fe / 2), .95), output='sos'), x, axis=0, padlen=min(len(x) - 1, int(fe)))
def bouche(x, ok):                                    # les images manquantes : interpolées
    i = np.arange(len(x)); y = x.reshape(len(x), -1).copy(); g = np.where(ok)[0]
    for k in range(y.shape[1]): y[:, k] = np.interp(i, g, y[g, k])
    return y.reshape(x.shape)
def tours(a): return np.unwrap(a)
def euler(X, Y, Z):                                   # base -> lacet, tangage, roulis (ordre YXZ)
    return np.arctan2(Z[:, 0], Z[:, 2]), np.arcsin(np.clip(-Z[:, 1], -1, 1)), np.arctan2(X[:, 1], Y[:, 1])
def rot(y, x, z): return R.from_euler('YXZ', np.c_[y, x, z])
def borne(x, m): return m * np.tanh(x / m)
def lisse(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def penche(W, fe):
    """l'inclinaison de la caméra : les deux pieds posés doivent être à la même hauteur"""
    def bas(s): return W[:, [29 + s, 31 + s]].mean(1)
    a, b = bas(0), bas(1); va, vb = [np.linalg.norm(np.gradient(q, axis=0), axis=1) * fe for q in (a, b)]; d = a - b; g = (va < .6) & (vb < .6) & (np.abs(d[:, 1]) < .3); A = d[g][:, [0, 2]]; y = d[g][:, 1]
    q = ((W[:, 11] + W[:, 12]) - (W[:, 27] + W[:, 28])).mean(0); r = float(np.arctan2(q[0], q[1]))   # en moyenne, un danseur est debout : voilà le roulis
    if g.sum() < 15: return 0., r, int(g.sum())
    y = y + A[:, 1] * r * 0; A = A[:, :1]
    w = np.ones(len(y))
    for _ in range(30): c = np.linalg.solve((A * w[:, None]).T @ A + .05 * np.eye(1), (A * w[:, None]).T @ y); w = 1 / np.maximum(np.abs(y - A @ c), .02)
    return float(c[0]), r, int(g.sum())

def pose(W, P, V, fe, roulis=None, ok=None, tangage=None, force=1., bras=1.29, x_force=.8, ecart=1.45, haut_bras=1.45, saut_force=1., tete_force=.85, echange=False, face=(), dos=(), trous=(), lacet_lisse=3.5, redresse=True, dbg=False):
    """W : points en mètres ; P : points dans l'image ; V : confiance ; fe : images par seconde ; roulis : angle de la caméra image par image"""
    W = W.astype(float) * [1, -1, -1]; P = P[..., :2].astype(float).copy(); T = len(W); ok = np.isfinite(W[:, 0, 0]) if ok is None else ok & np.isfinite(W[:, 0, 0])
    for t0, t1 in trous: ok[int(t0 * fe):int(t1 * fe) + 1] = False
    if echange:                                       # gauche et droite confondues un instant : on garde la continuité
        prec = None
        for i in np.where(ok)[0]:
            if prec is not None and i - prec < 6:
                k = [11, 12, 23, 24, 25, 26, 27, 28]; a = np.abs(W[i][k] - W[prec][k]).sum(); m = W[i][MIROIR]; b = np.abs(m[k] - W[prec][k]).sum()
                if b < a * .55: W[i] = m; P[i] = P[i][MIROIR]; V[i] = V[i][MIROIR]
            prec = i
    for (t0, t1), sens in [(q, 1) for q in face] + [(q, -1) for q in dos]:   # vu de face et pris pour un dos (ou l'inverse) : la silhouette est la même, la profondeur est retournée
        for i in range(max(0, int(t0 * fe)), min(T, int(t1 * fe) + 1)):
            if ok[i] and ((W[i, 11, 0] - W[i, 12, 0]) + (W[i, 23, 0] - W[i, 24, 0])) * sens < 0: W[i] = W[i][MIROIR] * [1, 1, -1]; P[i] = P[i][MIROIR]
    W = bouche(W, ok); P = bouche(P, ok)
    if roulis is not None: W = np.stack([(rot(0 * r, 0 * r, r).apply(w)) for r, w in zip(np.asarray(roulis)[:, None], W)]) if False else np.einsum('tij,tkj->tki', R.from_euler('z', np.asarray(roulis)).as_matrix(), W)
    if redresse:
        a, b, g = penche(passe_bas(W, 4, fe), fe); a, b = np.clip([a, b], -.35, .35) if tangage is None else tangage; W = R.from_euler('zx', [b, np.arctan(a)]).apply(W.reshape(-1, 3)).reshape(W.shape)
        if dbg: print('   caméra', np.round(np.degrees([a, b]), 1), g, 'images')
    L = np.stack([passe_bas(W[..., 0], 7, fe), passe_bas(W[..., 1], 7, fe), passe_bas(W[..., 2], lacet_lisse, fe)], -1)
    E = np.zeros((T, NP)); haut = np.array([0, 1., 0]); epi, han = (L[:, 11] + L[:, 12]) / 2, (L[:, 23] + L[:, 24]) / 2; colonne = n_(epi - han)
    # le buste, puis le bassin, qui ne se penche qu'à moitié
    def base(x, y): y = n_(y); x = n_(x - y * np.sum(x * y, 1, keepdims=True)); return x, y, np.cross(x, y)
    ty, tx, tz = euler(*base(L[:, 11] - L[:, 12], colonne)); by, bx, bz = euler(*base(L[:, 23] - L[:, 24], n_(colonne * .5 + haut * .5))); ty = tours(ty); by = ty + .6 * ((by - ty + np.pi) % (2 * np.pi) - np.pi)
    E[:, BY], E[:, BX], E[:, BZ] = by, bx * force, bz * force; E[:, TY], E[:, TX], E[:, TZ] = borne(ty - by, .8), (tx - bx) * force, (tz - bz) * force; E[:, [BX, TX]] = borne(E[:, [BX, TX]], .7); E[:, [BZ, TZ]] = borne(E[:, [BZ, TZ]], .6)
    # la tête
    ore = L[:, 7] - L[:, 8]; av = n_(L[:, 0] - (L[:, 7] + L[:, 8]) / 2); ny = tours(np.arctan2(av[:, 0], av[:, 2])); nx = np.arcsin(np.clip(-av[:, 1], -1, 1)); nx = nx - np.median(nx) * .8 - .05; cote = np.hypot(ore[:, 0], ore[:, 2]); nz = np.arctan2(ore[:, 1], np.maximum(cote, .08)); nz = nz - np.median(nz) * .7; d = ny - E[:, BY] - .75 * E[:, TY]; d = (d + np.pi) % (2 * np.pi) - np.pi; E[:, NY] = borne(d * tete_force, .75); E[:, NX] = borne(nx * tete_force - .35 * (E[:, BX] + E[:, TX]), .5); E[:, NZ] = borne(nz * tete_force - .35 * (E[:, BZ] + E[:, TZ]), .45)
    # les jambes : mêmes directions, longueurs de la peluche
    Rb = rot(E[:, BY], E[:, BX], E[:, BZ]); Rt = rot(E[:, BY] + E[:, TY], E[:, BX] + E[:, TX], E[:, BZ] + E[:, TZ]); F = []; bas = []
    for s, x in ((0, 1.), (1, -1.)):
        h, k, a = L[:, 23 + s], L[:, 25 + s], L[:, 27 + s]; c, j = [n_(Rb.apply(Rb.inv().apply(q) * [ecart, 1, 1.15])) for q in (n_(k - h), n_(a - k))]; r = Rb.apply([x * .84, -.2, 0]) + [0, .2, 0] + Rb.apply([x * .14, 0, 0]) + c * 1.15 + j * 1.15
        t = n_(L[:, 31 + s] - L[:, 29 + s]); fy = tours(np.arctan2(t[:, 0], t[:, 2])); fx = np.arcsin(np.clip(-t[:, 1], -1, 1)); q = np.median(fx); fx = fx - q; fx = np.sign(fx) * np.maximum(np.abs(fx) - .12, 0); d = fy - E[:, BY]; d = d - 2 * np.pi * np.round(np.median(d) / 2 / np.pi); d = (d + np.pi) % (2 * np.pi) - np.pi; fy = E[:, BY] + np.clip(passe_bas(borne(d - x * .2, 1.0), 3, fe) + x * .2, -1.3, 1.3); fx = borne(fx, .75)
        i = PG + 6 * s; E[:, i + 3] = fx; E[:, i + 4] = fy; u = h + (a - h) * .5; g = k - u; g = g / np.maximum(np.linalg.norm(a - h, axis=1, keepdims=True), .3); E[:, GG + 3 * s:GG + 3 * s + 3] = n_(g * 3 + Rb.apply([x * .30, 0, .75])) * [1, 1, 1]
        sem = np.min([(rot(0 * fx, fx, 0 * fx).apply([0, -.8, z]))[:, 1] for z in (-1.0, 2.05)], 0); F.append(r); bas.append(r[:, 1] + sem)
    bas = np.array(bas); sol = passe_bas(bas.min(0), 6, fe); hy = -sol; E[:, HY] = hy
    for s in (0, 1): i = PG + 6 * s; p_ = lisse((bas[s] - bas.min(0) - .15) / .7); f = E[:, i + 3]; E[:, i + 3] = np.clip(f, -.04 - .5 * p_, .55 + .2 * p_)       # un pied posé reste à plat : au plus, le talon se lève
    for s in (0, 1): i = PG + 6 * s; d = np.maximum(bas[s] - bas.min(0), 0); d2 = d * lisse(d / .55); E[:, i] = F[s][:, 0]; E[:, i + 1] = F[s][:, 1] + hy - (d - d2) + (bas.min(0) * -1 - hy); E[:, i + 2] = F[s][:, 2]
    # les sauts et les déplacements se lisent dans l'image
    ech = passe_bas(np.linalg.norm((P[:, 11] + P[:, 12] - P[:, 23] - P[:, 24]) / 2, axis=1), .8, fe); ech = np.maximum(ech, np.median(ech) * .8) / 2.75; yb = P[:, [29, 30, 31, 32], 1].max(1); w = int(fe * .5) | 1; sol_ = passe_bas(np.array([yb[max(0, i - w // 2):i + w // 2 + 1].max() for i in range(T)]), 2, fe); s_ = np.maximum((sol_ - yb) / ech - .22, 0) * saut_force; s_ = np.minimum(passe_bas(s_, 6, fe), 1.6).clip(0); E[:, HY] += s_; E[:, PG + 1] += s_; E[:, PD + 1] += s_
    x = (P[:, 23, 0] + P[:, 24, 0]) / 2 / ech; x = passe_bas(x, 4, fe) * x_force; E[:, HX] = x - np.median(x)
    # les bras, accrochés aux épaules de la peluche
    bas_ = np.c_[0 * hy, E[:, HY] + .2, 0 * hy]; Rv = R.from_quat([Slerp([0, 1], R.concatenate([p, q]))(.5).as_quat() for p, q in zip(Rb, Rt)]); torse = bas_ + Rb.apply([0, .9, 0]) + Rv.apply([0, 1., 0])
    for s, x_ in ((0, 1.), (1, -1.)):
        e_, c_, p_ = L[:, 11 + s], L[:, 13 + s], L[:, 15 + s]; u, v = n_(c_ - e_), n_(p_ - c_); q = Rt.inv().apply((u + v) * bras); q[:, 1] *= 1 + (haut_bras - 1) * lisse(q[:, 1] / 1.2); q[:, 0] *= 1.12; m = torse + Rt.apply([x_ * 1.38, .75, 0]) + Rt.apply(q); E[:, MG + 3 * s:MG + 3 * s + 3] = m; d = n_(p_ - e_); k = (c_ - e_); k = k - d * np.sum(k * d, 1, keepdims=True); E[:, KG + 3 * s:KG + 3 * s + 3] = n_(k * 6 + Rt.apply([x_ * .3, -.25, -.35]))
    for i in (PG, PD, MG, MD): E[:, i] += E[:, HX]
    return E

def pieds(E):                                         # deux gros pieds ne se traversent pas
    for _ in range(2):
        d = E[:, PG:PG + 3] - E[:, PD:PD + 3]; y = np.angle(np.exp(1j * E[:, PG + 4]) + np.exp(1j * E[:, PD + 4])); c, s = np.cos(y), np.sin(y); lx, lz = d[:, 0] * c - d[:, 2] * s, d[:, 0] * s + d[:, 2] * c; h = lisse(1 - np.abs(d[:, 1]) / 1.5); a, b = 1.78 - np.abs(lx), 2.9 - np.abs(lz); g = (a > 0) & (b > 0); u = np.where(g, np.maximum(a, 0) * lisse(b / 1.2), 0) * h * .5; sx = np.tanh(lx / .25); u = u * np.abs(sx); E[:, PG] += c * u * sx; E[:, PG + 2] -= s * u * sx; E[:, PD] -= c * u * sx; E[:, PD + 2] += s * u * sx
    return E
def echantillonne(E, fe, t):                          # aux instants t (secondes), courbe lisse
    from scipy.interpolate import CubicSpline
    return CubicSpline(np.arange(len(E)) / fe, E, axis=0)(np.clip(t, 0, (len(E) - 1) / fe))
def miroir(E):                                        # la même danse, gauche et droite échangées
    o = E.copy()
    for a, b, n in ((PG, PD, 6), (MG, MD, 3), (KG, KD, 3), (GG, GD, 3)): o[:, a:a + n], o[:, b:b + n] = E[:, b:b + n], E[:, a:a + n]
    for i in (HX, BY, BZ, TY, TZ, NY, NZ, PG, PG + 4, PG + 5, PD, PD + 4, PD + 5, MG, MD, KG, KD, GG, GD): o[:, i] *= -1
    return o
def melange(a, b, k):                                 # d'une pose à l'autre, sans dérouler les tours
    b = b.copy(); k = np.asarray(k)[:, None]
    for i in ANG: b[:, i] = a[:, i] + (b[:, i] - a[:, i] + np.pi) % (2 * np.pi) - np.pi
    o = a + (b - a) * k; o[:, ANG] = np.unwrap(o[:, ANG], axis=0); return o
