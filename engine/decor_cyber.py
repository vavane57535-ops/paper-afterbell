"""Décors D1 « le cyberespace » (scène 1) et D8 « la corbeille » (scènes 18 et 23), peints procéduralement.

Même famille que la cour de l'école (engine/decor_ecole.py) : livre animé en papier, calques à des profondeurs réelles,
flou de profondeur (seul le plan des persos est net), brume de distance. Design original (rien de Paper Afterbell).

D1 le cyberespace : vide bleu nuit (nébuleuse douce, pixels-étoiles) où les serveurs flottent comme des îles de papier
   (une île = une petite école / des maisons / un gymnase en papier sur un bloc de terre en papier feuilleté, qui finit en
   pointe d'où pend un fil de données lumineux), plans de lignes de données (pistes de circuit lumineuses), archipel
   lointain de milliers d'îles. Vues :
     large      le vide plein d'îles en plan large (parallaxe forte : zoom = en partie travelling), île des héros à d 900
     ile        l'île « Les Potes du Lycée » de près : on marche dessus (dessus en perspective à y = 0, école derrière)
   Lumières : nuit (principale), profond (plus sombre, moins de fenêtres allumées : menace, titre).
   Effets : repli(D, …) l'île des héros se plie en deux puis en quatre comme une feuille et part en pixels ;
            flux(D, …) impulsions de lumière qui courent le long des lignes de données.
D8 la corbeille : vide bleu pâle lumineux (rayons doux), débris colorés qui flottent (émojis dessinés, mèmes de papier,
   morceaux de salons « # memes », bulles « message supprimé », vieux bots, engrenages), un radeau de papier feuilleté où
   l'on se tient (dessus à y = 0) dont le bord droit s'effrite en pixels (BORD : on peut s'y accrocher). Vue : corbeille.
   Lumières : pale (principale), voile (un peu plus sombre et plus froide : fin du compte à rebours).
   Effet : effrite(D, …) des pixels se détachent du bord et tombent dans le vide.
Premier plan (devant les persos, flou, flotte doucement) : premier_plan(D, durée, vue, lumière).

Appel : D.bg = decor_cyber.bg(vue, lumiere) = dict(kind='world', variant='cyber.<vue>.<lumière>[.miroir][.sans_ile]').
S'enregistre dans backdrop.py (une ligne). Voir engine/README.md, section « Décors : le cyberespace et la corbeille ».
"""
import math, os, hashlib, json
import numpy as np
import cv2
from .gfx import W, H, fbm, nfbm, smoothstep, hexc, rng
from . import paths
from .decor_ecole import (Card, C, lit, _wall, _roof, _windows_row, _dogear, _tree, _draw_front, _draw_quad,
                          soft_blur, _over, _over4, _cam_dict, _roll_M)

VERSION = 3                      # à augmenter quand la peinture change (invalide le cache)
CACHE = paths.CACHE
F32 = np.float32
VUES = ('large', 'ile', 'corbeille')
LUMIERES = {'large': ('nuit', 'profond'), 'ile': ('nuit', 'profond'), 'corbeille': ('pale', 'voile')}
GROUPE = {'large': 'cyber', 'ile': 'cyber', 'corbeille': 'corbeille'}

# ------------------------------------------------------------------ caméra
# distance caméra -> plan des persos. 'ile' et 'corbeille' : 300 constant, la même que render.depth_cam pour un décor qui
# n'est pas « école » : un perso posé à la profondeur a.d tient exactement sur le dessus de l'île / du radeau à cette
# profondeur. 'large' : la distance dépend du zoom (zoom = en partie travelling) pour le grand zoom arrière sur les îles.
LOI = {'large': (300.0, 5.0, 0.5), 'ile': (300.0, 5.0, 0.0), 'corbeille': (300.0, 5.0, 0.0)}
DOF_A, DOF_B, DOF_MAX = 0.85, 2.2, 22.0


def distance(vue, z):
    d0, zr, g = LOI.get(vue, LOI['ile'])
    return d0 * (zr / max(0.6, z)) ** g


def coc(vue, z, d, dof=None):
    D = distance(vue, z)
    f = abs(d) / max(1.0, D + d) if d > -0.95 * D else 20.0
    base = (DOF_A * z + DOF_B) if dof is None else dof
    return min(DOF_MAX, base * f)


class Proj:
    """caméra à axe horizontal : point (x, y, d) -> tampon (px). hc peut être grand (vue d'au-dessus des îles)."""

    def __init__(self, cam, vue, q, Wb, Hb, ox=0.0, oy=0.0):
        z = cam['z']
        self.vue = vue; self.z = z; self.q = q
        self.D = distance(vue, z)
        self.Fq = z * self.D * q
        self.cx = cam['cx']; self.hc = cam['hc']
        self.xc = Wb / 2 + ox
        self.yh = Hb / 2 + oy + (cam['cy'] - self.hc) * z * q
        self.Wb, self.Hb = Wb, Hb

    def s(self, d):
        return self.Fq / max(1e-3, self.D + d)

    def pt(self, x, y, d):
        s = self.s(d)
        return self.xc + (x - self.cx) * s, self.yh + (self.hc - y) * s


# ------------------------------------------------------------------ lumières
PAL = {
    'nuit': dict(
        void=['#07102e', '#0c1a4c', '#1a3472', '#26489a', '#1c3676', '#0e1c4e', '#060d2a', '#030614'],
        void_pos=[-1.0, -0.30, -0.08, 0.0, 0.06, 0.20, 0.45, 1.0],
        nebula=('#2c2c8e', '#4c3cac', '#2060b0'), neb_k=0.32, shafts=0.0,
        star=('#d8e8ff', '#8fe8ff', '#c8a8ff'), n_star=900,
        line='#4fe4ff', line2='#b48cff', node='#d8fbff', line_k=0.62,
        haze='#18306e', haze_k=0.50, haze_d=7000.0,
        paper='#e8ecf8', ruled='#7d9ad6', margin='#e0605e', pencil='#121634',
        face='#b8c6f0', face_top='#dae2fa', rim='#86ecff', rim_k=0.85, rim2='#a07cff',
        roof='#4c4ca8', roof2='#30307a', card='#b88e6a', card2='#8e6c52', fascia='#c4506c', fascia2='#8a3450',
        win_lit='#ffcc78', win_dark='#1e2858', glass='#7890d8', lit_frac=0.62, bokeh=1.3,
        tree=('#1c3a5a', '#2a5a6e', '#3e8078', '#7ab890'), trunk='#4a3a50',
        terre=('#b8844e', '#cb9c64', '#7c5238', '#5c4064'), tip='#7ff0ff', glow='#5ee8ff',
        arch_lum=1.0,
    ),
    'profond': dict(
        void=['#02030e', '#060c2c', '#0f1f50', '#18306e', '#122656', '#081236', '#04081c', '#01020a'],
        void_pos=[-1.0, -0.30, -0.08, 0.0, 0.06, 0.20, 0.45, 1.0],
        nebula=('#241e70', '#3e2a92', '#1a4a90'), neb_k=0.30, shafts=0.0,
        star=('#c8d8ff', '#7fd8ff', '#b898ff'), n_star=900,
        line='#40c8f0', line2='#a070ff', node='#c0f0ff', line_k=0.5,
        haze='#10224e', haze_k=0.55, haze_d=6000.0,
        paper='#dde2f2', ruled='#7d9ad6', margin='#e0605e', pencil='#0e1128',
        face='#98a6dc', face_top='#bcc8f0', rim='#78d8ff', rim_k=0.85, rim2='#9a6cff',
        roof='#3c3c90', roof2='#262468', card='#a07c5e', card2='#7c5e48', fascia='#a84462', fascia2='#782c48',
        win_lit='#ffc06a', win_dark='#161e48', glass='#6078c0', lit_frac=0.30, bokeh=1.1,
        tree=('#142c4a', '#22485e', '#326a68', '#669e80'), trunk='#3c3044',
        terre=('#a07446', '#b48a58', '#6a4632', '#4c3656'), tip='#6ad8ff', glow='#50d0ff',
        arch_lum=0.8,
    ),
    'pale': dict(
        void=['#24408e', '#4a72c6', '#628ede', '#76a2e8', '#94bcf0', '#c0dcf8', '#e8f4ff'],
        void_pos=[-1.0, -0.35, -0.10, 0.0, 0.10, 0.30, 1.0],
        nebula=('#ffffff', '#eef4ff', '#d4e4ff'), neb_k=0.30, shafts=0.16,
        star=('#ffffff', '#e8f6ff', '#bfe4ff'), n_star=520,
        haze='#a4c6f0', haze_k=0.62, haze_d=2600.0,
        paper='#f8f6f2', ruled='#7d9ad6', margin='#e0605e', pencil='#262a50',
        face='#e8eefb', face_top='#f6f8ff', rim='#ffffff', rim_k=0.65, rim2='#7fd0ff',
        sol=('#b4acd6', '#c4b0d2', '#d2bcae', '#a8bcdc', '#cab0c4', '#b6c6b0'),
        strates=('#f4f2ee', '#c4d6f2', '#eec4d4', '#f2dea4', '#bce4d4', '#d6c6ee', '#f6f0e4'),
        under='#6a7cb8', abyss='#3a56a4', glow='#7fd8ff',
        card='#c8a07a', card2='#a07c5c', roof='#8a7cc8', fascia='#d0607a', win_lit='#ffe0a0', win_dark='#7a86b8',
        glass='#b4c8f0', lit_frac=0.2, bokeh=0.5, trunk='#7a5a4a', tree=('#4a7a6a', '#5e9a78', '#80b88a', '#b8d8a0'),
    ),
    'voile': dict(
        void=['#1c3076', '#3c5cb0', '#5a80ce', '#7698dc', '#92b2ea', '#bcd2f6', '#e2eefc'],
        void_pos=[-1.0, -0.35, -0.10, 0.0, 0.10, 0.30, 1.0],
        nebula=('#f0f4ff', '#d8e4ff', '#c0d0f4'), neb_k=0.26, shafts=0.18,
        star=('#f4f8ff', '#d8ecff', '#a8d4ff'), n_star=520,
        haze='#a0bce6', haze_k=0.62, haze_d=2400.0,
        paper='#eeeef2', ruled='#7d9ad6', margin='#e0605e', pencil='#20244a',
        face='#d4dcf2', face_top='#e6ecfc', rim='#e8f4ff', rim_k=0.6, rim2='#70c0ff',
        sol=('#a49cc8', '#b4a0c4', '#c2ac9e', '#98acce', '#ba9fb4', '#a6b6a0'),
        strates=('#e8e8ec', '#b8cae8', '#e0b8ca', '#e6d29a', '#b0d8ca', '#cabae4', '#ece6dc'),
        under='#5a6aa6', abyss='#2e4690', glow='#70c8ff',
        card='#b89474', card2='#947256', roof='#7c70b8', fascia='#c05672', win_lit='#ffd894', win_dark='#6c78ac',
        glass='#a8bce6', lit_frac=0.2, bokeh=0.5, trunk='#6c5042', tree=('#426e60', '#548c6e', '#74aa80', '#a8cc96'),
    ),
}
VIDE = dict(x0=-130000.0, x1=130000.0, y0=-60000.0, y1=60000.0, d=60000.0, k=0.0092, ty=30000.0)
ARCH = dict(x0=-62000.0, x1=62000.0, y0=-26000.0, y1=26000.0, d=20000.0, k=0.03)


def _key(grp, lum):
    return hashlib.md5(json.dumps([VERSION, grp, PAL[lum]], sort_keys=True, default=str).encode()).hexdigest()[:10]


def _ramp(t, cols, pos):
    cs = np.array([C(c) for c in cols], F32)
    return np.stack([np.interp(t, pos, cs[:, i]) for i in range(3)], -1).astype(F32)


def _texte(c, txt, x, y, size, col, a=1.0, rot=0.0, font='Montserrat-ExtraBold.ttf', anchor='c'):
    """texte écrit sur une carte (police du dépôt), centré en (x, y) monde, hauteur size px monde"""
    from PIL import Image, ImageDraw, ImageFont
    fp = os.path.join(paths.FONTS, font)
    if not os.path.exists(fp): fp = os.path.join(paths.FONTS, 'Montserrat-ExtraBold.ttf')
    px = max(8, int(size * c.k))
    fnt = ImageFont.truetype(fp, px)
    bb = fnt.getbbox(txt)
    w, h = bb[2] - bb[0] + 8, bb[3] - bb[1] + 8
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, fill=255, font=fnt)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    m = np.asarray(im, F32) / 255.0
    cx, cy = c.T(x, y)
    if anchor == 'l': cx += m.shape[1] / 2
    c.comp((m, int(cx - m.shape[1] / 2), int(cy - m.shape[0] / 2)), np.asarray(col, F32), a, 'over', 0.0)
    return m.shape[1] / c.k


def _texte_w(txt, size, font='Montserrat-ExtraBold.ttf'):
    """largeur (px monde) d'un texte de hauteur size"""
    from PIL import ImageFont
    fnt = ImageFont.truetype(os.path.join(paths.FONTS, font), 100)
    bb = fnt.getbbox(txt)
    return (bb[2] - bb[0]) * size / 100.0


# ================================================================== D1 LE CYBERESPACE
# ------------------------------------------------------------------ fond : le vide
def paint_vide(p, seed):
    V = VIDE
    c = Card(V['x0'], V['x1'], V['y0'], V['y1'], V['k'])
    ys = c.y1 - (np.arange(c.h, dtype=F32) + 0.5) / c.k
    t = np.clip(ys / V['ty'], -1, 1)
    grad = _ramp(t, p['void'], p['void_pos'])
    img = np.repeat(grad[:, None, :], c.w, 1)
    n = nfbm(c.w, c.h, seed, octaves=5, base=5, persistence=0.55, stretch=(2.4, 1.0))
    n2 = nfbm(c.w, c.h, seed + 1, octaves=4, base=14, persistence=0.5, stretch=(3.0, 1.0))
    band = np.exp(-(t / 0.35) ** 2)[:, None]
    neb = smoothstep(0.42, 0.92, 0.7 * n + 0.3 * n2) * (0.35 + 0.65 * band)
    hue = nfbm(c.w, c.h, seed + 2, octaves=2, base=3)
    c0, c1, c2 = [C(q) for q in p['nebula']]
    ncol = np.where(hue[..., None] < 0.5, c0 + (c1 - c0) * (hue[..., None] * 2), c1 + (c2 - c1) * ((hue[..., None] - 0.5) * 2))
    k = p['neb_k'] * neb[..., None]
    img = img * (1 - k) + ncol * k
    if p.get('shafts', 0) > 0:      # rayons de lumière doux qui tombent d'en haut (corbeille)
        xs = c.x0 + (np.arange(c.w, dtype=F32) + 0.5) / c.k
        u = xs[None, :] * 0.90 + ys[:, None] * 0.45
        wob = nfbm(c.w, c.h, seed + 3, octaves=2, base=4, stretch=(1, 3)) * 2.5
        sh = (0.5 + 0.5 * np.sin(u / 9000.0 * 2 * math.pi + wob)) ** 4
        sh *= smoothstep(-0.15, 0.7, t)[:, None] * p['shafts']
        img = img + (255.0 - img) * sh[..., None]
    c.P[:] = cv2.GaussianBlur(img, (0, 0), 0.8); c.A[:] = 1.0
    return c


def etoiles(p, seed, vue):
    """pixels-étoiles (carrés nets) : (x, y, d, taille px, couleur BGR, éclat)"""
    r = rng(seed)
    n = p['n_star']
    d = 40000.0
    x = r.uniform(-90000, 90000, n); y = r.normal(0, 0.55, n) * 26000
    sz = np.where(r.random(n) < 0.12, 2, 1).astype(np.int32)
    cols = np.array([C(q) for q in p['star']], F32)[r.integers(0, len(p['star']), n)]
    br = 0.35 + 0.65 * r.random(n) ** 2
    if vue == 'corbeille': br = 0.25 + 0.5 * r.random(n)
    return dict(x=x, y=y, d=d, sz=sz, col=cols, br=br)


# ------------------------------------------------------------------ l'archipel lointain (des milliers d'îles)
TOPS = ['#86c46e', '#e8a4bc', '#b4a4e4', '#84d4bc', '#e6d27a', '#f0b48c', '#9cc0f0', '#f0a0a0']


def paint_archipel(p, seed):
    A_ = ARCH
    c = Card(A_['x0'], A_['x1'], A_['y0'], A_['y1'], A_['k'])
    r = rng(seed)
    img = np.zeros((c.h, c.w, 3), F32); al = np.zeros((c.h, c.w), F32); add = np.zeros((c.h, c.w, 3), F32)
    tops = [lit(p, q, 'face_top') for q in TOPS]
    ter = [lit(p, q, 'face') * 0.75 for q in p['terre']]
    wl = C(p['win_lit']); gl = C(p['glow'])
    n = 3600
    for i in range(n):
        yn = float(np.clip(r.normal(0, 0.36), -0.97, 0.97))
        x = r.uniform(c.x0 + 800, c.x1 - 800); y = yn * (c.y1 - 600)
        X, Y = c.T(x, y)
        w = (1.8 + 12.0 * abs(yn) ** 1.1) * r.uniform(0.6, 1.5)
        hgt = w * r.uniform(0.9, 1.6)
        S = 8
        top = tops[int(r.integers(0, len(tops)))] * r.uniform(0.85, 1.1)
        tc = ter[int(r.integers(0, len(ter)))]
        pts = np.array([[X - w, Y], [X + w, Y], [X + w * 0.2 + r.uniform(-0.3, 0.3) * w, Y + hgt]], np.float64)
        cv2.fillPoly(img, [np.round(pts * S).astype(np.int32)], tc.tolist(), cv2.LINE_AA, 3)
        cv2.fillPoly(al, [np.round(pts * S).astype(np.int32)], 1.0, cv2.LINE_AA, 3)
        ax = (int(round(X * S)), int(round(Y * S))); ar = (max(1, int(w * S)), max(1, int(w * 0.28 * S)))
        cv2.ellipse(img, ax, ar, 0, 0, 360, top.tolist(), -1, cv2.LINE_AA, 3)
        cv2.ellipse(al, ax, ar, 0, 0, 360, 1.0, -1, cv2.LINE_AA, 3)
        if w > 3.5:          # un petit bâtiment de papier aux fenêtres chaudes
            bw = w * r.uniform(0.25, 0.45); bh = w * r.uniform(0.3, 0.7)
            bx = X + r.uniform(-0.3, 0.3) * w
            cv2.rectangle(img, (int((bx - bw) * S), int((Y - bh) * S)), (int((bx + bw) * S), int(Y * S)), lit(p, p['paper'], 'face').tolist(), -1, cv2.LINE_AA, 3)
            cv2.rectangle(al, (int((bx - bw) * S), int((Y - bh) * S)), (int((bx + bw) * S), int(Y * S)), 1.0, -1, cv2.LINE_AA, 3)
        k_ = int(r.integers(1, 3))
        for j in range(k_):
            px = int(round(X + r.uniform(-0.5, 0.5) * w)); py = int(round(Y - r.uniform(0.2, 0.8) * max(1.0, w * 0.4)))
            if 0 <= px < c.w and 0 <= py < c.h: add[py, px] += wl * 0.9 * p['arch_lum']
        if r.random() < 0.45:        # fil de données sous la pointe
            L = hgt * r.uniform(1.0, 3.0)
            p0 = (int(round(pts[2, 0] * S)), int(round(pts[2, 1] * S))); p1 = (p0[0], int(round((pts[2, 1] + L) * S)))
            cv2.line(add, p0, p1, (gl * 0.35 * p['arch_lum']).tolist(), 1, cv2.LINE_AA, 3)
    add = add + cv2.GaussianBlur(add, (0, 0), 1.6) * 2.0
    c.P[:] = img * al[..., None] * 0.9 + add
    c.A[:] = al
    return c


# ------------------------------------------------------------------ lignes de données (plans de pistes lumineuses)
LREF = (2.0, 220.0)          # caméra de référence de la vue large (z, hc) : sert à répartir îles et lignes à l'écran


def _sref(vue, d):
    z, hc = (LREF if vue == 'large' else (4.0, 30.0))
    D = distance(vue, z)
    return z * D / (D + d)


def lignes_geom():
    r = rng(5150)
    planes = []
    for d, n in ((1300.0, 9), (2800.0, 12), (5600.0, 14), (11500.0, 16)):
        s = _sref('large', d)
        lines = []
        for i in range(n):
            u = r.uniform(-2.6, 2.6); v = r.uniform(-1.05, 1.05)
            x, y = u * 960 / s, LREF[1] - v * 540 / s
            pts = [(x, y)]
            hor = r.random() < 0.6
            sg = 1 if r.random() < 0.5 else -1
            for k in range(int(r.integers(3, 7))):
                L = r.uniform(0.12, 0.55) * 540 / s
                dx, dy = ((sg, 0) if hor else (0, sg))
                x, y = x + dx * L, y + dy * L
                pts.append((x, y))
                ch = L * 0.12
                hor = not hor
                sg = 1 if r.random() < 0.5 else -1
                ndx, ndy = ((sg, 0) if hor else (0, sg))
                x, y = x + (ndx + dx) * ch * 0.5, y + (ndy + dy) * ch * 0.5     # coin à 45°
                pts.append((x, y))
            lines.append(dict(pts=pts, col=('line2' if r.random() < 0.25 else 'line')))
        planes.append(dict(d=d, lines=lines, k=float(np.clip(0.65 * s, 0.05, 0.6))))
    return planes


LIGNES = lignes_geom()


def paint_lignes(p, plane, seed):
    xs = [x for l in plane['lines'] for (x, y) in l['pts']]; ys = [y for l in plane['lines'] for (x, y) in l['pts']]
    pad = 60.0 / plane['k']
    c = Card(min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad, plane['k'])
    r = rng(seed)
    S = 8
    for key in ('line', 'line2'):
        core = np.zeros((c.h, c.w), np.uint8)
        for l in plane['lines']:
            if l['col'] != key: continue
            tp = np.round(c.TP(l['pts']) * S).astype(np.int32)
            cv2.polylines(core, [tp], False, 255, 2 if c.k > 0.2 else 1, cv2.LINE_AA, 3)
            for j, (x, y) in enumerate(l['pts']):          # nœuds : anneaux aux bouts, petits carrés aux coins
                X, Y = c.T(x, y)
                if j in (0, len(l['pts']) - 1):
                    cv2.circle(core, (int(X * S), int(Y * S)), int(4.5 * S), 255, 2, cv2.LINE_AA, 3)
                elif r.random() < 0.35:
                    cv2.rectangle(core, (int((X - 2) * S), int((Y - 2) * S)), (int((X + 2) * S), int((Y + 2) * S)), 255, -1, cv2.LINE_AA, 3)
        m = core.astype(F32) / 255.0
        g = cv2.GaussianBlur(m, (0, 0), 3.0) * 2.2 + cv2.GaussianBlur(m, (0, 0), 9.0) * 1.6
        col = C(p[key]) * p['line_k']
        c.P += col[None, None, :] * (m * 0.55 + g * 0.35)[..., None] + C(p['node'])[None, None, :] * (m * 0.35)[..., None]
    return c


# ------------------------------------------------------------------ îles en papier
def _earth(c, p, L, Hb, seed, tip_dx=0.0, top_col=None, fibre=1.0, band0=10.0, round_top=0.0, riche=False):
    """bloc de terre en papier feuilleté (strates déchirées, carton ondulé, bandelettes qui pendent, pixels qui s'effritent
    vers la pointe, fil de données lumineux sous la pointe). Haut à y = 0."""
    r = rng(seed)
    pc = C(p['pencil'])
    n = 30
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        w = L * (1 - t) ** 0.72 * (1 + 0.08 * (r.random() - 0.5))
        y = -Hb * t
        xc = tip_dx * t ** 1.5
        z1 = (r.random() - 0.5) * L * 0.06 * (1 - t); z2 = (r.random() - 0.5) * L * 0.06 * (1 - t)
        left.append((xc - w + z1, y)); right.append((xc + w + z2, y))
    left[0] = (-L, -round_top); right[0] = (L, -round_top)
    top = [(-L + round_top * 4, 0.0), (L - round_top * 4, 0.0)] if round_top else []
    poly = (top[:1] + left + right[::-1] + top[1:]) if top else (left + right[::-1])
    terre = [lit(p, q, 'face') for q in p['terre']]
    mk = c.poly(poly, terre[0], grain=0.10)
    # strates (limites déchirées)
    bounds = [band0, Hb * 0.30, Hb * 0.55, Hb * 0.80]
    cols = [lit(p, top_col or TOPS[0], 'face') * 0.62, terre[1], terre[2], terre[3]]
    for j, (yb, col) in enumerate(zip(bounds, cols)):
        if j == 0:
            wav = [(-L * 1.2, -yb)] + [(x, -yb - 2.5 * math.sin(x * 0.07 + j) - 1.5 * r.random()) for x in np.linspace(-L, L, 40)] + [(L * 1.2, -yb)]
            band = [(-L * 1.2, 2.0)] + [(L * 1.2, 2.0)] + wav[::-1]
        else:
            wav = [(x, -yb + 6 * math.sin(x * 0.045 + j * 2.0) + 4 * (r.random() - 0.5)) for x in np.linspace(-L * 1.2, L * 1.2, 46)]
            band = wav + [(L * 1.2, -Hb * 1.3), (-L * 1.2, -Hb * 1.3)]
        bm = c.poly(band, col, mode='atop', grain=0.10)
        if j == 2: c.hatch(bm, pc, a=0.22, ang=90.0, gap=3.5 * c.k, w=1.0, seed=seed + 5)      # carton ondulé
        if j >= 1: c.pencil(wav if j else wav[1:-1], pc, 1.0, 0.45, seed=seed + 20 + j, wob=0.4, over=0, step=10)
    if riche:      # gros plan : feuilles fines dans chaque strate, bouts de papier pris dedans, racines de papier
        for j in range(60):
            y = -r.uniform(band0 + 3, Hb * 0.8)
            x0 = r.uniform(-L, L * 0.6); ln = r.uniform(40, 160)
            c.pencil([(x, y + 1.6 * math.sin(x * 0.06 + j)) for x in np.linspace(x0, x0 + ln, 8)], pc, 1.0, 0.22, seed=seed + 600 + j, wob=0.3, over=0)
        for j in range(22):
            x, y = r.uniform(-L * 0.9, L * 0.9), -r.uniform(band0 + 8, Hb * 0.7)
            w_, h_ = r.uniform(5, 12), r.uniform(2.5, 5)
            a = r.uniform(-0.4, 0.4)
            q4 = [(x + math.cos(a) * dx - math.sin(a) * dy, y + math.sin(a) * dx + math.cos(a) * dy) for dx, dy in ((-w_, -h_), (w_, -h_), (w_, h_), (-w_, h_))]
            c.poly(q4, lit(p, ['#d8a670', '#a87048', '#c08a5c', '#8a5a40', '#e0b888'][int(r.integers(0, 5))], 'face') * 0.95, mode='atop', grain=0.06)
            c.pencil(q4, pc, 1.0, 0.3, closed=True, seed=seed + 700 + j, wob=0.2)
        for j in range(9):
            x = r.uniform(-L * 0.8, L * 0.8); y = -band0 - 2
            pts_ = [(x, y)]
            for k_ in range(5): pts_.append((pts_[-1][0] + r.uniform(-9, 9), pts_[-1][1] - r.uniform(8, 16)))
            c.pencil(pts_, lit(p, '#6a4630', 'face'), 2.2, 0.7, seed=seed + 800 + j, wob=0.4, over=0)
    c.vgrad(-Hb, 0, 0.55, 1.0)
    # bandelettes de papier qui pendent + scotch
    for i in range(int(3 + L / 120)):
        t = r.uniform(0.15, 0.8)
        side = -1 if r.random() < 0.5 else 1
        pt = (left if side < 0 else right)[int(t * n)]
        x0, y0 = pt[0] - side * 6, pt[1] + 4
        ln = r.uniform(18, 45) * (L / 300) ** 0.5
        wd = r.uniform(4, 8)
        strip = [(x0 - wd / 2, y0), (x0 + wd / 2, y0), (x0 + wd * 0.2 + side * 3, y0 - ln), (x0 - wd * 0.3 + side * 3, y0 - ln * 0.92)]
        sm = c.poly(strip, terre[int(r.integers(0, 4))] * 0.95, grain=0.08)
        c.pencil(strip, pc, 1.0, 0.5, closed=True, seed=seed + 40 + i, wob=0.3)
    # la pointe s'effrite en pixels (carrés effacés au bord, carrés détachés)
    q = max(3.0, L / 60)
    for i in range(int(14 + L / 25)):
        t = r.uniform(0.55, 1.0)
        side = -1 if r.random() < 0.5 else 1
        pt = (left if side < 0 else right)[min(n, int(t * n))]
        X, Y = pt[0] - side * r.uniform(0, q), pt[1] + r.uniform(-q, q)
        c.comp(c.mask_poly(c.TP([(X - q / 2, Y - q / 2), (X + q / 2, Y - q / 2), (X + q / 2, Y + q / 2), (X - q / 2, Y + q / 2)])), np.zeros(3, F32), 1.0, 'erase')
    tipx, tipy = tip_dx, -Hb
    for i in range(int(10 + L / 30)):
        X = tipx + r.normal(0, L * 0.12); Y = tipy - r.uniform(0, Hb * 0.35) + Hb * 0.12
        qq = q * r.uniform(0.6, 1.2)
        sq = [(X, Y), (X + qq, Y), (X + qq, Y + qq), (X, Y + qq)]
        if r.random() < 0.6: c.poly(sq, terre[int(r.integers(1, 4))] * 0.9, grain=0.0)
        else: c.poly(sq, C(p['glow']) * 0.9, grain=0.0)
    c.pencil(poly, pc, 1.5, 0.75, closed=True, seed=seed + 1, wob=0.6)
    c.rim(p['rim'], p['rim_k'] * 0.55, w=2.5, side=(0.0, -1.0))           # lueur des données par en dessous
    c.rim(p['rim2'], p['rim_k'] * 0.35, w=2.0, side=(-1.0, 0.0))
    if fibre:                 # fil de données qui pend sous la pointe
        S = 8
        m = np.zeros((c.h, c.w), np.uint8)
        a0 = c.T(tipx, tipy + 4); a1 = c.T(tipx + r.uniform(-8, 8), tipy - Hb * 0.85 * fibre)
        cv2.line(m, (int(a0[0] * S), int(a0[1] * S)), (int(a1[0] * S), int(a1[1] * S)), 255, max(1, int(1.2 * c.k)), cv2.LINE_AA, 3)
        mf = m.astype(F32) / 255.0
        rows = (np.arange(c.h, dtype=F32)[:, None] - a0[1]) / max(1.0, a1[1] - a0[1])
        fade = np.clip(1 - rows, 0, 1) ** 1.5
        g = (mf + cv2.GaussianBlur(mf, (0, 0), 2.5 * c.k) * 3.0) * fade
        c.P += C(p['glow'])[None, None, :] * (g * 0.8)[..., None]
        bulb = np.zeros((c.h, c.w), F32)
        cv2.circle(bulb, (int(a0[0]), int(a0[1])), max(2, int(5 * c.k)), 1.0, -1, cv2.LINE_AA)
        c.P += C(p['tip'])[None, None, :] * cv2.GaussianBlur(bulb, (0, 0), 3 * c.k)[..., None] * 1.6
    return mk


def _plateau(c, p, L, ry, top_col, seed, tufts=True):
    """dessus de l'île (disque de papier vu un peu d'en haut) + épaisseur"""
    pc = C(p['pencil'])
    r = rng(seed)
    c.ellipse(0, -7, L, ry, lit(p, top_col, 'face') * 0.62, grain=0.06)
    mk = c.ellipse(0, 0, L, ry, lit(p, top_col, 'face_top'), grain=0.08)
    c.hatch(mk, pc, a=0.10, ang=20.0, gap=6.0 * c.k, seed=seed + 2)
    c.ellipse(0, ry * 0.15, L * 0.8, ry * 0.6, lit(p, top_col, 'face_top') * 1.06, a=0.5, mode='atop', grain=0.0)
    pts = [(math.cos(t) * L, math.sin(t) * ry) for t in np.linspace(0, 2 * math.pi, 60)]
    c.pencil(pts, pc, 1.3, 0.7, closed=True, seed=seed + 3, wob=0.5)
    if tufts:
        for i in range(int(L / 14)):
            t = r.uniform(math.pi * 1.05, math.pi * 1.95)
            x, y = math.cos(t) * L * 0.97, math.sin(t) * ry * 0.97
            h = r.uniform(4, 9)
            tri = [(x - 3, y), (x + 3, y), (x + r.uniform(-2, 2), y + h)]
            c.poly(tri, lit(p, top_col, 'face_top') * 0.8, grain=0.0)
            c.pencil(tri, pc, 0.9, 0.4, closed=True, seed=seed + 50 + i, wob=0.2, over=0)
    return mk


def _batiment(c, p, x0, x1, yb, h, roof='croupe', rh=30.0, floors=1, wwin=12.0, seed=0, lit_k=1.0, door=True, ear=True):
    pc = C(p['pencil'])
    _roof(c, p, x0, x1, yb + h, yb + h + rh, roof, pleats=8.0, seed=seed, inset=rh * 1.1)
    col = lit(p, p['paper'], 'face')
    mk = c.rect(x0, yb, x1, yb + h, col, grain=0.05)
    c.shadow(mk, pc, 0.25, dx=-2.0, dy=-1.0, blur=2.5, mode='under')
    ys = np.arange(yb + 7.0, yb + h, 7.0)
    for y in ys:
        c.pencil([(x0, y), (x1, y)], C(p['ruled']), max(1.0, 0.4 * c.k) / c.lw, 0.28, seed=int(y * 7 + x0), wob=0.1, over=0, step=30)
    c.rect(x0, yb, x1, yb + 6, lit(p, p['card'], 'face'), mode='atop', grain=0.08)
    fh = (h - 12) / floors
    for f in range(floors):
        y0 = yb + 9 + f * fh
        _windows_row(c, p, x0 + 6, x1 - 6, y0, y0 + fh * 0.6, wwin, wwin * 0.7, seed + 10 + f, p['lit_frac'] * lit_k, arch=(roof == 'arche'))
    if door:
        dx = (x0 + x1) / 2
        dw = min(9.0, (x1 - x0) * 0.12)
        c.rect(dx - dw, yb, dx + dw, yb + min(26.0, h * 0.42), lit(p, p['card2'], 'face'), grain=0.08)
        c.pencil_rect(dx - dw, yb, dx + dw, yb + min(26.0, h * 0.42), pc, 1.1, 0.6, seed=seed + 5)
    c.pencil_rect(x0, yb, x1, yb + h, pc, 1.4, 0.75, seed=seed + 7)
    if ear: _dogear(c, p, x1, yb + h, min(10.0, h * 0.18), side=1)
    return mk


KINDS = ('ecole', 'maisons', 'gym', 'tours', 'parc', 'rocher')
ILE_L = {'ecole': 300.0, 'maisons': 280.0, 'gym': 300.0, 'tours': 260.0, 'parc': 290.0, 'rocher': 190.0}


def paint_ile(p, seed, kind):
    L = ILE_L[kind]; Hb = L * 0.95; ry = L * 0.18
    c = Card(-L - 30, L + 30, -Hb * 1.95, 260, 0.9, lw=1.6, la=1.2)
    top = TOPS[KINDS.index(kind) % len(TOPS)]
    _earth(c, p, L, Hb, seed, tip_dx=L * 0.12 * (1 if seed % 2 else -1), top_col=top)
    _plateau(c, p, L, ry, top, seed + 3)
    yb = ry * 0.22
    if kind == 'ecole':
        _batiment(c, p, -120, 110, yb, 72, 'croupe', 28, 2, 11, seed + 100)
        c.rect(-20, yb + 72, 20, yb + 128, lit(p, p['paper'], 'face'), grain=0.05)
        c.pencil_rect(-20, yb + 72, 20, yb + 128, C(p['pencil']), 1.3, 0.7, seed=seed + 7)
        c.ellipse(0, yb + 108, 11, 11, C(p['win_lit']) * 1.05, grain=0.0)
        c.pencil([(0, yb + 108), (0, yb + 116)], C(p['pencil']), 1.1, 0.7, seed=seed + 8, over=0)
        c.pencil([(0, yb + 108), (6, yb + 108)], C(p['pencil']), 1.1, 0.7, seed=seed + 9, over=0)
        _roof(c, p, -24, 24, yb + 128, yb + 152, 'pignon', pleats=7.0, seed=seed + 11)
        _tree(c, p, 190.0, 90.0, 'rond', seed + 13, 1.0)
    elif kind == 'maisons':
        _batiment(c, p, -170, -50, yb, 58, 'pignon', 42, 1, 13, seed + 100)
        _batiment(c, p, 20, 150, yb + 6, 74, 'pignon', 46, 2, 12, seed + 200)
        _tree(c, p, -12.0, 80.0, 'cypres', seed + 13)
        _tree(c, p, 205.0, 66.0, 'rond', seed + 14)
    elif kind == 'gym':
        _batiment(c, p, -150, 120, yb, 56, 'arche', 52, 1, 18, seed + 100)
        _tree(c, p, -215.0, 92.0, 'sapin', seed + 13)
        _tree(c, p, 180.0, 70.0, 'rond', seed + 14)
    elif kind == 'tours':
        _batiment(c, p, -110, -40, yb, 150, 'pignon', 32, 4, 10, seed + 100, door=False)
        _batiment(c, p, 10, 90, yb, 190, 'croupe', 26, 5, 10, seed + 200)
        c.rect(-40, yb + 96, 10, yb + 106, lit(p, p['card'], 'face'), grain=0.06)
        c.pencil_rect(-40, yb + 96, 10, yb + 106, C(p['pencil']), 1.0, 0.6, seed=seed + 21)
        _tree(c, p, 160.0, 70.0, 'cypres', seed + 13)
    elif kind == 'parc':
        for i, (x, k, h) in enumerate(((-190, 'rond', 96), (-80, 'sapin', 120), (60, 'rond', 104), (175, 'cypres', 110))):
            _tree(c, p, float(x), float(h), k, seed + 20 + i)
        c.ellipse(0, yb - 4, 34, 9, lit(p, '#9cc0f0', 'face_top'), grain=0.0)
        c.ellipse(0, yb - 4, 22, 5, C(p['glow']) * 0.9, grain=0.0)
        c.pencil([(math.cos(t) * 34, yb - 4 + math.sin(t) * 9) for t in np.linspace(0, 2 * math.pi, 30)], C(p['pencil']), 1.2, 0.6, closed=True, seed=seed + 31)
    else:   # rocher : une cabane
        _batiment(c, p, -46, 46, yb, 48, 'pignon', 30, 1, 12, seed + 100, ear=False)
        _tree(c, p, 105.0, 64.0, 'rond', seed + 13)
    c.rim(p['rim'], p['rim_k'] * 0.7, w=2.5, side=(0.0, 1.0))
    return c


# ------------------------------------------------------------------ l'île des héros (« Les Potes du Lycée ») en 3D : dessus, terre, école, arbres
HERO = dict(L=322.0, d0=-110.0, dcut=-30.0, d1=172.0, ecole_d=112.0, arbres_d=70.0, Hb=300.0)
HERO_TOP = '#8fd07a'


def paint_heros_dessus(p, seed):
    L, d0, d1 = HERO['L'], HERO['d0'], HERO['d1']
    c = Card(-L - 8, L + 8, d0 - 2, d1 + 4, 2.0, lw=1.0)       # axe vertical de la texture = profondeur d (haut = fond)
    pc = C(p['pencil'])
    r = rng(seed)
    rf, rb = 40.0, 110.0
    pts = []
    for t in np.linspace(-math.pi / 2, 0, 10): pts.append((L - rf + math.cos(t) * rf, d0 + rf + math.sin(t) * rf))
    for t in np.linspace(0, math.pi / 2, 14): pts.append((L - rb + math.cos(t) * rb, d1 - rb + math.sin(t) * rb))
    for t in np.linspace(math.pi / 2, math.pi, 14): pts.append((-L + rb + math.cos(t) * rb, d1 - rb + math.sin(t) * rb))
    for t in np.linspace(math.pi, 1.5 * math.pi, 10): pts.append((-L + rf + math.cos(t) * rf, d0 + rf + math.sin(t) * rf))
    pts = [(x + r.uniform(-2, 2), y + r.uniform(-1.5, 1.5)) for (x, y) in pts]
    base = lit(p, HERO_TOP, 'face_top')
    mk = c.poly(pts, base, grain=0.10)
    # morceaux de papier vert collés (patchwork) + hachures
    for i in range(26):
        x, y = r.uniform(-L, L), r.uniform(d0, d1)
        w, h = r.uniform(30, 80), r.uniform(14, 36)
        a = r.uniform(-0.5, 0.5)
        cs, sn = math.cos(a), math.sin(a)
        q = [(x + cs * dx - sn * dy, y + sn * dx + cs * dy) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
        c.poly(q, base * r.uniform(0.9, 1.08), a=0.6, mode='atop', grain=0.06)
    c.hatch(mk, pc, a=0.08, ang=15.0, gap=7.0, seed=seed + 3)
    # allée de papier crème jusqu'à la porte de l'école
    al = [(-26 + r.uniform(-2, 2), y) for y in np.linspace(d0, HERO['ecole_d'] - 4, 12)] + [(26 + r.uniform(-2, 2), y) for y in np.linspace(HERO['ecole_d'] - 4, d0, 12)]
    am = c.poly(al, lit(p, '#efe2c4', 'face_top'), mode='atop', grain=0.08)
    for y in np.arange(d0 + 12, HERO['ecole_d'] - 6, 16):
        c.pencil([(-24, y), (24, y + r.uniform(-1, 1))], pc, 1.0, 0.25, seed=int(y) + 900, wob=0.3, over=0)
    c.pencil(al[:12], pc, 1.0, 0.45, seed=seed + 5, wob=0.4, over=0); c.pencil(al[12:], pc, 1.0, 0.45, seed=seed + 6, wob=0.4, over=0)
    # ombres douces au pied de l'école et des arbres
    c.shadow(c.mask_poly(c.TP([(-178, HERO['ecole_d'] - 2), (178, HERO['ecole_d'] - 2), (178, HERO['ecole_d'] + 4), (-178, HERO['ecole_d'] + 4)])), pc, 0.28, dx=0, dy=-4, blur=4, mode='atop')
    for x in (-285.0, -228.0, 282.0):
        c.ellipse(x, HERO['arbres_d'] - 3, 26, 7, pc, a=0.22, mode='atop', grain=0.0)
    # fleurs de papier et brins d'herbe au crayon
    for i in range(70):
        x, y = r.uniform(-L + 20, L - 20), r.uniform(d0 + 4, d1 - 8)
        if abs(x) < 34 and y < HERO['ecole_d']: continue
        if r.random() < 0.3:
            c.ellipse(x, y, 2.6, 1.6, C(['#ffd0e0', '#fff0a0', '#ffffff', '#c8d8ff'][int(r.integers(0, 4))]) * C(p['face_top']) / 255.0, mode='atop', grain=0.0)
        else:
            c.pencil([(x, y), (x + r.uniform(-2, 2), y + 4)], pc, 1.0, 0.3, seed=i + 77, wob=0.1, over=0)
    c.pencil(pts, pc, 1.6, 0.75, closed=True, seed=seed + 1, wob=0.5)
    return c


def paint_heros_terre(p, seed):
    L, Hb = HERO['L'], HERO['Hb']
    c = Card(-L - 30, L + 30, -Hb * 1.9, 4, 2.0, lw=1.2)
    _earth(c, p, L, Hb, seed, tip_dx=-30.0, top_col=HERO_TOP, band0=11.0, round_top=10.0, riche=True)
    return c


def paint_heros_ecole(p, seed):
    c = Card(-205, 205, -6, 242, 2.0, lw=1.0)
    pc = C(p['pencil'])
    _batiment(c, p, -172, 172, 0, 118, 'croupe', 38, 2, 15, seed, door=False)
    # tour de l'horloge au centre
    c.rect(-28, 118, 28, 206, lit(p, p['paper'], 'face'), grain=0.05)
    for y in np.arange(124, 206, 7.0):
        c.pencil([(-28, y), (28, y)], C(p['ruled']), 0.8, 0.28, seed=int(y), wob=0.1, over=0, step=30)
    c.pencil_rect(-28, 118, 28, 206, pc, 1.4, 0.75, seed=seed + 3)
    c.ellipse(0, 178, 17, 17, C(p['win_lit']) * 1.05, grain=0.0)
    gl = np.zeros((c.h, c.w), F32)
    X, Y = c.T(0, 178); cv2.circle(gl, (int(X), int(Y)), int(17 * c.k), 1.0, -1, cv2.LINE_AA)
    c.P += C(p['win_lit'])[None, None, :] * cv2.GaussianBlur(gl, (0, 0), 10)[..., None] * 0.5 * p['bokeh']
    c.pencil([(math.cos(t) * 17, 178 + math.sin(t) * 17) for t in np.linspace(0, 2 * math.pi, 30)], pc, 1.4, 0.8, closed=True, seed=seed + 4)
    c.pencil([(0, 178), (0, 190)], pc, 1.6, 0.85, seed=seed + 5, over=0)
    c.pencil([(0, 178), (8, 172)], pc, 1.6, 0.85, seed=seed + 6, over=0)
    _roof(c, p, -32, 32, 206, 238, 'pignon', pleats=7.0, seed=seed + 7)
    # porte + bandeau « LES POTES DU LYCÉE »
    c.rect(-16, 0, 16, 40, lit(p, p['card2'], 'face'), grain=0.08)
    c.pencil_rect(-16, 0, 16, 40, pc, 1.2, 0.7, seed=seed + 8)
    c.pencil([(0, 0), (0, 40)], pc, 1.0, 0.5, seed=seed + 9, over=0)
    txt = 'LES POTES DU LYCÉE'
    tw = _texte_w(txt, 10.0)
    bw = tw / 2 + 10
    c.poly([(-bw, 46), (bw, 46), (bw + 6, 53.5), (bw, 61), (-bw, 61), (-bw - 6, 53.5)], lit(p, p['fascia'], 'face'), grain=0.06)
    c.pencil([(-bw, 46), (bw, 46), (bw + 6, 53.5), (bw, 61), (-bw, 61), (-bw - 6, 53.5)], pc, 1.2, 0.7, closed=True, seed=seed + 10)
    _texte(c, txt, 0, 53.6, 10.0, lit(p, '#fff6e6', 'face'))
    c.rim(p['rim'], p['rim_k'] * 0.6, w=2.0, side=(0.0, 1.0))
    return c


def paint_heros_arbres(p, seed):
    c = Card(-345, 345, -6, 175, 2.0, lw=1.0)
    _tree(c, p, -285.0, 140.0, 'rond', seed + 1)
    _tree(c, p, -228.0, 98.0, 'sapin', seed + 2)
    _tree(c, p, 282.0, 128.0, 'rond', seed + 3)
    pc = C(p['pencil'])
    # mât + fanion de papier
    c.rect(222, 0, 225.5, 118, lit(p, p['card2'], 'face'), grain=0.04)
    c.pencil_rect(222, 0, 225.5, 118, pc, 1.0, 0.6, seed=seed + 5)
    fl = [(225.5, 116), (262, 108), (225.5, 99)]
    c.poly(fl, lit(p, '#ff9a5a', 'face'), grain=0.05)
    c.pencil(fl, pc, 1.1, 0.7, closed=True, seed=seed + 6)
    c.rim(p['rim'], p['rim_k'] * 0.6, w=2.0, side=(0.0, 1.0))
    return c


def heros_cards(dx=0.0, dd=0.0, dy=0.0):
    L = HERO['L']
    return [
        dict(t='heros_dessus', k='top', x0=-L - 8 + dx, x1=L + 8 + dx, d0=HERO['dcut'] + dd, d1=HERO['d1'] + 4 + dd, y=dy, dsort=8.0 + dd, heros=1),
        dict(t='heros_dessus_av', k='top', x0=-L - 8 + dx, x1=L + 8 + dx, d0=HERO['d0'] - 2 + dd, d1=HERO['dcut'] + dd, y=dy, dsort=-70.0 + dd, heros=1),
        dict(t='heros_ecole', k='front', x0=-205 + dx, x1=205 + dx, y0=-6 + dy, y1=242 + dy, d=HERO['ecole_d'] + dd, heros=1),
        dict(t='heros_arbres', k='front', x0=-345 + dx, x1=345 + dx, y0=-6 + dy, y1=175 + dy, d=HERO['arbres_d'] + dd, heros=1),
        dict(t='heros_terre', k='front', x0=-L - 30 + dx, x1=L + 30 + dx, y0=-HERO['Hb'] * 1.9 + dy, y1=4 + dy, d=HERO['d0'] + dd, heros=1),
    ]


HERO_LARGE = dict(dx=0.0, dd=900.0, dy=0.0)


# ------------------------------------------------------------------ fragments (premier plan du cyberespace)
def paint_frag(p, seed, kind):
    if kind == 'cube':
        c = Card(-14, 14, -14, 14, 6.0, lw=1.0)
        c.rect(-9, -9, 9, 9, C(p['glow']) * 0.75, grain=0.0)
        c.rect(-9, 3, 9, 9, C(p['node']) * 0.9, mode='atop', grain=0.0)
        c.pencil_rect(-9, -9, 9, 9, C(p['pencil']), 1.2, 0.8, seed=seed)
        gl = cv2.GaussianBlur(c.A, (0, 0), 12) * 0.9
        c.P += C(p['glow'])[None, None, :] * gl[..., None]
        return c
    c = Card(-30, 30, -22, 22, 5.0, lw=1.0)       # morceau de papier déchiré
    r = rng(seed)
    pts = [(-26 + r.uniform(-2, 2), -16), (24, -18 + r.uniform(-3, 3)), (27, 14), (-4, 19), (-24, 12)]
    mk = c.poly(pts, lit(p, p['paper'], 'face'), grain=0.06)
    for y in np.arange(-12, 16, 6.0):
        c.pencil([(-24, y), (24, y)], C(p['ruled']), 1.0, 0.35, seed=int(y) + seed, wob=0.1, over=0)
    c.pencil(pts, C(p['pencil']), 1.3, 0.7, closed=True, seed=seed + 1)
    c.rim(p['rim'], 0.8, w=1.5, side=(0.0, 1.0))
    return c


# ------------------------------------------------------------------ placement des îles
def iles_place(vue):
    """[(texture, x, y, d, échelle)] : îles réparties pour remplir le cadre de la caméra de référence de la vue"""
    r = rng(808 if vue == 'large' else 909)
    out = []
    if vue == 'large':
        tiers = [(480.0, 3), (1400.0, 8), (2300.0, 12), (3600.0, 16), (5600.0, 22), (9000.0, 28), (14500.0, 34)]
        hc = LREF[1]
    else:
        tiers = [(700.0, 2), (1500.0, 4), (2800.0, 6), (5200.0, 8), (9000.0, 10), (14500.0, 12)]
        hc = 30.0
    for ti, (d, n) in enumerate(tiers):
        s = _sref(vue, d)
        ul, vl = ((3.4, 2.0) if vue == 'large' else (2.4, 1.0))
        cols = int(math.ceil(math.sqrt(n * ul / vl))); rows = int(math.ceil(n / cols)) + 1
        cells = [(i, j) for i in range(cols) for j in range(rows)]
        r.shuffle(cells)
        for (i, j) in cells[:n]:
            u = -ul + 2 * ul * (i + r.random()) / cols
            v = -vl + 2 * vl * (j + r.random()) / rows
            if vue == 'ile' and d < 2000 and abs(u) < 0.9 and v > -0.1: continue      # dégage le haut de l'école
            if vue == 'large' and d < 1600 and abs(u) < 0.75 and abs(v) < 0.6: continue  # dégage l'île des héros
            x, y = u * 960 / s, hc - v * 540 / s
            sc = (0.75 + d / 16000.0) * r.uniform(0.75, 1.25)
            kind = KINDS[int(r.integers(0, len(KINDS)))]
            mir = r.random() < 0.5
            out.append((f'ile_{kind}' + ('_m' if mir else ''), float(x), float(y), float(d), float(sc)))
    return out


def scene_cyber(vue, sans_ile=False):
    cards = [dict(t='vide', k='front', x0=VIDE['x0'], x1=VIDE['x1'], y0=VIDE['y0'], y1=VIDE['y1'], d=VIDE['d'], sky=True)]
    cards.append(dict(t='archipel', k='front', x0=ARCH['x0'], x1=ARCH['x1'], y0=ARCH['y0'], y1=ARCH['y1'], d=ARCH['d']))
    for i, pl in enumerate(LIGNES):
        cards.append(dict(t=f'lignes{i}', k='front', d=pl['d'], **_LBOX[i]))
    for (t, x, y, d, sc) in iles_place(vue):
        kind = t.split('_')[1]
        L = ILE_L[kind]; Hb = L * 0.95
        x0, x1, y0, y1 = -L - 30, L + 30, -Hb * 1.95, 260
        cards.append(dict(t=t, k='front', x0=x + x0 * sc, x1=x + x1 * sc, y0=y + y0 * sc, y1=y + y1 * sc, d=d))
    if not sans_ile:
        cards += heros_cards(**(HERO_LARGE if vue == 'large' else dict(dx=0.0, dd=0.0, dy=0.0)))
    return cards


def _lbox():
    out = []
    for pl in LIGNES:
        xs = [x for l in pl['lines'] for (x, y) in l['pts']]; ys = [y for l in pl['lines'] for (x, y) in l['pts']]
        pad = 60.0 / pl['k']
        k = pl['k']
        x0, y1 = min(xs) - pad, max(ys) + pad
        w = max(2, int(round((max(xs) + pad - x0) * k))); h = max(2, int(round((y1 - (min(ys) - pad)) * k)))
        out.append(dict(x0=x0, x1=x0 + w / k, y0=y1 - h / k, y1=y1))
    return out


_LBOX = _lbox()


# ================================================================== D8 LA CORBEILLE
BORD_X = 240.0                          # bord droit du radeau (celui qui s'effrite)
RADEAU = dict(x0=-1500.0, x1=BORD_X, d0=-250.0, dcut=-40.0, dm=150.0, d1=520.0, ep=170.0)
BORD = dict(x=BORD_X, y=0.0, d=0.0)     # point d'accroche : mains à (BORD_X + 2, 0), corps qui pend à droite, a.shadow = False


def paint_radeau_dessus(p, seed, part):
    R = RADEAU
    d0, d1 = (R['d0'], R['dm']) if part == 'pres' else (R['dm'] - 2, R['d1'])
    k = 2.0 if part == 'pres' else 0.8
    c = Card(R['x0'] - 10, R['x1'] + 30, d0 - 2, d1 + 2, k, lw=1.0 if part == 'pres' else 2.2, la=1.0 if part == 'pres' else 1.3)
    pc = C(p['pencil'])
    r = rng(seed + (0 if part == 'pres' else 500))
    # contour : bord gauche déchiré, bord droit en escalier de pixels
    q = 9.0
    pts = []
    for d in np.arange(d0, d1 + 0.1, q):
        rr = rng(int(d * 13) + 7)
        step = q * int(rr.integers(0, 3)) * (1.0 if d > 0 else 0.4)
        pts.append((R['x1'] - step, d)); pts.append((R['x1'] - step, d + q))
    pts += [(R['x0'] + 30 + r.uniform(-14, 14), y) for y in np.linspace(d1, d0, 18)]
    base = lit(p, p['sol'][0], 'face_top')
    mk = c.poly(pts, base, grain=0.10)
    # mosaïque de papiers déchirés (couleurs pastel, peu saturées : les persos se détachent)
    n = 220 if part == 'pres' else 160
    for i in range(n):
        x, y = r.uniform(R['x0'], R['x1']), r.uniform(d0, d1)
        w, h = r.uniform(18, 70), r.uniform(10, 40) * (1.0 if part == 'pres' else 2.2)
        a = r.uniform(-0.6, 0.6)
        cs, sn = math.cos(a), math.sin(a)
        qd = [(x + cs * dx - sn * dy * 0.6 + r.uniform(-3, 3), y + sn * dx * 0.6 + cs * dy) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
        col = lit(p, p['sol'][int(r.integers(0, len(p['sol'])))], 'face_top') * r.uniform(0.94, 1.04)
        pm = c.poly(qd, col, mode='atop', grain=0.07)
        if r.random() < 0.35:
            for yy in np.linspace(y - h * 0.6, y + h * 0.6, 4):
                c.pencil([(x - w * 0.8, yy), (x + w * 0.8, yy)], C(p['ruled']), 1.0, 0.18, seed=i * 5 + int(yy), wob=0.2, over=0)
        if r.random() < 0.5: c.pencil(qd, pc, 1.0, 0.22, closed=True, seed=i + 3000, wob=0.4)
    c.hatch(mk, pc, a=0.05, ang=30.0, gap=8.0 * c.k, seed=seed + 9)
    if part == 'pres':      # petits autocollants (émojis à plat), scotch, câble
        for i in range(16):
            x, y = r.uniform(R['x0'] + 60, R['x1'] - 40), r.uniform(d0 + 10, d1 - 10)
            if -420 < x < 160 and -40 < y < 60: continue
            col = ['#ffd84a', '#ff9ab8', '#9fd8ff', '#b8f0a0'][int(r.integers(0, 4))]
            c.ellipse(x, y, 7, 4.5, lit(p, col, 'face_top'), mode='atop', grain=0.0)
            c.pencil([(x + math.cos(t) * 7, y + math.sin(t) * 4.5) for t in np.linspace(0, 6.3, 18)], pc, 1.0, 0.4, closed=True, seed=i + 40)
        for i in range(10):
            x, y = r.uniform(R['x0'] + 40, R['x1'] - 30), r.uniform(d0 + 6, d1 - 6)
            c.rect(x - 9, y - 3, x + 9, y + 3, C('#fff8d8') * C(p['face_top']) / 255.0, a=0.55, mode='atop', grain=0.0)
    else:
        c.vgrad(R['dm'], R['d1'], 1.0, 0.9)
    # pixels manquants près du bord droit
    for i in range(40 if part == 'pres' else 30):
        y = r.uniform(d0, d1); x = R['x1'] - r.uniform(0, 70) ** 1.2
        s = r.uniform(5, 10)
        c.comp(c.mask_poly(c.TP([(x - s, y - s), (x + s, y - s), (x + s, y + s), (x - s, y + s)])), np.zeros(3, F32), 1.0, 'erase')
    c.pencil(pts[:-18], pc, 1.4, 0.6, closed=False, seed=seed + 1, wob=0.2, over=0)
    c.pencil(pts[-18:], pc, 1.4, 0.7, closed=False, seed=seed + 2, wob=0.6, over=0)
    return c


def paint_radeau_face(p, seed, side=False):
    """tranche du radeau (papier feuilleté : une rame de feuilles de couleur vue par la tranche). side=True : la tranche
    du bord droit (x = BORD_X), colonnes = profondeur."""
    R = R_ = RADEAU
    ep = R['ep']
    if side: c = Card(R['d0'] - 4, R['d1'] + 4, -ep * 1.35, 4, 1.2, lw=1.6)
    else: c = Card(R['x0'] - 10, R['x1'] + 4, -ep * 1.35, 4, 2.0, lw=1.0)
    pc = C(p['pencil'])
    r = rng(seed + (77 if side else 0))
    a0, a1 = c.x0 + 6, c.x1 - 4
    bot = []
    for x in np.linspace(a1, a0, 60):
        bot.append((x, -ep + 18 * math.sin(x * 0.013 + 1) + r.uniform(-14, 6)))
    pts = [(a0, 0), (a1, 0)] + bot
    mk = c.poly(pts, lit(p, p['strates'][0], 'face'), grain=0.08)
    y = -2.0
    i = 0
    while y > -ep * 1.3:
        th = r.uniform(4, 14)
        col = lit(p, p['strates'][int(r.integers(0, len(p['strates'])))], 'face')
        wav = [(x, y + 2.2 * math.sin(x * 0.03 + i) + r.uniform(-1, 1)) for x in np.linspace(a0 - 10, a1 + 10, 50)]
        band = wav + [(a1 + 10, y - th), (a0 - 10, y - th)]
        c.poly(band, col, mode='atop', grain=0.06)
        c.pencil(wav, pc, 1.0, 0.25, seed=seed + i, wob=0.3, over=0, step=14)
        y -= th; i += 1
    c.vgrad(-ep, 0, 0.62, 1.0)
    # bandelettes qui pendent et pixels qui se détachent en dessous
    for j in range(int((a1 - a0) / 90)):
        x = r.uniform(a0 + 20, a1 - 20)
        yb = -ep + 18 * math.sin(x * 0.013 + 1) - 6
        ln = r.uniform(20, 60)
        st = [(x - 4, yb + 8), (x + 4, yb + 8), (x + 2 + r.uniform(-4, 4), yb - ln), (x - 3, yb - ln * 0.9)]
        c.poly(st, lit(p, p['strates'][int(r.integers(0, 7))], 'face') * 0.92, grain=0.05)
        c.pencil(st, pc, 1.0, 0.45, closed=True, seed=seed + 300 + j, wob=0.3)
    for j in range(int((a1 - a0) / 9)):
        x = r.uniform(a0, a1); yb = -ep + 18 * math.sin(x * 0.013 + 1) - r.uniform(4, 60) ** 1.05
        s = r.uniform(3, 7)
        c.rect(x, yb, x + s, yb + s, lit(p, p['strates'][int(r.integers(0, 7))], 'face') * 0.9, a=0.95, grain=0.0)
    if not side:          # escalier de pixels au bout droit (le bord qui s'effrite)
        for j in range(26):
            yy = -r.uniform(0, ep); s = r.uniform(6, 12)
            x = a1 - r.uniform(0, 40)
            c.comp(c.mask_poly(c.TP([(x - s, yy - s), (x + s, yy - s), (x + s, yy + s), (x - s, yy + s)])), np.zeros(3, F32), 1.0, 'erase')
    c.pencil(pts, pc, 1.5, 0.7, closed=True, seed=seed + 1, wob=0.6)
    c.rim(p['rim'], p['rim_k'], w=2.0, side=(0.0, 1.0))
    c.rim(p['rim2'], p['rim_k'] * 0.6, w=3.0, side=(0.0, -1.0))
    return c


# ---- débris : émojis dessinés, mèmes, morceaux de salons, bots…
DEBRIS = ('emoji_rire', 'emoji_crane', 'emoji_coeur', 'emoji_surpris', 'emoji_lunettes', 'emoji_feu', 'meme_chat', 'meme_pov',
          'salon_memes', 'salon_annonces', 'salon_general', 'msg_supprime', 'vieux_bot', 'engrenage', 'role_modo', 'salon_vocal',
          'panneau_salons', 'emoji_rire')


def _face(c, p, R, seed, col='#ffd23c'):
    pc = C(p['pencil'])
    mk = c.ellipse(0, 0, R, R, lit(p, col, 'face'), grain=0.06)
    c.ellipse(-R * 0.25, R * 0.3, R * 0.55, R * 0.4, C('#fff6c0'), a=0.35, mode='atop', grain=0.0)
    c.shadow(mk, pc, 0.25, dx=2, dy=-2, blur=3, mode='under')
    c.pencil([(math.cos(t) * R, math.sin(t) * R) for t in np.linspace(0, 6.3, 40)], pc, 1.6, 0.85, closed=True, seed=seed)
    return mk


def paint_debris(p, seed, kind):
    pc = C(p['pencil'])
    if kind.startswith('emoji'):
        c = Card(-36, 36, -36, 36, 3.0, lw=1.0)
        if kind == 'emoji_coeur':
            pts = [(math.copysign(1, math.sin(t)) * 0 + 16 * math.sin(t) ** 3 * 1.6, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * 1.6 + 2) for t in np.linspace(0, 2 * math.pi, 60)]
            mk = c.poly(pts, lit(p, '#ff5a7a', 'face'), grain=0.06)
            c.shadow(mk, pc, 0.25, dx=2, dy=-2, blur=3, mode='under')
            c.ellipse(-10, 12, 6, 4, C('#ffd0dc'), a=0.7, mode='atop', grain=0.0)
            c.pencil(pts, pc, 1.6, 0.85, closed=True, seed=seed)
        elif kind == 'emoji_feu':
            pts = [(0, 30), (12, 14), (22, 4), (20, -14), (8, -24), (-10, -24), (-21, -12), (-20, 6), (-10, 16), (-6, 6), (-2, 18)]
            mk = c.poly(pts, lit(p, '#ff8a2a', 'face'), grain=0.06)
            c.poly([(0, 12), (9, -2), (8, -16), (-6, -18), (-10, -6), (-4, 2)], lit(p, '#ffd84a', 'face'), grain=0.0)
            c.shadow(mk, pc, 0.25, dx=2, dy=-2, blur=3, mode='under')
            c.pencil(pts, pc, 1.6, 0.85, closed=True, seed=seed)
        elif kind == 'emoji_crane':
            mk = c.poly([(math.cos(t) * 24, 4 + math.sin(t) * 22) for t in np.linspace(-0.6, math.pi + 0.6, 30)] + [(-14, -14), (-12, -24), (12, -24), (14, -14)], lit(p, '#f4f0ea', 'face'), grain=0.06)
            c.shadow(mk, pc, 0.25, dx=2, dy=-2, blur=3, mode='under')
            c.ellipse(-9, 2, 6.5, 7.5, pc, grain=0.0); c.ellipse(9, 2, 6.5, 7.5, pc, grain=0.0)
            c.poly([(0, -5), (3, -11), (-3, -11)], pc, grain=0.0)
            for x in (-7, 0, 7): c.pencil([(x, -16), (x, -23)], pc, 1.3, 0.7, seed=seed + x, over=0)
            c.pencil([(math.cos(t) * 24, 4 + math.sin(t) * 22) for t in np.linspace(-0.6, math.pi + 0.6, 30)] + [(-14, -14), (-12, -24), (12, -24), (14, -14)], pc, 1.6, 0.85, closed=True, seed=seed)
        else:
            _face(c, p, 26, seed)
            if kind == 'emoji_rire':
                for sx in (-1, 1):
                    c.pencil([(sx * 13, 6), (sx * 8, 11), (sx * 3, 6)], pc, 2.2, 0.9, seed=seed + sx, over=0)
                    c.poly([(sx * 15, 4), (sx * 24, -2), (sx * 22, -10), (sx * 16, -4)], lit(p, '#7fc8ff', 'face'), grain=0.0)
                c.poly([(-14, -3), (14, -3), (8, -14), (-8, -14)], C('#7a2a2a'), grain=0.0)
                c.poly([(-8, -10), (8, -10), (5, -14), (-5, -14)], C('#ff7a8a'), grain=0.0)
                c.pencil([(-14, -3), (14, -3), (8, -14), (-8, -14)], pc, 1.4, 0.8, closed=True, seed=seed + 5)
            elif kind == 'emoji_surpris':
                c.ellipse(-9, 7, 3.5, 5, pc, grain=0.0); c.ellipse(9, 7, 3.5, 5, pc, grain=0.0)
                c.ellipse(0, -10, 6, 7.5, C('#7a2a2a'), grain=0.0)
                c.pencil([(-14, 16), (-5, 18)], pc, 1.4, 0.8, seed=seed + 1); c.pencil([(5, 18), (14, 16)], pc, 1.4, 0.8, seed=seed + 2)
            else:   # lunettes
                c.poly([(-22, 10), (-2, 10), (-4, 0), (-18, -1)], pc, grain=0.0)
                c.poly([(2, 10), (22, 10), (18, -1), (4, 0)], pc, grain=0.0)
                c.pencil([(-22, 10), (22, 10)], pc, 2.0, 0.9, seed=seed + 1, over=0)
                c.ellipse(-14, 6, 3, 1.5, C('#9fd8ff'), a=0.8, grain=0.0)
                c.pencil([(-9, -10), (0, -13), (10, -8)], pc, 2.0, 0.9, seed=seed + 2, over=0)
        c.rim(p['rim'], 0.6, w=1.5, side=(0.0, 1.0))
        return c
    if kind.startswith('meme'):
        c = Card(-60, 60, -64, 64, 2.6, lw=1.0)
        r = rng(seed)
        q = [(-54, -58), (54, -57), (55, 58), (-55, 57)]
        mk = c.poly(q, lit(p, '#fbfaf6', 'face'), grain=0.06)
        c.shadow(mk, pc, 0.3, dx=3, dy=-3, blur=4, mode='under')
        c.pencil(q, pc, 1.4, 0.8, closed=True, seed=seed)
        if kind == 'meme_chat':
            hautt, bas = "QUAND T'AS", 'CLIQUÉ PARTOUT'
            c.ellipse(0, 0, 22, 18, lit(p, '#f0a050', 'face'), grain=0.06)
            for sx in (-1, 1):
                c.poly([(sx * 8, 14), (sx * 20, 12), (sx * 18, 28)], lit(p, '#f0a050', 'face'), grain=0.06)
                c.pencil([(sx * 8, 14), (sx * 18, 28), (sx * 20, 12)], pc, 1.3, 0.8, seed=seed + sx)
                c.ellipse(sx * 8, 3, 3.6, 4.6, pc, grain=0.0)
                for k_ in (-1, 1): c.pencil([(sx * 12, -5 + k_ * 2), (sx * 28, -4 + k_ * 5)], pc, 1.0, 0.7, seed=seed + 9 + k_ * sx, over=0)
            c.pencil([(-4, -5), (0, -8), (4, -5)], pc, 1.4, 0.8, seed=seed + 3, over=0)
            c.pencil([(math.cos(t) * 22, math.sin(t) * 18) for t in np.linspace(0, 6.3, 36)], pc, 1.4, 0.8, closed=True, seed=seed + 4)
        else:
            hautt, bas = 'POV :', 'LE SERVEUR A DISPARU'
            c.ellipse(-6, 14, 9, 9, lit(p, '#fbfaf6', 'face'), grain=0.0)
            c.pencil([(-6 + math.cos(t) * 9, 14 + math.sin(t) * 9) for t in np.linspace(0, 6.3, 24)], pc, 1.5, 0.85, closed=True, seed=seed + 1)
            c.pencil([(-6, 5), (-6, -18)], pc, 1.6, 0.85, seed=seed + 2, over=0)
            c.pencil([(-6, -2), (-18, -12)], pc, 1.6, 0.85, seed=seed + 3, over=0); c.pencil([(-6, -2), (6, 6)], pc, 1.6, 0.85, seed=seed + 4, over=0)
            c.pencil([(-6, -18), (-14, -32)], pc, 1.6, 0.85, seed=seed + 5, over=0); c.pencil([(-6, -18), (2, -32)], pc, 1.6, 0.85, seed=seed + 6, over=0)
            _texte(c, '?', 18, 18, 20, lit(p, '#5a7ae0', 'face'), font='Anton-Regular.ttf')
        for txt, y in ((hautt, 44), (bas, -44)):
            sz = min(15.0, 100.0 / max(1.0, _texte_w(txt, 1.0, 'Anton-Regular.ttf')))
            _texte(c, txt, 0, y, sz, C('#141428'), font='Anton-Regular.ttf')
        c.rim(p['rim'], 0.5, w=1.5, side=(0.0, 1.0))
        return c
    if kind.startswith('salon') or kind in ('msg_supprime', 'role_modo'):
        txt = {'salon_memes': '# memes', 'salon_annonces': '# annonces', 'salon_general': '# général', 'salon_vocal': '🔊 Vocal',
               'msg_supprime': 'message supprimé', 'role_modo': '@modo'}[kind]
        if kind == 'salon_vocal': txt = '# vocal-1'
        sz = 14.0 if kind != 'msg_supprime' else 11.0
        tw = _texte_w(txt, sz, 'Montserrat-Bold.ttf')
        wd = tw / 2 + (22 if kind != 'msg_supprime' else 34)
        hh = 15.0 if kind != 'role_modo' else 13.0
        c = Card(-wd - 10, wd + 10, -hh - 10, hh + 10, 3.0, lw=1.0)
        r = rng(seed)
        if kind == 'role_modo':
            q = [(-wd + hh * (1 - math.cos(t)) - hh + hh, math.sin(t) * 0) for t in [0]]
            pts = [(-wd + hh + math.cos(t) * hh, math.sin(t) * hh) for t in np.linspace(math.pi / 2, 1.5 * math.pi, 12)] + \
                  [(wd - hh + math.cos(t) * hh, math.sin(t) * hh) for t in np.linspace(-math.pi / 2, math.pi / 2, 12)]
            mk = c.poly(pts, lit(p, '#8a6cf0', 'face'), grain=0.05)
            c.pencil(pts, pc, 1.4, 0.8, closed=True, seed=seed)
            _texte(c, txt, 0, 0, sz, C('#ffffff'), font='Montserrat-Bold.ttf')
        else:
            bg = '#3a3d4a' if kind.startswith('salon') else '#f0f2f8'
            pts = [(-wd, -hh), (wd, -hh)] + [(wd + r.uniform(-3, 4), y) for y in np.linspace(-hh, hh, 6)] + [(wd, hh), (-wd, hh)] + [(-wd + r.uniform(-4, 3), y) for y in np.linspace(hh, -hh, 6)]
            mk = c.poly(pts, lit(p, bg, 'face'), grain=0.07)
            c.pencil(pts, pc, 1.3, 0.75, closed=True, seed=seed)
            if kind == 'msg_supprime':
                c.ellipse(-wd + 14, 0, 9, 9, lit(p, '#9aa0b4', 'face'), grain=0.0)
                _texte(c, txt, 6 + 6, 0, sz, lit(p, '#6a6e80', 'face'), font='Montserrat-SemiBold.ttf')
            else:
                _texte(c, txt, 0, 0, sz, C('#e6e8f0'), font='Montserrat-Bold.ttf')
        c.shadow(mk, pc, 0.28, dx=2.5, dy=-2.5, blur=3, mode='under')
        c.rim(p['rim'], 0.45, w=1.5, side=(0.0, 1.0))
        return c
    if kind == 'panneau_salons':      # morceau déchiré de la liste des salons
        c = Card(-70, 70, -62, 62, 2.6, lw=1.0)
        r = rng(seed)
        pts = [(-62, 56), (60, 54)] + [(62 + r.uniform(-6, 4), y) for y in np.linspace(54, -50, 9)] + [(r.uniform(-50, 50), -56 + r.uniform(-5, 5)) for _ in range(1)] + [(-60, -48)]
        mk = c.poly(pts, lit(p, '#2f3240', 'face'), grain=0.07)
        c.shadow(mk, pc, 0.3, dx=3, dy=-3, blur=4, mode='under')
        _texte(c, 'SALONS TEXTUELS', -52, 42, 9.0, C('#9aa0b4'), font='Montserrat-Bold.ttf', anchor='l')
        for j, nm in enumerate(('# général', '# memes', '# annonces')):
            y = 18 - j * 26
            if j == 0: c.rect(-56, y - 10, 50, y + 10, lit(p, '#454a5c', 'face'), grain=0.0)
            _texte(c, nm, -50, y, 12.0, C('#e6e8f0') if j == 0 else C('#b4b8c8'), font='Montserrat-Bold.ttf', anchor='l')
        c.pencil(pts, pc, 1.3, 0.75, closed=True, seed=seed)
        c.rim(p['rim'], 0.45, w=1.5, side=(0.0, 1.0))
        return c
    if kind == 'vieux_bot':
        c = Card(-40, 40, -36, 52, 2.6, lw=1.0)
        mk = c.rect(-28, -26, 28, 22, lit(p, '#9eb0c8', 'face'), grain=0.07)
        c.shadow(mk, pc, 0.3, dx=2, dy=-3, blur=3, mode='under')
        c.pencil_rect(-28, -26, 28, 22, pc, 1.5, 0.85, seed=seed)
        c.pencil([(0, 22), (0, 38)], pc, 1.6, 0.85, seed=seed + 1, over=0)
        c.ellipse(0, 42, 5, 5, lit(p, '#ff6a5a', 'face'), grain=0.0)
        for sx in (-1, 1):
            c.ellipse(sx * 12, 4, 7.5, 7.5, lit(p, '#f6f6f0', 'face'), grain=0.0)
            c.ellipse(sx * 12, 4, 3, 3, pc, grain=0.0)
        c.rect(-16, -18, 16, -10, lit(p, '#5c6880', 'face'), grain=0.0)
        for x in (-8, 0, 8): c.pencil([(x, -18), (x, -10)], pc, 1.0, 0.7, seed=seed + x, over=0)
        c.rect(-34, -12, -28, 4, lit(p, '#7a8aa4', 'face'), grain=0.0); c.rect(28, -12, 34, 4, lit(p, '#7a8aa4', 'face'), grain=0.0)
        c.rim(p['rim'], 0.6, w=1.5, side=(0.0, 1.0))
        return c
    if kind == 'engrenage':
        c = Card(-34, 34, -34, 34, 3.0, lw=1.0)
        pts = []
        for i in range(48):
            t = i / 48 * 2 * math.pi
            rr = 28 if (i // 3) % 2 == 0 else 22
            pts.append((math.cos(t) * rr, math.sin(t) * rr))
        mk = c.poly(pts, lit(p, p['card'], 'face'), grain=0.08)
        c.shadow(mk, pc, 0.3, dx=2, dy=-2, blur=3, mode='under')
        c.hatch(mk, pc, a=0.2, ang=90.0, gap=3.0 * c.k, seed=seed)
        c.comp(c.mask_ellipse(*c.T(0, 0), 8 * c.k, 8 * c.k), np.zeros(3, F32), 1.0, 'erase')
        c.pencil(pts, pc, 1.4, 0.8, closed=True, seed=seed + 1)
        c.pencil([(math.cos(t) * 8, math.sin(t) * 8) for t in np.linspace(0, 6.3, 20)], pc, 1.3, 0.8, closed=True, seed=seed + 2)
        return c
    raise ValueError(kind)


DEB_P = np.array([3.0 if k.startswith('emoji') else 1.4 if k.startswith('meme') else 0.9 if k.startswith('salon') else 1.3 for k in DEBRIS])
DEB_P = DEB_P / DEB_P.sum()


def debris_place():
    """[(nom, x, y, d, angle, échelle)] : loin = petits et brumeux ; près = au-dessus des têtes ou sur les côtés"""
    r = rng(4242)
    out = []
    zr, hc, cxr = 3.0, 34.0, -100.0
    for d, n, sc0 in ((5200.0, 34, 3.2), (2600.0, 24, 2.4), (1300.0, 16, 1.8), (620.0, 10, 1.45), (300.0, 5, 1.2)):
        s = zr * 300.0 / (300.0 + d)
        cols = int(math.ceil(n * 0.8)); rows = int(math.ceil(n / cols)) + 1
        cells = [(i, j) for i in range(cols) for j in range(rows)]
        r.shuffle(cells)
        for (i, j) in cells[:n]:
            u = -1.9 + 3.8 * (i + 0.15 + 0.7 * r.random()) / cols
            v = -1.0 + 2.0 * (j + 0.15 + 0.7 * r.random()) / rows
            if d < 1500 and v > -0.45 and abs(u) < 1.15: v = -0.45 - 0.5 * r.random()     # pas derrière les persos
            x, y = cxr + u * 960 / s, hc - v * 540 / s
            if d < 2000 and y < 40: y = 40 + r.uniform(0, 160)
            nom = DEBRIS[int(r.choice(len(DEBRIS), p=DEB_P))]
            out.append((nom, float(x), float(y), float(d), float(r.uniform(-28, 28)), float(sc0 * r.uniform(0.8, 1.2))))
    return out


def _rot_tex(tex, ang):
    if abs(ang) < 0.5: return tex
    h, w = tex.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    cs, sn = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(h * sn + w * cs) + 2, int(h * cs + w * sn) + 2
    M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(tex, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


DEB_BOX = {}


def scene_corbeille(vue='corbeille', sans_ile=False):
    R = RADEAU
    cards = [dict(t='vide', k='front', x0=VIDE['x0'], x1=VIDE['x1'], y0=VIDE['y0'], y1=VIDE['y1'], d=VIDE['d'], sky=True)]
    for i, (nom, x, y, d, ang, sc) in enumerate(debris_place()):
        t = f'deb{i}'
        wd, ht = DEB_BOX.get(t, (60.0, 60.0))
        cards.append(dict(t=t, k='front', x0=x - wd * sc / 2, x1=x + wd * sc / 2, y0=y - ht * sc / 2, y1=y + ht * sc / 2, d=d))
    ep = R['ep'] * 1.35
    cards += [
        dict(t='radeau_loin', k='top', x0=R['x0'] - 10, x1=R['x1'] + 30, d0=R['dm'] - 4, d1=R['d1'] + 2, y=0.0, dsort=200.0),
        dict(t='radeau_cote', k='side', x=R['x1'], d0=R['d0'] - 4, d1=R['d1'] + 4, y0=-ep, y1=4.0, face=1, dsort=60.0),
        dict(t='radeau_pres', k='top', x0=R['x0'] - 10, x1=R['x1'] + 30, d0=R['dcut'], d1=R['dm'] + 2, y=0.0, dsort=10.0),
        dict(t='radeau_avant', k='top', x0=R['x0'] - 10, x1=R['x1'] + 30, d0=R['d0'] - 2, d1=R['dcut'], y=0.0, dsort=-120.0),
        dict(t='radeau_face', k='front', x0=R['x0'] - 10, x1=R['x1'] + 4, y0=-ep, y1=4.0, d=R['d0']),
    ]
    return cards


# ================================================================== textures, cache
SCENES = {'large': scene_cyber, 'ile': scene_cyber, 'corbeille': scene_corbeille}
_TEX = {}


def _paint_all(grp, p):
    t = {}
    seed = 6100
    t['vide'] = paint_vide(p, seed + (0 if grp == 'cyber' else 50)).pm8()
    if grp == 'cyber':
        t['archipel'] = paint_archipel(p, seed + 1).pm8()
        for i, pl in enumerate(LIGNES):
            t[f'lignes{i}'] = paint_lignes(p, pl, seed + 10 + i).pm8()
        for i, k in enumerate(KINDS):
            t[f'ile_{k}'] = paint_ile(p, seed + 100 + i * 37, k).pm8()
        hd = paint_heros_dessus(p, seed + 300)
        row = int(round((hd.y1 - HERO['dcut']) * hd.k))
        t['heros_dessus'] = np.ascontiguousarray(hd.pm8()[:row]); t['heros_dessus_av'] = np.ascontiguousarray(hd.pm8()[row:])
        t['heros_terre'] = paint_heros_terre(p, seed + 301).pm8()
        t['heros_ecole'] = paint_heros_ecole(p, seed + 302).pm8()
        t['heros_arbres'] = paint_heros_arbres(p, seed + 303).pm8()
        t['frag_papier'] = paint_frag(p, seed + 400, 'papier').pm8()
        t['frag_cube'] = paint_frag(p, seed + 401, 'cube').pm8()
    else:
        rp = paint_radeau_dessus(p, seed + 500, 'pres')
        row = int(round((rp.y1 - RADEAU['dcut']) * rp.k))
        t['radeau_pres'] = np.ascontiguousarray(rp.pm8()[:row]); t['radeau_avant'] = np.ascontiguousarray(rp.pm8()[row:])
        t['radeau_loin'] = paint_radeau_dessus(p, seed + 500, 'loin').pm8()
        t['radeau_face'] = paint_radeau_face(p, seed + 501).pm8()
        t['radeau_cote'] = paint_radeau_face(p, seed + 502, side=True).pm8()
        for i, k in enumerate(DEBRIS):
            t[f'dbr_{k}'] = paint_debris(p, seed + 600 + i * 11, k).pm8()
    return t


DEB_K = {}


def textures(vue, lum):
    grp = GROUPE[vue]
    key = (grp, lum)
    t = _TEX.get(key)
    if t is not None: return t
    p = PAL[lum]
    path = os.path.join(CACHE, f'cyber_{grp}_{lum}_{_key(grp, lum)}.npz')
    if os.path.exists(path):
        d = np.load(path)
        t = {k: d[k] for k in d.files}
    else:
        t = _paint_all(grp, p)
        os.makedirs(CACHE, exist_ok=True)
        tmp = path[:-4] + f'.{os.getpid()}.tmp.npz'
        np.savez_compressed(tmp, **t)
        os.replace(tmp, path)
    t = dict(t)
    if grp == 'cyber':
        for k in KINDS:
            t[f'ile_{k}_m'] = np.ascontiguousarray(t[f'ile_{k}'][:, ::-1])
    else:
        for i, (nom, x, y, d, ang, sc) in enumerate(debris_place()):
            tx = _rot_tex(t[f'dbr_{nom}'], ang)
            t[f'deb{i}'] = tx
            k = DEB_KS.get(nom, 3.0)
            DEB_BOX[f'deb{i}'] = (tx.shape[1] / k, tx.shape[0] / k)
    t['_stars'] = etoiles(p, 31 if grp == 'cyber' else 32, vue if grp == 'corbeille' else 'cyber')
    _TEX[key] = t
    return t


DEB_KS = {}
for _k in DEBRIS:
    DEB_KS[_k] = 3.0 if (_k.startswith('emoji') or _k.startswith('salon') or _k in ('msg_supprime', 'role_modo', 'engrenage')) else 2.6


# ================================================================== rendu
BANDES = {
    'large': [(30000.0, 1e9), (9000.0, 30000.0), (3200.0, 9000.0), (1500.0, 3200.0), (700.0, 1500.0), (150.0, 700.0), (-60.0, 150.0), (-1e9, -60.0)],
    'ile': [(30000.0, 1e9), (9000.0, 30000.0), (3200.0, 9000.0), (1200.0, 3200.0), (400.0, 1200.0), (60.0, 400.0), (-40.0, 60.0), (-1e9, -40.0)],
    'corbeille': [(30000.0, 1e9), (4000.0, 30000.0), (1800.0, 4000.0), (900.0, 1800.0), (400.0, 900.0), (100.0, 400.0), (-60.0, 100.0), (-1e9, -60.0)],
}
FLOU_MAX = {1: 1.0, 2: 1.8}        # bandes lointaines : flou plafonné (px tampon) : les îles lointaines restent lisibles


def _depth_of(c):
    if 'dsort' in c: return c['dsort']
    return c['d']


def _haze_layer(layer, p, d):
    h = p['haze_k'] * (1 - math.exp(-max(0.0, d) / p['haze_d']))
    if h < 0.01: return layer
    L = layer.astype(F32)
    a = L[..., 3:4] / 255.0
    L[..., :3] = L[..., :3] * (1 - h) + C(p['haze'])[None, None, :] * a * h
    return np.clip(L, 0, 255).astype(np.uint8)


def _draw_card(buf, t, c, P, four=True):
    tex = t.get(c['t'])
    if tex is None: return
    if c['k'] == 'front': _draw_front(buf, tex, c, P, four)
    else: _draw_quad(buf, tex, c, P, four)


def _draw_stars(buf, st, P, q, gain=1.0):
    """pixels-étoiles : carrés nets de 1 ou 2 px tampon"""
    s = P.s(st['d'])
    X = P.xc + (st['x'] - P.cx) * s
    Y = P.yh + (P.hc - st['y']) * s
    ok = (X >= 0) & (X < P.Wb - 2) & (Y >= 0) & (Y < P.Hb - 2)
    xi, yi, big = X[ok].astype(np.int32), Y[ok].astype(np.int32), st['sz'][ok] > 1
    col = st['col'][ok]; br = (st['br'][ok] * gain)[:, None]
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        m = np.ones(len(xi), bool) if (dx, dy) == (0, 0) else big
        v = buf[yi[m] + dy, xi[m] + dx].astype(F32)
        buf[yi[m] + dy, xi[m] + dx] = np.clip(v + (col[m] - v) * br[m], 0, 255).astype(np.uint8)


def parse(variant):
    parts = str(variant).split('.')
    if parts[0] != 'cyber': raise ValueError(variant)
    vue = parts[1] if len(parts) > 1 and parts[1] else 'ile'
    if vue not in SCENES: raise ValueError(f"décor cyber : vue inconnue « {vue} » (vues : {', '.join(VUES)})")
    lum = parts[2] if len(parts) > 2 and parts[2] else LUMIERES[vue][0]
    if lum not in LUMIERES[vue]: raise ValueError(f"décor cyber : lumière « {lum} » impossible pour la vue {vue} (lumières : {', '.join(LUMIERES[vue])})")
    opts = set(parts[3:])
    return dict(vue=vue, lum=lum, miroir=('miroir' in opts), sans_ile=('sans_ile' in opts), opts=opts)


def render(cam, spec, decal=None, dof=None, blur_x=0.0):
    """cam : dict(cx, cy, z, roll, hc, shx, shy) ; spec : parse(variant). Renvoie BGR uint8 (H, W, 3)."""
    vue, lum = spec['vue'], spec['lum']
    p = PAL[lum]
    cam = dict(cam)
    if spec.get('miroir'):
        cam['cx'] = -cam['cx']; cam['roll'] = -cam.get('roll', 0.0); cam['shx'] = -cam.get('shx', 0.0)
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
    cards = sorted(SCENES[vue](vue, spec.get('sans_ile', False)), key=lambda c: -_depth_of(c))
    buf = np.zeros((Hb, Wb, 3), np.uint8)
    bandes = BANDES[vue]
    si = [i for i, (a, b) in enumerate(bandes) if a <= 0.0 < b][0]
    sharp, avant = [], []
    for bi, (dlo, dhi) in enumerate(bandes):
        group = [c for c in cards if dlo <= _depth_of(c) < dhi]
        if bi == si and abs(roll) <= 0.01:
            sharp = group; group = []
        if bi > si and abs(roll) <= 0.01:
            avant += group; group = []
        if group:
            layer = np.zeros((Hb, Wb, 4), np.uint8)
            for c in group: _draw_card(layer, t, c, P)
            dm = float(np.median([_depth_of(c) for c in group]))
            sig = coc(vue, P.z, min(dm, 60000.0), dof) * q
            if bi in FLOU_MAX: sig = min(sig, FLOU_MAX[bi])
            if bi == 0: sig = 1.0
            layer = soft_blur(layer, sig)
            if 0 < bi < si: layer = _haze_layer(layer, p, dm)
            sp = P.s(dm) / max(1e-6, P.s(0.0))
            bxl = blur_x * q * sp
            if bxl > 2: layer = cv2.blur(layer, (int(bxl) | 1, 1))
            if bi == 0: buf = layer[..., :3].copy()
            else: _over(buf, layer, 0, 0)
        if bi == 0:
            _draw_stars(buf, t['_stars'], P, q, 1.0)
    if abs(roll) > 0.01:
        layer = np.zeros((Hb, Wb, 4), np.uint8)
        for c in sharp: _draw_card(layer, t, c, P)
        _over(buf, layer, 0, 0)
        c_, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        R = np.array([[c_, s_, 0], [-s_, c_, 0], [0, 0, 1.0]])
        M = np.array([[1, 0, W / 2 + shx], [0, 1, H / 2 + shy], [0, 0, 1.0]]) @ R @ np.array([[1 / q, 0, -Wb / (2 * q)], [0, 1 / q, -Hb / (2 * q)], [0, 0, 1.0]])
        out = cv2.warpAffine(buf, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        out = cv2.resize(buf, (W, H), interpolation=cv2.INTER_LINEAR)
        if avant:          # devant le plan des persos (bord de l'île / du radeau) : flou, tampon demi-taille agrandi ;
            layer = np.zeros((Hb, Wb, 4), np.uint8)       # dessiné avant la bande nette (couture nette entre les deux)
            for c in avant: _draw_card(layer, t, c, P)
            dm = float(np.median([_depth_of(c) for c in avant]))
            layer = soft_blur(layer, coc(vue, P.z, dm, dof) * q)
            if blur_x * q > 2: layer = cv2.blur(layer, (int(blur_x * q * P.s(dm) / P.s(0.0)) | 1, 1))
            _over(out, cv2.resize(layer, (W, H), interpolation=cv2.INTER_LINEAR), 0, 0)
        if sharp:
            P2 = Proj(cam, vue, 1.0, W, H, ox, oy)
            sig = coc(vue, P2.z, 30.0, dof)
            if sig < 1.0 and blur_x < 3:
                for c in sharp: _draw_card(out, t, c, P2, four=False)
            else:
                layer = np.zeros((H, W, 4), np.uint8)
                for c in sharp: _draw_card(layer, t, c, P2)
                layer = soft_blur(layer, sig)
                if blur_x > 3: layer = cv2.blur(layer, (int(blur_x) | 1, 1))
                _over(out, layer, 0, 0)
    if spec.get('miroir'):
        out = cv2.flip(out, 1)
    return out


# ================================================================== API pour les scènes
def variante(vue='ile', lumiere=None, miroir=False, sans_ile=False):
    lum = lumiere or LUMIERES[vue][0]
    return f'cyber.{vue}.{lum}' + ('.miroir' if miroir else '') + ('.sans_ile' if sans_ile else '')


def bg(vue='ile', lumiere=None, miroir=False, sans_ile=False, mix=None, **kw):
    """dict pour D.bg. mix=('profond', 0.4) : mélange avec une autre lumière de la même vue (fondu : moves.mix_to)."""
    d = dict(kind='world', variant=variante(vue, lumiere, miroir, sans_ile), **kw)
    if mix: d['mix'] = (variante(vue, mix[0], miroir, sans_ile), float(mix[1]))
    return d


def _spec_of(D):
    v = str(D.bg.get('variant', ''))
    return parse(v) if v.startswith('cyber.') else None


def _fx_frame(cam, p):
    """caméra (dict) de l'effet, avec le miroir du décor"""
    cd = _cam_dict(cam)
    if p.get('miroir'):
        cd['cx'] = -cd['cx']; cd['shx'] = -cd['shx']; cd['roll'] = -cd['roll']
    return cd


def _fx_finish(dst, layer, cam, p, additive=False):
    """roulis + miroir puis composition d'une couche plein écran (BGRA prémultiplié ou BGR additif)"""
    if p.get('miroir'): layer = cv2.flip(layer, 1)
    if abs(cam.roll) > 0.01:
        R = _roll_M(cam) if not p.get('miroir') else _roll_M(cam)
        layer = cv2.warpAffine(layer, R[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if additive: cv2.add(dst, layer, dst)
    else: _over(dst, layer, 0, 0)


# ------------------------------------------------------------------ effet : l'île se replie comme une feuille et part en pixels
def repli(D, dur=120, delay=0, pli=0.55, cassure=True):
    """l'île des héros (vues 'ile' et 'large') se plie en deux, puis en quatre, comme une feuille, puis s'effrite en pixels qui
    s'envolent. Passe le décor en '.sans_ile' (l'effet dessine l'île à sa place, sous les persos) et renvoie l'effet.
    pli = part de la durée pour les deux pliages (le reste : pixels). À lancer quand les silhouettes sont parties."""
    sp = _spec_of(D)
    if sp is None or sp['vue'] not in ('ile', 'large'): raise ValueError("repli : D.bg doit être un décor cyber 'ile' ou 'large'")
    if not sp['sans_ile']:
        D.bg = dict(D.bg, variant=D.bg['variant'] + '.sans_ile')
        if D.bg.get('mix'): D.bg['mix'] = (D.bg['mix'][0] + '.sans_ile', D.bg['mix'][1])
    return D.fx('cyber_repli', dur, 'under', delay=delay, vue=sp['vue'], lum=sp['lum'], miroir=sp['miroir'], pli=float(pli))


def _render_heros(cam, vue, lum, p):
    """l'île des héros seule, rendue comme le décor (BGRA prémultiplié plein écran)"""
    cd = _fx_frame(cam, p)
    P = Proj(cd, vue, 1.0, W, H, cd['shx'], cd['shy'])
    t = textures(vue, lum)
    off = HERO_LARGE if vue == 'large' else dict(dx=0.0, dd=0.0, dy=0.0)
    cards = sorted(heros_cards(**off), key=lambda c: -_depth_of(c))
    layer = np.zeros((H, W, 4), np.uint8)
    for c in cards: _draw_card(layer, t, c, P)
    if vue == 'large':
        sig = coc(vue, P.z, off['dd'], None)
        layer = soft_blur(layer, sig)
        layer = _haze_layer(layer, PAL[lum], off['dd'])
    return layer


def _fold(img, ang, axis, back_col):
    """plie la moitié droite (axis='v') ou haute (axis='h') de img (BGRA prémultiplié float) sur l'autre moitié,
    angle 0..pi. Renvoie l'image (même taille)."""
    h, w = img.shape[:2]
    if axis == 'h':
        out = _fold(np.ascontiguousarray(np.rot90(img, -1)), ang, 'v', back_col)
        return np.ascontiguousarray(np.rot90(out, 1))
    half = w // 2
    out = img.copy()
    out[:, half:] = 0
    flap = img[:, half:]
    if flap.shape[1] < 2: return out
    fw = flap.shape[1]
    F = 2.6 * max(w, h)
    ca, sa = math.cos(ang), math.sin(ang)
    zf = F / max(F * 0.2, F - fw * sa)          # bout du rabat : il se soulève vers la caméra (plus grand)
    cy = h / 2
    xe = half + fw * ca * zf
    src = np.float32([[0, 0], [fw, 0], [fw, h], [0, h]])
    dst = np.float32([[half, 0], [xe, cy + (0 - cy) * zf], [xe, cy + (h - cy) * zf], [half, h]])
    if ang > math.pi / 2:          # on voit le dos du rabat : papier nu (un peu du dessin transparaît)
        face = flap[:, ::-1].copy()
        a = face[..., 3:4] / 255.0
        face[..., :3] = face[..., :3] * 0.18 + back_col[None, None, :] * a * 0.82
        src = np.float32([[fw, 0], [0, 0], [0, h], [fw, h]])
        face = np.ascontiguousarray(face[:, ::-1])
        shade = 0.75 + 0.25 * abs(ca)
    else:
        face = flap.copy()
        shade = 0.55 + 0.45 * ca
    face[..., :3] *= shade
    Hm = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(face, Hm, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    a = warped[..., 3:4] / 255.0
    return out * (1 - a) + warped


def fx_repli(dst, cam, age, dur, seed, p):
    vue, lum = p.get('vue', 'ile'), p.get('lum', 'nuit')
    pal = PAL[lum]
    layer = _render_heros(cam, vue, lum, p)
    al = layer[..., 3]
    ys, xs = np.nonzero(al > 3)
    if len(xs) == 0: return
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    S = layer[y0:y1, x0:x1].astype(F32)
    u = age / max(1.0, dur - 1)
    pli = p.get('pli', 0.55)
    back = lit(pal, pal['paper'], 'face')
    r = rng(seed)
    if u < 0.06:          # l'île tremble et se décolle
        j = (1 - u / 0.06) * 0.0 + 1.0
        S = np.roll(S, int((r.random() - 0.5) * 6 * j), axis=1)
    a1, a2 = pli * 0.5, pli
    if u < a2:
        ang1 = math.pi * _ease3(min(1.0, max(0.0, (u - 0.06) / (a1 - 0.06))))
        img = _fold(S, ang1, 'v', back) if ang1 > 0.01 else S
        if u > a1:
            ang2 = math.pi * _ease3(min(1.0, (u - a1) / (a2 - a1)))
            img = _fold(img, ang2, 'h', back)
        out = np.zeros((H, W, 4), F32)
        out[y0:y1, x0:x1] = img
        _fx_finish(dst, np.clip(out, 0, 255).astype(np.uint8), cam, p)
        return
    # pixels : le quart plié s'effrite en carrés qui s'envolent
    img = _fold(_fold(S, math.pi, 'v', back), math.pi, 'h', back)
    v = (u - a2) / max(1e-6, 1 - a2)
    h, w = img.shape[:2]
    bs = max(5, int(min(h, w) / 2 / 14))
    gh, gw = max(1, h // bs), max(1, w // bs)
    small = cv2.resize(img[:gh * bs, :gw * bs], (gw, gh), interpolation=cv2.INTER_AREA)
    rr = rng(seed + 7)
    jj, ii = np.mgrid[0:gh, 0:gw]
    order = 0.65 * (1 - ii / max(1, gw - 1)) * 0.0 + 0.55 * (jj / max(1, gh - 1)) * 0.0 + 0.6 * rr.random((gh, gw)) + 0.4 * (1 - (ii / max(1, gw - 1) + (gh - 1 - jj) / max(1, gh - 1)) / 2)
    rel = order * 0.7
    life = 0.30
    keep = (v < rel)
    out = np.zeros((H, W, 4), F32)
    mk = cv2.resize(keep.astype(F32), (gw * bs, gh * bs), interpolation=cv2.INTER_NEAREST)
    region = img[:gh * bs, :gw * bs] * mk[..., None]
    out[y0:y0 + gh * bs, x0:x0 + gw * bs] = region
    glowc = C(pal['glow'])
    vx = rr.normal(0.4, 0.8, (gh, gw)); vy = -rr.uniform(0.6, 2.0, (gh, gw))
    addl = np.zeros((H, W, 3), F32)
    for j in range(gh):
        for i in range(gw):
            if keep[j, i]: continue
            ab = (v - rel[j, i]) / life
            if ab >= 1.0 or small[j, i, 3] < 8: continue
            col = small[j, i, :3] / max(1e-3, small[j, i, 3] / 255.0)
            col = col * (1 - ab) + glowc * ab
            sz = bs * (1 - 0.55 * ab)
            cx = x0 + (i + 0.5) * bs + vx[j, i] * ab * bs * 9
            cy = y0 + (j + 0.5) * bs + vy[j, i] * ab * bs * 9
            aa = (1 - ab) ** 1.2
            X0, Y0, X1, Y1 = int(cx - sz / 2), int(cy - sz / 2), int(cx + sz / 2), int(cy + sz / 2)
            if X1 <= 0 or Y1 <= 0 or X0 >= W or Y0 >= H: continue
            cv2.rectangle(out, (X0, Y0), (X1, Y1), (float(col[0] * aa), float(col[1] * aa), float(col[2] * aa), float(255 * aa)), -1)
            cv2.rectangle(addl, (X0 - 1, Y0 - 1), (X1 + 1, Y1 + 1), (glowc * 0.35 * aa).tolist(), -1)
    _fx_finish(dst, np.clip(out, 0, 255).astype(np.uint8), cam, p)
    addl = cv2.GaussianBlur(addl, (0, 0), 6)
    _fx_finish(dst, np.clip(addl, 0, 255).astype(np.uint8), cam, p, additive=True)


def _ease3(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ effet : impulsions sur les lignes de données
def flux(D, dur, densite=1.0, vitesse=1.0, delay=0):
    """impulsions de lumière qui courent le long des lignes de données du cyberespace (couche 'under')"""
    sp = _spec_of(D)
    if sp is None or sp['vue'] not in ('ile', 'large'): raise ValueError("flux : D.bg doit être un décor cyber 'ile' ou 'large'")
    return D.fx('cyber_flux', dur, 'under', delay=delay, vue=sp['vue'], lum=sp['lum'], miroir=sp['miroir'], densite=float(densite), vitesse=float(vitesse))


def _poly_len(pts):
    a = np.asarray(pts, F32)
    seg = np.linalg.norm(np.diff(a, axis=0), axis=1)
    return a, np.concatenate([[0.0], np.cumsum(seg)])


def _poly_at(a, cum, s):
    s = min(max(s, 0.0), cum[-1])
    i = int(np.searchsorted(cum, s, side='right')) - 1
    i = min(max(i, 0), len(a) - 2)
    t = (s - cum[i]) / max(1e-6, cum[i + 1] - cum[i])
    return a[i] + (a[i + 1] - a[i]) * t


def fx_flux(dst, cam, age, dur, seed, p):
    vue, lum = p.get('vue', 'ile'), p.get('lum', 'nuit')
    pal = PAL[lum]
    cd = _fx_frame(cam, p)
    q = 0.5
    Wb, Hb = W // 2, H // 2
    P = Proj(cd, vue, q, Wb, Hb, cd['shx'] * q, cd['shy'] * q)
    out = np.zeros((Hb, Wb, 3), F32)
    fade = min(1.0, age / 8.0, (dur - age) / 8.0)
    for pi, pl in enumerate(LIGNES):
        lay = np.zeros((Hb, Wb, 3), F32)
        s = P.s(pl['d'])
        spd = 260.0 * p.get('vitesse', 1.0) / max(0.05, _sref('large', pl['d'])) / 30.0      # ~ 260 px/s à l'écran de référence
        r = rng(seed * 0 + 77 + pi)
        for li, l in enumerate(pl['lines']):
            a, cum = _poly_len(l['pts'])
            Lt = cum[-1]
            n = 1 if r.random() < 0.6 else 2
            if r.random() > p.get('densite', 1.0): continue
            col = C(pal[l['col']]) * pal['line_k']
            for k in range(n):
                ph = r.random() * (Lt * 1.6)
                head = (age * spd + ph) % (Lt * 1.6)
                if head > Lt + 0.35 * Lt: continue
                tail = 0.22 * Lt
                pts = [_poly_at(a, cum, head - tail * f) for f in np.linspace(0, 1, 9)]
                scr = np.array([P.pt(x, y, pl['d']) for (x, y) in pts], F32)
                if (scr[:, 0].max() < -20 or scr[:, 0].min() > Wb + 20 or scr[:, 1].max() < -20 or scr[:, 1].min() > Hb + 20): continue
                for j in range(len(scr) - 1):
                    g = (1 - j / (len(scr) - 1)) ** 1.6
                    cv2.line(lay, (int(scr[j, 0] * 8), int(scr[j, 1] * 8)), (int(scr[j + 1, 0] * 8), int(scr[j + 1, 1] * 8)), (col * g).tolist(), max(1, int(round(2.2 * min(1.6, s * 2.0)))), cv2.LINE_AA, 3)
                cv2.circle(lay, (int(scr[0, 0] * 8), int(scr[0, 1] * 8)), int(max(1.5, 3.2 * min(1.6, s * 2)) * 8), (C(pal['node']) * 1.0).tolist(), -1, cv2.LINE_AA, 3)
        sig = coc(vue, P.z, pl['d'], None) * q
        sig = min(sig, FLOU_MAX.get(1 if pl['d'] > 9000 else 2, 9.0)) if pl['d'] > 3200 else sig
        h = pal['haze_k'] * (1 - math.exp(-pl['d'] / pal['haze_d']))
        lay = (cv2.GaussianBlur(lay, (0, 0), max(0.6, sig)) * 1.0 + cv2.GaussianBlur(lay, (0, 0), max(2.0, sig * 3)) * 1.4) * (1 - h)
        out += lay
    out *= fade
    big = cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    _fx_finish(dst, big, cam, p, additive=True)


# ------------------------------------------------------------------ effet : le bord de la corbeille s'effrite en pixels
def effrite(D, dur, intensite=1.0, delay=0):
    """des pixels se détachent du bord droit du radeau (tranche et dessus) et tombent dans le vide en pâlissant"""
    sp = _spec_of(D)
    if sp is None or sp['vue'] != 'corbeille': raise ValueError("effrite : D.bg doit être le décor cyber 'corbeille'")
    return D.fx('cyber_effrite', dur, 'under', delay=delay, lum=sp['lum'], miroir=sp['miroir'], intensite=float(intensite))


def fx_effrite(dst, cam, age, dur, seed, p):
    lum = p.get('lum', 'pale')
    pal = PAL[lum]
    cd = _fx_frame(cam, p)
    P = Proj(cd, 'corbeille', 1.0, W, H, cd['shx'], cd['shy'])
    R = RADEAU
    rate = 1.6 * p.get('intensite', 1.0)
    life = 75.0
    n_tot = int((age + life) * rate) + 1
    i = np.arange(max(0, int(age * rate) - int(life * rate) - 2), n_tot)
    if len(i) == 0: return
    hsh = (i * 2654435761) % 4294967296 / 4294967296.0
    h2 = (i * 40503 + 12345) % 65536 / 65536.0
    h3 = (i * 69069 + 777) % 104729 / 104729.0
    t0 = i / rate - life
    a = age - t0
    ok = (a >= 0) & (a < life)
    i, hsh, h2, h3, a = i[ok], hsh[ok], h2[ok], h3[ok], a[ok]
    if len(i) == 0: return
    on_top = h2 < 0.35
    d = np.where(on_top, R['dcut'] - 20 + h3 * 520, R['dcut'] - 20 + h3 * 700)
    y0 = np.where(on_top, 0.0, -hsh * R['ep'])
    x0 = np.where(on_top, R['x1'] - hsh * 30, R['x1'] + 1.0)
    u = a / life
    x = x0 + (2 + 10 * h2) * u * (0.4 + h3)
    y = y0 - 30 * u ** 1.7 - (60 + 120 * hsh) * u ** 2.2 + 4 * np.sin(a * 0.15 + i)
    sz = (3 + 5 * h3) * (1 - 0.5 * u)
    cols = np.array([lit(pal, q, 'face') for q in pal['strates']], F32)
    col = cols[(i * 7) % len(cols)]
    glowc = C(pal['glow'])
    col = col * (1 - u[:, None] * 0.8) + glowc[None, :] * (u[:, None] * 0.8)
    al = np.clip((1 - u) ** 1.3 * 1.2, 0, 1)
    lay = np.zeros((H, W, 4), F32)
    addl = np.zeros((H // 2, W // 2, 3), F32)
    for k in np.argsort(-d):
        s = P.s(d[k])
        X, Y = P.pt(x[k], y[k], d[k])
        hs = max(1.0, sz[k] * s * 0.5)
        if X + hs < 0 or X - hs > W or Y + hs < 0 or Y - hs > H: continue
        aa = al[k]
        cv2.rectangle(lay, (int(X - hs), int(Y - hs)), (int(X + hs), int(Y + hs)), (float(col[k, 0] * aa), float(col[k, 1] * aa), float(col[k, 2] * aa), float(255 * aa)), -1)
        cv2.rectangle(addl, (int((X - hs) / 2), int((Y - hs) / 2)), (int((X + hs) / 2), int((Y + hs) / 2)), (glowc * 0.25 * aa * u[k]).tolist(), -1)
    _fx_finish(dst, np.clip(lay, 0, 255).astype(np.uint8), cam, p)
    big = cv2.resize(cv2.GaussianBlur(addl, (0, 0), 3), (W, H))
    _fx_finish(dst, np.clip(big, 0, 255).astype(np.uint8), cam, p, additive=True)


# ------------------------------------------------------------------ premier plan (devant les persos) : fragments / débris qui flottent
RANGS = {        # (texture, x écran, profondeur (part de D), y écran, taille)
    'cyber': [('frag_papier', 0.05, 0.35, 0.16, 0.5), ('frag_cube', 0.93, 0.4, 0.12, 0.45), ('frag_cube', 0.10, 0.3, 0.88, 0.35), ('frag_papier', 0.90, 0.3, 0.86, 0.45)],
    'corbeille': [('dbr_emoji_rire', 0.05, 0.35, 0.14, 0.32), ('dbr_salon_memes', 0.92, 0.3, 0.10, 0.3), ('dbr_engrenage', 0.95, 0.35, 0.86, 0.3), ('dbr_emoji_coeur', 0.06, 0.3, 0.88, 0.3)],
}


def premier_plan(D, dur, vue=None, lumiere=None, objets=None, flou=1.0, layer='over'):
    """débris / fragments flous DEVANT les persos, qui flottent doucement (ils bougent avec la caméra : profondeur).
    objets = [(texture, x écran 0..1, profondeur 0..0.9 de D, y écran 0..1[, taille])] ; textures : frag_papier, frag_cube (cyberespace),
    dbr_<débris> (corbeille : emoji_rire, emoji_coeur, salon_memes, engrenage, vieux_bot, meme_chat…). Poser à chaque coupe."""
    sp = _spec_of(D)
    vue = vue or (sp['vue'] if sp else 'ile')
    lum = lumiere or (sp['lum'] if sp else LUMIERES[vue][0])
    cam = D.cam
    z = cam.z * getattr(cam, 'zmul', 1.0)
    Dv = distance(vue, z)
    if objets is None: objets = RANGS[GROUPE[vue]]
    objs = []
    yh = H / 2 + (cam.cy - cam.hc) * z
    for o in objets:
        nom, sxf, f, syf = o[:4]
        d = -f * Dv
        s0 = z * Dv / (Dv + d)
        objs.append((nom, float(cam.cx + (sxf * W - W / 2) / s0), float(cam.hc - (syf * H - yh) / s0), float(d), float(o[4] if len(o) > 4 else 0.4)))
    return D.fx('cyber_premier_plan', dur, layer, vue=vue, lum=lum, objs=objs, flou=float(flou), miroir=bool(sp and sp['miroir']))


def fx_premier_plan(dst, cam, age, dur, seed, p):
    vue, lum = p.get('vue', 'ile'), p.get('lum', 'nuit')
    cd = _cam_dict(cam)
    P = Proj(cd, vue, 1.0, W, H, cam.shx, cam.shy)
    t = textures(vue, lum)
    R = _roll_M(cam)
    k = p.get('flou', 1.0)
    for j, (nom, x, y, d, taille) in enumerate(sorted(p.get('objs', ()), key=lambda o: -o[3])):
        if P.D + d < 0.12 * P.D: continue
        tex = t.get(nom)
        if tex is None: continue
        kt = DEB_KS.get(nom[4:], 3.0) if nom.startswith('dbr_') else (6.0 if nom == 'frag_cube' else 5.0)
        s = P.s(d)
        sx = s / kt * taille
        bob = 3.0 * math.sin(age * 0.045 + j * 1.7)
        ang = 6.0 * math.sin(age * 0.03 + j * 2.3) + (j * 37) % 40 - 20
        X, Y = P.pt(x, y + bob, d)
        M = cv2.getRotationMatrix2D((tex.shape[1] / 2, tex.shape[0] / 2), ang, sx)
        M[0, 2] += X - tex.shape[1] / 2; M[1, 2] += Y - tex.shape[0] / 2
        M = R @ np.vstack([M, [0, 0, 1.0]])
        sg = min(DOF_MAX * 1.3, (DOF_A * P.z + DOF_B) * k * abs(d) / max(1.0, P.D + d))
        pad = int(sg * 3) + 4
        cor = M @ np.array([[0, tex.shape[1], tex.shape[1], 0], [0, 0, tex.shape[0], tex.shape[0]], [1, 1, 1, 1.0]])
        bx0, by0 = int(max(-pad, cor[0].min() - pad)), int(max(-pad, cor[1].min() - pad))
        bx1, by1 = int(min(W + pad, cor[0].max() + pad)), int(min(H + pad, cor[1].max() + pad))
        if bx1 <= bx0 or by1 <= by0 or bx1 < 0 or by1 < 0 or bx0 > W or by0 > H: continue
        Mr = np.array([[1, 0, -bx0], [0, 1, -by0], [0, 0, 1.0]]) @ M
        img = cv2.warpAffine(tex, Mr[:2], (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        if sg > 0.4: img = soft_blur(img, sg)
        if p.get('miroir'):
            img = cv2.flip(img, 1); bx0 = W - bx1
        _over(dst, img, bx0, by0)


# ================================================================== enregistrement dans backdrop
def install():
    from . import backdrop
    if getattr(backdrop, '_cyber_installe', False): return
    og, orb = backdrop.get, backdrop.render_bg

    def get(variant):
        if isinstance(variant, str) and variant.startswith('cyber.'):
            return {'_cyber': parse(variant)}
        return og(variant)

    def render_bg(cam, bd, decal=None, dof=None, blur_x=0.0):
        if isinstance(bd, dict) and '_cyber' in bd:
            return render(cam, bd['_cyber'], decal=decal, dof=dof, blur_x=blur_x)
        return orb(cam, bd, decal=decal, dof=dof, blur_x=blur_x)

    backdrop.get, backdrop.render_bg = get, render_bg
    backdrop._cyber_installe = True
    from . import fx as _fx
    _fx.FX['cyber_repli'] = fx_repli
    _fx.FX['cyber_flux'] = fx_flux
    _fx.FX['cyber_effrite'] = fx_effrite
    _fx.FX['cyber_premier_plan'] = fx_premier_plan


install()
