"""Atelier des seconds rôles et des adversaires : tête, mèches, pans de tissu à chaînes, jambes en pointe, accessoires tenus."""
from patrons import *
from lysia import Libre
def lerp(a, b, t): return a + (b - a) * t
class Atelier:
    """Regroupe le squelette (s), les morceaux (M), les chaînes (ch) et leur souplesse (so)."""
    def __init__(A, **k): A.s = s = rig(**k); A.M = []; A.ch = []; A.so = {}; A.ny, A.hy, A.sy, A.H, A.d = s.ny, s.hy, s.sy, s.H, s.d
    def P(A, n): return A.s.P[n]
    def aj(A, *m):
        for q in m: A.M += q if isinstance(q, list) else [q]
        return m[0]
    def duo(A, *m):
        for q in m:
            for r in (q if isinstance(q, list) else [q]): A.M += [r, reflet(r)]
        return m[0]
    def chaine(A, nom, pere, pts, n=None, suf='', raide=110, amorti=8, max=.5, poids=1., indep=False):
        l = chaine_os(A.s, nom, pere, pts, n or len(pts) - 1, suf)
        if not indep: A.ch.append(l); A.so[l[0]] = dict(raide=raide, amorti=amorti, max=max, poids=poids)
        return l
    def tete(A, R, peint, dy=0., dz=0., menton=.10, haut=0., face=(2.3, None, None), n=30, m=20, **k):
        """Tête ovale sans nez ; menton : resserrement du bas."""
        R = V3(R); A.R = R; A.Hc = Hc = V3(0, A.ny + R[1] * .97 + dy, dz); A.tp = crane(Hc, R); f = lambda d: np.stack([(1 + .03 * np.exp(-((d[:, 1] + .22) / .35) ** 2)) * (1 - menton * np.maximum(-d[:, 1], 0) ** 2), np.where(d[:, 1] < 0, .97, 1. + haut), 1 - .05 * np.maximum(d[:, 2], 0) ** 4], 1)
        t = boule('tete', Hc, R, peint, 'tete', n=n, m=m, deforme=f, **k); t.face = (face[0], face[1] or Hc[1] + R[1], face[2] or R[1] * 2); A.M.append(t); return t
    def cou(A, r, peint, r2=None, **k): A.M.append(tuyau('cou', [(0, A.ny + .06, -.008), (0, A.sy - .05, -.012)], [(0, r, r * .96), (1, (r2 or r * 1.15), (r2 or r * 1.15) * .92)], peint, ['tete', 'cou', 'torse'], n=12, anneaux=5, **{'plume': .6, **k}))
    def calotte(A, peint, e=(1.09, 1.10, 1.12), front=.26, creux=.19, tempe=.35, dy=.010, dz=-.010, n=24, m=15, bande=.16, **k): return A.aj(boule('calotte', A.Hc + [0, dy, dz], A.R * V3(e), peint, 'tete', n=n, m=m, deforme=lambda d: 1 - creux * ss(0, bande, d[:, 2] - front - .66 * np.maximum(d[:, 1], 0) ** 1.4 + tempe * np.maximum(-d[:, 1], 0)), **k))
    def meche(A, nom, P, w, peint, ep=.38, n=11, os=0, i0=1, pere='tete', dehors=None, taille=(.24, .40), feuille='cheveux', dens=1.6, raide=120, amorti=8, max=.5, poids=1., **k):
        """Mèche massive ; os > 0 : elle devient souple (os répartis à partir du point i0)."""
        att = pere
        if os: l = A.chaine('ch_' + nom, pere, P[i0:], os, raide=raide, amorti=amorti, max=max, poids=poids); att = ('chaine', [pere, *l])
        m = meche(nom, P, w, ep, dehors or ('c', A.Hc - [0, .02, .02]), peint, att, taille, n=n, feuille=feuille, dens=dens, **k); A.M.append(m); return m
    def pans(A, nom, S, angles, ts, n, peres, suf=None, **k):
        """Chaînes d'os réparties sous une jupe ou un manteau : S(A, T) est la surface."""
        L = []
        for i, a in enumerate(angles): L += A.chaine(f'{nom}{i}_', peres(a) if callable(peres) else peres, [np.asarray(S(np.array(float(a)), np.array(float(t))), float) for t in ts], n, **k)
        return L
    def fin(A, nom, visage, encre='#1b1424', contour=None, **k): return A.s, A.M, dict(nom=nom, visage=visage, chaines=A.ch, souples=A.so, encre=encre, taille=round(A.H, 3), **({'contour': contour} if contour else {}), **k)
def cuisse(a):
    """Os qui porte un pan de jupe selon son angle (0 devant, 180 derrière)."""
    a = (a + 180) % 360 - 180; return 'bassin' if abs(a) > 128 or abs(a) < 8 else ('cuisse_G' if a > 0 else 'cuisse_D')
def etage(ys, *cols):
    """Profil interpolé (monotone)."""
    return lambda t: [_cub(np.asarray(t, float), np.array(ys, float), np.array(c, float)) for c in cols]
from trait import _cub
def bras_droits(A, haut=.040, bas=.012): a, b, w = A.P('bras_G'), A.P('avant_G'), A.P('main_G'); d = A.d; return [a - d * haut + [0, .004, 0], a, b, w + d * bas]
def pointe(A, nom, cles, peint, haut=.03, bas=0., x=0., n=12, anneaux=14, **k):
    """Jambe qui finit en pointe : cles = [(t, rx, rz)] de la hanche au sol."""
    h, g, an = A.P('cuisse_G'), A.P('jambe_G'), A.P('pied_G'); m = tuyau(nom, [h + [0, haut, 0], g + [x * .5, 0, 0], V3(an[0] + x, bas, an[2])], cles, peint, ['bassin', 'cuisse_G', 'jambe_G'], n=n, anneaux=anneaux, **{'net': .15, 'dur': .03, **k}); m.v[:, 0] = np.maximum(m.v[:, 0], .004); return m
def soulier(A, peint, haut=.16, L=.24, l=.042, pointu=1., tal=0., nom='soulier_G', r=None, ouvert=0., n=14, anneaux=14, **k):
    """Bottine ou soulier effilé ; tal : hauteur du talon."""
    an = A.P('pied_G'); o = V3(an[0] + .004, 0, an[2]); r = r or l * .92; t = nz(V3(.10 + ouvert, 0, 1)); m = tuyau(nom, [o + [0, haut, -.002], o + [0, .075 + tal, -.004], o + t * .030 + [0, .042 + tal * .85, 0], o + t * L * .42 + [0, .034 + tal * .30, 0], o + t * L * .70 + [0, .024, 0], o + t * L + [0, .012 + .01 * pointu, 0]], [(0, r, r * 1.04), (.20, r * .94, r * 1.02), (.38, l * .98, l * 1.02), (.58, l, l * .86), (.80, l * .86, l * .58), (.93, l * .50, l * .36), (1, l * lerp(.40, .06, pointu), l * lerp(.30, .10, pointu))], peint, ['jambe_G', 'pied_G', 'orteil_G'], n=n, anneaux=anneaux, net=.1, lisse_chemin=1, devant=(0, .5, 1), dur=.02, **k); m.v[:, 1] = np.maximum(m.v[:, 1], 0); return m
def griffes(A, col, ongle, k=1., r=.0105, doigts=((.31, 1.05), (.10, 1.25), (-.11, 1.18), (-.31, .92)), g=.55, brille=.6, lueur=0., plume=.75, paume=1., n=7, cote='G'):
    """Main à longs doigts : paume, quatre doigts, pouce, ongles pointus. Renvoie les morceaux du côté gauche."""
    mm = A.s.main * k; d = A.d; w = A.P('main_G'); no = V3(-math.sin(ANG), -math.cos(ANG), 0); ez = V3(0, 0, 1); M = [boule('paume_G', w + d * mm * .46 + no * .003, (mm * .20 * paume, mm * .60, mm * .42 * paume), col, 'main_G', n=12, m=8, rot=np.stack([no, -d, ez], 1), plume=plume)]
    def un(nom, A0, A1, A2, A3, r, o1, o2): return [tuyau(nom + '_G', [A0, (A0 + A1) / 2, A1, (A1 + A2) / 2, A2], [(0, r * 1.15, r * 1.15), (.28, r * .95, r * .95), (.5, r * 1.12, r * 1.12), (.78, r * .84, r * .84), (1, r * .76, r * .76)], col, [o1, o2], n=n, anneaux=6, net=0, plume=plume, dur=.012), tuyau('ongle_' + nom + '_G', [A2 - (A3 - A2) * .22, A2 + (A3 - A2) * .5, A3], [(0, r * .94, r * .94), (.45, r * .74, r * .74), (1, .0007, .0007)], ongle, o2, n=n, anneaux=4, net=0, lisse_chemin=1, plume=plume * .85, brille=brille, lueur=lueur)]
    for j, (o, l) in enumerate(doigts): A0 = w + d * mm * .72 + ez * o * mm * .9; A1 = w + d * mm * (.95 + l * .45) + ez * o * mm * 1.30 + no * mm * .10; A2 = w + d * mm * (.95 + l * .92) + ez * o * mm * 1.45 + no * mm * .32; M += un(f'doigt{j}', A0, A1, A2, A2 + d * mm * g + no * mm * g * .75, r, 'main_G', 'doigts_G')
    A0, A1, A2 = w + d * mm * .24 + ez * mm * .24, w + d * mm * .62 + ez * mm * .62 + no * mm * .06, w + d * mm * 1.05 + ez * mm * .80 + no * mm * .18; M += un('pouce', A0, A1, A2, A2 + nz(A2 - A1) * mm * g * .85 + no * mm * .1, r * 1.1, 'main_G', 'pouce_G'); return M
def corne(nom, P, r, peint, n=9, anneaux=12, os='tete', **k): return corde(nom, P, r, peint, os, n=n, anneaux=anneaux, **k)
def polaire(n, r, a0=0): return [(math.sin(math.radians(a0 + 360 * i / n)) * (r[i % len(r)] if np.ndim(r) else r), math.cos(math.radians(a0 + 360 * i / n)) * (r[i % len(r)] if np.ndim(r) else r)) for i in range(n)]
def cloche(y0, y1, rx, rz, forme=1.6, plis=12, amp=.014, dents=0, dh=.0, bas=None, dz=0., cote=None, net=1.):
    """Surface de jupe ou de basque : rx, rz = (haut, bas) ; dents : pointes de l'ourlet ; bas(A) : allongement selon l'angle ; dz : recul du bas."""
    def S(A_, T):
        A_, T = np.asarray(A_, float), np.asarray(T, float); q = np.radians(A_); e = 1 - np.maximum(1 - T, 0) ** forme + np.maximum(T - 1, 0); X = lerp(rx[0], rx[1], e); Z = lerp(rz[0], rz[1], e); on = tri(A_ * plis / 360. + .25); r = 1 + (on - .5) * 2 * amp * T / .2
        l = (y1 - y0) * T + (bas(A_) * T ** 1.5 if bas else 0) + (dh * (tri(A_ * dents / 360.) - .5) * T ** 5 if dents else 0); xs = np.sin(q); zc = np.cos(q)
        return np.stack([xs * X * r, y0 + l, zc * Z * r + dz * T ** 1.4], -1)
    return S
def tranchant(nom, P, l, ep, devant, peint, att, n=8, anneaux=14, sq=1.08, **k):
    """Lame à deux biseaux : l = demi-largeurs le long, ep = épaisseur relative, devant = direction du fil."""
    l = np.array(l, float); return tuyau(nom, P, [(t, max(w * ep, .0008), max(w, .0008)) for t, w in zip(np.linspace(0, 1, len(l)), l)], peint, att, n=n, anneaux=anneaux, devant=devant, sq=sq, lisse_chemin=1, **{'net': .1, **k})
def fil(nom, P, r, col, att, n=5, anneaux=None, **k): return tuyau(nom, P, [(0, r, r), (1, r, r)], col, att, n=n, anneaux=anneaux or max(4, len(P) * 3), lisse_chemin=1, **{'plume': .35, **k})
def helice(A, B, r, tours, n, a0=0., r2=None):
    """Enroulement autour du segment A → B."""
    A, B = V3(A), V3(B); T = nz(B - A); X = nz(np.cross(T, (0, 0, 1) if abs(T[2]) < .9 else (1, 0, 0))); Y = np.cross(T, X); u = np.linspace(0, 1, n); q = a0 + u * tours * 2 * np.pi; R = lerp(r, r if r2 is None else r2, u); return [A + (B - A) * t + X * math.cos(w) * k + Y * math.sin(w) * k for t, w, k in zip(u, q, R)]
