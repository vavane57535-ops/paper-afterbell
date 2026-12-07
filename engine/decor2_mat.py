"""Matières et peintres procéduraux des décors réalistes du film 2 (tout est fabriqué par le code : aucun fichier image).

- bruits multi-octaves (gfx.fbm) -> matières éclairées par un relief (bitume, béton, dalles, herbe, terre, bois, brique,
  crépi, métal, roche, sol « tech ») ; chaque matière est une tuile périodique float32 BGR (0..255) ;
- Toile : petite surface de peinture en coordonnées MONDE (x à droite, y vers le haut), RGBA prémultiplié float32 ;
- peintres : arbres (feuillage en touffes éclairées), bandes d'herbe (brins), nuages volumétriques, montagnes, façades.
Tout est déterministe (graines) et mis en cache par decor2.py."""
import math
import numpy as np
import cv2
from .gfx import fbm, nfbm, smoothstep, hexc, rng

F32 = np.float32


def col(h):
    """'#rrggbb' -> BGR float32"""
    return np.array(hexc(h), F32) if isinstance(h, str) else np.asarray(h, F32)


def mixc(a, b, t):
    return col(a) * (1 - t) + col(b) * t


def bruit(w, h, seed, base=4, octv=5, pers=0.5, stretch=(1.0, 1.0), tile=True, norm=True):
    f = nfbm if norm else fbm
    return f(int(w), int(h), seed, octaves=octv, base=base, persistence=pers, stretch=stretch, tile_x=tile, tile_y=tile).astype(F32)


def relief(hm, L=(-0.6, -0.5), force=1.0, wrap=True):
    """ombrage d'un relief (carte de hauteur 0..1) éclairé depuis L=(lx, ly) (repère image : x droite, y bas) -> multiplicateur ~1"""
    if wrap:
        gx = (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)); gy = (np.roll(hm, -1, 0) - np.roll(hm, 1, 0))
    else:
        gy, gx = np.gradient(hm); gx *= 2; gy *= 2
    n = math.hypot(L[0], L[1]) + 1e-6
    s = -(gx * L[0] + gy * L[1]) / n
    return np.clip(1.0 + s * 6.0 * force, 0.35, 1.9).astype(F32)


def _fissures(n, seed, nb=5, larg=1.6, long=0.6):
    """masque (0..1) de fissures qui serpentent, périodique"""
    r = rng(seed); m = np.zeros((n, n), np.uint8)
    for _ in range(nb):
        x, y = r.random() * n, r.random() * n; a = r.random() * 6.283
        for s in range(int(long * n / 6)):
            a += (r.random() - 0.5) * 0.9
            x2, y2 = x + math.cos(a) * 6, y + math.sin(a) * 6
            for ox in (-n, 0, n):
                for oy in (-n, 0, n):
                    cv2.line(m, (int(x + ox), int(y + oy)), (int(x2 + ox), int(y2 + oy)), 255, max(1, int(larg)), cv2.LINE_AA)
            if r.random() < 0.06:
                b = a + (1 if r.random() < 0.5 else -1) * 1.0
                cv2.line(m, (int(x), int(y)), (int(x + math.cos(b) * 22), int(y + math.sin(b) * 22)), 200, 1, cv2.LINE_AA)
            x, y = x2 % n, y2 % n
    return m.astype(F32) / 255.0


# ------------------------------------------------------------------ matières (tuiles n x n, float32 BGR)
def m_bitume(n=1024, seed=11, teinte='#3a3c41', L=(-0.6, -0.5), usure=0.5):
    g = bruit(n, n, seed, base=3, octv=4)
    f = bruit(n, n, seed + 1, base=120, octv=3, pers=0.7)
    sp = bruit(n, n, seed + 2, base=230, octv=1)
    c = col(teinte)[None, None] * (0.80 + 0.36 * g[..., None]) * (0.84 + 0.30 * f[..., None])
    c = c + smoothstep(0.80, 0.97, sp)[..., None] * 34.0
    c *= relief(0.6 * f + 0.4 * sp, L, 0.55)[..., None]
    fi = cv2.GaussianBlur(_fissures(n, seed + 3, nb=int(3 + 5 * usure)), (0, 0), 0.7)
    c *= (1 - 0.6 * fi)[..., None]
    t = smoothstep(0.62, 0.9, bruit(n, n, seed + 4, base=5, octv=3))          # reprises plus sombres / taches
    c = c * (1 - 0.22 * usure * t[..., None])
    return np.clip(c, 0, 255).astype(F32)


def m_beton(n=1024, seed=21, teinte='#8d8c88', L=(-0.6, -0.5), joints=256, sale=0.5):
    g = bruit(n, n, seed, base=3, octv=5, pers=0.55)
    f = bruit(n, n, seed + 1, base=150, octv=2, pers=0.6)
    c = col(teinte)[None, None] * (0.86 + 0.24 * g[..., None]) * (0.94 + 0.12 * f[..., None])
    c *= relief(f, L, 0.25)[..., None]
    st = bruit(n, n, seed + 2, base=6, octv=4, stretch=(1.0, 5.0))             # coulures
    c *= (1 - 0.16 * sale * smoothstep(0.55, 0.9, st))[..., None]
    if joints:
        m = np.zeros((n, n), F32)
        for k in range(0, n, joints):
            m[max(0, k - 1):k + 2, :] = 1; m[:, max(0, k - 1):k + 2] = 1
        m = cv2.GaussianBlur(m, (0, 0), 0.9)
        c *= (1 - 0.55 * m)[..., None]
    fi = cv2.GaussianBlur(_fissures(n, seed + 3, nb=2, larg=1.2, long=0.4), (0, 0), 0.6)
    c *= (1 - 0.45 * fi)[..., None]
    return np.clip(c, 0, 255).astype(F32)


def m_dalles(n=1024, seed=31, teinte='#9a9488', L=(-0.6, -0.5), nx=4, ny=4, joint=3, var=0.22, decale=True, poli=0.0, teinte2=None):
    """dalles / pavés / carrelage : nx x ny dalles par tuile, tons variés, chanfrein éclairé, joints"""
    r = rng(seed)
    c = np.zeros((n, n, 3), F32); hm = np.zeros((n, n), F32)
    dw, dh = n / nx, n / ny
    base = col(teinte); b2 = col(teinte2) if teinte2 else base
    for j in range(ny):
        off = (dw * 0.5 if (decale and j % 2) else 0.0)
        for i in range(-1, nx + 1):
            x0 = int(i * dw + off); x1 = int((i + 1) * dw + off); y0 = int(j * dh); y1 = int((j + 1) * dh)
            t = r.random()
            cc = (base * (1 - t) + b2 * t) * (1 - var / 2 + var * r.random())
            xa, xb = max(0, x0 + joint // 2), min(n, x1 - (joint + 1) // 2)
            if xb <= xa: continue
            c[y0 + joint // 2:y1 - (joint + 1) // 2, xa:xb] = cc
            hm[y0 + joint // 2:y1 - (joint + 1) // 2, xa:xb] = 0.8 + 0.2 * r.random()
    g = bruit(n, n, seed + 1, base=6, octv=5)
    f = bruit(n, n, seed + 2, base=140, octv=2, pers=0.6)
    jm = (hm < 0.01).astype(F32)
    hm = cv2.GaussianBlur(hm, (0, 0), 1.6)
    c = c * (0.86 + 0.22 * g[..., None]) * (0.95 + 0.10 * f[..., None] * (1 - poli))
    c *= relief(hm * 0.5 + f * 0.05 * (1 - poli), L, 0.9)[..., None]
    jc = base * 0.42
    jm = cv2.GaussianBlur(jm, (0, 0), 0.7)[..., None]
    c = c * (1 - jm) + jc * jm * (0.8 + 0.4 * g[..., None])
    return np.clip(c, 0, 255).astype(F32)


def m_herbe(n=1024, seed=41, teinte='#4d7a2c', sec='#8d8a3c', L=(-0.6, -0.5), seche=0.25):
    g = bruit(n, n, seed, base=4, octv=5)
    br = bruit(n, n, seed + 1, base=170, octv=2, pers=0.7, stretch=(0.7, 1.25))    # brins (à peine étirés en profondeur)
    f = bruit(n, n, seed + 2, base=60, octv=3)
    t = smoothstep(0.55, 0.85, bruit(n, n, seed + 3, base=5, octv=4)) * seche
    c = col(teinte)[None, None] * (1 - t[..., None]) + col(sec)[None, None] * t[..., None]
    c = c * (0.62 + 0.5 * g[..., None]) * (0.72 + 0.56 * br[..., None]) * (0.9 + 0.2 * f[..., None])
    c *= relief(br * 0.6 + f * 0.4, L, 0.5)[..., None]
    return np.clip(c, 0, 255).astype(F32)


def m_terre(n=1024, seed=51, teinte='#7a6248', L=(-0.6, -0.5), cailloux=0.5):
    g = bruit(n, n, seed, base=4, octv=5)
    f = bruit(n, n, seed + 1, base=110, octv=3, pers=0.65)
    sp = bruit(n, n, seed + 2, base=70, octv=2)
    c = col(teinte)[None, None] * (0.74 + 0.5 * g[..., None]) * (0.86 + 0.28 * f[..., None])
    k = smoothstep(0.72, 0.86, sp) * cailloux
    c = c * (1 - k[..., None]) + (col(teinte) * 1.45 + 30)[None, None] * k[..., None]
    c *= relief(0.5 * f + 0.5 * cv2.GaussianBlur(sp, (0, 0), 1.2), L, 0.8)[..., None]
    return np.clip(c, 0, 255).astype(F32)


def m_bois(n=1024, seed=61, teinte='#8a5a34', L=(-0.6, -0.5), lames=8, long=2, var=0.25):
    """parquet / planches : lames horizontales (dans le sens x), veinage étiré, joints"""
    r = rng(seed)
    grain = bruit(n, n, seed, base=10, octv=5, pers=0.6, stretch=(9.0, 0.6))
    fin = bruit(n, n, seed + 1, base=160, octv=2, stretch=(6.0, 0.5))
    c = np.zeros((n, n, 3), F32); jm = np.zeros((n, n), F32)
    lh = n / lames; base = col(teinte)
    for j in range(lames):
        y0, y1 = int(j * lh), int((j + 1) * lh)
        cuts = sorted(set([0, n] + [int(r.random() * n) for _ in range(long)]))
        for a, b in zip(cuts[:-1], cuts[1:]):
            c[y0:y1, a:b] = base * (1 - var / 2 + var * r.random()) * np.array([0.92 + 0.16 * r.random(), 1.0, 1.0], F32)
            jm[y0:y1, max(0, b - 1):b + 1] = 1
        jm[y0:y0 + 2, :] = 1
    c = c * (0.70 + 0.5 * grain[..., None]) * (0.93 + 0.14 * fin[..., None])
    jm = cv2.GaussianBlur(jm, (0, 0), 0.6)[..., None]
    c = c * (1 - 0.6 * jm)
    c *= relief(grain * 0.25 + (1 - jm[..., 0]) * 0.15, L, 0.5)[..., None]
    return np.clip(c, 0, 255).astype(F32)


def m_brique(n=1024, seed=71, teinte='#93503c', joint_c='#b9b0a2', L=(-0.6, -0.5), rangs=16, par_rang=6, var=0.3):
    r = rng(seed)
    c = np.zeros((n, n, 3), F32) + col(joint_c); hm = np.zeros((n, n), F32)
    bh, bw = n / rangs, n / par_rang; base = col(teinte); j = max(2, int(bh * 0.12))
    for q in range(rangs):
        off = bw * 0.5 * (q % 2)
        for i in range(-1, par_rang + 1):
            x0, x1 = int(i * bw + off) + j // 2, int((i + 1) * bw + off) - (j + 1) // 2
            y0, y1 = int(q * bh) + j // 2, int((q + 1) * bh) - (j + 1) // 2
            xa, xb = max(0, x0), min(n, x1)
            if xb <= xa: continue
            t = r.random()
            cc = base * (1 - var / 2 + var * t) * np.array([1 - 0.15 * r.random(), 1 - 0.08 * r.random(), 1.0], F32)
            c[y0:y1, xa:xb] = cc; hm[y0:y1, xa:xb] = 0.85 + 0.15 * r.random()
    g = bruit(n, n, seed + 1, base=5, octv=5); f = bruit(n, n, seed + 2, base=130, octv=3, pers=0.65)
    hm = cv2.GaussianBlur(hm, (0, 0), 1.1)
    c = c * (0.84 + 0.26 * g[..., None]) * (0.88 + 0.24 * f[..., None])
    c *= relief(hm * 0.6 + f * 0.12, L, 1.0)[..., None]
    return np.clip(c, 0, 255).astype(F32)


def m_crepi(n=1024, seed=81, teinte='#d8cfbd', L=(-0.6, -0.5), grain=0.5, sale=0.4):
    g = bruit(n, n, seed, base=3, octv=5)
    f = bruit(n, n, seed + 1, base=170, octv=2, pers=0.7)
    st = bruit(n, n, seed + 2, base=7, octv=4, stretch=(1.0, 6.0))
    c = col(teinte)[None, None] * (0.90 + 0.16 * g[..., None]) * (1 - 0.14 * sale * smoothstep(0.5, 0.9, st)[..., None])
    c *= relief(f, L, 0.22 * grain)[..., None] * (0.97 + 0.06 * f[..., None])
    return np.clip(c, 0, 255).astype(F32)


def m_metal(n=1024, seed=91, teinte='#6f777c', L=(-0.6, -0.5), panneaux=4, rouille=0.4):
    r = rng(seed)
    g = bruit(n, n, seed, base=4, octv=5)
    br = bruit(n, n, seed + 1, base=220, octv=2, stretch=(12.0, 0.4))          # brossé
    c = col(teinte)[None, None] * (0.84 + 0.26 * g[..., None]) * (0.92 + 0.16 * br[..., None])
    hm = np.ones((n, n), F32); pw = n // panneaux
    for k in range(0, n, pw):
        hm[max(0, k - 2):k + 2, :] = 0; hm[:, max(0, k - 2):k + 2] = 0
    riv = np.zeros((n, n), np.uint8)
    for a in range(panneaux):
        for b in range(panneaux):
            for q in range(6):
                for (px, py) in ((a * pw + 12 + q * (pw - 24) / 5, b * pw + 12), (a * pw + 12, b * pw + 12 + q * (pw - 24) / 5),
                                 (a * pw + 12 + q * (pw - 24) / 5, (b + 1) * pw - 12), ((a + 1) * pw - 12, b * pw + 12 + q * (pw - 24) / 5)):
                    cv2.circle(riv, (int(px), int(py)), 3, 255, -1, cv2.LINE_AA)
    hm = cv2.GaussianBlur(hm + riv.astype(F32) / 255.0 * 0.6, (0, 0), 1.2)
    c *= relief(hm, L, 0.8)[..., None]
    ru = smoothstep(0.6, 0.9, bruit(n, n, seed + 3, base=6, octv=5, stretch=(1.0, 3.0))) * rouille
    c = c * (1 - ru[..., None]) + (col('#7a4326')[None, None] * (0.7 + 0.6 * br[..., None])) * ru[..., None]
    return np.clip(c, 0, 255).astype(F32)


def m_roche(n=1024, seed=101, teinte='#7d7870', L=(-0.6, -0.5), strates=0.5):
    a = bruit(n, n, seed, base=4, octv=6, pers=0.58)
    rd = 1 - np.abs(2 * bruit(n, n, seed + 1, base=6, octv=5, pers=0.55) - 1)       # crêtes
    st = bruit(n, n, seed + 2, base=14, octv=3, stretch=(8.0, 0.5))
    hm = 0.5 * a + 0.35 * rd + 0.15 * st * strates
    f = bruit(n, n, seed + 3, base=150, octv=2)
    c = col(teinte)[None, None] * (0.62 + 0.62 * a[..., None]) * (0.9 + 0.2 * f[..., None])
    c *= relief(cv2.GaussianBlur(hm, (0, 0), 1.0), L, 1.6)[..., None]
    c *= (1 - 0.5 * smoothstep(0.75, 1.0, rd) * 0.5)[..., None]
    return np.clip(c, 0, 255).astype(F32)


def m_tech(n=1024, seed=111, teinte='#1c1e2b', trait='#5865f2', L=(-0.6, -0.5), maille=128, lueur=0.9):
    """sol sombre poli à lignes lumineuses (QG Discord, vide numérique)"""
    g = bruit(n, n, seed, base=3, octv=4)
    c = col(teinte)[None, None] * (0.8 + 0.4 * g[..., None])
    m = np.zeros((n, n), F32)
    for k in range(0, n, maille):
        m[max(0, k - 1):k + 1, :] = 1; m[:, max(0, k - 1):k + 1] = 1
    r = rng(seed)
    for _ in range(26):                                                     # pistes de circuit
        x, y = int(r.integers(0, n // maille)) * maille, int(r.integers(0, n // maille)) * maille
        L2 = int(r.integers(1, 4)) * maille // 2
        if r.random() < 0.5: m[y + maille // 2 - 1:y + maille // 2 + 1, x:x + L2] = 0.8
        else: m[y:y + L2, x + maille // 2 - 1:x + maille // 2 + 1] = 0.8
    gl = cv2.GaussianBlur(m, (0, 0), 5.0) * 0.8 + cv2.GaussianBlur(m, (0, 0), 0.8)
    c = c + col(trait)[None, None] * gl[..., None] * lueur
    return np.clip(c, 0, 255).astype(F32)


MATIERES = dict(bitume=m_bitume, beton=m_beton, dalles=m_dalles, herbe=m_herbe, terre=m_terre, bois=m_bois, brique=m_brique,
                crepi=m_crepi, metal=m_metal, roche=m_roche, tech=m_tech)
_MAT = {}


def matiere(nom, n=1024, **kw):
    key = (nom, n, tuple(sorted((k, str(v)) for k, v in kw.items())))
    m = _MAT.get(key)
    if m is None:
        if len(_MAT) > 40: _MAT.clear()
        m = _MAT[key] = MATIERES[nom](n=n, **kw)
    return m


# ------------------------------------------------------------------ toile en coordonnées monde
class Toile:
    """surface RGBA prémultipliée float32 ; x0..x1 (droite), y0..y1 (haut) en unités monde, k texels par unité"""

    def __init__(self, x0, x1, y0, y1, k=1.5):
        self.x0, self.x1, self.y0, self.y1, self.k = float(x0), float(x1), float(y0), float(y1), float(k)
        self.w = max(2, int(round((x1 - x0) * k))); self.h = max(2, int(round((y1 - y0) * k)))
        self.im = np.zeros((self.h, self.w, 4), F32)

    # -- repères
    def X(self, x): return (x - self.x0) * self.k
    def Y(self, y): return (self.y1 - y) * self.k

    def _box(self, x0, y0, x1, y1):
        a = int(round(self.X(min(x0, x1)))); b = int(round(self.X(max(x0, x1))))
        c = int(round(self.Y(max(y0, y1)))); d = int(round(self.Y(min(y0, y1))))
        a, b = max(0, a), min(self.w, b); c, d = max(0, c), min(self.h, d)
        return a, b, c, d

    def _mask_poly(self, pts, blur=0.0):
        P = np.array([[self.X(x) * 16, self.Y(y) * 16] for x, y in pts], np.float64)
        pad = int(blur * self.k * 3) + 3
        xa, ya = int(P[:, 0].min() // 16) - pad, int(P[:, 1].min() // 16) - pad
        xb, yb = int(P[:, 0].max() // 16) + pad + 1, int(P[:, 1].max() // 16) + pad + 1
        xa, ya, xb, yb = max(0, xa), max(0, ya), min(self.w, xb), min(self.h, yb)
        if xb <= xa or yb <= ya: return None
        m = np.zeros((yb - ya, xb - xa), np.uint8)
        cv2.fillPoly(m, [np.round(P - [xa * 16, ya * 16]).astype(np.int32)], 255, cv2.LINE_AA, 4)
        m = m.astype(F32) / 255.0
        if blur > 0: m = cv2.GaussianBlur(m, (0, 0), blur * self.k)
        return m, xa, ya

    def _comp(self, mk, c, a=1.0, mode='over'):
        if mk is None: return
        m, xa, ya = mk
        h, w = m.shape
        roi = self.im[ya:ya + h, xa:xa + w]
        al = (m * a)[..., None]
        cc = col(c) if not (isinstance(c, np.ndarray) and c.ndim == 3) else c
        if mode == 'over':
            roi[..., :3] = roi[..., :3] * (1 - al) + cc * al; roi[..., 3:] = roi[..., 3:] * (1 - al) + al
        elif mode == 'atop':                      # ne peint que là où il y a déjà de la matière
            k = al * roi[..., 3:]
            roi[..., :3] = roi[..., :3] * (1 - al) + cc * k
        elif mode == 'mul':
            roi[..., :3] *= (1 - al) + (cc / 255.0) * al
        elif mode == 'add':
            roi[..., :3] += cc * al * roi[..., 3:]
        elif mode == 'addf':                      # ajoute aussi hors matière (halo libre)
            roi[..., :3] += cc * al; roi[..., 3:] = np.maximum(roi[..., 3:], np.clip(al * 0.0, 0, 1))
        elif mode == 'trou':
            roi *= (1 - al)

    # -- formes
    def rect(self, x0, y0, x1, y1, c, a=1.0, mode='over', blur=0.0):
        self._comp(self._mask_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], blur), c, a, mode)

    def poly(self, pts, c, a=1.0, mode='over', blur=0.0):
        self._comp(self._mask_poly(pts, blur), c, a, mode)

    def ell(self, cx, cy, rx, ry, c, a=1.0, mode='over', blur=0.0, n=40):
        pts = [(cx + rx * math.cos(t * 6.2832 / n), cy + ry * math.sin(t * 6.2832 / n)) for t in range(n)]
        self._comp(self._mask_poly(pts, blur), c, a, mode)

    def ligne(self, pts, c, w=1.0, a=1.0, mode='over', blur=0.0):
        P = np.array([[self.X(x), self.Y(y)] for x, y in pts], np.float64)
        pad = int(w * self.k + blur * self.k * 3) + 3
        xa, ya = max(0, int(P[:, 0].min()) - pad), max(0, int(P[:, 1].min()) - pad)
        xb, yb = min(self.w, int(P[:, 0].max()) + pad + 1), min(self.h, int(P[:, 1].max()) + pad + 1)
        if xb <= xa or yb <= ya: return
        m = np.zeros((yb - ya, xb - xa), np.uint8)
        cv2.polylines(m, [np.round((P - [xa, ya]) * 16).astype(np.int32)], False, 255, max(1, int(round(w * self.k))), cv2.LINE_AA, 4)
        m = m.astype(F32) / 255.0
        if blur > 0: m = cv2.GaussianBlur(m, (0, 0), blur * self.k)
        self._comp((m, xa, ya), c, a, mode)

    def trou(self, x0, y0, x1, y1, a=1.0):
        self.rect(x0, y0, x1, y1, (0, 0, 0), a, 'trou')

    def mat(self, x0, y0, x1, y1, tex, ech=None, mul=1.0, a=1.0, ox=0, oy=0):
        """remplit un rectangle avec une matière (tuile float BGR) ; ech = texels de tuile par unité monde"""
        xa, xb, ya, yb = self._box(x0, y0, x1, y1)
        if xb <= xa or yb <= ya: return
        ech = ech or self.k
        n = tex.shape[0]
        ix = ((np.arange(xa, xb) / self.k * ech + ox) % n).astype(np.int32)
        iy = ((np.arange(ya, yb) / self.k * ech + oy) % n).astype(np.int32)
        t = tex[np.ix_(iy, ix)] * (np.asarray(mul, F32) if not np.isscalar(mul) else mul)
        roi = self.im[ya:yb, xa:xb]
        roi[..., :3] = roi[..., :3] * (1 - a) + t * a; roi[..., 3] = roi[..., 3] * (1 - a) + a

    def degrade(self, x0, y0, x1, y1, m_bas, m_haut, horiz=False):
        """multiplie par un dégradé (bas -> haut, ou gauche -> droite) : scalaires ou couleurs BGR/255"""
        xa, xb, ya, yb = self._box(x0, y0, x1, y1)
        if xb <= xa or yb <= ya: return
        a, b = np.asarray(m_bas, F32).reshape(-1), np.asarray(m_haut, F32).reshape(-1)
        if horiz:
            t = np.linspace(0, 1, xb - xa, dtype=F32)[None, :, None]
        else:
            t = np.linspace(1, 0, yb - ya, dtype=F32)[:, None, None]
        self.im[ya:yb, xa:xb, :3] *= a[None, None] * (1 - t) + b[None, None] * t

    def ombre(self, x0, y0, x1, y1, a=0.4, blur=3.0, c=(18, 14, 22)):
        """voile sombre doux (occlusion au pied d'un mur, ombre portée) uniquement sur la matière existante"""
        self._comp(self._mask_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], blur), c, a, 'atop')

    def lueur(self, cx, cy, rx, ry, c, gain=1.0, libre=False):
        """halo additif (lampe, fenêtre allumée)"""
        pad_x, pad_y = rx * 1.05, ry * 1.05
        xa, xb, ya, yb = self._box(cx - pad_x, cy - pad_y, cx + pad_x, cy + pad_y)
        if xb <= xa or yb <= ya: return
        xs = (np.arange(xa, xb) / self.k + self.x0 - cx) / rx; ys = (self.y1 - np.arange(ya, yb) / self.k - cy) / ry
        d = np.sqrt(xs[None, :] ** 2 + ys[:, None] ** 2)
        g = (np.clip(1 - d, 0, 1) ** 2.2 * gain)[..., None]
        roi = self.im[ya:yb, xa:xb]
        if libre:
            roi[..., :3] += col(c) * g; roi[..., 3:] = np.clip(roi[..., 3:] + g * 0.0, 0, 1)
        else:
            roi[..., :3] += col(c) * g * roi[..., 3:]

    def colle(self, pm, x, y, w=None, h=None, a=1.0, miroir=False):
        """colle une image RGBA prémultipliée float (coin bas-gauche en (x, y), taille monde w x h)"""
        ph, pw = pm.shape[:2]
        w = w or pw / self.k; h = h or ph / self.k
        tw, th = max(1, int(round(w * self.k))), max(1, int(round(h * self.k)))
        if (tw, th) != (pw, ph):
            pm = cv2.resize(pm, (tw, th), interpolation=cv2.INTER_AREA if tw < pw else cv2.INTER_LINEAR)
        if miroir: pm = pm[:, ::-1]
        xa = int(round(self.X(x))); ya = int(round(self.Y(y + h)))
        x1, y1 = max(0, xa), max(0, ya); x2, y2 = min(self.w, xa + tw), min(self.h, ya + th)
        if x2 <= x1 or y2 <= y1: return
        s = pm[y1 - ya:y2 - ya, x1 - xa:x2 - xa] * a
        roi = self.im[y1:y2, x1:x2]
        roi[:] = roi * (1 - s[..., 3:]) + s

    def teinte(self, m):
        self.im[..., :3] *= np.asarray(m, F32)

    def brume(self, c, amt):
        """mélange vers la couleur de brume (perspective atmosphérique), sur la matière"""
        a = self.im[..., 3:]
        self.im[..., :3] = self.im[..., :3] * (1 - amt) + col(c) * a * amt

    def pm8(self):
        return np.clip(self.im * np.array([1, 1, 1, 255], F32) + 0.5, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ végétation
def arbre(hpx=520, seed=1, genre='feuillu', L=(-0.7, -0.6), teintes=('#1f3a1c', '#3f6a2a', '#7fa63c'), tronc='#3d2f24', dense=1.0):
    """arbre peint par touffes éclairées -> RGBA prémultiplié float32 (h, w, 4). L = d'où vient la lumière (x droite, y bas)."""
    r = rng(seed)
    W = int(hpx * (0.82 if genre == 'feuillu' else 0.5 if genre == 'sapin' else 0.3)); Hh = int(hpx)
    im = np.zeros((Hh, W, 3), np.uint8); al = np.zeros((Hh, W), np.uint8)
    cx = W / 2
    c0, c1, c2 = [tuple(float(v) for v in col(t)) for t in teintes]
    tr = tuple(float(v) for v in col(tronc))
    n = math.hypot(*L) + 1e-6; lx, ly = L[0] / n, L[1] / n

    def dab(x, y, rad, t, alpha=255):
        t = min(1.0, max(0.0, t))
        cc = tuple(c0[i] * (1 - t) * (1 - t) + c1[i] * 2 * t * (1 - t) + c2[i] * t * t for i in range(3)) if t < 1 else c2
        cv2.circle(im, (int(x), int(y)), max(1, int(rad)), cc, -1, cv2.LINE_AA)
        cv2.circle(al, (int(x), int(y)), max(1, int(rad)), alpha, -1, cv2.LINE_AA)

    # tronc + branches
    th = Hh * (0.30 if genre == 'feuillu' else 0.12 if genre == 'sapin' else 0.06)
    tw = max(3.0, W * (0.055 if genre == 'feuillu' else 0.05))
    pts = np.array([[cx - tw, Hh], [cx - tw * 0.55, Hh - th * 1.6], [cx + tw * 0.55, Hh - th * 1.6], [cx + tw, Hh]], np.int32)
    cv2.fillPoly(im, [pts], tr, cv2.LINE_AA); cv2.fillPoly(al, [pts], 255, cv2.LINE_AA)
    if genre in ('feuillu', 'mort'):
        for k in range(7 if genre == 'feuillu' else 13):
            a = -math.pi / 2 + (r.random() - 0.5) * 1.9; ln = Hh * (0.22 + 0.2 * r.random())
            x0, y0 = cx + (r.random() - 0.5) * tw, Hh - th * (0.8 + 0.6 * r.random())
            x1, y1 = x0 + math.cos(a) * ln, y0 + math.sin(a) * ln
            cv2.line(im, (int(x0), int(y0)), (int(x1), int(y1)), tr, max(1, int(tw * 0.35)), cv2.LINE_AA)
            cv2.line(al, (int(x0), int(y0)), (int(x1), int(y1)), 255, max(1, int(tw * 0.35)), cv2.LINE_AA)
            if genre == 'mort':
                for q in range(3):
                    b = a + (r.random() - 0.5) * 1.4; l2 = ln * 0.45
                    cv2.line(im, (int(x1), int(y1)), (int(x1 + math.cos(b) * l2), int(y1 + math.sin(b) * l2)), tr, 1, cv2.LINE_AA)
                    cv2.line(al, (int(x1), int(y1)), (int(x1 + math.cos(b) * l2), int(y1 + math.sin(b) * l2)), 255, 1, cv2.LINE_AA)
    # touffes
    clumps = []
    if genre == 'feuillu':
        cyc, ry, rx = Hh * 0.40, Hh * 0.36, W * 0.44
        for k in range(int(46 * dense)):
            a = r.random() * 6.283; q = math.sqrt(r.random())
            clumps.append((cx + math.cos(a) * rx * q, cyc + math.sin(a) * ry * q * (0.9 if math.sin(a) < 0 else 1.0), Hh * (0.085 + 0.06 * r.random())))
    elif genre == 'sapin':
        for k in range(int(60 * dense)):
            t = r.random() ** 0.8; y = Hh * (0.04 + 0.84 * t); half = W * 0.47 * (0.06 + 0.94 * t)
            clumps.append((cx + (r.random() * 2 - 1) * half, y, Hh * (0.035 + 0.035 * t)))
    elif genre == 'cypres':
        for k in range(int(50 * dense)):
            t = r.random(); y = Hh * (0.03 + 0.9 * t); half = W * 0.42 * math.sin(math.pi * (0.08 + 0.86 * t)) ** 0.7
            clumps.append((cx + (r.random() * 2 - 1) * half, y, Hh * 0.045))
    clumps.sort(key=lambda c: -(c[1] * 0.4 - (c[0] - cx) * lx * 0.6))          # les touffes côté ombre d'abord
    for (x, y, rad) in clumps:
        dab(x, y, rad * 0.95, 0.10)
        for q in range(34):
            a = r.random() * 6.283; d = math.sqrt(r.random()) * rad
            px, py = x + math.cos(a) * d, y + math.sin(a) * d
            lit = (-(math.cos(a) * lx + math.sin(a) * ly) * (d / rad) + 1) / 2          # face à la lumière
            glob = 0.5 - ((px - cx) / W * lx + (py - Hh * 0.4) / Hh * ly) * 0.9
            dab(px, py, rad * (0.16 + 0.14 * r.random()), 0.15 + 0.75 * lit * glob + (r.random() - 0.5) * 0.18)
    im = cv2.GaussianBlur(im, (0, 0), 0.7)
    a = cv2.GaussianBlur(al, (0, 0), 0.6).astype(F32) / 255.0
    nz = bruit(W, Hh, seed + 7, base=40, octv=2, tile=False)
    out = np.empty((Hh, W, 4), F32)
    out[..., :3] = im.astype(F32) * (0.88 + 0.24 * nz[..., None]) * a[..., None]; out[..., 3] = a
    return out


def bande_herbe(w=2048, h=110, seed=1, teintes=('#274a1c', '#4a7a2a', '#8fb04a'), dens=1.0, haut=1.0, pied=True):
    """bande de brins d'herbe périodique en x -> RGBA prémultiplié float32 ; base en bas"""
    r = rng(seed)
    im = np.zeros((h, w, 3), np.uint8); al = np.zeros((h, w), np.uint8)
    c0, c1, c2 = [col(t) for t in teintes]
    for k in range(int(w * 0.9 * dens)):
        x = r.random() * w; hh = h * (0.25 + 0.7 * r.random() ** 1.5) * haut; lean = (r.random() - 0.5) * hh * 0.7
        t = r.random()
        cb = c0 * (1 - t) + c1 * t; ct = c1 * (1 - t) + c2 * t
        pts = [(x, h), (x + lean * 0.3, h - hh * 0.55), (x + lean, h - hh)]
        for ox in (-w, 0, w):
            p = np.array([[(px + ox) * 16, py * 16] for px, py in pts], np.int32)
            cv2.polylines(im, [p[:2]], False, tuple(float(v) for v in cb), 2, cv2.LINE_AA, 4)
            cv2.polylines(im, [p[1:]], False, tuple(float(v) for v in ct), 1, cv2.LINE_AA, 4)
            cv2.polylines(al, [p[:2]], False, 255, 2, cv2.LINE_AA, 4); cv2.polylines(al, [p[1:]], False, 255, 1, cv2.LINE_AA, 4)
    a = al.astype(F32) / 255.0
    if pied: a = np.maximum(a, np.linspace(0, 1, h, dtype=F32)[:, None] ** 6)          # pied plein (pas de trou sous les brins)
    base = (c0 * 0.8)[None, None] * np.ones((h, w, 1), F32)
    rgb = np.where(al[..., None] > 0, im.astype(F32), base)
    out = np.empty((h, w, 4), F32); out[..., :3] = rgb * a[..., None]; out[..., 3] = a
    return out


def buisson(wpx=260, hpx=150, seed=1, L=(-0.7, -0.6), teintes=('#1f3a1c', '#3f6a2a', '#7fa63c')):
    r = rng(seed)
    im = np.zeros((hpx, wpx, 3), np.uint8); al = np.zeros((hpx, wpx), np.uint8)
    c0, c1, c2 = [col(t) for t in teintes]
    n = math.hypot(*L) + 1e-6; lx, ly = L[0] / n, L[1] / n
    for k in range(30):
        x = wpx * (0.12 + 0.76 * r.random()); y = hpx * (0.45 + 0.5 * r.random() ** 0.7); rad = hpx * (0.16 + 0.12 * r.random())
        y = min(y, hpx - rad * 0.3)
        for q in range(30):
            a = r.random() * 6.283; d = math.sqrt(r.random()) * rad
            lit = (-(math.cos(a) * lx + math.sin(a) * ly) * (d / rad) + 1) / 2
            t = min(1, max(0, 0.1 + 0.8 * lit + (r.random() - 0.5) * 0.2))
            cc = c0 * (1 - t) ** 2 + c1 * 2 * t * (1 - t) + c2 * t * t
            cv2.circle(im, (int(x + math.cos(a) * d), int(y + math.sin(a) * d)), max(1, int(rad * 0.2)), tuple(float(v) for v in cc), -1, cv2.LINE_AA)
            cv2.circle(al, (int(x + math.cos(a) * d), int(y + math.sin(a) * d)), max(1, int(rad * 0.2)), 255, -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(al, (0, 0), 0.6).astype(F32) / 255.0
    out = np.empty((hpx, wpx, 4), F32); out[..., :3] = cv2.GaussianBlur(im, (0, 0), 0.6).astype(F32) * a[..., None]; out[..., 3] = a
    return out


# ------------------------------------------------------------------ ciel
def nuages(w=2048, h=512, seed=1, couvert=0.5, L=(-0.7, -0.3), sombre='#5a6478', clair='#ffffff', bord='#fff2d8', echelle=5, doux=0.16):
    """couche de nuages volumétriques périodique en x -> RGBA prémultiplié float32. Plus dense vers le bas (horizon)."""
    d = bruit(w, h, seed, base=echelle, octv=6, pers=0.55, stretch=(2.2, 1.0), tile=True)
    d2 = bruit(w, h, seed + 1, base=echelle * 6, octv=3, pers=0.6, stretch=(2.0, 1.0), tile=True)
    d = d * 0.82 + d2 * 0.18
    prof = np.linspace(0.0, 1.0, h, dtype=F32)[:, None]
    d = d * (0.80 + 0.35 * prof) - (1 - couvert) * 0.55 + 0.2 - 0.25 * np.clip(0.15 - prof, 0, 1) / 0.15
    a = smoothstep(0.30, 0.30 + doux, d)
    n = math.hypot(*L) + 1e-6
    sx, sy = int(round(-L[0] / n * -14)), int(round(-L[1] / n * -14))
    vers = np.roll(np.roll(d, sy, 0), sx, 1)                                  # densité « vers la lumière »
    lit = np.clip((d - vers) * 5.0 + 0.55, 0, 1) * np.clip(1.15 - (d - 0.3) * 1.3, 0.35, 1)
    lit = cv2.GaussianBlur(lit, (0, 0), 2.0)
    c = col(sombre)[None, None] * (1 - lit[..., None]) + col(clair)[None, None] * lit[..., None]
    edge = np.clip(a * (1 - a) * 4, 0, 1) * np.clip((d - vers) * 6 + 0.5, 0, 1)
    c = c + col(bord)[None, None] * edge[..., None] * 0.45
    out = np.empty((h, w, 4), F32); out[..., :3] = np.clip(c, 0, 255) * a[..., None]; out[..., 3] = a
    return out


def montagnes(w=3072, h=420, seed=1, base='#5b6a7a', clair='#aab4c0', L=(-0.7, -0.4), haut=0.8, rude=0.55, neige=0.0, foret=0.0, foret_c='#27402a'):
    """chaîne de montagnes périodique -> RGBA prémultiplié float32 (pied en bas)"""
    r1 = bruit(w, 4, seed, base=5, octv=6, pers=rude, tile=True)[0]
    r2 = 1 - np.abs(2 * bruit(w, 4, seed + 1, base=9, octv=4, pers=0.5, tile=True)[0] - 1)
    ridge = (0.65 * r1 + 0.35 * r2); ridge = (ridge - ridge.min()) / (np.ptp(ridge) + 1e-6)
    top = (h * (1 - haut * (0.35 + 0.65 * ridge))).astype(F32)                # ligne de crête (y image)
    yy = np.arange(h, dtype=F32)[:, None]
    a = np.clip((yy - top[None, :]) / 1.5, 0, 1)
    hm = bruit(w, h, seed + 2, base=7, octv=6, pers=0.6, tile=True)
    rd = 1 - np.abs(2 * bruit(w, h, seed + 3, base=10, octv=5, pers=0.55, stretch=(1.0, 2.0), tile=True) - 1)
    sh = relief(cv2.GaussianBlur(0.55 * hm + 0.45 * rd, (0, 0), 1.2), L, 2.2)
    t = np.clip((sh - 0.6) / 0.9, 0, 1)[..., None]
    c = col(base)[None, None] * (1 - t) + col(clair)[None, None] * t
    alt = np.clip((yy - top[None, :]) / (h * 0.5), 0, 1)                      # 0 à la crête -> 1 en bas
    if neige > 0:
        sn = smoothstep(neige, neige * 0.4, alt + (hm - 0.5) * 0.25)[..., None]
        c = c * (1 - sn) + (col('#f4f6fb')[None, None] * (0.72 + 0.28 * t)) * sn
    if foret > 0:
        fo = smoothstep(1 - foret, 1 - foret * 0.5, alt + (hm - 0.5) * 0.3)[..., None]
        tx = bruit(w, h, seed + 5, base=90, octv=2, tile=True)[..., None]
        c = c * (1 - fo) + col(foret_c)[None, None] * (0.7 + 0.5 * tx) * (0.75 + 0.35 * t) * fo
    out = np.empty((h, w, 4), F32); out[..., :3] = np.clip(c, 0, 255) * a[..., None]; out[..., 3] = a
    return out


def skyline(w=3072, h=300, seed=1, c_mur='#56606e', c_fen='#ffd9a0', allume=0.0, L=(-0.7, -0.4)):
    """ligne de toits d'une ville lointaine (immeubles) périodique -> RGBA prémultiplié float32"""
    r = rng(seed)
    im = np.zeros((h, w, 3), F32); al = np.zeros((h, w), F32)
    x = 0
    while x < w:
        bw = int(r.integers(40, 150)); bh = int(h * (0.25 + 0.7 * r.random() ** 1.6))
        t = 0.75 + 0.5 * r.random()
        x1 = min(w, x + bw)
        im[h - bh:, x:x1] = col(c_mur) * t; al[h - bh:, x:x1] = 1
        if L[0] < 0: im[h - bh:, x:x + max(2, bw // 6)] *= 1.25
        else: im[h - bh:, max(x, x1 - max(2, bw // 6)):x1] *= 1.25
        for wy in range(h - bh + 8, h - 6, 11):
            for wx in range(x + 6, x1 - 6, 9):
                if r.random() < 0.55:
                    on = r.random() < allume
                    im[wy:wy + 5, wx:wx + 4] = col(c_fen) * (0.9 + 0.3 * r.random()) if on else col(c_mur) * t * 0.62
        x += bw + int(r.integers(0, 30))
    out = np.empty((h, w, 4), F32); out[..., :3] = im * al[..., None]; out[..., 3] = al
    return out


# ------------------------------------------------------------------ façades
def facade(T, x0, x1, y0, y1, mur, etages=3, trav=6.0, fen=(14.0, 20.0), allege=10.0, L=(-0.7, -0.6), lum=None, seed=1,
           socle=None, socle_h=9.0, corniche=4.0, porte=None, cadre='#e9e6df', allume=0.0, rideaux=True, volets=False, prof=0.0):
    """peint une façade d'immeuble sur la Toile T : mur (tuile matière), socle, grille de fenêtres (cadres, vitres qui
    reflètent le ciel, intérieurs sombres ou éclairés), appuis et leurs ombres, corniche, porte. Renvoie la liste des
    fenêtres [(x0, y0, x1, y1, allumée)] en coordonnées monde (pour les lumières, tremblements et bris de vitre)."""
    lum = lum or {}
    r = rng(seed)
    ciel_h, ciel_b = col(lum.get('vitre_h', '#9fc4e8')), col(lum.get('vitre_b', '#e8eef2'))
    T.mat(x0, y0, x1, y1, mur, ech=T.k * 1.0)
    if socle is not None: T.mat(x0, y0, x1, y0 + socle_h, socle, ech=T.k)
    T.rect(x0, y0 + socle_h - 0.5, x1, y0 + socle_h + 0.6, '#000000', 0.25, 'atop', 0.5)
    hh = (y1 - y0 - socle_h - corniche) / etages
    n = max(1, int((x1 - x0 - 8) / (fen[0] + trav))); pas = (x1 - x0) / n
    fw, fh = fen
    wins = []
    lx = -1 if L[0] < 0 else 1
    for e in range(etages):
        yb = y0 + socle_h + e * hh + allege * (0.6 if e == 0 else 1.0) * min(1.0, hh / (fh + allege + 4))
        for i in range(n):
            cx = x0 + (i + 0.5) * pas
            if porte and e == 0 and abs(cx - porte[0]) < porte[1] / 2 + fw * 0.7: continue
            a, b = cx - fw / 2, cx + fw / 2
            on = r.random() < allume
            T.rect(a - 1.4, yb - 1.4, b + 1.4, yb + fh + 1.4, cadre, 1.0)                       # encadrement
            if on:
                T.rect(a, yb, b, yb + fh, lum.get('fen_on', '#ffd08a'), 1.0)
                T.degrade(a, yb, b, yb + fh, 0.78, 1.08)
                if rideaux and r.random() < 0.6:
                    T.rect(a, yb, a + fw * 0.22, yb + fh, '#c98d54', 0.55); T.rect(b - fw * 0.22, yb, b, yb + fh, '#c98d54', 0.55)
                if r.random() < 0.35: T.rect(a + fw * 0.3, yb, a + fw * 0.62, yb + fh * 0.45, '#3a2a22', 0.55, blur=0.6)   # silhouette de meuble
            else:
                T.rect(a, yb, b, yb + fh, '#10151c', 1.0)
                g = np.linspace(0, 1, 8)
                for q in range(7):                                                              # reflet du ciel dans la vitre
                    t = g[q]
                    T.rect(a, yb + fh * t, b, yb + fh * g[q + 1], ciel_b * (1 - t) + ciel_h * t, 0.50 + 0.22 * t)
                T.poly([(a, yb + fh * 0.55), (a + fw * 0.5, yb + fh), (a + fw * 0.2, yb + fh), (a, yb + fh * 0.8)], '#ffffff', 0.10)
                if rideaux and r.random() < 0.45: T.rect(a, yb, a + fw * (0.2 + 0.2 * r.random()), yb + fh, '#d9d2c4', 0.5)
            T.rect(cx - 0.45, yb, cx + 0.45, yb + fh, cadre, 1.0)                               # meneaux
            T.rect(a, yb + fh * 0.62 - 0.4, b, yb + fh * 0.62 + 0.4, cadre, 1.0)
            T.rect(a if lx < 0 else b - 1.0, yb, a + 1.0 if lx < 0 else b, yb + fh, '#000000', 0.30)   # ombre de l'embrasure
            T.rect(a, yb + fh - 1.2, b, yb + fh, '#000000', 0.32)
            T.rect(a - 2.2, yb - 2.6, b + 2.2, yb - 1.2, cadre, 1.0)                           # appui
            T.rect(a - 2.2, yb - 5.0, b + 2.2, yb - 2.6, '#000000', 0.22, 'atop', 0.9)          # son ombre
            if volets:
                for sx in (a - fw * 0.5 - 1.6, b + 1.6):
                    T.rect(sx, yb, sx + fw * 0.5, yb + fh, lum.get('volet', '#4f6a58'), 1.0)
            wins.append((a, yb, b, yb + fh, on))
    if porte:
        px, pw, ph = porte[0], porte[1], porte[2]
        T.rect(px - pw / 2 - 2, y0, px + pw / 2 + 2, y0 + ph + 2, cadre, 1.0)
        T.rect(px - pw / 2, y0, px + pw / 2, y0 + ph, lum.get('porte', '#3b2a22'), 1.0)
        T.rect(px - 0.4, y0, px + 0.4, y0 + ph, '#000000', 0.5)
        for sx in (-1, 1):
            T.rect(px + sx * pw * 0.25 - pw * 0.16, y0 + ph * 0.45, px + sx * pw * 0.25 + pw * 0.16, y0 + ph * 0.9, '#1a222c', 1.0)
            T.rect(px + sx * pw * 0.25 - pw * 0.16, y0 + ph * 0.45, px + sx * pw * 0.25 + pw * 0.16, y0 + ph * 0.9, ciel_b, 0.25)
        T.degrade(px - pw / 2, y0, px + pw / 2, y0 + ph, 0.7, 1.0)
    T.rect(x0 - 1.5, y1 - corniche, x1 + 1.5, y1, cadre, 1.0)                                    # corniche
    T.rect(x0, y1 - corniche - 3.5, x1, y1 - corniche, '#000000', 0.30, 'atop', 1.0)
    T.ombre(x0, y0 - 2, x1, y0 + 7.0, 0.34, 3.0)                                               # occlusion au pied du mur
    return wins
