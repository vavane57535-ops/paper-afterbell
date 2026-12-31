"""Sons et musiques de la cassette 02 (le bal). La valse est écrite pour le jeu : aucune mélodie existante.
python outils/sons_bal.py [nom…] : fabrique ces sons, puis met à jour res/sons.json et js/credits.js sans toucher aux autres.
Sa signature tient en deux notes : la, puis ré dièse en dessous (un triton qui tombe), et le mi qui console. Alice, la fête et la poursuite la partagent."""
import functools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import sons_liste as LI
import sons_synthese as Y
from sons_liste import K, E, Z, M, S, R1, RP, MB, CR, C2, RB, SF, I, U
from sons_synthese import SR, T, son, passe, masque, bruit, bande, bas, lent, norme, norme_e, choeur, scie, cloches_eq, sature, modes, reponse, salle, glotte, formants, lame_mus, boum
def hz(m): return 440 * 2 ** ((m - 69) / 12)
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def lit(txt):  # « A5:2 D#5:1 | E5:3 » → (temps, note, durée), trois temps par mesure
    o = []
    for m, x in enumerate(txt.split('|')):
        q = m * 3.
        for w in x.split():
            n, d = w.split(':'); d = float(d)
            if n != '-': o.append((q, NOTE[n[0]] + ('#' in n) - ('b' in n[1:]) + 12 * (int(n[-1]) + 1), d))
            q += d
        assert abs(q - m * 3 - 3) < 1e-6, (m, x)
    return o
# ── la partition. Basse, puis les deux notes de l'accord sur les temps 2 et 3
THEME = 'A5:2 D#5:1|E5:3|G5:2 C#5:1|D5:3|F5:2 B4:1|C5:2 E5:1|A4:1 C5:1 F5:1|E5:3|A5:2 D#5:1|E5:2 G#5:1|C6:2 F#5:1|G5:3|A5:1 F5:1 D5:1|B4:2 G#4:1|A4:3|-:1 E5:1 G#5:1'
H_THEME = [(45, 60, 64), (40, 60, 64), (49, 57, 64), (50, 57, 65), (43, 59, 65), (48, 55, 64), (41, 57, 60), (40, 56, 62), (45, 60, 64), (44, 59, 62), (42, 57, 60), (43, 60, 64), (50, 57, 65), (40, 56, 62), (45, 60, 64), (40, 56, 59)]
MILIEU = 'C5:1 F5:1 A5:1|A5:2 G5:1|E5:1 G5:1 C6:1|B5:3|C6:2 A5:1|B5:1 G5:1 F5:1|E5:2 D#5:1|E5:1 C#5:2|F5:2 E5:1|D5:1 F5:1 B5:1|A5:2 E5:1|D#5:3|D5:1 F5:1 A5:1|G#5:2 B5:1|E6:3|D6:1 B5:1 G#5:1'
H_MILIEU = [(41, 57, 60), (48, 57, 65), (48, 55, 64), (43, 60, 64), (50, 57, 65), (43, 59, 65), (48, 55, 64), (45, 55, 61), (50, 57, 65), (47, 62, 65), (40, 60, 64), (41, 57, 63), (47, 57, 62), (40, 56, 62), (40, 59, 62), (44, 59, 62)]
FIN = 'A5:2 D#5:1|E5:3|G5:2 C#5:1|D5:3|F5:2 B4:1|C5:2 E5:1|A4:1 C5:1 F5:1|E5:3|A5:2 D#5:1|E5:3|C6:2 F#5:1|G5:3|Bb5:1 F5:1 D5:1|D5:2 G#4:1|A4:2 D#5:1|E5:2 G#5:1'
H_FIN = [(45, 60, 64), (45, 60, 63), (45, 57, 64), (45, 57, 65), (45, 59, 65), (45, 55, 64), (41, 57, 60), (40, 56, 62), (45, 60, 64), (45, 59, 65), (42, 57, 60), (43, 60, 64), (46, 58, 62), (40, 56, 62), (45, 60, 64), (40, 56, 59)]
FETE = 'A5:2 D#5:1|E5:3|G5:2 C#5:1|D5:3|F#5:2 A#4:1|B4:3|E5:1 F#5:1 G#5:1|E5:3|A5:2 D#5:1|E5:2 A5:1|D6:2 A5:1|C#6:3|B5:1 F#5:1 D5:1|B4:2 G#4:1|A4:1 C#5:1 E5:1|A5:1 E5:1 G#5:1'
H_FETE = [(45, 61, 64), (40, 61, 64), (45, 61, 67), (50, 57, 66), (42, 58, 64), (47, 62, 66), (40, 56, 62), (45, 61, 64), (45, 61, 64), (42, 57, 61), (50, 57, 66), (49, 57, 64), (47, 62, 66), (40, 56, 62), (45, 61, 64), (40, 56, 62)]
FETE_B = 'F#5:1 A5:1 D6:1|D6:2 C#6:1|E5:1 A5:1 C#6:1|B5:1 A5:2|F#5:1 B5:1 D6:1|C#6:2 A#5:1|B5:3|G#5:1 B5:1 E6:1|D6:1 C#6:1 B5:1|C#6:2 A5:1|B5:1 A5:1 F#5:1|E5:3|A5:2 F#5:1|E5:2 C#5:1|B4:1 C#5:1 D5:1|E5:1 F#5:1 G#5:1'
H_FETE_B = [(50, 57, 66), (45, 57, 66), (45, 61, 64), (40, 61, 64), (47, 62, 66), (42, 58, 64), (47, 62, 66), (40, 56, 62), (50, 57, 66), (49, 57, 64), (47, 62, 66), (40, 56, 62), (51, 57, 60), (40, 61, 64), (40, 56, 62), (40, 56, 62)]
# ── les instruments
FAUX = {}
def faux(k):  # chaque lame du peigne a son défaut, toujours le même ; le ré dièse est la plus fausse
    if k not in FAUX: FAUX[k] = float(np.clip(np.random.default_rng(k * 31).normal(0, 9), -17, 17)) - (24 if k % 12 == 3 else 0)
    return FAUX[k] / 100
def lame(r, k, v=1., l=3.4, dec=0.): return lame_mus(r, hz(k + faux(k) + dec), l, .55 + .45 * v) * v
def lame_cassee(r, v=1.):  # la goupille passe sur une lame cassée : un petit choc sourd, aucune note
    return modes(r, .16, [310, 742, 1660, 3900], [.05, .035, .02, .01], [1, .6, .4, .25]) * v
def corde_papier(r, k, d, v=1., att=.14, rel=.45, vib=.10, frotte=.22, trem=0., voix=3):  # un archet sur du papier tendu : corps mince, frottement qui froisse
    n = int((d + rel) * SR); t = np.arange(n) / SR; fr = hz(k) * 2 ** ((vib * np.sin(2 * np.pi * r.uniform(4.7, 5.4) * t + r.uniform(0, 6)) * np.clip((t - .25) / .5, 0, 1) + .05 * lent(r, n, 2.) - .35 * np.exp(-t / .05)) / 12)
    s = norme_e(passe(choeur(r, fr, voix, 9, 1.), 170, 3400, 1)); a = passe(r.standard_normal(n), 1300, 7000) * (.35 + .65 * np.abs(scie(fr))) * (1 + .6 * lent(r, n, 26)).clip(.1); e = np.minimum(1, t / att) ** 1.3 * np.where(t > d, np.exp(-(t - d) / (rel * .28)), 1) * np.minimum(1, (n - np.arange(n)) / 600)
    if trem: e = e * (1 - trem * (.5 + .5 * np.sin(2 * np.pi * 8 * t)))
    return (s + frotte * norme_e(a)) * e * v * .3
def pince(r, k, v=1., l=1.5):  # basse pincée, ronde et courte
    t = T(l); f = hz(k); return sum(g * np.sin(2 * np.pi * f * h * t * (1 + .0004 * h * h)) * np.exp(-t / (.42 / h ** .7)) for h, g in ((1, 1), (2, .6), (3, .28), (4, .13), (5, .07))) * np.minimum(1, t / .004) * np.minimum(1, (l - t) / .1) * v
def anche(r, k, d, v=1., att=.03, rel=.09, trem=14.):  # accordéon : trois rangs d'anches qui battent, le soufflet pousse chaque note
    n = int((d + rel) * SR); t = np.arange(n) / SR; o = np.zeros(n)
    for c, g in ((0, 1), (trem, .8), (-trem * .8, .7)): p = (np.cumsum(np.full(n, hz(k) * 2 ** (c / 1200))) / SR + r.random()); f = hz(k) * 2 ** (c / 1200) + np.zeros(n); o += g * (scie(f, r.random()) - .75 * scie(f, r.random()))
    return norme_e(passe(o, 200, 4600, 1)) * np.minimum(1, t / att) * np.where(t > d, np.exp(-(t - d) / (rel * .3)), 1) * (1 - .25 * np.clip(t / max(d, .1), 0, 1)) * np.minimum(1, (n - np.arange(n)) / 400) * v * .3
def tuba(r, k, d=.3, v=1.):
    n = int((d + .12) * SR); t = np.arange(n) / SR; f = hz(k) * (1 - .03 * np.exp(-t / .02)); p = 2 * np.pi * np.cumsum(f) / SR; e = np.minimum(1, t / .018) * np.where(t > d, np.exp(-(t - d) / .035), 1); return sum(np.sin(p * h) * g * e ** (1 + .3 * h) for h, g in ((1, 1), (2, .7), (3, .42), (4, .24), (5, .13), (6, .07))) * v * .6
class Piste:  # une boucle exacte : ce qui dépasse de la fin retombe au début
    def __init__(s, d): s.n = int(round(d * SR)); s.x = np.zeros((s.n, 2))
    def pose(s, t, a, g=1., pan=0.):
        i = int(round(t * SR)) % s.n; a = np.asarray(a, 'f8')
        while len(a): m = min(len(a), s.n - i); s.x[i:i + m, 0] += a[:m] * g * np.cos((pan + 1) * np.pi / 4) * 1.414; s.x[i:i + m, 1] += a[:m] * g * np.sin((pan + 1) * np.pi / 4) * 1.414; a = a[m:]; i = 0
    def salle(s, dur=1.6, part=.25, clair=.4, taille=.6): s.x = s.x + part * np.stack([tourne(s.x[:, k], reponse(dur, clair, taille, 5 + k)) for k in (0, 1)], 1); return s
def tourne(x, h): n = len(x); return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h, n), n)  # convolution circulaire : la salle aussi fait le tour
def filtre(x, g):  # filtre fixe et circulaire : g(f) → gain
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x, axis=0) * (g(f)[:, None] if x.ndim > 1 else g(f)), len(x), axis=0)
def hp(f0, o=2): return lambda f: 1 / np.sqrt(1 + (f0 / np.maximum(f, .01)) ** (2 * o))
def lp(f0, o=2): return lambda f: 1 / np.sqrt(1 + (f / f0) ** (2 * o))
def cloche_g(f0, q, db): return lambda f: 10 ** (db / 20 * np.exp(-.5 * (np.log2(np.maximum(f, 5) / f0) * q) ** 2))
def pleure(x, L):  # le plateau tourne un peu mal : la hauteur ondule à chaque tour (1,8 s) et dérive très lentement
    n = len(x); i = np.arange(n); p = 2 * np.pi * i / n; tours = round(L / 1.8); cents = lambda c, h: c * np.log(2) / 1200 * n / (2 * np.pi * h); j = (i + cents(4.5, tours) * np.sin(tours * p) + cents(5, 3) * np.sin(3 * p + 1) + cents(5, 7) * np.sin(7 * p + 2.2) + cents(3, 17) * np.sin(17 * p + .4)) % n; a = j.astype(int); b = (a + 1) % n; w = (j % 1)[:, None]; return x[a] * (1 - w) + x[b] * w
def poussiere(r, n, dens=5., force_=1.):  # petits grains du disque, rares
    o = np.zeros(n + SR)
    for t in np.sort(r.integers(0, n, int(n / SR * dens))): m = int(.004 * SR); o[t:t + m] += np.sin(2 * np.pi * r.uniform(1400, 4200) * np.arange(m) / SR) * np.exp(-np.arange(m) / (.0009 * SR)) * min(1.3, r.pareto(2.6) * .25 + .05) * force_
    o[:SR] += o[n:]; return o[:n]
# ── la valse d'Alice : 64 mesures d'une seconde et demie. Quatre visages : seule, à deux, le souvenir, la boîte cassée
B = .5; MES = 1.5
@functools.lru_cache(1)
def valse():
    r = np.random.default_rng(1031); L = 96.; P = Piste(L); C = Piste(L); G = Piste(L)  # boîte, cordes, basses
    q0 = lambda s, q: s * 16 * MES + q * B
    def chante(s, txt, v=1., oct_=0, dec=0., pan=.08, saute=(), hasard=.012):
        for i, (q, k, d) in enumerate(lit(txt)):
            t = q0(s, q) + abs(r.normal(0, hasard)) + (.02 if q % 3 else 0)
            if i in saute: P.pose(t, lame_cassee(r), .5 * v, pan); continue
            P.pose(t, lame(r, k + oct_, r.uniform(.86, 1) * (1 if q % 3 == 0 else .86), 3.4, dec), v, pan)
    def pompe(s, H, vb=.6, va=.2, cor=0, trou=()):
        for m, (b, x, y) in enumerate(H):
            G.pose(q0(s, 3 * m), pince(r, b, 1), vb * r.uniform(.9, 1), -.1)
            if m in trou: continue
            for j in (1, 2):
                t = q0(s, 3 * m + j) + r.uniform(0, .012)
                if cor: C.pose(t - .02, corde_papier(r, x, .16, 1, .03, .2, 0, .3, voix=2), cor * (1, .8)[j - 1], -.35); C.pose(t - .02, corde_papier(r, y, .16, 1, .03, .2, 0, .3, voix=2), cor * (1, .8)[j - 1], .3)
                P.pose(t, lame(r, x, .6, 1.8), va * (1, .82)[j - 1], -.3); P.pose(t + .008, lame(r, y, .6, 1.8), va * (1, .82)[j - 1], -.15)
    def repond(s, L_, v=.34):  # la boîte se répond à elle-même pendant les longues tenues
        for m, txt in L_:
            for q, k, d in lit(txt): P.pose(q0(s, 3 * m + q) + r.uniform(0, .015), lame(r, k, .7, 2.4), v, .42)
    def tapis_(s, H, v=.18, de=0, a=16, trem=0., sale=()):  # accords tenus, un souffle par mesure
        for m in range(de, a):
            b, x, y = H[m]
            for k, p in ((x, -.45), (y, .45), (b + 12, 0)): C.pose(q0(s, 3 * m) - .12, corde_papier(r, k, 1.45, 1, .4, .7, .08, .2, trem), v * (.7 if k == b + 12 else 1), p)
            if m in sale: C.pose(q0(s, 3 * m) - .1, corde_papier(r, y + 1, 1.4, 1, .7, .8, .1, .3, trem), v * .55, .6)
    # 1. la boîte à musique toute seule ; les cordes n'arrivent qu'à la neuvième mesure
    chante(0, THEME, .8); pompe(0, H_THEME, .42, .17); repond(0, ((1, '-:1 C5:1 A4:1'), (3, '-:1 F5:.5 E5:.5 A4:1'), (7, '-:1 D5:1 G#4:1'), (11, '-:1 E5:.5 G5:.5 C6:1'), (14, '-:1 E5:.5 C5:.5 A4:1'))); tapis_(0, H_THEME, .10, 8)
    # 2. à deux : les cordes chantent une octave plus bas, la boîte tourne autour
    for q, k, d in lit(THEME): C.pose(q0(1, q) - .08, corde_papier(r, k - 12, d * B * .96, 1, .1, .35, .14, .24, voix=4), .5, -.08)
    pompe(1, H_THEME, .6, .10, .15); tapis_(1, H_THEME, .11)
    for m, (b, x, y) in enumerate(H_THEME):
        A_ = sorted({x + 12, y + 12, (b % 12) + 72, x + 24}); F = (0, 1, 2, 3, 2, 1) if m % 4 != 3 else (3, 2, 1, 2, 1, 0)
        for j, i in enumerate(F):
            if (m, j) not in ((3, 4), (6, 0), (11, 5), (14, 3)): P.pose(q0(1, 3 * m + j * .5) + r.uniform(0, .014), lame(r, A_[i % len(A_)], .55 if j else .75, 2.2), .24, .3)
    repond(1, ((1, '-:1 A5:1 D#5:1'), (7, '-:1 A5:1 D#5:1')), .42)  # les deux notes, comme un écho
    # 3. le souvenir : le seul moment tendre
    chante(2, MILIEU, .74); pompe(2, H_MILIEU, .62, .12, .13); tapis_(2, H_MILIEU, .13)
    for m, k, d in ((0, 65, 3), (1, 64, 3), (2, 67, 3), (3, 71, 3), (4, 69, 3), (5, 67, 2), (6, 67, 2), (7, 64, 3), (8, 62, 3), (9, 65, 3), (10, 64, 3), (11, 63, 3), (12, 65, 3), (13, 64, 3), (14, 68, 3), (15, 64, 2)): C.pose(q0(2, 3 * m) - .1, corde_papier(r, k, d * B * .97, 1, .16, .5, .15, .2, voix=4), .36, -.2)
    repond(2, ((3, '-:1 G5:.5 E5:.5 D5:1'), (11, '-:1 A5:1 D#5:1'), (14, '-:1 B5:.5 G#5:.5 E5:1')), .32)
    # 4. la boîte cassée : des lames manquent, une seconde boîte plus basse la suit d'un temps, la basse ne bouge plus
    chante(3, FIN, .8, 0, 0, .1, (5, 9, 13, 19), .03); pompe(3, H_FIN, .7, .13, 0, (5, 9, 14)); tapis_(3, H_FIN, .10, 0, 16, .5, (1, 4, 7, 9, 13, 15))
    for i, (q, k, d) in enumerate(lit(FIN)):
        if q < 42 and i % 5 != 3: P.pose(q0(3, q + 1) + .03, lame(r, k - 12, .7, 3., -.42), .27, -.55)
    for m in (0, 4, 8, 12): C.pose(q0(3, 3 * m) - .3, corde_papier(r, 33 if m != 12 else 34, 5.6, 1, 1.2, 1.4, .05, .35, voix=4), .30, 0)
    box = filtre(P.x, lambda f: hp(230, 1)(f) * cloche_g(1150, 1.4, 3)(f) * cloche_g(3300, 1.2, -3)(f)); cor = filtre(C.x, lambda f: hp(120, 1)(f) * lp(3600, 1)(f) * cloche_g(520, 1.3, 2)(f)); gr = filtre(G.x, lambda f: hp(52)(f) * lp(1500, 1)(f))
    P.x = .52 * box + cor * .9 + .55 * gr; P.salle(1.7, .3, .4, .7); x = pleure(P.x, L); tic = Piste(L)
    for i in range(64 * 6): tic.pose(i * .25 + r.uniform(0, .006), modes(r, .03, [2300 * r.uniform(.97, 1.03), 4100, 760], [.012, .006, .02], [1, .5, .5]), (.016, .009)[i % 2] * r.uniform(.6, 1.2), .2)  # le ressort
    return x / x.std() * .1 + tic.x * .5 + .05 * poussiere(r, P.n, 4.)[:, None]
# ── la fête : la même mélodie, en majeur, une mesure par seconde. Sono d'école, accordéon, tuba, batterie de carton
@functools.lru_cache(1)
def fete():
    r = np.random.default_rng(311); L = 64.; b = 1 / 3; A, D, T_ = Piste(L), Piste(L), Piste(L); q0 = lambda s, q: s * 16 + q * b
    caisse = lambda v: (passe(r.standard_normal(4800), 900, 8000) * np.exp(-np.arange(4800) / 900) * .5 + .3 * modes(r, .1, [190, 330], [.05, .04], [1, .6])) * v
    char = lambda v: passe(r.standard_normal(2600), 6500, 15000) * np.exp(-np.arange(2600) / 420) * v
    tambourin = lambda v: sum(passe(r.standard_normal(3600), f, f * 1.25) for f in (5200, 7400, 9800)) * np.exp(-np.arange(3600) / 700) * v
    claque = lambda v: sum(np.pad(passe(r.standard_normal(1900), 850, 3600) * np.exp(-np.arange(1900) / 260), (z, 700 - z)) for z in r.integers(0, 700, 5)) * v * .4
    grosse = lambda v: boum(r, .3, (105, 52), .09, .3, .2, .1) * v
    def orchestre(s, txt, H, chef, v=1., mains=0, glock=0., contre=0):
        N = lit(txt)
        for q, k, d in N:
            t = q0(s, q) + r.uniform(0, .008); d_ = d * b * (.94 if d > 1 else .78)
            if chef == 'anche': A.pose(t, anche(r, k, d_, 1), .52 * v, .12); A.pose(t, anche(r, k - 12, d_, 1), .20 * v, .12)
            else: A.pose(t, sifflet(r, k, d_), .6 * v, .2)
            if glock: A.pose(t, lame(r, k + 12, .8, 1.6), glock, -.3)
        for m, (bb, x, y) in enumerate(H):
            T_.pose(q0(s, 3 * m), tuba(r, bb, .25), .62); vite = m % 4 == 3
            if vite: T_.pose(q0(s, 3 * m + 2), tuba(r, bb + 7 if bb < 44 else bb - 5, .18), .4)
            D.pose(q0(s, 3 * m), grosse(1), .5)
            for j in (1, 2): t = q0(s, 3 * m + j); A.pose(t, anche(r, x, .13, 1), .2, -.35); A.pose(t, anche(r, y, .13, 1), .2, -.35); D.pose(t, caisse(1), .19 * (1, .85)[j - 1], .1); mains and D.pose(t, claque(1), .5 * mains, r.uniform(-.5, .5))
            for j in range(6): D.pose(q0(s, 3 * m + j * .5 + (.09 if j % 2 else 0)), char(1), (.05, .02)[j % 2], .35)
            D.pose(q0(s, 3 * m), tambourin(1), .10, -.4)
            if contre:
                for j, k in enumerate((x + 12, y + 12, x + 12) if m % 2 else (y + 12, x + 12, y + 12)): A.pose(q0(s, 3 * m + j), anche(r, k, .2, 1, .02, .08, 7), .11, -.5)
            if m == 15:
                for j in range(6): D.pose(q0(s, 45 + j * .5), caisse(1), .09 + .03 * j, .1)
    def sifflet(r, k, d):  # flûte de carnaval
        n = int((d + .1) * SR); t = np.arange(n) / SR; f = hz(k) * 2 ** (.18 * np.sin(2 * np.pi * 5.6 * t) * np.clip(t / .2, 0, 1) / 12 - .06 * np.exp(-t / .03)); p = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(p) + .3 * np.sin(2 * p) + .12 * np.sin(3 * p) + .12 * norme_e(passe(r.standard_normal(n), 1500, 6000))) * np.minimum(1, t / .03) * np.where(t > d, np.exp(-(t - d) / .025), 1) * .3
    orchestre(0, FETE, H_FETE, 'anche'); orchestre(1, FETE, H_FETE, 'sifflet', .9, 0, .16, 1); orchestre(2, FETE_B, H_FETE_B, 'anche', .95, 0, .10); orchestre(3, FETE, H_FETE, 'anche', 1, 1, .24, 1)
    x = .5 * A.x + .62 * filtre(T_.x, hp(55)) + D.x * .55; x = filtre(x, lambda f: hp(75)(f) * lp(8500, 1)(f) * cloche_g(1600, 1.2, 2)(f)); x = np.tanh(x / x.std() * .32) ; A.x = x; A.salle(1.3, .24, .45, .8); return A.x / A.x.std() * .1
def ralentit(X, de, l, v, stereo=True):  # lit la boucle X à la vitesse v(t) : le plateau freine ou démarre
    n = int(l * SR); j = (de * SR + np.cumsum(v(np.arange(n) / SR))) % len(X); a = j.astype(int); w = (j % 1)[:, None]; return X[a] * (1 - w) + X[(a + 1) % len(X)] * w
def boucle(x):  # prépare une boucle exacte pour « tour » : débordement fondu, replié par sons.py, aucune couture même après les filtres
    n = len(x); k = SR // 4; w = np.sin(np.linspace(0, np.pi / 2, k)) ** 2; a = np.concatenate([x, x[:k]]); w_ = np.ones(len(a)); w_[:k] = w; w_[-k:] = 1 - w; return np.concatenate([a * (w_[:, None] if x.ndim > 1 else w_), np.zeros((SR // 4, *x.shape[1:]))])
def bras(r, l=.3):  # le bras qui retombe : plastique et ressort
    t = T(l); return norme(modes(r, l, [240, 590, 1320, 2700, 5100], [.09, .06, .035, .02, .01], [1, .8, .6, .4, .3]) + .6 * passe(r.standard_normal(len(t)), 900, 6000) * np.exp(-t / .006))
def frein(t, d=1.36, reste=.16): return reste + (1 - reste) * np.maximum(0, 1 - (t / d) ** 1.7)
@son
def b_fete(r): return boucle(fete())
@son
def b_fete_loin(r):
    x = fete().mean(1); n = len(x); y = tourne(x, reponse(2.4, .2, .9, 9)); y = x / x.std() * .4 + y / y.std(); f = foule(np.random.default_rng(4), 64., 14); return boucle(filtre(y / y.std() + .42 * f.mean(1) / f.std(), lambda q: hp(48, 1)(q) * lp(640, 2)(q) * cloche_g(95, 1.5, 4)(q)))
@son
def b_coupe(r, qui='valse', de=12.):
    x = ralentit(valse() if qui == 'valse' else fete(), de, 1.5, frein); x = x / x[:SR // 2].std() * .2; n = len(x); c = int(1.385 * SR); x[c:] *= np.exp(-np.arange(n - c) / 60)[:, None]; k = bras(r, .11)[:, None]; x[c:c + len(k)] += .34 * k[:n - c]; return x
@son
def b_relance(r, l=2.7, cale=2.52):  # bouton, moteur, aiguille, puis la valse prend sa vitesse ; à « cale » elle passe juste là où sa boucle commence, le reste sert au fondu
    n = int(l * SR); t = np.arange(n) / SR; v = np.interp(t, [0, .55, 1.0, 1.6, 1.9, 2.15, l], [.0, .12, .5, .95, 1.03, 1., 1.]); X = valse(); de = len(X) / SR - v[:int(cale * SR)].sum() / SR; x = ralentit(X, de, l, lambda _: v); x = x / x[-SR // 2:].std() * .2 * np.clip((t - .5) / .06, 0, 1)[:, None]; o = np.zeros(n + SR)
    Y.ajoute(o, .0, bras(r, .2), .8); Y.ajoute(o, .5, modes(r, .12, [130, 420, 2100], [.08, .03, .01], [1, .5, .4]), .5); o = o[:n]; o += .035 * norme_e(passe(scie(49 * np.maximum(v, .05)), 60, 600)) * np.minimum(1, t / .2) * np.clip((l - t) / 1.2, 0, 1) + .05 * norme_e(passe(r.standard_normal(n), 900, 6000)) * np.exp(-np.maximum(0, t - .5) / .35) * (t > .5); return x + o[:, None]
# ── les fenêtres rouges : la valse au ralenti, énorme
# ── fonds
@son
def b_chambre(r, l=24.):  # sa chambre : l'air d'une cave, et une boîte à musique presque arrêtée qui cherche encore ses notes
    n = int((l + 2) * SR); P = Piste(l); a = norme_e(Y.piece(r, l + 2, 96, 520, 3)); k = 2 * SR; w = np.linspace(0, np.pi / 2, k); m = a[:n - k].copy(); m[:k] = a[:k] * np.sin(w) + a[n - k:] * np.cos(w); P.x += .032 * m[:P.n, None]
    for t, q in ((1.5, 81), (3.4, 75), (5.1, 76), (10.2, 79), (12.4, 73), (14.3, 74), (18.5, 69), (20.3, 75)): P.pose(t, lame(r, q, .6, 3.4, -.2), .30, r.uniform(-.4, .4)); P.pose(t - .12, lame_cassee(r), .05, .1)
    P.salle(2.4, .5, .3, .5); return boucle(P.x)
@son
def b_silence(r, l=12.):  # la musique s'est tue : trois tons si hauts et si proches qu'on croit les imaginer, et le sang dans les oreilles
    n = int(l * SR); t = np.arange(n) / SR; o = np.zeros(n)
    for f, g in ((2637, .5), (2637.5, .45), (2789.75, .3), (1318.25, .25), (3951, .12)): f = round(f * l) / l; o += g * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * (.6 + .4 * np.sin(2 * np.pi * r.integers(1, 4) * t / l + r.uniform(0, 6)))
    z = filtre(r.standard_normal(n), lambda f: np.exp(-.5 * (np.log2(np.maximum(f, 5) / 62) / .5) ** 2)); a = filtre(r.standard_normal(n), lambda f: np.exp(-.5 * (np.log2(np.maximum(f, 5) / 480) / .9) ** 2)); g = .55 + .45 * np.sin(2 * np.pi * 8 * t / l) ** 2; return boucle(.10 * o + 1.1 * norme_e(z) * g + .10 * norme_e(a))
# ── la foule
@functools.lru_cache(2)
def _voix(g, l, n): r = np.random.default_rng(g); return Y.brouhaha(r, l, n, .35, (150, 330), 4.9, .05)
def foule(r, l, n=14):  # une boucle de voix d'élèves, deux oreilles différentes
    k = 2 * SR; w = np.linspace(0, np.pi / 2, k); o = []
    for j in (0, 1): a = norme_e(_voix(40 + j, 26., n)); m = a[:len(a) - k].copy(); m[:k] = a[:k] * np.sin(w) + a[-k:] * np.cos(w); m = np.tile(m, int(np.ceil(l * SR / len(m)))) if l > 24 else m; o.append(m[:int(l * SR)])
    x = np.stack(o, 1)
    if l > 24: y = x[int(-k):].copy(); x[-k:] = y * np.cos(w)[:, None] + np.stack([norme_e(_voix(40 + j, 26., n))[24 * SR - k:24 * SR] for j in (0, 1)], 1) * np.sin(w)[:, None]  # 64 s n'est pas un multiple de 24
    return x
@son
def b_foule(r, l=24.):
    x = foule(r, l); P = Piste(l); P.x = x * .1
    for _ in range(150): P.pose(r.uniform(0, l), passe(r.standard_normal(4000), 90, r.uniform(400, 1100)) * np.exp(-np.arange(4000) / 500), r.uniform(.05, .16), r.uniform(-.8, .8))  # des semelles sur le parquet
    P.salle(1.5, .3, .4, .8); return boucle(P.x)
# ── Alice
@son
def b_deux(r, l=2.6): o = np.zeros(int(l * SR)); Y.ajoute(o, 0, lame(r, 81, 1), 1); Y.ajoute(o, .75, lame(r, 75, .9), .95); return salle(o, 2., .4, .4, .7, False)
@son
def b_cri(r, l=1.8, haut=1.):  # aveuglée : une voix de fille et une voix énorme en même temps
    f = [(0, 330 * haut), (.07, 1040 * haut), (.3, 930 * haut), (.62, 760 * haut), (1, 250)]; a = norme_e(Y.cri(r, l, f, ('i', 'a'), .92, .55, .3, .6, 2.6, .35, .012, .7)); b = norme_e(Y.cri(r, l, [(q, h * .32) for q, h in f], ('a', 'o'), 1.5, .95, .6, .5, 3., .8, .03, .7)); return salle(a + .75 * b, 1.7, .28, .45, .7, False)
# ── le noir, l'appareil, l'école
@son
def b_recharge(r, l=12.):  # le condensateur : un sifflement qui grimpe vite, puis de plus en plus lentement
    n = int(l * SR); t = np.arange(n) / SR; k = (1 - np.exp(-t / 4.2)) / (1 - np.exp(-l / 4.2)); f = 1350 * (6100 / 1350) ** k * (1 + .0012 * lent(r, n, 6)); p = 2 * np.pi * np.cumsum(f) / SR; a = (1 - .55 * k) * np.minimum(1, t / .015) * (1 - .10 * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(13 + 15 * k) / SR))); o = (np.sin(p) + .22 * np.sin(p / 2) + .10 * np.sin(2 * p)) * a + .05 * norme_e(passe(r.standard_normal(n), 1500, 7000)) * a; c = int(.02 * SR); o[-c:] *= np.linspace(1, 0, c); return o
@son
def b_eclair(r, l=1.4):  # déclencheur, puis le tube : un claquement sec, un « pouf » d'air, le verre qui tinte
    n = int(l * SR); t = np.arange(n) / SR; o = np.zeros(n + SR); Y.ajoute(o, 0, modes(r, .08, [1900, 3300, 760], [.02, .012, .03], [1, .7, .6]), .5); x = norme(passe(r.standard_normal(n), 250, 14000)) * np.exp(-t / .018) + .5 * norme(passe(r.standard_normal(n), 120, 1800)) * np.exp(-t / .07); Y.ajoute(o, .035, x, 1.4); Y.ajoute(o, .04, modes(r, 1.2, [3520, 5210, 7630, 9200], [.8, .5, .3, .2], [1, .6, .4, .3]), .09); Y.ajoute(o, .035, boum(r, .5, (150, 60), .1, .2, .3, .3), .5); return o[:n]
@son
def b_pret(r, l=.5): o = np.zeros(int(l * SR)); Y.ajoute(o, 0, modes(r, .4, [2093, 4190], [.22, .1], [1, .25]) * np.minimum(1, T(.4) / .002), .8); Y.ajoute(o, .09, modes(r, .4, [2637, 5274], [.3, .12], [1, .2]) * np.minimum(1, T(.4) / .002), 1); return o
@son
def b_sort(r, l=2.8):  # l'appareil pousse la photo dehors : petit moteur, deux rouleaux, le carton qui frotte
    n = int(l * SR); a = norme_e(Y.servo(r, 1.9, (150, 232, 226, 228, 190), .5, .6)); o = np.zeros(n + SR); Y.ajoute(o, .06, a * .2); Y.ajoute(o, 0, bras(r, .15), .5); f = norme_e(Y.frottement(r, 1.7, (1200, 2600, 1800, 2400), .7)); Y.ajoute(o, .2, f, .07); Y.ajoute(o, 1.98, bras(r, .2), .7); return o[:n]
@son
def b_coup_fer(r, l=.5, f=1.):  # un poing sur une porte coupe-feu : la tôle sonne creux, la barre tremble
    x = np.zeros(int(l * SR)); k = int(.012 * SR); x[:k] = passe(r.standard_normal(k), None, 1400) * np.hanning(k); o = norme(Y.resonne(x, [f * h for h in (74, 131, 212, 334, 527, 861, 1390)], [.34, .3, .22, .16, .1, .07, .04], [1, 1, .9, .7, .45, .3, .2])); Y.ajoute(o, .01, modes(r, .3, [2140 * f, 3480 * f, 5230], [.14, .08, .05], [1, .6, .4]), .06); return o
# ── la liste
PREMIER = 'valse_bal'
def s(n, *c, **d): S[n] = (list(c), d)
s('valse_bal', Z('b_fete', 1), tour=64., fixe=1, boucle=1, st=1, v=.7, avance=.02, kb=42)
s('bal_loin', Z('b_fete_loin', 1), tour=64., fixe=1, boucle=1, v=.5, avance=.02, kb=18)
s('bal_coupe', Z('b_coupe', 4, qui='fete', de=8.), st=1, v=.4, fo=.012)
s('platine_relance', Z('b_relance', 6), st=1, v=.42, fo=.2)
s('chambre_alice', Z('b_chambre', 9), tour=24., fixe=1, boucle=1, st=1, v=.4, kb=24)
s('silence_alice', Z('b_silence', 10), tour=12., fixe=1, boucle=1, v=.32, kb=24)
s('alice_vue', M(Z('archets', 218, l=1.7, f=440, notes=(0, 6, 7, 18), att=.003, chute=.8, g=3), Z('archets', 219, l=1.4, f=932, notes=(0, 1, 6), att=.003, chute=.5, g=-3), Z('boum', 220, l=1.6, f=(150, 36), chute=.5, clac=1., sale=.8, g=2), Z('b_cri', 221, l=.9, haut=.9, g=-6), K(MB + 'metal_slam_01', r=.7, pic=.008, g=-7), sat=1.7, salle=[1.4, .18, .5]), M(Z('archets', 222, l=1.6, f=415, notes=(0, 5, 6, 12), att=.003, chute=.7, g=2), Z('boum', 223, l=1.6, f=(170, 34), chute=.55, clac=1.1, sale=.9, g=3), Z('lames', 224, l=1.9, notes=((0, 0), (0, 6), (0, 11), (.01, 1)), f=1244, g=-1), K(CR + 'scream_02', r=.8, g=-6), sat=1.7, salle=[1.4, .18, .5]), v=1, plein=1, gf=5, l=1.9, fo=.5)
s('alice_robe', *[M(Z('whoosh', 230 + i, l=(.8, .7, .85, .72)[i], f=(420, (1500, 1800, 1350, 1650)[i], 500), larg=.65, corps=.5), K(RP + 'cloth%d' % (i + 1), r=.72, g=-8, t=.16, fo=.1)) for i in range(4)], v=.5, var=.08, echo=.3)
s('alice_craque', *[M(Z('frottement', 235 + i, l=.9, f=(900, 2300, 1300), larg=.6, rugueux=1.1, g=-5), *[LI.bo('light', j % 5, r=1.5 - .1 * j, t=.08 + q, g=-3 - 2 * (j % 2)) for j, q in enumerate(((0, .11, .19, .33, .52), (0, .16, .22, .47))[i])], salle=[1., .2, .4]) for i in (0, 1)], v=.55, var=.06, l=1.3)
s('alice_cri', Z('b_cri', 26), Z('b_cri', 27, l=1.6, haut=1.15), v=.95, var=.04, gf=4, l=1.9, fo=.4)
s('alice_vraie', M(Z('b_cri', 28, l=2.6, haut=.55, g=0), Z('grognement', 240, l=3.8, f=(74, 58, 38), taille=2., g=1, _t=.3), K(CR + 'monster_05', r=.55, g=-2, t=.2), Z('cuivre', 241, l=3.6, f=55, notes=(0, 1, 6, 12), att=.03, tenue=1.2, chute=1.6, clair=2600, g=-1), Z('boum', 242, l=2.6, f=(110, 25), chute=1.3, clac=.8, sale=.8, queue=.8, g=1), Z('b_deux', 29, _t=2.1, _r=.5, g=-4), sat=1.8, salle=[2.6, .22, .4]), v=1, plein=1, gf=2, l=4.5, fo=1.2)
s('fen_bond', M(Z('whoosh', 243, l=.75, f=(200, 900, 260), larg=.8, corps=1.2, g=0), K(I + 'impactPunch_heavy_002', r=.55, pic=.62, g=2), Z('boum', 244, l=.95, f=(130, 34), chute=.4, clac=.6, _t=.6, g=1), Z('frottement', 245, l=.8, f=(900, 2400, 700), larg=.8, _t=.62, g=-7), Z('grognement', 246, l=.6, f=(66, 92, 60), taille=1.8, g=-7), salle=[1.6, .22, .4]), v=.9, l=1.6)
s('flash', M(Z('b_eclair', 35), K(U + 'switch2', r=1.3, g=-12), salle=[.8, .12, .6]), v=.9, plein=1, l=1.4)
s('flash_recharge', Z('b_recharge', 36), v=.3, l=12., fo=.03, kb=28)
s('flash_pret', Z('b_pret', 37), v=.4)
s('flash_vide', M(K(U + 'switch2', r=1.15), K(RP + 'metalClick', r=1.5, g=-9, t=.03)), v=.5, l=.3)
s('photo_sort', Z('b_sort', 38), v=.5, l=2.8)
s('foule_bal', Z('b_foule', 40), tour=24., fixe=1, boucle=1, st=1, v=.4, kb=36)
RI = lambda n, **o: E(n, hp=180, **o)
s('foule_rit', M(RI('3-118487-A', a=2.6, g=-2), RI('1-36164-A', a=2.6, t=.15, r=1.12, g=-1), RI('1-73123-A', a=2.4, t=.3, r=1.15, g=-4), RI('4-181599-A', a=2.4, t=.1, r=1.1, g=-4), Z('clameur', 262, l=2.4, n_=12, genre='hou', f=(190, 340), g=-5), salle=[1.4, .3, .4]), v=.55, l=3., fo=.9)
s('foule_applaudit', M(RI('3-138114-A', a=4.2), RI('5-221568-A', a=4.2, r=1.08, g=-3), salle=[1.4, .25, .4]), v=.55, l=4., fo=1.3)
s('foule_tait', M(Z('clameur', 263, l=1.7, n_=22, genre='oh', f=(170, 340)), Z('brouhaha', 264, l=1.6, n=10, dist=.4, f=(160, 330), _env=[[0, 1], [.5, .5], [1.4, 0], [2, 0]], g=-3), LI.bo('light', 1, t=1.75, r=.8, g=-12), salle=[1.8, .3, .35]), v=.6, l=2.6, fo=.9)
FER = lambda g, T_, f: M(*[Z('b_coup_fer', g + i, f=f, _t=t, g=v) for i, (t, v) in enumerate(T_)], *[LI.bo('heavy', i % 3, r=.8, t=t, g=v - 6) for i, (t, v) in enumerate(T_)], salle=[1.5, .22, .35])
s('secours_coups', FER(270, ((0, 0), (.24, -1), (.5, .5)), 1.), FER(280, ((0, 0), (.21, -1.5), (.42, 0), (.66, 1.5)), 1.03), FER(290, ((0, 1), (.62, 2)), .95), v=.9, var=.03, echo=.35, l=2.)
s('secours_barre', M(Z('b_coup_fer', 300, f=1.2, g=0), K(RP + 'metalLatch', r=.7, g=-1), K(I + 'impactMetal_medium_001', r=.75, t=.12, g=-5), K(RB + 'lock_01', r=.8, t=.2, g=-6), salle=[1.2, .18, .4]), v=.8, var=.05, l=.9)
s('cle_tour', *[M(Z('frottement', 302 + i, l=.4, f=(1500, 3000, 1900), larg=.4, rugueux=.9, g=-7), K(RB + 'lock_0%d' % (i + 1), r=.85, t=.16, g=-2), K(I + 'impactMetal_heavy_00%d' % i, r=.8 - .05 * i, t=.4, g=0), K(RP + 'metalClick', r=.6, t=.4, g=0), Z('boum', 306 + i, l=.5, f=(140, 62), chute=.12, clac=.4, _t=.4, g=-5), salle=[1.6, .25, .4]) for i in (0, 1, 2)], v=.9, var=.03, echo=.35, l=1.)
s('secours_ouvre', M(Z('b_coup_fer', 310, f=.85, g=0), K(RP + 'metalLatch', r=.6, g=0), Z('frottement', 311, l=1.3, f=(300, 700, 420), larg=.7, _t=.15, g=-4), E('1-51805-H', r=.62, t=.25, g=-6, a=1.6), Z('vent_siffle', 312, l=2.8, lo=180, hi=620, corps=1., _t=.3, _fi=.8, g=-3), K(I + 'impactMetal_heavy_003', r=.6, t=1.55, g=-2), salle=[1.6, .2, .4]), v=.95, l=3., fo=1.1)
s('invitation', M(Z('frottement', 313, l=.75, f=(1500, 3400, 2300), larg=.7, rugueux=.7), K(R1 + 'paper_02', r=1.1, g=-6)), v=.5, var=.05, l=1.)
s('hp_coupe', M(Z('parasites', 314, l=.85, voix=1., bruit_=.5, coupures=5), Z('larsen_s', 315, l=.8, monte=.5, _t=.2, g=-7), K(U + 'switch7', r=.6, t=.98, g=3), Z('saute', 316, l=.3, _t=.96, g=-3)), v=.6, l=1.3)
# ═════════ LA NUIT (0.5). Chaque son mélange du calcul et des prises libres déjà au générique. Grave, court, mat : rien qui couine, rien de comique.
BR, W, QB, AD, bo = LI.BR, LI.W, LI.QB, LI.AD, LI.bo
EAU, BET = 'oga-rubberduck-water-40/', 'oga-rubberduck-creatures-80-v2/'
@son
def b_mouille(r, l=.7, n_=16, clair=2300., corps=1.):  # de la chair : des paquets de bruit étouffés qui se décollent, jamais une bulle qui chante
    n = int(l * SR); o = np.zeros(n + SR); q = np.sort(r.beta(1.1, 2.6, n_)) * l * .8
    for t in q: k = int(r.uniform(.012, .055) * SR); f = r.uniform(260, clair) * (1.1 - .6 * t / l); x = passe(r.standard_normal(k + 400), f * .55, f * 1.5, 1)[200:200 + k] * np.hanning(k) ** .6; Y.ajoute(o, t, norme(x), r.uniform(.25, .8) * (1 - .6 * t / l))
    b = norme(passe(r.standard_normal(n), 60, 520, 2)) * np.exp(-np.arange(n) / SR / .07) * corps; return passe(o[:n] * .7 + b, 45, 4200, 1)
@son
def b_serre(r, l=.5, n_=9, f=1500.):  # un os qui cède : quelques fibres sèches, serrées, puis la rupture
    o = np.zeros(int(l * SR) + SR); T0 = np.sort(np.concatenate([r.uniform(0, l * .45, n_ - 2), [l * .46, l * .475]]))
    for i, t in enumerate(T0): g = .3 + .7 * (t / (l * .47)) ** 2; Y.ajoute(o, t, modes(r, .05, [f * r.uniform(.6, 1.3), f * r.uniform(1.7, 2.4), 420 * r.uniform(.8, 1.2)], [.006, .004, .013], [1, .5, .9]) + .5 * passe(r.standard_normal(int(.05 * SR)), 700, 5200) * np.exp(-T(.05) / .004), g)
    return passe(o[:int(l * SR)], 120, 6500, 1)
@son
def b_griffe_bois(r, l=1.1, n_=4, f=(700, 1350, 850), vit=.9):  # quatre griffes tirées dans du bois : elles accrochent les fibres, chacune à son rythme
    n = int(l * SR); o = np.zeros(n); u = np.linspace(0, 1, n)
    for j in range(n_): v = vit * (1 + .4 * lent(r, n, 3.)).clip(.2); p = np.cumsum(v * r.uniform(42, 74)) / SR; c = np.abs((p % 1) - .5) * 2; x = passe(r.standard_normal(n), f[0] * r.uniform(.8, 1.2), f[1] * r.uniform(1.6, 2.6), 1); o += norme_e(x) * c ** 5 * np.clip((u - .03 * j) * 14, 0, 1) * np.clip((1 - u) * 7, 0, 1)
    return norme_e(passe(o, 180, 5200, 1)) * .3 + .10 * norme_e(passe(r.standard_normal(n), 90, 300, 1)) * np.sin(np.pi * u) ** .6
@son
def b_gorge(r, l=2., f=70., inspire=0.):  # sa vraie voix : une poitrine trop grande, de l'air qui racle, aucun mot
    n = int(l * SR); t = np.arange(n) / SR; u = t / l; g = np.interp(u, [0, .5, 1], [1.12, 1., .78] if not inspire else [.8, 1., 1.25]) * f * (1 + .05 * lent(r, n, 7)); v = norme_e(masque(glotte(r, g, .55, .8, .5), formants('o', 'a', 1.75, .2, (1, .7, .35, .2), .04))); a = norme_e(masque(bruit(r, n, -3), formants('eu', 'o', 1.5, .5, (1, .8, .5, .3), .1))); e = np.interp(u, [0, .12, .6, 1], [0, 1, .8, 0]); return passe((v * (.75 - .6 * inspire) + a * .7) * e, 38, 3600, 1)
@son
def b_ricane(r, l=1.7):  # elle ricane bouche fermée : cinq souffles par le nez, réguliers, et une note de fille dessous
    o = np.zeros(int(l * SR) + SR)
    for i, t in enumerate((.0, .19, .37, .55, .74)): k = int((.13 - .006 * i) * SR); u = np.linspace(0, 1, k); f = 392 * 2 ** ((-1.3 * i - 1.8 * u) / 12); v = norme_e(masque(np.pad(glotte(r, f, .10, 0, .25), (0, 1200)), formants('ou', 'eu', .92, .16, (1, .5, .2, .1), .03)))[:k]; a = norme_e(passe(r.standard_normal(k), 700, 3800, 1)); e = np.sin(np.pi * u) ** .8 * (1 - .13 * i); Y.ajoute(o, .03 + t, (v * .8 + a * .35) * e, 1)
    return salle(passe(o[:int(l * SR)], 170, 3600, 1), 1.3, .22, .35, .6, False)
@son
def b_chantonne(r, l=5.2):  # elle compte en chantonnant : une comptine à deux notes, jamais finie
    N = ((0, 0, .5), (.55, -3, .5), (1.1, 0, .5), (1.65, -3, .75), (2.6, 0, .5), (3.15, 2, .5), (3.7, -1, 1.1)); x = Y.fredonne(r, l, 415., N, .95, 'ou', .14, .008); return salle(passe(norme_e(x), 200, 1700, 2), 1.8, .34, .3, .7, False)
@son
def b_gemit(r, l=.9, f=190., taille=1.05, haut=1.12):  # une plainte retenue, dents serrées
    n = int(l * SR); u = np.linspace(0, 1, n); g = f * np.interp(u, [0, .2, 1], [1, haut, .80]) * (1 + .025 * lent(r, n, 9)); v = norme_e(masque(glotte(r, g, .30, .15, .25), formants('eu', 'ou', taille, .18, (1, .55, .2, .1), .03))); a = norme_e(passe(r.standard_normal(n), 500, 3000, 1)); e = np.interp(u, [0, .10, .45, 1], [0, 1, .6, 0]); return passe((v + .28 * a) * e, 95, 2600, 1)
@son
def b_renifle(r, l=.75, fois=2):  # le nez pris : deux petites aspirations, bouche fermée
    o = np.zeros(int(l * SR) + SR)
    for i in range(fois): k = int((.16 + .05 * i) * SR); u = np.linspace(0, 1, k); Y.ajoute(o, .02 + .27 * i, norme_e(masque(np.pad(bruit(r, k, -2), (0, 1024)), bande([(0, 900), (1, 1900)], .7), 512))[:k] * np.sin(np.pi * u ** .7) * (1 + .5 * np.sin(2 * np.pi * 38 * u)), (.7, 1)[i])
    return passe(o[:int(l * SR)], 350, 4200, 1)
@son
def b_verre_pointe(r, l=1.6):  # le verre noir que l'on tire : une plainte très fine, presque rien
    n = int(l * SR); u = np.linspace(0, 1, n); a = 0.
    for f, g in ((1870, 1), (3120, .5), (4710, .25)): a = a + g * np.sin(2 * np.pi * np.cumsum(f * (1 + .03 * u + .002 * lent(r, n, 20))) / SR) * (.4 + .6 * np.clip(.5 + .7 * lent(r, n, 11), 0, 1))
    return (.5 * a + .5 * norme_e(passe(r.standard_normal(n), 1500, 6000, 1))) * np.sin(np.pi * u) ** .7
@son
def b_moteur(r, l=2.4, f=(24., 46.), rate=0):  # un petit moteur de voiture, dehors, derrière un mur : il monte, il retombe
    n = int(l * SR); u = np.linspace(0, 1, n); g = np.interp(u, [0, .12, .45, .7, 1], [f[0], f[0] * 1.1, f[1], f[1] * .92, f[0]]) * (1 + .02 * lent(r, n, 9)); p = np.cumsum(g) / SR; e = np.exp(-((p * 2) % 1) * 5.) + .5 * np.exp(-((p * 2 + .37) % 1) * 7.); x = np.tanh(1.4 * passe(e - e.mean(), 28, 1500, 1)) + .30 * norme_e(passe(r.standard_normal(n), 120, 1800, 1)) * e; return passe(x, 34, 2600, 1) * np.interp(u, [0, .02, .9, 1], [0, 1, .8, 0])
@son
def grains_drap(r, l=.8):  # un drap qui se déchire : des centaines de fils, de plus en plus serrés, aucun sifflement
    n = int(l * SR); o = np.zeros(n + SR); q = np.sort(1 - r.random(int(520 * l)) ** 1.5) * l * .9
    for t in q: k = int(.006 * SR); Y.ajoute(o, t, passe(r.standard_normal(k + 200), r.uniform(500, 1300), r.uniform(2200, 5200), 1)[100:100 + k] * np.exp(-np.arange(k) / (.0014 * SR)), r.uniform(.2, 1) * (.5 + t / l))
    return passe(o[:n], 300, 5600, 1)
def pierre(n, r_, t, g, **o): return K(BR + n, r=r_, t=t, g=g, **o)
# ── Alice
s('alice_appuis', *[M(*[Z('phalange', 400 + i * 4 + j, l=.12, f=(1180, 1320, 1090, 940, 1010, 880)[i] * (1 + .07 * j), d=.018, _t=.030 * j + .012 * (i % 2) * j, g=-3 * j) for j in range(2 + i % 3)], K(I + 'impactPlank_medium_00%d' % (i % 5), r=(.86, .80, .92, .62, .58, .66)[i], g=-1), bo('light', i % 5, r=(.8, .86, .75, .6, .64, .56)[i], t=.012, g=-3), Z('boum', 430 + i, l=.25, f=(120, 58), chute=.06, clac=.1, queue=.1, g=-7 if i < 3 else -2), salle=[.5, .10, .35]) for i in range(6)], v=.95, var=.06, l=.5, fo=.15)
s('alice_diademe', *[M(Z('frottement', 440 + i, l=.35, f=(2600, 4200, 3000), larg=.4, rugueux=.5, g=-6), K(I + 'impactMetal_light_00%d' % (i + 1), r=1.25, g=-3), K(I + 'impactMetal_light_00%d' % (i + 2), r=1.6, t=.14, g=-9), Z('phalange', 445 + i, l=.4, f=3100, d=.09, coups=((0, .7), (.16, .4)), g=-6)) for i in (0, 1)], v=.35, var=.05, l=.7)
s('alice_ricane', Z('b_ricane', 450), v=.6, echo=.25)
s('alice_chantonne', Z('b_chantonne', 452), v=.45, echo=.35, l=5.2)
s('alice_griffe_traine', *[M(Z('b_griffe_bois', 455 + i, l=(1.5, 1.9, 1.3)[i], n_=(3, 4, 2)[i], vit=.6), Z('b_griffe_bois', 460 + i, l=(1.5, 1.9, 1.3)[i], n_=2, f=(300, 700, 400), vit=.35, g=-5), salle=[.9, .16, .35]) for i in range(3)], v=.5, var=.05, l=2., fo=.2)
s('alice_gratte_porte', *[M(Z('b_griffe_bois', 465 + i, l=.55, n_=4, vit=1.2), Z('b_griffe_bois', 470 + i, l=.6, n_=4, vit=1.1, _t=.62, g=-2), Z('b_griffe_bois', 475 + i, l=.9, n_=3, f=(400, 900, 500), vit=.7, _t=1.35, g=0), Z('pese', 480 + i, l=1.2, f=60, _t=.3, g=-9)) for i in (0, 1)], v=.65, var=.05, l=2.4, fo=.2)
s('alice_os', *[M(Z('b_serre', 485 + i, l=.55, n_=(9, 12, 7)[i], f=(1500, 1250, 1750)[i]), K(W + 'wood_cracking_0%d' % (i + 1), r=1.25, t=.18, g=-7, hp=200), Z('boum', 490 + i, l=.3, f=(130, 70), chute=.06, clac=.2, _t=.25, g=-7), Z('b_mouille', 495 + i, l=.3, n_=6, clair=1500, _t=.24, g=-9)) for i in range(3)], v=.7, var=.05, l=.8)
# ── le compte : une griffe frappe le bois, toujours un peu plus haut. Le vingtième est double
for i in range(1, 21): s('compte_%d' % i, M(*[M(bo('heavy', 1, r=.60 * 2 ** ((i - 1) / 19 * 1.5), g=0), bo('medium', 2, r=.66 * 2 ** ((i - 1) / 19 * 1.5), g=-3), Z('phalange', 500, l=.12, f=760 * 2 ** ((i - 1) / 19 * 1.5), d=.016, g=-7), Z('boum', 530, l=.4, f=(110 * 2 ** ((i - 1) / 19 * 1.5), 58 * 2 ** ((i - 1) / 19 * 1.5)), chute=.07, clac=.1, queue=.1, g=-8), t=q, g=v) for q, v in (((0, 0), (.24, 1)) if i == 20 else ((0, 0),))], salle=[1.5, .24, .35]), v=.75, echo=.2, l=1.3, fo=.5)
# ── ce qu'elle fait aux gens
s('chair_courte', *[M(Z('b_mouille', 560 + i, l=.5, n_=(14, 18, 12)[i], clair=(2100, 1800, 2400)[i]), K(EAU + 'slime_0%d' % (i + 2), r=.62, lp=2400, t=.02, g=-7), QB((3, 8, 2)[i], r=.68, pic=.01, g=-2, lp=2600), AD('inventory/cloth-heavy', r=.8, t=.02, g=-9), Z('boum', 565 + i, l=.35, f=(125, 48), chute=.10, clac=.2, g=-3)) for i in range(3)], v=.8, var=.05, l=.7, fo=.2)
s('drap_dechire', *[M(Z('grains_drap', 570 + i, l=(.75, 1.)[i]), K(RP + 'cloth%d' % (i + 2), r=.62, g=-6), AD('inventory/cloth-heavy', r=.7, t=.1, g=-9)) for i in (0, 1)], v=.7, var=.05, l=1.2, fo=.2)
s('corps_tombe', *[M(K(I + 'impactSoft_heavy_00%d' % i, r=.56, pic=.01, g=1), K(I + 'footstep_wood_00%d' % i, r=.45, lp=700, t=.01, g=-1), K(RP + 'cloth%d' % (i + 1), r=.6, t=.03, g=-9), K(I + 'impactSoft_medium_00%d' % (i + 1), r=.6, t=(.17, .23, .13)[i], g=-5), Z('boum', 575 + i, l=.5, f=(92, 40), chute=.13, clac=.1, queue=.2, g=0), Z('boum', 580 + i, l=.3, f=(86, 46), chute=.07, clac=.1, _t=(.17, .23, .13)[i], g=-6), salle=[.7, .12, .3]) for i in range(3)], v=.85, var=.05, l=1., fo=.3)
s('goutte', *[M(K(I + 'impactSoft_medium_00%d' % i, r=1.5, lp=1800, g=-4), Z('b_mouille', 585 + i, l=.12, n_=3, clair=1500, corps=.7)) for i in range(3)], v=.3, var=.08, l=.25, fo=.08)
s('foule_crie', M(*[M(Z('cri', 590 + i, l=1.1 + .12 * (i % 4), f=((0, h * .7), (.12, h), (.6, h * .9), (1, h * .6)), v=(('a', 'e'), ('o', 'a'), ('e', 'i'))[i % 3], taille=.95, rauque=.25, sous=.05, sat=1.4, gorge=.5), t=.06 + .09 * (i * 5 % 9), g=-2 - (i % 3) * 2) for i, h in enumerate((410, 520, 350, 610, 300, 470, 560, 380, 440))], Z('clameur', 605, l=2.2, n_=18, genre='aie', f=(180, 380), g=-1), Z('brouhaha', 606, l=3.2, n=14, dist=.4, f=(180, 360), g=-6), salle=[1.8, .34, .35]), v=.75, l=3.4, fo=1.2)
# ── les pics, les murs, les portes
s('pic_fissure', *[M(Z('gravier', 610 + i, l=.7, dens=150, e=((0, 0), (.1, 1), (.6, .4), (1, 0)), grave=.4, g=-4), pierre('rock_falling_0%d' % (i + 1), .75, .05, -5), K(W + 'wood_cracking_0%d' % (i + 1), r=.55, g=-3), Z('boum', 613 + i, l=.6, f=(70, 38), chute=.2, clac=.05, g=-3)) for i in (0, 1)], v=.6, var=.05, l=.9, fo=.3)
s('pic_sort', *[M(Z('whoosh', 616 + i, l=.32, f=(260, 1500, 500), larg=.6, pic=.7, corps=1., g=-5), pierre('rock_breaking_0%d' % (i + 1), .72, .12, 0, pic=.004), K(I + 'impactMining_00%d' % i, r=.6, t=.14, g=-3), bo('heavy', i, r=.6, t=.13, g=-3), Z('boum', 620 + i, l=.5, f=(130, 44), chute=.14, clac=.6, _t=.13, g=1), Z('lame_nue', 624 + i, l=.5, f=620, d=.09, _t=.15, g=-12), salle=[.7, .12, .35]) for i in range(3)], v=.85, var=.05, l=.95, fo=.3)
s('pic_casse', *[M(K(I + 'impactGlass_heavy_00%d' % (i + 1), r=.52, pic=.006, g=-2), pierre('rock_breaking_0%d' % (i + 1), 1., .01, -1), pierre('glass_falling_0%d' % (i + 1), .70, .12, -8), Z('boum', 630 + i, l=.35, f=(150, 60), chute=.08, clac=.5, g=-2)) for i in range(3)], v=.75, var=.06, l=1.1, fo=.4)
s('porte_fend', *[M(K(W + 'wood_breaking_0%d' % (i + 1), r=.74, pic=.008, g=1), K(W + 'wood_cracking_0%d' % (i + 2), r=.62, t=.06, g=-2), bo('heavy', i, r=.55, g=0), Z('boum', 634 + i, l=.6, f=(125, 42), chute=.18, clac=.6, queue=.4, g=1), K(BR + 'wood_falling_0%d' % (i + 1), r=.9, t=.26, g=-9), salle=[.8, .12, .35]) for i in (0, 1)], v=.95, var=.04, l=1.2, fo=.4)
s('chaise_brise', *[M(K(W + 'wood_breaking_0%d' % (i + 1), r=1.0, pic=.006, g=0), bo('medium', i, r=.8, g=0), K(W + 'wood_falling_0%d' % (5 + i), r=1., t=.12, g=-4), K(BR + 'wood_falling_0%d' % (i + 1), r=1.05, t=.3, g=-8), Z('boum', 638 + i, l=.3, f=(150, 70), chute=.07, clac=.4, g=-4)) for i in (0, 1)], v=.8, var=.05, l=1.2, fo=.4)
s('mur_creve', M(Z('boum', 640, l=1.7, f=(120, 30), chute=.7, clac=1., sale=.7, queue=.8, g=3), pierre('rock_breaking_01', .55, 0, 2, pic=.008), pierre('rock_breaking_03', .62, .05, 1), K(W + 'wood_breaking_02', r=.6, t=.03, g=0), pierre('rock_falling_03', .7, .2, -1), pierre('rock_falling_05', .8, .5, -4), pierre('rock_falling_08', .9, .95, -8), Z('gravier', 642, l=1.8, dens=240, grave=.5, _t=.25, g=-6), sat=1.3, salle=[1.2, .16, .35]), v=1, plein=1, l=2.8, fo=.9)
s('brique_bombe', *[M(Z('boum', 645 + i, l=.8, f=(96, 34), chute=.24, clac=.35, queue=.4, g=2), pierre('rock_hit_01', .55, 0, 0, pic=.006), pierre('rock_falling_0%d' % (i + 2), .8, .10, -6), Z('gravier', 648 + i, l=.7, dens=120, grave=.4, _t=.08, g=-10), K(W + 'wood_cracking_0%d' % (i + 1), r=.6, t=.02, g=-6), salle=[1., .16, .3]) for i in range(3)], v=.9, var=.04, l=1.3, fo=.4)
s('vitre_brise', *[M(K(I + 'impactGlass_heavy_00%d' % i, r=.75, pic=.005, g=0), pierre('glass_breaking_0%d' % (i + 1), .86, .005, 0), pierre('glass_falling_0%d' % (i + 1), .95, .25, -6), Z('boum', 652 + i, l=.35, f=(170, 70), chute=.07, clac=.6, g=-4), salle=[1.1, .16, .4]) for i in range(3)], v=.8, var=.05, l=1.6, fo=.6)
s('buffet_tombe', M(K(W + 'wood_breaking_01', r=.62, pic=.008, g=2), K(BR + 'wood_breaking_03', r=.68, t=.05, g=0), Z('boum', 656, l=1.2, f=(120, 34), chute=.4, clac=.8, queue=.7, g=3), K(I + 'impactSoft_heavy_002', r=.6, t=.01, g=0), pierre('glass_breaking_02', .95, .10, -4), K(I + 'impactPlate_heavy_001', r=.8, t=.18, g=-5), pierre('glass_falling_01', 1., .4, -8), K(BR + 'wood_falling_01', r=.85, t=.45, g=-5), K(I + 'impactMetal_medium_002', r=.75, t=.62, g=-8), Z('b_mouille', 658, l=.8, n_=10, clair=1700, _t=.55, g=-14), sat=1.2, salle=[1.4, .20, .35]), v=1, plein=1, l=2.4, fo=.8)
s('ecole_tombe', M(Z('gronde_sol', 660, l=8., f=40, cailloux=1.3, _env=[[0, 0], [1.2, 1], [5.5, 1], [8, 0]], g=0), *[M(Z('boum', 662 + i, l=2.2, f=(92 - 5 * i, 26), chute=.9, clac=.7, sale=.8, queue=.8, g=2), pierre('rock_breaking_0%d' % (1 + i % 3), .42 + .03 * i, 0, 1), K(W + 'wood_breaking_0%d' % (1 + i % 2), r=.45, t=.12, g=0), pierre('rock_falling_0%d' % (1 + i), .58, .25, -1), t=t, g=v) for i, (t, v) in enumerate(((0, 0), (1.25, -2), (2.1, 1), (3.3, -1), (4.2, 2), (5.6, -1)))], Z('frottement', 670, l=3., f=(140, 340, 190), larg=.9, rugueux=1.2, _t=2.2, g=-5), pierre('glass_breaking_03', .7, 1.4, -8), pierre('glass_breaking_05', .7, 3.4, -8), sat=1.4, salle=[2.6, .2, .3]), v=1, plein=1, l=9., fo=2.2, kb=64)
# ── sa vraie forme
s('vraie_souffle', *[M(Z('b_gorge', 675 + i, l=1.5, f=62, inspire=1., g=-3), Z('b_gorge', 678 + i, l=1.9, f=(58, 52)[i], _t=1.45, g=0), salle=[1., .12, .3]) for i in (0, 1)], v=.6, var=.04, l=3.5, fo=.3)
s('vraie_galop', *[M(*[M(K(I + 'impactPlank_medium_00%d' % ((i + j) % 5), r=.5, g=0), bo('heavy', (i + j) % 5, r=.5, g=-2), Z('phalange', 680 + i * 5 + j, l=.12, f=760, d=.014, g=-9), Z('boum', 700 + i * 5 + j, l=.35, f=(98, 44), chute=.08, clac=.2, queue=.2, g=1), t=q, g=v) for j, (q, v) in enumerate(((0, 0), (.07 + .01 * i, -3), (.19, -1), (.255, -4)))], salle=[.7, .12, .3]) for i in range(3)], v=.85, var=.05, l=.8, fo=.25)
# ── les mains, le duel, les autres
s('moteur_lysia', *[M(Z('b_moteur', 720 + i, l=(2.4, 2.8)[i], f=((24, 44), (24, 52))[i]), Z('b_moteur', 725 + i, l=(2.4, 2.8)[i], f=((24.4, 45), (24.3, 53))[i], g=-6), eq=[(210, 1., 4), (900, 1., -4)], salle=[.6, .14, .25]) for i in (0, 1)], v=.6, var=.03, l=3., fo=.5)
s('main_simon', M(QB(8, r=.8, pic=.008, g=0), K(I + 'impactSoft_heavy_001', r=.8, pic=.008, g=0), K(RP + 'handleSmallLeather2', r=.7, t=.03, g=-3), K(RP + 'cloth3', r=.75, t=.05, g=-6), Z('boum', 730, l=.3, f=(120, 60), chute=.07, clac=.2, g=-4), l=.7), v=.75, l=.8, fo=.25)
s('main_eclate', *[M(Z('b_mouille', 733 + i, l=.6, n_=20, clair=2000), QB((2, 8)[i], r=.6, pic=.008, g=1), Z('b_serre', 736 + i, l=.25, n_=6, f=1400, g=-6), K(EAU + 'slime_0%d' % (4 + i), r=.55, lp=2200, t=.05, g=-6), Z('boum', 739 + i, l=.5, f=(140, 42), chute=.13, clac=.4, g=1), sat=1.3, salle=[.5, .1, .3]) for i in (0, 1)], v=.95, var=.04, l=.9, fo=.3)
s('duel_choc', *[M(Z('boum', 742 + i, l=1.4, f=(118, 29), chute=.5, clac=.9, sale=.7, queue=.7, g=3), K(I + 'impactPunch_heavy_00%d' % i, r=.5, pic=.008, g=2), QB((2, 8, 3)[i], r=.55, pic=.008, g=1), (pierre('rock_breaking_0%d' % (i + 1), .6, .03, -2)), K(W + 'wood_breaking_0%d' % (1 + i % 2), r=.55, t=.05, g=-3), Z('lame_nue', 746 + i, l=.8, f=520, d=.14, _t=.01, g=-9), pierre('rock_falling_0%d' % (i + 4), .8, .3, -8), sat=1.4, salle=[1.5, .18, .35]) for i in range(3)], v=1, var=.04, plein=1, l=2., fo=.7)
s('usayuko_gemit', *[Z('b_gemit', 750 + i, l=(.8, .65, 1.)[i], f=(148, 160, 140)[i], taille=1.13) for i in range(3)], v=.45, var=.03)
s('simon_gemit', *[Z('b_gemit', 755 + i, l=(.9, .7, .6)[i], f=(158, 170, 150)[i], taille=1.12, haut=1.18) for i in range(3)], v=.5, var=.03)
s('frigy_pleure', *[M(Z('plainte', 760 + i, l=2.1, f=330, bouffees=(((.05, .4), (.6, .28), (1.05, .5)), ((.05, .3), (.45, .3), (.95, .6)))[i], taille=.95, v=('ou', 'eu')), Z('b_renifle', 763 + i, l=.6, fois=1, _t=1.6, g=-6), lp=1500, salle=[.7, .25, .25]) for i in (0, 1)], v=.4, var=.03, l=2.3, fo=.4)
s('frigy_renifle', Z('b_renifle', 766), Z('b_renifle', 767, fois=1, l=.5), v=.35, var=.05)
s('fen_grogne', *[M(Z('grognement', 770 + i, l=1.7, f=(58, 68, 48), taille=1.85, coups=22, v=('o', 'ou'), souffle=.4, sat=1.6), Z('b_gorge', 772 + i, l=1.7, f=54, g=-3), lp=1600, salle=[1., .14, .25]) for i in (0, 1)], v=.7, var=.03, l=2., fo=.4)
s('fenetre_ouvre', M(K(RP + 'metalLatch', r=.75, g=-3), Z('frottement', 775, l=.9, f=(350, 900, 480), larg=.6, _t=.14, g=-1), K(I + 'impactGlass_light_002', r=.6, t=.95, g=-9), bo('medium', 2, r=.75, t=.94, g=-3), Z('vent_siffle', 777, l=1.6, lo=170, hi=520, corps=1., _t=.5, _fi=.5, _fo=.7, g=-9)), v=.6, l=2.1, fo=.5)
s('pointe_verre', Z('b_verre_pointe', 780), v=.3)
# ── une boucle encodée sans couture : le codec démarre un peu avant la boucle et s'arrête un peu après, et l'en-tête du fichier dit d'ignorer ces bords
def crc(b):
    c = 0
    for x in b: c = ((c << 8) & 0xffffffff) ^ CRC[(c >> 24) ^ x]
    return c
CRC = [functools.reduce(lambda c, _: ((c << 1) ^ 0x04c11db7 if c & 0x80000000 else c << 1) & 0xffffffff, range(8), i << 24) for i in range(256)]
def encode_boucle(a, f, kb, av=.4, ap=.4):
    import struct, subprocess
    n, st = a.shape; p, q = int(av * SR), int(ap * SR); x = np.concatenate([a[-p:], a, a[:q]]).astype('f4'); b = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(st), '-i', '-', '-c:a', 'libopus', '-b:a', f'{kb}k', '-page_duration', '200000', '-map_metadata', '-1', '-fflags', '+bitexact', '-f', 'ogg', '-'], input=x.tobytes(), capture_output=True, check=True).stdout
    o = b''; i = 0; saut = 0
    while i < len(b):
        k = b[i + 26]; l = 27 + k + sum(b[i + 27:i + 27 + k]); g = bytearray(b[i:i + l]); i += l; fin = False
        if g[27 + k:35 + k] == b'OpusHead': h = 27 + k + 10; saut = struct.unpack('<H', g[h:h + 2])[0] + p; g[h:h + 2] = struct.pack('<H', saut)
        elif struct.unpack('<q', g[6:14])[0] >= saut + n: g[6:14] = struct.pack('<q', saut + n); g[5] |= 4; fin = True
        g[22:26] = bytes(4); g[22:26] = struct.pack('<I', crc(g)); o += bytes(g)
        if fin: break
    open(f, 'wb').write(o)
def couture(f, st):  # ce que le raccord ajoute, là où un clic s'entend : dans les aigus, et l'angle de la courbe ; décodé comme le fait le navigateur
    import subprocess; from scipy.signal import butter, sosfilt; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-c:a', 'libopus', '-i', f, '-ac', str(st), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, st); k = SR // 4; y = np.concatenate([x[-k:], x[:k]]); h = np.abs(sosfilt(butter(4, 2500, 'highpass', fs=SR, output='sos'), y, axis=0)); return float(h[k - 10:k + 120].max() + np.abs(np.diff(y[k - 4:k + 4], 2, axis=0)).max())
def un(n):
    import sons
    from sons_base import lis
    C, d = S[n]
    if not (d.get('tour') and d.get('boucle')): return sons.un(n)
    a = np.roll(sons.prepare(C[0], d), int(d.get('avance', 0) * SR), 0); f = f'{sons.R}/res/son/{n}.ogg'; av = .4  # avance : le premier temps tombe un peu après le début du fichier, la couture se fait dans le creux d'avant
    for _ in range(3):
        encode_boucle(a, f, d.get('kb') or 48, av); x = lis(f, a.shape[1]); pk = np.abs(x).max()
        if pk <= .955: break
        a = a * (.94 / pk)
    q = []
    for j in range(16): encode_boucle(a, f, d.get('kb') or 48, .3 + .0137 * j); q.append((couture(f, a.shape[1]), .3 + .0137 * j))  # le bruit du codec change avec le découpage : on garde celui qui raccorde le mieux
    encode_boucle(a, f, d.get('kb') or 48, min(q)[1]); print(f'[{n} : couture {min(q)[0]:.4f}, au pire {max(q)[0]:.4f}]', end=' ')
    return n, {'f': n + '.ogg', 'd': round(len(a) / SR, 2), **{k: d[k] for k in ('boucle', 'v', 'var', 'echo') if k in d}}
if __name__ == '__main__':
    import json, sons
    from multiprocessing import Pool
    miens = list(S)[list(S).index(PREMIER):]; noms = sys.argv[1:] or miens
    with Pool(int(os.environ.get('SONS_PROC') or 2)) as p:
        F = {}
        for n, t in p.imap_unordered(un, noms, 1): F[n] = t; print(n, t['d'], end=' · ', flush=True)
    d = json.load(open(sons.J)); d.update(F); sons.ecrit(d); sons.credits(); print('\n', len(F), 'sons,', len(d), 'en tout')
