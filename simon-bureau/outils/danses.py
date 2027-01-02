"""Assemble les danses : python outils/danses.py dossier_des_releves sortie.danses [gangnam.raw]
Les relevés (a, b, c, d) viennent des vidéos de référence, qui ne sont pas dans le dépôt ; seules les poses de la peluche y sont. Le temps est compté en temps de musique, pas en secondes."""
import sys, struct, numpy as np
from releve_pose import *
from pas_a_pas import tourne as vire, randy, lover, lover_seul, marche
D, SORTIE = sys.argv[1], sys.argv[2]; PAS = 16         # poses par temps
def relit(n): d = np.load(f'{D}/{n}.npz'); W, P, V = d['W'], d['P'], d['V']; return (W[:, 0], P[:, 0], V[:, 0], float(d['fps'])) if W.ndim == 4 else (W, P, V, float(d['fps']))
def suite(n, **o): W, P, V, fe = relit(n); return pose(W, P, V.copy(), fe, **o), fe
def centre(E, x): d = x - E[:, HX]; E = E.copy(); E[:, [HX, PG, PD, MG, MD]] += d[:, None]; return E
def fondu(t, t0, l): return lisse((t - t0) / l + .5)
def coud(t, *bouts, l=.45):                            # des morceaux de danse mis bout à bout : (début, poses)
    E = bouts[0][1].copy()
    for t0, F in bouts[1:]: E = melange(E, F, fondu(t, t0, l))
    return E
def boucle(E, b0, n, l=1.3):                           # la fin rejoint le début : pendant le dernier temps, on glisse vers ce qui précède la reprise
    m = int(l * PAS); i0, i1 = b0 * PAS, (b0 + n) * PAS
    if i0 >= m: A = E[i0 - m:i0]
    else: q = E[i0:i0 + m + 1]; A = (q[0] + (q[0] - q[1:]) * .35 * np.linspace(1, .4, m)[:, None])[::-1]
    E = E[:i1].copy(); E[i1 - m:] = melange(E[i1 - m:], A, lisse((np.arange(m) + 1) / (m + 1))); return E
def finit(E, hz=28.5):                                 # la fluidité d'abord : les ratés du relevé sautent, puis tout est lissé
    from scipy.ndimage import median_filter, uniform_filter1d
    E = E.copy()
    for i in range(NP):                               # un raté : une valeur loin de ce que disent ses voisines ; on la remplace petit à petit
        for w in (5, 9): m = median_filter(E[:, i], w, mode='nearest'); d = np.abs(E[:, i] - m); g = lisse((uniform_filter1d(d, 3) - .25) / .5); E[:, i] = E[:, i] * (1 - g) + m * g
    E = pieds(E); K = [*range(KG, NP)]; M = [*range(MG, KG)]; X = [i for i in range(NP) if i not in K and i not in M]; E[:, X] = passe_bas(E[:, X], 5.5, hz); E[:, M] = passe_bas(E[:, M], 4.6, hz); E[:, K] = passe_bas(E[:, K], 2.5, hz); return E

SORT = []
def bonds(T, hz, debut, L, g=62.):                     # un saut suit la pesanteur : sa durée découle de sa hauteur
    y = np.zeros(T)
    for t, h in L: u = ((np.arange(T) - (t - debut) * hz) / hz + T / hz / 2) % (T / hz) - T / hz / 2; y = np.maximum(y, h - g * u * u / 2)
    return y
def danse(cle, nom, bpm, b0, n, roles, solo=0, debut=0., sauts=(), pret=False, devant=None, l=1.3, **o):
    """roles : poses échantillonnées (temps x PAS, NP) et avancée (combien il passe devant) ; sauts : les vrais, vus dans la vidéo (instant, hauteur) ; tout le reste se passe par terre
    pret : déjà réglée, boucle comprise ; devant : qui cache l'autre quand ils se croisent (sinon, celui qui s'avance)"""
    R_ = []
    for j, (E, dev) in enumerate(roles):
        if not pret: E = mains_devant(boucle(E, b0, n, l)); E = appuis(E, PAS * bpm / 60, b0 * PAS, sauts=bonds(len(E), PAS * bpm / 60, debut, sauts) if not isinstance(sauts, np.ndarray) else sauts, **o)
        E = articule(mains_loin(E), b0 * PAS); E[:, ANG] -= 2 * np.pi * np.round((E[:, BY].max() + E[:, BY].min()) / 4 / np.pi)   # les tours : autour de zéro, pour tenir dans le fichier
        dev = np.zeros(len(E)) if dev is None else dev[:len(E)]; R_.append(np.c_[E, dev, dev if devant is None else devant[j][:len(E)]])
    SORT.append((cle, nom, bpm, b0, n, R_, solo, debut)); v = [np.abs(np.diff(r[:, :NP], 2, axis=0)).max() for r in R_]; print(f'{cle:9s} {n + b0} temps, reprise à {b0}, {len(R_)} rôles ; à-coup le plus fort', np.round(v, 2), ' couture', np.round([np.abs(np.angle(np.exp(1j * (r[-1, BY] - r[b0 * PAS, BY])))) + np.abs(r[-1, [HY, MG, MD, PG + 2]] - r[b0 * PAS, [HY, MG, MD, PG + 2]]).max() for r in R_], 2))

# ── le trio : chacun son solo. Derrière, celui que la caméra perd de vue reprend le pas d'un autre
bt, t0, n = .5626, .304, 24; t = t0 + np.arange(n * PAS + 2 * PAS) / PAS * bt
def prend(nom, **o): E, fe = suite(nom, **o); return echantillonne(E, fe, t)
N, G, Ro = prend('aN', force=1.15, saut_force=0), prend('aG', force=1.5, ecart=1.7, saut_force=0), prend('aR', force=1.15, saut_force=0, trous=[(.25, 1.75), (8.95, 9.75), (11.85, 12.25)])
N, G, Ro = [centre(E, 1.3 * np.tanh(passe_bas(E[:, HX] - passe_bas(E[:, HX], .25, 16 / bt), 3, 16 / bt) / 1.3 * .6)) for E in (N, G, Ro)]
for E in (N, G, Ro): E[:, PG + 4] -= E[:, BY]; E[:, PD + 4] -= E[:, BY]; E[:, BY] = borne(E[:, BY], .95); E[:, PG + 4] += E[:, BY]; E[:, PD + 4] += E[:, BY]   # on voit toujours son visage
rN = finit(coud(t, (0, N), (1.95, miroir(Ro)), (5.45, N))); rG = finit(coud(t, (0, miroir(N)), (1.95, G), (5.35, miroir(N)), (8.7, N), (10.6, G))); rR = finit(coud(t, (0, N), (2.0, Ro), (8.75, miroir(G)), (10.3, Ro))) if False else finit(coud(t, (0, N), (2.0, Ro), (8.8, N), (10.2, Ro)))
S_ = finit(coud(t, (0, N), (1.95, G), (5.4, Ro), (8.75, N), l=.6)); f = lambda a, b, l=.7: fondu(t, a, l) * (1 - fondu(t, b, l))
danse('trio', 'Le trio', 60 / bt, 0, n, [(rN, 1 - fondu(t, 1.9, .7) + f(8.7, 99)), (rG, f(1.95, 5.3)), (rR, f(5.4, 8.7)), (S_, None)], solo=3, debut=t0)

# ── le duo : côte à côte, en même temps
bt, t0, n = .4282, .243, 20; t = t0 + np.arange(n * PAS + PAS) / PAS * bt; R2 = []
for k in ('b1', 'b2'): E = prend(k, force=1.2, ecart=1.6, saut_force=0); E = centre(E, 1.4 * np.tanh(E[:, HX] / 1.4 * .7)); R2.append((finit(E, 16 / bt), None))
danse('duo', 'Le duo', 60 / bt, 0, n, R2, debut=t0, sauts=[(8.54, .75)])   # le seul moment où leurs deux pieds quittent le sol

# ── les grands bras : il ouvre, il pointe, il se penche
bt, t0, n = .5473, .0, 40; t = t0 + np.arange(n * PAS + 2 * PAS) / PAS * bt; E = prend('c', force=1.1, ecart=1.5, saut_force=0); x = passe_bas(E[:, HX] - passe_bas(E[:, HX], .3, 16 / bt), 2.5, 16 / bt); E = finit(centre(E, 1.2 * np.tanh(x / 1.2 * .5)), 16 / bt)
danse('bras', 'Les grands bras', 60 / bt, 12, n - 12, [(E, None)], debut=t0, libre=1.3, vite=14.)   # ses pieds sortent souvent de l'image : on leur donne de vrais appuis

# ── la marche sur la lune : le haut vient de la vidéo, les pieds glissent exactement comme il faut, un temps chacun
bt, t0, n = .5134, .438, 28; u = np.arange(n * PAS) / PAS; t = t0 + u * bt; E = prend('d', force=1.1, ecart=1.5, saut_force=0, trous=[(7.75, 9.62)]); lune = fondu(t, 2.15, .8) * (1 - fondu(t, 9.45, .7)); F = E.copy(); p = u % 2
def tri(p): p = p % 2; return np.where(p < 1, 1 - 2 * p, 2 * p - 3)   # +1 -> -1 en glissant à plat, puis -1 -> +1 sur la pointe
cap = -1.42; F[:, BY] = cap + .10 * np.sin(u * np.pi); c, s = np.cos(cap), np.sin(cap); H = []
for k, (i, x) in enumerate(((PG, 1.), (PD, -1.))):
    q = (u + k) % 2; z = 1.12 * np.sin(np.pi / 2 * passe_bas(np.r_[tri(q), tri(q), tri(q)], 5, 16 / bt)[len(u):2 * len(u)]); ta = np.where(q < 1, lisse(1 - q / .16), lisse((q - .86) / .16) * (q >= .86)); ta = np.maximum(ta, (q >= 1).astype(float)); a = .62 * ta; lx = x * .92; F[:, i] = lx * c + z * s; F[:, i + 2] = -lx * s + z * c; F[:, i + 3] = a; F[:, i + 4] = cap + x * .06; F[:, i + 5] = 0; F[:, i + 1] = .8 * np.cos(a) + 2.05 * np.sin(a) * .98; F[:, GG + 3 * k:GG + 3 * k + 3] = [x * .25 * c + s, 0, -x * .25 * s + c]; H.append(a)
F[:, HY] = 2.86 - .05 * np.cos(u * 2 * np.pi) ; F[:, BX] = .10; F[:, TX] = .12; F[:, BZ] = F[:, TZ] = 0; F[:, TY] = .08 * np.sin(u * np.pi + .6); F[:, NY] = .42 + .05 * np.sin(u * np.pi); F[:, NX] = .02 + .05 * np.cos(u * 2 * np.pi); F[:, NZ] = 0
def tourne(x, y, z): return [x * c + z * s, y, -x * s + z * c]
sw = np.sin(u * np.pi)
for m, k, x in ((MG, KG, 1.), (MD, KD, -1.)): F[:, m:m + 3] = np.c_[tuple(tourne(x * 1.92 + 0 * u, F[:, HY] + .95 + .05 * np.cos(u * 2 * np.pi), .62 + x * .22 * sw))]; F[:, k:k + 3] = tourne(x, .1, -1.1)
E = melange(centre(E, 0 * u), F, lune); E = finit(E, 16 / bt); tb = lambda s_: (s_ - t0) / bt; va = lisse((u - tb(1.9)) / (tb(9.7) - tb(1.9))); va = .5 * va + .5 * np.clip((u - tb(1.9)) / (tb(9.7) - tb(1.9)), 0, 1); re = lisse((u - tb(10.2)) / (n - tb(10.2))); x = -3.4 + 6.8 * va - 6.8 * re; E = centre(E, E[:, HX] + x)
danse('lune', 'Le moonwalk', 60 / bt, 0, n, [(E, None)], debut=t0, tenir=False)

# ── Eggman dance : à deux, en miroir de place ; par deux fois ils se croisent en reculant
bt, t0, n = .5767, 3.995, 52; u = np.arange((n + 2) * PAS) / PAS; t = t0 + u * bt; hz = PAS / bt; G = 9.6; R2 = []; cr = [(13.0, 17.6), (34.8, 38.8)]; pl = sum(lisse((u - a + .8) / .5) * lisse((b + .8 - u) / .5) for a, b in cr)
def de_face(E, k=.42):                                # de trois quarts plutôt que de profil : on doit voir son visage. Les vrais demi-tours restent entiers
    y = np.angle(np.exp(1j * (E[:, BY] + .5 * E[:, TY]))); d = passe_bas(-k * y * np.exp(-(np.abs(y) / 1.45) ** 4), 3, hz); E = E.copy(); h = np.c_[E[:, HX], 0 * d, E[:, HZ]]; E[:, BY] += d
    for c in (PG, PD, MG, MD): E[:, c:c + 3] = h + vire(d, E[:, c:c + 3] - h)
    for c in (KG, KD, GG, GD): E[:, c:c + 3] = vire(d, E[:, c:c + 3])
    E[:, PG + 4] += d; E[:, PD + 4] += d; return E
def va(u): return lisse((u - cr[0][0]) / (cr[0][1] - cr[0][0])) - lisse((u - cr[1][0]) / (cr[1][1] - cr[1][0]))
for k, s in (('eA', 1.), ('eB', -1.), ('eB', 0.)):
    E = prend(k, force=1.1, ecart=1.5, saut_force=0, echange=True); E = melange(E, miroir(E), lisse((u - 42.6) / .9)) if s else E; x = E[:, HX] - passe_bas(E[:, HX], .25, hz); E = finit(centre(E, 1.1 * np.tanh(passe_bas(x, 2, hz) / 1.1 * .6)), hz)
    E[:, MG:KG] = passe_bas(E[:, MG:KG], 3.8, hz)
    E = de_face(E)
    if s > 0: E = mains_devant(E, lisse((u - 30.9) / .4) * lisse((32.5 - u) / .5))   # d'un côté à l'autre, sa main traversait le ventre
    if s:
        X = E[:, HX] + s * G * va(u); E = centre(E, X); by = passe_bas(E[:, BY], 1.5, hz); corps = lambda v: (np.interp(v, u, X), np.interp(v, u, E[:, HZ]), np.interp(v, u, by)); g = sum(lisse((u - a + .1) / .45) * lisse((b + .25 - u) / .45) for a, b in cr)[:, None]
        for i, x_, d in ((PG, 1., 0.), (PD, -1., .5)):
            L = [(a + j + d, a + j + d + .55) for a, b in cr for j in range(-1, int(np.ceil(b - a)) + 2)]; F = marche(u, corps, L, x_, 1e3); F[:, 1] = .8 + (F[:, 1] - .8) * .5; F[:, 3] *= .5; E[:, i:i + 6] += (F - E[:, i:i + 6]) * g
    R2.append((E, None))
danse('eggman', 'Eggman dance', 60 / bt, 0, n, R2, solo=2, debut=.2, devant=[0 * u, pl, 0 * u])   # la musique est coupée juste avant le premier pas

# ── Lover dance : réglée à la main, pas à pas
E = lover(); E.append(lover_seul(E)); dv = [lisse(F[:, HZ] / 1.2 + .5) for F in E]; E[:2] = [centre(F, F[:, HX] + q) for F, q in zip(E, (4.8, -4.8))]; danse('lover', 'Lover dance', 100., 0, 24, [(F, None) for F in E], solo=2, debut=.25, pret=True, devant=dv)

# ── Tok tok : à cloche-pied, un bond par temps. Il saute un peu moins vite que la musique dans la vidéo : ici, chaque bond tombe juste
bt, t0, n = 60 / 164.8, .02, 32; u = np.arange((n + 3) * PAS) / PAS; hz = PAS / bt; E, fe = suite('toktok', force=1.25, ecart=1.35, bras=1.5, saut_force=0, face=[(0, 12)])
tv = np.arange(0, 11.72, .01); h0 = np.interp(tv, np.arange(1, 12), passe_bas(np.array([.16, .36, .46, .57, .59, .60, .68, .73, .88, .98, 1.01]), .2, 1.)); hv = (tv - t0) / bt - h0; hv -= np.round(hv[0]); A = echantillonne(E, fe, np.interp(u, hv, tv)); dec = 2 * PAS; B = np.r_[A[:dec], A[:-dec]]
c = 8 * PAS + int(np.argmin(passe_bas(np.abs(A - B)[8 * PAS:22 * PAS, :KG].sum(1), 2, hz))); E = finit(melange(A, B, lisse((np.arange(len(u)) - c) / (.9 * PAS) + .5)), hz); x = E[:, HX] - passe_bas(E[:, HX], .25, hz); E = centre(E, .5 * np.tanh(passe_bas(x, 1.5, hz) / 2)); print('   tok tok : raccord au temps', round(c / PAS, 1))
E[:, PG + 4] -= E[:, BY]; E[:, PD + 4] -= E[:, BY]; E[:, BY] = borne(E[:, BY], .55); E[:, PG + 4] += E[:, BY]; E[:, PD + 4] += E[:, BY]; E = boucle(E, 0, n, 2.2); u = u[:n * PAS]; f = (u + .5) % 1 - .5; T = .66; H = 62 * (T * bt) ** 2 / 8; cc = (1 - T) / 2; s = (np.abs(f) - .5) / (T / 2); vol = np.where(np.abs(f) > cc, H * (1 - s * s), 0); E[:, HY] -= np.where(np.abs(f) <= cc, (4 * H / T) * 2 * cc / np.pi * np.cos(np.pi * f / 2 / cc), 0) + .06
k = np.round(u).astype(int) % n; w = lisse((np.abs(f) - .0) / 1e-9)
for i in (PG, PG + 2, PG + 4):                         # le pied qui saute : posé à une place, puis à la suivante
    r = passe_bas(np.tile(E[:, i], 3), 1.2, hz)[len(u):2 * len(u)]; q = r[np.arange(n) * PAS]; j = np.floor(u).astype(int); e = lisse((u - j - cc) / T); E[:, i] = q[j % n] + (q[(j + 1) % n] - q[j % n]) * e
E[:, PG + 3] = .30 * lisse(vol / H) * (f > 0); E[:, PG + 1] = .8; h = semelle(E, PD) - vol; E[:, PD + 1] += np.maximum(1.15 - h, 0) + vol * 0
danse('toktok', 'Tok tok', 60 / bt, 0, n, [(E, None)], debut=t0, sauts=vol, tenir=False, l=.01)

# ── Randy jump : réglée à la main
danse('randy', 'Randy jump', 60 / .5359, 0, 24, [(randy(), None)], debut=.03, pret=True)

# ── le cavalier : la danse calculée de la première peluche
if len(sys.argv) > 3: E = np.fromfile(sys.argv[3], '<f4').reshape(-1, NP).astype(float); SORT.append(('cavalier', 'Le cavalier', 132.01, 0, 32, [np.c_[E, np.zeros((len(E), 2))]], 0, 0.)); print('cavalier  32 temps')

SORT.sort(key=lambda q: ['trio', 'duo', 'bras', 'lune', 'cavalier', 'eggman', 'lover', 'toktok', 'randy'].index(q[0]))
o = b'DANS' + struct.pack('<3I', len(SORT), PAS, NP + 2)
for cle, nom, bpm, b0, n, R_, solo, debut in SORT:
    o += cle.encode().ljust(16, b'\0') + nom.encode().ljust(32, b'\0') + struct.pack('<2f4I', bpm, debut, b0, n, len(R_), solo)
    for r in R_: assert r.shape == ((b0 + n) * PAS, NP + 2) and np.abs(r).max() < 15.9, (cle, r.shape, np.abs(r).max()); o += np.round(r * 2048).astype('<i2').tobytes()
open(SORTIE, 'wb').write(o); print(len(SORT), 'danses,', len(o) // 1024, 'Ko')
