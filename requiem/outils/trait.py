"""Atelier « dessin en 3D » : formes franches en sections, plis et coutures tracés à l'encre, contours, aplats.
Repère : Y vers le haut, personnage tourné vers +Z, sa gauche en +X. Mètres.
Une pièce déroulée se dessine dans un repère (a, t) : a = angle en degrés (0 = devant, 90 = extérieur / gauche, ±180 = derrière), t = 0 en haut, 1 en bas."""
import math, json, struct, io, os, sys, time, importlib
import numpy as np, skia
from scipy.spatial import cKDTree

from sculpt import *
from corps import rig, main_sdf, boite_main, miroir, ANG
F = np.float32; TAILLE = 2048
def V3(*a): return np.array(a if len(a) > 1 else a[0], float)
def nz(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def couleur(h, a=1.): h = h.lstrip('#'); return skia.Color4f(*[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], a)
def nuance(h, k): h = h.lstrip('#'); return '#' + ''.join('%02x' % int(np.clip(int(h[i:i + 2], 16) * k, 0, 255)) for i in (0, 2, 4))
def spline(P, n, net=0.):
    """Courbe lisse passant par les points ; net=1 : ligne brisée."""
    P = np.asarray(P, float); m = len(P)
    if m == 2: t = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - t) + P[1] * t
    L = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1), 1e-6))]; x = np.linspace(0, L[-1], n); i = np.clip(np.searchsorted(L, x, side='right') - 1, 0, m - 2); u = ((x - L[i]) / (L[i + 1] - L[i]))[:, None]; T = np.gradient(P, L, axis=0) * (1 - net); h = (L[i + 1] - L[i])[:, None]; a, b = P[i], P[i + 1]
    lin = a * (1 - u) + b * u; cub = a * (2 * u ** 3 - 3 * u * u + 1) + T[i] * h * (u ** 3 - 2 * u * u + u) + b * (3 * u * u - 2 * u ** 3) + T[i + 1] * h * (u ** 3 - u * u); return lin * net + cub * (1 - net)
class Toile:
    """Dessin vectoriel d'une pièce. Coordonnées (a en degrés, t de 0 à 1) ; épaisseurs en millimètres."""
    def __init__(s, c, x, y, w, h, larg, haut, enc='#1b1424', a0=-180, a1=180): s.c, s.x, s.y, s.w, s.h, s.larg, s.haut, s.e, s.a0, s.a1 = c, x, y, w, h, larg, haut, enc, a0, a1; s.k = h / max(haut, 1e-6) / 1000
    def P(s, p): return s.x + (p[0] - s.a0) / (s.a1 - s.a0) * s.w, s.y + p[1] * s.h
    def fond(s, col): s.c.drawRect(skia.Rect.MakeXYWH(s.x - 8, s.y - 8, s.w + 16, s.h + 16), skia.Paint(couleur(col)))
    def _ch(s, pts, ferme=False, lisse=True):
        q = [s.P(p) for p in pts]; p = skia.Path()
        if lisse and len(q) > 2: r = spline(np.array([[*a, 0] for a in q]), len(q) * 8); q = [tuple(a[:2]) for a in r]
        p.moveTo(*q[0]); [p.lineTo(*a) for a in q[1:]]
        if ferme: p.close()
        return p
    def forme(s, pts, col, lisse=False, a=1., trait=0, enc=None):
        p = s._ch(pts, True, lisse); s.c.drawPath(p, skia.Paint(Color4f=couleur(col, a), AntiAlias=True))
        if trait: s.c.drawPath(p, skia.Paint(Color4f=couleur(enc or s.e), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=trait * s.k, StrokeJoin=skia.Paint.kRound_Join))
        return s
    def trait(s, pts, ep=4., col=None, plein=(.15, 1., .1), lisse=True, a=1.):
        """Trait de plume : épaisseur ep (mm) modulée (début, milieu, fin)."""
        q = np.array([[*s.P(p), 0] for p in pts], float); r = spline(q, max(12, len(q) * 9)) if lisse and len(q) > 2 else spline(q, max(8, len(q) * 6), 1.); r = r[:, :2]; T = nz(np.gradient(r, axis=0)); n = np.stack([-T[:, 1], T[:, 0]], 1); u = np.linspace(0, 1, len(r)); w = np.interp(u, np.linspace(0, 1, len(plein)), plein); w = (w ** .8) * ep * s.k / 2; g = np.concatenate([r + n * w[:, None], (r - n * w[:, None])[::-1]]); p = skia.Path(); p.moveTo(*g[0]); [p.lineTo(*z) for z in g[1:]]; p.close(); s.c.drawPath(p, skia.Paint(Color4f=couleur(col or s.e, a), AntiAlias=True)); return s
    def ligne(s, pts, ep=4., col=None, lisse=False): s.c.drawPath(s._ch(pts, False, lisse), skia.Paint(Color4f=couleur(col or s.e), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=ep * s.k, StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)); return s
    def bande(s, t0, t1, col): return s.forme([(s.a0 - 5, t0), (s.a1 + 5, t0), (s.a1 + 5, t1), (s.a0 - 5, t1)], col)
    def cotes(s, t0, t1, n, ep=2.5, col=None, pente=6):
        for i in range(n): a = s.a0 + (s.a1 - s.a0) * i / n; s.ligne([(a, t0), (a + pente, t1)], ep, col)
        return s
    def degrade(s, t0, t1, col, a0=0., a1=1.):
        x, y = s.P((s.a0, t0)); _, y1 = s.P((s.a0, t1)); s.c.drawRect(skia.Rect.MakeLTRB(s.x - 6, min(y, y1), s.x + s.w + 6, max(y, y1)), skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(x, y), skia.Point(x, y1)], [couleur(col, a0).toColor(), couleur(col, a1).toColor()]))); return s
class Morceau:
    """att : nom d'os unique, ou liste d'os (poids automatiques), ou ('chaine', [os…]). plume : épaisseur du contour (1 = normal, 0 = aucun)."""
    def __init__(s, nom, v, f, n=None, uv=None, taille=None, peint='#ffffff', att='torse', plume=1., brille=0., lueur=0., feuille=None, a=(-180, 180), ao=1., dens=1., lisse_n=None, dur=.03): s.nom, s.v, s.f, s.uv, s.taille, s.peint, s.att, s.plume, s.brille, s.lueur, s.feuille, s.a, s.ao, s.dens, s.dur = nom, np.asarray(v, float), np.asarray(f, int).reshape(-1, 3), uv, taille, peint, att, plume, brille, lueur, feuille or nom, a, ao, dens, dur; s.n = nz(n) if n is not None else norm_l(s.v, s.f)
def norm_l(v, f, soude=True):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); i = np.arange(len(v))
    if soude: _, i = np.unique(np.round(v, 5), axis=0, return_inverse=True); i = i.ravel()
    n = np.zeros((i.max() + 1, 3)); [np.add.at(n, i[f[:, k]], fn) for k in range(3)]; return nz(n[i])
def reflet(m, feuille=None):
    """Copie symétrique (même dessin)."""
    g = lambda n: n[:-2] + ('_D' if n.endswith('_G') else '_G') if n[-2:] in ('_G', '_D') else n; att = g(m.att) if isinstance(m.att, str) else (('chaine', [g(x) for x in m.att[1]]) if isinstance(m.att, tuple) else [g(x) for x in m.att]); r = Morceau(m.nom + '_r', m.v * [-1, 1, 1], m.f[:, ::-1], m.n * [-1, 1, 1], m.uv, m.taille, m.peint, att, m.plume, m.brille, m.lueur, feuille or m.feuille, m.a, m.ao, m.dens, dur=m.dur); r.face = getattr(m, 'face', False); return r
def reperes(P, devant):
    T = nz(np.gradient(P, axis=0)); ez = np.broadcast_to(np.asarray(devant, float), P.shape); ez = nz(ez - T * (ez * T).sum(1, keepdims=True)); return T, np.cross(ez, T), ez
def tuyau(nom, P, cles, peint, att, n=20, anneaux=None, devant=(0, 0, 1), sq=2., net=.35, bouts=(True, True), lisse_chemin=0., module=None, **k):
    """Vêtement / membre en sections. P : points du chemin (haut → bas). cles : [(t, rx, rz[, dx, dz])] : largeur, profondeur, décalage ; net : 1 = cassures franches entre les clés."""
    c = np.array([list(q) + [0] * (5 - len(q)) for q in cles], float); ts = c[:, 0]; anneaux = anneaux or max(len(c) * 3, 8); u = np.unique(np.round(np.r_[np.linspace(0, 1, anneaux), ts], 4)); tab = [np.interp(u, ts, c[:, i]) * net + _cub(u, ts, c[:, i]) * (1 - net) for i in range(1, 5)]
    P = np.asarray(P, float); D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = D[-1]; fin = spline(P, 200, 1 - lisse_chemin if len(P) > 2 else 1.); Df = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fin, axis=0), axis=1))] / max(np.linalg.norm(np.diff(fin, axis=0), axis=1).sum(), 1e-9); C = np.stack([np.interp(u, Df, fin[:, i]) for i in range(3)], 1); T, ex, ez = reperes(C, devant)
    an = np.linspace(-180, 180, n + 1); r = np.radians(an); cs, sn = np.cos(r), np.sin(r); q = (np.abs(cs) ** sq + np.abs(sn) ** sq) ** (-1 / sq); vs, us = [], []
    for i in range(len(u)): m = module(u[i], an) if module else 1.; vs.append(C[i] + ex[i] * tab[2][i] + ez[i] * tab[3][i] + ex[i] * (sn * q * tab[0][i] * m)[:, None] + ez[i] * (cs * q * tab[1][i] * m)[:, None]); us.append(np.stack([(an + 180) / 360, np.full(n + 1, u[i])], 1))
    v, uv = np.concatenate(vs), np.concatenate(us); f = []; m = n + 1
    for i in range(len(u) - 1):
        for j in range(n): a, b = i * m + j, (i + 1) * m + j; f += [(a, b, b + 1), (a, b + 1, a + 1)]
    for i, ok, sg in ((0, bouts[0], 1), (len(u) - 1, bouts[1], -1)):
        if ok: k0 = len(v); v = np.vstack([v, v[i * m:i * m + n].mean(0)]); uv = np.vstack([uv, [.5, u[i]]]); f += [(k0, i * m + j, i * m + j + 1)[::sg] for j in range(n)]
    circ = 2 * np.pi * np.sqrt((tab[0] ** 2 + tab[1] ** 2) / 2).max(); mm = Morceau(nom, v, f, None, uv, (circ, L), peint, att, **k); oriente(mm, C, u); return mm
def _cub(x, xs, ys):
    if len(xs) < 3: return np.interp(x, xs, ys)
    from scipy.interpolate import PchipInterpolator; return PchipInterpolator(xs, ys)(x)
def oriente(m, C=None, u=None):
    """Vérifie que les faces regardent vers l'extérieur (volume signé)."""
    a, b, c = [m.v[m.f[:, i]] - m.v.mean(0) for i in range(3)]
    if (np.cross(a, b) * c).sum() < 0: m.f = m.f[:, ::-1]; m.n = -m.n
    m.n = norm_l(m.v, m.f); return m
def boule(nom, c, r, peint, att, n=28, m=18, deforme=None, rot=None, a=(-180, 180), **k):
    """Sphère déformable : deforme(d) -> facteur ou (facteur 3D)."""
    th = np.linspace(0, np.pi, m); ph = np.linspace(-np.pi, np.pi, n + 1); TH, PH = np.meshgrid(th, ph, indexing='ij'); d = np.stack([np.sin(TH) * np.sin(PH), np.cos(TH), np.sin(TH) * np.cos(PH)], -1).reshape(-1, 3); e = np.ones((len(d), 1)) if deforme is None else np.asarray(deforme(d)).reshape(len(d), -1); v = d * np.asarray(r, float) * e
    if rot is not None: v = v @ np.asarray(rot).T
    f = []; q = n + 1
    for i in range(m - 1):
        for j in range(n):
            A, B = i * q + j, (i + 1) * q + j
            if i < m - 2: f.append((A, B, B + 1))
            if i: f.append((A, B + 1, A + 1))
        if i == m - 2: pass
    f += [(((m - 2) * q + j), ((m - 1) * q + j), ((m - 2) * q + j + 1)) for j in range(0)]
    f = np.array([(i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1) for i in range(m - 2) for j in range(n)] + [(i * q + j, (i + 1) * q + j + 1, i * q + j + 1) for i in range(1, m - 1) for j in range(n)]); rr = np.broadcast_to(np.asarray(r, float), 3)
    mm = Morceau(nom, v + np.asarray(c, float), f, None, np.stack([(PH.ravel() / np.pi + 1) / 2, TH.ravel() / np.pi], 1), (2 * np.pi * rr[[0, 2]].mean(), np.pi * rr.mean()), peint, att, a=a, **k); return oriente(mm)
def lame(nom, P, w, ep, dehors, peint, att, n=9, net=0., feuille='cheveux', pointe=True, creux=.0, dos=.55, c=8, **k):
    """Mèche massive : ruban épais en losange arrondi. P : points de passage ; w : largeurs (demi) le long ; ep : épaisseur relative (nombre ou liste) ; dehors : direction de la face visible (vecteur ou centre=(x,y,z) avec clé 'c')."""
    P = np.asarray(P, float); C = spline(P, n, net); u = np.linspace(0, 1, n); W = _cub(u, np.linspace(0, 1, len(w)), np.array(w, float)); e = np.interp(u, np.linspace(0, 1, np.size(ep)), np.atleast_1d(ep)); T = nz(np.gradient(C, axis=0)); D = nz(C - np.asarray(dehors[1], float)) if isinstance(dehors, tuple) and dehors[0] == 'c' else np.broadcast_to(np.asarray(dehors, float), C.shape); D = nz(D - T * (D * T).sum(1, keepdims=True)); X = np.cross(D, T); an = np.linspace(0, 2 * np.pi, c + 1); vs, us = [], []
    for i in range(n): x = np.cos(an); y = np.sin(an); y = np.where(y > 0, np.abs(y) ** .8, -np.abs(y) ** .8 * dos); vs.append(C[i] + X[i] * (x * W[i])[:, None] + D[i] * ((y - creux * (x * x)) * W[i] * e[i])[:, None]); us.append(np.stack([an / 2 / np.pi, np.full(c + 1, u[i])], 1))
    v, uv = np.concatenate(vs), np.concatenate(us); f = []; m = c + 1
    for i in range(n - 1):
        for j in range(c): a, b = i * m + j, (i + 1) * m + j; f += [(a, b, b + 1), (a, b + 1, a + 1)]
    k0 = len(v); v = np.vstack([v, C[0]]); uv = np.vstack([uv, [.25, 0]]); f += [(k0, j + 1, j) for j in range(c)]; f = np.array(f); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) > 1e-10; mm = Morceau(nom, v, f[ar], None, uv, (.12, .24), peint, att, feuille=feuille, a=(0, 360), **k); return oriente(mm)
def extrude(nom, contour, ep, biseau, repere, peint, att, trait=0, **k):
    """Plaque découpée : contour 2D (x à droite, y en haut, vue de face), épaisseur, chanfrein. repere = (centre, x, y) : axes 3D."""
    p = np.asarray(contour, float); aire = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]); p = p[::-1] if aire < 0 else p; m = len(p); o, X, Y = [np.asarray(q, float) for q in repere]; X, Y = nz(X), nz(Y); Z = np.cross(X, Y); e = np.roll(p, -1, 0) - p; no = nz(np.stack([e[:, 1], -e[:, 0]], 1)); nb = nz(no + np.roll(no, 1, 0)); q = p - nb * biseau; A = lambda c, z: o + c[:, :1] * X + c[:, 1:2] * Y + Z * z
    v = np.concatenate([A(p, -ep / 2), A(p, ep / 2 - biseau), A(q, ep / 2)]); T = oreilles(q); f = []
    for i in range(m): j = (i + 1) % m; f += [(i, j, m + j), (i, m + j, m + i), (m + i, m + j, 2 * m + j), (m + i, 2 * m + j, 2 * m + i)]
    f += [tuple(2 * m + a for a in t) for t in T] + [tuple(t[::-1]) for t in T]; mn, mx = p.min(0), p.max(0); s = mx - mn; uv = np.tile((p - mn) / s, (3, 1)); uv[:, 1] = 1 - uv[:, 1]; return oriente(Morceau(nom, v, f, None, uv, tuple(s), peint, att, a=(0, 1), **k))
def oreilles(p):
    idx = list(range(len(p))); T = []; cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); g = 0
    while len(idx) > 3 and g < 9999:
        g += 1
        for i in range(len(idx)):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if cr(p[a], p[b], p[c]) <= 1e-14 or any(cr(p[a], p[b], p[q]) >= 0 and cr(p[b], p[c], p[q]) >= 0 and cr(p[c], p[a], p[q]) >= 0 for q in idx if q not in (a, b, c)): continue
            T.append((a, b, c)); idx.pop(i); break
        else: break
    return T + [tuple(idx[:3])]
def volume(nom, sdf, lo, hi, pas, tris, col, att, dur=.03, **k):
    """Volume libre (mains, oreilles…) en aplat."""
    p = sculpte(nom, sdf, lo, hi, pas, tris, None, None); return Morceau(nom, p.v, p.f, norm_l(np.asarray(p.v, float), p.f), None, None, col, att, dur=dur, **k)
# ───────────── éléments communs ─────────────
def chaussure(s, semelle='#d9d2df', dessus='#2b2435', langue='#d9d2df', lacet='#e6e0ea', oeillets='#e09a50', L=.285, l=.062, h=.052, tige=.17, bout=None, dessin=None, roues=False, encre='#1b1424'):
    """Grosse basket : semelle épaisse découpée, tige montante, langue, lacets. Renvoie les morceaux du pied gauche."""
    o = s.P['pied_G']; x0 = o[0] + .004; z0 = o[2] - L * .30; O = V3(x0, 0, z0); M = []
    # semelle : sections le long du pied
    z = np.array([0, .03, .12, .3, .5, .68, .84, .95, 1.]); w = np.array([.62, .84, .92, .86, .88, 1., .96, .74, .45]) * l; bas = np.array([.022, .006, 0, .0, 0, 0, .010, .030, .046]); ht = np.array([.074, .078, .078, .070, .062, .060, .066, .078, .086]) * h / .055; dx = np.array([0, 0, 0, -.003, -.004, .0, .003, .004, .004]); n = 16; an = np.radians(np.linspace(-180, 180, n + 1)); vs, us = [], []; m = n + 1
    for i in range(len(z)): c, sn = np.cos(an), np.sin(an); q = (np.abs(c) ** 5 + np.abs(sn) ** 5) ** (-1 / 5); hh = (ht[i] - bas[i]) / 2; vs.append(np.stack([x0 + dx[i] + sn * q * w[i], bas[i] + hh + c * q * hh, np.full(m, z0 + z[i] * L)], 1)); us.append(np.stack([np.full(m, z[i]), (np.linspace(-180, 180, m) + 180) / 360], 1))
    v, uv = np.concatenate(vs), np.concatenate(us); f = [t for i in range(len(z) - 1) for j in range(n) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]
    for i in (0, len(z) - 1): k0 = len(v); v = np.vstack([v, v[i * m:i * m + n].mean(0)]); uv = np.vstack([uv, [z[i], .5]]); f += [(k0, i * m + j, i * m + j + 1)[::1 if i == 0 else -1] for j in range(n)]
    def ps(c):
        c.fond(semelle)
        for y in (.75, .25): c.forme([(.10, y - .055), (.30, y - .075), (.36, y), (.28, y + .05), (.13, y + .055), (.08, y)], dessus, True, trait=2.5); c.trait([(.42, y + .06), (.6, y + .03), (.8, y + .05), (.97, y - .02)], 3.2); c.trait([(.55, y - .06), (.75, y - .045), (.93, y - .07)], 2.4)
    if dessin: ps = dessin
    M.append(oriente(Morceau('semelle', v, f, None, uv, (L, .26), ps, ['pied_G', 'orteil_G'], a=(0, 1), dur=.02)))
    # dessus : sections le long du pied
    z = np.array([.035, .10, .20, .32, .45, .58, .72, .86, .95]); w = np.array([.60, .74, .78, .76, .78, .84, .84, .66, .40]) * l; hz = np.array([.118, .135, .145, .142, .122, .098, .078, .062, .046]) * tige / .17 * .95; y0 = np.interp(z, [0, .5, 1], [.055, .045, .055]) * h / .055; vs, us = [], []; n = 14; m = n + 1; an = np.radians(np.linspace(-108, 108, m))
    for i in range(len(z)): c, sn = np.cos(an), np.sin(an); q = (np.abs(c) ** 2.6 + np.abs(sn) ** 2.6) ** (-1 / 2.6); vs.append(np.stack([x0 + sn * q * w[i], y0[i] + np.maximum(c * q, -.25) * hz[i], np.full(m, z0 + z[i] * L)], 1)); us.append(np.stack([np.full(m, (z[i] - z[0]) / (z[-1] - z[0])), np.linspace(0, 1, m)], 1))
    v, uv = np.concatenate(vs), np.concatenate(us); f = [t for i in range(len(z) - 1) for j in range(n) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, i * m + j + 1))]
    for i in (0, len(z) - 1): k0 = len(v); v = np.vstack([v, v[i * m:i * m + m].mean(0)]); uv = np.vstack([uv, [min(1, i), .5]]); f += [(k0, i * m + j, i * m + j + 1)[::1 if i == 0 else -1] for j in range(n)]
    def pd(c):
        c.fond(dessus)
        for g in (0, 1): y = lambda q: 1 - q if g else q; c.forme([(.0, y(.02)), (.16, y(.05)), (.20, y(.24)), (.1, y(.34)), (0, y(.3))], nuance(dessus, 1.45), True, trait=2.6); c.trait([(.22, y(.02)), (.36, y(.16)), (.42, y(.34))], 3.2); c.trait([(.98, y(.12)), (.74, y(.14)), (.62, y(.26)), (.6, y(.36))], 3.)
        if bout: c.forme([(.80, -.1), (.76, .3), (.76, .7), (.80, 1.1), (1.1, 1.1), (1.1, -.1)], bout, trait=3)
    M.append(oriente(Morceau('basket', v, f, None, uv, (L * .9, .3), pd, ['pied_G', 'orteil_G'], a=(0, 1), dur=.02)))
    M.append(tuyau('col_basket', [(x0, tige * 1.16, o[2] + .004), (x0, tige * .55, o[2] + .012)], [(0, l * .92, l * 1.0), (.25, l * .98, l * 1.08), (1, l * .95, l * 1.2)], lambda c: (c.fond(dessus), c.bande(0, .16, nuance(dessus, 1.5)), c.ligne([(-180, .17), (180, .17)], 3)), 'pied_G', n=14, anneaux=4, bouts=(True, False), net=.6))
    # languette qui dépasse au-dessus de la tige
    t0, t1 = V3(x0, tige * 1.36, o[2] + l * 1.30), V3(x0, tige * .86, o[2] + l * 1.62); ax = nz(t0 - t1); lt = np.linalg.norm(t0 - t1) / 2; M.append(extrude('langue', [(-.026, -lt), (.026, -lt), (.036, lt * .5), (.030, lt), (-.030, lt), (-.036, lt * .5)], .017, .005, ((t0 + t1) / 2, (1, 0, 0), ax), lambda c: (c.fond(langue), c.forme([(.24, .14), (.76, .14), (.70, .62), (.30, .62)], dessus, True, trait=3)), 'pied_G'))
    # laçage : croisillons épais et œillets
    def sur(zz, xx): i = np.interp(zz, z, hz); b = np.interp(zz, z, w); y = np.interp(zz, z, y0); q = (1 - min(1, abs(xx / b)) ** 2.6) ** (1 / 2.6); return V3(x0 + xx, y + i * q + .003, z0 + zz * L)
    e0 = l * .50
    for j in range(4):
        a, b = .43 + j * .082, .49 + j * .082; e = e0 * (1 - j * .06)
        for g in (1, -1): M.append(tuyau('lacet', [sur(a, -e * g), (sur(a, -e * g * .4) + sur(b, 0)) / 2 + [0, .005, 0], sur((a + b) / 2, 0) + [0, .006 + .003 * g, 0], sur(b, e * g)], [(0, .0072, .0052), (1, .0072, .0052)], lacet, 'pied_G', n=6, anneaux=5, plume=.6))
        if oeillets:
            for g in (1, -1): p = sur(a, e * g * 1.18); M.append(boule('oeillet', p, .0092, oeillets, 'pied_G', n=8, m=5, plume=.6))
    if roues:
        for zz in (.2, .74): M.append(tuyau('roue', [(x0 - .018, .006, z0 + zz * L), (x0 + .018, .006, z0 + zz * L)], [(0, .026, .026), (1, .026, .026)], '#2b2435', 'pied_G' if zz < .5 else 'orteil_G', n=12, anneaux=2, net=1))
    return M
def mains(s, col, ep=1.12, griffe=0., tris=2600, plume=.8):
    o = []
    for g in 'GD': r = volume('main_' + g, (lambda f, c: lambda p: np.where(p[..., 0] * c > 0, f(p), 1.))(main_sdf(s, ep, griffe), 1 if g == 'G' else -1), *((lambda a, b: (a, b) if g == 'G' else ((-b[0], a[1], a[2]), (-a[0], b[1], b[2])))(*boite_main(s))), .0042, tris // 2, col, ['avant_' + g, 'main_' + g, 'doigts_' + g, 'pouce_' + g], dur=.012, plume=plume); o.append(r)
    return o
# ───────────── cuisson ─────────────
def assemble_perso(s, M, extra, chemin, taille=TAILLE, encre='#1b1424'):
    t0 = time.time(); feuilles = {}; plats = {}
    for m in M:
        if isinstance(m.peint, str): plats.setdefault(m.peint, len(plats))
        elif m.feuille not in feuilles: feuilles[m.feuille] = m
    noms = sorted(feuilles, key=lambda n: -feuilles[n].taille[1]); d = 2600.; B = 10; np_ = max(1, len(plats)); cote = 24
    while True:
        pos = {}; et = [[0, cote + 8, min(taille, np_ * cote)]]; y = cote + 8; ok = True; dim = {n: (int(feuilles[n].taille[0] * d * feuilles[n].dens) + 2 * B, int(feuilles[n].taille[1] * d * feuilles[n].dens) + 2 * B) for n in noms}
        for n in noms:
            w, h = dim[n]
            if w > taille: ok = False; break
            for e in et:
                if e[1] >= h and e[2] + w <= taille: pos[n] = (e[2], e[0]); e[2] += w; break
            else: et.append([y, h, w]); pos[n] = (0, y); y += h
        if ok and y <= taille: break
        d *= .97
    su = skia.Surface(taille, taille); c = su.getCanvas(); c.clear(skia.Color4f(.5, .5, .5, 1)); plats_uv = {}
    for h, i in plats.items(): x, yy = (i * cote) % taille, 0; c.drawRect(skia.Rect.MakeXYWH(x, yy, cote, cote), skia.Paint(couleur(h))); plats_uv[h] = ((x + cote / 2) / taille, (yy + cote / 2) / taille)
    for n in noms:
        m = feuilles[n]; (x, yy), (w, h) = pos[n], dim[n]; c.save(); c.clipRect(skia.Rect.MakeXYWH(x + 1, yy + 1, w - 2, h - 2)); m.peint(Toile(c, x + B, yy + B, w - 2 * B, h - 2 * B, m.taille[0], m.taille[1], encre, *m.a)); c.restore()
    img = Image.fromarray(su.toarray()[..., [2, 1, 0]] if su.toarray().shape[-1] == 4 else su.toarray()); v, n_, nc, uv, f, W, C, vis = [], [], [], [], [], [], [], []; k = 0; h = s.hh
    for m in M:
        nv = len(m.v); v.append(m.v); n_.append(m.n); nc.append(norm_l(m.v, m.f)); f.append(m.f + k); k += nv
        if isinstance(m.peint, str): uv.append(np.tile(plats_uv[m.peint], (nv, 1)))
        else: (x, yy), (w, hh) = pos[m.feuille], dim[m.feuille]; uv.append((m.uv * [w - 2 * B, hh - 2 * B] + [x + B, yy + B]) / taille)
        if isinstance(m.att, str): w_ = np.zeros((nv, len(s.n))); w_[:, s.i(m.att)] = 1
        elif isinstance(m.att, tuple): w_ = poids(s, m.v.astype(F), np.zeros((0, 3), int), m.att[1], .02, 0)
        else: w_ = poids(s, m.v.astype(F), m.f, m.att, m.dur)
        W.append(w_); C.append(np.stack([np.full(nv, m.ao), np.full(nv, m.brille), np.full(nv, m.lueur), np.broadcast_to(np.asarray(m.plume, float) / 2, nv)], 1)); q = np.full((nv, 2), -1.)
        if getattr(m, 'face', False): az = np.arctan2(m.v[:, 0], np.maximum(m.v[:, 2] - s.P['tete'][2] + .05 * h, 1e-4)); ok = m.n[:, 2] > -.1; q[ok, 0] = .5 + az[ok] / m.face[0]; q[ok, 1] = (m.face[1] - m.v[ok, 1]) / m.face[2]
        vis.append(q)
    v, n_, nc, uv, f, W, C, vis = [np.concatenate(q) for q in (v, n_, nc, uv, f, W, C, vis)]
    # occlusion : enfonce l'ombre sous le menton, les bras, l'entrejambe
    sc = rs.EmbreeScene(); TriangleMesh(sc, v[f].astype('f4')); K = 72; acc = np.zeros(len(v)); a = np.where(np.abs(n_[:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]]); a = nz(np.cross(a, n_)); b = np.cross(n_, a); o = (v + n_ * .006).astype('f4')
    for i in range(K): q = (i + .5) / K; r = math.sqrt(q); p = i * 2.399963; dd = a * r * math.cos(p) + b * r * math.sin(p) + n_ * math.sqrt(1 - q); t = sc.run(o, dd.astype('f4'), np.full(len(o), .16, 'f4'), query='DISTANCE'); acc += np.clip(t / .16, 0, 1)
    ao = acc / K; T = cKDTree(v); dd_, ii = T.query(v, k=10, distance_upper_bound=.02); ii = np.where(ii < len(v), ii, np.arange(len(v))[:, None]); ao = ao[ii].mean(1); C[:, 0] *= ao
    ecrit_glb(chemin, s, v, n_, nc, uv, vis, C, W, f, img, extra); print(os.path.basename(chemin), len(f), 'triangles', len(v), 'sommets', len(s.n), 'os', os.path.getsize(chemin) // 1024, 'Ko', f'{d:.0f} px/m {time.time() - t0:.1f}s', flush=True); return img
def ecrit_glb(chemin, sk, v, n, nc, uv, vis, C, W, f, img, extra):
    J = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, J, 1); w /= w.sum(1, keepdims=True); buf = bytearray(); bv, acc = [], []
    def vue(b, cible=None, pas=None):
        while len(buf) % 4: buf.append(0)
        bv.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(b), **({'target': cible} if cible else {}), **({'byteStride': pas} if pas else {})}); buf.extend(b); return len(bv) - 1
    def ac(a, ct, ty, cible=34962, mm=False, norm=False, pas=None):
        d = {'bufferView': vue(np.ascontiguousarray(a).tobytes(), cible, pas), 'componentType': ct, 'count': len(a), 'type': ty}
        if norm: d['normalized'] = True
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        acc.append(d); return len(acc) - 1
    i8 = lambda a: np.pad(np.round(a * 127).astype(np.int8), ((0, 0), (0, 1))); wq = np.round(w * 255).astype(int); wq[:, 0] += 255 - wq.sum(1)
    at = {'POSITION': ac(v.astype('<f4'), 5126, 'VEC3', mm=True), 'NORMAL': ac(i8(n), 5120, 'VEC3', norm=True, pas=4), '_SILH': ac(i8(nc), 5120, 'VEC3', norm=True, pas=4), 'TEXCOORD_0': ac(uv.astype('<f4'), 5126, 'VEC2'), 'TEXCOORD_1': ac(vis.astype('<f4'), 5126, 'VEC2'), '_ENCRE': ac(np.clip(np.round(C * 255), 0, 255).astype(np.uint8), 5121, 'VEC4', norm=True), 'JOINTS_0': ac(J.astype(np.uint8), 5121, 'VEC4'), 'WEIGHTS_0': ac(wq.astype(np.uint8), 5121, 'VEC4', norm=True)}
    p = len(v) < 65536; ind = ac(f.astype('<u2' if p else '<u4').ravel(), 5123 if p else 5125, 'SCALAR', 34963); b = io.BytesIO(); img.save(b, 'WEBP', quality=95, method=6); b2 = io.BytesIO(); img.save(b2, 'WEBP', lossless=True, method=6); im = [{'bufferView': vue(min((b.getvalue(), b2.getvalue()), key=len)), 'mimeType': 'image/webp'}]
    m = len(sk.n); nodes = [{'name': sk.n[i], 'translation': (sk.pos[i] - (sk.pos[sk.pere[i]] if sk.pere[i] >= 0 else 0)).tolist(), 'extras': {'bout': [round(float(x), 5) for x in sk.bout[i] - sk.pos[i]]}} for i in range(m)]
    for i in range(m):
        if sk.pere[i] >= 0: nodes[sk.pere[i]].setdefault('children', []).append(i)
    inv = np.tile(np.eye(4, dtype='<f4'), (m, 1, 1)); inv[:, 3, :3] = -np.array(sk.pos); ib = ac(inv.reshape(m, 16), 5126, 'MAT4', None); nodes.append({'name': 'corps', 'mesh': 0, 'skin': 0}); rac = [i for i in range(m) if sk.pere[i] < 0] + [m]
    js = {'asset': {'version': '2.0', 'generator': 'atelier'}, 'extensionsUsed': ['EXT_texture_webp'], 'scene': 0, 'scenes': [{'nodes': rac}], 'nodes': nodes, 'meshes': [{'primitives': [{'attributes': at, 'indices': ind, 'material': 0}]}], 'skins': [{'joints': list(range(m)), 'inverseBindMatrices': ib}], 'materials': [{'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}}}], 'textures': [{'extensions': {'EXT_texture_webp': {'source': 0}}, 'sampler': 0}], 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}], 'images': im, 'bufferViews': bv, 'accessors': acc, 'buffers': [{'byteLength': 0}], 'extras': extra or {}}
    while len(buf) % 4: buf.append(0)
    js['buffers'][0]['byteLength'] = len(buf); j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(chemin, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
