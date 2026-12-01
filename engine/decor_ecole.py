"""Décor D2 : « la cour de l'école en papier », peint procéduralement (calques en profondeur + flou de profondeur).

Le design est le nôtre : une école de papier et de carton, façon livre animé (pop-up). Murs de papier réglé (lignes bleues,
marge rouge), traits de crayon qui débordent un peu aux angles, coins cornés, toits en papier plié en accordéon, piliers en
carton ondulé, arbres découpés en trois épaisseurs de papier, gravier clair. Rien d'un jeu existant.

Vues (D.bg = dict(kind='world', variant='ecole.<vue>.<lumière>[.miroir]'), ou decor_ecole.bg(vue, lumiere)) :
  cour     la cour en plan large : tour de l'horloge au fond, préau à gauche (piliers en carton, gradins), arbres, gravier
  plongee  la même cour vue d'en haut (depuis la tour) ; caméra : cam_plongee(D.cam, …)
  tour     le pied de la tour de l'horloge en plan serré (mur où l'on s'écrase : D.decal('mur_cratere', x, y, r))
  facade   la façade de l'école, fenêtre brisée de #général, lumière chaude derrière (gros plan dans l'encadrement)
Lumières : crepuscule (principale), nuit, aube, coucher.
Premier plan (devant les persos) : premier_plan(D, durée, vue) ; feuilles de papier qui volent : feuilles(D, durée, …).

Monde : x vers la droite, y vers le haut, d = profondeur derrière le plan des persos (d < 0 : devant), en px de planche « x3 »
(Evan ≈ 33). La caméra du moteur (cx, cy, z, roll, hc) est complétée par une distance D(z) : un zoom est en partie un
travelling (dolly), donc le décor change de perspective quand la caméra avance (effet 3D, persos en 2D).
S'enregistre dans backdrop.py (une ligne) : backdrop.get / render_bg / decal_tex reconnaissent les variantes 'ecole…'.
Voir engine/README.md, section « Décor : la cour de l'école ».
"""
import math, os, hashlib, json
import numpy as np
import cv2
from .gfx import W, H, fbm, nfbm, smoothstep, hexc, rng
from . import paths

VERSION = 19                     # à augmenter quand la peinture change (invalide le cache)
CACHE = paths.CACHE
F32 = np.float32
VUES = ('cour', 'plongee', 'tour', 'facade')
LUMIERES = ('crepuscule', 'nuit', 'aube', 'coucher')

# ------------------------------------------------------------------ caméra : distance qui dépend du zoom (zoom = en partie travelling)
D0, ZREF, GAMMA = 300.0, 5.0, 0.35
LOI = {'cour': (300.0, 5.0, 0.35), 'tour': (300.0, 5.0, 0.35), 'facade': (260.0, 5.0, 0.30), 'plongee': (680.0, 2.5, 0.25)}
DOF_A, DOF_B, DOF_MAX = 0.85, 2.2, 22.0      # flou de profondeur : sigma (px plein écran) = (A z + B) |d| / (D + d)


def distance(vue, z):
    d0, zr, g = LOI.get(vue, LOI['cour'])
    return d0 * (zr / max(0.6, z)) ** g


def coc(vue, z, d, dof=None):
    """sigma du flou (px plein écran) d'un objet à la profondeur d"""
    D = distance(vue, z)
    f = abs(d) / max(1.0, D + d) if d > -0.95 * D else 20.0
    base = (DOF_A * z + DOF_B) if dof is None else dof
    return min(DOF_MAX, base * f)


# ------------------------------------------------------------------ lumières (palettes)
PAL = {
    'crepuscule': dict(
        sky=['#1a1240', '#2a1d5c', '#45307e', '#6c3e8e', '#9c4f8e', '#d0708a', '#f2976f', '#ffc46a', '#ffe9a8'],
        sky_pos=[0.0, 0.16, 0.32, 0.48, 0.61, 0.73, 0.84, 0.94, 1.0],
        band='#ffd07a', band_k=0.80, glow='#fff0c0', glow_k=0.9, glow_x=0.0,
        cloud=('#2a1d55', '#5b3c84', '#f09a86', '#ffe0a0'), cover=(0.50, 0.70), stars=0.0, moon=None,
        face='#a896be', face_top='#d8c0c8', haut='#ffd9a0', rim='#ffc46a', rim_k=0.85,
        haze='#c792ae', haze_k=0.55, haze_d=2600.0,
        paper='#f2e8d4', ruled='#7d9ad6', margin='#e0605e', card='#c88f58', card2='#9a6a42', flute='#7a5434',
        roof='#5a4590', roof2='#3c2d68', fascia='#b8504a', fascia2='#8a3440', slab='#a49cae',
        win_lit='#f2bd78', win_dark='#3a3168', lit_frac=0.55, glass='#8fa8e8',
        tree=('#20284a', '#30456a', '#506e84', '#86a094'), trunk='#5c4050',
        gravel=('#a89aa6', '#b8a9ad', '#c6b6b4', '#d4c4bc'), sol='#ffffff', sol_far='#b894ac',
        chalk='#f7f2ea', pencil='#2c2140', shadow='#6c5a8c', shadow_k=0.30, shade_dir=(0.0, 1.0),
        lamp=None, pools=0.0, bokeh=1.0, interior='#ffb860',
    ),
    'coucher': dict(
        sky=['#3a3a8c', '#5a4fa6', '#8a62b0', '#c27aa8', '#ec9690', '#ffb77c', '#ffd17e', '#ffe7a4', '#fff6d0'],
        sky_pos=[0.0, 0.16, 0.32, 0.48, 0.61, 0.73, 0.84, 0.94, 1.0],
        band='#ffd890', band_k=0.75, glow='#fff4cc', glow_k=1.0, glow_x=-420.0,
        cloud=('#4a3f86', '#8a64a8', '#ffb48a', '#fff0c0'), cover=(0.52, 0.70), stars=0.0, moon=None,
        face='#d4bcc4', face_top='#f0d8c8', haut='#ffe0a8', rim='#ffd080', rim_k=0.8,
        haze='#e8b4b0', haze_k=0.45, haze_d=2600.0,
        paper='#f4ead6', ruled='#7d9ad6', margin='#e0605e', card='#cf9a62', card2='#a8764a', flute='#80583a',
        roof='#6a5aa8', roof2='#4a3c80', fascia='#c4584c', fascia2='#963a40', slab='#b4aab4',
        win_lit='#ffd27e', win_dark='#4a4080', lit_frac=0.30, glass='#9fb8f0',
        tree=('#2e4a52', '#40685e', '#66906a', '#a8c084'), trunk='#6a4836',
        gravel=('#bcaca8', '#cabcb4', '#d6c8bc', '#e2d6c8'), sol='#ffffff', sol_far='#d8b0ac',
        chalk='#fbf6ee', pencil='#30263e', shadow='#7a6488', shadow_k=0.26, shade_dir=(0.45, 1.0),
        lamp=None, pools=0.0, bokeh=0.7, interior='#ffc070',
    ),
    'nuit': dict(
        sky=['#05081a', '#0a1030', '#121b48', '#1c2a60', '#263a76', '#334c88', '#3f5c96', '#4c6aa0', '#5a76a8'],
        sky_pos=[0.0, 0.16, 0.32, 0.48, 0.61, 0.73, 0.84, 0.94, 1.0],
        band='#6f86c0', band_k=0.25, glow='#a8c0ff', glow_k=0.25, glow_x=0.0,
        cloud=('#0a1030', '#22305e', '#5a74b0', '#a8c4ff'), cover=(0.60, 0.80), stars=1.0,
        moon=dict(x=-1350.0, y=1650.0, r=230.0, col='#cfe2ff', halo='#7fa6ff'),
        face='#6a76a8', face_top='#8a96c8', haut='#b8cbff', rim='#bcd4ff', rim_k=0.65,
        haze='#3c4c84', haze_k=0.45, haze_d=2600.0,
        paper='#e8e4dc', ruled='#7d9ad6', margin='#e0605e', card='#b28a60', card2='#86643e', flute='#5e4430',
        roof='#2a2c5e', roof2='#1c1e44', fascia='#7a3448', fascia2='#56243a', slab='#7c82a0',
        win_lit='#ffc874', win_dark='#1c2048', lit_frac=0.40, glass='#6f8ad0',
        tree=('#0e1630', '#1a2a4a', '#2c4664', '#4c6c84'), trunk='#2c2638',
        gravel=('#6e7088', '#7c7e94', '#8a8ca0', '#989aac'), sol='#ffffff', sol_far='#3e4a78',
        chalk='#e8ecf8', pencil='#141428', shadow='#2a3058', shadow_k=0.20, shade_dir=(0.0, 1.0),
        lamp='#ffe2a8', pools=1.0, bokeh=1.4, interior='#ffb058',
    ),
    'aube': dict(
        sky=['#4f78c8', '#6890d6', '#8aaee2', '#b0c8ec', '#d6daea', '#f2d6d0', '#ffd6b8', '#ffe4bc', '#fff4dc'],
        sky_pos=[0.0, 0.16, 0.32, 0.48, 0.61, 0.73, 0.84, 0.94, 1.0],
        band='#ffd8a8', band_k=0.65, glow='#fff6dc', glow_k=0.9, glow_x=900.0,
        cloud=('#8a9cc8', '#d4d2e8', '#ffd2b8', '#fff4e4'), cover=(0.56, 0.74), stars=0.0, moon=None,
        face='#dcd6e8', face_top='#f4ecec', haut='#fff0dc', rim='#ffe2b8', rim_k=0.55,
        haze='#e6dcea', haze_k=0.45, haze_d=2600.0,
        paper='#f6eee0', ruled='#7d9ad6', margin='#e0605e', card='#d4a070', card2='#ac7c50', flute='#86603e',
        roof='#7c74b8', roof2='#5a5496', fascia='#cc6258', fascia2='#a04448', slab='#c0bcc8',
        win_lit='#ffe0a0', win_dark='#7a86b8', lit_frac=0.15, glass='#b4c8f0',
        tree=('#2c5050', '#3e7062', '#60946e', '#a0c486'), trunk='#6c5040',
        gravel=('#c0b8b8', '#ccc4c2', '#d8d0ca', '#e4ddd4'), sol='#ffffff', sol_far='#d4ccdc',
        chalk='#fffaf2', pencil='#34304a', shadow='#8a86a8', shadow_k=0.22, shade_dir=(-0.55, 1.0),
        lamp=None, pools=0.0, bokeh=0.5, interior='#ffd090',
    ),
}


def C(h):
    return np.array(hexc(h), F32)


# ------------------------------------------------------------------ grain du papier (tuile périodique)
_GR = {}


def grain_tile():
    g = _GR.get('g')
    if g is None:
        a = fbm(512, 512, 911, octaves=3, base=128, persistence=0.55, stretch=(4.0, 1.0), tile_x=True, tile_y=True)
        b = fbm(512, 512, 912, octaves=2, base=32, persistence=0.5, tile_x=True, tile_y=True)
        g = (a - a.mean()) / (a.std() + 1e-6) * 0.8 + (b - b.mean()) / (b.std() + 1e-6) * 0.2
        _GR['g'] = g = g.astype(F32)
    return g


def grain_roi(x0, y0, w, h):
    g = grain_tile()
    return g[np.ix_((np.arange(h) + y0) % 512, (np.arange(w) + x0) % 512)]


# ------------------------------------------------------------------ carte peinte (texture en coordonnées monde)
class Card:
    """texture RGBA prémultipliée (float) ; un texel = 1/k px monde. Axe vertical de la texture = y (haut) ou d."""

    def __init__(self, x0, x1, y0, y1, k, lw=1.0, la=1.0):
        self.x0, self.x1, self.y0, self.y1, self.k = float(x0), float(x1), float(y0), float(y1), float(k)
        self.lw, self.la = lw, la          # épaisseur / opacité des traits de crayon (cartes lointaines : plus gras)
        self.w = max(2, int(round((x1 - x0) * k))); self.h = max(2, int(round((y1 - y0) * k)))
        self.P = np.zeros((self.h, self.w, 3), F32); self.A = np.zeros((self.h, self.w), F32)

    def T(self, x, y):
        return ((x - self.x0) * self.k, (self.y1 - y) * self.k)

    def TP(self, pts):
        return np.array([self.T(x, y) for x, y in pts], F32)

    # ---- masques (texels)
    def _roi(self, x0, y0, w, h):
        X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(self.w, x0 + w), min(self.h, y0 + h)
        if X1 <= X0 or Y1 <= Y0: return None
        return X0, Y0, X1, Y1

    def mask_poly(self, tp):
        tp = np.asarray(tp, F32).reshape(-1, 2)
        x0 = int(np.floor(tp[:, 0].min())) - 2; y0 = int(np.floor(tp[:, 1].min())) - 2
        x1 = int(np.ceil(tp[:, 0].max())) + 3; y1 = int(np.ceil(tp[:, 1].max())) + 3
        m = np.zeros((max(1, y1 - y0), max(1, x1 - x0)), np.uint8)
        cv2.fillPoly(m, [np.round((tp - [x0, y0]) * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
        return m.astype(F32) / 255.0, x0, y0

    def mask_ellipse(self, cx, cy, rx, ry, ang=0.0):
        x0 = int(cx - max(rx, ry)) - 3; y0 = int(cy - max(rx, ry)) - 3
        w = int(2 * max(rx, ry)) + 7
        m = np.zeros((w, w), np.uint8)
        cv2.ellipse(m, (int(round((cx - x0) * 16)), int(round((cy - y0) * 16))), (max(1, int(rx * 16)), max(1, int(ry * 16))), ang, 0, 360, 255, -1, cv2.LINE_AA, 4)
        return m.astype(F32) / 255.0, x0, y0

    def comp(self, mk, col, a=1.0, mode='over', grain=0.0):
        """mk = (masque, x0, y0) ; col = couleur BGR (3,) ou image alignée sur le masque"""
        m, x0, y0 = mk
        r = self._roi(x0, y0, m.shape[1], m.shape[0])
        if r is None: return
        X0, Y0, X1, Y1 = r
        mm = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a
        c = np.asarray(col, F32)
        if c.ndim == 3: c = c[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        if grain:
            c = c * (1.0 + 0.5 * grain * grain_roi(X0, Y0, X1 - X0, Y1 - Y0))[..., None]
        P = self.P[Y0:Y1, X0:X1]; A = self.A[Y0:Y1, X0:X1]
        m3 = mm[..., None]
        if mode == 'over':
            P *= (1 - m3); P += c * m3; A *= (1 - mm); A += mm
        elif mode == 'atop':                    # peint sur la surface existante seulement
            P *= (1 - m3); P += c * (m3 * A[..., None])
        elif mode == 'under':                   # derrière ce qui existe (ombres portées)
            P += c * (m3 * (1 - A[..., None])); A += mm * (1 - A)
        elif mode == 'add':                     # lumière (ne change pas l'opacité)
            P += c * m3
        elif mode == 'mul':
            P *= (1 - m3) + (c / 255.0) * m3
        elif mode == 'erase':
            P *= (1 - m3); A *= (1 - mm)

    # ---- formes en coordonnées monde
    def poly(self, pts, col, a=1.0, mode='over', grain=0.05):
        mk = self.mask_poly(self.TP(pts))
        self.comp(mk, col, a, mode, grain)
        return mk

    def rect(self, x0, y0, x1, y1, col, a=1.0, mode='over', grain=0.05):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, a, mode, grain)

    def ellipse(self, x, y, rx, ry, col, a=1.0, mode='over', grain=0.04, ang=0.0):
        cx, cy = self.T(x, y)
        mk = self.mask_ellipse(cx, cy, rx * self.k, ry * self.k, ang)
        self.comp(mk, col, a, mode, grain)
        return mk

    def shadow(self, mk, col, a=0.35, dx=1.5, dy=-2.0, blur=2.0, mode='under'):
        """ombre portée douce d'une forme (décalage en px monde, y vers le haut)"""
        m, x0, y0 = mk
        b = int(blur * self.k * 3) + 2
        mm = np.pad(m, b)
        mm = cv2.GaussianBlur(mm, (0, 0), max(0.5, blur * self.k))
        self.comp((mm, x0 - b + int(round(dx * self.k)), y0 - b - int(round(dy * self.k))), col, a, mode, 0.0)

    def pencil(self, pts, col, w=1.4, a=0.7, closed=False, seed=0, wob=0.5, over=2.5, step=7.0):
        """trait de crayon : léger tremblé, grain du graphite, dépasse un peu aux extrémités (px texel pour w, wob, over)"""
        tp = self.TP(pts)
        if closed: tp = np.vstack([tp, tp[:1]])
        w = w * self.lw; a = min(1.0, a * self.la)
        r = rng(seed)
        segs = []
        if over > 0 and not closed and len(tp) >= 2:
            d0 = tp[0] - tp[1]; d1 = tp[-1] - tp[-2]
            tp = tp.copy()
            tp[0] = tp[0] + d0 / (np.linalg.norm(d0) + 1e-6) * over * (0.4 + 0.6 * r.random())
            tp[-1] = tp[-1] + d1 / (np.linalg.norm(d1) + 1e-6) * over * (0.4 + 0.6 * r.random())
        dense = [tp[0]]
        for i in range(1, len(tp)):
            p0, p1 = tp[i - 1], tp[i]
            n = max(1, int(np.linalg.norm(p1 - p0) / step))
            for j in range(1, n + 1): dense.append(p0 + (p1 - p0) * j / n)
        dense = np.array(dense, F32)
        if wob > 0 and len(dense) > 2:
            tang = np.gradient(dense, axis=0)
            nrm = np.stack([-tang[:, 1], tang[:, 0]], 1); nrm /= (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-6)
            t = np.arange(len(dense), dtype=F32)
            off = (np.sin(t * 0.37 + r.random() * 6) * 0.6 + np.sin(t * 0.11 + r.random() * 6) * 0.4) * wob
            dense = dense + nrm * off[:, None]
        segs.append(dense)
        x0 = int(np.floor(dense[:, 0].min() - w - 3)); y0 = int(np.floor(dense[:, 1].min() - w - 3))
        x1 = int(np.ceil(dense[:, 0].max() + w + 4)); y1 = int(np.ceil(dense[:, 1].max() + w + 4))
        if x1 - x0 > 20000 or y1 - y0 > 20000: return
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.polylines(m, [np.round((s - [x0, y0]) * 16).astype(np.int32) for s in segs], False, 255, max(1, int(round(w))), cv2.LINE_AA, 4)
        mf = m.astype(F32) / 255.0
        mf *= 0.72 + 0.28 * np.clip(grain_roi(x0 * 3, y0 * 3, x1 - x0, y1 - y0) * 0.5 + 0.5, 0, 1)
        if w < 1.0: mf *= w
        self.comp((mf, x0, y0), col, a, 'over', 0.0)

    def pencil_rect(self, x0, y0, x1, y1, col, w=1.3, a=0.65, seed=0, wob=0.4):
        r = rng(seed)
        for i, (p, q) in enumerate((((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))):
            self.pencil([p, q], col, w, a * (0.85 + 0.15 * r.random()), seed=seed * 7 + i, wob=wob, over=2.0 + 2.5 * r.random())

    def hatch(self, mk, col, a=0.18, ang=55.0, gap=5.0, w=1.0, seed=0):
        """hachures de crayon à l'intérieur d'un masque (gap en texels)"""
        m, x0, y0 = mk
        h, wd = m.shape
        L = np.zeros((h, wd), np.uint8)
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        R = int(math.hypot(h, wd)) + 2
        r = rng(seed)
        k = -R
        while k < R:
            px, py = wd / 2 + (-s) * k, h / 2 + c * k
            jit = (r.random() - 0.5) * gap * 0.5
            p0 = (int((px - c * R + jit) * 16), int((py - s * R) * 16)); p1 = (int((px + c * R + jit) * 16), int((py + s * R) * 16))
            cv2.line(L, p0, p1, int(160 + 95 * r.random()), max(1, int(round(w))), cv2.LINE_AA, 4)
            k += gap * (0.8 + 0.4 * r.random())
        self.comp((L.astype(F32) / 255.0 * m, x0, y0), col, a, 'atop', 0.0)

    # ---- passes globales
    def rim(self, col, k=0.8, w=2.0, side=(0.0, 1.0)):
        """lumière de bord (contre-jour) : bords de la silhouette tournés vers side=(dx, dy) (y vers le haut), w en px monde"""
        A = self.A
        sh = max(1, int(round(w * self.k)))
        dx, dy = side
        Mt = np.float32([[1, 0, -dx * sh], [0, 1, dy * sh]])
        moved = cv2.warpAffine(A, Mt, (self.w, self.h), borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        e = np.clip(A - moved, 0, 1)
        e = cv2.GaussianBlur(e, (0, 0), max(0.6, sh * 0.45))
        cc = C(col) if isinstance(col, str) else np.asarray(col, F32)
        self.P += cc[None, None, :] * (e * k * A)[..., None]

    def vgrad(self, y0, y1, mul0, mul1):
        """multiplie la couleur par un dégradé vertical (y monde y0 -> mul0, y1 -> mul1), ex. ombre au pied des murs"""
        ys = self.y1 - (np.arange(self.h, dtype=F32) + 0.5) / self.k
        t = np.clip((ys - y0) / (y1 - y0 + 1e-6), 0, 1)
        m = mul0 + (mul1 - mul0) * t
        self.P *= m[:, None, None]

    def haze(self, col, amt):
        if amt <= 0.003: return
        self.P = self.P * (1 - amt) + C(col)[None, None, :] * (self.A[..., None] * amt)

    def pm8(self):
        out = np.empty((self.h, self.w, 4), np.uint8)
        out[..., :3] = np.clip(self.P, 0, 255); out[..., 3] = np.clip(self.A * 255, 0, 255)
        return out


def lit(p, col, face='face', amt=1.0):
    """couleur de surface sous la lumière de la palette (face = mur tourné vers la caméra, face_top = dessus)"""
    c = C(col) if isinstance(col, str) else np.asarray(col, F32)
    return c * (1 - amt + amt * C(p[face]) / 255.0)


def haze_amt(p, d):
    return p['haze_k'] * (1 - math.exp(-max(0.0, d) / p['haze_d']))


# ------------------------------------------------------------------ ciel
SKY_X0, SKY_X1, SKY_Y0, SKY_Y1, SKY_K, SKY_D = -9000, 9000, -300, 4700, 0.3, 6000.0


def paint_sky(p, seed):
    c = Card(SKY_X0, SKY_X1, SKY_Y0, SKY_Y1, SKY_K)
    h, w = c.h, c.w
    ys = (c.y1 - (np.arange(h, dtype=F32) + 0.5) / c.k)[:, None]
    xs = (c.x0 + (np.arange(w, dtype=F32) + 0.5) / c.k)[None, :]
    t = np.clip(1.0 - ys / 4300.0, 0, 1) ** 1.15
    cols = np.array([hexc(x) for x in p['sky']], F32)
    sky = np.zeros((h, w, 3), F32)
    tt = np.broadcast_to(t, (h, w))
    for ch in range(3): sky[..., ch] = np.interp(tt, p['sky_pos'], cols[:, ch])
    var = nfbm(w, h, seed + 1, octaves=3, base=3, stretch=(2.5, 1))
    sky *= (0.94 + 0.12 * var)[..., None]
    gx = p['glow_x']
    # bande d'or (ou lueur) à l'horizon, plus forte derrière la tour
    band = np.exp(-((ys - 650.0) / 900.0) ** 2) * (0.30 + 0.70 * np.exp(-((xs - gx) / 2200.0) ** 2))
    sky = sky + (C(p['band']) - sky) * (band * p['band_k'])[..., None]
    sun = np.exp(-(((xs - gx) / 900.0) ** 2 + ((ys - 450.0) / 700.0) ** 2))
    sky = sky + (C(p['glow']) - sky) * (np.clip(sun * p['glow_k'], 0, 1))[..., None]
    # nuages peints
    n = nfbm(w, h, seed + 2, octaves=6, base=5, persistence=0.56, stretch=(3.4, 1))
    n2 = nfbm(w, h, seed + 3, octaves=5, base=20, persistence=0.5, stretch=(4.5, 1))
    dens = 0.7 * n + 0.3 * n2
    lo, hi = p['cover']
    thr = lo + 0.30 * smoothstep(1700.0, 500.0, ys) * np.exp(-((xs - gx) / 1800.0) ** 2) + 0.10 * smoothstep(2600.0, 4200.0, ys)
    cov = smoothstep(thr, thr + (hi - lo) * 0.7, dens)
    dr = 14
    below = np.roll(dens, -dr, axis=0); above = np.roll(dens, dr, axis=0)
    litm = smoothstep(0.0, 0.10, dens - below)
    topm = smoothstep(0.0, 0.10, dens - above)
    near = np.exp(-(((xs - gx) / 2600.0) ** 2 + ((ys - 200.0) / 1600.0) ** 2))
    cd, cm, cl, cr = [C(x) for x in p['cloud']]
    body = cm + (cd - cm) * (topm * 0.7)[..., None]
    col = body + (cl - body) * ((litm ** 1.2) * (0.35 + 0.65 * near))[..., None]
    rim = cov * (1 - smoothstep(thr, thr + 0.07, np.roll(dens, -7, axis=0)))
    col = col + (cr - col) * (np.clip(rim, 0, 1) * (0.2 + 0.8 * near))[..., None]
    sky = sky + (col - sky) * (cov * 0.92)[..., None]
    # étoiles et lune (nuit)
    if p.get('stars'):
        r = rng(seed + 9)
        st = np.zeros((h, w), F32)
        ns = int(w * h / 900)
        sx = r.integers(0, w, ns); sy = r.integers(0, h, ns)
        keep = (c.y1 - sy / c.k) > 500
        b = r.random(ns) ** 3
        np.maximum.at(st, (sy[keep], sx[keep]), b[keep])
        st = cv2.GaussianBlur(st, (0, 0), 0.6) * 4.0
        sky += (st * (1 - cov) * p['stars'])[..., None] * C('#e8f0ff')[None, None, :] * 0.9
    mo = p.get('moon')
    if mo:
        mx, my = c.T(mo['x'], mo['y']); mr = mo['r'] * c.k
        yy, xx = np.mgrid[0:h, 0:w].astype(F32)
        dd = np.hypot(xx - mx, yy - my) / mr
        halo = np.exp(-np.maximum(dd - 1, 0) * 1.6) * (dd > 0.98)
        sky += (halo * 0.55)[..., None] * C(mo['halo'])[None, None, :] * 0.6
        disc = smoothstep(1.02, 0.98, dd)
        mcol = C(mo['col']) * (0.86 + 0.14 * nfbm(w, h, seed + 21, octaves=3, base=60))[..., None]
        sky = sky * (1 - disc[..., None]) + mcol * disc[..., None]
        sky = np.clip(sky, 0, 255)
    sky *= (1.0 + 0.03 * grain_roi(0, 0, w, h))[..., None]
    sky = cv2.GaussianBlur(sky, (0, 0), 1.0)
    c.P = sky; c.A[:] = 1.0
    if mo:   # cratères au crayon sur la lune (dessin d'écolier)
        r = rng(seed + 30)
        for i in range(6):
            a = r.random() * 6.28; rr = mo['r'] * (0.25 + 0.5 * r.random())
            cx, cy = mo['x'] + math.cos(a) * rr * 0.8, mo['y'] + math.sin(a) * rr * 0.8
            cr_ = mo['r'] * (0.08 + 0.12 * r.random())
            pts = [(cx + math.cos(t) * cr_, cy + math.sin(t) * cr_) for t in np.linspace(0, 6.28, 14)]
            c.pencil(pts, C('#8c9cc4'), w=1.2, a=0.55, seed=40 + i, wob=0.3, over=0)
    return c


# ------------------------------------------------------------------ gravier (tuile de détail, multiplicateur ~1)
GRAV_T, GRAV_K = 1024, 3.0


def paint_gravel(seed):
    T = GRAV_T
    r = rng(seed)
    base = 0.86 + 0.10 * fbm(T, T, seed, octaves=4, base=16, tile_x=True, tile_y=True)
    img = np.repeat(base[..., None], 3, 2).astype(F32)
    n = 26000
    xs = r.random(n) * T; ys = r.random(n) * T
    rad = r.choice([1.0, 1.2, 1.5, 1.8, 2.2, 2.8], n, p=[0.25, 0.22, 0.2, 0.15, 0.12, 0.06])
    tone = 0.93 + 0.16 * r.random(n)
    warm = (r.random(n) - 0.5) * 0.10
    for i in range(n):
        x, y, rr = xs[i], ys[i], rad[i]
        t = tone[i]
        col = (t * (1 - warm[i]), t, t * (1 + warm[i] * 0.6))
        dk = (t * 0.84, t * 0.84, t * 0.86)
        for ox in ((0,) if T - 4 > x > 4 else (0, -T, T)):
            for oy in ((0,) if T - 4 > y > 4 else (0, -T, T)):
                cx, cy = int((x + ox) * 16), int((y + oy) * 16)
                cv2.circle(img, (cx + 10, cy + 12), int(rr * 16), dk, -1, cv2.LINE_AA, 4)
                cv2.circle(img, (cx, cy), int(rr * 16), col, -1, cv2.LINE_AA, 4)
    pad = 6
    big = np.pad(img, ((pad, pad), (pad, pad), (0, 0)), mode='wrap')
    img = cv2.GaussianBlur(big, (0, 0), 0.55)[pad:-pad, pad:-pad]
    img /= img.reshape(-1, 3).mean(0)[None, None, :]
    sharp = np.clip(img * 128.0, 0, 255).astype(np.uint8)
    big = np.pad(img, ((24, 24), (24, 24), (0, 0)), mode='wrap')
    soft = np.clip(cv2.GaussianBlur(big, (0, 0), 4.0)[24:-24, 24:-24] * 128.0, 0, 255).astype(np.uint8)
    return sharp, soft


# ------------------------------------------------------------------ disposition de la cour (monde)
TOUR = dict(d=1340.0, x0=-100.0, x1=100.0, h=610.0, toit=800.0, hor_y=500.0, hor_r=64.0)
PREAU = dict(x0=-1080.0, x1=-188.0, piliers=[-200.0, -345.0, -490.0, -635.0, -780.0, -925.0, -1066.0], pw=8.5,
             y=120.0, fy=146.0, d0=6.0, d1=250.0)
GRADINS = [(150.0, 9.0), (175.0, 18.0), (200.0, 27.0), (225.0, 36.0)]     # (profondeur de la contremarche, hauteur)
GRAD_X = (-1010.0, -300.0)
FEUILLES_SOL = [(-120.0, -60.0, 20.0), (260.0, 40.0, -35.0), (90.0, 180.0, 60.0), (-430.0, 120.0, 10.0), (520.0, -90.0, 80.0),
                (-640.0, -40.0, -20.0), (700.0, 260.0, 30.0), (-260.0, 320.0, -70.0), (380.0, 420.0, 15.0), (-40.0, 520.0, 45.0),
                (900.0, 60.0, -10.0), (-880.0, 60.0, 50.0), (160.0, -170.0, -55.0), (-330.0, -150.0, 25.0)]
ARBRES_FOND = [(-2150, 'rond', 215), (-1720, 'cypres', 250), (-1560, 'rond', 190), (-1280, 'sapin', 230), (-960, 'rond', 200),
               (-640, 'cypres', 235), (-470, 'rond', 175), (430, 'rond', 185), (600, 'cypres', 240), (880, 'rond', 205),
               (1230, 'sapin', 225), (1420, 'rond', 230), (1700, 'cypres', 250), (1980, 'rond', 200), (2350, 'sapin', 220)]
ARBRES_MILIEU = [(-1500, 'rond', 260), (760, 'rond', 250), (1820, 'rond', 270), (-2250, 'cypres', 280)]
POTEAUX = [(400.0, 330.0), (1250.0, 330.0), (2150.0, 330.0), (-1480.0, 330.0)]           # projecteurs du terrain (x, profondeur)


def _windows_row(c, p, x0, x1, ybot, ytop, wwin, gap, seed, lit_frac, arch=False):
    """une rangée de fenêtres découpées dans le papier, avec croisillons au crayon ; les fenêtres allumées brillent"""
    r = rng(seed)
    n = int((x1 - x0 + gap) // (wwin + gap))
    if n <= 0: return
    tot = n * wwin + (n - 1) * gap
    xs = x0 + (x1 - x0 - tot) / 2
    pc = C(p['pencil'])
    for i in range(n):
        a, b = xs + i * (wwin + gap), xs + i * (wwin + gap) + wwin
        on = r.random() < lit_frac
        hh = ytop - ybot
        if arch:
            pts = [(a, ybot), (b, ybot), (b, ytop - wwin / 2)] + [((a + b) / 2 + math.cos(t) * wwin / 2, ytop - wwin / 2 + math.sin(t) * wwin / 2) for t in np.linspace(0, math.pi, 10)] + [(a, ytop - wwin / 2)]
        else:
            pts = [(a, ybot), (b, ybot), (b, ytop), (a, ytop)]
        if on:
            mk = c.poly(pts, C(p['win_lit']) * (0.85 + 0.3 * r.random()), grain=0.03)
            # dégradé chaud + store à moitié baissé parfois
            if r.random() < 0.35:
                c.rect(a, ytop - hh * (0.25 + 0.3 * r.random()), b, ytop, C(p['win_lit']) * 0.72, mode='atop', grain=0.05)
            mg, gx0, gy0 = mk
            gl = cv2.GaussianBlur(np.pad(mg, 12), (0, 0), 5.0)
            c.comp((gl, gx0 - 12, gy0 - 12), C(p['win_lit']), 0.35 * p['bokeh'], 'add')
        else:
            dark = C(p['win_dark'])
            mk = c.poly(pts, dark, grain=0.04)
            # reflet du ciel en diagonale
            c.poly([(a, ybot + hh * 0.55), (a + wwin * 0.5, ytop), (a + wwin * 0.8, ytop), (a, ybot + hh * 0.2)], C(p['glass']), a=0.22, mode='atop', grain=0)
        # croisillons + cadre au crayon
        c.pencil([((a + b) / 2, ybot), ((a + b) / 2, ytop - (wwin / 2 if arch else 0))], pc, 1.0, 0.55, seed=seed + i * 3, wob=0.2, over=0)
        c.pencil([(a, ybot + hh * 0.55), (b, ybot + hh * 0.55)], pc, 1.0, 0.5, seed=seed + i * 3 + 1, wob=0.2, over=0)
        c.pencil(pts, pc, 1.3, 0.7, closed=True, seed=seed + i * 3 + 2, wob=0.35)
        # appui de fenêtre (bande claire)
        c.rect(a - 2.5, ybot - 3.5, b + 2.5, ybot, C(p['paper']) * 0.92, grain=0.05)


def _ruled(c, p, x0, x1, y0, y1, gap=9.0, margin=True, a=0.22):
    """lignes de cahier (bleues) + marge rouge sur un mur de papier"""
    ys = np.arange(y0 + gap, y1, gap)
    for i, y in enumerate(ys):
        c.pencil([(x0, y), (x1, y)], C(p['ruled']), max(1.0, 0.45 * c.k) / c.lw, a, seed=int(y * 7 + x0), wob=0.15, over=0, step=30)
    if margin:
        mx = x0 + min(26.0, (x1 - x0) * 0.12)
        c.pencil([(mx, y0), (mx, y1)], C(p['margin']), max(1.2, 0.7 * c.k) / c.lw, min(1.0, a * 1.6), seed=int(x0), wob=0.2, over=0, step=30)


def _dogear(c, p, x, y, s, side=1):
    """coin corné en haut d'un mur (side=+1 coin droit, -1 coin gauche) : le coin est replié vers l'avant"""
    tri = [(x, y), (x - side * s, y), (x, y - s)]
    c.comp(c.mask_poly(c.TP(tri)), np.zeros(3, F32), 1.0, 'erase')
    flap = [(x - side * s, y), (x, y - s), (x - side * s, y - s)]
    fm = c.mask_poly(c.TP(flap))
    c.shadow(fm, C(p['pencil']), 0.30, dx=-side * 1.5, dy=-1.5, blur=2.0, mode='atop')
    c.comp(fm, lit(p, '#f8f0e0', 'face_top') * 0.96, 1.0, 'over', 0.04)
    c.pencil(flap, C(p['pencil']), 1.2, 0.65, closed=True, seed=int(x) & 0xffff, wob=0.2)


def _roof(c, p, x0, x1, y0, y1, kind='croupe', pleats=11.0, seed=0, inset=None):
    """toit en papier plié en accordéon (croupe = trapèze, pignon = triangle, arche = demi-cylindre)"""
    pc = C(p['pencil'])
    if inset is None: inset = (y1 - y0) * 0.9
    if kind == 'pignon':
        pts = [(x0 - 6, y0), (x1 + 6, y0), ((x0 + x1) / 2, y1)]
    elif kind == 'arche':
        cx, rx = (x0 + x1) / 2, (x1 - x0) / 2 + 5
        pts = [(cx + math.cos(t) * rx, y0 + math.sin(t) * (y1 - y0)) for t in np.linspace(0, math.pi, 28)]
    else:
        pts = [(x0 - 6, y0), (x1 + 6, y0), (x1 - inset, y1), (x0 + inset, y1)]
    base = lit(p, p['roof'], 'face_top', 0.6)
    mk = c.poly(pts, base, grain=0.06)
    # plis : bandes alternées (accordéon)
    m, mx0, my0 = mk
    hh, ww = m.shape
    xs = (np.arange(ww, dtype=F32) + mx0) / c.k + c.x0
    tri = np.abs(np.mod(xs / pleats, 1.0) - 0.5) * 2
    shade = 0.80 + 0.30 * smoothstep(0.1, 0.9, tri)
    c.comp((m, mx0, my0), np.broadcast_to(base[None, None, :] * shade[None, :, None], (hh, ww, 3)), 1.0, 'atop')
    # lignes de pli au crayon
    k = math.floor(x0 / pleats)
    while k * pleats < x1:
        xx = k * pleats
        if x0 + 2 < xx < x1 - 2:
            if kind == 'pignon':
                yt = y0 + (y1 - y0) * (1 - abs(xx - (x0 + x1) / 2) / ((x1 - x0) / 2 + 6))
            elif kind == 'arche':
                u = (xx - (x0 + x1) / 2) / ((x1 - x0) / 2 + 5)
                yt = y0 + (y1 - y0) * math.sqrt(max(0.0, 1 - u * u))
            else:
                yt = y1 if (x0 + inset) <= xx <= (x1 - inset) else y0 + (y1 - y0) * (min(xx - x0 + 6, x1 + 6 - xx) / (inset + 6))
            c.pencil([(xx, y0 + 1), (xx, yt - 1)], pc, 0.9, 0.28, seed=seed + int(xx), wob=0.25, over=0, step=12)
        k += 1
    c.pencil(pts, pc, 1.5, 0.75, closed=True, seed=seed + 1, wob=0.5)
    return mk


def _wall(c, p, x0, x1, y0, y1, seed, ruled=True, ear=True, top_col=None):
    """mur de papier tourné vers la caméra (lumière de la palette), ombre en pied, lignes de cahier, coin corné"""
    col = lit(p, p['paper'], 'face')
    mk = c.rect(x0, y0, x1, y1, col, grain=0.05)
    c.shadow(mk, C(p['pencil']), 0.22, dx=-2.0, dy=-1.0, blur=3.0, mode='under')
    _folds(c, p, x0, x1, y0, y1, seed)
    if ruled: _ruled(c, p, x0, x1, y0, y1, gap=9.0, margin=True, a=0.34)
    return mk


def _folds(c, p, x0, x1, y0, y1, seed, pan=70.0, amt=0.07):
    """plis du papier : le mur est une feuille pliée en panneaux (un sur deux un peu plus sombre), pli au crayon"""
    r = rng(seed + 77)
    n = max(1, int(round((x1 - x0) / pan)))
    w = (x1 - x0) / n
    for i in range(n):
        a, b = x0 + i * w, x0 + (i + 1) * w
        if i % 2 == 1:
            c.rect(a, y0, b, y1, np.full(3, 255.0 * (1 - amt * (0.8 + 0.4 * r.random())), F32), mode='mul', grain=0)
        if i:
            c.pencil([(a, y0), (a, y1)], C(p['pencil']), 1.0, 0.22, seed=seed + i, wob=0.4, over=0, step=20)


def paint_school(p, seed):
    """ailes du bâtiment, gymnase, cantine (une carte à d = 1180)"""
    c = Card(-2600, 2600, -10, 330, 1.0, lw=2.0, la=1.25)
    pc = C(p['pencil'])
    blocks = [  # x0, x1, h, toit, hauteur toit, étages, fenêtre
        (-2550, -1640, 165, 'croupe', 40, 1, 20),
        (-1560, -330, 215, 'croupe', 62, 2, 18),
        (330, 1360, 215, 'croupe', 62, 2, 18),
        (1450, 2380, 175, 'arche', 70, 1, 26),
    ]
    for bi, (x0, x1, h, roof, rh, fl, wwin) in enumerate(blocks):
        sd = seed + bi * 101
        _roof(c, p, x0, x1, h, h + rh, roof, seed=sd, inset=rh * 1.1)
        _wall(c, p, x0, x1, 0, h, sd)
        # bandeau d'étage (papier plus foncé) et soubassement en carton
        c.rect(x0, 0, x1, 16, lit(p, p['card'], 'face'), mode='atop', grain=0.08)
        c.pencil([(x0, 16), (x1, 16)], pc, 1.2, 0.55, seed=sd + 2, wob=0.3)
        fh = (h - 30) / fl
        for f in range(fl):
            yb = 26 + f * fh
            _windows_row(c, p, x0 + 18, x1 - 18, yb, yb + fh * 0.62, wwin, wwin * 0.85, sd + 10 + f, p['lit_frac'] * (0.8 if f else 1.0), arch=(roof == 'arche'))
            if f: c.pencil([(x0, yb - 6), (x1, yb - 6)], pc, 1.0, 0.45, seed=sd + 30 + f, wob=0.3)
        # porte d'entrée
        if bi in (1, 2):
            dx = (x0 + x1) / 2 + (90 if bi == 1 else -90)
            c.rect(dx - 15, 0, dx + 15, 44, lit(p, p['card2'], 'face'), grain=0.08)
            c.rect(dx - 19, 44, dx + 19, 50, lit(p, p['fascia'], 'face'), grain=0.06)
            c.pencil_rect(dx - 15, 0, dx + 15, 44, pc, 1.2, 0.65, seed=sd + 5)
            c.pencil([(dx, 0), (dx, 44)], pc, 1.0, 0.5, seed=sd + 6, wob=0.2, over=0)
        c.pencil_rect(x0, 0, x1, h, pc, 1.6, 0.75, seed=sd + 7)
        _dogear(c, p, x1, h, 14, side=1)
        if bi == 0:   # cheminée / bouche d'aération en carton
            c.rect(x0 + 120, h + 20, x0 + 142, h + 58, lit(p, p['card'], 'face'), grain=0.08)
            c.pencil_rect(x0 + 120, h + 20, x0 + 142, h + 58, pc, 1.2, 0.6, seed=sd + 8)
    c.vgrad(0, 70, 0.80, 1.0)
    c.rim(p['rim'], p['rim_k'], w=3.0, side=(0.0, 1.0))
    c.haze(p['haze'], haze_amt(p, 1180))
    return c


def paint_centre(p, seed):
    """corps central derrière la tour (d = 1420)"""
    c = Card(-420, 420, -10, 380, 1.0, lw=2.0, la=1.25)
    pc = C(p['pencil'])
    _roof(c, p, -390, 390, 270, 350, 'croupe', seed=seed, inset=95)
    _wall(c, p, -390, 390, 0, 270, seed)
    c.rect(-390, 0, 390, 18, lit(p, p['card'], 'face'), mode='atop', grain=0.08)
    for f in range(3):
        yb = 30 + f * 78
        _windows_row(c, p, -370, 370, yb, yb + 48, 20, 17, seed + 10 + f, p['lit_frac'], arch=(f == 2))
    c.pencil_rect(-390, 0, 390, 270, pc, 1.6, 0.75, seed=seed + 3)
    _dogear(c, p, -390, 270, 16, side=-1)
    c.vgrad(0, 70, 0.80, 1.0)
    c.rim(p['rim'], p['rim_k'], w=3.0, side=(0.0, 1.0))
    c.haze(p['haze'], haze_amt(p, 1420))
    return c


def paint_tower(p, seed):
    """la tour de l'horloge : fût en blocs de carton, cadran de papier, beffroi, toit en origami, girouette avion en papier"""
    T = TOUR
    x0, x1, h, top = T['x0'], T['x1'], T['h'], T['toit']
    c = Card(x0 - 40, x1 + 40, -10, top + 70, 1.5, lw=1.9, la=1.25)
    pc = C(p['pencil'])
    wall = lit(p, p['paper'], 'face')
    mk = c.rect(x0, 0, x1, h, wall, grain=0.05)
    c.shadow(mk, pc, 0.25, dx=-2, dy=-1, blur=3, mode='under')
    # blocs de carton (appareil de pierre) au crayon
    r = rng(seed)
    yb, row = 0.0, 0
    while yb < h - 150:
        hh = 22.0
        off = 0 if row % 2 == 0 else 20
        x = x0 - off
        while x < x1:
            xa, xb = max(x0, x), min(x1, x + 40)
            tone = 0.94 + 0.09 * r.random()
            c.rect(xa + 0.8, yb + 0.8, xb - 0.8, yb + hh - 0.8, wall * tone, mode='atop', grain=0.06)
            x += 40
        c.pencil([(x0, yb + hh), (x1, yb + hh)], pc, 1.0, 0.35, seed=seed + row, wob=0.3, over=0)
        x = x0 - off + 40
        while x < x1:
            c.pencil([(x, yb), (x, yb + hh)], pc, 1.0, 0.32, seed=seed + row * 31 + int(x), wob=0.2, over=0)
            x += 40
        yb += hh; row += 1
    # corniches
    for y in (120.0, h - 150, h - 8):
        c.rect(x0 - 9, y, x1 + 9, y + 12, lit(p, p['paper'], 'face_top') * 0.98, grain=0.05)
        c.pencil_rect(x0 - 9, y, x1 + 9, y + 12, pc, 1.2, 0.6, seed=seed + int(y))
    # porte en arc (en bas) et fenêtres étroites
    _windows_row(c, p, -20, 20, 150, 230, 22, 10, seed + 50, 1.0, arch=True)
    _windows_row(c, p, -20, 20, 260, 330, 22, 10, seed + 51, 0.0, arch=True)
    # beffroi : arcades sombres + cloche
    by0, by1 = h - 138, h - 22
    for i, (a, b) in enumerate(((x0 + 16, -12), (12, x1 - 16))):
        pts = [(a, by0), (b, by0), (b, by1 - (b - a) / 2)] + [((a + b) / 2 + math.cos(t) * (b - a) / 2, by1 - (b - a) / 2 + math.sin(t) * (b - a) / 2) for t in np.linspace(0, math.pi, 12)] + [(a, by1 - (b - a) / 2)]
        c.poly(pts, C(p['win_dark']) * 0.8, grain=0.03)
        c.pencil(pts, pc, 1.3, 0.7, closed=True, seed=seed + 60 + i)
    c.ellipse(0, by1 - 62, 20, 22, lit(p, '#d8a848', 'face'), grain=0.05)
    c.pencil([(-20, by1 - 70), (20, by1 - 70)], pc, 1.2, 0.5, seed=seed + 66)
    # cadran de papier
    hy, hr = T['hor_y'], T['hor_r']
    c.rect(x0 + 6, hy - hr - 10, x1 - 6, hy + hr + 10, lit(p, p['paper'], 'face') * 0.95, mode='atop', grain=0.05)
    sh = c.ellipse(0, hy, hr + 7, hr + 7, lit(p, p['fascia'], 'face'), grain=0.05)
    c.shadow(sh, pc, 0.35, dx=-2, dy=-2, blur=2.5, mode='atop')
    dial = C('#fbf4e2') * (0.75 + 0.25 * C(p['face_top']) / 255.0)
    c.ellipse(0, hy, hr, hr, dial, grain=0.04)
    gl = c.ellipse(0, hy, hr, hr, C(p['win_lit']), a=0.0)
    for i in range(60):
        a = i / 60 * 2 * math.pi
        l0 = hr * (0.80 if i % 5 == 0 else 0.88)
        c.pencil([(math.sin(a) * l0, hy + math.cos(a) * l0), (math.sin(a) * hr * 0.94, hy + math.cos(a) * hr * 0.94)], pc, 1.6 if i % 5 == 0 else 0.9, 0.8 if i % 5 == 0 else 0.45, seed=seed + 100 + i, wob=0.1, over=0)
    for (ang, ln, wd) in ((math.radians(6 * 37), 0.72, 2.6), (math.radians(30 * 6.6), 0.50, 3.4)):     # 6 h 37
        c.pencil([(0, hy), (math.sin(ang) * hr * ln, hy + math.cos(ang) * hr * ln)], C('#1c1424'), wd, 0.9, seed=seed + 200, wob=0.1, over=0)
    c.ellipse(0, hy, 3.5, 3.5, C('#1c1424'))
    c.pencil([(math.cos(t) * hr, hy + math.sin(t) * hr) for t in np.linspace(0, 6.3, 40)], pc, 1.4, 0.7, seed=seed + 300, wob=0.3, over=0)
    # toit en origami (deux facettes + pli central), épi + girouette avion en papier
    base_l, base_r, apex = (x0 - 14, h), (x1 + 14, h), (0.0, top)
    f1 = [base_l, (0.0, h), apex]; f2 = [(0.0, h), base_r, apex]
    m1 = c.poly(f1, lit(p, p['roof'], 'face_top', 0.6) * 1.12, grain=0.06)
    c.poly(f2, lit(p, p['roof2'], 'face', 0.6), grain=0.06)
    c.shadow(m1, pc, 0.3, dx=0, dy=-4, blur=3, mode='under')
    for t in (0.33, 0.66):
        c.pencil([(base_l[0] * (1 - t), h + (top - h) * t), (base_r[0] * (1 - t), h + (top - h) * t)], pc, 0.9, 0.3, seed=seed + 400 + int(t * 10), wob=0.3)
    c.pencil([base_l, apex, base_r], pc, 1.6, 0.8, seed=seed + 410)
    c.pencil([(0.0, h), apex], pc, 1.2, 0.6, seed=seed + 411)
    c.pencil([(0, top), (0, top + 34)], pc, 2.0, 0.85, seed=seed + 412, wob=0.1, over=0)
    plane = [(-24, top + 40), (26, top + 46), (-8, top + 52)]
    c.poly(plane, C('#fbf6ea') * (0.6 + 0.4 * C(p['face_top']) / 255.0), grain=0.03)
    c.poly([(-24, top + 40), (26, top + 46), (-4, top + 37)], C('#fbf6ea') * (0.5 + 0.35 * C(p['face']) / 255.0), grain=0.03)
    c.pencil(plane + [(-4, top + 37), (-24, top + 40)], pc, 1.1, 0.7, seed=seed + 413, wob=0.2)
    c.vgrad(0, 90, 0.82, 1.0)
    c.rim(p['rim'], p['rim_k'] * 1.15, w=4.0, side=(0.0, 1.0))
    c.rim(p['rim'], p['rim_k'] * 0.5, w=3.0, side=(-1.0, 0.0))
    c.rim(p['rim'], p['rim_k'] * 0.5, w=3.0, side=(1.0, 0.0))
    # le cadran luit (lumière derrière le papier)
    m, gx0, gy0 = gl
    glow = cv2.GaussianBlur(np.pad(np.ones_like(m) * (m > 0.5), 20), (0, 0), 9.0)
    c.comp((glow, gx0 - 20, gy0 - 20), C(p['win_lit']), 0.28 * p['bokeh'], 'add')
    c.haze(p['haze'], haze_amt(p, TOUR['d']) * 0.85)
    return c


def _blob(c, circles):
    """forme organique = union de disques (monde) -> contour (polygone monde)"""
    xs = [x for (x, y, r) in circles]; ys = [y for (x, y, r) in circles]; rs = [r for (x, y, r) in circles]
    x0, x1 = min(xs) - max(rs) - 4, max(xs) + max(rs) + 4
    y0, y1 = min(ys) - max(rs) - 4, max(ys) + max(rs) + 4
    sc = 2.0
    w, h = int((x1 - x0) * sc) + 2, int((y1 - y0) * sc) + 2
    m = np.zeros((h, w), np.uint8)
    for (x, y, r) in circles:
        cv2.circle(m, (int((x - x0) * sc), int((y1 - y) * sc)), int(r * sc), 255, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    cs, _ = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs: return []
    cnt = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(F32)
    cnt = cv2.approxPolyDP(cnt.reshape(-1, 1, 2), 0.8, True).reshape(-1, 2)
    return [(x0 + px / sc, y1 - py / sc) for (px, py) in cnt]


def _tree(c, p, x, h, kind, seed, scale=1.0):
    """arbre découpé dans trois épaisseurs de papier, avec ombres douces entre les couches"""
    r = rng(seed)
    t0, t1, t2, t3 = [C(q) for q in p['tree']]
    pc = C(p['pencil'])
    tw = 5 + 3 * r.random()
    trunk = [(x - tw * 0.6, 0), (x + tw * 0.6, 0), (x + tw * 0.3, h * 0.5), (x - tw * 0.3, h * 0.5)]
    c.poly(trunk, lit(p, p['trunk'], 'face', 0.4), grain=0.08)
    c.pencil(trunk, pc, 1.1, 0.6, closed=True, seed=seed + 1)
    # petit pied en carton plié (livre animé)
    c.poly([(x - tw * 1.6, 0), (x + tw * 1.6, 0), (x + tw * 0.9, 4), (x - tw * 0.9, 4)], lit(p, p['card'], 'face') * 0.8, grain=0.06)
    layers = []
    if kind == 'rond':
        cy, R = h * 0.64, h * 0.34
        base = []
        n = 7 + int(r.integers(0, 3))
        for k in range(n):
            a = k / n * 2 * math.pi + r.random() * 0.4
            d = R * (0.45 + 0.15 * r.random())
            base.append((x + math.cos(a) * d * 1.1, cy + math.sin(a) * d * 0.9, R * (0.48 + 0.18 * r.random())))
        base.append((x, cy, R * 0.7))
        for li, (col, sc_, ox, oy) in enumerate(((t0, 1.0, 0.0, 0.0), (t1, 0.80, -0.06, 0.07), (t2, 0.55, -0.12, 0.17), (t3, 0.28, -0.16, 0.28))):
            cir = [(x + (bx - x) * sc_ + ox * R, cy + (by - cy) * sc_ + oy * R, br * sc_ * (1.0 if li < 2 else 0.9)) for (bx, by, br) in base]
            if li >= 2: cir = [cc for j, cc in enumerate(cir) if (cc[1] >= cy - R * 0.1 or j == len(cir) - 1)]
            layers.append((_blob(c, cir), col))
    elif kind == 'cypres':
        for li, (col, sc_, ox) in enumerate(((t0, 1.0, 0.0), (t1, 0.78, -0.02), (t2, 0.5, -0.035))):
            cir = []
            for k in range(9):
                yy = h * (0.22 + k * 0.085)
                rr = h * 0.17 * sc_ * (1.0 - 0.75 * (k / 8) ** 1.6) * (0.9 + 0.2 * r.random())
                cir.append((x + ox * h + (r.random() - 0.5) * h * 0.03, yy + h * 0.06 * (1 - sc_), rr))
            layers.append((_blob(c, cir), col))
    else:   # sapin en triangles de papier
        for li, (col, sc_) in enumerate(((t0, 1.0), (t1, 0.80), (t2, 0.55))):
            pts = []
            for tier in range(4):
                yb = h * (0.24 + tier * 0.17); wd = h * 0.30 * (1 - tier * 0.2) * sc_
                pts.append([(x - wd - li * 1.5, yb + li * 2), (x + wd - li * 3, yb + li * 2), (x - li * 2, yb + h * 0.32 * sc_ + li)])
            layers.append((pts, col))
    for li, (pts, col) in enumerate(layers):
        polys = pts if (pts and isinstance(pts[0], list)) else [pts]
        for pp in polys:
            if len(pp) < 3: continue
            mk = c.poly(pp, col, grain=0.08)
            if li > 0: c.shadow(mk, pc, 0.32, dx=1.5, dy=-2.0, blur=2.5, mode='atop')
            if li <= 2: c.pencil(pp, pc, 1.2, 0.65 if li == 0 else 0.40, closed=True, seed=seed + 10 + li, wob=0.4)
    # quelques coups de crayon (feuillage)
    if kind == 'rond':
        for i in range(6):
            a = r.random() * 6.28; d = h * 0.2 * r.random()
            px_, py_ = x + math.cos(a) * d, h * 0.64 + math.sin(a) * d
            c.pencil([(px_, py_), (px_ + 4, py_ + 2.5), (px_ + 8, py_)], pc, 1.0, 0.35, seed=seed + 40 + i, wob=0.2, over=0)


def paint_trees(p, seed, trees, d, ytop=320):
    c = Card(-2700, 2700, -5, ytop, 1.0, lw=2.0, la=1.3)
    for i, (x, kind, h) in enumerate(trees):
        _tree(c, p, float(x), float(h), kind, seed + i * 17)
    c.vgrad(0, 60, 0.85, 1.0)
    c.rim(p['rim'], p['rim_k'] * 0.85, w=2.5, side=(0.0, 1.0))
    c.haze(p['haze'], haze_amt(p, d))
    return c


def paint_fence(p, seed):
    """barrière de bandes de papier, bancs, poubelles, poteaux des projecteurs (d = 330)"""
    c = Card(-2700, 2700, -5, 200, 2.0, lw=1.5, la=1.2)
    pc = C(p['pencil'])
    pap = lit(p, p['paper'], 'face')
    r = rng(seed)
    segs = [(-180, 380), (470, 1020), (1110, 1980), (2090, 2650), (-2650, -1190)]
    for (a, b) in segs:
        rail = c.rect(a, 7, b, 10.5, pap * 0.9, grain=0.05)
        c.rect(a, 16, b, 19, pap * 0.9, grain=0.05)
        x = a + 2
        while x < b - 3:
            ww = 4.2
            hh = 22 + 1.5 * math.sin(x * 0.7)
            pts = [(x, 0), (x + ww, 0), (x + ww, hh), (x + ww / 2, hh + 3.2), (x, hh)]
            mk = c.poly(pts, pap * (0.95 + 0.08 * r.random()), grain=0.05)
            c.shadow(mk, pc, 0.25, dx=1.2, dy=-0.8, blur=1.0, mode='atop')
            c.pencil(pts, pc, 1.1, 0.5, closed=True, seed=seed + int(x * 3), wob=0.25, over=0.8)
            x += 7.5
    # bancs en carton
    for bx in (-30.0, 640.0, 1500.0):
        c.rect(bx - 30, 9, bx + 30, 13, lit(p, p['card'], 'face_top'), grain=0.08)
        c.rect(bx - 30, 13, bx + 30, 21, lit(p, p['card'], 'face'), grain=0.08)
        for lx in (bx - 26, bx + 22):
            c.rect(lx, 0, lx + 4, 9, lit(p, p['card2'], 'face'), grain=0.08)
        c.pencil_rect(bx - 30, 9, bx + 30, 21, pc, 1.1, 0.6, seed=seed + int(bx))
    # poteaux des projecteurs
    for (px, _) in POTEAUX:
        c.rect(px - 2.2, 0, px + 2.2, 180, lit(p, '#8a8aa0', 'face'), grain=0.04)
        c.pencil_rect(px - 2.2, 0, px + 2.2, 180, pc, 1.0, 0.55, seed=seed + int(px))
        head = c.rect(px - 13, 172, px + 13, 190, lit(p, '#6a6a80', 'face'), grain=0.04)
        for k in range(3):
            lx = px - 9 + k * 9
            on = p.get('lamp') is not None
            c.ellipse(lx, 181, 3.4, 3.4, C(p['lamp']) if on else lit(p, '#d8dce8', 'face'), grain=0)
            if on:
                c.ellipse(lx, 181, 12, 12, C(p['lamp']), a=0.5, mode='add', grain=0)
        c.pencil_rect(px - 13, 172, px + 13, 190, pc, 1.1, 0.6, seed=seed + int(px) + 1)
    c.rim(p['rim'], p['rim_k'] * 0.6, w=1.2, side=(0.0, 1.0))
    c.haze(p['haze'], haze_amt(p, 330))
    return c


# ---- préau
def paint_pillar(p, seed, bend=0.0, fold_y=55.0):
    """pilier en carton ondulé (17 x 120 px monde, texture x6). bend = déplacement du pli (px monde, + vers la droite) :
    le pilier flambe en « < » comme un tube de carton écrasé, plis froissés au point de rupture."""
    k = 6.0
    hw = PREAU['pw']
    top = PREAU['y']
    c = Card(-40, 40, -2, top + 4, k, lw=2.6, la=1.2)
    pc = C(p['pencil'])
    card = lit(p, p['card'], 'face') * 1.08

    def flutes(mk, shade=1.0, ang=0.0):
        m, x0, y0 = mk
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(F32)
        wx = (xx + x0) / k + c.x0; wy = c.y1 - (yy + y0) / k
        u = wx - math.tan(ang) * wy
        fl = 0.92 + 0.08 * np.cos(u * 2 * math.pi / 2.6)
        side = np.where(u > 2.0 + math.tan(ang) * 0, 0.80, 1.0).astype(F32)
        c.comp(mk, card[None, None, :] * (fl * side * shade)[..., None], 1.0, 'atop')

    if abs(bend) < 0.5:
        s0 = [(-hw, 0), (hw, 0), (hw, top), (-hw, top)]
        mk = c.poly(s0, card, grain=0.08)
        flutes(mk)
        c.pencil(s0, pc, 2.2, 0.75, closed=True, seed=seed, wob=0.6)
        for ty in (12.0, 96.0):    # bandes de scotch
            c.rect(-hw - 0.4, ty, hw + 0.4, ty + 5, lit(p, '#e8dca8', 'face'), a=0.85, mode='atop', grain=0.06)
            c.pencil([(-hw, ty), (hw, ty)], pc, 1.0, 0.35, seed=seed + int(ty), wob=0.2, over=0)
            c.pencil([(-hw, ty + 5), (hw, ty + 5)], pc, 1.0, 0.35, seed=seed + int(ty) + 1, wob=0.2, over=0)
        r = rng(seed)
        if r.random() < 0.5:       # une affiche
            yy = 40 + r.random() * 30
            c.rect(-6, yy, 6, yy + 16, lit(p, '#f6f0e0', 'face'), grain=0.04)
            c.rect(-3, yy + 14, 3, yy + 18, C('#e8e0b0'), a=0.6, grain=0)
            for j in range(3): c.pencil([(-4, yy + 4 + j * 3.5), (4, yy + 4 + j * 3.5)], C(p['ruled']), 0.8, 0.5, seed=seed + 40 + j, wob=0.1, over=0)
    else:
        kx, ky = float(bend), float(fold_y)
        nw = hw * 0.62
        a_bot = math.atan2(kx, ky); a_top = math.atan2(-kx, top - ky)
        bot = [(-hw, 0), (hw, 0), (kx + nw, ky - 3), (kx - nw, ky - 3)]
        topq = [(kx - nw, ky + 3), (kx + nw, ky + 3), (hw, top), (-hw, top)]
        mb = c.poly(bot, card, grain=0.08); flutes(mb, 1.0, a_bot)
        mt = c.poly(topq, card, grain=0.08); flutes(mt, 0.94, a_top)
        # zone écrasée : accordéon de carton froissé, plus sombre
        r = rng(seed + 5)
        crush = []
        n = 7
        for i in range(n + 1):
            t = i / n
            crush.append((kx - nw - 2.5 - r.random() * 2.5 + (r.random() - 0.5) * 2, ky - 5 + t * 10))
        for i in range(n + 1):
            t = 1 - i / n
            crush.append((kx + nw + 2.5 + r.random() * 2.5 + (r.random() - 0.5) * 2, ky - 5 + t * 10))
        mc = c.poly(crush, card * 0.78, grain=0.1)
        c.shadow(mc, pc, 0.35, dx=0, dy=-1.5, blur=1.5, mode='atop')
        for i in range(5):
            yy = ky - 4 + i * 2
            c.pencil([(kx - nw - 2, yy), (kx - 1, yy + (1.5 if i % 2 else -1.5)), (kx + nw + 2, yy + (r.random() - 0.5) * 2)], pc, 1.1, 0.6, seed=seed + 20 + i, wob=0.3, over=0.5)
        # languettes déchirées qui sortent du pli
        for i in range(3):
            sx_ = math.copysign(1, kx) * (nw + 3 + r.random() * 3)
            yy = ky - 3 + r.random() * 6
            tri = [(kx + sx_, yy - 1.5), (kx + sx_, yy + 1.5), (kx + sx_ + math.copysign(1, kx) * (3 + 3 * r.random()), yy + (r.random() - 0.5) * 4)]
            c.poly(tri, card * 0.9, grain=0.05); c.pencil(tri, pc, 1.0, 0.6, closed=True, seed=seed + 40 + i, wob=0.2)
        c.pencil(bot, pc, 2.2, 0.75, closed=True, seed=seed, wob=0.6)
        c.pencil(topq, pc, 2.2, 0.75, closed=True, seed=seed + 1, wob=0.6)
        c.pencil(crush, pc, 1.6, 0.7, closed=True, seed=seed + 2, wob=0.3)
    c.rim(p['rim'], p['rim_k'] * 0.45, w=1.0, side=(-1.0, 0.3))
    return c


def paint_fascia(p, seed):
    """bandeau avant du toit du préau : papier plié en accordéon (rouge brique)"""
    x0, x1 = PREAU['x0'] - 6, PREAU['x1'] + 6
    c = Card(x0, x1, PREAU['y'] - 2, PREAU['fy'] + 8, 3.0, lw=1.8, la=1.2)
    pc = C(p['pencil'])
    base = lit(p, p['fascia'], 'face')
    mk = c.rect(x0, PREAU['y'], x1, PREAU['fy'], base, grain=0.07)
    m, mx0, my0 = mk
    xs = (np.arange(m.shape[1], dtype=F32) + mx0) / c.k + c.x0
    ph = np.mod(xs / 9.0, 1.0)
    tri = np.where(ph < 0.5, 0.86 + ph * 0.5, 1.11 - (ph - 0.5) * 0.5)
    c.comp(mk, (base[None, None, :] * tri[None, :, None]).repeat(m.shape[0], 0), 1.0, 'atop')
    for xx in np.arange(math.ceil(x0 / 9.0) * 9.0, x1, 9.0):
        c.pencil([(xx, PREAU['y'] + 1), (xx, PREAU['fy'] - 1)], pc, 0.9, 0.35, seed=seed + int(xx), wob=0.15, over=0)
    # gouttière (tube de papier) en haut
    c.rect(x0, PREAU['fy'] - 3, x1, PREAU['fy'] + 3, lit(p, '#a8a8c0', 'face_top'), grain=0.04)
    c.pencil_rect(x0, PREAU['y'], x1, PREAU['fy'] + 3, pc, 1.8, 0.8, seed=seed + 1)
    c.rim(p['rim'], p['rim_k'] * 0.9, w=1.5, side=(0.0, 1.0))
    return c


def paint_preau_under(p, seed):
    """sous-face du toit (plan horizontal y = 120) : carton ondulé sombre, poutres claires ; lignes du texte = profondeur"""
    x0, x1, d0, d1 = PREAU['x0'], PREAU['x1'], PREAU['d0'], PREAU['d1']
    k = 1.5
    c = Card(x0, x1, d0, d1, k)        # ici l'axe vertical de la texture est la profondeur (ligne 0 = d1, au fond)
    pc = C(p['pencil'])
    base = lit(p, p['card2'], 'face', 0.9) * 0.62
    c.rect(x0, d0, x1, d1, base, grain=0.08)
    xs = (np.arange(c.w, dtype=F32) + 0.5) / k + x0
    fl = (0.90 + 0.10 * np.cos(xs * 2 * math.pi / 5.0))
    c.P *= fl[None, :, None]
    for bx in PREAU['piliers']:
        c.rect(bx - 6, d0, bx + 6, d1, lit(p, p['card'], 'face') * 0.75, grain=0.06)
        c.pencil_rect(bx - 6, d0, bx + 6, d1, pc, 1.2, 0.5, seed=seed + int(bx))
    if p.get('lamp'):
        for bx in PREAU['piliers'][:-1]:
            c.ellipse(bx - 72, 120, 7, 7, C(p['lamp']), grain=0)
            c.ellipse(bx - 72, 120, 26, 30, C(p['lamp']), a=0.35, mode='add', grain=0)
    # ombre vers l'avant (le fond est plus sombre)
    ds = d0 + (c.h - (np.arange(c.h, dtype=F32) + 0.5)) / k
    c.P *= (0.75 + 0.35 * np.clip(1 - (ds - d0) / (d1 - d0), 0, 1))[:, None, None]
    return c


def paint_preau_top(p, seed):
    """dessus du toit du préau (vu seulement en plongée) : tôle de papier ondulée"""
    x0, x1, d0, d1 = PREAU['x0'] - 6, PREAU['x1'] + 6, PREAU['d0'] - 2, PREAU['d1'] + 6
    k = 1.2
    c = Card(x0, x1, d0, d1, k)
    pc = C(p['pencil'])
    base = lit(p, p['fascia'], 'face_top', 0.7)
    c.rect(x0, d0, x1, d1, base, grain=0.07)
    xs = (np.arange(c.w, dtype=F32) + 0.5) / k + x0
    fl = 0.86 + 0.16 * (np.abs(np.mod(xs / 9.0, 1.0) - 0.5) * 2)
    c.P *= fl[None, :, None]
    c.pencil_rect(x0, d0, x1, d1, pc, 1.8, 0.8, seed=seed)
    for xx in np.arange(x0 + 9, x1, 9.0):
        c.pencil([(xx, d0), (xx, d1)], pc, 0.9, 0.22, seed=seed + int(xx), wob=0.3, over=0, step=20)
    return c


def paint_preau_back(p, seed):
    """mur du fond du préau : tableaux de liège, dessins punaisés, patères, frise de papier (d = 250)"""
    x0, x1 = PREAU['x0'], PREAU['x1']
    c = Card(x0, x1, -2, PREAU['y'] + 2, 2.0, lw=1.6, la=1.2)
    pc = C(p['pencil'])
    r = rng(seed)
    wall = lit(p, '#e6dccb', 'face') * 0.78
    c.rect(x0, 0, x1, PREAU['y'], wall, grain=0.05)
    _ruled(c, p, x0, x1, 0, PREAU['y'], gap=10.0, margin=False, a=0.14)
    cols = ['#e86a5a', '#f0c050', '#6ab0e0', '#7cc070', '#c47ad0', '#f09a50']
    x = x0 + 30
    while x < x1 - 80:
        bw = 70 + 40 * r.random()
        cork = c.rect(x, 42, x + bw, 86, lit(p, '#b88a5a', 'face') * 0.8, grain=0.1)
        c.shadow(cork, pc, 0.3, dx=1.5, dy=-1.5, blur=1.5, mode='atop')
        n = int(bw // 18)
        for j in range(n):
            px = x + 6 + j * (bw - 12) / max(1, n) + r.random() * 3
            py = 48 + r.random() * 18
            ang = (r.random() - 0.5) * 12
            colr = lit(p, cols[int(r.random() * len(cols))], 'face')
            pts = [(px, py), (px + 13, py + ang * 0.1), (px + 13, py + 17), (px, py + 17 - ang * 0.1)]
            c.poly(pts, colr * 0.9 + 20, grain=0.05)
            c.pencil(pts, pc, 0.9, 0.4, closed=True, seed=seed + int(px), wob=0.2)
            c.ellipse(px + 6.5, py + 15, 1.4, 1.4, C('#d83030'))
        c.pencil_rect(x, 42, x + bw, 86, pc, 1.2, 0.6, seed=seed + int(x))
        x += bw + 45 + 30 * r.random()
    # patères + cartables
    for j, hx in enumerate(np.arange(x0 + 50, x1 - 20, 34.0)):
        c.rect(hx - 1.2, 28, hx + 1.2, 33, lit(p, '#8a8a9a', 'face'))
        if r.random() < 0.35:
            bc = lit(p, cols[j % len(cols)], 'face')
            bag = c.poly([(hx - 7, 12), (hx + 7, 12), (hx + 6, 28), (hx - 6, 28)], bc * 0.9, grain=0.06)
            c.pencil([(hx - 7, 12), (hx + 7, 12), (hx + 6, 28), (hx - 6, 28)], pc, 1.0, 0.5, closed=True, seed=seed + j)
    # frise de fanions en papier
    xs = np.arange(x0 + 10, x1 - 10, 16.0)
    for j, fx in enumerate(xs):
        yy = 108 - 4 * math.sin((fx - x0) / 120)
        c.poly([(fx, yy), (fx + 14, yy), (fx + 7, yy - 11)], lit(p, cols[j % len(cols)], 'face') * 0.95, grain=0.04)
    c.pencil([(x, 108 - 4 * math.sin((x - x0) / 120)) for x in np.arange(x0, x1, 20.0)], pc, 1.0, 0.5, seed=seed + 77, wob=0.3)
    c.vgrad(0, 50, 0.7, 1.0)
    return c


def paint_step_front(p, seed, h):
    c = Card(GRAD_X[0] - 2, GRAD_X[1] + 2, -1, h + 1, 2.0, lw=1.6, la=1.2)
    pc = C(p['pencil'])
    mk = c.rect(GRAD_X[0], 0, GRAD_X[1], h, lit(p, p['card'], 'face') * 0.82, grain=0.08)
    m, x0, y0 = mk
    xs = (np.arange(m.shape[1], dtype=F32) + x0) / c.k + c.x0
    c.comp(mk, (lit(p, p['card'], 'face')[None, None, :] * 0.82 * (0.93 + 0.07 * np.cos(xs * 2 * math.pi / 3.0))[None, :, None]).repeat(m.shape[0], 0), 1.0, 'atop')
    c.pencil_rect(GRAD_X[0], 0, GRAD_X[1], h, pc, 1.4, 0.7, seed=seed)
    return c


def paint_step_top(p, seed):
    c = Card(GRAD_X[0] - 2, GRAD_X[1] + 2, 0, 25, 2.0)
    pc = C(p['pencil'])
    c.rect(GRAD_X[0], 0, GRAD_X[1], 25, lit(p, p['card'], 'face_top'), grain=0.08)
    c.pencil([(GRAD_X[0], 24), (GRAD_X[1], 24)], pc, 1.2, 0.5, seed=seed, wob=0.2)
    r = rng(seed)
    for i in range(3):   # gobelets / cahiers oubliés sur les gradins
        x = GRAD_X[0] + 60 + r.random() * (GRAD_X[1] - GRAD_X[0] - 120)
        c.rect(x, 8, x + 10, 15, lit(p, '#f4eedc', 'face_top'), grain=0.03)
        c.pencil_rect(x, 8, x + 10, 15, C(p['ruled']), 0.8, 0.5, seed=seed + i)
    return c


def paint_preau_side(p, seed):
    """tranche droite du bandeau et du toit (plan x = x1), pour la profondeur quand la caméra est à droite"""
    c = Card(PREAU['d0'] - 6, PREAU['d1'] + 6, PREAU['y'] - 2, PREAU['fy'] + 3, 2.0)   # axe horizontal = profondeur
    pc = C(p['pencil'])
    c.rect(c.x0, PREAU['y'], c.x1, PREAU['fy'], lit(p, p['fascia2'], 'face'), grain=0.07)
    c.pencil_rect(c.x0, PREAU['y'], c.x1, PREAU['fy'], pc, 1.4, 0.7, seed=seed)
    return c


def paint_sheet(p, seed, crumpled=False):
    """feuille de cahier posée au sol (plan horizontal) : 9 x 12 px monde, texture x8"""
    k = 8.0
    c = Card(-6, 6, -7.5, 7.5, k)
    pc = C(p['pencil'])
    pap = np.minimum(255.0, lit(p, '#fbf8f0', 'face_top') * 1.12)
    r = rng(seed)
    if crumpled:
        pts = [(math.cos(t) * (4 + r.random() * 1.2), math.sin(t) * (4 + r.random() * 1.2)) for t in np.linspace(0, 6.28, 13)[:-1]]
        c.poly(pts, pap * 0.92, grain=0.05)
        for i in range(5):
            a = r.random() * 6.28
            c.pencil([(0, 0), (math.cos(a) * 3.5, math.sin(a) * 3.5)], pc, 1.0, 0.35, seed=seed + i, wob=0.3, over=0)
        c.pencil(pts, pc, 1.2, 0.55, closed=True, seed=seed + 9, wob=0.3)
        return c
    pts = [(-4.5, -6), (4.5, -6), (4.5, 4), (2.5, 6), (-4.5, 6)]
    c.poly(pts, pap, grain=0.03)
    for i in range(9):
        y = -4.6 + i * 1.2
        c.pencil([(-4.5, y), (4.5 if y < 3.9 else 4.5 - (y - 3.9) * 1.0, y)], C(p['ruled']), 0.8, 0.5, seed=seed + i, wob=0.05, over=0, step=40)
    c.pencil([(-3.2, -6), (-3.2, 6)], C(p['margin']), 0.8, 0.55, seed=seed + 20, wob=0.05, over=0)
    c.poly([(4.5, 4), (2.5, 6), (2.5, 4)], pap * 0.85, grain=0)
    c.pencil(pts, pc, 1.0, 0.45, closed=True, seed=seed + 21, wob=0.15)
    if r.random() < 0.6:   # gribouillis au crayon
        c.pencil([(-2.5 + i * 0.7, -2 + math.sin(i * 1.7) * 1.2) for i in range(9)], pc, 0.9, 0.5, seed=seed + 22, wob=0.2, over=0)
    return c


# ------------------------------------------------------------------ sol de la cour (carte non périodique, y = profondeur)
LAY = dict(u0=-2700.0, u1=2700.0, v0=-650.0, v1=1700.0, k=0.8)


def paint_floor_layout(p, seed, vue='cour'):
    L = LAY
    c = Card(L['u0'], L['u1'], L['v0'], L['v1'], L['k'])     # ligne 0 = v1 (fond), comme une carte : y <-> v
    h, w = c.h, c.w
    vs = (c.y1 - (np.arange(h, dtype=F32) + 0.5) / c.k)[:, None]
    us = (c.x0 + (np.arange(w, dtype=F32) + 0.5) / c.k)[None, :]
    g = [C(x) for x in p['gravel']]
    t = 0.55 * nfbm(w, h, seed, octaves=5, base=10, persistence=0.55) + 0.45 * nfbm(w, h, seed + 1, octaves=3, base=40)
    t = 0.25 + 0.5 * smoothstep(0.05, 0.95, t)
    col = np.zeros((h, w, 3), F32)
    for ch in range(3): col[..., ch] = np.interp(t, [0.0, 0.35, 0.7, 1.0], [g[0][ch], g[1][ch], g[2][ch], g[3][ch]])
    col *= (1.0 - 0.22 * smoothstep(0.0, -550.0, vs))[..., None]       # premier plan plus sombre (cadre l'action)
    col *= (C(p['sol']) / 255.0)[None, None, :]
    c.P = col; c.A[:] = 1.0
    pc = C(p['pencil'])
    shc = C(p['shadow'])
    # ombres portées (contre-jour : elles viennent vers la caméra), douces
    sdx, sdy = p['shade_dir']
    sh = np.zeros((h, w), np.uint8)
    def sq(pts):
        cv2.fillPoly(sh, [np.round(np.array([c.T(a, b) for a, b in pts]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    if vue == 'cour':
        # tour : longue ombre (atténuée près du plan des persos)
        tx0, tx1, td = TOUR['x0'], TOUR['x1'], TOUR['d']
        L1 = 1600.0
        sq([(tx0, td), (tx1, td), (tx1 - sdx * L1 * 0.4 + 40, td - sdy * L1), (tx0 - sdx * L1 * 0.4 - 40, td - sdy * L1)])
        for (x, kind, hh) in ARBRES_FOND:
            cx_, cy_ = float(x) - sdx * hh * 0.6, 720.0 - sdy * hh * 0.7
            cv2.ellipse(sh, (int(c.T(cx_, cy_)[0] * 16), int(c.T(cx_, cy_)[1] * 16)), (int(hh * 0.38 * c.k * 16), int(hh * 0.5 * c.k * 16)), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)
        for (x, kind, hh) in ARBRES_MILIEU:
            cx_, cy_ = float(x) - sdx * hh * 0.6, 470.0 - sdy * hh * 0.7
            cv2.ellipse(sh, (int(c.T(cx_, cy_)[0] * 16), int(c.T(cx_, cy_)[1] * 16)), (int(hh * 0.4 * c.k * 16), int(hh * 0.5 * c.k * 16)), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)
        # bâtiments : bande d'ombre au fond
        sq([(-2700, 1100), (2700, 1100), (2700, 1700), (-2700, 1700)])
        # préau : dalle grise + ombre sous le toit
        a, b = PREAU['x0'], PREAU['x1']
        slab = np.zeros((h, w), np.uint8)
        cv2.fillPoly(slab, [np.round(np.array([c.T(a - 8, -8), c.T(b + 8, -8), c.T(b + 8, 262), c.T(a - 8, 262)]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        sm = slab.astype(F32) / 255.0
        c.P = c.P * (1 - sm[..., None]) + (lit(p, p['slab'], 'face_top') * (1.0 + 0.04 * grain_roi(0, 0, w, h))[..., None]) * sm[..., None]
        for xx in np.arange(a, b, 40.0):
            c.pencil([(xx, -8), (xx, 262)], pc, 1.0, 0.25, seed=int(xx), wob=0.2, over=0, step=25)
        for vv in np.arange(-8, 262, 40.0):
            c.pencil([(a - 8, vv), (b + 8, vv)], pc, 1.0, 0.22, seed=int(vv) + 5, wob=0.2, over=0, step=25)
        sq([(a - 4, 8), (b + 4, 8), (b + 4 - sdx * 60, 250), (a - 4, 250)])
        # terrain : lignes à la craie (perspective), rond central, zones
        chalk = C(p['chalk'])
        lines = [[(-260, 40), (1500, 40)], [(-260, 640), (1500, 640)], [(-260, 40), (-260, 640)], [(1500, 40), (1500, 640)], [(620, 40), (620, 640)]]
        for i, ln in enumerate(lines):
            c.pencil(ln, chalk, 5.5 * c.k, 0.85, seed=300 + i, wob=0.6, over=0, step=10)
        c.pencil([(620 + math.cos(tt) * 120, 340 + math.sin(tt) * 120) for tt in np.linspace(0, 6.3, 60)], chalk, 5.5 * c.k, 0.85, seed=310, wob=0.5, over=0)
        for (gx, sgn) in ((-260, 1), (1500, -1)):
            c.pencil([(gx + sgn * math.sin(tt) * 150, 340 + math.cos(tt) * 150) for tt in np.linspace(0, math.pi, 40)], chalk, 5.0 * c.k, 0.75, seed=320 + gx, wob=0.5, over=0)
        # marelle à la craie de couleur (premier plan, à droite)
        mx, mv = 760.0, -150.0
        cols = ['#ff9ab0', '#ffe080', '#9ad0ff']
        cells = [(0, 0), (0, 1), (-0.5, 2), (0.5, 2), (0, 3), (-0.5, 4), (0.5, 4), (0, 5)]
        for i, (ci, cj) in enumerate(cells):
            x0_, v0_ = mx + ci * 22 - 11, mv + cj * 22
            c.pencil([(x0_, v0_), (x0_ + 22, v0_), (x0_ + 22, v0_ + 22), (x0_, v0_ + 22)], C(cols[i % 3]), 4.0 * c.k, 0.85, closed=True, seed=400 + i, wob=0.4)
        c.pencil([(mx + math.cos(tt) * 16, mv + 6 * 22 + 8 + math.sin(tt) * 12) for tt in np.linspace(0, 6.3, 30)], C(cols[0]), 4.0 * c.k, 0.85, seed=430, wob=0.4, over=0)
        # grille d'égout
        c.rect(-90, 300, -60, 312, C('#4a4450') * C(p['sol']) / 255.0, grain=0.03)
        for k in range(6):
            c.pencil([(-88 + k * 5, 301), (-88 + k * 5, 311)], C('#1c1820'), 1.0, 0.7, seed=500 + k, wob=0, over=0)
    if vue == 'tour':
        # dallage de carton au pied de la tour + ombre de contact
        a, b = TB['x0'] - 60, TB['x1'] + 60
        slab = np.zeros((h, w), np.uint8)
        cv2.fillPoly(slab, [np.round(np.array([c.T(a, -46), c.T(b, -46), c.T(b, 16), c.T(a, 16)]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        sm = slab.astype(F32) / 255.0
        c.P = c.P * (1 - sm[..., None]) + (lit(p, p['slab'], 'face_top') * 1.05 * (1.0 + 0.05 * grain_roi(0, 0, w, h))[..., None]) * sm[..., None]
        for xx in np.arange(a, b + 1, 30.0):
            c.pencil([(xx, -46), (xx, 16)], pc, 1.2, 0.35, seed=int(xx) + 900, wob=0.3, over=0, step=20)
        for vv in (-46.0, -15.0, 16.0):
            c.pencil([(a, vv), (b, vv)], pc, 1.2, 0.35, seed=int(vv) + 950, wob=0.3, over=0, step=20)
        sq([(a, 6), (b, 6), (b, 40), (a, 40)])
        sq([(TB['x1'], 14), (TB['x1'] + 70, 14), (TB['x1'] + 30, -200), (TB['x1'] - 20, -200)])
    if vue == 'facade':
        sq([(FA['x0'], -4), (FA['x1'], -4), (FA['x1'], 30), (FA['x0'], 30)])
    shm = cv2.GaussianBlur(sh.astype(F32) / 255.0, (0, 0), 9.0)
    near = smoothstep(-100.0, 300.0, vs) * 0.65 + 0.35           # ombres plus légères au premier plan (lisibilité)
    if vue == 'cour':
        near = near * (1.0 - 0.6 * np.exp(-((vs - 30.0) / 160.0) ** 2) * np.exp(-((us - 0.0) / 420.0) ** 2))
    k_sh = p['shadow_k']
    c.P = c.P * (1 - (shm * near * k_sh)[..., None]) + (shc * C(p['sol']) / 255.0)[None, None, :] * (shm * near * k_sh)[..., None] * 0.6
    # flaques de lumière (projecteurs, nuit)
    if p.get('pools'):
        lamp = C(p['lamp'])
        pool = np.zeros((h, w), F32)
        for (px, pd) in POTEAUX:
            pool += np.exp(-(((us - px) / 520.0) ** 2 + ((vs - (pd - 260.0)) / 330.0) ** 2))
        pool += 0.9 * np.exp(-(((us - 200.0) / 700.0) ** 2 + ((vs - 80.0) / 260.0) ** 2))
        if vue == 'cour':
            for bx in PREAU['piliers'][:-1]:
                pool += 0.5 * np.exp(-(((us - (bx - 72)) / 70.0) ** 2 + ((vs - 120.0) / 80.0) ** 2))
        pool = 1.0 - np.exp(-1.2 * pool)          # saturation douce
        c.P = c.P * (1 + 0.68 * p['pools'] * pool[..., None] * (lamp / 255.0)[None, None, :])
    # brume vers le fond
    hz = smoothstep(300.0, 1700.0, vs) * 0.55
    c.P = c.P * (1 - hz[..., None]) + C(p['sol_far'])[None, None, :] * hz[..., None]
    out = c.pm8()
    out[..., 3] = 255
    return out


# ------------------------------------------------------------------ vue « tour » : le pied de la tour de l'horloge
TB = dict(x0=-135.0, x1=135.0, h=560.0, d=14.0, socle=7.0, sd=4.0)


def _blocks(c, p, x0, x1, y0, y1, seed, bw=40.0, bh=22.0, a_line=0.45, light=1.0):
    """appareil de blocs de carton (pierre de taille en papier) au crayon"""
    pc = C(p['pencil'])
    wall = np.minimum(255.0, lit(p, p['paper'], 'face') * light)
    r = rng(seed)
    yb, row = y0, 0
    while yb < y1:
        hh = min(bh, y1 - yb)
        off = 0 if row % 2 == 0 else bw / 2
        x = x0 - off
        while x < x1:
            xa, xb = max(x0, x), min(x1, x + bw)
            tone = 0.92 + 0.11 * r.random()
            c.rect(xa + 0.6, yb + 0.6, xb - 0.6, yb + hh - 0.6, wall * tone, mode='atop', grain=0.07)
            if r.random() < 0.18:     # bloc écorné (coin plié)
                c.poly([(xb - 0.6, yb + hh - 0.6), (xb - 6.6, yb + hh - 0.6), (xb - 0.6, yb + hh - 6.6)], wall * 1.06, mode='atop', grain=0.03)
                c.pencil([(xb - 6.6, yb + hh - 0.6), (xb - 0.6, yb + hh - 6.6)], pc, 1.0, a_line, seed=seed + row * 97 + int(x), wob=0.1, over=0)
            x += bw
        c.pencil([(x0, yb + hh), (x1, yb + hh)], pc, 1.1, a_line, seed=seed + row, wob=0.35, over=0, step=12)
        x = x0 - off + bw
        while x < x1:
            c.pencil([(x, yb), (x, yb + hh)], pc, 1.0, a_line * 0.9, seed=seed + row * 31 + int(x), wob=0.25, over=0)
            x += bw
        yb += hh; row += 1


def paint_tour_base(p, seed):
    T = TB
    c = Card(T['x0'] - 10, T['x1'] + 10, -4, T['h'], 3.0, lw=1.5, la=1.1)
    pc = C(p['pencil'])
    mk = c.rect(T['x0'], 0, T['x1'], T['h'], lit(p, p['paper'], 'face'), grain=0.06)
    _blocks(c, p, T['x0'], T['x1'], 0, T['h'], seed, light=1.16)
    # corniche
    c.rect(T['x0'] - 6, 150, T['x1'] + 6, 162, lit(p, p['paper'], 'face_top'), grain=0.05)
    c.pencil_rect(T['x0'] - 6, 150, T['x1'] + 6, 162, pc, 1.3, 0.7, seed=seed + 1)
    # porte en arc (carton, planches au crayon)
    dx0, dx1, dy1 = 58.0, 116.0, 92.0
    ra = (dx1 - dx0) / 2
    arch = [(dx0, 0), (dx1, 0), (dx1, dy1 - ra)] + [((dx0 + dx1) / 2 + math.cos(t) * ra, dy1 - ra + math.sin(t) * ra) for t in np.linspace(0, math.pi, 16)] + [(dx0, dy1 - ra)]
    c.poly([(dx0 - 6, 0), (dx1 + 6, 0), (dx1 + 6, dy1 - ra)] + [((dx0 + dx1) / 2 + math.cos(t) * (ra + 6), dy1 - ra + math.sin(t) * (ra + 6)) for t in np.linspace(0, math.pi, 16)] + [(dx0 - 6, dy1 - ra)], lit(p, p['card'], 'face') * 0.9, grain=0.07)
    dm = c.poly(arch, lit(p, p['card2'], 'face'), grain=0.08)
    c.shadow(dm, pc, 0.35, dx=2, dy=-2, blur=3, mode='atop')
    for xx in np.arange(dx0 + 9.6, dx1 - 1, 9.6):
        c.pencil([(xx, 2), (xx, dy1 - ra + math.sqrt(max(0.0, ra ** 2 - (xx - (dx0 + dx1) / 2) ** 2)) - 2)], pc, 1.0, 0.45, seed=seed + int(xx), wob=0.3, over=0)
    c.pencil(arch, pc, 1.6, 0.8, closed=True, seed=seed + 3)
    c.ellipse(dx1 - 12, 50, 3.0, 3.0, lit(p, '#d8b048', 'face'))
    # tableau d'affichage (notes de papier punaisées)
    r = rng(seed + 5)
    bx0, bx1, by0, by1 = -122.0, -44.0, 40.0, 100.0
    bm = c.rect(bx0, by0, bx1, by1, lit(p, '#b88a5a', 'face') * 0.85, grain=0.1)
    c.shadow(bm, pc, 0.3, dx=2, dy=-2, blur=2.5, mode='atop')
    cols = ['#f6eed8', '#ffe68a', '#a8d8ff', '#ffb0a0', '#c8f0b0']
    for j in range(6):
        nx, ny = bx0 + 5 + (j % 3) * 24 + r.random() * 3, by0 + 5 + (j // 3) * 27 + r.random() * 3
        pts = [(nx, ny), (nx + 18, ny + 1), (nx + 17, ny + 22), (nx - 1, ny + 21)]
        c.poly(pts, lit(p, cols[j % len(cols)], 'face'), grain=0.04)
        for l in range(3): c.pencil([(nx + 3, ny + 15 - l * 4), (nx + 14, ny + 15 - l * 4)], pc, 0.9, 0.35, seed=seed + 60 + j * 5 + l, wob=0.3, over=0)
        c.pencil(pts, pc, 1.0, 0.5, closed=True, seed=seed + 70 + j, wob=0.2)
        c.ellipse(nx + 9, ny + 19, 1.6, 1.6, C('#d83030'))
    c.pencil_rect(bx0, by0, bx1, by1, pc, 1.5, 0.75, seed=seed + 6)
    # blason de l'école au-dessus du centre : un crayon croisé avec une aiguille d'horloge, dans un écu de papier
    ex, ey = 0.0, 225.0
    shield = [(ex - 26, ey + 26), (ex + 26, ey + 26), (ex + 26, ey - 4), (ex, ey - 30), (ex - 26, ey - 4)]
    sm = c.poly(shield, lit(p, p['fascia'], 'face'), grain=0.06)
    c.shadow(sm, pc, 0.35, dx=2, dy=-2, blur=3, mode='atop')
    c.poly([(ex - 18, ey - 10), (ex + 16, ey + 18), (ex + 19, ey + 15), (ex - 15, ey - 13)], lit(p, '#f0c040', 'face'), grain=0.03)
    c.poly([(ex - 18, ey - 10), (ex - 15, ey - 13), (ex - 22, ey - 16)], lit(p, '#f0d8b0', 'face'), grain=0)
    c.pencil([(ex + 14, ey - 14), (ex - 12, ey + 16)], C('#1c1424'), 3.0, 0.85, seed=seed + 80, wob=0.1, over=0)
    c.pencil(shield, pc, 1.6, 0.8, closed=True, seed=seed + 81)
    # meurtrière / fenêtre étroite
    _windows_row(c, p, -10, 10, 300, 360, 16, 8, seed + 90, 0.0, arch=True)
    # gouttière (tube de papier)
    c.rect(-128, 0, -121, T['h'], lit(p, '#9a9ab0', 'face'), grain=0.04)
    for yy in (40, 160, 300, 440):
        c.rect(-130, yy, -119, yy + 4, lit(p, '#7a7a90', 'face'), grain=0.03)
    c.pencil_rect(-128, 0, -121, T['h'], pc, 1.2, 0.6, seed=seed + 95)
    c.vgrad(0, 60, 0.78, 1.0)
    c.pencil_rect(T['x0'], 0, T['x1'], T['h'], pc, 2.0, 0.85, seed=seed + 99)
    c.rim(p['rim'], p['rim_k'] * 0.3, w=2.0, side=(-1.0, 0.2))
    return c


def paint_tour_cote(p, seed):
    """faces latérales du pied de la tour (axe horizontal = profondeur 14..220)"""
    c = Card(10, 224, -4, TB['h'], 2.0, lw=1.4, la=1.1)
    c.rect(TB['d'], 0, 220, TB['h'], lit(p, p['paper'], 'face') * 0.78, grain=0.06)
    _blocks(c, p, TB['d'], 220, 0, TB['h'], seed + 3)
    c.P *= 0.82
    c.vgrad(0, 60, 0.75, 1.0)
    return c


def paint_socle(p, seed):
    c = Card(TB['x0'] - 18, TB['x1'] + 18, -1, TB['socle'] + 1, 4.0, lw=1.5, la=1.1)
    pc = C(p['pencil'])
    stone = lit(p, '#cfc4b8', 'face') * 0.92
    c.rect(TB['x0'] - 14, 0, TB['x1'] + 14, TB['socle'], stone, grain=0.05)
    for xx in np.arange(TB['x0'] - 14 + 45, TB['x1'] + 14, 45.0):
        c.pencil([(xx, 0), (xx, TB['socle'])], pc, 1.0, 0.45, seed=seed + int(xx), wob=0.2, over=0)
    c.pencil_rect(TB['x0'] - 14, 0, TB['x1'] + 14, TB['socle'], pc, 2.0, 0.8, seed=seed)
    c.rim(p['rim'], p['rim_k'] * 0.4, w=0.8, side=(0.0, 1.0))
    return c


def paint_socle_dessus(p, seed):
    c = Card(TB['x0'] - 18, TB['x1'] + 18, TB['sd'] - 1, TB['d'] + 1, 4.0, lw=1.5)
    c.rect(TB['x0'] - 14, TB['sd'], TB['x1'] + 14, TB['d'], lit(p, '#cfc4b8', 'face_top'), grain=0.05)
    c.pencil([(TB['x0'] - 14, TB['sd'] + 0.5), (TB['x1'] + 14, TB['sd'] + 0.5)], C(p['pencil']), 1.4, 0.6, seed=seed, wob=0.3)
    return c


def scene_tour():
    T = TB
    cards = [
        dict(t='ciel', k='front', x0=SKY_X0, x1=SKY_X1, y0=SKY_Y0, y1=SKY_Y1, d=SKY_D, sky=True),
        dict(t='ecole', k='front', x0=-2600, x1=2600, y0=-10, y1=330, d=900.0),
        dict(t='arbres_fond', k='front', x0=-2700, x1=2700, y0=-5, y1=320, d=520.0),
        dict(t='arbres_milieu', k='front', x0=-2700, x1=2700, y0=-5, y1=320, d=330.0),
        dict(t='tour_cote', k='side', x=T['x0'], d0=10, d1=224, y0=-4, y1=T['h'], face=-1, dsort=110.0),
        dict(t='tour_cote', k='side', x=T['x1'], d0=10, d1=224, y0=-4, y1=T['h'], face=1, dsort=110.0),
        dict(t='barriere', k='front', x0=-2700, x1=2700, y0=-5, y1=200, d=150.0),
        dict(t='tour_base', k='front', x0=T['x0'] - 10, x1=T['x1'] + 10, y0=-4, y1=T['h'], d=T['d']),
        dict(t='socle_dessus', k='top', x0=T['x0'] - 18, x1=T['x1'] + 18, d0=T['sd'] - 1, d1=T['d'] + 1, y=T['socle'], dsort=8.0),
        dict(t='socle', k='front', x0=T['x0'] - 18, x1=T['x1'] + 18, y0=-1, y1=T['socle'] + 1, d=T['sd']),
    ]
    for (x, v, ang) in ((-210.0, -40.0, 30.0), (230.0, -90.0, -20.0), (-120.0, -140.0, 70.0), (60.0, -30.0, 10.0)):
        cards.append(dict(t='feuille_sol' if x < 0 else 'boule_sol', k='sol', x=x, v=v, ang=ang, s=1.0))
    return cards


# ------------------------------------------------------------------ vue « façade » : fenêtre brisée de #général
FA = dict(x0=-430.0, x1=430.0, h=230.0, d=-4.0, wx0=-32.0, wx1=32.0, wy0=5.0, wy1=56.0, appui=10.0)


def paint_classe(p, seed):
    """intérieur de #général vu par la fenêtre : mur chaud, tableau, guirlandes, horloge (d = 110)"""
    c = Card(-320, 320, -4, 180, 2.5, lw=1.4, la=1.1)
    pc = C(p['pencil'])
    warm = C(p['interior'])
    wall = C('#c89868') * (0.45 + 0.45 * warm / 255.0)
    c.rect(-320, 0, 320, 180, wall, grain=0.05)
    _ruled(c, p, -320, 320, 0, 180, gap=9.0, margin=False, a=0.18)
    # tableau noir (papier vert foncé, dessins à la craie)
    bx = 175.0
    bm = c.rect(bx - 95, 50, bx + 95, 120, C('#2f5a48') * (0.7 + 0.3 * warm / 255.0), grain=0.06)
    c.shadow(bm, pc, 0.4, dx=2, dy=-2, blur=3, mode='atop')
    chalk = C('#f0f0e8')
    for i in range(4):
        y = 104 - i * 12
        c.pencil([(bx - 80 + j * 7, y + math.sin(j * 1.3 + i) * 2) for j in range(int(10 + 8 * (i % 2)))], chalk, 1.6, 0.6, seed=seed + i, wob=0.3, over=0)
    c.pencil([(bx + 50 + math.cos(t) * 20, 86 + math.sin(t) * 18) for t in np.linspace(0, 6.3, 30)], chalk, 1.8, 0.65, seed=seed + 9, wob=0.4, over=0)
    c.rect(bx - 99, 46, bx + 99, 50, lit(p, p['card'], 'face') * (0.8 + 0.4 * warm / 255.0), grain=0.06)
    c.pencil_rect(bx - 99, 46, bx + 99, 122, pc, 1.6, 0.75, seed=seed + 11)
    # au centre : grand gâteau de papier sur une table (l'anniversaire), lampions
    gx = -78.0
    c.rect(gx - 40, 18, gx + 40, 24, C('#a87048') * (0.6 + 0.4 * warm / 255.0), grain=0.06)
    c.pencil_rect(gx - 40, 18, gx + 40, 24, pc, 1.2, 0.6, seed=seed + 12)
    for (cw, ch_, cy_, col_) in ((24, 9, 24, '#f0c8d8'), (17, 8, 33, '#f8b0c8'), (11, 7, 41, '#f0c8d8')):
        c.rect(gx - cw, cy_, gx + cw, cy_ + ch_, C(col_) * (0.55 + 0.35 * warm / 255.0), grain=0.04)
        c.pencil_rect(gx - cw, cy_, gx + cw, cy_ + ch_, pc, 1.2, 0.6, seed=seed + cy_)
    for k_ in range(5):
        xk = gx - 8 + k_ * 4
        c.rect(xk - 0.6, 48, xk + 0.6, 53, C('#90b8f0'))
        c.ellipse(xk, 55, 1.3, 2.0, C('#ffe080'))
        c.ellipse(xk, 55, 5, 6, C('#ffb040'), a=0.25, mode='add', grain=0)
    # guirlandes de fanions et lampions de papier (l'anniversaire)
    cols = ['#e86a5a', '#f0c050', '#6ab0e0', '#7cc070', '#c47ad0']
    for (y0, amp) in ((160.0, 14.0), (146.0, 10.0)):
        xs = np.arange(-300, 300, 15.0)
        for j, fx in enumerate(xs):
            yy = y0 - amp * math.sin((fx + 300) / 600 * math.pi * 2) ** 2
            c.poly([(fx, yy), (fx + 13, yy), (fx + 6.5, yy - 11)], C(cols[j % len(cols)]) * (0.65 + 0.35 * warm / 255.0), grain=0.04)
        c.pencil([(fx, y0 - amp * math.sin((fx + 300) / 600 * math.pi * 2) ** 2) for fx in np.arange(-300, 300, 10.0)], pc, 1.0, 0.5, seed=seed + int(y0), wob=0.2)
    # horloge murale
    c.ellipse(190, 120, 18, 18, C('#fbf4e2') * (0.6 + 0.4 * warm / 255.0), grain=0.03)
    c.pencil([(190 + math.cos(t) * 18, 120 + math.sin(t) * 18) for t in np.linspace(0, 6.3, 24)], pc, 1.4, 0.7, seed=seed + 20, wob=0.2, over=0)
    c.pencil([(190, 120), (190, 132)], pc, 1.6, 0.8, seed=seed + 21, over=0); c.pencil([(190, 120), (198, 116)], pc, 1.6, 0.8, seed=seed + 22, over=0)
    # dessins punaisés
    r = rng(seed + 30)
    for j in range(5):
        x = -290 + j * 34 if j < 3 else 150 + (j - 3) * 40
        y = 70 + r.random() * 30
        pts = [(x, y), (x + 24, y + 1), (x + 23, y + 30), (x - 1, y + 29)]
        c.poly(pts, C(cols[(j + 2) % len(cols)]) * (0.55 + 0.45 * warm / 255.0) + 30, grain=0.05)
        c.pencil(pts, pc, 1.0, 0.5, closed=True, seed=seed + 40 + j, wob=0.2)
    c.vgrad(0, 180, 0.70, 1.0)
    # la lampe : lueur chaude en haut à gauche (contre-jour doux) ; le centre reste en valeur moyenne (perso clair lisible)
    yy, xx = np.mgrid[0:c.h, 0:c.w].astype(F32)
    cxp, cyp = c.T(-40, 88)
    g = np.exp(-(((xx - cxp) / (100 * c.k)) ** 2 + ((yy - cyp) / (64 * c.k)) ** 2))
    c.P += (g * 0.62)[..., None] * warm[None, None, :]
    return c


def paint_classe_pupitres(p, seed):
    """dos des pupitres et chaises dans la classe (silhouettes chaudes, d = 50)"""
    c = Card(-300, 300, -2, 40, 2.0, lw=1.3)
    pc = C(p['pencil'])
    warm = C(p['interior'])
    for i, x in enumerate(np.arange(-260, 280, 74.0)):
        col = C('#a87850') * (0.45 + 0.4 * warm / 255.0)
        c.rect(x - 22, 16, x + 22, 20, col * 1.1, grain=0.08)
        c.rect(x - 20, 0, x - 17, 16, col * 0.8, grain=0.05); c.rect(x + 17, 0, x + 20, 16, col * 0.8, grain=0.05)
        c.rect(x - 8, 10, x + 8, 13, col, grain=0.06); c.rect(x - 8, 13, x - 6, 30, col * 0.9); c.rect(x + 6, 13, x + 8, 30, col * 0.9)
        c.rect(x - 8, 24, x + 8, 30, col, grain=0.06)
        c.pencil_rect(x - 22, 16, x + 22, 20, pc, 1.0, 0.5, seed=seed + i)
    return c


def paint_lampe(p, seed):
    c = Card(-20, 20, 60, 140, 3.0, lw=1.2)
    pc = C(p['pencil'])
    warm = C(p['interior'])
    c.rect(-0.6, 92, 0.6, 140, C('#3a3040'))
    shade = [(-14, 80), (14, 80), (6, 94), (-6, 94)]
    c.poly(shade, C('#f8e8c0') * (0.75 + 0.3 * warm / 255.0), grain=0.04)
    c.pencil(shade, pc, 1.1, 0.6, closed=True, seed=seed)
    c.ellipse(0, 79, 7, 3, C('#fff4d0'), grain=0)
    return c


def paint_facade(p, seed):
    """mur extérieur de l'école avec la fenêtre brisée de #général (d = -4) ; l'ouverture est transparente"""
    F = FA
    c = Card(F['x0'], F['x1'], -2, F['h'], 3.0, lw=1.5, la=1.15)
    pc = C(p['pencil'])
    warm = C(p['interior'])
    mk = c.rect(F['x0'], 0, F['x1'], 186, lit(p, p['paper'], 'face'), grain=0.05)
    _folds(c, p, F['x0'], F['x1'], 0, 186, seed, pan=95.0, amt=0.05)
    _ruled(c, p, F['x0'], F['x1'], 0, 186, gap=9.0, margin=True, a=0.26)
    c.rect(F['x0'], 0, F['x1'], 8, lit(p, p['card'], 'face') * 0.9, mode='atop', grain=0.08)
    # bandeau d'étage, fenêtres de l'étage, corniche et bord du toit en papier plié
    c.rect(F['x0'], 86, F['x1'], 92, lit(p, p['paper'], 'face_top') * 0.95, grain=0.04)
    c.pencil_rect(F['x0'], 86, F['x1'], 92, pc, 1.2, 0.6, seed=seed + 3)
    _windows_row(c, p, F['x0'] + 20, F['x1'] - 20, 104, 150, 40, 58, seed + 4, p['lit_frac'])
    _roof(c, p, F['x0'] - 20, F['x1'] + 20, 186, 232, 'croupe', pleats=9.0, seed=seed + 5, inset=0.1)
    c.rect(F['x0'], 178, F['x1'], 188, lit(p, p['paper'], 'face_top') * 0.97, grain=0.04)
    c.pencil_rect(F['x0'], 178, F['x1'], 188, pc, 1.3, 0.7, seed=seed + 6)
    # autres fenêtres du rez-de-chaussée (intactes)
    for wx in (-230.0, -132.0, 132.0, 230.0):
        _windows_row(c, p, wx - 30, wx + 30, F['wy0'], F['wy1'] - 4, 52, 10, seed + int(wx), 0.85 if abs(wx) < 200 else 0.3)
    # la fenêtre brisée : cadre de carton peint, ouverture, éclats de vitre accrochés
    x0, x1, y0, y1 = F['wx0'], F['wx1'], F['wy0'], F['wy1']
    fr = c.rect(x0 - 6, y0 - 4, x1 + 6, y1 + 6, lit(p, '#e8e2d6', 'face'), grain=0.05)
    c.shadow(fr, pc, 0.35, dx=-2, dy=-2, blur=3, mode='atop')
    c.pencil_rect(x0 - 6, y0 - 4, x1 + 6, y1 + 6, pc, 1.6, 0.8, seed=seed + 1)
    c.comp(c.mask_poly(c.TP([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])), np.zeros(3, F32), 1.0, 'erase')
    r = rng(seed + 2)
    shards = [[(x0, y1), (x0 + 22, y1), (x0, y1 - 15)], [(x1, y1), (x1 - 12, y1), (x1 - 3, y1 - 9), (x1, y1 - 25)],
              [(x1, y0), (x1, y0 + 18), (x1 - 9, y0)], [(x0, y0), (x0 + 15, y0), (x0 + 4, y0 + 7), (x0, y0 + 20)],
              [(x0 + 30, y1), (x0 + 44, y1), (x0 + 37, y1 - 8)]]
    for i, sh in enumerate(shards):
        m = c.mask_poly(c.TP(sh))
        c.comp(m, C(p['glass']) * 0.8 + 40, 0.30, 'over')
        c.pencil(sh, C('#e8f4ff'), 0.8, 0.35, closed=True, seed=seed + 10 + i, wob=0.1, over=0)
    # croisillon cassé qui pend
    mx = x0 + 13
    c.poly([(mx - 1.5, y1), (mx + 1.5, y1), (mx - 3.5, y1 - 19), (mx - 6.5, y1 - 18)], lit(p, '#e8e2d6', 'face') * 0.92, grain=0.04)
    c.pencil([(mx - 1.5, y1), (mx - 6.5, y1 - 18), (mx - 3.5, y1 - 19), (mx + 1.5, y1)], pc, 1.1, 0.7, seed=seed + 20, wob=0.1)
    # appui de fenêtre
    c.rect(x0 - 10, y0 - 7, x1 + 10, y0 - 2, lit(p, '#f0ebe0', 'face_top'), grain=0.04)
    c.pencil_rect(x0 - 10, y0 - 7, x1 + 10, y0 - 2, pc, 1.4, 0.75, seed=seed + 21)
    # déchirures du papier autour (fissures au crayon) + étiquette « #général »
    for i, (px0, py0, a) in enumerate(((x0 - 6, y1 + 6, 2.4), (x1 + 6, y1 + 6, 0.7), (x0 - 6, y0 - 4, 3.9), (x1 + 6, y0 - 4, 5.6), ((x0 + x1) / 2 + 9, y1 + 6, 1.4))):
        pts = [(px0, py0)]
        for k in range(3):
            a += (r.random() - 0.5) * 0.9
            pts.append((pts[-1][0] + math.cos(a) * 4, pts[-1][1] + math.sin(a) * 4))
        c.pencil(pts, pc, 1.3, 0.6, seed=seed + 30 + i, wob=0.3, over=0.3)
    lab = [(x1 + 14, y1 - 10), (x1 + 60, y1 - 8), (x1 + 59, y1 + 6), (x1 + 13, y1 + 4)]
    lm = c.poly(lab, lit(p, '#fbf6e8', 'face'), grain=0.03)
    c.shadow(lm, pc, 0.35, dx=1.5, dy=-1.5, blur=1.5, mode='atop')
    c.pencil(lab, pc, 1.2, 0.7, closed=True, seed=seed + 40)
    c.ellipse(x1 + 16, y1 + 1, 1.3, 1.3, C('#d83030'))
    _text(c, '#général', x1 + 37, y1 - 2, 10.0, C('#2a2238'), 0.9, rot=1.5)
    # la lumière chaude déborde par l'ouverture sur le mur
    yy, xx = np.mgrid[0:c.h, 0:c.w].astype(F32)
    cxp, cyp = c.T(0, (y0 + y1) / 2)
    g = np.exp(-(((xx - cxp) / (70 * c.k)) ** 2 + ((yy - cyp) / (60 * c.k)) ** 2)) * c.A
    c.P += (g * 0.40 * p['bokeh'])[..., None] * warm[None, None, :]
    c.vgrad(0, 40, 0.82, 1.0)
    return c


def _text(c, txt, x, y, size, col, a=1.0, rot=0.0):
    """texte (Montserrat) écrit sur une carte, centré en (x, y) monde, hauteur size px monde"""
    from PIL import Image, ImageDraw, ImageFont
    fp = os.path.join(paths.FONTS, 'Montserrat-ExtraBold.ttf')
    if not os.path.exists(fp):
        cands = [f for f in os.listdir(paths.FONTS) if f.lower().startswith('montserrat') and f.lower().endswith('.ttf')]
        if not cands: return
        fp = os.path.join(paths.FONTS, sorted(cands)[0])
    px = max(8, int(size * c.k))
    font = ImageFont.truetype(fp, px)
    bb = font.getbbox(txt)
    w, h = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, fill=255, font=font)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    m = np.asarray(im, F32) / 255.0
    cx, cy = c.T(x, y)
    c.comp((m, int(cx - m.shape[1] / 2), int(cy - m.shape[0] / 2)), col, a, 'over', 0.0)


def paint_appui(p, seed):
    """dessus de l'appui de fenêtre (plan horizontal), avec éclats de verre et papiers"""
    F = FA
    c = Card(F['wx0'] - 12, F['wx1'] + 12, -16, F['d'] + 1, 4.0, lw=1.3)
    pc = C(p['pencil'])
    c.rect(F['wx0'] - 10, -14, F['wx1'] + 10, F['d'], lit(p, '#f0ebe0', 'face_top'), grain=0.04)
    r = rng(seed)
    for i in range(9):
        x = F['wx0'] + r.random() * (F['wx1'] - F['wx0']); v = -12 + r.random() * 7
        a = r.random() * 6.28; L = 2 + 3 * r.random()
        tri = [(x, v), (x + math.cos(a) * L, v + math.sin(a) * L), (x + math.cos(a + 2) * L * 0.6, v + math.sin(a + 2) * L * 0.6)]
        c.poly(tri, C(p['glass']) * 0.7 + 70, a=0.8, grain=0)
        c.pencil(tri, C('#f4faff'), 0.9, 0.7, closed=True, seed=seed + i, wob=0, over=0)
    c.pencil([(F['wx0'] - 10, -14), (F['wx1'] + 10, -14)], pc, 1.4, 0.7, seed=seed + 20, wob=0.2)
    return c


def scene_facade():
    F = FA
    return [
        dict(t='ciel', k='front', x0=SKY_X0, x1=SKY_X1, y0=SKY_Y0, y1=SKY_Y1, d=SKY_D, sky=True),
        dict(t='classe', k='front', x0=-320, x1=320, y0=-4, y1=180, d=110.0),
        dict(t='lampe', k='front', x0=-20, x1=20, y0=60, y1=140, d=70.0),
        dict(t='pupitres_classe', k='front', x0=-300, x1=300, y0=-2, y1=40, d=50.0),
        dict(t='facade', k='front', x0=F['x0'], x1=F['x1'], y0=-2, y1=F['h'], d=F['d'], avant=True),
        dict(t='appui', k='top', x0=F['wx0'] - 12, x1=F['wx1'] + 12, d0=-16, d1=F['d'] + 1, y=F['wy0'] - 2, dsort=F['d'] - 6, avant=True),
    ]


# ------------------------------------------------------------------ scènes (vues) : cartes et textures
def scene_cour():
    """liste des cartes de la cour : (nom texture, type, géométrie, profondeur de flou)"""
    T, P_ = TOUR, PREAU
    cards = [
        dict(t='ciel', k='front', x0=SKY_X0, x1=SKY_X1, y0=SKY_Y0, y1=SKY_Y1, d=SKY_D, sky=True),
        dict(t='centre', k='front', x0=-420, x1=420, y0=-10, y1=380, d=1420.0),
        dict(t='tour', k='front', x0=T['x0'] - 40, x1=T['x1'] + 40, y0=-10, y1=T['toit'] + 70, d=T['d']),
        dict(t='ecole', k='front', x0=-2600, x1=2600, y0=-10, y1=330, d=1180.0),
        dict(t='arbres_fond', k='front', x0=-2700, x1=2700, y0=-5, y1=320, d=720.0),
        dict(t='arbres_milieu', k='front', x0=-2700, x1=2700, y0=-5, y1=320, d=470.0),
        dict(t='barriere', k='front', x0=-2700, x1=2700, y0=-5, y1=200, d=330.0),
        dict(t='preau_fond', k='front', x0=P_['x0'], x1=P_['x1'], y0=-2, y1=P_['y'] + 2, d=P_['d1']),
    ]
    for i, (dd, hh) in enumerate(reversed(GRADINS)):
        cards.append(dict(t='gradin_dessus', k='top', x0=GRAD_X[0] - 2, x1=GRAD_X[1] + 2, d0=dd, d1=dd + 25, y=hh, dsort=dd + 12))
        cards.append(dict(t=f'gradin_{len(GRADINS) - 1 - i}', k='front', x0=GRAD_X[0] - 2, x1=GRAD_X[1] + 2, y0=-1, y1=hh + 1, d=dd))
    for (x, v, ang) in FEUILLES_SOL:
        cards.append(dict(t='feuille_sol' if (int(x) // 7) % 3 else 'boule_sol', k='sol', x=x, v=v, ang=ang, s=1.0))
    cards += [
        dict(t='preau_dessous', k='bottom', x0=P_['x0'], x1=P_['x1'], d0=P_['d0'], d1=P_['d1'], y=P_['y'], dsort=60.0),
        dict(t='preau_dessus', k='top', x0=P_['x0'] - 6, x1=P_['x1'] + 6, d0=P_['d0'] - 2, d1=P_['d1'] + 6, y=P_['fy'] + 3, dsort=59.0),
        dict(t='preau_cote', k='side', x=P_['x1'] + 6, d0=P_['d0'] - 6, d1=P_['d1'] + 6, y0=P_['y'] - 2, y1=P_['fy'] + 3, dsort=40.0),
    ]
    for i, px in enumerate(P_['piliers']):
        cards.append(dict(t='pilier', k='front', x0=px - 40, x1=px + 40, y0=-2, y1=P_['y'] + 4, d=P_['d0'] + 0.5, pilier=i, px=px))
    cards.append(dict(t='bandeau', k='front', x0=P_['x0'] - 6, x1=P_['x1'] + 6, y0=P_['y'] - 2, y1=P_['fy'] + 8, d=P_['d0'] - 1.0))
    return cards


PAINTERS = {
    'ciel': lambda p, s: paint_sky(p, s),
    'centre': lambda p, s: paint_centre(p, s + 10),
    'tour': lambda p, s: paint_tower(p, s + 20),
    'ecole': lambda p, s: paint_school(p, s + 30),
    'arbres_fond': lambda p, s: paint_trees(p, s + 40, ARBRES_FOND, 720.0),
    'arbres_milieu': lambda p, s: paint_trees(p, s + 50, ARBRES_MILIEU, 470.0),
    'barriere': lambda p, s: paint_fence(p, s + 60),
    'preau_fond': lambda p, s: paint_preau_back(p, s + 70),
    'preau_dessous': lambda p, s: paint_preau_under(p, s + 80),
    'preau_dessus': lambda p, s: paint_preau_top(p, s + 85),
    'preau_cote': lambda p, s: paint_preau_side(p, s + 86),
    'pilier': lambda p, s: paint_pillar(p, s + 90),
    'bandeau': lambda p, s: paint_fascia(p, s + 95),
    'gradin_dessus': lambda p, s: paint_step_top(p, s + 99),
    'feuille_sol': lambda p, s: paint_sheet(p, s + 120),
    'boule_sol': lambda p, s: paint_sheet(p, s + 121, crumpled=True),
}
for _i, (_dd, _hh) in enumerate(GRADINS):
    PAINTERS[f'gradin_{_i}'] = (lambda hh, i: (lambda p, s: paint_step_front(p, s + 100 + i, hh)))(_hh, _i)

PAINTERS.update({
    'tour_base': lambda p, s: paint_tour_base(p, s + 200),
    'tour_cote': lambda p, s: paint_tour_cote(p, s + 210),
    'socle': lambda p, s: paint_socle(p, s + 220),
    'socle_dessus': lambda p, s: paint_socle_dessus(p, s + 230),
    'classe': lambda p, s: paint_classe(p, s + 300),
    'pupitres_classe': lambda p, s: paint_classe_pupitres(p, s + 310),
    'lampe': lambda p, s: paint_lampe(p, s + 320),
    'facade': lambda p, s: paint_facade(p, s + 330),
    'appui': lambda p, s: paint_appui(p, s + 340),
})
SCENES = {'cour': scene_cour, 'plongee': scene_cour, 'tour': scene_tour, 'facade': scene_facade}
FLOOR_VUE = {'cour': 'cour', 'plongee': 'cour', 'tour': 'tour', 'facade': 'facade'}


# ------------------------------------------------------------------ cache des textures
_TEX = {}


def _key(vue, lum):
    p = PAL[lum]
    return hashlib.md5(json.dumps([VERSION, vue, p], sort_keys=True, default=str).encode()).hexdigest()[:10]


def textures(vue, lum):
    """textures peintes d'une vue (dict nom -> BGRA prémultiplié uint8), peintes une fois puis en cache disque"""
    fv = FLOOR_VUE.get(vue, vue)
    key = (fv, lum)
    t = _TEX.get(key)
    if t is not None: return t
    path = os.path.join(CACHE, f'ecole_{fv}_{lum}_{_key(fv, lum)}.npz')
    if os.path.exists(path):
        d = np.load(path)
        t = {k: d[k] for k in d.files}
    else:
        p = PAL[lum]
        seed = 4000                                 # même dessin pour toutes les lumières (fondus sans saut)
        t = {}
        names = sorted({c['t'] for c in SCENES[fv]()})
        for n in names:
            t[n] = PAINTERS[n](p, seed).pm8()
        t['sol'] = paint_floor_layout(p, seed + 700, fv)
        os.makedirs(CACHE, exist_ok=True)
        tmp = path[:-4] + f'.{os.getpid()}.tmp.npz'
        np.savez_compressed(tmp, **t)
        os.replace(tmp, path)
    g = _TEX.get('gravier')
    if g is None:
        gp = os.path.join(CACHE, f'ecole_gravier_v{VERSION}.npz')
        if os.path.exists(gp):
            d = np.load(gp); g = (d['sharp'], d['soft'])
        else:
            g = paint_gravel(77)
            tmp = gp[:-4] + f'.{os.getpid()}.tmp.npz'
            np.savez_compressed(tmp, sharp=g[0], soft=g[1]); os.replace(tmp, gp)
        _TEX['gravier'] = g
    t['_grav'] = g
    _TEX[key] = t
    return t


_MIP = {}


def mip(tex, name, level):
    """niveau de mipmap (pyrDown successifs) d'une texture"""
    if level <= 0: return tex
    key = (name if str(name).startswith('dec') else id(tex), level)
    m = _MIP.get(key)
    if m is None:
        prev = mip(tex, name, level - 1)
        if min(prev.shape[:2]) < 8: return prev
        m = cv2.pyrDown(prev)
        if len(_MIP) > 400: _MIP.clear()
        _MIP[key] = m
    return m


# ------------------------------------------------------------------ projection
class Proj:
    """caméra à axe horizontal (décentrée verticalement) : point (x, y, d) -> tampon (px, origine = coin haut gauche)"""

    def __init__(self, cam, vue, q, Wb, Hb, ox=0.0, oy=0.0):
        z = cam['z']
        self.vue = vue; self.z = z; self.q = q
        self.D = distance(vue, z)
        self.Fq = z * self.D * q
        self.cx = cam['cx']; self.hc = max(0.5, cam['hc'])
        self.xc = Wb / 2 + ox
        self.yh = Hb / 2 + oy + (cam['cy'] - self.hc) * z * q
        self.Wb, self.Hb = Wb, Hb

    def s(self, d):
        return self.Fq / max(1e-3, self.D + d)

    def pt(self, x, y, d):
        s = self.s(d)
        return self.xc + (x - self.cx) * s, self.yh + (self.hc - y) * s


def _over(dst, pm, x0, y0):
    """BGRA prémultiplié uint8 sur BGR uint8 (ROI)"""
    h, w = pm.shape[:2]
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = pm[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    d = dst[Y0:Y1, X0:X1]
    a = s[..., 3]
    inv = cv2.merge([255 - a] * 3)
    d[:] = cv2.add(cv2.multiply(d, inv, scale=1 / 255.0), s[..., :3])


def _over4(dst, pm, x0, y0):
    """BGRA prémultiplié sur BGRA prémultiplié (calque d'une bande de profondeur)"""
    h, w = pm.shape[:2]
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    s = pm[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    d = dst[Y0:Y1, X0:X1]
    inv = cv2.merge([255 - s[..., 3]] * 4)
    d[:] = cv2.add(cv2.multiply(d, inv, scale=1 / 255.0), s)


def soft_blur(img, sigma):
    """flou gaussien rapide pour les grands rayons (réduction, flou, agrandissement)"""
    if sigma < 0.35: return img
    if sigma < 3.0: return cv2.GaussianBlur(img, (0, 0), sigma)
    f = min(6.0, sigma / 2.6)
    h, w = img.shape[:2]
    sw, sh = max(2, int(w / f)), max(2, int(h / f))
    small = cv2.resize(img, (sw, sh), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), sigma / f)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_LINEAR)


def _draw_front(buf, tex, card, P, four=True):
    """carte verticale face caméra : transformation affine (échelle s = Fq / (D + d))"""
    d = card['d']
    s = P.s(d)
    k = tex.shape[1] / (card['x1'] - card['x0'])
    sx = s / k                       # px tampon par texel
    if sx <= 0: return
    lvl = 0
    while sx * (2 ** lvl) < 0.55 and lvl < 6: lvl += 1
    tx = mip(tex, card['t'], lvl)
    f = 2 ** lvl
    sxl = sx * f
    X0, Y0 = P.pt(card['x0'], card['y1'], d)
    X1, Y1 = P.pt(card['x1'], card['y0'], d)
    bx0, by0 = int(math.floor(max(-2, X0))), int(math.floor(max(-2, Y0)))
    bx1, by1 = int(math.ceil(min(P.Wb + 2, X1))), int(math.ceil(min(P.Hb + 2, Y1)))
    if bx1 <= bx0 or by1 <= by0: return
    # texel (i, j) (centre i + 0.5) -> tampon X0 + (i + 0.5) * sxl - 0.5
    M = np.float32([[sxl, 0, X0 + 0.5 * sxl - 0.5 - bx0], [0, sxl, Y0 + 0.5 * sxl - 0.5 - by0]])
    bm = cv2.BORDER_REPLICATE if card.get('sky') else cv2.BORDER_CONSTANT
    out = cv2.warpAffine(tx, M, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=bm, borderValue=0)
    if four: _over4(buf, out, bx0, by0)
    else: _over(buf, out, bx0, by0)


def _quad_world(card):
    """coins monde (x, y, d) de la carte, dans l'ordre des coins de la texture (haut-gauche, haut-droit, bas-droit, bas-gauche)"""
    k = card['k']
    if k == 'top':        # dessus : ligne 0 de la texture = fond (d1)
        x0, x1, d0, d1, y = card['x0'], card['x1'], card['d0'], card['d1'], card['y']
        return [(x0, y, d1), (x1, y, d1), (x1, y, d0), (x0, y, d0)]
    if k == 'bottom':     # dessous : idem (on le voit d'en bas)
        x0, x1, d0, d1, y = card['x0'], card['x1'], card['d0'], card['d1'], card['y']
        return [(x0, y, d1), (x1, y, d1), (x1, y, d0), (x0, y, d0)]
    if k == 'side':       # tranche (x constant) : colonnes = profondeur (d0 à gauche), lignes = y (haut = y1)
        x, d0, d1, y0, y1 = card['x'], card['d0'], card['d1'], card['y0'], card['y1']
        return [(x, y1, d0), (x, y1, d1), (x, y0, d1), (x, y0, d0)]
    if k == 'sol':        # feuille posée au sol, tournée de ang degrés
        s = card.get('s', 1.0); a = math.radians(card['ang'])
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for (ex, ev) in ((-6, 7.5), (6, 7.5), (6, -7.5), (-6, -7.5)):
            pts.append((card['x'] + (ex * ca - ev * sa) * s, 0.05, card['v'] + (ex * sa + ev * ca) * s))
        return pts
    raise ValueError(k)


def _draw_quad(buf, tex, card, P, four=True):
    pts = _quad_world(card)
    if any(P.D + d < 2.0 for (_, _, d) in pts): return
    scr = np.float32([P.pt(x, y, d) for (x, y, d) in pts])
    h, w = tex.shape[:2]
    # visibilité : on ne dessine le dessus que si la caméra est au-dessus, le dessous si elle est en dessous
    if card['k'] == 'top' and P.hc <= card['y'] + 0.01: return
    if card['k'] == 'bottom' and P.hc >= card['y'] - 0.01: return
    if card['k'] == 'side':
        if (P.cx > card['x']) != (card.get('face', 1) > 0): return
        if card.get('face', 1) < 0:       # tranche gauche : la texture est vue de l'autre côté
            pts = [pts[1], pts[0], pts[3], pts[2]]
            scr = np.float32([P.pt(x, y, d) for (x, y, d) in pts])
    bx0, by0 = int(math.floor(max(-2, scr[:, 0].min()))), int(math.floor(max(-2, scr[:, 1].min())))
    bx1, by1 = int(math.ceil(min(P.Wb + 2, scr[:, 0].max()))) + 1, int(math.ceil(min(P.Hb + 2, scr[:, 1].max()))) + 1
    if bx1 <= bx0 or by1 <= by0: return
    # mip : échelle moyenne
    area = abs(cv2.contourArea(scr))
    sc = math.sqrt(max(1e-6, area / (w * h)))
    lvl = 0
    while sc * (2 ** lvl) < 0.55 and lvl < 6: lvl += 1
    tx = mip(tex, card['t'], lvl)
    hh, ww = tx.shape[:2]
    src = np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]])
    Hm = cv2.getPerspectiveTransform(src, scr - np.float32([bx0, by0]))
    Hm = Hm @ np.array([[1, 0, 0.5], [0, 1, 0.5], [0, 0, 1.0]])
    Hm = np.array([[1, 0, -0.5], [0, 1, -0.5], [0, 0, 1.0]]) @ Hm
    out = cv2.warpPerspective(tx, Hm, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if four: _over4(buf, out, bx0, by0)
    else: _over(buf, out, bx0, by0)


def _floor(P, t, decal, dof, blur_x, lum):
    """sol (gravier) : chaque ligne du tampon -> une profondeur ; texture de détail périodique + carte de la cour"""
    Wb, Hb = P.Wb, P.Hb
    y0 = max(0, int(math.floor(P.yh)))
    if y0 >= Hb: return None, Hb
    rows = np.arange(y0, Hb, dtype=F32) + 0.5 - P.yh
    rows = np.maximum(rows, 0.4)
    srow = rows / P.hc                                 # px tampon par px monde à cette ligne
    v = P.Fq / srow - P.D
    xs = np.arange(Wb, dtype=F32) + 0.5 - P.xc
    u = P.cx + xs[None, :] / srow[:, None]
    L = LAY
    lu = ((u - L['u0']) * L['k'] - 0.5).astype(F32)
    lv = np.broadcast_to(((L['v1'] - v) * L['k'] - 0.5)[:, None], u.shape).astype(F32)
    lay = cv2.remap(t['sol'], lu, lv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    gs, gso = t['_grav']
    gu = np.mod(u * GRAV_K, GRAV_T).astype(F32)
    gv = np.mod(np.broadcast_to(v[:, None] * GRAV_K, u.shape), GRAV_T).astype(F32)
    fp = GRAV_K / srow                                 # texels par px tampon
    wsoft = np.clip((fp - 0.7) / 1.6, 0, 1)[:, None, None]
    wflat = np.clip((fp - 3.0) / 6.0, 0, 1)[:, None, None]
    det = cv2.remap(gs, gu, gv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(F32)
    if wsoft.max() > 0:
        dso = cv2.remap(gso, gu, gv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(F32)
        det = det * (1 - wsoft) + dso * wsoft
    det = det * (1 - wflat) + 128.0 * wflat
    fl = lay[..., :3].astype(F32) * (det / 128.0)
    if decal is not None and decal.get('img') is not None:
        k = decal['k']
        du = ((u - decal['u0']) * k - 0.5).astype(F32)
        dv = np.broadcast_to(((decal['v1'] - v) * k - 0.5)[:, None], u.shape).astype(F32)
        dc = cv2.remap(decal['img'], du, dv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        a = dc[..., 3:4].astype(F32) / 255.0
        fl = fl * (1 - a) + dc[..., :3].astype(F32)
    # près de l'horizon : fondu vers la brume (évite le scintillement)
    rel = srow / P.s(0.0)
    hz = np.clip(1.0 - rel * 6.0, 0, 1)[:, None, None] ** 2
    fl = fl * (1 - hz) + C(PAL[lum]['sol_far'])[None, None, :] * hz
    fl = np.clip(fl, 0, 255).astype(np.uint8)
    # flou de profondeur par ligne (deux niveaux)
    sig_row = np.array([coc(P.vue, P.z, float(vv), dof) for vv in v[::8]], F32) * P.q
    sig_row = np.interp(np.arange(len(v)), np.arange(0, len(v), 8), sig_row).astype(F32)
    smax = float(sig_row.max()) if len(sig_row) else 0.0
    if smax > 0.6:
        s1 = min(smax, 2.5)
        b1 = soft_blur(fl, s1)
        out = fl.astype(F32)
        w1 = np.clip(sig_row / s1, 0, 1)[:, None, None]
        out = out * (1 - w1) + b1.astype(F32) * w1
        if smax > s1 + 0.5:
            b2 = soft_blur(fl, smax)
            w2 = np.clip((sig_row - s1) / (smax - s1), 0, 1)[:, None, None]
            out = out * (1 - w2) + b2.astype(F32) * w2
        fl = np.clip(out, 0, 255).astype(np.uint8)
    if blur_x * P.q > 3:
        fl = cv2.blur(fl, (int(blur_x * P.q) | 1, 1))
    return fl, y0


BANDES = [(3000.0, 1e9), (900.0, 3000.0), (400.0, 900.0), (110.0, 400.0), (-1e9, 110.0)]


def _depth_of(card):
    if 'dsort' in card: return card['dsort']
    if 'd' in card: return card['d']
    if card['k'] == 'sol': return card['v']
    return 0.5 * (card['d0'] + card['d1'])


# ------------------------------------------------------------------ décalcomanies (fissures, cratère dans un mur ; pilier plié)
WALL_KINDS = ('mur_cratere', 'mur_fissure', 'mur_impact')


def _split_decals(decals):
    sol, mur, pil = [], [], []
    for d in decals or ():
        k = str(d[0])
        if k in WALL_KINDS: mur.append(d)
        elif k == 'pilier_plie': pil.append(d)
        else: sol.append(d)
    return tuple(sol), tuple(mur), tuple(pil)


_WD = {}


def wall_decal_tex(kind, r, seed, lum):
    """cratère / fissures dans un mur de papier (texture centrée, rayon r px monde, x4)"""
    key = (kind, round(r, 1), seed, lum)
    t = _WD.get(key)
    if t is not None: return t
    p = PAL[lum]
    k = 4.0
    R = r * 1.9
    c = Card(-R, R, -R, R, k)
    pc = C(p['pencil'])
    rr = rng(seed)
    cracks = []
    n = 9 + int(rr.integers(0, 5))
    for i in range(n):
        a = 2 * math.pi * i / n + rr.random() * 0.5
        L = r * (0.9 + 0.9 * rr.random()) * (1.0 if kind != 'mur_impact' else 0.6)
        pts = [(math.cos(a) * r * 0.45, math.sin(a) * r * 0.45)]
        x, y = pts[0]
        for s in range(5):
            a += (rr.random() - 0.5) * 0.7
            x += math.cos(a) * L / 5; y += math.sin(a) * L / 5
            pts.append((x, y))
        cracks.append(pts)
    if kind in ('mur_cratere', 'mur_impact'):
        # bord déchiré : couronne froissée claire puis creux sombre ; couches de carton ondulé visibles
        rim_pts, hole = [], []
        m = 22
        for j in range(m):
            a = j / m * 2 * math.pi
            e = 1 + 0.18 * (rr.random() - 0.5) + 0.12 * math.sin(a * 3 + seed)
            rim_pts.append((math.cos(a) * r * e, math.sin(a) * r * e * 0.92))
            hole.append((math.cos(a) * r * e * 0.72, math.sin(a) * r * e * 0.68))
        ring = c.poly(rim_pts, lit(p, p['paper'], 'face') * 0.86, grain=0.08)
        c.shadow(ring, pc, 0.45, dx=0, dy=0, blur=r * 0.25, mode='under')
        c.poly(hole, lit(p, p['card'], 'face') * 0.62, grain=0.1)
        inner = [(x * 0.62, y * 0.6 - r * 0.06) for (x, y) in hole]
        mk = c.poly(inner, lit(p, p['card2'], 'face') * 0.42, grain=0.1)
        # cannelures du carton dans le creux
        m_, x0, y0 = c.mask_poly(c.TP(hole))
        ys = np.arange(m_.shape[0], dtype=F32)
        fl = (0.5 + 0.5 * np.cos(ys * 2 * math.pi / (2.6 * k)))[:, None]
        c.comp((m_ * fl * 0.35, x0, y0), np.zeros(3, F32), 1.0, 'atop')
        c.shadow(mk, np.zeros(3, F32), 0.45, dx=r * 0.06, dy=-r * 0.08, blur=r * 0.12, mode='atop')
        # languettes de papier déchiré qui rebiquent
        for j in range(7):
            a = rr.random() * 2 * math.pi
            bx, by = math.cos(a) * r * 0.86, math.sin(a) * r * 0.80
            tip = (math.cos(a) * r * (1.15 + 0.2 * rr.random()), math.sin(a) * r * (1.1 + 0.2 * rr.random()))
            side = (math.cos(a + 1.4) * r * 0.16, math.sin(a + 1.4) * r * 0.16)
            tri = [(bx - side[0], by - side[1]), (bx + side[0], by + side[1]), tip]
            tm = c.poly(tri, lit(p, p['paper'], 'face_top') * 0.98, grain=0.05)
            c.shadow(tm, pc, 0.35, dx=1.0, dy=-1.0, blur=1.2, mode='under')
            c.pencil(tri, pc, 1.2, 0.6, closed=True, seed=seed + 50 + j, wob=0.3)
        c.pencil(rim_pts, pc, 1.6, 0.75, closed=True, seed=seed + 1, wob=0.6)
        c.pencil(hole, pc, 1.4, 0.6, closed=True, seed=seed + 2, wob=0.6)
    for i, pts in enumerate(cracks):
        c.pencil(pts, pc, 2.6, 0.85, seed=seed + 10 + i, wob=0.5, over=1.0)
        c.pencil([(x + 0.6, y - 0.6) for (x, y) in pts], C(p['paper']), 1.0, 0.35, seed=seed + 30 + i, wob=0.5, over=0)
    out = c.pm8()
    if len(_WD) > 32: _WD.clear()
    _WD[key] = out
    return out


_FD = {}
FD_K = 2.0


def floor_decal_tex(sol_dec, lum):
    """marques au sol dessinées pour le gravier : 'crater' (cuvette + bourrelet de gravier + fissures), 'scorch' (brûlure),
    'dirt' (gravier labouré), 'crack' (fissures), 'sillon' (traînée creusée dans le gravier : u = départ, r = longueur signée)"""
    if not sol_dec: return None
    key = (sol_dec, lum)
    t = _FD.get(key)
    if t is not None: return t
    p = PAL[lum]
    xs0, xs1, vs0, vs1 = [], [], [], []
    for (kind, u, v, r, sd) in sol_dec:
        if kind == 'sillon':
            xs0.append(min(u, u + r) - 30); xs1.append(max(u, u + r) + 30); vs0.append(v - 30); vs1.append(v + 30)
        else:
            R = abs(r) * 2.2 + 8
            xs0.append(u - R); xs1.append(u + R); vs0.append(v - R); vs1.append(v + R)
    c = Card(min(xs0), max(xs1), min(vs0), max(vs1), FD_K, lw=1.2)
    g = [C(x) for x in p['gravel']]
    pc = C(p['pencil'])
    dark = (g[0] * 0.45 + C(p['shadow']) * 0.25)
    for (kind, u, v, r, sd) in sol_dec:
        rr = rng(sd)
        r = float(r)
        if kind == 'crater':
            ring = [(u + math.cos(a) * r * (1.28 + 0.12 * rr.random()), v + math.sin(a) * r * (1.22 + 0.12 * rr.random())) for a in np.linspace(0, 6.28, 28)[:-1]]
            c.comp(_soft(c, ring, 2.0), g[3] * 1.06, 0.95)
            bowl = [(u + math.cos(a) * r * (0.95 + 0.1 * rr.random()), v + math.sin(a) * r * (0.9 + 0.1 * rr.random())) for a in np.linspace(0, 6.28, 24)[:-1]]
            c.comp(_soft(c, bowl, 1.5), dark * 1.25, 0.95)
            inner = [(u + math.cos(a) * r * 0.55, v + 0.12 * r + math.sin(a) * r * 0.5) for a in np.linspace(0, 6.28, 20)[:-1]]
            c.comp(_soft(c, inner, 2.5), dark * 0.8, 0.9)
            for i in range(9):
                a = rr.random() * 6.28; L = r * (1.2 + 0.8 * rr.random())
                pts = [(u + math.cos(a) * r * 0.7, v + math.sin(a) * r * 0.7)]
                for k_ in range(4):
                    a += (rr.random() - 0.5) * 0.7
                    pts.append((pts[-1][0] + math.cos(a) * L / 4, pts[-1][1] + math.sin(a) * L / 4))
                c.pencil(pts, pc, 2.0, 0.7, seed=sd + i, wob=0.4, over=0.5)
            for i in range(26):     # cailloux éjectés
                a = rr.random() * 6.28; dd = r * (1.3 + 1.0 * rr.random())
                c.ellipse(u + math.cos(a) * dd, v + math.sin(a) * dd, 0.9 + rr.random(), 0.8 + rr.random() * 0.8, g[3] * (0.9 + 0.2 * rr.random()), grain=0)
            c.pencil(bowl, pc, 1.6, 0.55, closed=True, seed=sd + 50, wob=0.4)
        elif kind == 'scorch':
            blob = [(u + math.cos(a) * r * (0.8 + 0.4 * rr.random()), v + math.sin(a) * r * (0.7 + 0.4 * rr.random())) for a in np.linspace(0, 6.28, 20)[:-1]]
            c.comp(_soft(c, blob, r * 0.35), C('#2a2030'), 0.7)
            for i in range(10):
                a = rr.random() * 6.28
                c.pencil([(u, v), (u + math.cos(a) * r * 0.9, v + math.sin(a) * r * 0.8)], C('#14101c'), 1.4, 0.4, seed=sd + i, wob=0.5, over=0)
        elif kind == 'dirt':
            for i in range(14):
                a = rr.random() * 6.28; dd = r * rr.random()
                x_, y_ = u + math.cos(a) * dd, v + math.sin(a) * dd * 0.7
                rx = r * (0.15 + 0.2 * rr.random())
                c.ellipse(x_, y_, rx, rx * 0.6, (g[0] * 0.7 if i % 2 else g[3] * 1.05), a=0.75, grain=0, ang=rr.random() * 180)
            c.comp(_soft(c, [(u + math.cos(a) * r, v + math.sin(a) * r * 0.7) for a in np.linspace(0, 6.28, 16)[:-1]], r * 0.3), dark * 1.3, 0.35)
        elif kind == 'crack':
            for i in range(7):
                a = 2 * math.pi * i / 7 + rr.random() * 0.6; L = r * (0.6 + 0.6 * rr.random())
                pts = [(u, v)]
                for k_ in range(5):
                    a += (rr.random() - 0.5) * 0.7
                    pts.append((pts[-1][0] + math.cos(a) * L / 5, pts[-1][1] + math.sin(a) * L / 5))
                c.pencil(pts, pc, 2.2, 0.8, seed=sd + i, wob=0.4, over=0.5)
        elif kind == 'sillon':
            a, b = (u, u + r) if r > 0 else (u + r, u)
            w0 = 3.5
            trench = [(a, v - w0 * 0.4), (b, v - w0), (b, v + w0), (a, v + w0 * 0.4)]
            c.comp(_soft(c, [(a - 2, v - w0 * 1.9), (b + 6, v - w0 * 2.4), (b + 6, v + w0 * 2.4), (a - 2, v + w0 * 1.9)], 2.0), g[3] * 1.06, 0.85)
            c.comp(_soft(c, trench, 1.0), dark * 1.1, 0.9)
            end = b if r > 0 else a
            c.comp(_soft(c, [(end + math.cos(t) * 9, v + math.sin(t) * 7) for t in np.linspace(0, 6.28, 14)[:-1]], 2.0), g[3] * 1.08, 0.9)
            c.pencil(trench, pc, 1.4, 0.55, closed=True, seed=sd, wob=0.3)
            for i in range(18):
                x_ = a + rr.random() * (b - a); y_ = v + (rr.random() - 0.5) * w0 * 4
                c.ellipse(x_, y_, 0.8 + rr.random() * 0.8, 0.6 + rr.random() * 0.6, g[3] * 0.95, grain=0)
    t = dict(img=c.pm8(), u0=c.x0, v1=c.y1, k=FD_K)
    if len(_FD) > 12: _FD.clear()
    _FD[key] = t
    return t


def _soft(c, pts, blur):
    m, x0, y0 = c.mask_poly(c.TP(pts))
    b = int(blur * c.k * 3) + 2
    return cv2.GaussianBlur(np.pad(m, b), (0, 0), max(0.5, blur * c.k)), x0 - b, y0 - b


_PIL = {}


def pillar_tex(lum, bend, fold):
    key = (lum, round(bend, 1), round(fold, 1))
    t = _PIL.get(key)
    if t is None:
        t = paint_pillar(PAL[lum], 4090, bend=bend, fold_y=fold).pm8()
        if len(_PIL) > 16: _PIL.clear()
        _PIL[key] = t
    return t


# ------------------------------------------------------------------ rendu d'une vue
def parse(variant):
    parts = str(variant).split('.')
    if parts[0] != 'ecole': raise ValueError(variant)
    vue = parts[1] if len(parts) > 1 and parts[1] else 'cour'
    lum = parts[2] if len(parts) > 2 and parts[2] else 'crepuscule'
    opts = set(parts[3:])
    if vue not in SCENES: raise ValueError(f"décor école : vue inconnue « {vue} » (vues : {', '.join(VUES)})")
    if lum not in PAL: raise ValueError(f"décor école : lumière inconnue « {lum} » (lumières : {', '.join(LUMIERES)})")
    return dict(vue=vue, lum=lum, miroir=('miroir' in opts), opts=opts)


def render(cam, spec, decal=None, dof=None, blur_x=0.0):
    """cam : dict(cx, cy, z, roll, hc, shx, shy) de la caméra du moteur ; spec : parse(variant). Renvoie BGR uint8 (H, W, 3)."""
    vue, lum = spec['vue'], spec['lum']
    if isinstance(decal, _Decals): raw = decal.raw
    elif isinstance(decal, (tuple, list)): raw = tuple(decal)
    else: raw = ()
    sol_dec, mur_dec, pil_dec = _split_decals(raw)
    cam = dict(cam)
    if spec.get('miroir'):       # monde retourné : on rend avec la caméra en miroir puis on retourne l'image
        cam['cx'] = -cam['cx']; cam['roll'] = -cam.get('roll', 0.0); cam['shx'] = -cam.get('shx', 0.0)
        mur_dec = tuple((k, -u, v, r, s) for (k, u, v, r, s) in mur_dec)
        pil_dec = tuple((k, -u, v, -r, s) for (k, u, v, r, s) in pil_dec)
        sol_dec = tuple((k, -u - (r if k == 'sillon' else 0), v, r, s) for (k, u, v, r, s) in sol_dec)
    decal = floor_decal_tex(sol_dec, lum)
    roll = cam.get('roll', 0.0)
    shx, shy = cam.get('shx', 0.0), cam.get('shy', 0.0)
    q = 0.5
    if abs(roll) > 0.01:
        cr, sr = abs(math.cos(math.radians(roll))), abs(math.sin(math.radians(roll)))
        Wf, Hf = int(W * cr + H * sr) + 8, int(W * sr + H * cr) + 8
        ox = oy = 0.0
    else:
        Wf, Hf = W, H
        ox, oy = shx, shy
    Wb, Hb = int(math.ceil(Wf * q)), int(math.ceil(Hf * q))
    P = Proj(cam, vue, q, Wb, Hb, ox * q, oy * q)
    t = textures(vue, lum)
    cards = SCENES[vue]()
    pal = PAL[lum]
    buf = np.zeros((Hb, Wb, 3), np.uint8)
    # bandes de profondeur, du fond vers l'avant ; le sol après le ciel
    cards = sorted(cards, key=lambda c: -_depth_of(c))
    sharp = []
    floor_done = False
    for bi, (dlo, dhi) in enumerate(BANDES):
        group = [c for c in cards if dlo <= _depth_of(c) < dhi]
        if bi == len(BANDES) - 1 and abs(roll) <= 0.01:
            sharp = group; group = []
        if group:
            layer = np.zeros((Hb, Wb, 4), np.uint8)
            for c in group:
                _draw_card(layer, t, c, P, lum, pil_dec)
            dm = float(np.median([_depth_of(c) for c in group]))
            sig = coc(vue, P.z, min(dm, 6000.0), dof) * q
            if bi == 0: sig = max(sig, 1.2)
            layer = soft_blur(layer, sig)
            sp = P.s(dm) / max(1e-6, P.s(0.0))
            bxl = blur_x * q * sp
            if bxl > 2: layer = cv2.blur(layer, (int(bxl) | 1, 1))
            if bi == 0:
                buf = layer[..., :3].copy()
            else:
                _over(buf, layer, 0, 0)
        if bi == 0 and not floor_done:
            fl, y0 = _floor(P, t, decal, dof, blur_x, lum)
            if fl is not None: buf[y0:Hb] = fl
            floor_done = True
    # vers la taille finale
    if abs(roll) > 0.01:
        layer = np.zeros((Hb, Wb, 4), np.uint8)
        for c in sharp: _draw_card(layer, t, c, P, lum, pil_dec)
        _over(buf, layer, 0, 0)
        _draw_wall_decals(buf, mur_dec, P, vue, lum, four=False)
        c_, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        R = np.array([[c_, s_, 0], [-s_, c_, 0], [0, 0, 1.0]])
        M = np.array([[1, 0, W / 2 + shx], [0, 1, H / 2 + shy], [0, 0, 1.0]]) @ R @ np.array([[1 / q, 0, -Wb / (2 * q)], [0, 1 / q, -Hb / (2 * q)], [0, 0, 1.0]])
        out = cv2.warpAffine(buf, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        out = cv2.resize(buf, (W, H), interpolation=cv2.INTER_LINEAR)
        P2 = Proj(cam, vue, 1.0, W, H, ox, oy)
        sig = coc(vue, P2.z, 40.0, dof)
        if sharp or mur_dec:
            if sig < 1.0 and blur_x < 3:
                for c in sharp: _draw_card(out, t, c, P2, lum, pil_dec, four=False)
                _draw_wall_decals(out, mur_dec, P2, vue, lum, four=False)
            else:
                layer = np.zeros((H, W, 4), np.uint8)
                for c in sharp: _draw_card(layer, t, c, P2, lum, pil_dec)
                _draw_wall_decals(layer, mur_dec, P2, vue, lum)
                layer = soft_blur(layer, sig)
                if blur_x > 3: layer = cv2.blur(layer, (int(blur_x) | 1, 1))
                _over(out, layer, 0, 0)
    if spec.get('miroir'):
        out = cv2.flip(out, 1)
    return out


def _draw_card(buf, t, c, P, lum, pil_dec, four=True):
    tex = t.get(c['t'])
    if c['t'] == 'pilier' and pil_dec:
        for (k, u, v, r, s) in pil_dec:
            if abs(u - c['px']) < 72:
                tex = pillar_tex(lum, r, max(15.0, min(100.0, v)))
    if tex is None: return
    if c['k'] == 'front': _draw_front(buf, tex, c, P, four)
    else: _draw_quad(buf, tex, c, P, four)


WALLS = {'tour': 14.0, 'facade': -4.0, 'cour': PREAU['d1'] - 0.5, 'plongee': PREAU['d1'] - 0.5}
WALL_RECT = {'tour': (TB['x0'], TB['x1'], TB['socle'], TB['h']), 'facade': (FA['x0'], FA['x1'], 8.0, FA['h']),
             'cour': (PREAU['x0'], PREAU['x1'], 0.0, PREAU['y']), 'plongee': (PREAU['x0'], PREAU['x1'], 0.0, PREAU['y'])}


def _draw_wall_decals(buf, mur_dec, P, vue, lum, four=True):
    d = WALLS.get(vue)
    if d is None: return
    bx0, bx1, by0, by1 = WALL_RECT.get(vue, (-1e9, 1e9, -1e9, 1e9))
    for (kind, u, v, r, seed) in mur_dec:
        tex = wall_decal_tex(kind, r, seed, lum)
        R = r * 1.9
        x0, x1, y0, y1 = u - R, u + R, v - R, v + R
        k = tex.shape[1] / (x1 - x0)
        # on coupe ce qui déborde du mur (socle, sol, bords)
        cx0, cx1, cy0, cy1 = max(x0, bx0), min(x1, bx1), max(y0, by0), min(y1, by1)
        if cx1 <= cx0 or cy1 <= cy0: continue
        i0, i1 = int(round((cx0 - x0) * k)), int(round((cx1 - x0) * k))
        j0, j1 = int(round((y1 - cy1) * k)), int(round((y1 - cy0) * k))
        sub = np.ascontiguousarray(tex[j0:j1, i0:i1])
        if sub.size == 0: continue
        _draw_front(buf, sub, dict(t=f'dec{seed}_{i0}_{j0}_{i1}_{j1}', x0=x0 + i0 / k, x1=x0 + i1 / k, y0=y1 - j1 / k, y1=y1 - j0 / k, d=d - 0.2), P, four)


# ------------------------------------------------------------------ API pour les scènes
def variante(vue='cour', lumiere='crepuscule', miroir=False):
    return f'ecole.{vue}.{lumiere}' + ('.miroir' if miroir else '')


def bg(vue='cour', lumiere='crepuscule', miroir=False, mix=None, **kw):
    """dict pour D.bg. mix=('nuit', 0.4) : mélange avec une autre lumière de la même vue (fondu : mix_to)."""
    d = dict(kind='world', variant=variante(vue, lumiere, miroir), **kw)
    if mix: d['mix'] = (variante(vue, mix[0], miroir), float(mix[1]))
    return d


# ------------------------------------------------------------------ premier plan (devant les persos) : pupitres, livres, papiers
def paint_pupitre(p, seed):
    c = Card(-26, 26, -1, 34, 5.0, lw=1.6, la=1.1)
    pc = C(p['pencil'])
    wood = lit(p, p['card'], 'face') * 0.85
    metal = lit(p, '#8a8aa0', 'face') * 0.85
    for lx in (-20.0, 17.0):
        c.rect(lx, 0, lx + 3, 15, metal, grain=0.03)
        c.pencil_rect(lx, 0, lx + 3, 15, pc, 1.0, 0.6, seed=seed + int(lx))
    c.rect(-20, 4, 20, 5.5, metal * 0.9, grain=0.03)
    box = c.rect(-23, 14, 23, 24, wood * 0.82, grain=0.08)
    c.rect(-19, 16, 19, 22, C('#1c1620'), a=0.55, mode='atop', grain=0)
    c.poly([(-12, 20), (2, 21.5), (3, 25), (-12, 24)], lit(p, '#fbf6ea', 'face'), grain=0.03)       # cahier qui dépasse
    c.pencil_rect(-23, 14, 23, 24, pc, 1.3, 0.75, seed=seed + 2)
    lid = [(-25, 24), (25, 24), (25, 27.5), (-25, 30)]
    lm = c.poly(lid, wood, grain=0.08)
    c.pencil(lid, pc, 1.4, 0.8, closed=True, seed=seed + 3)
    c.pencil([(-16, 28.6), (6, 27.6)], C('#e8b030'), 2.2, 0.9, seed=seed + 4, wob=0, over=0)              # un crayon posé
    c.pencil([(10, 25.5), (17, 25.2)], pc, 1.0, 0.5, seed=seed + 5, wob=0.4, over=0)                        # initiales gravées
    c.rim(p['rim'], p['rim_k'] * 0.7, w=0.8, side=(0.0, 1.0))
    return c


def paint_chaise(p, seed):
    c = Card(-14, 14, -1, 34, 5.0, lw=1.6, la=1.1)
    pc = C(p['pencil'])
    wood = lit(p, p['card2'], 'face') * 0.9
    metal = lit(p, '#8a8aa0', 'face') * 0.85
    for lx in (-11.0, 8.0):
        c.rect(lx, 0, lx + 2.5, 30, metal, grain=0.03)
    c.rect(-12, 13, 12, 16, wood, grain=0.08); c.pencil_rect(-12, 13, 12, 16, pc, 1.2, 0.7, seed=seed)
    c.rect(-11, 22, 11, 31, wood, grain=0.08); c.pencil_rect(-11, 22, 11, 31, pc, 1.2, 0.7, seed=seed + 1)
    c.rim(p['rim'], p['rim_k'] * 0.7, w=0.8, side=(0.0, 1.0))
    return c


def paint_pile(p, seed):
    c = Card(-18, 18, -1, 30, 5.0, lw=1.6, la=1.1)
    pc = C(p['pencil'])
    cols = ['#d85a4a', '#4a7ad0', '#e8b040', '#5aa060', '#a060c0']
    r = rng(seed)
    y = 0.0
    for i in range(5):
        hh = 4 + 2 * r.random(); w = 13 + 3 * r.random(); ox = (r.random() - 0.5) * 4
        cov = c.rect(ox - w, y, ox + w, y + hh, lit(p, cols[i % 5], 'face') * 0.85, grain=0.06)
        c.rect(ox - w + 1.5, y + 1, ox + w - 0.5, y + hh - 1, lit(p, '#f4eedc', 'face') * 0.9, grain=0.02)
        for k in range(3): c.pencil([(ox - w + 2, y + 1.5 + k * (hh - 2) / 3), (ox + w - 1, y + 1.5 + k * (hh - 2) / 3)], pc, 0.8, 0.25, seed=seed + i * 9 + k, wob=0.1, over=0)
        c.pencil_rect(ox - w, y, ox + w, y + hh, pc, 1.2, 0.75, seed=seed + i)
        y += hh
    c.rim(p['rim'], p['rim_k'] * 0.7, w=0.8, side=(0.0, 1.0))
    return c


def paint_cartable(p, seed):
    c = Card(-14, 14, -1, 24, 5.0, lw=1.6, la=1.1)
    pc = C(p['pencil'])
    col = lit(p, '#5a6a8c', 'face') * 0.8
    body = [(-12, 0), (12, 0), (11, 17), (-11, 17)]
    c.poly(body, col, grain=0.07); c.pencil(body, pc, 1.3, 0.8, closed=True, seed=seed)
    flap = [(-11.5, 17), (11.5, 17), (11, 7), (-11, 7)]
    c.poly(flap, col * 1.15, grain=0.07); c.pencil(flap, pc, 1.2, 0.75, closed=True, seed=seed + 1)
    c.rect(-2, 6, 2, 10, lit(p, '#e0c040', 'face'))
    c.pencil([(-6, 17), (-5, 22), (5, 22), (6, 17)], pc, 2.4, 0.85, seed=seed + 2, wob=0.2, over=0)
    c.rim(p['rim'], p['rim_k'] * 0.7, w=0.8, side=(0.0, 1.0))
    return c


def paint_boule(p, seed):
    c = Card(-8, 8, -1, 12, 6.0, lw=1.5, la=1.1)
    pc = C(p['pencil'])
    r = rng(seed)
    pts = [(math.cos(t) * (5.5 + r.random() * 1.5), 5.5 + math.sin(t) * (5.0 + r.random() * 1.5)) for t in np.linspace(0, 6.28, 15)[:-1]]
    c.poly(pts, lit(p, '#f6f2e8', 'face') * 0.9, grain=0.05)
    for i in range(7):
        a = r.random() * 6.28
        c.pencil([(r.random() - 0.5, 5.5 + r.random() - 0.5), (math.cos(a) * 5, 5.5 + math.sin(a) * 5)], pc, 1.0, 0.4, seed=seed + i, wob=0.4, over=0)
    c.pencil([(-4, 6), (4, 7)], C(p['ruled']), 1.0, 0.5, seed=seed + 20, wob=0.3, over=0)
    c.pencil(pts, pc, 1.3, 0.7, closed=True, seed=seed + 21, wob=0.3)
    return c


def paint_eclats(p, seed):
    """éclats de verre et bouts de papier (premier plan de la vue façade, pour la mise au point)"""
    c = Card(-16, 16, -1, 14, 6.0, lw=1.3)
    r = rng(seed)
    for i in range(12):
        x, y = (r.random() - 0.5) * 26, r.random() * 9
        a = r.random() * 6.28; L = 1.5 + 3.5 * r.random()
        tri = [(x, y), (x + math.cos(a) * L, y + math.sin(a) * L), (x + math.cos(a + 2.2) * L * 0.6, y + math.sin(a + 2.2) * L * 0.6)]
        if i % 3 == 0:
            c.poly(tri, lit(p, '#f6f2e8', 'face'), grain=0.03)
            c.pencil(tri, C(p['pencil']), 1.0, 0.6, closed=True, seed=seed + i, wob=0.1, over=0)
        else:
            c.poly(tri, C(p['glass']) * 0.7 + 70, a=0.75, grain=0)
            c.pencil(tri, C('#f4faff'), 1.0, 0.8, closed=True, seed=seed + i, wob=0, over=0)
    return c


AVANT = {'pupitre': (paint_pupitre, (-26, 26, -1, 34)), 'chaise': (paint_chaise, (-14, 14, -1, 34)), 'pile': (paint_pile, (-18, 18, -1, 30)),
         'cartable': (paint_cartable, (-14, 14, -1, 24)), 'boule': (paint_boule, (-8, 8, -1, 12)), 'eclats': (paint_eclats, (-7, 7, -0.45, 6.1))}
_AV = {}


def textures_avant(lum):
    t = _AV.get(lum)
    if t is None:
        path = os.path.join(CACHE, f'ecole_avant_{lum}_{_key("avant", lum)}.npz')
        if os.path.exists(path):
            d = np.load(path); t = {k: d[k] for k in d.files}
        else:
            t = {n: f(PAL[lum], 5000 + i * 13).pm8() for i, (n, (f, _)) in enumerate(AVANT.items())}
            os.makedirs(CACHE, exist_ok=True)
            tmp = path[:-4] + f'.{os.getpid()}.tmp.npz'
            np.savez_compressed(tmp, **t); os.replace(tmp, path)
        _AV[lum] = t
    return t


# dispositions par défaut : (objet, position à l'écran 0..1 au moment de la pose, profondeur en fraction de D, miroir)
RANGS = {
    'gauche': [('pupitre', 0.07, 0.62, False)],
    'droite': [('pile', 0.91, 0.60, False), ('chaise', 1.0, 0.50, True)],
    'bas': [('boule', 0.30, 0.74, False), ('cartable', 0.70, 0.72, True)],
}


def premier_plan(D, dur, vue='cour', lumiere='crepuscule', cote='les_deux', objets=None, flou=1.0, mise_au_point=None, layer='over'):
    """premier plan flou devant les persos (pupitres, livres, boules de papier) : D.fx('ecole_premier_plan').
    Les objets sont posés pour encadrer le plan courant (coins bas de l'image), puis restent fixes dans le monde :
    ils défilent plus vite que les persos quand la caméra bouge (profondeur).
    cote : 'gauche' | 'droite' | 'les_deux' | 'bas' | 'tout' | 'aucun' ;
    objets = [(nom, x écran 0..1, profondeur 0..0.9 de D, miroir[, y écran 0..1 de la base])] ; noms : pupitre, chaise, pile,
    cartable, boule, eclats.
    vue='facade' : redessine aussi le mur et l'appui DEVANT les persos (le perso est dans la classe, derrière la fenêtre).
    mise_au_point=(depuis, vers, debut, duree) : mise au point qui glisse (profondeurs monde ; 'avant' = le premier plan,
    0 = les persos), ex. ('avant', 0, 10, 40) : net sur les débris puis sur le perso entre les images 10 et 50 de l'effet."""
    cam = D.cam
    z = cam.z * getattr(cam, 'zmul', 1.0)
    Dv = distance(vue, z)
    if objets is None:
        objets = []
        if vue == 'facade': objets = [('eclats', 0.16, 0.55, False, 1.04), ('eclats', 0.86, 0.6, True, 1.02)]
        else:
            if cote in ('gauche', 'les_deux'): objets += RANGS['gauche']
            if cote in ('droite', 'les_deux'): objets += RANGS['droite']
            if cote == 'tout': objets += RANGS['gauche'] + RANGS['droite'] + RANGS['bas']
            if cote == 'bas': objets += RANGS['bas']
    objs = []
    hc = cam.hc
    yh = H / 2 + (cam.cy - hc) * z
    for o in objets:
        nom, sxf, f, mir = o[:4]
        d = -f * Dv
        s0 = z * Dv / (Dv + d)
        y = 0.0
        if len(o) > 4 and o[4] is not None:      # posé à une hauteur d'écran donnée (0 = haut, 1 = bas) au lieu du sol
            y = hc - (o[4] * H - yh) / s0
        objs.append((nom, float(cam.cx + (sxf * W - W / 2) / s0), float(d), bool(mir), float(y)))
    mp = None
    if mise_au_point:
        a, b, t0, n = mise_au_point
        fa = -0.62 * Dv if a == 'avant' else float(a)
        fb = -0.62 * Dv if b == 'avant' else float(b)
        mp = (fa, fb, int(t0), max(1, int(n)))
    return D.fx('ecole_premier_plan', dur, layer, vue=vue, lum=lumiere, objs=objs, flou=float(flou), mp=mp)


def _cam_dict(cam):
    return dict(cx=cam.cx, cy=cam.cy, z=cam.z, roll=cam.roll, hc=cam.hc, shx=cam.shx, shy=cam.shy)


def _roll_M(cam):
    """matrice 3x3 : écran non tourné -> écran (roulis autour du centre + tremblement)"""
    c, s = math.cos(math.radians(cam.roll)), math.sin(math.radians(cam.roll))
    cx, cy = W / 2 + cam.shx, H / 2 + cam.shy
    return np.array([[c, s, cx - c * cx - s * cy], [-s, c, cy + s * cx - c * cy], [0, 0, 1.0]])


def _focus(p, age):
    mp = p.get('mp')
    if not mp: return 0.0
    fa, fb, t0, n = mp
    u = min(1.0, max(0.0, (age - t0) / n))
    u = u * u * (3 - 2 * u)
    return fa + (fb - fa) * u


def _coc_f(vue, z, d, df, D, k=1.0):
    return min(DOF_MAX * 1.3, (DOF_A * z + DOF_B) * k * abs(d - df) / max(1.0, D + d))


def fx_premier_plan(dst, cam, age, dur, seed, p):
    vue, lum = p.get('vue', 'cour'), p.get('lum', 'crepuscule')
    cd = _cam_dict(cam)
    P = Proj(cd, vue, 1.0, W, H, 0.0, 0.0)
    df = _focus(p, age)
    k = p.get('flou', 1.0)
    if abs(df) > 0.5:      # mise au point devant : tout ce qui est derrière (décor + persos) devient flou
        sb = _coc_f(vue, P.z, 0.0, df, P.D, k)
        if sb > 0.4: dst[:] = soft_blur(dst, sb)
    R = _roll_M(cam)
    if vue == 'facade':
        t = textures('facade', lum)
        layer = np.zeros((H, W, 4), np.uint8)
        P2 = Proj(cd, vue, 1.0, W, H, cam.shx, cam.shy)
        for c in sorted([c for c in scene_facade() if c.get('avant')], key=lambda c: -_depth_of(c)):
            _draw_card(layer, t, c, P2, lum, ())
        sg = _coc_f(vue, P.z, FA['d'], df, P.D, k)
        if sg > 0.4: layer = soft_blur(layer, sg)
        _over(dst, layer, 0, 0)
    ta = textures_avant(lum)
    for o in sorted(p.get('objs', ()), key=lambda o: -o[2]):
        nom, x, d, mir = o[:4]
        yb = o[4] if len(o) > 4 else 0.0
        if P.D + d < 0.12 * P.D: continue         # la caméra l'a dépassé
        tex = ta.get(nom)
        if tex is None: continue
        x0, x1, y0, y1 = AVANT[nom][1]
        s = P.s(d)
        kt = tex.shape[1] / (x1 - x0)
        sx = s / kt
        X0, Y0 = P.pt(x + x0, yb + y1, d)
        M = np.array([[sx * (-1 if mir else 1), 0, (X0 + (x1 - x0) * s if mir else X0) + 0.5 * sx * (-1 if mir else 1) - 0.5], [0, sx, Y0 + 0.5 * sx - 0.5], [0, 0, 1.0]])
        M = R @ M
        sg = _coc_f(vue, P.z, d, df, P.D, k)
        pad = int(sg * 3) + 4
        cor = M @ np.array([[0, tex.shape[1], tex.shape[1], 0], [0, 0, tex.shape[0], tex.shape[0]], [1, 1, 1, 1.0]])
        bx0, by0 = int(max(-pad, cor[0].min() - pad)), int(max(-pad, cor[1].min() - pad))
        bx1, by1 = int(min(W + pad, cor[0].max() + pad)), int(min(H + pad, cor[1].max() + pad))
        if bx1 <= bx0 or by1 <= by0 or bx1 < 0 or by1 < 0 or bx0 > W or by0 > H: continue
        Mr = np.array([[1, 0, -bx0], [0, 1, -by0], [0, 0, 1.0]]) @ M
        img = cv2.warpAffine(tex, Mr[:2], (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        if sg > 0.4: img = soft_blur(img, sg)
        _over(dst, img, bx0, by0)


def feuilles(D, dur, x, y=20.0, d=0.0, n=14, souffle=2.5, vent=0.6, chute=0.25, etendue=(40.0, 25.0, 60.0), lumiere='crepuscule',
             vue='cour', taille=1.0, layer='over', delay=0, sol=None):
    """feuilles de cahier qui volent et retombent en tournoyant (vraie rotation 3D, flou de profondeur).
    x, y, d : point de départ (monde) ; souffle : vitesse d'éjection (px monde / image) ; vent : dérive en x ; chute : vitesse de
    chute ; etendue : dispersion de départ (x, y, profondeur). Ex. souffle d'un impact, des propulseurs, d'une course.
    sol : hauteur où les feuilles se posent et restent immobiles (ex. la tête d'un perso assis) ; défaut : le sol."""
    kw = {} if sol is None else dict(sol=float(sol))
    return D.fx('ecole_feuilles', dur, layer, delay=delay, x=float(x), y=float(y), d=float(d), n=int(n), souffle=float(souffle),
                vent=float(vent), chute=float(chute), etendue=tuple(float(v) for v in etendue), lum=lumiere, vue=vue, taille=float(taille), **kw)


def _rot3(ax, ay, az):
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]); Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def fx_feuilles(dst, cam, age, dur, seed, p):
    vue, lum = p.get('vue', 'cour'), p.get('lum', 'crepuscule')
    tex = textures('cour', lum)['feuille_sol']
    P = Proj(_cam_dict(cam), vue, 1.0, W, H, 0.0, 0.0)
    R2 = _roll_M(cam)
    r = rng(seed)
    n = p.get('n', 14)
    ex, ey, ed = p.get('etendue', (40.0, 25.0, 60.0))
    t = float(age)
    fade = min(1.0, (dur - age) / 10.0)
    hh, ww = tex.shape[:2]
    src = np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]])
    items = []
    for i in range(n):
        x0 = p['x'] + (r.random() - 0.5) * ex; y0 = p['y'] + r.random() * ey; d0 = p['d'] + (r.random() - 0.5) * ed
        a = r.random() * 2 * math.pi
        sp = p['souffle'] * (0.4 + 0.8 * r.random())
        vx, vy, vd = math.cos(a) * sp, abs(math.sin(a)) * sp * 1.1 + 0.6, (r.random() - 0.5) * sp * 0.8
        T = 10.0 + 8 * r.random()
        fl = 2.0 + 3.0 * r.random(); w_ = 0.10 + 0.08 * r.random(); ph = r.random() * 6.28
        kc = 0.7 + 0.6 * r.random()
        ra = [r.random() for _ in range(6)]

        def at_t(t):
            tau = T * (1 - math.exp(-t / T))
            return (x0 + vx * tau + p['vent'] * t + math.sin(w_ * t + ph) * fl,
                    y0 + vy * tau - p['chute'] * t * kc - abs(math.cos(w_ * t * 0.5 + ph)) * fl * 0.4, d0 + vd * tau)
        tt = t
        sol = p.get('sol')                    # sol=(hauteur) : la feuille se pose à cette hauteur (sur une tête) et n'en bouge plus
        if sol is not None:
            for k_ in range(int(t) + 1):
                if at_t(float(k_))[1] <= sol: tt = float(k_); break
        x, y, dd = at_t(tt)
        if y < 0.4: y = 0.4
        if sol is not None and y < sol: y = sol
        ang = (ra[0] * 6.28 + (0.05 + 0.10 * ra[1]) * tt, ra[2] * 6.28 + (0.04 + 0.12 * ra[3]) * tt, ra[4] * 6.28 + 0.05 * tt * (ra[5] - 0.5))
        if sol is not None and tt < t:          # posée : elle se couche face à nous en 4 images (sinon on la voit par la tranche)
            ka = min(1.0, (t - tt) / 4.0)
            pa = p.get('sol_ang', (0.55, 0.2, 0.35 + 0.3 * (ra[5] - 0.5)))
            ang = tuple(a0 + (a1 - a0) * ka for a0, a1 in zip((math.atan2(math.sin(v), math.cos(v)) for v in ang), pa))
        items.append((dd, x, y, ang, p.get('taille', 1.0) * (0.8 + 0.4 * r.random())))
    for (dd, x, y, ang, sz) in sorted(items, key=lambda it: -it[0]):
        if P.D + dd < 0.15 * P.D: continue
        Rm = _rot3(*ang)
        loc = np.array([[-6, 7.5, 0], [6, 7.5, 0], [6, -7.5, 0], [-6, -7.5, 0]], float) * sz * 0.75
        wp = loc @ Rm.T
        scr = []
        for (ox, oy, od) in wp:
            X, Y = P.pt(x + ox, y + oy, dd + od)
            q = R2 @ np.array([X, Y, 1.0]); scr.append((q[0], q[1]))
        scr = np.float32(scr)
        nz = abs((Rm @ np.array([0, 0, 1.0]))[2])
        sg = _coc_f(vue, P.z, dd, 0.0, P.D)
        pad = int(sg * 3) + 3
        bx0, by0 = int(max(-pad, scr[:, 0].min() - pad)), int(max(-pad, scr[:, 1].min() - pad))
        bx1, by1 = int(min(W + pad, scr[:, 0].max() + pad)), int(min(H + pad, scr[:, 1].max() + pad))
        if bx1 - bx0 < 2 or by1 - by0 < 2 or bx1 < 0 or by1 < 0 or bx0 > W or by0 > H: continue
        if (bx1 - bx0) * (by1 - by0) > 4e6: continue
        Hm = cv2.getPerspectiveTransform(src, scr - np.float32([bx0, by0]))
        img = cv2.warpPerspective(tex, Hm, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        shade = 0.55 + 0.45 * nz
        img = cv2.convertScaleAbs(img, alpha=1.0)
        img[..., :3] = (img[..., :3].astype(F32) * shade).astype(np.uint8)
        if fade < 1.0: img = (img.astype(F32) * max(0.0, fade)).astype(np.uint8)
        if sg > 0.5: img = soft_blur(img, sg)
        _over(dst, img, bx0, by0)


# ------------------------------------------------------------------ caméra : aides
def cam_plongee(cam, cx=0.0, z=2.4, hauteur=560.0, pieds=0.66):
    """vue « plongee » (depuis la tour) : caméra haute, regard vers le bas (axe horizontal décentré : les verticales restent
    droites, les persos restent debout). pieds = hauteur à l'écran (0 = haut, 1 = bas) de la ligne des pieds (y = 0, d = 0).
    À utiliser avec D.bg = bg('plongee', …). Descente : cam.to(n, 'io', hc_base=…, cy=…) (voir README)."""
    cy = (pieds * H - H / 2) / z
    cam.cut(cx=cx, cy=cy, z=z, hc=hauteur, auto_hc=False)
    return cam


def cy_plongee(z, pieds=0.66):
    return (pieds * H - H / 2) / z


HC_CONSEIL = {'PL': 38.0, 'PM': 30.0, 'GP': 20.0, 'TGP': 14.0}   # hc conseillé par valeur de plan (bâtiments / ciel derrière la tête)


# ------------------------------------------------------------------ enregistrement dans backdrop
_ORIG = {}


class _Decals:
    """marques passées par render.py (backdrop.decal_tex -> backdrop.render_bg) : la liste brute, rendue par la vue"""
    __slots__ = ('raw',)

    def __init__(self, raw):
        self.raw = raw

    def get(self, k, default=None):
        return default


def install():
    from . import backdrop
    if getattr(backdrop, '_ecole_installe', False): return
    og, orb, odt = backdrop.get, backdrop.render_bg, backdrop.decal_tex
    _ORIG.update(get=og, render_bg=orb, decal_tex=odt)

    def get(variant):
        if isinstance(variant, str) and variant.startswith('ecole'):
            return {'_ecole': parse(variant)}
        return og(variant)

    def decal_tex(decals):
        return _Decals(tuple(decals)) if decals else None      # paresseux : la texture n'est faite que pour la vue qui la lit

    def render_bg(cam, bd, decal=None, dof=None, blur_x=0.0):
        if isinstance(bd, dict) and '_ecole' in bd:
            return render(cam, bd['_ecole'], decal=decal, dof=dof, blur_x=blur_x)
        if isinstance(decal, _Decals):         # décor d'origine : ses marques au sol seulement
            sol = tuple(d for d in _split_decals(decal.raw)[0] if d[0] in ('scorch', 'dirt', 'crater', 'crack'))
            decal = odt(sol) if sol else None
        return orb(cam, bd, decal=decal, dof=dof, blur_x=blur_x)

    backdrop.get, backdrop.decal_tex, backdrop.render_bg = get, decal_tex, render_bg
    backdrop._ecole_installe = True
    from . import fx as _fx
    _fx.FX['ecole_premier_plan'] = fx_premier_plan
    _fx.FX['ecole_feuilles'] = fx_feuilles


install()
