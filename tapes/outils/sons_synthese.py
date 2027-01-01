"""Synthèse des sons qu'aucune prise libre ne couvre : nappes, magie, ondes, montées, voix de monstre, robot, distorsions.
Appelée par sons.py : une couche {"synthese": nom, "args": {...}} de sons_choix.json appelle ici la fonction @son du même nom → tableau mono à 48 kHz.
Outils d'abord (bruits, filtres mobiles, oscillateurs sans repliement, formants, modes, grains, salle), puis les sons."""
import numpy as np
from scipy import signal as sg
SR = 48000; SONS = {}
def son(f): SONS[f.__name__] = f; return f
def fait(nom, graine=0, **a):
    x = SONS[nom](np.random.default_rng(abs(int(graine)) + sum(map(ord, nom)) * 7), **a); x = np.nan_to_num(np.asarray(x, 'f8')); return (x / (np.abs(x).max() + 1e-9) * .9).astype('f4')
# ---- outils
def T(l): return np.arange(int(l * SR)) / SR
def courbe(l, *pts, log=False):  # points (t en fraction 0-1, valeur) → courbe
    n = int(l * SR); x = np.linspace(0, 1, n); t, v = zip(*pts); return np.exp(np.interp(x, t, np.log(np.maximum(v, 1e-6)))) if log else np.interp(x, t, v)
def env(l, att=.005, tenue=0., chute=.3, k=3.):  # attaque douce, tenue, chute exponentielle
    t = T(l); e = np.minimum(1, t / max(att, 1e-4)); e = e * e * (3 - 2 * e); return e * np.exp(-np.maximum(0, t - att - tenue) * k / max(chute, 1e-3))
def cloche(l, m=.5, s=.2): return np.exp(-.5 * ((np.linspace(0, 1, int(l * SR)) - m) / s) ** 2)
def lent(r, n, hz, prof=1.):  # hasard lent, doux, centré sur 0
    k = max(4, int(n / SR * hz) + 4); p = r.standard_normal(k); x = np.linspace(1, k - 2.001, n); i = x.astype(int); f = x - i; a, b, c, d = p[i - 1], p[i], p[i + 1], p[np.minimum(i + 2, k - 1)]; return prof * .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
def bruit(r, n, pente=0.):  # pente en dB par octave (0 blanc, -3 rose, -6 brun)
    F = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); f[0] = f[1] if n > 2 else 1; x = np.fft.irfft(F * (np.maximum(f, 20) / 1000) ** (pente / 6.02), n); return x / (x.std() + 1e-12)
def passe(x, lo=None, hi=None, o=2):
    if lo and hi: s = sg.butter(o, [lo, min(hi, 23000)], 'bandpass', fs=SR, output='sos')
    elif lo: s = sg.butter(o, lo, 'highpass', fs=SR, output='sos')
    else: s = sg.butter(o, min(hi, 23000), 'lowpass', fs=SR, output='sos')
    return sg.sosfilt(s, x)
def cloches_eq(x, *b):  # résonances fixes (freq, Q, gain dB)
    for f, q, g in b: A = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / 2 / q; x = sg.lfilter(np.array([1 + al * A, -2 * np.cos(w), 1 - al * A]) / (1 + al / A), np.array([1 + al / A, -2 * np.cos(w), 1 - al / A]) / (1 + al / A), x)
    return x
def masque(x, g, N=2048):  # filtre mobile : g(t 0-1 [colonnes], f Hz [lignes]) → gain
    h = N // 4; n = len(x); y = np.pad(x, (N, N + h)); w = np.hanning(N + 1)[:N]; L = (len(y) - N) // h + 1; i = np.arange(L)[:, None] * h + np.arange(N); S = np.fft.rfft(y[i] * w, axis=1); t = np.clip((np.arange(L) * h + N / 2 - N) / max(n, 1), 0, 1)[:, None]; f = np.fft.rfftfreq(N, 1 / SR)[None, :]; Y = np.fft.irfft(S * g(t, f), N, axis=1) * w; o = np.zeros(len(y) + N); np.add.at(o, i, Y); return o[N:N + n] / 1.5
def bande(fc, larg):  # cloche en octaves autour de fc(t) ; fc : liste de points ou nombre
    F = (lambda t: np.exp(np.interp(t, [p[0] for p in fc], np.log([p[1] for p in fc])))) if isinstance(fc, (list, tuple)) else (lambda t: fc + 0 * t); return lambda t, f: np.exp(-.5 * (np.log2(np.maximum(f, 5) / F(t)) / larg) ** 2)
def bas(fc, o=4):  # passe-bas mobile
    F = (lambda t: np.exp(np.interp(t, [p[0] for p in fc], np.log([p[1] for p in fc])))) if isinstance(fc, (list, tuple)) else (lambda t: fc + 0 * t); return lambda t, f: 1 / np.sqrt(1 + (f / F(t)) ** (2 * o))
def sature(x, k=2., biais=0.):  # saturation douce, suréchantillonnée (pas de repliement)
    y = sg.resample_poly(x, 2, 1); m = np.abs(y).max() + 1e-9; y = np.tanh(y / m * k + biais) - np.tanh(biais); return sg.resample_poly(y, 1, 2)[:len(x)] / np.tanh(k)
def phase(f, l=None): f = np.broadcast_to(np.asarray(f, 'f8'), (int(l * SR),)) if l else np.asarray(f, 'f8'); return np.cumsum(f) / SR
def scie(f, ph0=0.):  # dent de scie sans repliement (polyBLEP), f = tableau de fréquences
    p = (np.cumsum(f) / SR + ph0) % 1; d = np.maximum(f / SR, 1e-7); y = 2 * p - 1; a = p < d; t = p[a] / d[a]; y[a] -= 2 * t - t * t - 1; b = p > 1 - d; t = (p[b] - 1) / d[b]; y[b] -= t * t + 2 * t + 1; return y
def choeur(r, f, n=5, cents=14, vib=.3):  # n scies désaccordées, chacune dérive un peu
    f = np.asarray(f, 'f8'); return sum(scie(f * 2 ** ((r.uniform(-cents, cents) + lent(r, len(f), vib, cents * .3)) / 1200), r.random()) for _ in range(n)) / n
def modes(r, l, fs, ds, gs, desac=0.):  # partiels amortis (cloches, métal, verre)
    t = T(l); o = np.zeros(len(t))
    for f, d, g in zip(fs, ds, gs): o += g * np.exp(-t * 4.6 / d) * np.sin(2 * np.pi * f * (1 + r.uniform(-desac, desac)) * t + r.uniform(0, 6.28))
    return o
def resonne(x, fs, ds, gs):  # x (choc, bruit) excite un corps résonant
    o = np.zeros(len(x))
    for f, d, g in zip(fs, ds, gs): R = np.exp(-6.9 / (d * SR)); w = 2 * np.pi * f / SR; o += g * (1 - R) * 2 * sg.lfilter([1, 0, -1], [1, -2 * R * np.cos(w), R * R], x)
    return o
def corde(r, l, f, tenue=.996, clair=.5, dur=.02):  # corde pincée ou frottée
    D = int(SR / f - .5); x = np.zeros(int(l * SR)); k = max(4, int(dur * SR)); x[:min(k, len(x))] = passe(r.standard_normal(k), None, 500 + 9000 * clair)[:len(x)]; a = np.zeros(D + 2); a[0] = 1; s = .5 + .48 * clair; a[D] = -tenue * s; a[D + 1] = -tenue * (1 - s); return sg.lfilter([1], a, x)
VOYELLES = {'a': (730, 1090, 2440, 3400), 'o': (500, 850, 2500, 3300), 'ou': (320, 750, 2300, 3200), 'e': (530, 1840, 2480, 3500), 'i': (290, 2250, 3000, 3700), 'eu': (440, 1250, 2300, 3300), 'an': (620, 950, 2600, 3300), 'grr': (380, 900, 1900, 2900)}
def formants(v0, v1=None, taille=1., larg=.16, g=(1, .7, .4, .25), fond=.03, courbe_=None):  # taille > 1 : gueule plus grande (formants plus bas)
    A, B = VOYELLES[v0], VOYELLES[v1 or v0]; c = courbe_ or (lambda t: t)
    def m(t, f):
        o = fond / (1 + (f / 5000) ** 2); k = c(t)
        for i in range(4): F = np.exp((1 - k) * np.log(A[i]) + k * np.log(B[i])) / taille; o = o + g[i] * np.exp(-.5 * (np.log2(np.maximum(f, 5) / F) / (larg * (1 - .12 * i))) ** 2)
        return o
    return m
def glotte(r, f, rauque=.3, sous=0., souffle=.1):  # source vocale : impulsions irrégulières, sous-harmoniques, souffle
    n = len(f); f = f * (1 + rauque * .06 * lent(r, n, 30) + .012 * lent(r, n, 7)); p = np.cumsum(f) / SR; q = p % 1; i = p.astype(int); am = 1 + rauque * r.uniform(-.7, .7, i[-1] + 2)[i]
    if sous: am = am * (1 - sous * (i % 2)) * (1 - sous * .5 * (i % 3 == 0))
    o = np.where(q < .6, np.sin(np.pi * q / .6) ** 2, 0); o = np.diff(o, prepend=0) * SR / np.maximum(f, 20) / 6; return o * am + souffle * r.standard_normal(n) * (.3 + np.where(q < .6, np.sin(np.pi * q / .6), 0))
def grains(r, src, l, taille=.08, dens=40, ton=(1., 1.), pos=(0., 1.), e=None):  # nuage de grains pris dans src
    n = int(l * SR); o = np.zeros(n + SR); K = int(l * dens)
    for t in np.sort(r.random(K)):
        v = np.exp(r.uniform(np.log(ton[0]), np.log(ton[1]))); m = int(taille * r.uniform(.6, 1.6) * SR); a = pos[0] + (pos[1] - pos[0]) * (t if pos[0] > pos[1] or len(pos) > 2 else r.random()); s0 = int(a * max(0, len(src) - m * v - 2)); ix = s0 + np.arange(m) * v; ix = ix[ix < len(src) - 1]
        if len(ix) < 32: continue
        j = ix.astype(int); g = src[j] * (1 - (ix - j)) + src[j + 1] * (ix - j); d = int(t * (n - 1)); o[d:d + len(g)] += g * np.hanning(len(g)) * r.uniform(.4, 1) * (e(t) if e else 1)
    return o[:n]
def etend(r, x, k, N=16384):  # étirement extrême : la matière devient nappe
    w = np.hanning(N); h = N // 4; n = int(len(x) * k); o = np.zeros(n + 2 * N); y = np.pad(x, (0, N));
    for i in range(0, n, h): s = min(int(i / k), len(y) - N); S = np.abs(np.fft.rfft(y[s:s + N] * w)); o[i:i + N] += np.fft.irfft(S * np.exp(2j * np.pi * r.random(len(S))), N) * w
    return o[N // 2:N // 2 + n] / 1.5
def reponse(dur=1., clair=.5, taille=.5, graine=5):  # réponse de salle : premiers rebonds puis queue qui s'assombrit
    r = np.random.default_rng(graine); n = int(dur * SR); t = np.arange(n) / SR; o = np.zeros(n)
    for lo, hi, k in ((60, 400, 1.), (400, 1600, 1.15), (1600, 5000, 1.5 + (1 - clair)), (5000, 14000, 2.4 + 2 * (1 - clair))): o += passe(r.standard_normal(n), lo, hi) * np.exp(-t * 6.9 / dur * k) * (1 if hi < 5000 else .4 + .6 * clair)
    o *= np.minimum(1, t / (.004 + .02 * taille)) ; o /= np.sqrt((o * o).sum())
    for q in range(8): i = int(SR * (.004 + taille * .012 * (q + 1) * r.uniform(.8, 1.2))); o[min(i, n - 1)] += (.22 - q * .022) * r.choice([-1, 1])
    return o
def salle(x, dur=.8, part=.25, clair=.5, taille=.5, queue=True): y = sg.fftconvolve(x, reponse(dur, clair, taille)); z = np.concatenate([x, np.zeros(len(y) - len(x))]) * (1 - part * .5) + y * part * (np.abs(x).max() / (np.abs(y).max() + 1e-9)) * 1.3; return z if queue else z[:len(x)]
def pose(l, *L):  # (instant s, son, gain) → mélange de longueur l
    o = np.zeros(int(l * SR))
    for t, x, g in L: i = int(t * SR); k = min(len(x), len(o) - i); o[i:i + max(0, k)] += x[:max(0, k)] * g
    return o
def norme(x): return x / (np.abs(x).max() + 1e-9)
# ---- musique : la boîte à musique de « Douce nuit » (Gruber, 1818, domaine public) passée en mineur, mécanisme fatigué
def lame_mus(r, f, l=2.6, force_=1.):  # une lame de peigne : fondamentale longue, partiels de barre, déclic de la goupille
    t = T(l); x = modes(r, l, [f, f * 2.003, f * 3.01, f * 6.27, f * 11.2], [2.4, 1.1, .5, .22, .09], [1, .16, .1, .2 * force_, .1 * force_], .0006); k = int(.004 * SR); x[:k] += r.standard_normal(k) * np.linspace(1, 0, k) * .12; return x * np.minimum(1, t / .0015) * force_
@son
def noel_noir(r, bpm=60.):
    ut = 523.25; G = {'c': 0, 'd': 2, 'e': 3, 'f': 5, 'g': 7, 'a': 8, 'b': 11, 'C': 12, 'D': 14, 'E': 15, 'F': 17}; M = 'g1.5a.5g1 e3 g1.5a.5g1 e3 D2D1 b3 C2C1 g3 a2a1 C1.5b.5a1 g1.5a.5g1 e3 a2a1 C1.5b.5a1 g1.5a.5g1 e3 D2D1 F1.5D.5b1 C3 E3 C1.5g.5e1 g1.5f.5d1 c6'.split(); A = 'i i i i V V i i iv iv i i iv iv i i V V i i i V i i'.split(); AC = {'i': (0, 7, 12, 15), 'V': (-1, 7, 11, 14), 'iv': (-4, 5, 8, 12)}
    import re; notes = []; b = 0.
    for m in M:
        for n, d in re.findall(r'([a-gA-F])([\d.]+)', m): notes.append((b, G[n], 1., .15)); b += float(d)
    for i, a in enumerate(A):
        for j, k in enumerate((AC[a][0] - 12, AC[a][1] - 12, AC[a][2] - 12)): notes.append((i * 3 + j, k, .42 if j else .55, -.25))
    tb = lambda q: (q + .9 * (q / 72) ** 3 * 6 + .05 * np.sin(q * 1.7)) * 60 / bpm; L = tb(72) + 7; n = int(L * SR); o = np.zeros((n, 2))  # le ressort se détend : ça ralentit
    for q, k, g, pan in notes:
        x = lame_mus(r, ut * 2 ** ((k + r.normal(0, .035) - .25 * (q / 72) ** 2) / 12), 3.2, g * r.uniform(.82, 1)); i = int((tb(q) + .3 + r.normal(0, .008)) * SR); m = min(len(x), n - i); p = pan + r.uniform(-.1, .1); o[i:i + m, 0] += x[:m] * np.sqrt(.5 - p / 2); o[i:i + m, 1] += x[:m] * np.sqrt(.5 + p / 2)
    P = np.zeros((n, 2))
    for i, a in enumerate(A[::2]):  # nappe sourde sous le chant
        i0 = int((tb(i * 6) - 1.2 if i else 0) * SR); m = min(int((tb(i * 6 + 6) - tb(i * 6) + 4) * SR), n - i0); e = np.sin(np.linspace(0, np.pi, m)) ** 1.2
        for c in (0, 1):
            for k in AC[a][:3]: P[i0:i0 + m, c] += choeur(r, np.full(m, ut / 4 * 2 ** (k / 12)), 3, 11) * e * .3
    for c in (0, 1): P[:, c] = passe(masque(P[:, c], bas([(0, 420), (.5, 760), (1, 380)], 2)), 90) * .55 + masque(bruit(r, n, -3), bande([(0, 500), (.3, 900), (.55, 420), (.8, 1100), (1, 500)], .5)) * .02 * (1 + .6 * lent(r, n, .2)); o[:, c] = .8 * o[:, c] + .55 * sg.fftconvolve(o[:, c], reponse(3.2, .35, .9, 11 + c))[:n] * 1.4
    return o + P * .5
# ---- voix : une bouche qui articule des syllabes sans langue (chuchotis, brouhaha, robot, plaintes)
def parole(r, l, src='souffle', f0=130., debit=4.5, taille=1., pause=.22, chant=.12, rauque=.15, net=1.):  # src : souffle (chuchoté), voix, scie (vocodeur)
    n = int(l * SR); V = [k for k in VOYELLES if k != 'grr']; t = r.uniform(0, .15); P, A, H, C = [], [(0, 0.)], [(0, 1.)], np.zeros(n + SR); ph = r.uniform(.9, 1.1)
    while t < l - .12:
        if r.random() < pause: t += r.uniform(.12, .55); ph = r.uniform(.88, 1.14); A.append((t - .02, 0.)); continue
        d = r.uniform(.6, 1.5) / debit; g = r.uniform(.45, 1); c = r.integers(0, 6); tc = min(d * .35, .09)
        if c in (0, 1): k = int(tc * SR * r.uniform(.9, 1.7)); i = int(t * SR); fc = r.choice([6400, 3300, 5200]); C[i:i + k] += passe(r.standard_normal(k), fc * .7, fc * 1.5) * np.hanning(k) * g * .55 * net  # s, ch, f
        elif c in (2, 3): k = int(.02 * SR); i = int((t + tc * .6) * SR); fc = r.choice([1500, 2600, 4200]); C[i:i + k] += passe(r.standard_normal(k), fc * .6, fc * 1.6) * np.exp(-np.arange(k) / 200) * g * .9 * net  # k, t, p
        P.append((t + tc, V[r.integers(len(V))])); A += [(t, 0. if c < 4 else g * .25), (t + tc, g * .15 if c < 4 else g * .5), (t + tc + d * .18, g), (t + d * .8, g * .7), (t + d, g * .1)]; H.append((t + d * .4, ph * r.uniform(1 - chant, 1 + chant))); t += d
    P = P or [(0, 'a')]; e = np.interp(np.arange(n) / SR, *zip(*A)); e = passe(e, None, 40, 1); f = f0 * np.interp(np.arange(n) / SR, *zip(*H)) * (1 + .012 * lent(r, n, 5)); x = bruit(r, n, -2) if src == 'souffle' else glotte(r, f, rauque, 0, .06) if src == 'voix' else choeur(r, f, 3, 9) + .05 * r.standard_normal(n)
    tp = np.array([p[0] / l for p in P]); F = [np.log(np.array([VOYELLES[p[1]][i] * r.uniform(.94, 1.06) for p in P]) / taille * (1.12 if src == 'souffle' else 1)) for i in range(4)]; G = (.8, 1, .75, .5) if src == 'souffle' else (1, .72, .45, .3)
    def m(t, fr):
        o = .02 / (1 + (fr / 5000) ** 2)
        for i in range(4): o = o + G[i] * np.exp(-.5 * (np.log2(np.maximum(fr, 5) / np.exp(np.interp(t, tp, F[i]))) / (.13 - .012 * i)) ** 2)
        return o
    y = masque(x, m, 1024); y = y / (np.abs(y).std() + 1e-9) * .2 * e; return y + C[:n] * .16 * (1 if src == 'souffle' else .8)
def loin(x, dist, dur=1.2, clair=.35): return passe(salle(x, dur, min(.85, .2 + dist * .6), clair, .6, False), 120, 9000 / (1 + 2.2 * dist), 1)  # éloigne : aigus mangés par l'air, plus de salle
@son
def chuchotis(r, l=3., n=3, taille=1., grave=0., debit=4.2, dist=.2, inv=0):  # murmures qui se chevauchent
    o = np.zeros(int(l * SR))
    for i in range(n): x = parole(r, l, 'souffle', debit=debit * r.uniform(.8, 1.2), taille=taille * r.uniform(.88, 1.14), pause=.12 + .08 * n / 3); x = x[::-1] if inv and i % 2 else x; o += loin(x, dist * r.uniform(.4, 1.6)) * r.uniform(.5, 1)
    if grave: o += passe(parole(r, l, 'voix', 62, debit * .8, taille * 1.35, .1, .06, .9), 50, 1600) * grave
    return o
@son
def brouhaha(r, l=19., n=16, dist=.5, f=(95, 230), debit=4.6, vif=.0):  # une salle qui parle : beaucoup de bouches, aucune phrase
    o = np.zeros(int(l * SR))
    for i in range(n): f0 = np.exp(r.uniform(*np.log(f))); o += loin(parole(r, l, 'voix', f0, debit * r.uniform(.8, 1.25), 1.12 - .24 * (f0 > 150) - .1 * (f0 > 260), r.uniform(.15, .4), .1 + vif, .25), dist * r.uniform(.5, 1.5), 1.1) * r.uniform(.3, 1) * np.clip(.7 + .5 * lent(r, len(o), .25), .1, 1.4)
    return o
# ---- ambiances
@son
def vent_siffle(r, l=19., lo=260, hi=900, larg=.07, vie=.35, corps=.35):  # le vent dans une fente : bruit serré dans des résonances qui glissent, par rafales
    n = int(l * SR); g = np.clip(.6 + .7 * lent(r, n, vie), .12, 1.8); o = np.zeros(n)
    for i in range(3): k = int(l * .55) + 3; w = np.exp(np.cumsum(r.normal(0, .16, k))); c = np.exp((np.log(lo) + np.log(hi)) / 2) * w / np.exp(np.log(w).mean()) * (1, 1.5, 2.3)[i]; c = np.clip(c, lo, hi * 2.2); gi = np.interp(np.arange(n), np.linspace(0, n, 40), .55 + .45 * g[::max(1, n // 40)][:40] if len(g[::max(1, n // 40)]) >= 40 else 1); o += masque(bruit(r, n, -1), bande([(j / (k - 1), float(v)) for j, v in enumerate(c)], larg * (1 + .5 * i))) * g ** (1.4 + .5 * i) * gi * (1, .5, .22)[i]
    return o / (o.std() + 1e-9) * .1 + corps * .1 * norme_e(masque(bruit(r, n, -5), bas([(j / 8, float(r.uniform(180, 700))) for j in range(9)], 1.5))) * (.5 + .5 * g)
def norme_e(x): return x / (x.std() + 1e-9)
@son
def piece(r, l=19., f=110, clair=700, reso=3, prof=.5):  # l'air d'un lieu fermé : grave qui respire, quelques résonances de murs
    n = int(l * SR); o = norme_e(masque(bruit(r, n, -6), bas(clair, 1.6)))
    for i in range(reso): fc = f * (1, 1.5, 2.02, 2.7, 3.4)[i] * r.uniform(.96, 1.04); o += norme_e(masque(bruit(r, n, -2), bande(fc, .05), 8192)) * (.5, .32, .2, .13, .1)[i] * np.clip(.6 + prof * lent(r, n, .18), .05, 1.5)
    return o
@son
def bourdon(r, l=19., f=55., notes=(0, 7, 12), clair=700, cents=12, vie=.15, air=.12, sat=1.6):  # nappe grave : scies désaccordées qui battent, filtre qui respire, air
    n = int(l * SR); o = np.zeros(n)
    for i, k in enumerate(notes): o += choeur(r, np.full(n, f * 2 ** (k / 12)), 4, cents, .15) / (1 + .45 * i) * np.clip(.75 + .5 * lent(r, n, vie), .05, 1.5)
    o = masque(sature(o, sat), bas([(j / 9, float(clair * np.exp(r.uniform(-.7, .5)))) for j in range(10)], 1.3)); return norme_e(o) + air * norme_e(masque(bruit(r, n, -2), bande([(j / 6, float(r.uniform(500, 2400))) for j in range(7)], .5))) * (.6 + .4 * lent(r, n, .3))
@son
def neon_b(r, l=11., f=100., grain=.5):  # tube fluorescent : secteur 100 Hz riche, ballast qui frise, petits accrocs
    n = int(l * SR); t = T(l); o = sum(np.sin(2 * np.pi * f * k * t + r.uniform(0, 6.28)) * a for k, a in ((1, 1), (2, .55), (3, .3), (4, .42), (6, .2), (8, .16), (11, .1), (15, .07))); z = passe(bruit(r, n, 0), 2500, 9000) * (.5 + .5 * np.sin(2 * np.pi * f * t)) ** 4; a = np.clip(1 + .35 * lent(r, n, 1.2), .3, 1.6); o = o * .5 + z * grain * a
    for _ in range(int(l * 1.4)): i = int(r.integers(0, n - 2400)); k = int(r.uniform(200, 2000)); o[i:i + k] *= r.uniform(.3, .8); o[i:i + 90] += r.standard_normal(90) * np.linspace(1, 0, 90) * .6
    return passe(o, 90)
@son
def gronde_sol(r, l=15., f=48, cailloux=1.):  # le sol qui tremble : grave haché, masses qui roulent
    n = int(l * SR); o = norme_e(masque(bruit(r, n, -6), bande([(j / 12, float(f * np.exp(r.uniform(-.4, .6)))) for j in range(13)], .7))) * np.clip(.7 + .7 * lent(r, n, 3), .1, 2); src = passe(bruit(r, SR * 3, -4), 90, 1800); o += cailloux * .8 * norme_e(grains(r, src, l, .09, 26, (.4, 1.6))) * np.clip(.4 + .8 * lent(r, n, .6), 0, 2); return sature(o, 1.5)
@son
def machine_b(r, l=19., f=49., souffle_=.5, pulse=0.):  # soufflerie ou transformateur : moteur, pales, air dans la gaine
    n = int(l * SR); fr = f * (1 + .004 * lent(r, n, .4)); o = masque(choeur(r, fr, 3, 5) + .6 * choeur(r, fr * 3.02, 2, 8) + .25 * choeur(r, fr * 7.1, 2, 10), bas(420, 1.5)); a = norme_e(masque(bruit(r, n, -3), bande([(j / 5, float(r.uniform(300, 520))) for j in range(6)], 1.1))); w = 1 + .25 * np.sin(2 * np.pi * np.cumsum(fr) / SR / 4); o = norme_e(o) + souffle_ * a * w
    return o * (1 - pulse * (.5 + .5 * np.sin(2 * np.pi * .31 * T(l)))) if pulse else o
def siffler(r, l, notes, souffle_=.5, vib=(5.2, .011)):  # notes : (temps, demi-tons depuis mi5 659 Hz, durée) ; glissés, vibrato qui s'installe, air autour du ton
    n = int(l * SR); f = np.zeros(n); a = np.zeros(n); t = T(l); last = notes[0][1]
    for q, k, d in notes:
        i, m = int(q * SR), int(d * SR); m = min(m, n - i); u = np.arange(m) / SR; g = np.exp(-u / .035); f[i:i + m] = k + (last - k) * g + .25 * np.exp(-u / .08) * r.normal(0, .6); a[i:i + m] = np.maximum(a[i:i + m], np.minimum(1, u / .07) * np.minimum(1, (d - u) / .11).clip(0) * r.uniform(.75, 1)); f[i:i + m] += np.clip(u / .5, 0, 1) * vib[1] * 17 * np.sin(2 * np.pi * vib[0] * u + r.uniform(0, 6)); last = k; f[i + m:] = k
    F = 659.26 * 2 ** ((f + .06 * lent(r, n, 3)) / 12); p = 2 * np.pi * np.cumsum(F) / SR; a = passe(a, None, 25, 1).clip(0); am = 1 + .12 * lent(r, n, 9); o = (np.sin(p) + .09 * np.sin(2 * p + .4) + .03 * np.sin(3 * p)) * a * am
    w = bruit(r, n, 0); c = passe(w * np.exp(-1j * 0).real, None, 220, 1); air = 2 * (passe(bruit(r, n, 0), None, 140, 1) * np.cos(p) + passe(bruit(r, n, 0), None, 140, 1) * np.sin(p)); return o + souffle_ * (norme_e(air) * .16 * a + norme_e(passe(w, 1800, 7000)) * .012 * a ** .5)
@son
def sifflote(r, l=22.6):  # quelqu'un sifflote une berceuse triste, seul dans une grande maison
    A = [(0, -7, .9), (1, -4, .45), (1.5, 0, 1.3), (3, -1, .45), (3.5, 0, .45), (4, -4, 1.7), (6.4, -7, .9), (7.4, -4, .45), (7.9, 0, .9), (8.9, 3, .45), (9.4, 1, .45), (9.9, 0, 1.9), (12.6, 5, .9), (13.6, 3, .45), (14.1, 0, 1.2), (15.5, 1, .45), (16, 0, .45), (16.5, -4, 1.2), (17.9, -5, .45), (18.4, -7, 1.4)]
    o = siffler(r, l, [(q + .3 + r.normal(0, .02), k, d * .95) for q, k, d in A]); return salle(o, 2.4, .5, .4, .7, False)
# ---- gestes d'air, chocs, montées
@son
def whoosh(r, l=.4, f=(500, 1500, 400), larg=.55, pic=.45, corps=.5, sifflet=0., battement=0):  # un objet fend l'air : bruit dont la couleur suit la vitesse, léger creux de phase
    n = int(l * SR); t = np.linspace(0, 1, n); e = np.where(t < pic, (t / pic) ** 2.2, np.maximum(0, (1 - t) / (1 - pic)) ** 1.7); x = masque(bruit(r, n, -1.5), bande([(0, f[0]), (pic, f[1]), (1, f[2])], larg), 1024); x = norme_e(x); d = (np.interp(t, [0, pic, 1], [.0032, .0006, .0038]) * SR); ix = np.arange(n) - d; j = np.clip(ix.astype(int), 0, n - 2); x = x + .5 * (x[j] * (1 - ix % 1) + x[j + 1] * (ix % 1))
    x += corps * norme_e(masque(bruit(r, n, -5), bande([(0, f[0] * .3), (pic, f[1] * .28), (1, f[2] * .3)], .8), 1024))
    if sifflet: x += sifflet * norme_e(masque(bruit(r, n, 0), bande([(0, f[0] * 2.4), (pic, f[1] * 2.2), (1, f[2] * 2.2)], .05), 1024))
    if battement: x *= (.25 + .75 * np.abs(np.sin(np.pi * battement * t * l)) ** 1.5)
    return x * e
@son
def boum(r, l=1.4, f=(110, 38), chute=.7, clac=.5, sale=.4, queue=.4):  # coup grave : membrane qui descend, claquement, poussière
    t = T(l); fr = f[1] + (f[0] - f[1]) * np.exp(-t / .045); o = np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(l, .002, .02, chute, 5) + .4 * np.sin(2 * np.pi * np.cumsum(fr * 1.52) / SR + 1) * env(l, .002, 0, chute * .5, 5); o = sature(o, 2 + 2 * sale); n = len(t)
    o += clac * .7 * norme(passe(r.standard_normal(n), 300, 5000)) * env(l, .001, .004, .05, 5) + queue * .6 * norme(masque(bruit(r, n, -4), bas([(0, 1800), (.3, 420), (1, 140)], 2))) * env(l, .01, .05, chute * 1.3, 4); return o
@son
def montee(r, l=2., f=(110, 440), notes=(0, 1, 6, 13), bruit_=.6, trem=0., coupe=True, clair=5200, puiss=2.2):  # la tension monte : cordes désaccordées en glissando, souffle qui s'ouvre
    n = int(l * SR); t = np.linspace(0, 1, n); o = np.zeros(n)
    for i, k in enumerate(notes): g = t ** (1.3 + .3 * r.random()); o += choeur(r, f[0] * (f[1] / f[0]) ** g * 2 ** (k / 12), 4, 22, 2.) * (1 + .3 * lent(r, n, 9))
    o = masque(norme_e(o) + bruit_ * norme_e(bruit(r, n, -2)), bas([(0, 300), (.6, 1500), (1, clair)], 1.6)); o = norme_e(o) * t ** puiss
    if trem: o *= 1 - trem * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(6 + 12 * t) / SR))
    if coupe: k = int(.012 * SR); o[-k:] *= np.linspace(1, 0, k)
    return o
@son
def archets(r, l=1.8, f=311., notes=(0, 1, 6, 11), att=.012, chute=1.1, clair=6500, frotte=.5, glisse=0., vib=.35):  # archets dissonants, joués fort près du chevalet
    n = int(l * SR); t = T(l); o = np.zeros(n)
    for k in notes:
        fr = f * 2 ** ((k + glisse * np.minimum(1, t / l) + .12 * vib * np.sin(2 * np.pi * r.uniform(5, 7) * t + r.uniform(0, 6)) + .1 * lent(r, n, 14)) / 12); s = choeur(r, fr, 3, 9, 3.); a = passe(r.standard_normal(n), 1200, 8000) * (.5 + .5 * np.abs(scie(fr))); o += (norme_e(s) + frotte * .5 * norme_e(a)) * env(l, att * r.uniform(.7, 2), .06, chute * r.uniform(.8, 1.2), 3.4)
    o = cloches_eq(o, (280, 1.4, 4), (460, 2, 3), (1150, 1.6, 4), (2800, 1.2, 5), (4300, 2, -3)); return masque(o, bas([(0, clair), (.3, clair * .6), (1, clair * .3)], 1.4))
# ---- bêtes et voix
@son
def cri(r, l=1.8, f=((0, 180), (.15, 420), (.6, 380), (1, 140)), v=('a', 'e'), taille=1.15, rauque=.7, sous=.4, souffle=.35, sat=3., gorge=1., att=.04, fin=.35, dech=.5):  # gueule qui hurle : cordes vocales déchirées, formants qui s'ouvrent, bave et air
    n = int(l * SR); t = np.linspace(0, 1, n); fr = np.exp(np.interp(t, [p[0] for p in f], np.log([p[1] for p in f]))) * (1 + .03 * lent(r, n, 6)); g = glotte(r, fr, rauque, sous, .08) + .55 * glotte(r, fr * 1.493 * (1 + .01 * lent(r, n, 4)), rauque, 0, 0) * dech + .5 * glotte(r, fr * .502, min(1, rauque * 1.3), sous, 0) * gorge
    a = norme_e(passe(r.standard_normal(n), 400, 9000)) * (.6 + .4 * np.abs(np.interp(np.arange(n), np.arange(0, n, 64), r.standard_normal(len(np.arange(0, n, 64)))))); x = norme_e(g) + souffle * a; y = masque(x, formants(v[0], v[-1], taille, .17, (1, .85, .6, .45), .05, lambda q: np.clip(q * 1.6, 0, 1)), 1024); e = np.minimum(1, t * l / att) * np.minimum(1, (1 - t) * l / fin) ** 1.4 * (1 + .22 * lent(r, n, 11)); y = sature(norme_e(y) * e, sat, .15); y = passe(y, 45); return y * np.minimum(1, (1 - t) * l / (fin * .6))
@son
def grognement(r, l=2., f=(58, 74, 50), taille=1.5, coups=26, v=('grr', 'o'), souffle=.5, sat=2.5):  # gorge grave qui roule : battement lent des cordes, poitrine, air
    n = int(l * SR); t = np.linspace(0, 1, n); fr = np.interp(t, np.linspace(0, 1, len(f)), f) * (1 + .05 * lent(r, n, 5)); g = glotte(r, fr, .9, .5, .05); c = coups * (1 + .2 * lent(r, n, 2)); w = .35 + .65 * np.abs(np.sin(np.pi * np.cumsum(c) / SR)) ** .7; x = norme_e(g) * w + souffle * norme_e(passe(r.standard_normal(n), 200, 5000)) * w ** 2; y = masque(x, formants(v[0], v[-1], taille, .22, (1, .7, .4, .2), .08), 2048); e = np.sin(np.pi * np.clip(t, 0, 1) ** .7) ** .7; return passe(sature(norme_e(y) * e * (1 + .2 * lent(r, n, 7)), sat, .1), 40)
@son
def rire_s(r, l=3., f0=95., debit=4.6, taille=1.25, rauque=.6, desc=.75, v='a', souffle=.25, n_=None, sat=2.):  # rire : bouffées de gorge qui descendent, reprises d'air
    n = int(l * SR); o = np.zeros(n); t = .06; k = 0; K = n_ or int(l * debit * .8); f = f0 * 1.12
    while t < l - .25 and k < K:
        d = r.uniform(.8, 1.15) / debit * (1 + .5 * k / K); m = int(d * SR); u = np.linspace(0, 1, m); fr = f * (1.12 - .3 * u) * r.uniform(.94, 1.06); g = norme_e(glotte(r, fr, rauque, .25 * rauque, .08)) * np.where(u < .12, u / .12, np.maximum(0, 1 - (u - .12) / .58)) ** 1.3 + souffle * norme_e(passe(r.standard_normal(m), 500, 6000)) * np.exp(-((u - .06) / .1) ** 2) * 1.6 + .3 * souffle * passe(r.standard_normal(m), 600, 4000) * (u > .55) * np.sin(np.pi * (u - .55).clip(0) / .45)
        i = int(t * SR); q = min(m, n - i); o[i:i + q] += (g * (1 - .45 * k / K) * r.uniform(.8, 1.1))[:q]; t += d; f *= desc ** (1 / K); k += 1
        if k in (int(K * .55),): t += .28
    y = masque(o, formants(v, 'eu' if v == 'a' else v, taille, .15, (1, .8, .45, .3), .04), 1024); return sature(y, sat, .1)
@son
def souffle_v(r, l=2.6, temps=((.05, 1.1, 'in'), (1.3, 1.2, 'out')), taille=1., rale=0., trembl=0., v='eu'):  # respiration : aspirations claires, expirations basses, râle au fond
    n = int(l * SR); o = np.zeros(n)
    for q, d, k in temps: m = int(d * SR); u = np.linspace(0, 1, m); e = np.sin(np.pi * u ** (.8 if k == 'in' else .55)) ** 1.4 * (1 if k == 'out' else .7); x = norme_e(masque(bruit(r, m, -1), formants(v if k == 'out' else 'i', 'a' if k == 'out' else 'e', taille * (1 if k == 'out' else .85), .3, (1, .9, .6, .5), .12), 1024)) * e * (1 + trembl * np.sin(2 * np.pi * r.uniform(7, 10) * u * d + 1)); x += rale * norme_e(masque(norme_e(glotte(r, np.full(m, 48.) * (1 + .2 * lent(r, m, 6)), 1., .6, .3)), formants('grr', 'o', taille * 1.3, .25, (1, .7, .3, .2), .05), 2048)) * e; i = int(q * SR); j = min(m, n - i); o[i:i + j] += x[:j]
    return o
# ---- magie, énergie
@son
def scintille(r, l=2.4, f=880., notes=(0, 7, 12, 16, 19, 24), dens=16, air=.35, chute=1.1, monte=0, att=0., verre=1.):  # poussière de verre et d'air : partiels inharmoniques, chacun à son heure
    o = np.zeros(int((l + 1.5) * SR)); K = int(dens * l * .7)
    for j in range(K): u = (j + r.uniform(0, .8)) / K; t0 = att + u * l * .62; k = notes[int(u * len(notes) * .999)] if monte > 0 else notes[::-1][int(u * len(notes) * .999)] if monte < 0 else notes[r.integers(len(notes))]; f1 = f * 2 ** ((k + r.normal(0, .06)) / 12) * r.choice([1, 1, 2, .5]); d = r.uniform(.4, 1) * chute; x = modes(r, d * 1.3, [f1, f1 * 2.756, f1 * 5.404, f1 * 8.9], [d, d * .5, d * .22, d * .1], [1, .35 * verre, .2 * verre, .08 * verre]) * np.minimum(1, T(d * 1.3) / .003); i = int(t0 * SR); m = min(len(x), len(o) - i); o[i:i + m] += x[:m] * r.uniform(.25, 1) * (1 - .4 * u)
    n = len(o); a = norme_e(masque(bruit(r, n, -1), bande([(0, f * 2), (.4, f * 5), (1, f * 3)], .7))) * np.interp(np.linspace(0, 1, n), [0, .18, .5, 1], [0, 1, .4, 0]); return salle(o / (o.std() + 1e-9) * .1 + a * .1 * air, 1.8, .45, .8, .6, False)[:int(l * SR)]
@son
def nappe_douce(r, l=3., f=220., notes=(0, 4, 7, 11, 14), clair=1800, att=.5, air=.15):  # accord chaud, tenu par un chœur sans mots
    n = int(l * SR); t = np.linspace(0, 1, n); o = np.zeros(n)
    for i, k in enumerate(notes): o += norme_e(choeur(r, np.full(n, f * 2 ** (k / 12)), 5, 9, .5)) / (1 + .25 * i) * np.clip((t * l - .06 * i) / att, 0, 1)
    o = norme_e(masque(o, bas([(0, clair * .3), (.35, clair), (1, clair * .35)], 1.4))) + .5 * norme_e(masque(o, formants('ou', 'an', 1, .2, (1, .6, .2, .1), .02))) + air * norme_e(passe(r.standard_normal(n), 2500, 9000)); return salle(o * np.sin(np.pi * np.clip(t, 0, 1) ** .6) ** .8, 1.8, .4, .5, .7, False)
@son
def rupture(r, l=2.2, f=70., sens=1, grain=.5, metal=.4, mod=7.):  # l'espace se tord : modulation en anneau, peigne mobile, phase qui dérape
    n = int(l * SR); t = np.linspace(0, 1, n); u = t if sens > 0 else 1 - t; x = choeur(r, f * 2 ** (1.6 * u + .15 * lent(r, n, mod)), 5, 30, 3.) + .8 * norme_e(bruit(r, n, -2)); y = norme_e(masque(x, lambda q, fr: .08 + np.exp(-.5 * (np.log2(np.maximum(fr, 5) / (260 * 2 ** (3.2 * (q if sens > 0 else 1 - q)))) / .7) ** 2) * (.5 + .5 * np.cos(2 * np.pi * fr * (.0011 + .004 * np.sin(np.pi * q * 2.3) ** 2))) ** 2, 1024)); y = y + metal * y * np.sin(2 * np.pi * np.cumsum(180 + 900 * u + 160 * lent(r, n, 9)) / SR)
    if grain: y = y * (1 - grain * .5) + grain * norme_e(grains(r, y, l, .05, 60, (.5, 1.8)))
    return sature(y * np.sin(np.pi * t ** (.8 if sens > 0 else .5)) ** .8, 1.8)
@son
def arc(r, l=1., dens=60, f=100., corps=.6, clair=6500, chute=.8):  # arc électrique : décharges serrées, secteur qui ronfle
    n = int(l * SR); o = np.zeros(n + 4000); t = 0.
    while t < l: i = int(t * SR); k = int(r.uniform(.0008, .012) * SR); a = r.uniform(.15, 1) ** 2; o[i:i + k] += passe(r.standard_normal(k + 8), 900, clair * r.uniform(.7, 1.6))[:k] * np.exp(-np.arange(k) / (k * .3)) * a * 2.5; t += r.exponential(1 / dens)
    o = o[:n]; w = scie(np.full(n, f)) + .6 * scie(np.full(n, f * 2.004)); z = np.clip(.5 + 1.1 * lent(r, n, 18), 0, 2); o += corps * .5 * passe(sature(w * z, 4), 180, 5200, 1) * (.4 + .6 * np.abs(np.interp(np.arange(n), np.arange(0, n, 300), r.standard_normal(len(range(0, n, 300)))))); return o * env(l, .001, l * .35, chute, 3)
@son
def ton_net(r, l=.4, f=(880,), t_=(0.,), d=.14, partiels=((1, 1), (2, .22), (3, .1), (4.02, .05)), bois=.25, larg=.0, ech=.35):  # signal d'appareil : ton plein à partiels doux, corps de haut-parleur, petite pièce
    o = np.zeros(int(l * SR))
    for q, fr in zip(t_, f):
        n = int(min(d * 1.6, l - q) * SR); t = np.arange(n) / SR; e = np.minimum(1, t / .004) * np.minimum(1, (d * 1.6 - t).clip(0) / (d * .7)); x = sum(a * np.sin(2 * np.pi * fr * p * (1 + larg * .004 * np.sin(2 * np.pi * 5.5 * t)) * t + r.uniform(0, 6)) + a * .6 * np.sin(2 * np.pi * fr * p * 1.0032 * t) for p, a in partiels) * e; x[:int(.004 * SR)] += passe(r.standard_normal(int(.004 * SR)), 1500, 7000) * bois * .6; i = int(q * SR); o[i:i + n] += x
    o = cloches_eq(passe(o, 220, 9000, 1), (900, 1.2, 3), (2600, 2, 3)); return salle(o, .5, ech, .6, .3, False)
@son
def servo(r, l=.5, f=(180, 420, 240), grain=.4, jeu=.5):  # petit moteur : engrenage qui chante, charge qui varie, dents
    n = int(l * SR); fr = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f)), f) * (1 + .015 * lent(r, n, 20)); o = scie(fr) * .5 + .7 * scie(fr * 6.01) * .35 + .4 * np.sin(2 * np.pi * np.cumsum(fr * 11.3) / SR) * .4; z = norme_e(passe(r.standard_normal(n), 1500, 8000)) * np.maximum(0, scie(fr * 2)) ** 3; o = norme_e(cloches_eq(passe(o, 200, 7000, 1), (1300, 3, 7), (2900, 4, 6), (4700, 5, 4))) + grain * z; t = T(l); e = np.minimum(1, t / .012) * np.minimum(1, (l - t) / .04); k = int(.02 * SR); c = passe(r.standard_normal(k), 700, 6000) * np.exp(-np.arange(k) / 200) * jeu * 3; o *= e; o[:k] += c; o[-k:] += c[::-1] * .0 + c * .7; return o
@son
def energie(r, l=1.6, f=(70, 520), sens=1, clair=4200, pulse=0., grain=.35, puiss=1.4):  # montée ou chute d'une machine : dynamo riche, sifflement, courant qui frise
    n = int(l * SR); t = np.linspace(0, 1, n); u = t if sens > 0 else 1 - t; fr = f[0] * (f[1] / f[0]) ** (u ** 1.3); o = norme_e(choeur(r, fr, 4, 14, 1.) + .5 * choeur(r, fr * 2.997, 3, 10, 1.)) + .3 * np.sin(2 * np.pi * np.cumsum(fr * 8.02) / SR); o = masque(o + grain * norme_e(bruit(r, n, -1)) * (.5 + .5 * np.abs(scie(np.full(n, 100.)))), bas([(q, float(260 * (clair / 260) ** (q if sens > 0 else 1 - q))) for q in np.linspace(0, 1, 9)], 1.6)); o = norme_e(o) * (t ** puiss if sens > 0 else (1 - t) ** puiss * np.minimum(1, t * l / .01))
    if pulse: o *= .55 + .45 * np.sin(2 * np.pi * np.cumsum(pulse * (1 + 2 * u)) / SR)
    if sens > 0: k = int(.02 * SR); o[-k:] *= np.linspace(1, 0, k)
    return sature(o, 1.6)
@son
def rayon(r, l=1.4, f=(900, 140), corps=.8, brule=.7):  # tir d'énergie : claquement d'air, faisceau qui descend, braise
    n = int(l * SR); t = T(l); fr = f[1] + (f[0] - f[1]) * np.exp(-t / .11); x = norme_e(choeur(r, fr, 5, 25, 4.)); y = x * np.cos(2 * np.pi * np.cumsum(fr * 1.417) / SR) * .8 + x * .6; y = norme_e(masque(y, bas([(0, 9000), (.2, 3800), (1, 500)], 1.5), 1024)) * env(l, .002, .12, .55, 4); b = norme_e(masque(bruit(r, n, -1), bande([(0, 3800), (.3, 1700), (1, 600)], .8), 1024)) * env(l, .001, .06, .7, 4); s = np.sin(2 * np.pi * np.cumsum(42 + 110 * np.exp(-t / .06)) / SR) * env(l, .002, .05, .5, 4) * 1.6; return sature(y + brule * b + corps * s, 2.2)
@son
def coeur_b(r, l=1., f=(58, 46), ecart=.27, chair=.5):  # deux battements entendus de l'intérieur du corps
    o = np.zeros(int(l * SR))
    for q, g, fo in ((.012, 1, f[0]), (.012 + ecart, .72, f[1])): d = .34; t = T(d); x = np.sin(2 * np.pi * np.cumsum(fo + 46 * np.exp(-t / .018)) / SR) * env(d, .006, .03, .13, 3.5) + chair * .5 * norme(passe(bruit(r, len(t), -3), 60, 340)) * env(d, .004, .012, .06, 4); i = int(q * SR); m = min(len(x), len(o) - i); o[i:i + m] += (sature(x, 2.2) * g)[:m]
    return o
@son
def acouphene_s(r, l=4., f=3900.):  # l'oreille siffle : trois tons très proches qui battent, monde étouffé derrière
    n = int(l * SR); t = T(l); o = sum(np.sin(2 * np.pi * np.cumsum(f * k * (1 + .0012 * lent(r, n, 1.5))) / SR) * a for k, a in ((1, 1), (1.0041, .8), (1.0093, .5), (1.52, .2), (.501, .16))) * .3 + .1 * norme_e(passe(r.standard_normal(n), f * .92, f * 1.08)); return (o + .5 * norme_e(masque(bruit(r, n, -5), bas(260, 2)))) * np.minimum(1, t / .05) * np.exp(-t / l * 2.4)
@son
def larsen_s(r, l=2., f=1180., monte=.35):  # micro trop près de l'enceinte : le ton naît du souffle, se cale, sature
    n = int(l * SR); t = T(l); fr = f * (1 + .035 * np.exp(-t / .12) + .0025 * np.sin(2 * np.pi * 6.1 * t) + .002 * lent(r, n, 8)); e = np.minimum(1, (t / monte)) ** 2.4 * np.minimum(1, (l - t).clip(0) / .22) ** 1.5; o = (np.sin(2 * np.pi * np.cumsum(fr) / SR) + .5 * np.sin(2 * np.pi * np.cumsum(fr * 1.498) / SR) * np.clip((t - .3) / .4, 0, 1)) * e; o = sature(o + .06 * norme_e(passe(r.standard_normal(n), 300, 5000)) * np.minimum(1, t / .05), 2.4); o = cloches_eq(passe(o, 350, 6500, 1), (1700, 1.5, 4), (3200, 2, 3)); return salle(o * np.minimum(1, (l - t).clip(0) / .1), 1.1, .35, .6, .7, False)
@son
def parasites(r, l=1.5, voix=.6, bruit_=1., coupures=9, bp=(420, 3400)):  # haut-parleur mural : souffle, voix hachée incompréhensible, relais
    n = int(l * SR); x = voix * norme_e(parole(r, l, 'voix', r.uniform(105, 170), 5, 1.05, .08, .1, .3)) + bruit_ * .5 * norme_e(bruit(r, n, -1)) * (.7 + .5 * lent(r, n, 12)); g = np.ones(n)
    for _ in range(coupures): i = int(r.integers(0, max(1, n - 3000))); g[i:i + int(r.uniform(.01, .07) * SR)] *= r.uniform(0, .25)
    x = sature(passe(x * passe(g, None, 300, 1), *bp, 3), 4); k = int(.006 * SR); c = passe(r.standard_normal(k), 800, 4000) * np.exp(-np.arange(k) / 60) * 2; x[:k] += c; x[-k * 6:-k * 5] += c; return cloches_eq(x, (1000, 1.5, 3), (2100, 2.5, 4)) * np.minimum(1, (l - T(l)) / .03)
@son
def numerique(r, l=.8, dens=22, grave=.4, src=None, clair=7000):  # signal qui se corrompt : tranches répétées, gelées, décalées d'un souffle et d'un ton riches
    m = int(.6 * SR); b = norme_e(masque(choeur(r, np.interp(np.linspace(0, 1, m), [0, .5, 1], [90, 260, 60]), 4, 30, 6.) + .7 * bruit(r, m, -1), bande([(0, 400), (.5, 2600), (1, 900)], 1.1), 1024)); n = int(l * SR); o = np.zeros(n + SR); t = 0.
    while t < l: k = int(r.uniform(.006, .05) * SR); i = int(r.integers(0, m - k)); rep = int(r.integers(1, 7)); g = b[i:i + k] * np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1]) / 24); g = g[np.clip((np.arange(k) * r.choice([1, 1, .5, 1.5])).astype(int), 0, k - 1)]; g = np.tile(g, rep) * r.uniform(.2, 1); j = int(t * SR); o[j:j + len(g)] += g[:len(o) - j]; t += len(g) / SR * r.uniform(.8, 1.3) + (r.uniform(.01, .05) if r.random() < .3 else 0)
    o = o[:n]; o += grave * norme_e(passe(o, None, 160)) * .3; return passe(sature(o, 2.2), 60, clair, 1) * np.minimum(1, (l - T(l)) / .02)
# ---- cloches, papier, foule, mélodies
@son
def airain(r, l=3., f=520., partiels=((.5, 1, .5), (1, .75, 1), (1.19, .6, .55), (1.5, .45, .3), (2, .5, .6), (2.52, .3, .25), (2.67, .3, .25), (3.01, .22, .3), (4.17, .15, .2), (5.43, .1, .14), (6.8, .07, .1)), duree=2.4, frappe=.5, desac=.0015, coups=(0.,), etouffe=0.):  # cloche fondue : hum, prime, tierce, quinte, nominal, battements de masse, coup du battant
    o = np.zeros(int(l * SR))
    for j, q in enumerate(coups):
        m = len(o) - int(q * SR); d = m / SR; x = np.zeros(m)
        for k, dd, g in partiels: ec = 1 + r.uniform(.0006, .0022); dk = duree * dd; x += g * (np.sin(2 * np.pi * f * k * T(d)[:m] * (1 + r.uniform(-desac, desac)) + r.uniform(0, 6)) + .7 * np.sin(2 * np.pi * f * k * ec * T(d)[:m] + r.uniform(0, 6))) * np.exp(-T(d)[:m] * 6.9 / dk)
        x = norme(x) * np.minimum(1, T(d)[:m] / .0012); k = int(.012 * SR); x[:k] += norme(passe(r.standard_normal(k), f * 2, 11000)) * np.exp(-np.arange(k) / 110) * frappe; x *= np.exp(-T(d)[:m] * etouffe); o[-m:] += x * r.uniform(.85, 1)
    return o
@son
def grelot(r, l=3.2, f=1050., cad=24., motif=((0, 1.15), (1.6, 1.15)), corps=.5):  # sonnerie mécanique : marteau qui bat deux timbres, boîtier qui vibre
    n = int(l * SR); o = np.zeros(n + 2 * SR); a = airain(r, 1.4, f, duree=1.1, frappe=.6); b = airain(r, 1.4, f * 1.19, duree=1.1, frappe=.6)
    for q, d in motif:
        for j in range(int(d * cad)): x = (a, b)[j % 2]; i = max(0, int((q + j / cad + r.normal(0, .0012)) * SR)); o[i:i + len(x)] += x * r.uniform(.7, 1) * .5
    o = o[:n]; return cloches_eq(o, (420, 2, 5), (3100, 2, 2)) + corps * .3 * passe(np.abs(o) * r.standard_normal(n), 250, 2500)
@son
def ecriture(r, l=1.4, traits=9, dur_=.5, f=(2600, 5200), bosse=.35):  # pointe sur du papier : le grain chante selon la vitesse, la table répond
    n = int(l * SR); o = np.zeros(n + SR); t = .015; g = r.standard_normal(n + SR); g = passe(g * (np.abs(passe(r.standard_normal(n + SR), None, 900)) ** 1.5), 500, 12000)
    while t < l - .06: d = r.uniform(.4, 1.6) * l / traits * .8; d = min(d, l - t); m = int(d * SR); u = np.linspace(0, 1, m); v = np.sin(np.pi * u ** .8) ** 1.1 * (1 + .4 * lent(r, m, 14)); fc = float(r.uniform(*f)); i = int(t * SR); x = norme_e(masque(g[i:i + m], bande([(0, fc * .7), (.5, fc * 1.25), (1, fc * .8)], 1.05), 512)) * v.clip(0) * r.uniform(.6, 1); o[i:i + m] += x; k = min(m, 1400); o[i:i + k] += bosse * 2 * norme(passe(r.standard_normal(k), 120, 700)) * np.exp(-np.arange(k) / 260); t += d + r.uniform(.0, .06) * dur_
    return o[:n]
@son
def clameur(r, l=2., n_=16, genre='oh', f=(120, 300), dist=.35):  # une salle réagit d'une seule voix : oh (surprise), aie (déception), quoi (murmure)
    n = int(l * SR); o = np.zeros(n); C = {'oh': ((0, .82), (.18, 1.18), (.5, 1.08), (1, .8)), 'aie': ((0, 1.12), (.25, 1.05), (1, .66)), 'hou': ((0, .7), (.4, 1.35), (1, 1.2))}[genre]; V = {'oh': (('o', 'ou'), ('o', 'o'), ('a', 'o')), 'aie': (('a', 'o'), ('an', 'ou'), ('eu', 'o')), 'hou': (('ou', 'a'), ('o', 'a'), ('ou', 'o'))}[genre]
    for j in range(n_): d = r.uniform(.45, .85) * l; m = int(d * SR); q = int(min(abs(r.normal(.08, .09)), l - d - .01) * SR); f0 = np.exp(r.uniform(*np.log(f))); u = np.linspace(0, 1, m); fr = f0 * np.interp(u, *zip(*C)) * (1 + .012 * lent(r, m, 5)); v = V[r.integers(len(V))]; x = masque(glotte(r, fr, .2, 0, .12), formants(v[0], v[1], 1.12 - .26 * (f0 > 170), .15, (1, .75, .4, .3), .03), 1024); x = norme_e(x) * np.sin(np.pi * u ** .55) ** 1.2; y = np.zeros(n); y[q:q + m] = x; o += loin(y, dist * r.uniform(.4, 1.6), 1.2) * r.uniform(.4, 1)
    return o
@son
def fredonne(r, l=4.6, f0=392., notes=((0, 0, .7), (.75, 3, .7), (1.5, 7, 1.1), (2.7, 5, .55), (3.3, 3, .55), (3.9, 0, .7)), taille=.82, v='ou', souffle=.12, vib=.012):  # une enfant fredonne bouche presque fermée
    n = int(l * SR); f = np.full(n, float(notes[0][1])); a = np.zeros(n); last = notes[0][1]
    for q, k, d in notes: i = int(q * SR); m = min(int(d * SR), n - i); u = np.arange(m) / SR; f[i:] = k; f[i:i + m] = k + (last - k) * np.exp(-u / .045) + 17 * vib * np.sin(2 * np.pi * 5.4 * u) * np.clip(u / .4, 0, 1); a[i:i + m] = np.maximum(a[i:i + m], np.minimum(1, u / .06) * np.minimum(1, (d - u).clip(0) / .1)); last = k
    a = passe(a, None, 20, 1).clip(0); g = glotte(r, f0 * 2 ** (f / 12), .06, 0, .03); x = masque(norme_e(g), formants(v, v, taille, .2, (1, .4, .2, .12), .03), 1024); return norme_e(x) * a + souffle * norme_e(passe(r.standard_normal(n), 900, 5000)) * a * .5
@son
def plainte(r, l=2.6, f=520., bouffees=((.05, .5), (.62, .32), (1.0, .3), (1.5, .75)), taille=.85, v=('eu', 'an')):  # sanglots : petites bouffées qui cassent, reprises d'air
    n = int(l * SR); o = np.zeros(n)
    for j, (q, d) in enumerate(bouffees): m = int(d * SR); u = np.linspace(0, 1, m); fr = f * (1.12 - .34 * u ** 1.4) * r.uniform(.92, 1.08) * (1 + .03 * np.sin(2 * np.pi * 8.5 * u * d + 1) + .02 * lent(r, m, 20)); x = masque(norme_e(glotte(r, fr, .35, 0, .25)) + .35 * norme_e(passe(r.standard_normal(m), 700, 8000)), formants(v[0], v[1], taille, .16, (1, .7, .4, .3), .04), 1024); i = int(q * SR); k = min(m, n - i); o[i:i + k] += (norme_e(x) * np.sin(np.pi * u ** .6) ** 1.3 * (1 - .12 * j))[:k]; h = int(.16 * SR); z = i - h; w = norme_e(masque(bruit(r, h, 0), formants('i', 'e', taille, .3), 1024)) * np.hanning(h) * .22; o[max(0, z):i] += w[-(i - max(0, z)):] if i > max(0, z) else 0
    return o
@son
def vibreur_s(r, l=1.3, f=172., pulses=((0, .5), (.72, .5))):  # téléphone qui vibre sur une table
    n = int(l * SR); o = np.zeros(n); t = T(l)
    for q, d in pulses: e = np.clip((t - q) / .025, 0, 1) * np.clip((q + d - t) / .04, 0, 1); fr = f * (1 - .25 * np.exp(-np.maximum(0, t - q) / .03)); s = scie(fr) + .5 * scie(fr * 2.01); o += passe(s, 90, 1800, 1) * e + .5 * norme_e(passe(r.standard_normal(n), 900, 5000)) * np.maximum(0, scie(fr)) ** 4 * e
    return cloches_eq(o, (340, 3, 8), (820, 3, 5), (190, 2, 4))
@son
def lames(r, l=1.6, notes=((0, 0), (.12, 4), (.24, 7)), f=1046.5, force_=.8, pan=0): o = pose(l, *[(q, lame_mus(r, f * 2 ** (k / 12), min(1.6, l - q), force_), r.uniform(.8, 1)) for q, k in notes]); return salle(o, .9, .3, .7, .4, False)  # petites lames d'acier pincées
@son
def siffle_air(r, l=3., notes=((0, -4, .4), (.45, 0, .4), (.9, 3, .7)), souffle_=.5, vib=.011, dur=1.1): return salle(siffler(r, l, notes, souffle_, (5.4, vib)), dur, .3, .5, .5, False)
@son
def hurlement(r, l=5., f=((0, 270), (.12, 470), (.3, 590), (.62, 570), (.85, 470), (1, 330)), taille=1.05, v=('ou', 'o', 'ou')):  # loup au loin : la voix glisse, tient, retombe
    n = int(l * SR); t = np.linspace(0, 1, n); fr = np.exp(np.interp(t, [p[0] for p in f], np.log([p[1] for p in f]))); fr = passe(fr - fr[0], None, 3, 1) + fr[0]; fr = fr * (1 + .006 * np.sin(2 * np.pi * 4.6 * t * l) * np.clip(t * 3, 0, 1) + .006 * lent(r, n, 4)); g = norme_e(glotte(r, fr, .1, 0, .04)) + .8 * np.sin(2 * np.pi * np.cumsum(fr) / SR) + .12 * norme_e(passe(r.standard_normal(n), 500, 3500)); x = masque(g, formants(v[0], v[1], taille, .3, (1, .5, .2, .1), .05, lambda q: np.sin(np.pi * q)), 2048); return norme_e(x) * np.sin(np.pi * t ** .7) ** .8
@son
def voix_machine(r, l=1.5, f0=118., chute=0.):  # élève-machine : la phrase est articulée par un vocodeur, hachée, avec le corps d'un petit haut-parleur
    n = int(l * SR); a = parole(r, l, 'scie', f0, 3.6, .98, .16, .02); b = parole(np.random.default_rng(int(r.integers(1 << 30))), l, 'voix', f0 * 1.005, 3.6, 1.02, .16, .02, .1); x = norme_e(a) + .3 * norme_e(b)
    if chute: t = np.linspace(0, 1, n); j = np.cumsum(1 - chute * t ** 1.3); i = j.astype(int).clip(0, n - 2); x = x[i] * (1 - j % 1) + x[i + 1] * (j % 1)
    h = np.ones(n); k = int(.034 * SR)
    for i in range(0, n - k, k):
        if r.random() < .07: h[i:i + k] = .12
        elif r.random() < .06 and i > k: x[i:i + k] = x[i - k:i]
    x = x * passe(h, None, 400, 1) * (1 + .25 * np.sin(2 * np.pi * 50 * np.arange(n) / SR)); return sature(cloches_eq(passe(x, 260, 5200, 2), (1050, 1.4, 4), (2300, 2, 4)), 2.4) * np.minimum(1, (l - T(l)) / .03)
# ════ ajouts des Tapes : téléphone, frigo, magnétoscope, tube, mains sur le bois et le verre
@son
def tel_cloche(r, l=2.6, d=1.5, f=(1180., 1490.)):  # vieux téléphone : deux timbres frappés tour à tour
    o = np.zeros(int(l * SR)); t = 0.; k = 0
    while t < d:
        x = modes(r, .9, [f[k % 2] * q for q in (1, 2.76, 5.4, 1.006)], (.55, .22, .08, .5), (1, .45, .3, .5), .002); x[:90] += passe(r.standard_normal(90), 2500, 9000) * .8; i = int(t * SR); m = min(len(x), len(o) - i); o[i:i + m] += x[:m] * r.uniform(.8, 1); t += .044 + r.normal(0, .0012); k += 1
    return salle(cloches_eq(o, (900, 1.5, 4)), .5, .12, .5, .3, False)
@son
def tonalite(r, l=6., f=440., trous=0., d=.5): t = T(l); o = np.sin(2 * np.pi * f * t) + .12 * np.sin(2 * np.pi * 2 * f * t) + .05 * np.sin(2 * np.pi * 3 * f * t) + .05 * passe(r.standard_normal(len(t)), 300, 3400); return passe(o * (np.minimum(1, np.minimum((t % trous) / .006, np.maximum(0, d - t % trous) / .006)) if trous else 1), 300, 3400)
@son
def compose(r, l=2.2, n=10):  # numérotation à fréquences vocales
    o = []; A, B = (697, 770, 852, 941), (1209, 1336, 1477)
    for i in range(n): m = int(.085 * SR); t = np.arange(m) / SR; o += [(np.sin(2 * np.pi * A[r.integers(4)] * t) + np.sin(2 * np.pi * B[r.integers(3)] * t)) * np.minimum(1, np.minimum(t, .085 - t) / .003), np.zeros(int(r.uniform(.07, .12) * SR))]
    x = np.concatenate(o); return passe(x + .02 * r.standard_normal(len(x)), 300, 3400)
@son
def frigo(r, l=19., f=49.7, verre=.25):  # compresseur : secteur, tôle qui vibre, une bouteille qui tremble contre une autre
    n = int(l * SR); fr = f * (1 + .0025 * lent(r, n, .3)); p = 2 * np.pi * np.cumsum(fr) / SR; o = np.sin(p) * .6 + np.sin(2 * p + .4) * 1. + .35 * np.sin(4 * p + 1) + .22 * np.sin(6 * p) + .1 * np.sin(9 * p) + .06 * np.sin(14 * p + 2); o *= 1 + .12 * lent(r, n, 1.1); o += .35 * norme_e(passe(r.standard_normal(n), 90, 700)) * (1 + .3 * lent(r, n, .6))
    b = np.maximum(0, np.sin(p)) ** 24; o += verre * .5 * norme_e(resonne(b * r.standard_normal(n), (2350, 3720, 5100), (.02, .015, .01), (1, .6, .3))) * np.clip(.35 + lent(r, n, .5), 0, 1.2); return o
@son
def frigo_fin(r, l=1.9, f=49.7):  # le compresseur lâche : deux secousses, les bouteilles, puis plus rien
    n = int(l * SR); t = T(l); fr = f * np.interp(t, [0, .12, .7, l], [1, 1, .35, .12]); p = 2 * np.pi * np.cumsum(fr) / SR; e = np.interp(t, [0, .1, .45, .85, l], [1, 1, .5, 0, 0]); o = (np.sin(p) + .9 * np.sin(2 * p) + .4 * np.sin(4 * p)) * e
    for q, g in ((.12, 1.), (.31, .8), (.55, .5), (.86, .3)): o += pose(l, (q, boum(r, .4, (95, 52), .12, .25, .2, .1), g * 1.3)); o += pose(l, (q + .02, modes(r, .5, (2350 * r.uniform(.97, 1.03), 3720, 5160), (.16, .1, .06), (1, .6, .3)), g * .16))
    return o
@son
def bobines(r, l=9., f=31., grince=.3):  # moteur du magnétoscope, bande qui frotte, un tour qui accroche
    n = int(l * SR); fr = f * (1 + .01 * lent(r, n, 1.5)); p = np.cumsum(fr) / SR; o = .5 * norme_e(passe(scie(fr * 8), 150, 2600, 1)) + .35 * np.sin(2 * np.pi * p * 25.03) * .5 + .6 * norme_e(passe(r.standard_normal(n), 900, 5200)) * (.7 + .3 * np.sin(2 * np.pi * p / 12)); o += grince * norme_e(resonne(np.maximum(0, np.sin(2 * np.pi * p / 9)) ** 30 * r.standard_normal(n), (1720, 2480), (.05, .04), (1, .7))); return o
@son
def tube(r, l=2.2):  # le tube s'allume : claquement, démagnétisation, électricité sur le verre
    t = T(l); n = len(t); o = pose(l, (0, boum(r, 1., (150, 60), .16, .8, .5, .2), 1.)); p = 2 * np.pi * 50 * t; o += (np.sin(2 * p) + .6 * np.sign(np.sin(p)) * .5 + .4 * np.sin(6 * p)) * np.exp(-t / .33) * np.minimum(1, t / .02) * .8; o += .3 * norme_e(masque(bruit(r, n, 1), bande([(0, 5200), (1, 7600)], .5))) * np.exp(-t / .55) * (.6 + .4 * np.abs(lent(r, n, 60))); return o
@son
def tube_off(r, l=1.1): t = T(l); o = pose(l, (0, boum(r, .5, (120, 55), .1, .9, .4, .1), 1.)); return o + .22 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [0, .5, l], [5200, 900, 300])) / SR) * np.exp(-t / .16) + .2 * norme_e(bruit(r, len(t), 0)) * np.exp(-t / .12)
@son
def avale(r, l=2.1):  # la cassette entre : volet, chariot tiré par le moteur, descente, têtes
    return pose(l, (0, norme(passe(r.standard_normal(2400), 900, 6000) * np.exp(-np.arange(2400) / 300)), .7), (.1, norme(servo(r, .75, (120, 230, 210), .5, .6)), .55), (.86, boum(r, .4, (170, 70), .09, 1., .6, .2), .9), (1.02, norme(servo(r, .5, (260, 420, 330), .4, .5)), .4), (1.5, norme(passe(r.standard_normal(1500), 1400, 7000) * np.exp(-np.arange(1500) / 160)), .55), (1.56, boum(r, .3, (240, 120), .05, 1., .4, .1), .4))
@son
def crache(r, l=1.8): return pose(l, (0, norme(passe(r.standard_normal(1500), 1400, 7000) * np.exp(-np.arange(1500) / 160)), .6), (.12, norme(servo(r, .5, (330, 250, 160), .4, .5)), .45), (.66, boum(r, .4, (190, 80), .08, 1., .6, .2), .9), (.74, norme(servo(r, .55, (210, 230, 110), .5, .6)), .5), (1.32, norme(passe(r.standard_normal(2600), 700, 5200) * np.exp(-np.arange(2600) / 260)), .8))
@son
def frottement(r, l=1., f=(700, 1500, 900), larg=.8, planche=0., e=((0, 0), (.1, 1), (.85, .8), (1, 0)), rugueux=.4):  # une main, un tissu ou du plastique qui glisse ; planche : distance entre deux joints (s)
    n = int(l * SR); u = np.linspace(0, 1, n); o = norme_e(masque(bruit(r, n, -1), bande([(i / (len(f) - 1), x) for i, x in enumerate(f)], larg), 1024)) * (1 + rugueux * lent(r, n, 38)) * np.interp(u, *zip(*e))
    if planche:
        t = planche * .6
        while t < l - .1: k = int(.05 * SR); i = int(t * SR); x = resonne(np.r_[r.standard_normal(60), np.zeros(k * 3)], (310 * r.uniform(.9, 1.1), 760, 1500), (.05, .03, .02), (1, .6, .3)); m = min(len(x), n - i); o[i:i + m] += norme(x)[:m] * 2.2 * r.uniform(.7, 1.1); t += planche * r.uniform(.85, 1.2)
    return o
@son
def couine(r, l=1.3, coups=((.05, .42, 900, 1350), (.62, .38, 1200, 820))):  # doigts sur une vitre humide : collé-glissé
    o = np.zeros(int(l * SR))
    for q, d, a, b in coups: m = int(d * SR); u = np.linspace(0, 1, m); fr = a * (b / a) ** u * (1 + .05 * lent(r, m, 22)); x = passe(scie(fr) * (.5 + .5 * np.clip(lent(r, m, 55) + .6, 0, 1)), 500, 6500) + .5 * norme_e(passe(r.standard_normal(m), 900, 5000)); i = int(q * SR); k = min(m, len(o) - i); o[i:i + k] += (x * np.sin(np.pi * u) ** .6)[:k]
    return cloches_eq(o, (1100, 3, 5), (2300, 3, 4))
@son
def gravier(r, l=2.6, dens=420, e=((0, 0), (.15, 1), (.7, .8), (1, 0)), grave=.35):  # des pneus ou des pas pesants dans le gravier : des centaines de petits chocs
    n = int(l * SR); o = np.zeros(n + 4000); u = 0.
    while u < l: i = int(u * SR); k = int(r.uniform(.002, .009) * SR); o[i:i + k] += passe(r.standard_normal(k + 6), r.uniform(700, 1800), r.uniform(3000, 9000), 1)[:k] * np.exp(-np.arange(k) / (k * .25)) * r.uniform(.1, 1) ** 2; u += r.exponential(1 / dens)
    o = norme_e(o[:n]) + grave * norme_e(passe(r.standard_normal(n), 60, 260)); return o * np.interp(np.linspace(0, 1, n), *zip(*e))
@son
def chute_courant(r, l=2.4): t = T(l); fr = np.interp(t, [0, .5, l], [100, 52, 20]); p = 2 * np.pi * np.cumsum(fr) / SR; return pose(l, (0, boum(r, .7, (120, 48), .14, .9, .5, .3), 1.)) + (np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(5 * p)) * np.interp(t, [0, .02, .6, 1.3, l], [0, .8, .4, 0, 0])
@son
def saute(r, l=.55): n = int(l * SR); x = norme_e(bruit(r, n, -1)) * np.interp(np.linspace(0, 1, n), [0, .02, .2, .25, .6, 1], [0, 1, .5, 1, .3, 0]); w = np.sin(2 * np.pi * np.cumsum(np.interp(np.linspace(0, 1, n), [0, .3, .35, 1], [420, 70, 260, 50])) / SR); return passe(sature(x * .6 + w * np.interp(np.linspace(0, 1, n), [0, .1, 1], [0, .8, 0]), 3), 80, 7000)
@son
def rembobinage(r, l=2.6): n = int(l * SR); u = np.linspace(0, 1, n); fr = np.interp(u, [0, .35, .85, 1], [40, 210, 240, 30]); return (.5 * norme_e(passe(scie(fr * 3.3), 200, 4200, 1)) + .5 * norme_e(masque(bruit(r, n, 0), bande([(0, 1200), (.4, 4800), (.85, 5200), (1, 900)], .6))) + .3 * norme_e(passe(scie(fr * 9.1), 900, 7000, 1))) * np.interp(u, [0, .05, .9, 1], [0, 1, 1, 0])
@son
def mur_nuit(r, l=19., f=52.):  # le fond d'une maison de bois : presque rien, qui respire
    n = int(l * SR); return norme_e(masque(bruit(r, n, -4.5), bas(240, 1.6))) * (1 + .25 * lent(r, n, .15)) + .10 * np.sin(2 * np.pi * f * T(l)) + .05 * norme_e(passe(bruit(r, n, -2), 600, 2600))
@son
def nappe_peur(r, l=24., f=41.): n = int(l * SR); o = norme_e(masque(choeur(r, np.full(n, f), 5, 16, .2) + .7 * choeur(r, np.full(n, f * 1.498), 4, 22, .3) + .4 * choeur(r, np.full(n, f * 2.13), 3, 30, .2), bas([(0, 160), (.45, 420), (.7, 300), (1, 160)], 1.6))) * (1 + .3 * lent(r, n, .25)); return o + .25 * norme_e(masque(bruit(r, n, -2), bande([(0, 900), (.5, 1700), (1, 900)], .18))) * np.clip(.4 + lent(r, n, .4), 0, 1.4)
@son
def racle(r, l=4.4, planche=.44, modes=((412, 18), (1130, 26), (1874, 30), (2960, 34), (4310, 30)), e=((0, 0), (.04, 1), (.9, .85), (1, 0)), aigu=.5):  # un fer lourd traîné sur du bois : le métal chante bas, accroche, tape à chaque joint
    n = int(l * SR); u = np.linspace(0, 1, n); g = np.clip(.55 + .6 * lent(r, n, 7) + .35 * lent(r, n, 41), .05, 2); x = norme_e(bruit(r, n, -2)) * g; o = np.zeros(n)
    for i, (f, q) in enumerate(modes): b, a = sg.iirpeak(f * r.uniform(.97, 1.03), q, fs=SR); o += norme_e(sg.lfilter(b, a, x)) * (1, .8, .6, aigu, aigu * .7)[min(i, 4)] * (1 + .5 * lent(r, n, 13))
    o = norme_e(o) + .55 * norme_e(passe(x, 180, 900)) + .25 * norme_e(passe(r.standard_normal(n) * g, 2500, 8000)); t = planche * .5
    while t < l - .2: i = int(t * SR); k = int(.42 * SR); y = resonne(np.r_[r.standard_normal(90), np.zeros(k)], (168, 412, 1130, 2960), (.07, .16, .22, .12), (1.2, 1, .6, .3)); m = min(len(y), n - i); o[i:i + m] += norme(y)[:m] * 3. * r.uniform(.6, 1.1); t += planche * r.uniform(.8, 1.3)
    return sature(o * np.interp(u, *zip(*e)), 1.3)
@son
def presence_s(r, l=24., f=33.):  # quelqu'un est là : une masse d'air très grave qui bat, un souffle à l'envers presque inaudible
    n = int(l * SR); o = norme_e(masque(choeur(r, np.full(n, f), 4, 11, .1) + .8 * choeur(r, np.full(n, f * 1.0595), 3, 9, .1) + .35 * choeur(r, np.full(n, f * 3.02), 3, 34, .2), bas([(0, 120), (.5, 210), (1, 120)], 1.8))) * (1 + .35 * lent(r, n, .5)); return sature(o, 1.7) + .22 * norme_e(masque(bruit(r, n, -2), bande([(i / 8, float(r.uniform(380, 900))) for i in range(9)], .22))) * np.clip(.3 + lent(r, n, .6), 0, 1.3)
@son
def piqure_s(r, l=2.6, f=392.):  # le regard qui tombe sur toi : archets serrés d'un coup, coup sourd, longue queue qui grince
    a = archets(r, l, f, (0, 1, 6, 11, 13), .006, .85, 5600, .7, -.3, .2); k = min(len(a), int(l * SR)); o = np.zeros(int(l * SR)); o[:k] += norme_e(a)[:k]; b = boum(r, 1.6, (92, 31), .8, .3, .3, .5); m = min(len(b), len(o)); o[:m] += norme(b)[:m] * 3.4; return sature(o, 1.6)
@son
def coup_corps(r, l=1.1, f=(62, 27), d=.16):  # un coup dans la poitrine : presque pas de son, l'air bouge et s'arrête. Aucun claquement, aucune note qui traîne
    n = int(l * SR); t = T(l); fr = f[1] + (f[0] - f[1]) * np.exp(-t / .05); x = np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(l, .007, .035, d, 3.2); x = sature(x, 2.8) + .34 * norme(passe(bruit(r, n, -3), 70, 300)) * env(l, .005, .012, .05, 4); return passe(x, 24, 900) * np.clip((l - t) / .08, 0, 1)
# ════ ajouts de la refonte 0.2 : perles, clés, phalange de métal, orage, petits appareils de la maison
def cercle(x, n):  # replie la fin d'un son sur son début : les queues qui débordent retombent au début de la boucle
    o = np.zeros(n)
    for i in range(0, len(x), n): k = min(n, len(x) - i); o[:k] += x[i:i + k]
    return o
def enboucle(m, x=2.5): k = int(x * SR); t = np.linspace(0, np.pi / 2, k); return np.r_[m[:k] * np.sin(t), m[k:], m[:k] * np.cos(t)]  # boucle parfaite m, préparée pour le fondu de sons_base.traite : sin² + cos² = 1, le niveau ne gonfle pas à la couture
def sec(r, fs, ds, gs, clic=.5, l=None):  # un petit choc : quelques partiels très amortis et un claquement d'une milliseconde
    x = modes(r, l or max(ds) * 1.3, fs, ds, gs, .01); k = min(70, len(x)); x[:24] *= np.linspace(0, 1, 24); x[:k] += norme(passe(r.standard_normal(k + 8), 1500, 12000)[8:]) * np.exp(-np.arange(k) / 18) * clic; return x
def ajoute(o, t, x, g=1.): i = int(t * SR); k = min(len(x), len(o) - i); o[i:i + max(0, k)] += x[:max(0, k)] * g
@son
def perles_s(r, l=1.6, e=((0, .2), (.12, 1), (.45, .7), (1, 0)), fils=16, dens=70, f=(780, 1750), balance=0.):  # rideau de perles : chaque fil cogne son voisin, les perles se suivent en petites grappes ; balance : période du va-et-vient quand personne ne passe plus
    o = np.zeros(int((l + .5) * SR)); F = np.exp(r.uniform(*np.log(f), fils)); t = 0.
    while t < l:
        g = float(np.interp(t / l, *zip(*e))) * ((.5 + .5 * np.cos(2 * np.pi * t / balance)) ** 3.2 if balance else 1); t += r.exponential(1 / dens)
        if r.random() > g: continue
        k = r.integers(fils); q = t; a = g ** .6 * r.uniform(.25, 1) ** 1.5; pas = r.uniform(.011, .034)
        for j in range(int(r.integers(1, 3 + 6 * g))): fr = F[k] * r.uniform(.94, 1.07); ajoute(o, q, sec(r, [fr, fr * 2.31, fr * 4.05, fr * 6.7], [.030, .016, .009, .005], [1, .65, .4, .2], .5), a * r.uniform(.4, 1)); q += pas * r.uniform(.7, 1.4); a *= .82; pas *= 1.06
    return o[:int(l * SR)]
@son
def phalange(r, l=.4, f=2280., d=.075, coups=((0, 1.),), clic=.8):  # un doigt de métal : tige courte, partiels serrés et faux, étouffés par l'articulation
    o = np.zeros(int(l * SR))
    for q, g in coups: h = f * r.uniform(.97, 1.03); ajoute(o, q, sec(r, [h, h * 1.31, h * 1.83, h * 2.62, h * 3.71], [d, d * .8, d * .62, d * .4, d * .25], [1, .7, .85, .5, .3], clic), g); ajoute(o, q + .0035, sec(r, [h * 1.12, h * 2.2], [d * .5, d * .3], [.6, .5], clic * .5), g * .5)
    return o
@son
def cle_s(r, l=.9, f=3150., d=.16, coups=((0, 1.), (.17, .55), (.27, .34), (.335, .2), (.375, .12)), mou=0.):  # petite clé plate en laiton : chaque rebond touche un autre bout, l'anneau puis le panneton
    o = np.zeros(int(l * SR))
    for j, (q, g) in enumerate(coups): P = np.array([1, 1.52, 2.07, 2.83, 3.6]); G = np.array([1, .8, .7, .45, .3]) * r.uniform(.35, 1, 5); x = sec(r, f * P * r.uniform(.985, 1.015), d * np.array([1, .75, .6, .4, .3]) * r.uniform(.6, 1), G, .7); ajoute(o, q, passe(x, None, 5200) if mou else x, g)
    return o
@son
def cle_grattee(r, l=1.35, gestes=((.10, .34, 1.), (.68, .22, .7)), f=2650.):  # la clé cherche l'entrée, gratte les goupilles neuves, bute, ressort
    n = int(l * SR); o = np.zeros(n); ajoute(o, 0, cle_s(r, .2, f * 1.2, .05, ((0, 1.), (.05, .5))), .7)
    for q, d, g in gestes:
        m = int(d * SR); u = np.linspace(0, 1, m); x = norme_e(resonne(r.standard_normal(m) * np.clip(.5 + .7 * lent(r, m, 60), 0, 2), (f, f * 1.62, f * 2.4), (.006, .005, .004), (1, .8, .6))) + .5 * norme_e(passe(r.standard_normal(m), 3000, 9000)); ajoute(o, q, x * np.interp(u, [0, .08, .8, 1], [0, 1, .7, 0]), .16 * g); t = q + .02
        while t < q + d - .02: ajoute(o, t, sec(r, [f * r.uniform(.9, 1.2), f * 1.9, f * 3.1], [.016, .010, .006], [1, .7, .4], .8), g * r.uniform(.35, .8)); t += r.uniform(.028, .062)
        ajoute(o, q + d, sec(r, [410, 940, f * .8, f * 1.4], [.045, .035, .03, .02], [1, .8, .7, .4], .6), g * 1.1)  # elle bute au fond
    ajoute(o, sum(gestes[-1][:2]) + .13, cle_s(r, .3, f * 1.15, .07, ((0, .6), (.06, .35), (.1, .2))), .5); return o
@son
def dechirure(r, l=1.6, coups=((0, .5), (.05, 1.), (.17, .8), (.26, .55), (.45, .35), (.62, .2)), clair=9000):  # la foudre toute proche : l'air se déchire, des centaines de claquements serrés
    n = int(l * SR); o = np.zeros(n + SR); g = np.zeros(n)
    for q, a in coups: g += a * (T(l) >= q) * np.exp(-np.maximum(0, T(l) - q) / r.uniform(.035, .09))
    t = 0.
    while t < l: i = int(t * SR); k = int(r.uniform(.0006, .005) * SR); o[i:i + k] += passe(r.standard_normal(k + 8), 700, clair * r.uniform(.5, 1.1), 1)[8:] * np.exp(-np.arange(k) / (k * .35)) * g[i] * r.uniform(.2, 1) ** 1.5; t += r.exponential(1 / (300 + 1600 * g[i]))
    return salle(o[:n], 1.6, .35, .5, .9, False)
@son
def gouttes(r, l=21., dens=34, f=(1500, 4800), corps=.5):  # la pluie contre un carreau : chaque goutte frappe la vitre, quelques grosses font sonner le cadre
    n = int(l * SR); o = np.zeros(n + SR); t = 0.
    while t < l: h = float(np.exp(r.uniform(*np.log(f)))); a = r.pareto(2.2) * .18 + .05; ajoute(o, t, sec(r, [h, h * 1.74, h * 2.9], [.009, .006, .004], [1, .6, .35], .6), min(a, .9)); a > .4 and ajoute(o, t, sec(r, [r.uniform(280, 420), 760], [.03, .018], [1, .5], 0), min(a, 1) * corps); t += r.exponential(1 / dens)
    return o[:n]
@son
def vitre_tremble(r, l=1.2, f=23., e=((0, 0), (.3, 1), (.8, .8), (1, 0)), fs=(640, 1130, 1870, 2950)):  # un carreau mal mastiqué qui vibre dans son cadre
    n = int(l * SR); fr = f * np.clip(1 + .4 * lent(r, n, 9), .3, 2); p = np.cumsum(fr) / SR; h = np.zeros(n); i = np.nonzero(np.diff(np.floor(p)))[0]; h[i] = r.uniform(.1, 1, len(i)) ** 1.5 * r.choice([-1, 1], len(i)); h = np.convolve(h, r.standard_normal(60) * np.exp(-np.arange(60) / 14))[:n]; return resonne(h, fs, (.05, .045, .035, .02), (1, .8, .6, .4)) * np.interp(np.linspace(0, 1, n), *zip(*e))
@son
def pese(r, l=1.4, f=62., e=((0, 0), (.22, 1), (.7, .85), (1, 0))):  # un poids qui s'appuie sur un panneau de bois : grave qui enfle, fibres qui se tendent
    n = int(l * SR); u = np.linspace(0, 1, n); g = np.interp(u, *zip(*e)); o = norme_e(masque(bruit(r, n, -5), bande([(0, f), (.5, f * 1.35), (1, f)], .5))) * (1 + .5 * lent(r, n, 9)) * g; t = l * .12
    while t < l * .85: ajoute(o, t, sec(r, [r.uniform(210, 330), r.uniform(520, 700), 1240], [.05, .03, .02], [1, .6, .3], .25), r.uniform(.5, 1.6) * float(np.interp(t / l, *zip(*e)))); t += r.exponential(.09) + .025
    return o
@son
def disque(r, L=14.4, tours=8, faux=17.):  # un vieux disque : huit mesures à trois temps écrites pour le jeu, jouées par une boîte à musique dont le peigne est un peu faux ; un tour de plateau dure 1,8 s
    n = int(L * SR); b = L / 24; C = {}; o = np.zeros(n + 4 * SR); chant = ((0, 0, 1), (1, 3, .8), (2, 2, .75), (3, 7, 1), (5, 5, .8), (6, 8, 1), (7, 5, .75), (8, 2, .75), (9, 3, 1), (12, -2, .9), (13, 2, .75), (14, 5, .85), (15, 3, 1), (17, 0, .7), (18, -4, .85), (19, -1, .75), (20, 2, .8), (21, 0, 1)); basse = (-12, -17, -7, -9, -14, -9, -16, -12)
    J = [(q, k, g) for q, k, g in chant] + [(3 * i, k, .5) for i, k in enumerate(basse)] + [(3 * i + 2, k + 12 + (3 if i in (0, 3, 5, 7) else 4), .2) for i, k in enumerate(basse)]
    for q, k, g in J: c = C.setdefault(k, r.normal(0, faux) - (28 if k == 3 else 0)); ajoute(o, q * b + r.uniform(0, .014), lame_mus(r, 587.33 * 2 ** ((k + c / 100) / 12), 3.4, 1.), g * r.uniform(.85, 1))
    m = cercle(o, n); i = np.arange(n); p = 2 * np.pi * tours * i / n; j = (i + .0042 * n / (2 * np.pi * tours) * np.sin(p)) % n; a = j.astype(int); m = m[a] * (1 - j % 1) + m[(a + 1) % n] * (j % 1); m = norme_e(m)  # le trou du disque n'est pas au centre : la hauteur ondule à chaque tour
    z = np.zeros(n + SR); tr = n / tours / SR
    for k in range(tours):
        for q, g in ((.21, 1.), (.232, .6), (1.13, .7)): ajoute(z, k * tr + q, sec(r, [r.uniform(900, 1500), 3100], [.006, .004], [1, .6], 1), g * r.uniform(.6, 1))  # la même rayure revient à chaque tour
    for t in np.sort(r.uniform(0, L, int(L * 17))): ajoute(z, t, sec(r, [r.uniform(1200, 4200), 5200], [.003, .002], [1, .5], 1), min(1.2, r.pareto(2.5) * .22 + .04))
    x = cloches_eq(passe(enboucle(m) + 7 * enboucle(cercle(z, n)), 210, 5200, 1), (520, 1.5, 4), (1350, 1.4, 5), (2600, 2, 3)); return x + .12 * norme_e(passe(bruit(r, len(x), -1), 500, 7000)) * (1 + .5 * np.sin(2 * np.pi * tours / L * np.arange(len(x)) / SR)) + .05 * norme_e(passe(bruit(r, len(x), -5), 40, 140))
@son
def ondes_courtes(r, l=18.5):  # la radio cherche une station : souffle qui respire, sifflements qui glissent, un lambeau de musique, des tops lointains, jamais une voix
    n = int(l * SR); t = T(l); fond = np.clip(.75 + .5 * lent(r, n, .5), .25, 1.4); o = norme_e(masque(bruit(r, n, -1), bande([(j / 9, float(np.exp(r.uniform(np.log(700), np.log(1900))))) for j in range(10)], .85))) * fond * (1 + .18 * lent(r, n, 24))
    for q, d, a, b, g in ((2.8, 3.6, 1900, 620, .5), (7.9, 2.4, 480, 1350, .38), (12.2, 3.9, 2300, 1100, .42)): m = int(d * SR); u = np.linspace(0, 1, m); ajoute(o, q, np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (.5 - .5 * np.cos(np.pi * u)) * (1 + .012 * lent(r, m, 5))) / SR) * np.sin(np.pi * u) ** 1.2 * np.clip(.7 + .5 * lent(r, m, 7), 0, 1.3), g * 3.2)
    for q, d, K, f in ((5.2, 1.9, (0, 4, 9), 311.), (10.4, 1.4, (0, 3, 8), 277.), (15.4, 1.1, (0, 4, 9), 311.)):  # lambeaux d'un accord tenu, mangés par la distance
        m = int(d * SR); u = np.linspace(0, 1, m); x = norme_e(passe(sature(sum(choeur(r, f * 2 ** (k / 12) * (1 + .006 * np.sin(2 * np.pi * 5.1 * u * d)), 3, 12, 1.) for k in K), 2.), 400, 2300)); ajoute(o, q, x * np.sin(np.pi * u) ** .7 * np.clip(.5 + .7 * lent(r, m, 9), 0, 1.4), 1.7)
    for k in range(5): m = int(.085 * SR); ajoute(o, 9.0 + k * .24, np.sin(2 * np.pi * 1010 * np.arange(m) / SR) * np.hanning(m) ** .3, 1.3 * (.9 - .12 * k))
    for _ in range(26): k = int(r.uniform(.001, .006) * SR); ajoute(o, r.uniform(2.6, l - .3), passe(r.standard_normal(k + 8), 800, 4000)[8:] * np.exp(-np.arange(k) / (k * .3)), r.uniform(1, 4))
    return cloches_eq(passe(sature(norme_e(o), 1.3), 330, 3100, 2), (780, 1.6, 5), (1700, 2, 3))
@son
def boite_rythme(r, L=8., clair=1500):  # une boîte à rythmes écrite pour le jeu, quatre mesures, entendue à travers un petit poste au volume trop fort
    n = int(L * SR); o = np.zeros(n + 2 * SR); pas = L / 64; gc = lambda g: g * r.uniform(.9, 1.05)
    def caisse(): t = T(.42); return np.sin(2 * np.pi * np.cumsum(47 + 120 * np.exp(-t / .022)) / SR) * np.exp(-t / .13)
    def claque(): t = T(.2); return norme(passe(r.standard_normal(len(t)), 900, 6000)) * (np.exp(-t / .05) + .5 * (t > .012) * np.exp(-np.maximum(0, t - .012) / .02)) + .5 * np.sin(2 * np.pi * 185 * t) * np.exp(-t / .04)
    def cymb(d): t = T(d * 3); return norme(passe(r.standard_normal(len(t)), 6000, 14000)) * np.exp(-t / d)
    def bloc(f): t = T(.12); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.48 * t)) * np.exp(-t / .028)
    def basse(f, d): m = int(d * SR); return norme(masque(scie(np.full(m, f)) + .6 * scie(np.full(m, f * 1.004)), bas([(0, 900), (.4, 300), (1, 180)], 2), 1024)) * np.minimum(1, np.minimum(np.arange(m) / 200, np.arange(m)[::-1] / 900))
    for m_ in range(4):
        d = m_ * 16
        for q, g in (((0, 1), (3, .7), (10, .9)) if m_ % 2 == 0 else ((0, 1), (7, .75), (10, .9), (13, .55))): ajoute(o, (d + q) * pas, caisse(), gc(1.1 * g))
        for q in ((4, 12) if m_ < 3 else (4, 12, 14, 15)): ajoute(o, (d + q) * pas, claque(), gc(.62 if q in (4, 12) else .36))
        for q in range(0, 16, 2): ajoute(o, (d + q + (.22 if q % 4 else 0)) * pas, cymb(.16 if q == 14 else .035), gc(.26 if q % 4 else .16))
        for q, f in ((5, 820), (8, 820), (11, 610)) if m_ != 3 else ((2, 610), (5, 820), (9, 610)): ajoute(o, (d + q) * pas, bloc(f), gc(.34))
        for q, k, dd in ((0, 0, 2.6), (3, 0, 1.4), (6, 10, 1.6), (10, 7, 2.2), (14, 3, 1.4)) if m_ % 2 == 0 else ((0, -2, 2.6), (3, -2, 1.4), (7, 5, 1.6), (10, 3, 3.2)): ajoute(o, (d + q) * pas, basse(55 * 2 ** (k / 12), dd * pas), gc(.55))
    return passe(cloches_eq(sature(enboucle(cercle(o, n)), 2.2), (170, 1.2, 4), (900, 1.5, 3)), 65, clair, 2)
@son
def jouet_s(r, l=3., f=(27, 24, 15, 6.5)):  # petit jouet de fer-blanc : le ressort se détend, l'échappement bat de moins en moins vite, puis plus rien
    n = int(l * SR); u = np.linspace(0, 1, n); fr = np.interp(u, np.linspace(0, .88, len(f)), f) * (1 + .03 * lent(r, n, 3)); p = np.cumsum(fr) / SR; o = np.zeros(n + SR); I = np.nonzero(np.diff(np.floor(p)))[0]; I = I[I < .9 * n]
    for j, i in enumerate(I): h = (2150, 1780)[j % 2] * r.uniform(.985, 1.015); ajoute(o, i / SR, sec(r, [h, h * 1.63, h * 2.7, 640], [.02, .015, .008, .024], [1, .7, .4, .6], .7), r.uniform(.6, 1) * (1.15 if j % 6 == 0 else .8))
    ronf = norme_e(resonne(np.maximum(0, scie(fr * 9)) ** 4 * r.standard_normal(n), (720, 1480, 3300), (.012, .009, .005), (1, .7, .4))) * np.clip(fr / f[0], 0, 1) ** 1.6 * (u < .9); o[:n] += .10 * ronf; ajoute(o, (I[-1] / SR) + .16, sec(r, [640, 1510, 2300], [.06, .03, .02], [1, .5, .4], .5), 1.1); return o[:n]
@son
def guitare(r, l=2.8, f=110., clair=.42):  # une corde à vide effleurée sur une guitare que personne n'accorde
    x = corde(r, l, f, .9975, clair, .004) + .55 * corde(r, l, f * 1.0017, .9965, clair * .8, .004); x = cloches_eq(passe(norme(x), 62, 6500, 1), (104, 4, 7), (208, 4, 6), (415, 2.5, 4), (2300, 1.5, 2)); k = int(.03 * SR); x[:k] += .05 * passe(r.standard_normal(k), 900, 5000) * np.hanning(k) * np.abs(x).max(); return salle(x, .5, .16, .4, .35, False)
@son
def clavier(r, l=1.9, f=261.6):  # petit clavier électronique : touche en plastique, timbre de piano électrique bon marché
    t = T(l); m = np.sin(2 * np.pi * f * 14 * t) * np.exp(-t / .05) * .35; o = np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t / .5) * np.sin(2 * np.pi * f * t) + m) * np.exp(-t / .65) + .5 * np.sin(2 * np.pi * f * 1.004 * t + .7 * np.exp(-t / .3) * np.sin(2 * np.pi * f * 2.008 * t)) * np.exp(-t / .5); o *= np.minimum(1, t / .003) * np.minimum(1, (l - t).clip(0) / .25) * (1 + .07 * np.sin(2 * np.pi * 5.6 * t)); k = sec(r, [310, 720, 1650], [.03, .02, .01], [1, .6, .4], .4); ajoute(o, 0, k, .22); return cloches_eq(passe(o, 170, 6000, 1), (650, 1.5, 3), (2400, 2, 2))
@son
def carillon(r, l=2.9, f=(698.5, 554.4), t_=(0., .62)):  # sonnette d'entrée : une bobine frappe deux lames, la seconde plus grave et un peu molle
    o = np.zeros(int(l * SR))
    for j, (q, h) in enumerate(zip(t_, f)): d = l - q; x = modes(r, d, [h, h * 1.0021, h * 2.76, h * 5.4, h * 8.9], [1.7, 1.5, .5, .16, .06], [1, .45, .28, .16, .08], .0006) * np.minimum(1, T(d) / .0012); ajoute(o, q, x, (1, .85)[j]); ajoute(o, q, sec(r, [420, 1300, 2900], [.03, .02, .01], [1, .6, .4], .7), .35)
    o += .02 * np.sin(2 * np.pi * 100 * T(l)) * (T(l) < t_[1]) * np.minimum(1, T(l) / .01); return salle(cloches_eq(passe(o, 180), (900, 1.5, 2)), .9, .22, .5, .5, False)
@son
def galop_papier(r, L=14.545454545):  # l'air de la peluche, écrit pour le jeu : electro de foire à 132, ré mineur, huit mesures qui suivent sa danse (rênes, lasso, pas de côté qui montent, puis tout le monde)
    n = int(round(L * SR)); P = np.zeros((n + 2 * SR, 2)); Y = np.zeros((n + 2 * SR, 2)); pas = L / 128; hz = lambda k: 293.66 * 2 ** (k / 12)  # P : percussions ; Y : synthés, qui s'écrasent sous la grosse caisse
    def met(o, i, x, g, pan=0.): q = int(round(i * pas * SR)); m = min(len(x), len(o) - q); o[q:q + m, 0] += x[:m] * g * np.sqrt(.5 - pan / 2); o[q:q + m, 1] += x[:m] * g * np.sqrt(.5 + pan / 2)
    def ouvre_(d, a=.003, c=.018): t = T(d); return np.minimum(1, t / a) * np.minimum(1, (d - t) / c)
    def caisse(): t = T(.36); return np.tanh(1.8 * (np.sin(2 * np.pi * np.cumsum(47 + 190 * np.exp(-t / .016) + 30 * np.exp(-t / .07)) / SR) * np.exp(-t / .13))) + .25 * passe(r.standard_normal(len(t)), 2500, 9000) * np.exp(-t / .004)
    def claque(d=.055): t = T(.30); return norme(passe(r.standard_normal(len(t)), 900, 8500)) * (np.exp(-t / d) + .6 * (t > .010) * np.exp(-np.maximum(0, t - .010) / .02) + .4 * (t > .022) * np.exp(-np.maximum(0, t - .022) / .03))
    def cymb(d): t = T(d * 4); return norme(passe(r.standard_normal(len(t)), 7500, 16000)) * np.exp(-t / d)
    def sabot(f): t = T(.10); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.52 * t)) * np.exp(-t / .020)  # noix de coco
    def fouet(): t = T(.34); u = t / .34; x = norme(masque(r.standard_normal(len(t)), bande([(0, 600), (.55, 2400), (.62, 5200), (1, 1800)], .45), 512)) * (np.clip(u / .55, 0, 1) ** 3 * .35 * (u < .6)); k = int(.20 * SR); x[k:] += norme(passe(r.standard_normal(len(t) - k), 1500, 12000)) * np.exp(-T(.34)[:len(t) - k] / .018); return x
    def nappe(K, d, f0, f1, c=18): m = int(d * SR); x = sum(choeur(r, np.full(m, hz(k)), 5, c) for k in K); return norme(masque(x, bas([(0, f0), (1, f1)], 2), 1024)) * ouvre_(d)[:m]
    def basse(k, d, f=2400): h = hz(k - 24); m = int(d * SR); x = scie(np.full(m, h)) + .8 * scie(np.full(m, h * 1.007)) + .9 * np.sign(np.sin(2 * np.pi * h / 2 * np.arange(m) / SR)); return np.tanh(1.6 * norme(masque(x, bas([(0, f), (.4, f * .4), (1, 420)], 2), 1024))) * ouvre_(d)[:m]
    def perce(k, d): t = T(d); f = hz(k) * (1 + .05 * np.exp(-t / .010)); p = np.cumsum(f) / SR % 1; return passe(np.where(p < .25, 1., -.33) + .4 * np.sin(2 * np.pi * p), 200, 7500, 1) * np.exp(-t / .20) * ouvre_(d)
    AC_ = ((0, 3, 7), (-4, 0, 3), (-2, 3, 7), (-2, 2, 5)); RA = (0, -4, 3, -2); AIR = (((0, 12), (3, 15), (6, 14), (8, 12), (10, 10), (12, 7), (14, 10)), ((0, 8), (3, 12), (6, 10), (8, 7), (11, 5), (12, 3), (14, 7)), ((0, 10), (3, 14), (6, 15), (8, 17), (10, 15), (12, 14), (14, 10)), ((0, 9), (2, 10), (4, 14), (6, 17), (8, 14), (10, 10), (12, 9), (14, 5)))
    for m_ in range(8):
        d = m_ * 16; j = m_ % 4; ra, ac = RA[j], AC_[j]; br = m_ in (4, 5); fin = m_ > 5
        if not br:
            for i in range(0, 16, 4): met(P, d + i, caisse(), .70)
            for i in (4, 12): met(P, d + i, claque(), .40, .06)
            for i in range(2, 16, 4): met(P, d + i, cymb(.055), .26, -.2)
            for i in range(16): met(P, d + i, cymb(.011), .045 + .03 * (i % 2), .3)
            for i, k, q in ((0, 0, 1.5), (2, 0, .8), (3, 12, .9), (5, 0, .8), (6, 0, 1.5), (8, 0, .8), (10, 12, .9), (11, 0, .8), (13, 7, .8), (14, 12, 1.6)): met(Y, d + i, basse(ra + k, pas * q, 3600 if fin else 2600), .30)
        for i, f in ((0, 980), (3, 760), (4, 980), (6, 880), (8, 980), (11, 760), (12, 980), (14, 880)): met(P, d + i, sabot(f * r.uniform(.98, 1.02)), .10 if fin else .17, .45 if i % 8 < 4 else -.45)
        if m_ < 4:
            for i, k in AIR[j][:4 if m_ < 2 else 9]: met(Y, d + i, perce(k, pas * 1.7), .44, .15)
            if m_ > 1:
                for i in (2, 6, 10, 14): met(Y, d + i, nappe([k + 12 for k in ac], pas * 1.3, 4600, 2000), .40, -.15)
                met(P, d, fouet(), .34, -.5)
        elif br:  # pas de côté : la grosse caisse se tait, tout s'ouvre et accélère
            u = (m_ - 4) * 16
            for i in range(0, 16, 4): met(P, d + i, claque(.07), .34, .0)
            for i in range(0, 16, 2): v = (u + i) / 32; met(Y, d + i, nappe([k + 12 for k in ac], pas * 1.5, 500 + 5200 * v ** 1.5, 400 + 2600 * v ** 1.5), .34 + .16 * v, .2 * (-1) ** (i // 2))
            for i, k in AIR[j]: met(Y, d + i, perce(k + 12, pas * 1.5), .10 + .006 * (u + i), -.2)
            if m_ == 5:
                for i in [*range(0, 8, 2), *range(8, 12), *np.arange(12, 14, .5)]: met(P, d + i, claque(.03), .14 + .018 * i)
        else:  # tout ensemble
            for i, k in AIR[j]: met(Y, d + i, nappe([k, k + 12], pas * 1.9, 8000, 3000, 22), .62); met(Y, d + i, perce(k + 12, pas * 1.8), .22, .25)
            for i in (2, 6, 10, 14): met(Y, d + i, nappe([k + 12 for k in ac], pas * 1.2, 5000, 2200), .30, -.3)
    m = int(28 * pas * SR); u = np.linspace(0, 1, m); met(P, 64, norme(masque(r.standard_normal(m), bande([(0, 500), (1, 9000)], .5), 2048)) * u ** 2.2, .30); met(Y, 64, scie(hz(0) * 2 ** (u * 2 - 1)) * u ** 3, .10); met(P, 96, norme(passe(r.standard_normal(int(1.9 * SR)), 3500, 15000)) * np.exp(-T(1.9) / .5), .26); met(P, 0, norme(passe(r.standard_normal(int(1.2 * SR)), 4000, 15000)) * np.exp(-T(1.2) / .3), .12)
    for i, g in ((93.5, .34), (62, .18), (126, .18)): met(P, i, couineur(r, .32, ((.0, .18, 700, 1500, 1250, 1.),)), g)
    t = np.arange(len(Y)) / SR; b_ = L / 32; q = (t % b_) / b_; duc = 1 - .78 * np.exp(-q / .22) * np.minimum(1, q / .01 + .3); mes = np.floor((t % L) / (L / 8)); duc = np.where((mes == 4) | (mes == 5), 1., duc); o = P + Y * duc[:, None]
    o[:len(o) - n] += o[n:]; o = o[:n]; o = o + .10 * np.roll(o[:, ::-1], int(pas * 3 * SR), 0); return np.tanh(o * 1.25) * .82
@son
def couineur(r, l=.62, coups=((.0, .19, 620, 1480, 1180, 1.), (.27, .2, 1050, 760, 560, .45))):  # sifflet de caoutchouc dans une peluche : on presse, puis l'air rentre
    o = np.zeros(int(l * SR))
    for q, d, a, b, c, g in coups: m = int(d * SR); u = np.linspace(0, 1, m); fr = np.exp(np.interp(u, [0, .35, 1], np.log([a, b, c]))) * (1 + .02 * lent(r, m, 40)); p = np.cumsum(fr) / SR % 1; x = np.where(p < .32, np.sin(np.pi * p / .32), -.25); x = x - x.mean() + .22 * passe(r.standard_normal(m), 1200, 8000); ajoute(o, q, x * np.minimum(1, u / .06) * np.minimum(1, (1 - u) / .25) ** .8, g)
    return cloches_eq(passe(o, 420, 7500, 1), (1350, 2, 5), (2900, 2.5, 5))
@son
def borne(r, L=12.):  # une borne d'arcade qui s'ennuie : trois petites phrases de bips écrites pour le jeu, un ronflement d'écran
    n = int(L * SR); o = np.zeros(n + SR); car = lambda f, d: (lambda m: (scie(np.full(m, f)) - scie(np.full(m, f), .5)) * .5 * np.minimum(1, np.minimum(np.arange(m) / 60, np.arange(m)[::-1] / 300)))(int(d * SR))
    for q, K, d, g in ((.4, (0, 5, 3, 10, 8), .085, .8), (2.7, (12, 12), .06, .5), (4.6, (15, 13, 8, 6, 1, -4), .07, .6), (7.1, (0, 5, 3, 10, 8, 13), .085, .8), (8.05, (17,), .24, .55), (10.2, (3, 3, 1), .06, .5)):
        for j, k in enumerate(K): ajoute(o, q + j * d * 1.12, car(466.16 * 2 ** (k / 12), d), g * (1 - .06 * j))
    m = int(.5 * SR); u = np.linspace(0, 1, m); ajoute(o, 5.5, np.repeat(r.standard_normal(m // 14 + 1), 14)[:m] * (1 - u) ** 2, .35); x = enboucle(cercle(o, n)); t = np.arange(len(x)) / SR; h = np.r_[enboucle((np.sin(2 * np.pi * 100 * np.arange(n) / SR) + .5 * np.sin(2 * np.pi * 200 * np.arange(n) / SR + 1) + .2 * np.sin(2 * np.pi * 400 * np.arange(n) / SR)))]
    return cloches_eq(passe(x + .05 * h + .012 * r.standard_normal(len(x)), 180, 3600, 1), (850, 1.6, 5), (1900, 2, 3))
@son
def bip_use(r, l=1.35, f=905., d=.92):  # fin de liste : la bande est fatiguée, le ton tremble, faiblit et retombe avec le moteur
    n = int(l * SR); t = T(l); fr = f * (1 + .011 * np.sin(2 * np.pi * 3.1 * t + 1) + .006 * np.sin(2 * np.pi * 11.7 * t) + .004 * lent(r, n, 20)) * (1 - .16 * np.clip((t - d + .1) / .16, 0, 1) ** 1.6); p = 2 * np.pi * np.cumsum(fr) / SR; e = np.minimum(1, t / .006) * np.clip((d + .06 - t) / .09, 0, 1) * np.clip(.86 + .16 * lent(r, n, 9), .3, 1.1); trou = 1 - .75 * np.exp(-((t - .47) / .012) ** 2) - .5 * np.exp(-((t - .71) / .008) ** 2)
    s = .05 * norme_e(passe(bruit(r, n, -1), 400, 3400)) * np.clip((d + .22 - t) / .1, 0, 1) * np.minimum(1, t / .01); return cloches_eq(passe(sature(np.sin(p) + .2 * np.sin(2 * p + .5) + .1 * np.sin(3 * p), 1.6) * e * trou + s, 300, 3400, 2), (1100, 1.5, 3))
@son
def ouvre_hp(r, l=.55):  # le haut-parleur se branche : la membrane saute, le souffle de la ligne remplit la pièce
    n = int(l * SR); t = T(l); o = pose(l, (.012, boum(r, .2, (210, 95), .03, .5, .2, .05), .9)); return o + .16 * norme_e(passe(bruit(r, n, -1), 300, 3400)) * np.clip((t - .02) / .03, 0, 1) * np.exp(-np.maximum(0, t - .12) / .14)
@son
def bille(r, l=2.6, f=1650., rebonds=.40, chute=.62, roule=1.35):  # une petite chose dure tombe sur un plancher, rebondit, puis roule sur les lames
    o = np.zeros(int((l + .5) * SR)); t = 0.; d = rebonds; g = 1.; L_ = []
    while d > .018: L_.append((t, g)); t += d; d *= chute; g *= .66
    for q, g in L_: ajoute(o, q, sec(r, [f * r.uniform(.97, 1.03), f * 2.3, f * 3.9], [.02, .012, .007], [1, .5, .3], .5), g); ajoute(o, q, sec(r, [168, 262, 455], [.10, .08, .05], [1, .8, .5], .1), g * .9)
    m = int(roule * SR); u = np.linspace(0, 1, m); v = (1 - u) ** .8; x = norme_e(resonne(r.standard_normal(m) * np.clip(.6 + .5 * lent(r, m, 45), 0, 2), (190, 430, 1150, 2100), (.02, .015, .008, .005), (1, .9, .6, .3))) * v; ajoute(o, t, x * np.minimum(1, u / .08), .062); p = 0.
    while p < .93 * roule: ajoute(o, t + p, sec(r, [190, 470, f * .8], [.05, .03, .01], [1, .7, .5], .3), .22 * (1 - p / roule) ** .7); p += .13 / max(.25, 1 - p / roule)
    return o[:int(l * SR)]
@son
def ronfle(r, L=10., f=50.):  # le tableau électrique : secteur, tôles qui chantent, un grésillement qui va et vient
    n = int(L * SR); i = np.arange(n) / SR; vie = lambda k, a: 1 + a * np.sin(2 * np.pi * k * i / L + r.uniform(0, 6)); m = sum(a * np.sin(2 * np.pi * f * k * i + r.uniform(0, 6)) * vie(int(r.integers(1, 5)), .25) for k, a in ((1, .5), (2, 1), (3, .28), (4, .55), (6, .34), (8, .22), (10, .16), (12, .13), (16, .08), (22, .05))); x = enboucle(m); N = len(x); t = np.arange(N) / SR
    z = norme_e(passe(r.standard_normal(N), 2200, 7500)) * np.abs(np.sin(2 * np.pi * f * t)) ** 6 * np.clip(.35 + .8 * lent(r, N, .8), 0, 1.4); return x + .16 * z + .06 * norme_e(passe(bruit(r, N, -3), 80, 500))
@son
def retour_courant(r, l=2.7):  # le contacteur colle, tout ronfle un instant, les ampoules tintent, le frigo repart
    t = T(l); n = len(t); p = 2 * np.pi * np.cumsum(np.interp(t, [0, .05, .35, l], [22, 60, 100, 100])) / SR; o = (np.sin(p) + .6 * np.sin(2 * p + .7) + .3 * np.sin(4 * p) + .16 * np.sin(6 * p) + .1 * np.sin(12 * p)) * np.interp(t, [0, .04, .28, .6, 1.3, l], [0, .5, .9, .55, .16, 0]); ajoute(o, 0, boum(r, .6, (150, 58), .12, 1., .5, .3), 1.5); ajoute(o, .055, norme(passe(r.standard_normal(1400), 900, 5200) * np.exp(-np.arange(1400) / 130)), .6)
    for q, h, g in ((.16, 3120, .3), (.24, 3740, .22), (.41, 2860, .26), (.66, 3390, .14)): ajoute(o, q, sec(r, [h, h * 1.53, h * 2.4], [.16, .1, .05], [1, .5, .3], .5), g)
    z = np.zeros(n)
    for q in (.12, .2, .23, .37, .52): k = int(r.uniform(.01, .03) * SR); ajoute(z, q, passe(r.standard_normal(k), 1500, 7000) * np.hanning(k), .35)
    f_ = frigo(r, 1.4, verre=.5); ajoute(o, 1.05, boum(r, .4, (100, 50), .12, .2, .2, .1), .7); ajoute(o, 1.08, norme(f_) * np.interp(np.arange(len(f_)) / SR, [0, .1, .6, 1.3], [0, .8, .6, 0]), .5); return o + z
@son
def grillons(r, l=20., n=5, f=4300.):  # quelques grillons dans l'herbe : chacun sa note, son rythme et ses silences
    o = np.zeros(int(l * SR))
    for k in range(n):
        h = f * r.uniform(.86, 1.16); pas = r.uniform(.42, .74); coups = int(r.integers(3, 6)); vol = r.uniform(.25, 1.) ** 1.6; c = r.uniform(.014, .019); q = r.uniform(0, 1.); dort = r.uniform(0, l)
        while q < l - .3:
            if not dort < q < dort + 2.4:
                for i in range(coups):
                    m = int(c * SR); t = np.arange(m) / SR; g = h * (1 + r.uniform(-.004, .004)); x = (np.sin(2 * np.pi * g * t * (1 - .02 * t / c)) + .14 * np.sin(4 * np.pi * g * t)) * np.sin(np.pi * t / c) ** .7; ajoute(o, q + i * c * 1.55, x, vol * (.7 + .3 * i / coups))
            q += pas * r.uniform(.96, 1.05)
    return salle(o, .5, .12, .6, .3, False)
