"""Corps, vêtements et cheveux communs à tous les personnages."""
from sculpt import *
ANG = math.radians(50)  # bras au repos, sous l'horizontale
def rig(H=1.55, tete=.36, epaule=.135, hanche=.07, jambe=.475, bras=.235, avant=.215, main=.075, pied=.15, cou=.045, buste=None):
    """Squelette humain. H : du sol au sommet du crâne (sans cheveux)."""
    s = Squelette(); s.H, s.hh = H, tete; hy = H * jambe; ny = H - tete; sy = ny - cou * .55; s.hy, s.ny, s.sy, s.ep, s.ha = hy, ny, sy, epaule, hanche; L = sy - hy
    s.os('racine', None, (0, 0, 0), (0, .1, 0)); s.os('bassin', 'racine', (0, hy, 0), (0, hy + L * .22, 0)); s.os('colonne', 'bassin', (0, hy + L * .25, -.004), (0, hy + L * .52, 0)); s.os('torse', 'colonne', (0, hy + L * .55, -.006), (0, sy - .02, 0)); s.os('cou', 'torse', (0, sy + .005, -.008), (0, ny + .01, -.002)); s.os('tete', 'cou', (0, ny + tete * .06, -.004), (0, H - tete * .3, 0))
    d = np.array([math.cos(ANG), -math.sin(ANG), 0]); s.d = d; ky, ay = hy * .53, .075
    for c, g in ((1, 'G'), (-1, 'D')):
        m = np.array([c, 1, 1]); a = np.array([epaule, sy - .035, -.004]); b = a + d * bras; w = b + d * avant; w = w + np.array([0, 0, .012]); q = w + d * main; k = np.array([hanche * 1.02, ky, .006]); an = np.array([hanche * 1.08, ay, -.012])
        s.os('epaule_' + g, 'torse', np.array([epaule * .28, sy - .02, 0]) * m, a * m); s.os('bras_' + g, 'epaule_' + g, a * m, b * m); s.os('avant_' + g, 'bras_' + g, b * m, w * m); s.os('main_' + g, 'avant_' + g, w * m, q * m); s.os('doigts_' + g, 'main_' + g, q * m, (q + d * main * .95) * m); s.os('pouce_' + g, 'main_' + g, (w + d * main * .35 + np.array([0, 0, main * .38])) * m, (w + d * main * 1.0 + np.array([-.004, 0, main * .72])) * m)
        s.os('cuisse_' + g, 'bassin', np.array([hanche, hy - .012, 0]) * m, k * m); s.os('jambe_' + g, 'cuisse_' + g, k * m, an * m); s.os('pied_' + g, 'jambe_' + g, an * m, np.array([hanche * 1.12, .03, pied * .42]) * m); s.os('orteil_' + g, 'pied_' + g, np.array([hanche * 1.12, .028, pied * .45]) * m, np.array([hanche * 1.14, .026, pied * .85]) * m)
    s.P = {n: s.pos[i] for i, n in enumerate(s.n)}; s.B = {n: s.bout[i] for i, n in enumerate(s.n)}; s.main, s.pied = main, pied; return s
def miroir(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def tronc(p, ys, rx, rz, cz=None, r=.012, sq=2.):
    """Corps à section ovale (ou carrée arrondie si sq > 2) dont la largeur suit la hauteur."""
    y = p[..., 1]; o = np.argsort(ys); ys = np.array(ys)[o]; a = np.interp(y, ys, np.array(rx)[o]); b = np.interp(y, ys, np.array(rz)[o]); c = np.interp(y, ys, np.array(cz)[o]) if cz is not None else 0; x, z = np.abs(p[..., 0]) / a, np.abs(p[..., 2] - c) / b; k = (x ** sq + z ** sq + 1e-9) ** (1 / sq); d = (k - 1) * np.minimum(a, b) * .92; e = np.maximum(ys[0] - y, y - ys[-1]); q = np.maximum(np.stack([d + r, e + r], -1), 0); return np.linalg.norm(q, axis=-1) + np.minimum(np.maximum(d + r, e + r), 0) - r
def autour(q, a, ax, r1):
    """Coordonnées le long d'un axe et angle autour."""
    ax = V(*ax); e = V(*r1); e = e - ax * (e @ ax); e /= np.linalg.norm(e); g = np.cross(ax, e); r = q - V(*a); return r @ ax, np.arctan2(r @ g, r @ e)
def drape(ph, net=1.): return np.abs(np.sin(ph)) ** net - .62
def plis_bras(p, s, c=1, amp=.006, f=1.):
    """Grands plis en spirale : tassés au coude et au poignet."""
    a, b, w = s.P['bras_G'], s.P['avant_G'], s.P['main_G']; q = miroir(p); L = np.linalg.norm(b - a) + np.linalg.norm(w - b); u, an = autour(q, a, s.d, (0, 0, 1)); t = u / L; n = bruit(p, 9, 3); z = np.exp(-((t - .50) / .15) ** 2) + 1.1 * np.exp(-((t - .88) / .1) ** 2) + .45 * np.exp(-((t - .12) / .12) ** 2) + .12
    return amp * z * (drape(t * 15 * f + 1.0 * np.sin(an + .6) + n * 1.3) * .75 + drape(t * 24 * f - 1.5 * np.cos(an) + n, .8) * .3)
def plis_jambe(p, s, amp=.007, f=1.):
    q = miroir(p); y = q[..., 1]; k = s.P['jambe_G'][1]; an = np.arctan2(q[..., 2], q[..., 0] - s.ha * 1.03); n = bruit(p, 7, 5); t = y / s.hy; z = .85 * np.exp(-((y - k) / .085) ** 2) + 1.35 * np.exp(-((y - .12) / .075) ** 2) + .15; h = drape(t * 21 * f + 1.1 * np.sin(an + 1.) + n * 1.5) * .8 + drape(t * 33 * f - 1.6 * np.cos(an) + n, .8) * .3
    v = np.exp(-((y - s.hy + .07) / .10) ** 2) * .55 * drape(np.arctan2(q[..., 0] + .03, y - s.hy + .16) * 5.5 + n * 1.2); return amp * (z * h + v)
def entrejambe(d, p, s, haut=.085, jeu=.009):
    """Sépare nettement les deux jambes sous l'entrejambe (sinon le tissu se soude)."""
    return np.maximum(d, jeu - np.abs(p[..., 0]) - np.maximum(p[..., 1] - (s.hy - haut), 0) * .8)
# ───────────── peau ─────────────
def tete_sdf(s, menton=1., joue=1., nez=1., oreille=1., pointu=0.):
    h = s.hh; y = s.ny; C = lambda x, a, z: (x * h, y + a * h, z * h)
    def d(p):
        q = miroir(p); a = ell(p, C(0, .58, -.015), (.405 * h, .43 * h, .425 * h)); b = ell(p, C(0, .285, .075), (.30 * h * joue, .275 * h, .315 * h)); a = U(a, b, .17 * h); a = U(a, ell(p, C(0, .075, .2), (.10 * h * menton, .075 * h, .11 * h)), .13 * h)
        a = U(a, ell(q, C(.2, .27, .22), (.13 * h * joue, .12 * h, .13 * h)), .12 * h)  # joues
        a = moins(a, ell(q, C(.17, .44, .52), (.135 * h, .105 * h, .13 * h)), .07 * h)  # creux des yeux
        a = U(a, cap(p, C(0, .385, .365), C(0, .335, .405), .012 * h * nez, .026 * h * nez), .05 * h)
        if oreille: e = ell(q @ roty(.35).T, tuple(np.array(C(.385, .40, -.03)) @ roty(.35).T), (.035 * h * oreille, .1 * h * oreille, .065 * h * oreille)); e = moins(e, ell(q @ roty(.35).T, tuple(np.array(C(.42, .41, .0)) @ roty(.35).T), (.03 * h, .065 * h, .04 * h)), .02 * h); a = U(a, e, .03 * h)
        if pointu: a = U(a, cap(q, C(.37, .42, -.02), C(.37 + .22 * pointu, .56, -.1), .055 * h, .008 * h), .04 * h)
        return U(a, cap(p, (0, s.sy - .035, -.012), (0, y + .08 * h, -.006), .043 * (h / .36), .038 * (h / .36)), .035)
    return d
def main_sdf(s, ep=1., griffe=0.):
    w, m = s.P['main_G'], s.main; d = V(*s.d); z = V(0, 0, 1); n = V(-d[1] * -1, 0, 0); n = V(-math.sin(ANG), -math.cos(ANG), 0); W = V(*w); L = []
    for i, (o, l, r) in enumerate(((.30, .86, .125), (.10, 1., .13), (-.11, .95, .125), (-.30, .76, .11))):
        a = W + d * m * .92 + z * o * m; b = a + d * m * l * .5 + n * m * .06 + z * o * m * .06; c = b + d * m * l * .44 + n * m * .2; L.append((a, b, c, r * m * ep))
    pa, pb, pc = W + d * m * .25 + z * m * .3, W + d * m * .62 + z * m * .62 + n * m * .05, W + d * m * 1.0 + z * m * .74 + n * m * .14
    def f(p):
        q = miroir(p); e = (q - (W + d * m * .52)); u = np.stack([e @ d, e @ n, e @ z], -1); a = box(u, (0, 0, 0), (m * .5, m * .17 * ep, m * .4), m * .15); a = U(a, cap(q, W - d * m * .3, W + d * m * .2, m * .24 * ep, m * .27 * ep), m * .2)
        for A, B, Cc, r in L: a = U(a, U(cap(q, A, B, r * 1.08, r), cap(q, B, Cc, r, r * (.25 if griffe else .82)), r * .3), r * .7); 
        if griffe:
            for A, B, Cc, r in L: a = np.minimum(a, cap(q, Cc, Cc + (d * .8 + n * .5) * m * griffe, r * .7, .0008))
        return U(a, U(cap(q, pa, pb, m * .17 * ep, m * .15 * ep), cap(q, pb, pc, m * .15 * ep, m * .11 * ep), m * .04), m * .12)
    return f
def boite_main(s): w = s.P['main_G']; return (w[0] - .06, w[1] - .24, -.09), (w[0] + .2, w[1] + .06, .13)
# ───────────── cheveux ─────────────
def crane(s, dehors=.03):
    h = s.hh; return lambda p: ell(p, (0, s.ny + .595 * h, -.03 * h), ((.405 + dehors) * h, (.425 + dehors) * h, (.42 + dehors) * h))
def sur_crane(s, az, el, r=1.):
    """Point du crâne. az : 0 = devant, 90 = sa gauche ; el : 90 = sommet."""
    h = s.hh; a, e = math.radians(az), math.radians(el); return np.array([math.sin(a) * math.cos(e) * .42 * h * r, s.ny + .595 * h + math.sin(e) * .44 * h * r, -.03 * h + math.cos(a) * math.cos(e) * .435 * h * r])
def pousse(s, az, el, dirs, w, r=1.02, **k):
    """Mèche qui part du crâne puis suit des déplacements successifs (en fractions de tête)."""
    p = [sur_crane(s, az, el, r * .93)]; q = sur_crane(s, az, el, r * 1.05); p.append(q)
    hors = k.pop('hors', .035); h = s.hh; E = np.array([.405, .43, .425]) * h; o = np.array([0, s.ny + .58 * h, -.015 * h])
    for i, d in enumerate(dirs):  # la mèche épouse le crâne sans jamais y rentrer
        q = q + np.array(d) * h; u = (q - o) / E; m = np.linalg.norm(u); lim = 1 + (hors + .02 * i) * h / E[0] / h * 1.0
        if q[1] > s.ny + .30 * h and m < lim: q = o + u / max(m, .2) * lim * E
        p.append(q)
    c = np.array([0, s.ny + .55 * s.hh, 0]); return meche(p, w * s.hh, haut=k.pop('haut', p[1] - c), **k)
def peint_cheveux(base, clair, sombre, brillant=None, rough=.42, f=1.):
    B, C, S = (np.asarray(hexa(x) if isinstance(x, str) else x) for x in (base, clair, sombre)); G = hexa(brillant) if brillant else C
    def g(p, n, a):
        t, u = a[:, 0], a[:, 1]; st = bruit(np.stack([u * 9 * f, t * 1.1, a[:, 3] * 91 + a[:, 2] * 37], -1), 1.6, 7) * .5 + bruit(np.stack([u * 24 * f, t * 1.6, a[:, 3] * 91], -1), 1.5, 9) * .5; k = ss(-.1, .9, t); c = mix(S, B, ss(0, .35, t)); c = mix(c, C, ss(.45, 1., t) * .8); c = c * (1 + .28 * st[:, None]); an = np.exp(-((t - .36 - .05 * st) / .085) ** 2) * ss(-.1, .7, n[:, 1] * .6 + n[:, 2] * .5 + .3); c = mix(c, G, an * .5); return c, rough + .12 * st, 0 * t, st * .0016
    return g
# ───────────── peinture des tissus ─────────────
def tissu(base, sombre=None, rough=.85, grain=.10, relief=.0005, usure=.0):
    B = hexa(base); S = hexa(sombre) if sombre else B * .62
    def g(p, n, a=None):
        b = fbm(p, 14, 3, 2) * .5 + .5; m = bruit(p, 160, 4); c = mix(S, B, np.clip(.72 + .5 * (b - .5) + grain * m, 0, 1)); return c, np.full(len(p), rough, F) + .05 * m, np.zeros(len(p), F), bruit(p, 260, 8) * relief
    return g
def peau(base, rose=None, rough=.55):
    B = hexa(base); R = hexa(rose) if rose else B
    def g(p, n, a=None): b = fbm(p, 10, 3, 1); return mix(B, R, np.clip(b * .5 + .2, 0, 1)), np.full(len(p), rough, F) + .04 * b, np.zeros(len(p), F), bruit(p, 300, 3) * .00012
    return g
def bande(c, d, col, w=.0, doux=.0012):
    """Pose une couleur là où d < w."""
    return mix(c, np.broadcast_to(hexa(col) if isinstance(col, str) else col, c.shape), 1 - ss(w - doux, w + doux, d))
def trait(c, d, col='#17131f', w=.0016, f=.85): return mix(c, np.broadcast_to(hexa(col), c.shape), (1 - ss(w * .5, w * 1.6, np.abs(d))) * f)
# ───────────── chaussures ─────────────
def basket(s, sem=.034, gros=1.):
    """Volumes d'une basket épaisse : tige, semelle, languette, lacets. Repère du pied gauche, symétrique."""
    x = s.ha * 1.12; L = s.pied * gros; h = .072 * gros; W = .043 * gros
    def plan(q, e=0.): a = cap(np.stack([q[..., 0], np.zeros_like(q[..., 0]), q[..., 2]], -1), (x - .002, 0, -L * .2), (x + .006, 0, L * .62), W * .92 + e, W * 1.16 + e); return a
    def semelle(p): q = miroir(p); d = plan(q, .005 * gros); y = q[..., 1]; lev = .012 * ss(L * .45, L * .85, q[..., 2]); e = np.maximum(lev - y, y - sem - lev * .5 - .006 * ss(-.02, -.08, q[..., 2])); k = np.maximum(np.stack([d + .008, e + .008], -1), 0); d = np.linalg.norm(k, axis=-1) + np.minimum(np.maximum(d, e) + .008, 0) - .008; return d + .0022 * np.maximum(0, np.cos(q[..., 2] * 230)) * (y < .012)
    def tige(p):
        q = miroir(p); a = ell(q, (x + .004, sem * .8, L * .47), (W * 1.12, h * .72, L * .4)); a = U(a, cap(q, (x, sem + .012, -L * .18), (x + .002, h * .95, L * .16), W * .98, W * .74), .03); a = U(a, cap(q, (x, h * .8, -L * .1), (x, h * 1.55, -L * .1), W * .92, W * .84), .02); a = moins(a, cap(q, (x, h * 1.5, -L * .1), (x, h * 2.2, -L * .11), W * .62, W * .72), .006); a = inter(a, plan(q, .001), .01); return np.maximum(a, sem * .55 - q[..., 1])
    def lacets(p):
        q = miroir(p); d = np.full(q.shape[:-1], 9., F)
        for i in range(4): t = i / 3; z = L * (.44 - .30 * t); y = h * (.93 + .42 * t) + .004; w = W * (.52 - .1 * t); d = np.minimum(d, cap(q, (x - w, y - .010, z), (x, y + .004, z + .006), .0052)); d = np.minimum(d, cap(q, (x, y + .004, z + .006), (x + w, y - .010, z), .0052))
        d = np.minimum(d, cap(q, (x, h * 1.40, L * .13), (x + .026, h * 1.2, L * .19), .0045, .003)); return np.minimum(d, cap(q, (x, h * 1.40, L * .13), (x - .026, h * 1.2, L * .19), .0045, .003))
    return semelle, tige, lacets, x, L, h, W
def boite_pied(s, gros=1.): return (0.0, -.004, -.10 * gros), (s.ha * 1.12 + .085 * gros, .17 * gros, .19 * gros)
def deux(sdf_or_piece, *a, **k): return a
def en_miroir(pc):
    """Duplique une pièce côté droit (x -> -x), en échangeant les os _G / _D."""
    v = pc.v * V(-1, 1, 1); os = [o[:-1] + ('D' if o[-1] == 'G' else 'G') if o[-2:] in ('_G', '_D') else o for o in pc.os]; f = pc.f[:, ::-1]; pe = pc.peint
    q = Piece(pc.nom + "'", v, f, lambda p, n, a: pe(p * V(-1, 1, 1), n * V(-1, 1, 1), a), pc.att, os, None if pc.n is None else pc.n * V(-1, 1, 1), pc.ao)
    if hasattr(pc, 'sdf'): sd = pc.sdf; q.sdf = lambda p: sd(p * V(-1, 1, 1)); q.eps = pc.eps
    return q
def uv_visage(M, s, zone='peau'):
    """Deuxième jeu de coordonnées : projection de face pour dessiner yeux et bouche."""
    h = s.hh; v, n = M['v'], M['n']; i = M['noms'].index(zone) if zone in M['noms'] else 0; u = np.full((len(v), 2), -1., F); ok = (M['pid'] == i) & (n[:, 2] > -.15) & (v[:, 2] > -.02) & (v[:, 1] > s.ny - .05 * h); az = np.arctan2(v[:, 0], np.maximum(v[:, 2] + .08 * h, 1e-4)); u[ok, 0] = .5 + az[ok] / 2.1; u[ok, 1] = 1 - (v[ok, 1] - s.ny) / (h * .92); return u
