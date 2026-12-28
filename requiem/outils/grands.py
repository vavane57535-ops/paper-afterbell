"""Outils des grands démons (Miller, Alice vraie / finale, Bélier, Yiero) : agrandissement, griffes, bras en plus, yeux bombés, flammes."""
from patrons import *
from trait import _cub
def agrandis(s, M, E):
    """Tout est dessiné à taille humaine puis agrandi d'un coup : os, sommets, visage (les traits d'encre restent proportionnés)."""
    s.pos = [p * E for p in s.pos]; s.bout = [p * E for p in s.bout]
    for k in ('H', 'hh', 'ny', 'sy', 'hy', 'ep', 'ha', 'main', 'pied'): setattr(s, k, getattr(s, k) * E)
    s.P = {n: s.pos[i] for i, n in enumerate(s.n)}; s.B = {n: s.bout[i] for i, n in enumerate(s.n)}
    for m in M:
        m.v = m.v * E; m.dur *= E
        if getattr(m, 'face', False): m.face = (m.face[0], m.face[1] * E, m.face[2] * E)
    return s, M
def compte(M):
    d = {}
    for m in M: k = m.nom.rstrip('0123456789'); d[k] = d.get(k, 0) + len(m.f)
    return sorted(d.items(), key=lambda x: -x[1])
def deux(*L):
    o = []
    for m in L: o += [m, reflet(m)]
    return o
# ───────────── yeux ─────────────
def amande(w, h, q=.25, n=14, coin=.0):
    """Contour d'œil en amande ; q : coin extérieur relevé."""
    o = []
    for i in range(n): a = 2 * math.pi * i / n; x = math.cos(a); y = math.sin(a) * (1 - abs(x) ** 2.4 * .75); o.append((x * w, y * h + x * w * q * .5))
    return o
def peint_oeil(iris='#2f8bff', blanc='#eaf4ff', pup='#050a1e', trait='#0a0e22', vif='#ffffff', forme='fente', r=.30, coeur=None, lourd=.26):
    def f(c):
        c.fond(blanc); c.forme(cercle(.5, .53, r, 20, r * 1.25), iris, trait=0); c.ligne(cercle(.5, .53, r, 21, r * 1.25), 2.6, trait)
        if coeur: c.forme(cercle(.5, .60, r * .72, 16, r * .8), coeur)
        if forme == 'fente': c.forme([(.5, .53 - r * 1.05), (.5 + r * .26, .53), (.5, .53 + r * 1.05), (.5 - r * .26, .53)], pup, True)
        elif forme == 'barre': c.forme([(.5 - r * .8, .47), (.5 + r * .8, .47), (.5 + r * .8, .60), (.5 - r * .8, .60)], pup)
        elif forme == 'rond': c.forme(cercle(.5, .53, r * .42, 14, r * .5), pup)
        c.forme([(-.1, -.1), (1.1, -.1), (1.1, lourd - .06), (.72, lourd + .02), (.28, lourd + .02), (-.1, lourd - .06)], trait)
        if vif: c.forme(cercle(.41, .43, r * .22, 10, r * .25), vif)
    return f
def oeil3d(nom, c, dehors, w, h, peint, att, q=.2, haut=(0, 1, 0), bombe=.32, inc=0., lueur=.7, plume=1., n=14, **k):
    """Œil bombé posé sur une surface : c centre, dehors normale. ~4 n triangles."""
    Z = nz(V3(*dehors)); X = nz(np.cross(haut, Z)); Y = np.cross(Z, X); a = math.radians(inc); X, Y = X * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - X * math.sin(a); p = np.array(amande(w, h, q, n)); c = np.asarray(c, float); mn, mx = p.min(0), p.max(0); v, uv = [], []
    for e, z in ((1, -.25), (.86, .10), (.45, .30)): r = p * e; v.append(c + r[:, :1] * X + r[:, 1:] * Y + Z * z * bombe * 3 * h); g = (r - mn) / (mx - mn); uv.append(np.stack([g[:, 0], 1 - g[:, 1]], 1))
    v = np.vstack([*v, c + Z * .36 * bombe * 3 * h]); g = (np.zeros(2) - mn) / (mx - mn); uv = np.vstack([*uv, [g[0], 1 - g[1]]]); f = []
    for j in range(2):
        for i in range(n): A, B = j * n + i, j * n + (i + 1) % n; f += [(A, B, B + n), (A, B + n, A + n)]
    f += [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]; return oriente(Morceau(nom, v, f, None, uv, (.10, .07), peint, att, a=(0, 1), lueur=lueur, plume=plume, **k))
# ───────────── mains griffues ─────────────
def doigt(nom, A0, A1, A2, A3, r, col, ongle, att, attb, n=7, plume=.8, lueur=0., noeud=1.12, on=.92, anneaux=7, brille=.5):
    """Un doigt en deux phalanges puis une griffe effilée."""
    A0, A1, A2, A3 = [np.asarray(q, float) for q in (A0, A1, A2, A3)]; k = tuyau(nom, [A0, (A0 + A1) / 2, A1, (A1 + A2) / 2, A2], [(0, r * 1.15, r * 1.15), (.28, r * .84, r * .84), (.5, r * noeud, r * noeud), (.78, r * .76, r * .76), (1, r * .74, r * .74)], col, att, n=n, anneaux=anneaux, net=0, plume=plume, dur=.012, bouts=(False, True))
    B = A2 - (A3 - A2) * .22; ml = (B + A3) / 2 + nz(np.cross(np.cross(A2 - A1, A3 - A2) + 1e-9, A3 - A2)) * np.linalg.norm(A3 - A2) * .06; g = tuyau(nom + 'o', [B, ml, A3], [(0, r * on, r * on), (.4, r * on * .82, r * on * .82), (1, .0008, .0008)], ongle, attb, n=n, anneaux=4, net=0, plume=plume * .8, brille=brille, lueur=lueur, lisse_chemin=1, bouts=(False, False)); return [k, g]
def griffes(s, col, ongle, L=1., r=1., G=.5, n=7, plume=.8, lueur=0., ouvre=1., paume=1., anneaux=7, brille=.5, peint_paume=None):
    """Deux mains aux longs doigts griffus, sur les os communs."""
    w, d, mm = s.P['main_G'], s.d, s.main; ez = V3(0, 0, 1); no = V3(-math.sin(ANG), -math.cos(ANG), 0); M = []
    M.append(boule('paume_G', w + d * mm * .46 + no * .004, (mm * .19 * paume, mm * .58, mm * .37 * paume), peint_paume or col, 'main_G', n=14, m=9, rot=np.stack([no, -d, ez], 1), plume=plume))
    for j, (o, l, rr) in enumerate(((.31, 1.18, .094), (.105, 1.42, .102), (-.105, 1.34, .098), (-.31, 1.04, .088))):
        rr *= mm * r; A0 = w + d * mm * .74 + ez * o * mm * .95; A1 = w + d * mm * (.92 + l * .48 * L) + ez * o * mm * (1.0 + .50 * ouvre) + no * mm * (-.02); A2 = w + d * mm * (.92 + l * .96 * L) + ez * o * mm * (1.0 + .85 * ouvre) + no * mm * .26 * L; A3 = A2 + d * mm * .78 * G * l + no * mm * .62 * G + ez * o * mm * .3 * G; M += doigt(f'doigt{j}_G', A0, A1, A2, A3, rr, col, ongle, ['main_G', 'doigts_G'], 'doigts_G', n, plume, lueur, anneaux=anneaux, brille=brille)
    A0, A1, A2 = w + d * mm * .26 + ez * mm * .24, w + d * mm * .66 + ez * mm * .66 + no * mm * .06, w + d * mm * (.70 + .46 * L) + ez * mm * (.70 + .16 * ouvre) + no * mm * .18; A3 = A2 + nz(A2 - A1 + no * mm * .25) * mm * .85 * G; M += doigt('pouce_G', A0, A1, A2, A3, mm * .108 * r, col, ongle, ['main_G', 'pouce_G'], 'pouce_G', n, plume, lueur, anneaux=anneaux, brille=brille)
    return deux(*M)
def main_libre(nom, C, D, N, m, col, ongle, os_, L=1.3, G=.8, r=1., n=6, plume=1.5, lueur=.0, doigts=4, ouvre=1.3, anneaux=5, brille=.3):
    """Grande main rigide au bout d'un bras en plus. C poignet, D direction, N côté paume."""
    D = nz(V3(*D)); N = nz(V3(*N) - D * (D @ V3(*N))); Z = np.cross(D, N); M = [boule(nom + 'p', C + D * m * .42, (m * .22, m * .56, m * .38), col, os_, n=10, m=7, rot=np.stack([N, -D, Z], 1), plume=plume)]
    for j in range(doigts):
        o = (j - (doigts - 1) / 2) / max(1, doigts - 1) * .66; l = 1.25 - 1.1 * abs(o); A0 = C + D * m * .72 + Z * o * m; A1 = C + D * m * (.86 + l * .55 * L) + Z * o * m * (1 + .8 * ouvre) - N * m * .10; A2 = C + D * m * (.86 + l * 1.0 * L) + Z * o * m * (1 + 1.2 * ouvre) + N * m * .22 * L; A3 = A2 + (D * .8 + N * .75 + Z * o * .5) * m * G * l; M += doigt(f'{nom}{j}', A0, A1, A2, A3, m * .105 * r, col, ongle, os_, os_, n, plume, lueur, anneaux=anneaux, brille=brille)
    A0, A1 = C + D * m * .25 + Z * m * .25, C + D * m * .62 + Z * m * .78; A2 = C + D * m * (.72 + .4 * L) + Z * m * 1.0 + N * m * .15; A3 = A2 + (D * .7 + N * .6 + Z * .1) * m * G * .8; M += doigt(nom + 't', A0, A1, A2, A3, m * .115 * r, col, ongle, os_, os_, n, plume, lueur, anneaux=anneaux, brille=brille); return M
def coude(A, B, l1, l2, vers):
    """Position du coude entre l'épaule A et le poignet B, pliant du côté `vers`."""
    A, B = np.asarray(A, float), np.asarray(B, float); D = B - A; L = np.linalg.norm(D); u = D / L; a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0)); V_ = np.asarray(vers, float); V_ = nz(V_ - u * (V_ @ u)); return A + u * a + V_ * h
def bras_libre(s, nom, pere, A, K, W, D, N, r, m, peint, col, ongle, nos=(2, 2), n=8, anneaux=13, plume=1.6, lueur=0., noeud=1.35, main=None, feuille='bras_sup', dur=.05, g='', L=1.3, G=.8):
    """Bras supplémentaire : épaule A, coude K, poignet W ; os propres nom0…; renvoie (morceaux, noms d'os)."""
    A, K, W = [np.asarray(q, float) for q in (A, K, W)]; pts = [A + (K - A) * i / nos[0] for i in range(nos[0])] + [K + (W - K) * i / nos[1] for i in range(nos[1])] + [W]; l = []; p = pere
    for i in range(len(pts) - 1): o = f'{nom}{i}{g}'; s.os(o, p, pts[i], pts[i + 1]); p = o; l.append(o)
    o = f'{nom}{len(l)}{g}'; s.os(o, p, W, W + nz(D) * m * 1.6); l.append(o); a = np.linalg.norm(K - A) / (np.linalg.norm(K - A) + np.linalg.norm(W - K)); M = [tuyau(nom + 'b' + g, [A, K, W + nz(D) * m * .2], [(0, r * 1.5, r * 1.5), (a * .35, r * 1.12, r * 1.12), (a * .82, r * .82, r * .82), (a, r * noeud, r * noeud), (a + (1 - a) * .22, r * .95, r * .95), (a + (1 - a) * .55, r * .78, r * .78), (.95, r * .60, r * .60), (1, r * .66, r * .66)], peint, [pere, *l], n=n, anneaux=anneaux, net=.1, plume=plume, feuille=feuille, dur=dur, bouts=(True, True))]; M += main_libre(nom + 'm' + g, W, D, N, m, col, ongle, l[-1], n=max(5, n - 2), plume=plume, lueur=lueur, **{'L': L, 'G': G, **(main or {})}); return M, l
# ───────────── flammes ─────────────
def peint_flamme(bord='#1b3fd0', milieu='#3f95ff', coeur='#dff4ff', trait='#0b1a66'):
    def f(c):
        c.fond(bord); n = 6
        def dents(b, h, k): return [(a, b + (h if i % 2 else 0) + .03 * ((i * k) % 3)) for i, a in enumerate(range(-190, 191, 190 // n))]
        c.forme([*dents(.26, .16, 2), (190, 1.1), (-190, 1.1)], milieu); c.forme([*dents(.56, .15, 3), (190, 1.1), (-190, 1.1)], coeur)
    return f
def flamme(nom, P, r, peint, att, n=8, anneaux=9, lueur=.75, plume=1., brille=0., devant=(0, 0, 1), aplati=.8, feuille='flamme', **k):
    """Langue de feu : P de la base au bout ; bulbe en bas, pointe effilée. Le dessin a t = 1 à la base."""
    P = np.asarray(P, float)[::-1]; return tuyau(nom, P, [(0, .001, .001), (.25, r * .30, r * .30 * aplati), (.55, r * .72, r * .72 * aplati), (.80, r, r * aplati), (.93, r * .80, r * .80 * aplati), (1, r * .25, r * .25 * aplati)], peint, att, n=n, anneaux=anneaux, net=0, lisse_chemin=1, devant=devant, lueur=lueur, plume=plume, feuille=feuille, bouts=(False, True), brille=brille, **k)
# ───────────── tentacules, mèches, chaînes ─────────────
def onde(P, n=40): return spline(np.asarray(P, float), n)
def spirale(P, c, r, a0, tours, n=9, serre=.72, dz=.05): return list(P) + [(c[0] + math.cos(a0 + tours * 2 * math.pi * i / n) * r * (1 - serre * i / n), c[1] + math.sin(a0 + tours * 2 * math.pi * i / n) * r * (1 - serre * i / n), c[2] + dz * i / n) for i in range(n + 1)]
class Souples:
    """Registre des chaînes physiques."""
    def __init__(o, s): o.s, o.ch, o.so = s, [], {}
    def chaine(o, nom, pere, pts, n, raide=70, amorti=6, max=.5, poids=1., suf=''): l = chaine_os(o.s, nom, pere, pts, n, suf); return o.ajoute(l, raide, amorti, max, poids)
    def ajoute(o, l, raide=70, amorti=6, max=.5, poids=1.): o.ch.append(l); o.so[l[0]] = dict(raide=raide, amorti=amorti, max=max, poids=poids); return l
