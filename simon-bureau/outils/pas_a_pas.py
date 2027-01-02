"""Les danses réglées à la main, pose par pose, d'après les vidéos de référence : « Randy jump » et « Lover dance ».
Ici les pieds commandent : un pied est posé quelque part, il y reste, puis il fait un pas. Le corps suit."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from releve_pose import *
PAS = 16; RAD = np.pi / 180
def cles(u, *L):                                      # des étapes (temps, valeur), et on passe de l'une à l'autre en douceur
    t = [q[0] for q in L]; v = np.array([np.atleast_1d(q[1]) for q in L], float); y = PchipInterpolator(t, v, axis=0)(np.clip(u, t[0], t[-1])); return y[:, 0] if y.shape[1] == 1 else y
def tourne(psi, v): c, s = np.cos(psi), np.sin(psi); v = np.broadcast_to(np.asarray(v, float), (len(np.atleast_1d(psi)), 3)); return np.stack([v[:, 0] * c + v[:, 2] * s, v[:, 1], -v[:, 0] * s + v[:, 2] * c], 1)
def penche_vers(E, D, a):                             # incliner le corps vers une direction de la pièce
    av, co = tourne(E[:, BY], [0, 0, 1.]), tourne(E[:, BY], [1., 0, 0]); D = np.broadcast_to(np.asarray(D, float), (len(E), 3)); E[:, BX] += a * (D * av).sum(1); E[:, BZ] -= a * (D * co).sum(1)
def buste(E):                                         # où sont les épaules
    Rb, Rt = rot(E[:, BY], E[:, BX], E[:, BZ]), rot(E[:, BY] + E[:, TY], E[:, BX] + E[:, TX], E[:, BZ] + E[:, TZ]); Rv = R.from_quat([Slerp([0, 1], R.concatenate([p, q]))(.5).as_quat() for p, q in zip(Rb, Rt)]); t = np.c_[E[:, HX], E[:, HY] + .2, E[:, HZ]] + Rb.apply([0, .9, 0]) + Rv.apply([0, 1., 0]); return t, Rt, Rb
def epaule(E, x): t, Rt, _ = buste(E); return t + Rt.apply([x * 1.38, .75, 0])
def coudes(E, g=(.45, -.25, -.45), d=(-.45, -.25, -.45)):
    _, Rt, Rb = buste(E); E[:, KG:KG + 3] = Rt.apply(np.broadcast_to(g, (len(E), 3))); E[:, KD:KD + 3] = Rt.apply(np.broadcast_to(d, (len(E), 3))); E[:, GG:GG + 3] = Rb.apply([.3, 0, .9]); E[:, GD:GD + 3] = Rb.apply([-.3, 0, .9])
def marche(u, corps, appuis_, x, n, tour=0., large=.95):
    """les pas d'un pied : appuis_ = [(pose, lève, (côté, avant), talon)] sur un cycle de n temps ; corps(u) -> X, Z, lacet"""
    A = []
    for k in (-1, 0, 1):
        for q in appuis_: a, b = q[0], q[1]; d = q[2] if len(q) > 2 else (0, 0); rx = q[3] if len(q) > 3 else 0.; X, Z, psi = corps(np.array([(a + b) / 2])); p = tourne(psi, [x * large + d[0], 0, .15 + d[1]])[0]; A.append((a + k * n, b + k * n, X[0] + p[0], Z[0] + p[2], psi[0] + k * tour + x * .14, rx))
    A.sort(); F = np.zeros((len(u), 6))
    for (a, b, X, Z, y, rx), S in zip(A, A[1:] + [None]):
        g = (u >= a) & (u <= b); F[g] = [X, 0, Z, rx, y, 0]
        if S is None: continue
        g = (u > b) & (u < S[0])
        if g.any():
            s = (u[g] - b) / (S[0] - b); e = lisse(s); L = np.hypot(S[2] - X, S[3] - Z); F[g, 0] = X + (S[2] - X) * e; F[g, 2] = Z + (S[3] - Z) * e; F[g, 4] = y + (S[4] - y) * e; F[g, 1] = (.34 + .13 * min(L, 3)) * np.sin(np.pi * s) ** .85; F[g, 3] = rx * (1 - e) + S[5] * e + .34 * np.sin(np.pi * np.clip(s / .6, 0, 1)) - .16 * np.sin(np.pi * np.clip((s - .5) / .5, 0, 1))
    a = F[:, 3]; F[:, 1] += np.maximum(.8 * np.cos(a) + 2.05 * np.sin(a), .8 * np.cos(a) - 1.0 * np.sin(a)); return F

def randy(n=24, bt=.5359, g=80., H=2.0):
    """un saut par temps, quatre figures en l'air ; entre deux, il retombe sur ses deux pieds et repart. Il regarde le public (la vidéo le montre de dos) : à l'écran, la silhouette est la même"""
    u = np.arange(n * PAS) / PAS; f = u % 1; k = (u + .5).astype(int); E = np.zeros((len(u), NP)); T = 2 * np.sqrt(2 * H / g) / bt; c = (1 - T) / 2; s = (f - .5) / (T / 2); vol = H * (1 - s * s); v = 4 * H / T; A = v * 2 * c / np.pi; q = (f + c) % 1; y = np.where(np.abs(s) < 1, vol, -A * np.sin(np.pi * np.clip(q / (2 * c), 0, 1)))
    # G est à droite de l'écran. main G, main D, pied G, pied D (depuis les hanches), pointe G, pointe D, genou G, genou D, lacet, roulis, tangage, tête, coude G, coude D
    P = [dict(m=(3.25, 5.0, .6, -2.75, 2.5, 1.3), p=(1.15, -2.2, .1, -1.95, -.45, .75), a=(.42, .50), g=(.2, 0, 1, -1, .55, .9), by=.16, bz=.10, bx=-.04, ny=-.10, nz=-.06, nx=-.16, kg=(.6, -.2, -.4), kd=(-1, .05, -.3)),
         dict(m=(3.85, 3.95, .7, -1.75, 3.0, 2.2), p=(3.15, -.80, .45, -2.95, .15, -.35), a=(.15, 1.15), g=(.1, .35, 1, -.5, -1, .55), by=.30, bz=.16, bx=.06, ny=-.16, nz=-.10, nx=-.10, kg=(.3, -.5, -.4), kd=(-1, .35, -.1)),
         dict(m=(2.75, .95, .3, -2.75, .95, .3), p=(2.55, -.55, -.45, -2.55, -.55, -.45), a=(1.0, 1.0), g=(-.5, -1, .7, .5, -1, .7), by=0, bz=0, bx=.12, ny=0, nz=0, nx=-.12, kg=(1, .1, -.5), kd=(-1, .1, -.5)),
         dict(m=(3.15, 2.1, 1.2, -3.1, 4.9, .7), p=(2.75, -.25, .8, -1.1, -2.1, .05), a=(.25, .42), g=(.9, .7, .9, -.2, 0, 1), by=-.24, bz=.13, bx=-.02, ny=.12, nz=-.08, nx=-.14, kg=(.5, -.6, -.3), kd=(-.8, -.2, -.3))]
    def suit(nom, a, b):                              # de la figure d'avant à celle de ce temps-ci, entre -a et +b autour de l'atterrissage
        V = np.array([np.atleast_1d(q[nom]) for q in P], float); i = np.floor(u + .5).astype(int); w = lisse((u - (i - a)) / (a + b))[:, None]; return V[(i - 1) % 4] * (1 - w) + V[i % 4] * w
    w = lisse((f - .11) / .25) * lisse((.90 - f) / .25); corps = suit('by', .2, .24), suit('bz', .2, .24), suit('bx', .2, .24); E[:, BY] = corps[0][:, 0] * (.25 + .75 * w); E[:, BZ] = corps[1][:, 0] * .55; E[:, TZ] = corps[1][:, 0] * .45; creux = np.exp(-(np.minimum(f, 1 - f) / .16) ** 2); E[:, BX] = corps[2][:, 0] * .5 + .11 * creux; E[:, TX] = corps[2][:, 0] * .5 + .09 * creux
    E[:, HX] = passe_bas(np.tile(np.array([-.25, .35, .05, -.15])[(np.floor(u).astype(int)) % 4], 3), 1.1, PAS / bt)[len(u):2 * len(u)]; E[:, HY] = 2.66 + y; E[:, NY] = suit('ny', .15, .3)[:, 0]; E[:, NZ] = suit('nz', .15, .3)[:, 0]; E[:, NX] = suit('nx', .1, .3)[:, 0] * w + .13 * creux
    han = E[:, :3] * [1, 1, 1]; p, a = suit('p', .2, .2), suit('a', .2, .2); gd = suit('g', .2, .2); m = suit('m', .24, .30); kc = np.c_[suit('kg', .2, .25), suit('kd', .2, .25)]
    for j, (i, x) in enumerate(((PG, 1.), (PD, -1.))):
        sol_ = np.c_[E[:, HX] * .0 + x * 1.12 + np.interp(u, u, E[:, HX]), .8 + np.maximum(y, 0), np.full(len(u), .25)]; air = han + p[:, 3 * j:3 * j + 3]; E[:, i:i + 3] = sol_ + (air - sol_) * w[:, None]; E[:, i + 3] = a[:, j] * w + .22 * lisse(y / .5) * (1 - w); E[:, i + 4] = x * (.22 + .65 * w) + E[:, BY]; E[:, GG + 3 * j:GG + 3 * j + 3] = n_(gd[:, 3 * j:3 * j + 3] * w[:, None] + np.array([x * .45, 0, 1]) * (1 - w[:, None]))
        E[:, MG + 3 * j:MG + 3 * j + 3] = han + m[:, 3 * j:3 * j + 3] * [1, 1, 1] + np.c_[0 * u, -.55 * creux, .25 * creux]; E[:, KG + 3 * j:KG + 3 * j + 3] = n_(kc[:, 3 * j:3 * j + 3])
    # au sol, il retombe là où il était : le pied ne bouge pas tant qu'il porte
    for i in (PG, PD):
        for b in range(n + 1):
            z = np.where((np.abs(u - b) < c + .02))[0]
            if len(z): E[z, i] = E[z, i].mean()
        E[:, i + 1] += np.maximum(-semelle(E, i), 0)
    return E

def lover(n=24, bt=.6, R0=3.35, RZ=1.55, guide=None):
    """10 temps de politesses (elle s'incline, l'autre s'agenouille), puis six demi-tours main dans la main, un coup de pied à chaque ouverture. « guide » : pour danser seul, sur place, la main tendue comme si l'autre était là"""
    N = n * PAS; u = np.arange(N) / PAS; D0, D1 = 10, 22; TOUR = 6 * np.pi
    def theta(u): k = np.clip((u - D0) / 2, 0, 6); i = np.minimum(np.floor(k), 5); f = (k - i) * 2; return np.pi * (i + lisse((f - .12) / 1.62) * (k < 6) + (k >= 6))
    def corps(q):                                     # q : 0 celui de gauche, 1 celle de droite
        def c(u):
            u = np.asarray(u, float); t = np.floor(u / n); v = u - t * n; th = theta(v) + np.pi * q; e = np.cos(th); s = 1 - 2 * q
            av = cles(v, (0, -1.15), (.7, -1.1), (1.7, -.35), (4.2, -.1), (9, 0), (10, 0), (22, 0), (22.7, 0), (23.8, -1.15), (24, -1.15)) if q == 0 else cles(v, (0, -.55), (2.6, -.55), (4.4, 0), (10, 0), (22, 0), (22.6, 0), (23.7, -.55), (24, -.55))
            X = -R0 * e + s * av; Z = RZ * np.sin(th); off = (-37.5 - 17.5 * e) * RAD; psi = np.pi / 2 + th + off
            if q: psi = psi + cles(v, (0, 50 * RAD), (8.3, 50 * RAD), (10, 0), (22, 0), (23.6, 50 * RAD), (24, 50 * RAD))
            return X, Z, psi + t * TOUR
        return c
    def saute(f, c, h, g=62.): return np.maximum(h - g * ((f - c) * bt) ** 2 / 2, 0)
    f = (u - D0) % 2; rond = (u >= D0 - .5) & (u < D1 + .5); hop = np.where(rond, np.maximum(saute(f, 0, .42), saute(f, 2, .42)), 0); ouvre = np.where(rond, np.maximum(lisse((.42 - f) / .42), lisse((f - 1.45) / .5)), 0) * lisse((u - 9.5) / .5) * lisse((22.6 - u) / .6)   # ouvre : 1 quand ils sont au bout de leurs bras
    haut = np.zeros(N); g = (u >= D0) & (u < D1); haut[g] = cles(f[g], (0, 2.86), (.42, 2.30), (.85, 2.56), (1.12, 2.66), (1.42, 2.48), (1.62, 2.46), (2, 2.86)); pulse = .15 * np.cos(2 * np.pi * (u - .5)); E = []
    for q in (0, 1):
        F = np.zeros((N, NP)); X, Z, psi = corps(q)(u); F[:, HX], F[:, HZ], F[:, BY] = X, Z, psi; vers = np.where(np.cos(theta(u) + np.pi * q) > 0, 1., -1.); th = theta(u) + np.pi * q; e = np.cos(th)
        if q == 0: h = cles(u, (0, 2.78), (1.4, 2.66), (2.5, 1.80), (3.1, 1.76), (4.1, 2.62), (9.1, 2.62), (9.55, 2.28), (10, 2.86), (22, 2.86), (22.42, 2.34), (23, 2.66), (24, 2.78)); h = h + pulse * lisse((u - 4.2) / .6) * lisse((9.2 - u) / .4)
        else: h = cles(u, (0, 2.62), (2.6, 2.60), (4.2, 2.80), (9.1, 2.74), (9.55, 2.46), (10, 2.86), (22, 2.86), (22.42, 2.38), (23, 2.66), (24, 2.62)); h = h + .35 * pulse * lisse((u - 4.2) / .6) * lisse((9.2 - u) / .4)
        F[:, HY] = np.where(g, haut, h) + hop
        # le buste : elle s'incline, puis tous deux se penchent en arrière à bout de bras et se ramassent en se croisant
        dehors = np.c_[-e, 0 * u, np.sin(th)]; penche_vers(F, dehors, .20 * ouvre); croise = np.where(g, np.sin(np.pi * np.clip(f / 2, 0, 1)) ** 2, 0); F[:, BX] += .10 * croise; F[:, TX] += .08 * croise - .04 * ouvre; F[:, TY] = -.22 * ouvre * (e > 0) - .05 * ouvre * (e <= 0); F[:, TY] = passe_bas(F[:, TY], 4, PAS / bt)
        if q: inc = cles(u, (0, 1), (2.5, 1), (4.1, 0), (22.8, 0), (23.9, 1), (24, 1)); F[:, BX] += .42 * inc; F[:, TX] += .40 * inc
        else: inc = cles(u, (0, 0), (1.2, .2), (2.5, 1), (3.1, 1), (4.2, 0), (24, 0)); F[:, BX] += .10 * inc; F[:, TX] += .16 * inc; F[:, TZ] += .05 * np.sin(np.pi * u) * lisse((u - 4.2) / .6) * lisse((9.2 - u) / .4)
        tete = (-38 * e) * RAD - (psi - (np.pi / 2 + th) ); F[:, NY] = borne(tete - .75 * F[:, TY], .75); F[:, NX] = -.10 * ouvre + .05 * croise - (.30 if q else -.02) * inc; F[:, NZ] = .05 * np.sin(np.pi * u + q)
        # les pas ; un demi-tour : la jambe du coup de pied se pose, trois petits pas, et on relance
        G_, D_ = [], []
        for k in range(6): b = D0 + 2 * k; G_ += [(b + .42, b + .70), (b + 1.10, b + 1.46)]; D_ += [(b + .84, b + 1.10), (b + 1.46, b + 2.46)]
        if q == 0: G_ += [(22.42, 22.95), (23.35, 24.45), (.80, 9.52)]; D_ = [(1.15, 4.0, (.15, -1.35), .62), (4.45, 10.46)] + D_ + [(23.0, 24.75)]
        else: G_ += [(22.42, 23.1), (23.5, 27.3), (3.75, 8.35), (8.75, 9.52)]; D_ = [(4.1, 8.9, (-.1, -.25)), (9.3, 10.46)] + D_ + [(23.0, 27.7, (-.1, -.35))]
        D_ = [d if d[:2] != (D1 - 2 + 1.46, D1 - 2 + 2.46) else (d[0], 22.62) for d in D_]; co = corps(q); F[:, PG:PG + 6] = marche(u, co, G_, 1., n, TOUR); F[:, PD:PD + 6] = marche(u, co, D_, -1., n, TOUR); F[:, PD + 1] += hop
        # le coup de pied, vers l'autre
        kic = np.where((u > 9.5) & (u < 22.45), np.maximum(lisse((.42 - f) / .40), lisse((f - 1.50) / .42)), 0); Rb = rot(F[:, BY], F[:, BX], F[:, BZ]); hanche = np.c_[F[:, HX], F[:, HY] + .2, F[:, HZ]] + Rb.apply([.84, -.2, 0]); but = hanche - dehors * [2.02, 0, 2.02] + [0, -.98, .25]; F[:, PG:PG + 3] += (but - F[:, PG:PG + 3]) * kic[:, None]; F[:, PG + 3] += (-.42 - F[:, PG + 3]) * kic; coudes(F); F[:, GG:GG + 3] = n_(F[:, GG:GG + 3] + np.c_[0 * u, .8 * kic, 0 * u]); E.append(F)
    # les mains : chacun tend la gauche, elles se rejoignent entre les deux épaules
    for F in E: appuie(F, hop)
    a, b = epaule(E[0], 1.), epaule(E[1], 1.); m = (a + b) / 2; d = b - a; l = np.linalg.norm(d, axis=1, keepdims=True); m[:, 1] -= .55; m[:, 2] += .35; tient = lisse((u - .75) / .8) * lisse((23.3 - u) / .6); m[:, 1] -= 1.0 * cles(u, (0, 1), (3.0, 1), (4.2, 0), (24, 0)); offre = E[1][:, [HX, HX, HZ]] * [1, 0, 1] + tourne(E[1][:, BY], [.55, 3.15, 2.9]); k = lisse((2.2 - u) / 1.2) + lisse((u - 23.0) / .8); m2 = m * (1 - k[:, None]) + offre * k[:, None]
    for q, F in enumerate(E):
        ecart = np.array([-1., 0, 0]) * (1 - 2 * q); nn = n_(d * [1, 0, 1]) * (-1 if q == 0 else 1); main = m2 + nn * .42 if guide is None else epaule(F, 1.) + guide[q]; loin = ouvre; psi = F[:, BY]; pos = np.c_[F[:, HX], F[:, HY], F[:, HZ]]
        if q == 0: repos = pos + tourne(psi, [1.95, .95, .55]) + np.c_[0 * u, 0 * u, 0 * u]; main = repos + (main - repos) * tient[:, None]
        F[:, MG:MG + 3] = main; e = np.cos(theta(u) + np.pi * q); th = theta(u) + np.pi * q; dehors = np.c_[-e, 0 * u, np.sin(th)]; ep = epaule(F, -1.); jete = ep + n_(dehors * 1.0 + np.array([0, .42, .28])) * 2.55
        if q == 0:
            z = lisse((u - 7.0) / .6) * lisse((8.9 - u) / .5); repos = pos + tourne(psi, [-1.95, 1.0, .35]) + tourne(psi, [0, 0, 1.]) * (.35 * np.sin(np.pi * u) * lisse((u - 4.2) / .6))[:, None]; tete_ = pos + tourne(psi, [-2.55, 4.3, 1.3]); repos = repos + (tete_ - repos) * z[:, None]
        else: repos = pos + tourne(psi, [-1.75, 1.35, -.15])
        pres = pos + tourne(psi, [-1.35, 2.5, 1.75]); g2 = ((u >= D0) & (u < D1)) * np.sin(np.pi * np.clip(f / 2, 0, 1)) ** 1.5; r_ = repos + (pres - repos) * g2[:, None]; F[:, MD:MD + 3] = r_ + (jete - r_) * loin[:, None]; coudes(F, d=(-1., -.05, -.45) if q else (-.5, -.25, -.45)); k2 = kic[:, None]; F[:, GG + 1] += .5 * kic
        F[:, MG:KG] = passe_bas(np.tile(F[:, MG:KG], (3, 1)), 5.5, PAS / bt)[N:2 * N]
    return E
def lover_seul(E, **o): return lover(R0=.9, RZ=.5, guide=[F[:, MG:MG + 3] - epaule(F, 1.) for F in E], **o)[0]
def appuie(F, hop):                                   # la jambe qui porte ne s'étire pas, et jamais les deux pieds en l'air sans sauter
    G = appuis(F, 27., 0, tenir=False, sauts=hop); F[:] = G
