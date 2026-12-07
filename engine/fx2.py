"""Effets RÉALISTES du film 2 — kinds « r_* » enregistrés dans fx.FX (il suffit d'importer engine.fx2).

Principes (voir engine/FX2.md pour le mode d'emploi) :
- chaque effet est une fonction pure de (âge, graine, paramètres) ; l'âge peut être FLOTTANT (ralenti du combat) ;
- la lumière est fondue en mode « écran » (jamais d'aplat écrêté), cœur blanc -> couleur saturée sur les bords ;
- la fumée / la poussière sont des volutes douces éclairées par le haut, composées en alpha ;
- les ondes de choc, la chaleur et les téléportations DÉFORMENT l'image déjà dessinée (réfraction) ;
- tout est calculé en demi-résolution dans une petite fenêtre autour de l'effet.
Paramètres numériques pilotables dans le temps : une liste [(âge, valeur), …] à la place d'un nombre (voir _kf)."""
import math
import numpy as np
import cv2
from . import gfx
from .gfx import rng, hexc, line_mask_draw, fill_poly
from .fx import fx

BLANC = np.array([255.0, 255.0, 255.0], np.float32)

COULEURS = {
    'blanc': '#cfe0ff', 'or': '#ffae1a', 'jaune': '#ffd83a', 'bleu': '#2a86ff', 'cyan': '#1fd2f0', 'rouge': '#ff2616',
    'vert': '#2fe24a', 'violet': '#8a3cf0', 'rose': '#f23ad0', 'feu': '#ff6410', 'orange': '#ff8418', 'chaos': '#ff1c34',
    'sombre': '#7a2cf0', 'cristal': '#b048ff', 'glace': '#8fd4ff', 'turquoise': '#22e0b0',
}
_ALIAS = {'gold': 'or', 'gold_aura': 'or', 'blue': 'bleu', 'red': 'rouge', 'green': 'vert', 'purple': 'violet', 'pink': 'rose',
          'white': 'blanc', 'fire': 'feu', 'fire_aura': 'feu', 'noir': 'sombre', 'dark': 'sombre'}

POUSSIERES = {      # (clair, ombre) BGR
    'sable': ('#d9c6a0', '#8c7652'), 'beton': ('#c4c0b8', '#77736c'), 'terre': ('#a08060', '#5a4430'),
    'fumee': ('#77767c', '#34333a'), 'noire': ('#3a3840', '#141318'), 'blanche': ('#f0f0f4', '#a9abb6'),
    'sombre': ('#3a2450', '#0e0816'), 'feu': ('#6a5a50', '#221c1a'),
}
MATIERES = {        # (clair, moyen, sombre)
    'beton': ('#aeaaa0', '#7a766e', '#45413c'), 'pierre': ('#a19d98', '#6d6965', '#3f3c3a'), 'terre': ('#8f6c48', '#5f452c', '#35261a'),
    'metal': ('#c2ccd8', '#737d8a', '#363d47'), 'cristal': ('#8a48c8', '#2c1244', '#12061e'), 'bois': ('#b08858', '#74552f', '#3e2c18'),
}


# ------------------------------------------------------------------------------------------------ outils
def _c3(c):
    """couleur -> BGR float32. Accepte un nom (COULEURS, ou un schéma du film 1), '#rrggbb', un triplet BGR, ou un schéma
    (cœur, milieu, extérieur) du film 1 (on garde l'extérieur)."""
    if c is None: c = 'blanc'
    if isinstance(c, str):
        c = _ALIAS.get(c, c)
        c = COULEURS.get(c, c)
        return np.array(hexc(c), np.float32)
    if len(c) == 3 and isinstance(c[0], (tuple, list, np.ndarray)): c = c[2]
    return np.array(c[:3], np.float32)


def _pal(c):
    """-> (extérieur saturé, milieu clair)"""
    o = _c3(c)
    return o, o * 0.38 + BLANC * 0.62


def _ramp(I, c):
    """intensité (0..2,5) -> BGR float : couleur saturée (I<0,6) -> claire (≈1,5) -> blanc (≥2,2)"""
    o, m = _pal(c)
    a = np.clip(I, 0, 1)[..., None]
    b = np.clip((I - 0.6) / 0.9, 0, 1)[..., None]
    w = np.clip((I - 1.3) / 0.9, 0, 1)[..., None]
    return o * a + (m - o) * b + (BLANC - m) * w


_FEU_X = np.array([0.0, 0.12, 0.3, 0.52, 0.8, 1.1, 1.6], np.float32)
_FEU_C = np.array([[0, 0, 0], [8, 10, 70], [10, 40, 190], [16, 120, 255], [80, 215, 255], [215, 248, 255], [255, 255, 255]], np.float32)


def _feu(T):
    """température (0..1,6) -> BGR : noir, rouge sombre, orange, jaune, blanc (corps noir)"""
    sh = T.shape
    t = T.ravel()
    out = np.empty((t.size, 3), np.float32)
    for k in range(3): out[:, k] = np.interp(t, _FEU_X, _FEU_C[:, k])
    return out.reshape(sh + (3,))


def _kf(p, key, age, default=None):
    """paramètre fixe, ou clés [(âge, valeur), …] interpolées linéairement"""
    v = p.get(key, default)
    if isinstance(v, (list, tuple)) and v and isinstance(v[0], (list, tuple)):
        if age <= v[0][0]: return float(v[0][1])
        for (a0, v0), (a1, v1) in zip(v, v[1:]):
            if age <= a1:
                return v0 + (v1 - v0) * (age - a0) / max(1e-6, a1 - a0)
        return float(v[-1][1])
    return v


def _env(age, dur, fi=0.0, fo=0.0):
    e = 1.0
    if fi > 0: e = min(e, max(0.0, age / fi))
    if fo > 0: e = min(e, max(0.0, (dur - age) / fo))
    return max(0.0, min(1.0, e))


def _dirs(cam, a_deg):
    """direction monde (degrés, sens trigo, y vers le haut) -> vecteur unitaire écran"""
    a = math.radians(a_deg)
    x0, y0 = cam.w2s(0.0, 0.0); x1, y1 = cam.w2s(math.cos(a), math.sin(a))
    n = math.hypot(x1 - x0, y1 - y0) or 1.0
    return (x1 - x0) / n, (y1 - y0) / n


def _roi(dst, x0, y0, x1, y1, s=2):
    Hd, Wd = dst.shape[:2]
    X0 = max(0, int(math.floor(x0))); Y0 = max(0, int(math.floor(y0)))
    X1 = min(Wd, int(math.ceil(x1))); Y1 = min(Hd, int(math.ceil(y1)))
    bw = (X1 - X0) // s; bh = (Y1 - Y0) // s
    if bw < 2 or bh < 2: return None
    return X0, Y0, bw, bh


def _xy(X0, Y0, bw, bh, s):
    x = (np.arange(bw, dtype=np.float32) + 0.5) * s + X0
    y = (np.arange(bh, dtype=np.float32) + 0.5) * s + Y0
    return x[None, :], y[:, None]


_NT = {}


def _noise(k=0):
    t = _NT.get(k)
    if t is None:
        base = (5, 9, 3, 14)[k % 4]
        t = _NT[k] = gfx.nfbm(256, 256, 9100 + k, octaves=5, base=base, persistence=0.55, tile_x=True, tile_y=True).astype(np.float32)
    return t


def _samp(k, U, V, shape=None):
    """bruit tuilable (256 px) échantillonné en (U, V), raccords invisibles"""
    if shape is not None:
        U = np.broadcast_to(U, shape); V = np.broadcast_to(V, shape)
    U = np.ascontiguousarray(np.mod(U, 256.0), np.float32); V = np.ascontiguousarray(np.mod(V, 256.0), np.float32)
    return cv2.remap(_noise(k), U, V, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def _put(dst, X0, Y0, s, rgb, bloom=0.0, sig=None):
    """lumière : image flottante (bh, bw, 3) à l'échelle 1/s, fondue en mode « écran » + bloom local"""
    bh, bw = rgb.shape[:2]
    if bloom > 0:
        rgb = rgb + bloom * cv2.GaussianBlur(rgb, (0, 0), sig or max(1.5, 8.0 / s))
    u8 = np.clip(rgb, 0, 255).astype(np.uint8)
    if s > 1: u8 = cv2.resize(u8, (bw * s, bh * s), interpolation=cv2.INTER_LINEAR)
    roi = dst[Y0:Y0 + bh * s, X0:X0 + bw * s]
    roi[:] = cv2.add(roi, cv2.multiply(u8, cv2.bitwise_not(roi), scale=1 / 255.0))


def _over(dst, X0, Y0, s, col, a):
    """matière opaque douce : couleur prémultipliée (bh, bw, 3) + alpha (bh, bw) à l'échelle 1/s"""
    bh, bw = a.shape[:2]
    a8 = np.clip(a * 255.0, 0, 255).astype(np.uint8); c8 = np.clip(col, 0, 255).astype(np.uint8)
    if s > 1:
        a8 = cv2.resize(a8, (bw * s, bh * s), interpolation=cv2.INTER_LINEAR)
        c8 = cv2.resize(c8, (bw * s, bh * s), interpolation=cv2.INTER_LINEAR)
    roi = dst[Y0:Y0 + bh * s, X0:X0 + bw * s]
    inv = cv2.bitwise_not(a8)
    roi[:] = cv2.add(cv2.multiply(roi, cv2.merge([inv, inv, inv]), scale=1 / 255.0), c8)


def _dark(dst, X0, Y0, s, a):
    """assombrit (énergie noire, ombres) : a (bh, bw) 0..1"""
    bh, bw = a.shape[:2]
    inv = (255.0 - np.clip(a, 0, 1) * 255.0).astype(np.uint8)
    if s > 1: inv = cv2.resize(inv, (bw * s, bh * s), interpolation=cv2.INTER_LINEAR)
    roi = dst[Y0:Y0 + bh * s, X0:X0 + bw * s]
    roi[:] = cv2.multiply(roi, cv2.merge([inv, inv, inv]), scale=1 / 255.0)


def _remap(dst, X0, Y0, bw, bh, s, mx, my):
    """réfraction : décale les pixels déjà dessinés de (mx, my) px (champs à l'échelle 1/s, nuls aux bords de la fenêtre)"""
    w, h = bw * s, bh * s
    mx = cv2.resize(np.ascontiguousarray(mx, np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    my = cv2.resize(np.ascontiguousarray(my, np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    mx += np.arange(X0, X0 + w, dtype=np.float32)[None, :]
    my += np.arange(Y0, Y0 + h, dtype=np.float32)[:, None]
    dst[Y0:Y0 + h, X0:X0 + w] = cv2.remap(dst, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def _refr_ring(dst, cx, cy, R, wd, amp, flat=1.0):
    """anneau d'onde de choc : lentille annulaire de rayon R (px), largeur wd, amplitude amp (px)"""
    if amp < 0.5 or R < 1.0: return
    m = R + 2.8 * wd + 2
    c = _roi(dst, cx - m, cy - m * flat - 2, cx + m, cy + m * flat + 2, 2)
    if c is None: return
    X0, Y0, bw, bh = c
    X, Y = _xy(X0, Y0, bw, bh, 2)
    dx = X - cx; dy = (Y - cy) / flat
    r = np.sqrt(dx * dx + dy * dy) + 1e-3
    q = (r - R) / wd
    d = (amp * 1.65) * q * np.exp(-q * q) / r
    _remap(dst, X0, Y0, bw, bh, 2, dx * d, dy * d * flat)


def _refr_pinch(dst, cx, cy, R, amp):
    """aspiration vers (cx, cy) dans un disque de rayon R : amp > 0 aspire, < 0 repousse"""
    if abs(amp) < 0.5 or R < 4: return
    c = _roi(dst, cx - R, cy - R, cx + R, cy + R, 2)
    if c is None: return
    X0, Y0, bw, bh = c
    X, Y = _xy(X0, Y0, bw, bh, 2)
    dx = X - cx; dy = Y - cy
    q = np.sqrt(dx * dx + dy * dy) / R
    k = amp * np.clip(1 - q, 0, 1) ** 2 * np.clip(q * 4, 0, 1) / (q * R + 1e-3)
    _remap(dst, X0, Y0, bw, bh, 2, dx * k, dy * k)


def _sglow(dst, x, y, rx, ry=None, col=(255, 255, 255), gain=1.0, p=2.0, rot=0.0):
    """halo doux fondu en mode « écran » (rot en degrés)"""
    if ry is None: ry = rx
    if rx < 0.7 or ry < 0.7 or gain <= 0.004: return
    col = np.asarray(col, np.float32)
    R = max(rx, ry) if rot else None
    ex, ey = (R, R) if rot else (rx, ry)
    if max(ex, ey) > 380:                        # grand halo : calculé directement dans la fenêtre visible, au quart
        c = _roi(dst, x - ex, y - ey, x + ex, y + ey, 4)
        if c is None: return
        X0, Y0, bw, bh = c
        X, Y = _xy(X0, Y0, bw, bh, 4)
        dx = X - x; dy = Y - y
        if rot:
            cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            dx, dy = dx * cr + dy * sr, -dx * sr + dy * cr
        g = np.clip(1 - np.sqrt((dx / rx) ** 2 + (dy / ry) ** 2), 0, 1) ** p
        _put(dst, X0, Y0, 4, g[..., None] * (col * gain))
        return
    t = gfx.glow_tex(256, p)
    if rot:
        w = h = int(2 * R) + 2
        M = cv2.getRotationMatrix2D((128, 128), -rot, 1.0)
        S = np.array([[2 * rx / 256.0, 0, 0], [0, 2 * ry / 256.0, 0], [0, 0, 1.0]])
        A = np.vstack([M, [0, 0, 1]])
        cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        Rm = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1.0]])
        T0 = np.array([[1, 0, -128], [0, 1, -128], [0, 0, 1.0]]); T1 = np.array([[1, 0, w / 2], [0, 1, h / 2], [0, 0, 1.0]])
        m = cv2.warpAffine(t, (T1 @ Rm @ S @ T0)[:2], (w, h), flags=cv2.INTER_LINEAR)
    else:
        w, h = max(2, int(2 * rx)), max(2, int(2 * ry))
        m = cv2.resize(t, (w, h), interpolation=cv2.INTER_AREA if w < 128 else cv2.INTER_LINEAR)
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    c = gfx.clip_roi(x0, y0, w, h, dst.shape[1], dst.shape[0])
    if c is None: return
    x1, y1, x2, y2 = c
    m = m[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    img = cv2.merge([cv2.convertScaleAbs(m, alpha=gain * float(col[k]) / 255.0) for k in range(3)])
    roi = dst[y1:y2, x1:x2]
    roi[:] = cv2.add(roi, cv2.multiply(img, cv2.bitwise_not(roi), scale=1 / 255.0))


def _ring_light(dst, cx, cy, R, wd, flat, col, alpha):
    if alpha <= 0.01 or R < 2: return
    a = np.linspace(0, 2 * math.pi, 73, dtype=np.float32)
    pts = np.stack([cx + np.cos(a) * R, cy + np.sin(a) * R * flat], 1)
    c = tuple(float(v) for v in col)
    line_mask_draw(dst, [pts], c, width=max(2.0, wd), alpha=alpha * 0.6, blur=max(1.5, wd * 1.1))
    line_mask_draw(dst, [pts], (255, 255, 255), width=max(1.2, wd * 0.3), alpha=alpha * 0.3, blur=max(1.0, wd * 0.35))


def _ground_light(dst, cam, x, y_sol, r, col, gain, plat=0.24):
    """flaque de lumière sur le sol (ellipse aplatie)"""
    sx, sy = cam.w2s(x, y_sol)
    _sglow(dst, sx, sy, r * cam.z, r * cam.z * plat, col, gain, p=1.6)


# ---- volutes
_PUFF = {}


def _puff(k):
    t = _PUFF.get(k)
    if t is None:
        n = 96
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        u = (xx + 0.5) / n * 2 - 1; v = (yy + 0.5) / n * 2 - 1
        nz = gfx.fbm(n, n, 7100 + k, octaves=4, base=3)
        nz2 = gfx.fbm(n, n, 7200 + k, octaves=4, base=6)
        rr = np.hypot(u, v)
        al = np.clip((1.18 - rr * (1.0 + 0.9 * (nz - 0.5)) * 1.3) * 1.5, 0, 1)
        al = al * al * (3 - 2 * al) * (0.72 + 0.28 * nz2) * np.clip((1 - rr) * 5, 0, 1)
        sh = np.clip(0.5 - 0.75 * v + 1.3 * (nz2 - 0.5), 0, 1)       # 1 = face éclairée (haut), 0 = ombre (bas)
        t = _PUFF[k] = (al.astype(np.float32), sh.astype(np.float32))
    return t


def _stamp_puff(col, a, k, cx, cy, rad, alpha, clair, ombre):
    """dépose une volute (coordonnées et rayon en pixels du tampon)"""
    w = int(2 * rad)
    if w < 2 or alpha <= 0.004: return
    al, sh = _puff(k % 6)
    if (k // 6) % 2: al, sh = al[:, ::-1], sh[:, ::-1]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - w / 2))
    c = gfx.clip_roi(x0, y0, w, w, a.shape[1], a.shape[0])
    if c is None: return
    x1, y1, x2, y2 = c
    al = cv2.resize(np.ascontiguousarray(al), (w, w), interpolation=cv2.INTER_AREA if w < 96 else cv2.INTER_LINEAR)[y1 - y0:y2 - y0, x1 - x0:x2 - x0] * alpha
    sh = cv2.resize(np.ascontiguousarray(sh), (w, w), interpolation=cv2.INTER_AREA if w < 96 else cv2.INTER_LINEAR)[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    lit = ombre[None, None, :] + (clair - ombre)[None, None, :] * sh[..., None]
    A = al[..., None]
    col[y1:y2, x1:x2] = col[y1:y2, x1:x2] * (1 - A) + lit * A
    a[y1:y2, x1:x2] = a[y1:y2, x1:x2] * (1 - al) + al


def _volutes(dst, items, clair, ombre, s=2):
    """items : [(sx, sy, rayon_px, alpha, variante)] en pixels écran, du plus loin au plus près"""
    items = [it for it in items if it[3] > 0.004 and it[2] > 1.5]
    if not items: return
    x0 = min(it[0] - it[2] for it in items); x1 = max(it[0] + it[2] for it in items)
    y0 = min(it[1] - it[2] for it in items); y1 = max(it[1] + it[2] for it in items)
    c = _roi(dst, x0 - 2, y0 - 2, x1 + 2, y1 + 2, s)
    if c is None: return
    X0, Y0, bw, bh = c
    col = np.zeros((bh, bw, 3), np.float32); a = np.zeros((bh, bw), np.float32)
    for (sx, sy, rad, al, k) in items:
        _stamp_puff(col, a, k, (sx - X0) / s, (sy - Y0) / s, rad / s, al, clair, ombre)
    _over(dst, X0, Y0, s, col, a)


def _pous_pal(c):
    if isinstance(c, str) and c in POUSSIERES:
        a, b = POUSSIERES[c]
        return np.array(hexc(a), np.float32), np.array(hexc(b), np.float32)
    o = _c3(c)
    return o, o * 0.45


# ---- étincelles (traits chauds)
def _sparks(dst, cam, age, seed, x, y, n, speed, ang, spread, g, life, col, floor=None, size=1.0, drag=0.05):
    if n <= 0: return
    r = rng(seed)
    A = r.random((int(n), 5))
    o, m = _pal(col)
    bins = {}
    for i in range(int(n)):
        lf = life * (0.4 + 0.6 * A[i, 2])
        if age >= lf or age < 0: continue
        a = math.radians(ang + (A[i, 0] - 0.5) * spread)
        v = speed * (0.25 + 0.95 * A[i, 1] ** 0.7)
        tb = max(0.0, age - (0.9 + 0.9 * A[i, 3]))
        pts = []
        for tt in (age, tb):
            k = (1 - math.exp(-drag * tt)) / drag
            px = x + math.cos(a) * v * k; py = y + math.sin(a) * v * k - 0.5 * g * tt * tt
            if floor is not None and py < floor: py = floor + (floor - py) * 0.3
            pts.append(cam.w2s(px, py))
        if abs(pts[0][0] - pts[1][0]) + abs(pts[0][1] - pts[1][1]) < 1.0:
            pts[1] = (pts[1][0] + 1.0, pts[1][1])
        b = min(2, int((1 - age / lf) ** 0.8 * 3))
        bins.setdefault(b, []).append(pts)
    wd = max(1.4, cam.z * 0.3 * size)
    for b, segs in bins.items():
        al = (b + 0.7) / 3.0
        hot = o + (BLANC - o) * (0.25 + 0.3 * b)
        line_mask_draw(dst, segs, tuple(float(v) for v in o), width=wd * 2.4, alpha=0.5 * al, blur=wd * 1.2)
        line_mask_draw(dst, segs, tuple(float(v) for v in hot), width=wd, alpha=min(1.0, al + 0.15), blur=0.5)


# ---- éclairs
def _bolt_path(r, p0, p1, rough=0.2, depth=5):
    pts = [np.asarray(p0, np.float32), np.asarray(p1, np.float32)]
    for _ in range(depth):
        new = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            d = b - a
            L = float(math.hypot(d[0], d[1])) or 1.0
            off = (r.random() - 0.5) * 2 * rough * L
            new.append((a + b) / 2 + np.array([-d[1], d[0]], np.float32) / L * off)
            new.append(b)
        pts = new
    return np.array(pts, np.float32)


def _draw_bolts(dst, paths, col, wd, alpha):
    if not paths or alpha <= 0.01: return
    o, m = _pal(col)
    line_mask_draw(dst, paths, tuple(float(v) for v in o), width=wd * 3.2, alpha=0.5 * alpha, blur=wd * 2.2)
    line_mask_draw(dst, paths, tuple(float(v) for v in m), width=wd * 1.5, alpha=0.9 * alpha, blur=wd * 0.6)
    line_mask_draw(dst, paths, (255, 255, 255), width=max(1.0, wd * 0.6), alpha=alpha, blur=0.0)


def _bolt_between(r, p0, p1, branches=2, rough=0.2):
    main = _bolt_path(r, p0, p1, rough)
    out = [main]
    L = float(np.hypot(*(np.asarray(p1, np.float32) - np.asarray(p0, np.float32))))
    for _ in range(branches):
        i = int(r.integers(3, max(4, len(main) - 3)))
        d = main[min(len(main) - 1, i + 2)] - main[i]
        a = math.atan2(d[1], d[0]) + (r.random() - 0.5) * 1.8
        ln = L * (0.12 + 0.22 * r.random())
        out.append(_bolt_path(r, main[i], main[i] + np.array([math.cos(a), math.sin(a)], np.float32) * ln, rough * 1.2, 3))
    return out


# ---- trajectoire balistique avec rebonds (forme fermée)
def _traj(x0, y0, vx, vy, g, t, floor=None, e=0.42, fr=0.55):
    nb = 0
    while True:
        if floor is None or g <= 0:
            return x0 + vx * t, y0 + vy * t - 0.5 * g * t * t, vx, vy - g * t, nb
        if y0 < floor: y0 = floor
        th = (vy + math.sqrt(vy * vy + 2 * g * (y0 - floor))) / g
        if t < th:
            return x0 + vx * t, y0 + vy * t - 0.5 * g * t * t, vx, vy - g * t, nb
        x0 += vx * th; vy = -(vy - g * th) * e; vx *= fr; y0 = floor; t -= th; nb += 1
        if vy < 0.5 or nb >= 4:
            return x0, floor, 0.0, 0.0, nb


def _chunks(dst, cam, age, seed, x, y, n, speed, ang, spread, g, floor, mat, size, life, shape='bloc', glow=None):
    """éclats solides (blocs ou cristaux) : gravité, rebonds, rotation, flou de mouvement, face éclairée"""
    if n <= 0: return
    r = rng(seed)
    A = r.random((int(n), 9))
    c0, c1, c2 = [tuple(float(v) for v in hexc(h)) for h in MATIERES.get(mat, MATIERES['beton'])]
    z = cam.z
    for i in range(int(n)):
        a = math.radians(ang + (A[i, 0] - 0.5) * spread)
        v = speed * (0.35 + 0.8 * A[i, 1])
        sz = size * (0.5 + 1.5 * A[i, 2] ** 2.2) * z
        lf = life * (0.7 + 0.3 * A[i, 8])
        if age >= lf or sz < 0.8: continue
        px, py, vx, vy, nb = _traj(x, y, math.cos(a) * v, math.sin(a) * v, g, age, floor)
        rest = (vx == 0.0 and vy == 0.0)
        spin = (A[i, 3] - 0.5) * 1.4
        rot = A[i, 4] * 6.28 + spin * (age if not rest else age * 0.15)
        al = min(1.0, (lf - age) / max(1.0, 0.25 * lf))
        nv = 4 + int(A[i, 5] * 3)
        rs = rng(seed * 31 + i)
        if shape == 'cristal':
            lng = 1.0 + 1.6 * A[i, 6]
            loc = np.array([[lng, 0.0], [0.15, 0.42], [-0.55 * lng, 0.0], [0.15, -0.42]], np.float32) * sz
        else:
            aa = np.sort(rs.random(nv)) * 6.283
            rr = 0.6 + 0.5 * rs.random(nv)
            loc = np.stack([np.cos(aa) * rr, np.sin(aa) * rr * (0.55 + 0.4 * A[i, 6])], 1).astype(np.float32) * sz
        cr, sr = math.cos(rot), math.sin(rot)
        sx, sy = cam.w2s(px, py)
        P = np.stack([sx + loc[:, 0] * cr - loc[:, 1] * sr, sy + loc[:, 0] * sr + loc[:, 1] * cr], 1).astype(np.float32)
        if not rest:
            qx, qy = cam.w2s(px - vx * 0.7, py - vy * 0.7)
            if math.hypot(qx - sx, qy - sy) > sz * 0.6:                    # flou de mouvement : enveloppe balayée
                hull = cv2.convexHull(np.vstack([P, P + np.array([qx - sx, qy - sy], np.float32)]))[:, 0, :]
                fill_poly(dst, hull, c1, 0.4 * al, blur=1.0)
        fill_poly(dst, P, c2 if shape == 'cristal' else c1, al, blur=0.5)
        ctr = P.mean(0)
        if shape == 'cristal':
            fill_poly(dst, np.array([P[0], P[1], P[2]], np.float32), c1, al * 0.9, blur=0.4)
            if glow is not None:
                line_mask_draw(dst, [np.array([P[0], P[1], P[2]], np.float32)], tuple(float(v) for v in glow), width=max(1.2, sz * 0.12), alpha=0.85 * al, blur=0.6)
                if A[i, 7] > 0.6: _sglow(dst, float(P[0][0]), float(P[0][1]), sz * 0.8, None, glow, 0.7 * al)
        else:
            hi = ctr + (P - ctr) * 0.62 + np.array([-sz * 0.12, -sz * 0.2], np.float32)       # face du dessus, éclairée
            fill_poly(dst, hi.astype(np.float32), c0, al * 0.7, blur=0.8)
            lo = ctr + (P - ctr) * 0.9
            lo = lo[lo[:, 1] > ctr[1]]
            if len(lo) >= 2:
                line_mask_draw(dst, [lo], c2, width=max(1.0, sz * 0.16), alpha=0.6 * al, blur=0.5, additive=False)


# ------------------------------------------------------------------------------------------------ impacts
@fx('r_choc')
def r_choc(dst, cam, age, dur, seed, p):
    """IMPACT d'un coup. p : x, y, force (0..1), couleur, angle (degrés, sens où part le coup), r (rayon monde de l'onde),
    plat (1 = dans l'air, 0.3 = contre le sol), etincelles (nombre, défaut selon la force)"""
    age = float(age); t = age / max(1.0, dur); z = cam.z
    f = float(p.get('force', 0.6))
    x, y = cam.w2s(p['x'], p['y'])
    col = p.get('couleur', 'blanc'); o, m = _pal(col)
    R = p.get('r', 12 + 26 * f) * z
    flat = p.get('plat', 1.0)
    k = 1 - (1 - min(1.0, t * 1.1)) ** 3
    _refr_ring(dst, x, y, R * k, max(6.0, R * 0.17), (5 + 15 * f) * (z / 5.0) ** 0.6 * (1 - t) ** 1.4, flat)
    e0 = max(0.0, 1 - age / 3.4)
    ang = p.get('angle', 0.0)
    ux, uy = _dirs(cam, ang)
    if e0 > 0:
        g = 0.55 + 0.45 * f
        _sglow(dst, x, y, R * (0.75 + 0.25 * (1 - e0)), None, o, 0.75 * e0 * g)
        rotp = math.degrees(math.atan2(uy, ux)) + 90
        _sglow(dst, x, y, R * (1.25 + 0.3 * (1 - e0)), R * 0.09, m, 0.95 * e0 * g, p=1.4, rot=rotp)      # plan du choc
        _sglow(dst, x, y, R * 0.9, R * 0.05, BLANC, 0.6 * e0 * g, p=1.2, rot=rotp - 90)
        _sglow(dst, x, y, R * (0.3 + 0.07 * age), None, BLANC, 1.0 * min(1.0, e0 * 1.4), p=1.3)
    _ring_light(dst, x, y, R * k, max(2.0, R * 0.035), flat, m, 0.5 * (1 - t) ** 2.2 * (0.5 + 0.5 * f))
    n = p.get('etincelles', int(6 + 20 * f))
    _sparks(dst, cam, age, seed, p['x'], p['y'], n, 2.0 + 5.5 * f, ang, p.get('ouverture', 170), p.get('g', 0.2), dur * 0.95, p.get('couleur_etincelles', 'or' if col == 'blanc' else col),
            floor=p.get('sol'))


@fx('r_onde')
def r_onde(dst, cam, age, dur, seed, p):
    """ONDE DE CHOC qui déforme l'image. p : x, y, r (rayon final monde), r0, plat (1 air, ~0.25 au sol), force (0..1),
    epaisseur (fraction de r), couleur (None = presque invisible, juste la déformation), alpha"""
    age = float(age); t = min(1.0, age / max(1.0, dur)); z = cam.z
    x, y = cam.w2s(p['x'], p.get('y', 0.0))
    R1 = p.get('r', 60) * z; R0 = p.get('r0', 0.0) * z
    flat = p.get('plat', 1.0); f = float(p.get('force', 0.6))
    R = R0 + (R1 - R0) * (1 - (1 - t) ** 2.4)
    wd = max(7.0, p.get('epaisseur', 0.13) * R1)
    _refr_ring(dst, x, y, R, wd, (7 + 22 * f) * (z / 5.0) ** 0.6 * (1 - t) ** 1.2, flat)
    c = p.get('couleur')
    al = p.get('alpha', 0.22 if c is None else 0.7) * (1 - t) ** 1.7
    _ring_light(dst, x, y, R, wd * 0.3, flat, _pal(c)[1], al)


@fx('r_etincelles')
def r_etincelles(dst, cam, age, dur, seed, p):
    """ÉTINCELLES incandescentes (gravité, rebond au sol). p : x, y, n, vitesse (monde/image), dir (degrés), ouverture,
    g, couleur, sol (y du sol pour le rebond), taille"""
    _sparks(dst, cam, float(age), seed, p['x'], p['y'], p.get('n', 18), p.get('vitesse', 5.0), p.get('dir', 90.0), p.get('ouverture', 360.0),
            p.get('g', 0.3), float(dur), p.get('couleur', 'or'), floor=p.get('sol'), size=p.get('taille', 1.0))


@fx('r_poussiere')
def r_poussiere(dst, cam, age, dur, seed, p):
    """POUSSIÈRE / FUMÉE en volutes douces. p : x, y, n, taille (rayon monde d'une volute), couleur (sable, beton, terre, fumee,
    noire, blanche, sombre, feu ou '#hex'), dir (None = s'étale des deux côtés au ras du sol ; sinon angle de la poussée),
    vitesse, etale, montee (monde/image), alpha, ouverture (degrés autour de dir)"""
    age = float(age); z = cam.z
    n = int(p.get('n', 14)); r = rng(seed)
    A = r.random((n, 8))
    size = p.get('taille', 9.0); sp = p.get('vitesse', 2.2); spread = p.get('etale', 1.0); rise = p.get('montee', 0.22)
    dirr = p.get('dir'); op = p.get('alpha', 0.8); ouv = p.get('ouverture', 70.0)
    clair, ombre = _pous_pal(p.get('couleur', 'sable'))
    items = []
    for i in range(n):
        born = A[i, 0] * 0.22 * dur
        ta = age - born
        if ta <= 0: continue
        life = max(1.0, (dur - born) * (0.75 + 0.25 * A[i, 6]))
        u = ta / life
        if u >= 1: continue
        if dirr is None: a = math.radians(180 - 32 * A[i, 2] if A[i, 1] < 0.5 else 32 * A[i, 2])
        else: a = math.radians(dirr + (A[i, 2] - 0.5) * ouv)
        v = sp * (0.35 + 0.95 * A[i, 3])
        k = (1 - math.exp(-0.11 * ta)) / 0.11
        px = p['x'] + math.cos(a) * v * k * spread + (A[i, 4] - 0.5) * size * 0.9
        py = p.get('y', 0.0) + math.sin(a) * v * k + rise * ta * (0.4 + A[i, 5]) + size * 0.3 * A[i, 6]
        rad = size * (0.55 + 1.0 * (1 - math.exp(-ta * 0.2))) * (0.7 + 0.6 * A[i, 7]) + 0.02 * size * ta
        al = op * min(1.0, ta / 2.0) * (1 - u ** 1.6) ** 1.3
        sx, sy = cam.w2s(px, py)
        items.append((sx, sy, rad * z, al, i + seed % 12))
    _volutes(dst, items, clair, ombre)


@fx('r_debris')
def r_debris(dst, cam, age, dur, seed, p):
    """DÉBRIS solides. p : x, y, n, force (vitesse monde/image), dir, ouverture, g, sol (y du sol : rebonds), matiere (beton,
    pierre, terre, metal, bois, cristal), taille (monde)"""
    _chunks(dst, cam, float(age), seed, p['x'], p['y'], p.get('n', 12), p.get('force', 4.5), p.get('dir', 90.0), p.get('ouverture', 120.0),
            p.get('g', 0.3), p.get('sol', 0.0), p.get('matiere', 'beton'), p.get('taille', 3.0), float(dur))


# ------------------------------------------------------------------------------------------------ marques au sol
_DECAL = {}


def _crack_lines(r, R, n, n0=0.0):
    """fissures rayonnantes vues de dessus, centre (0, 0), rayon R -> [(polyline, épaisseur)]"""
    out = []
    for i in range(n):
        a = 6.283 * (i + 0.7 * r.random()) / n
        L = R * (0.55 + 0.45 * r.random())
        pts = [(math.cos(a) * n0 * R, math.sin(a) * n0 * R)]
        d = n0 * R; h = a
        stepn = R / 9.0
        while d < L:
            h += (r.random() - 0.5) * 0.9
            h = a + (h - a) * 0.8
            st = stepn * (0.6 + 0.8 * r.random())
            pts.append((pts[-1][0] + math.cos(h) * st, pts[-1][1] + math.sin(h) * st)); d += st
            if r.random() < 0.3 and d < L * 0.8:
                hb = h + (0.5 + 0.6 * r.random()) * (1 if r.random() < 0.5 else -1)
                b = [pts[-1]]
                for _ in range(int(2 + 3 * r.random())):
                    hb += (r.random() - 0.5) * 0.7
                    b.append((b[-1][0] + math.cos(hb) * stepn * 0.7, b[-1][1] + math.sin(hb) * stepn * 0.7))
                out.append((np.array(b, np.float32), 1.0))
        out.append((np.array(pts, np.float32), 2.0))
    return out


def _decal_tex(kind, seed, n):
    key = (kind, seed, n)
    t = _DECAL.get(key)
    if t is not None: return t
    N = 384; c = N / 2.0
    r = rng(seed)
    dark = np.zeros((N, N), np.uint8); light = np.zeros((N, N), np.uint8)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    u = (xx - c) / c; v = (yy - c) / c
    rr = np.hypot(u, v)
    if kind == 'cratere':
        nz = gfx.fbm(N, N, seed + 5, octaves=4, base=5)
        ra = rr * (1 + 0.22 * (nz - 0.5))
        bowl = np.clip(1 - (ra / 0.62) ** 2, 0, 1)
        d = 0.72 * bowl ** 0.7 * (0.75 + 0.35 * np.clip(v + 0.3, 0, 1))          # la paroi proche (bas) est dans l'ombre
        d += 0.3 * np.exp(-((ra - 0.66) / 0.05) ** 2) * np.clip(-v * 1.5 + 0.2, 0, 1)   # ombre derrière la lèvre du fond
        l = 0.55 * np.exp(-((ra - 0.64) / 0.045) ** 2) * np.clip(v * 1.6 + 0.35, 0, 1)   # lèvre proche éclairée
        l += 0.22 * np.exp(-((ra - 0.36) / 0.13) ** 2) * np.clip(-v * 2.2, 0, 1)         # paroi du fond qui prend la lumière
        dark = np.clip(d * 255, 0, 255).astype(np.uint8); light = np.clip(l * 255, 0, 255).astype(np.uint8)
        lines = _crack_lines(r, c * 0.98, n, 0.58)
        for _ in range(26):                                                      # gravats autour
            a = r.random() * 6.283; d0 = (0.6 + 0.38 * r.random()) * c; s = 2.5 + 5 * r.random()
            px, py = c + math.cos(a) * d0, c + math.sin(a) * d0
            pts = np.array([(px + math.cos(b) * s * (0.6 + 0.6 * r.random()), py + math.sin(b) * s * (0.6 + 0.6 * r.random())) for b in np.sort(r.random(5)) * 6.283], np.int32)
            cv2.fillPoly(light, [pts], 200, lineType=cv2.LINE_AA)
            cv2.fillPoly(dark, [pts + np.array([1, 3])], 150, lineType=cv2.LINE_AA)
    else:
        lines = _crack_lines(r, c * 0.97, n, 0.0)
        cv2.circle(dark, (int(c), int(c)), 9, 120, -1, lineType=cv2.LINE_AA)
    for pts, th in lines:
        q = (pts + c).astype(np.int32)
        m = len(q)
        for j in range(m - 1):
            w = max(1, int(round(th * (2.4 - 1.6 * j / max(1, m - 1)))))
            cv2.line(light, tuple(int(vv) for vv in q[j] + np.array([1, 2])), tuple(int(vv) for vv in q[j + 1] + np.array([1, 2])), 150, w, cv2.LINE_AA)
        for j in range(m - 1):
            w = max(1, int(round(th * (2.4 - 1.6 * j / max(1, m - 1)))))
            cv2.line(dark, tuple(int(vv) for vv in q[j]), tuple(int(vv) for vv in q[j + 1]), 255, w, cv2.LINE_AA)
    light = cv2.subtract(light, dark)
    dark = cv2.GaussianBlur(dark, (0, 0), 0.7); light = cv2.GaussianBlur(light, (0, 0), 0.7)
    if len(_DECAL) > 48: _DECAL.clear()
    _DECAL[key] = (dark, light)
    return dark, light


def _decal(dst, cam, age, dur, seed, p, kind):
    age = float(age); z = cam.z
    x, y = cam.w2s(p['x'], p.get('y', 0.0))
    r = p.get('r', 22.0)
    plat = p.get('plat', 0.26)
    grow = min(1.0, (age + 1.0) / max(1.0, p.get('pousse', 3.0)))
    al = _env(age, dur, 0.0, p.get('fin', 12.0)) * p.get('alpha', 1.0)
    if al <= 0.01: return
    k = 0.45 + 0.55 * grow
    w = int(2 * r * z * k); h = int(2 * r * z * k * plat)
    if w < 6 or h < 3 or w > 6000: return
    dark, light = _decal_tex(kind, seed if p.get('graine') is None else int(p['graine']), int(p.get('n', 7 if kind == 'fissure' else 9)))
    it = cv2.INTER_AREA if w < 384 else cv2.INTER_LINEAR
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    if gfx.clip_roi(x0, y0, w, h, dst.shape[1], dst.shape[0]) is None: return
    dk = cv2.resize(dark, (w, h), interpolation=it); lt = cv2.resize(light, (w, h), interpolation=it)
    gfx.blend_mask(dst, lt, p.get('clair', (188, 196, 204)), x0, y0, 0.72 * al)
    gfx.blend_mask(dst, dk, p.get('fonce', (16, 15, 18)), x0, y0, 0.92 * al)
    lu = p.get('lueur')
    if lu is not None:                               # fissures / cratère incandescents qui refroidissent
        e = max(0.0, 1 - age / max(1.0, p.get('lueur_duree', 45.0)))
        if e > 0:
            o, m = _pal(lu)
            hot = cv2.GaussianBlur(dk, (0, 0), max(1.0, z * 0.5))
            gfx.add_mask(dst, hot, tuple(float(v) for v in o), x0, y0, 0.9 * e)
            gfx.add_mask(dst, dk, tuple(float(v) for v in m), x0, y0, 0.8 * e * e)


@fx('r_fissure')
def r_fissure(dst, cam, age, dur, seed, p):
    """FISSURES au sol (marque persistante : donner une longue durée). p : x, y (sol), r (rayon monde), n (branches), plat,
    lueur (couleur : fissures incandescentes), lueur_duree, pousse (images pour s'ouvrir), fin (fondu de sortie)"""
    _decal(dst, cam, age, dur, seed, p, 'fissure')


@fx('r_cratere')
def r_cratere(dst, cam, age, dur, seed, p):
    """CRATÈRE au sol (marque persistante). p : x, y (sol), r, n (fissures autour), plat, lueur, lueur_duree, pousse, fin"""
    _decal(dst, cam, age, dur, seed, p, 'cratere')


# ------------------------------------------------------------------------------------------------ explosion
def _fireball(dst, cam, age, dur, seed, x, y, R, heat_dur, smoke=True, rise=0.35, power=1.0):
    """boule de feu turbulente (px écran) qui se refroidit en fumée sombre et monte"""
    t = age / max(1.0, dur)
    grow = 1 - math.exp(-age / max(1.0, heat_dur * 0.35))
    Rt = R * (0.3 + 0.7 * grow) * (1 + 0.7 * t)
    cy = y - rise * age * cam.z * (0.3 + 0.7 * t)
    s = 2 if Rt < 420 else 3
    c = _roi(dst, x - Rt * 1.5, cy - Rt * 1.5, x + Rt * 1.5, cy + Rt * 1.5, s)
    if c is None: return
    X0, Y0, bw, bh = c
    X, Y = _xy(X0, Y0, bw, bh, s)
    dx = (X - x) / Rt; dy = (Y - cy) / Rt
    sc = 70.0 / max(20.0, Rt) * 1.0
    so = (seed * 37) % 256
    rr = np.sqrt(dx * dx + dy * dy) * (0.8 + 0.45 * _samp(2, (X - x) * sc * 0.45 + so, (Y - cy) * sc * 0.45 + age * 0.6, (bh, bw)))
    n = 0.62 * _samp(0, (X - x) * sc * 0.9 + so, (Y - cy) * sc * 0.9 + age * 2.2, (bh, bw)) + 0.38 * _samp(1, (X - x) * sc * 1.9 - age * 1.3, (Y - cy) * sc * 1.9 + so + age * 3.1, (bh, bw))
    n2 = _samp(3, (X - x) * sc * 2.6 + so, (Y - cy) * sc * 2.6 - age * 1.7, (bh, bw))
    heat = max(0.0, 1 - age / max(1.0, heat_dur))
    if smoke:
        ds = np.clip((1.12 - rr ** 2.0) * (0.38 + 1.05 * n) - 0.12, 0, 1)
        a = np.clip(ds * 2.0, 0, 1) * min(1.0, age / 7.0) * (1 - t ** 1.5) ** 1.2 * 0.9
        shade = np.clip(0.5 - 0.6 * dy + 1.1 * (n2 - 0.5), 0, 1)[..., None]
        lo = np.array([26, 24, 28], np.float32); hi = np.array([112, 104, 110], np.float32)
        lit = lo + (hi - lo) * shade
        lit = lit + np.array([14, 60, 150], np.float32) * (heat * 0.9) * np.clip(1.1 - rr, 0, 1)[..., None]       # dessous rougi par le feu
        _over(dst, X0, Y0, s, lit * a[..., None], a)
    if heat > 0.01:
        df = np.clip((1.05 - rr ** 2.2) * (0.4 + 1.15 * n) - 0.12 - 0.85 * (1 - heat) ** 1.6, 0, 1)
        T = df ** 1.15 * (0.3 + 1.7 * heat ** 0.9) * (0.45 + 1.0 * n2) * power * (1.25 - 0.55 * np.clip(rr, 0, 1))
        T = T + 1.2 * max(0.0, 1 - age / 5.0) * np.clip(1 - rr, 0, 1)
        _put(dst, X0, Y0, s, _feu(T.astype(np.float32)), bloom=0.5)


@fx('r_explosion')
def r_explosion(dst, cam, age, dur, seed, p):
    """EXPLOSION : éclair blanc, boule de feu qui devient fumée, onde de choc, débris, étincelles, lumière au sol.
    p : x, y, r (rayon monde de la boule de feu, ~35), force (0..1), sol (y du sol), matiere (débris), debris (nombre),
    fumee (True), couleur (None = feu ; sinon énergie colorée : explosion d'énergie sans fumée)"""
    age = float(age); z = cam.z; t = age / max(1.0, dur)
    f = float(p.get('force', 0.8)); R = p.get('r', 35.0)
    x, y = cam.w2s(p['x'], p['y'])
    sol = p.get('sol', 0.0); col = p.get('couleur')
    hd = max(6.0, dur * 0.42)
    _refr_ring(dst, x, y, R * z * 3.2 * (1 - (1 - min(1.0, age / max(1.0, dur * 0.45))) ** 2.5), max(14.0, R * z * 0.45), (10 + 16 * f) * (z / 5.0) ** 0.6 * max(0.0, 1 - age / (dur * 0.45)) ** 1.6)
    lg = max(0.0, 1 - age / hd)
    if sol is not None and lg > 0:
        _ground_light(dst, cam, p['x'], sol, R * 4.5, _c3(col or 'feu'), 0.75 * lg * f)
    if col is None:
        _fireball(dst, cam, age, dur, seed, x, y, R * z, hd, smoke=p.get('fumee', True), power=0.8 + 0.4 * f)
    else:
        e = max(0.0, 1 - age / (dur * 0.6))
        _ball(dst, cam, age, seed, x, y, R * z * (0.5 + 0.9 * (1 - e ** 2)), col, False, power=1.3 * e ** 0.7, edge=0.0)
    e0 = max(0.0, 1 - age / 4.0)
    if e0 > 0:
        _sglow(dst, x, y, R * z * (1.6 + 1.2 * (1 - e0)), None, _pal(col or 'or')[1], 0.9 * e0)
        _sglow(dst, x, y, R * z * 0.9, None, BLANC, 1.0 * e0, p=1.2)
        _sglow(dst, x, y, R * z * 6.0, R * z * 0.12, BLANC, 0.5 * e0, p=1.3)
    nd = p.get('debris', int(10 + 14 * f))
    if nd:
        _chunks(dst, cam, age, seed + 3, p['x'], max(p['y'], (sol if sol is not None else p['y'])) + 1.0, nd, 3.5 + 5.5 * f, 90.0, 150.0, 0.3, sol, p.get('matiere', 'beton'), 2.4, dur * 1.0)
    _sparks(dst, cam, age, seed + 5, p['x'], p['y'], int(16 + 26 * f), 4.0 + 6.0 * f, 90.0, 300.0, 0.22, dur * 0.7, col or 'or', floor=sol)


# ------------------------------------------------------------------------------------------------ énergie
def _ball(dst, cam, age, seed, x, y, rpx, col, sombre=False, power=1.0, aspire=0, edge=1.0, arcs=0, light=True):
    """sphère d'énergie (px écran) : cœur blanc, bord coloré, couronne turbulente"""
    if rpx < 1.0 or power <= 0.01: return
    s = 2
    m = rpx * 3.4 + 6
    c = _roi(dst, x - m, y - m, x + m, y + m, s)
    if c is not None:
        X0, Y0, bw, bh = c
        X, Y = _xy(X0, Y0, bw, bh, s)
        dx = X - x; dy = Y - y
        rr = np.sqrt(dx * dx + dy * dy) / rpx
        an = np.arctan2(dy, dx + 1e-6)
        n = _samp(0, an * 40.744 + age * 2.0 + seed % 97, rr * 34.0 - age * 6.0, (bh, bw))
        core = np.exp(-(rr / 0.66) ** 4)
        rim = np.exp(-((rr - 0.92) / 0.2) ** 2)
        corona = np.exp(-np.maximum(rr - 0.85, 0) / 0.5) * (0.25 + 1.0 * n) * (rr > 0.6)
        if sombre:
            _dark(dst, X0, Y0, s, np.clip(np.exp(-(rr / 0.98) ** 6) * 1.1, 0, 1) * min(1.0, power))
            I = (1.0 * rim * edge + 0.7 * corona + 0.18 * np.exp(-rr / 1.3)) * power
            I = I + 0.35 * np.exp(-(rr / 0.5) ** 2) * (n - 0.3) * power       # reflets violets à l'intérieur
        else:
            I = (2.0 * core + 0.75 * rim * edge + 0.6 * corona + 0.3 * np.exp(-rr / 1.4)) * power
        _put(dst, X0, Y0, s, _ramp(np.maximum(I, 0), col), bloom=0.45)
    if aspire:
        r = rng(seed + 17)
        A = r.random((int(aspire), 4))
        segs = []
        for i in range(int(aspire)):
            ph = (age / (9.0 + 9.0 * A[i, 0]) + A[i, 1]) % 1.0
            a = A[i, 2] * 6.283 + 1.3 * ph
            d0 = rpx * (1.05 + 3.3 * (1 - ph) ** 1.4)
            d1 = d0 + rpx * (0.5 + 0.9 * (1 - ph))
            segs.append([(x + math.cos(a) * d0, y + math.sin(a) * d0), (x + math.cos(a - 0.1) * d1, y + math.sin(a - 0.1) * d1)])
        o, mm = _pal(col)
        line_mask_draw(dst, segs, tuple(float(v) for v in o), width=max(1.5, rpx * 0.05), alpha=0.5 * min(1.0, power), blur=max(1.2, rpx * 0.05))
        line_mask_draw(dst, segs, tuple(float(v) for v in mm), width=max(1.0, rpx * 0.018), alpha=0.75 * min(1.0, power), blur=0.6)
    if arcs:
        r = rng(seed + 31 + int(age / 2.0) * 13)
        paths = []
        for i in range(int(arcs)):
            a = r.random() * 6.283; b = a + (r.random() - 0.5) * 1.6
            p0 = (x + math.cos(a) * rpx * 0.9, y + math.sin(a) * rpx * 0.9)
            p1 = (x + math.cos(b) * rpx * (1.5 + 1.3 * r.random()), y + math.sin(b) * rpx * (1.5 + 1.3 * r.random()))
            paths.append(_bolt_path(r, p0, p1, 0.26, 4))
        _draw_bolts(dst, paths, col, max(1.0, rpx * 0.035), 0.9 * min(1.0, power))


@fx('r_boule')
def r_boule(dst, cam, age, dur, seed, p):
    """SPHÈRE D'ÉNERGIE (charge d'un kamehameha, boule lancée, point de collision). p : x, y, r (monde ; pilotable par clés
    [(âge, r)…] pour la faire grossir), couleur, sombre (True : cœur noir, bord coloré — énergie de Chronox), puissance,
    aspire (nombre de particules aspirées vers la boule), eclairs (arcs autour), sol (y du sol : lumière projetée), fadein, fadeout"""
    age = float(age)
    x = _kf(p, 'x', age); y = _kf(p, 'y', age)
    r = float(_kf(p, 'r', age, 8.0))
    e = _env(age, dur, p.get('fadein', 2.0), p.get('fadeout', 3.0)) * float(_kf(p, 'puissance', age, 1.0))
    pul = 1 + 0.05 * math.sin(age * 1.7 + seed)
    sx, sy = cam.w2s(x, y)
    sol = p.get('sol', 0.0)
    if sol is not None and e > 0.02:
        h = max(0.0, y - sol)
        _ground_light(dst, cam, x, sol, r * 4.0 + h * 0.6, _c3(p.get('couleur', 'bleu')), 0.6 * e / (1 + h / (r * 5.0 + 1)))
    _ball(dst, cam, age, seed, sx, sy, r * cam.z * pul, p.get('couleur', 'bleu'), bool(p.get('sombre', False)), e, p.get('aspire', 0), 1.0, p.get('eclairs', 0))


def _beam(dst, cam, age, seed, A, B, wpx, col, sombre=False, power=1.0, bulb=1.0, head=0.0, heat=1.0, arcs=0):
    """rayon d'énergie de A à B (px écran), largeur wpx : cœur blanc, halo, filaments qui filent, air qui ondule"""
    (ax, ay), (bx, by) = A, B
    L = math.hypot(bx - ax, by - ay)
    if L < 2.0 or wpx < 0.8 or power <= 0.01: return
    ux, uy = (bx - ax) / L, (by - ay) / L
    m = wpx * 4.0 + 10
    s = 2 if wpx < 56 else (3 if wpx < 110 else 4)            # gros plan : le rayon est flou de toute façon
    c = _roi(dst, min(ax, bx) - m, min(ay, by) - m, max(ax, bx) + m, max(ay, by) + m, s)
    if c is None: return
    X0, Y0, bw, bh = c
    X, Y = _xy(X0, Y0, bw, bh, s)
    dx = X - ax; dy = Y - ay
    U = dx * ux + dy * uy
    V = -dx * uy + dy * ux
    so = (seed * 53) % 256
    hw = wpx * 0.5
    ku = 50.0 / (3.2 * wpx); kv = 50.0 / (0.7 * wpx)
    su = np.clip(U / (hw * 1.2), 0, 1) * np.clip((L - U) / (hw * 1.2) + (1.0 if head > 0 else 0.0), 0, 1)
    if heat > 0:                                   # l'air chauffé ondule autour du rayon
        nh = _samp(2, U * ku * 0.6 - age * 9.0, V * ku * 0.9 + so, (bh, bw)) - 0.5
        d = nh * (heat * wpx * 0.5) * np.exp(-(V / (wpx * 1.9)) ** 2) * su
        _remap(dst, X0, Y0, bw, bh, s, -uy * d, ux * d)
    n = _samp(1, U * ku - age * 24.0 + so, V * kv, (bh, bw))
    wl = hw * (0.82 + 0.4 * _samp(0, U * ku * 0.35 - age * 11.0, so + 0.0 * V, (bh, bw)))
    aV = np.abs(V)
    halo = np.exp(-aV / (wl * 1.25))
    fil = n * np.exp(-(V / (wl * 1.35)) ** 2)
    if sombre:
        core = np.exp(-(V / (wl * 1.0)) ** 4)
        _dark(dst, X0, Y0, s, np.clip(core * su * 1.1 * min(1.0, power * 1.2), 0, 1))
        edge = np.exp(-((aV - wl * 1.02) / (wl * 0.3)) ** 2)
        I = (1.5 * edge * (0.5 + 0.9 * n) + 0.8 * np.exp(-aV / (wl * 1.9)) * (0.25 + n) + 0.45 * fil * (n > 0.62)) * su * power
    else:
        core = np.exp(-(V / (wl * 0.5)) ** 2)
        I = (1.75 * core * (0.8 + 0.4 * n) + 0.75 * halo * (0.25 + 1.3 * n) + 0.8 * fil * fil) * su * power
    if bulb > 0:
        I = I + bulb * power * (0.6 if sombre else 2.2) * np.exp(-(dx * dx + dy * dy) / (wpx * 0.95) ** 2)
    if head > 0:
        ex = X - bx; ey = Y - by
        I = I + head * power * (0.7 if sombre else 2.3) * np.exp(-(ex * ex + ey * ey) / (wpx * 1.05) ** 2)
    _put(dst, X0, Y0, s, _ramp(np.maximum(I, 0), col), bloom=0.4, sig=min(14.0, max(1.5, wpx * 0.7 / s)))
    if arcs and L > wpx * 3:
        r = rng(seed * 3 + int(age / 2.0) * 17)
        paths = []
        for i in range(int(arcs)):
            u0 = r.random() * (L - wpx * 2.5); ln = wpx * (1.2 + 1.8 * r.random())
            v0 = (r.random() - 0.5) * 1.5 * wpx; v1 = (r.random() - 0.5) * 2.2 * wpx
            p0 = (ax + ux * u0 - uy * v0, ay + uy * u0 + ux * v0); p1 = (ax + ux * (u0 + ln) - uy * v1, ay + uy * (u0 + ln) + ux * v1)
            paths.append(_bolt_path(r, p0, p1, 0.3, 4))
        _draw_bolts(dst, paths, col, max(1.0, wpx * 0.03), 0.85 * min(1.0, power))


def _beam_common(dst, cam, age, dur, seed, p, xa, ya, xb, yb, col, sombre, wd, front, power, impact=True):
    z = cam.z
    xe = xa + (xb - xa) * front; ye = ya + (yb - ya) * front
    A = cam.w2s(xa, ya); B = cam.w2s(xe, ye)
    sol = p.get('sol', 0.0)
    if sol is not None and power > 0.02:
        hm = max(0.0, (ya + ye) / 2 - sol)
        g = 0.55 * power / (1 + hm / 28.0)
        if g > 0.02:
            sx0, sy0 = cam.w2s(xa, sol); sx1, _ = cam.w2s(xe, sol)
            _sglow(dst, (sx0 + sx1) / 2, sy0, abs(sx1 - sx0) / 2 + wd * z * 3, (wd * 2.4 + hm * 0.35) * z * 0.3 + 6, _c3(col), g, p=1.5)
    _beam(dst, cam, age, seed, A, B, wd * z, col, sombre, power, p.get('bulbe', 1.0), 1.0 if front < 0.999 else p.get('tete', 0.0), p.get('chaleur', 1.0), p.get('eclairs', 3))
    if impact and front >= 0.999 and p.get('impact', True) and power > 0.05:      # le rayon s'écrase sur sa cible
        ux, uy = (A[0] - B[0]), (A[1] - B[1])
        nn = math.hypot(ux, uy) or 1.0
        rot = math.degrees(math.atan2(uy, ux)) + 90
        fl = 0.85 + 0.15 * math.sin(age * 2.3)
        _sglow(dst, B[0], B[1], wd * z * 2.6 * fl, wd * z * 0.9, _pal(col)[1], 0.9 * power, p=1.5, rot=rot)
        _sglow(dst, B[0], B[1], wd * z * 1.1, None, BLANC if not sombre else _pal(col)[1], 0.9 * power, p=1.3)
        _sparks(dst, cam, age % 7.0, seed + int(age / 7.0) * 3, xe, ye, 10, wd * 0.5 + 2.5, math.degrees(math.atan2(ya - ye, xa - xe)), 150.0, 0.12, 7.0, col)


@fx('r_faisceau')
def r_faisceau(dst, cam, age, dur, seed, p):
    """RAYON D'ÉNERGIE (kamehameha). p : x0, y0 (départ, mains) -> x1, y1 (cible) en monde, tous pilotables par clés
    [(âge, valeur)…] ; largeur (monde, ~10), couleur, sombre (rayon noir à bord coloré), pousse (images pour atteindre la
    cible : le front avance), fin (images de sortie : le rayon s'amincit), puissance, impact (True : éclat au bout),
    bulbe (boule au départ), chaleur (ondulation de l'air), sol (y du sol pour la lumière projetée, None = pas de sol)"""
    age = float(age)
    xa = _kf(p, 'x0', age); ya = _kf(p, 'y0', age); xb = _kf(p, 'x1', age); yb = _kf(p, 'y1', age)
    front = min(1.0, (age + 1.0) / max(1.0, p.get('pousse', 5.0)))
    front = 1 - (1 - front) ** 1.6
    out = _env(age, dur, 0.0, p.get('fin', 6.0))
    wd = float(_kf(p, 'largeur', age, 10.0)) * (0.25 + 0.75 * out) * (1 + 0.05 * math.sin(age * 1.9)) * min(1.0, 0.45 + age / 4.0)
    power = float(_kf(p, 'puissance', age, 1.0)) * out ** 0.6
    _beam_common(dst, cam, age, dur, seed, p, xa, ya, xb, yb, p.get('couleur', 'bleu'), bool(p.get('sombre', False)), wd, front, power)


@fx('r_duel')
def r_duel(dst, cam, age, dur, seed, p):
    """DUEL DE RAYONS : deux rayons qui se rencontrent, boule de collision au point de contact.
    p : xa, ya (mains de A) ; xb, yb (mains de B) ; u = position du choc de A (0) vers B (1), pilotable par clés
    [(âge, u)…] ; couleur_a, couleur_b, sombre_a, sombre_b, largeur (monde), pousse (images avant la rencontre),
    fin, puissance, sol"""
    age = float(age)
    xa = _kf(p, 'xa', age); ya = _kf(p, 'ya', age); xb = _kf(p, 'xb', age); yb = _kf(p, 'yb', age)
    u = float(_kf(p, 'u', age, 0.5))
    ps = max(1.0, p.get('pousse', 6.0))
    front = min(1.0, (age + 1.0) / ps)
    out = _env(age, dur, 0.0, p.get('fin', 6.0))
    wd = float(_kf(p, 'largeur', age, 10.0)) * (0.3 + 0.7 * out)
    power = float(_kf(p, 'puissance', age, 1.0)) * out ** 0.6
    cx = xa + (xb - xa) * u; cy = ya + (yb - ya) * u
    ca = p.get('couleur_a', 'bleu'); cb = p.get('couleur_b', 'rouge')
    _beam_common(dst, cam, age, dur, seed, p, xa, ya, cx, cy, ca, bool(p.get('sombre_a', False)), wd, front, power, impact=False)
    _beam_common(dst, cam, age, dur, seed + 7, p, xb, yb, cx, cy, cb, bool(p.get('sombre_b', False)), wd, front, power, impact=False)
    if front >= 0.999:
        sx, sy = cam.w2s(cx, cy)
        z = cam.z
        pul = 1 + 0.12 * math.sin(age * 1.3) + 0.06 * math.sin(age * 3.7)
        ph = (age % 9.0) / 9.0
        _refr_ring(dst, sx, sy, wd * z * (1.0 + 4.0 * ph), wd * z * 0.5, 9.0 * (1 - ph) * power)
        _ball(dst, cam, age, seed + 11, sx, sy, wd * z * 1.35 * pul, ca, False, power * 1.15, 0, 0.6, arcs=5)
        _sglow(dst, sx, sy, wd * z * 2.2 * pul, None, _pal(cb)[0], 0.55 * power)
        _sglow(dst, sx, sy, wd * z * 7.0, wd * z * 0.16, BLANC, 0.45 * power, p=1.3)
        _sparks(dst, cam, age % 6.0, seed + int(age / 6.0) * 5, cx, cy, 12, wd * 0.6 + 3.0, 90.0, 360.0, 0.1, 6.0, ca if int(age / 6.0) % 2 else cb)


def _flame(dst, cam, age, seed, x, y, w, h, col, power=1.0, hollow=0.0, speed=1.0, sombre=False, blackbody=False):
    """flammes qui montent autour d'un point au sol (aura, foyer). x, y = pied (monde), w demi-largeur, h hauteur (monde)"""
    if power <= 0.01: return
    z = cam.z
    sx, sy = cam.w2s(x, y)
    W_ = w * z; H_ = h * z
    s = 2
    c = _roi(dst, sx - W_ * 1.5, sy - H_ * 1.25, sx + W_ * 1.5, sy + H_ * 0.12, s)
    if c is None: return
    X0, Y0, bw, bh = c
    X, Y = _xy(X0, Y0, bw, bh, s)
    u = (X - sx) / W_
    v = (sy - Y) / H_                                            # 0 au sol, 1 en haut
    so = (seed * 29) % 256
    sway = 0.10 * np.sin(v * 5.0 - age * 0.55 * speed + so) * np.clip(v, 0, 1)
    wv = np.clip(1.0 - np.clip(v, 0, 1.2) / 1.12, 0, 1) ** 0.7 * (0.62 + 0.38 * np.clip(v * 3.2, 0, 1))
    e = np.clip(1 - np.abs(u - sway) / (wv + 1e-3), 0, 1) * np.clip((v + 0.06) * 14, 0, 1)
    kx = 50.0 / max(8.0, W_ * 0.8); ky = 50.0 / max(8.0, H_ * 0.62)
    n = 0.6 * _samp(0, (X - sx) * kx + so, (Y - sy) * ky + age * 7.5 * speed, (bh, bw)) + 0.4 * _samp(1, (X - sx) * kx * 2.2 - so, (Y - sy) * ky * 1.7 + age * 12.0 * speed, (bh, bw))
    I = np.clip(e ** 0.6 * (0.22 + 1.55 * n ** 1.5) - 0.17 - 0.4 * np.clip(v, 0, 1.2) ** 1.3, 0, None) * 2.0
    I = I + 0.3 * e ** 1.2 * np.clip(1 - v * 0.85, 0, 1)                                    # voile plus dense près du corps
    if hollow > 0:                                           # version « devant le perso » : seulement les bords
        I = I * np.clip((np.abs(u - sway) - 0.22 * hollow) / 0.3, 0, 1)
    I = (I * power).astype(np.float32)
    if sombre:
        _dark(dst, X0, Y0, s, np.clip(I * 0.95, 0, 0.93))
        I = np.clip(I - 0.3, 0, None) * np.clip(1.25 - e, 0, 1) * 1.8
    if blackbody:                                            # vraie flamme : cœur jaune, langues orange, pointes rouges
        I = np.clip(I, 0, 2.2) * (0.42 + 0.2 * np.clip(1 - v * 1.4, 0, 1)) + 0.25 * e ** 3 * np.clip(1 - v * 2.5, 0, 1)
        _put(dst, X0, Y0, s, _feu(I), bloom=0.5)
    else:
        _put(dst, X0, Y0, s, _ramp(I, col), bloom=0.55)


@fx('r_aura')
def r_aura(dst, cam, age, dur, seed, p):
    """AURA de flammes d'énergie autour d'un perso (attach=acteur : x, y = ses pieds). p : h (hauteur monde, ~1,5 fois le
    perso), l (demi-largeur monde), couleur, intensite (0..1,5 ; pilotable), sombre (aura noire à reflets colorés),
    devant (0..1 : creuse le centre — pour une copie en couche 'over' qui ne cache pas le perso), eclairs (arcs par image),
    etincelles (particules qui montent), sol (True : lumière au sol), fadein, fadeout, vitesse"""
    age = float(age)
    e = _env(age, dur, p.get('fadein', 4.0), p.get('fadeout', 6.0)) * float(_kf(p, 'intensite', age, 1.0))
    if e <= 0.01: return
    col = p.get('couleur', 'or'); h = p.get('h', 56.0); w = p.get('l', 22.0)
    x, y = p['x'], p['y']
    z = cam.z
    if p.get('sol', True) and not p.get('devant'):
        _ground_light(dst, cam, x, y, w * 2.6, _c3(col), 0.5 * e * (0.9 + 0.1 * math.sin(age * 1.1)))
    fl = 1 + 0.06 * math.sin(age * 0.9 + seed)
    _flame(dst, cam, age, seed, x, y - 1.0, w, h * fl, col, e, p.get('devant', 0.0), p.get('vitesse', 1.0), bool(p.get('sombre', False)))
    ne = int(p.get('etincelles', 8))
    if ne:
        r = rng(seed + 3)
        A = r.random((ne, 4))
        o, m = _pal(col)
        for i in range(ne):
            ph = (age / (16.0 + 14.0 * A[i, 0]) + A[i, 1]) % 1.0
            px = x + (A[i, 2] - 0.5) * 2.2 * w * (1 - 0.4 * ph) + math.sin(age * 0.3 + i) * 1.5
            py = y + ph * h * (0.7 + 0.5 * A[i, 3])
            sx, sy = cam.w2s(px, py)
            a = e * math.sin(ph * math.pi) ** 0.7
            _sglow(dst, sx, sy, z * 1.5, None, m, 0.9 * a, p=1.5)
    na = int(p.get('eclairs', 0))
    if na:
        r = rng(seed + 41 + int(age / 2.0) * 7)
        paths = []
        for i in range(na):
            x0 = x + (r.random() - 0.5) * 1.8 * w; y0 = y + r.random() * h * 0.75
            a = r.random() * 6.283; ln = w * (0.3 + 0.5 * r.random())
            paths.append(_bolt_path(r, cam.w2s(x0, y0), cam.w2s(x0 + math.cos(a) * ln, y0 + math.sin(a) * ln), 0.28, 4))
        _draw_bolts(dst, paths, p.get('couleur_eclairs', col), max(1.0, z * 0.16), 0.9 * e)


@fx('r_eclair')
def r_eclair(dst, cam, age, dur, seed, p):
    """ÉCLAIRS / ARCS ÉLECTRIQUES. Deux modes :
    - autour d'un point : x, y, r (rayon monde), n (arcs visibles à la fois) — crépitement (électricité d'Hanane) ;
    - d'un point à un autre : x, y -> x2, y2 (foudre, décharge), branches.
    p : couleur, epaisseur (monde, 0.45), rythme (images entre deux tracés, 2), alpha, lueur (halo au point)"""
    age = float(age)
    col = p.get('couleur', 'vert')
    al = p.get('alpha', 1.0) * _env(age, dur, 0.0, p.get('fadeout', 2.0))
    if al <= 0.01: return
    z = cam.z
    stp = max(0.5, p.get('rythme', 2.0))
    k = int(age / stp)
    fl = 0.65 + 0.35 * (1 - (age / stp - k))                    # chaque tracé naît vif puis faiblit
    r = rng(seed * 7 + k * 131)
    wd = max(1.0, p.get('epaisseur', 0.45) * z)
    x = _kf(p, 'x', age); y = _kf(p, 'y', age)
    paths = []
    if 'x2' in p:
        x2 = _kf(p, 'x2', age); y2 = _kf(p, 'y2', age)
        p0 = cam.w2s(x, y); p1 = cam.w2s(x2, y2)
        paths = _bolt_between(r, p0, p1, int(p.get('branches', 3)), p.get('zigzag', 0.17))
        _sglow(dst, p1[0], p1[1], wd * 9, None, _pal(col)[0], 0.6 * al * fl)
        _sglow(dst, p0[0], p0[1], wd * 6, None, _pal(col)[0], 0.4 * al * fl)
    else:
        R = p.get('r', 16.0); n = int(p.get('n', 4))
        for i in range(n):
            a = r.random() * 6.283; b = a + (r.random() - 0.5) * 2.4
            d0 = R * (0.05 + 0.5 * r.random()); d1 = R * (0.6 + 0.5 * r.random())
            p0 = cam.w2s(x + math.cos(a) * d0, y + math.sin(a) * d0)
            p1 = cam.w2s(x + math.cos(b) * d1, y + math.sin(b) * d1)
            paths += _bolt_between(r, p0, p1, 1, 0.26)
        if p.get('lueur', True):
            sx, sy = cam.w2s(x, y)
            _sglow(dst, sx, sy, R * z * 1.2, None, _pal(col)[0], 0.3 * al * fl)
    _draw_bolts(dst, paths, col, wd, al * fl)


@fx('r_teleport')
def r_teleport(dst, cam, age, dur, seed, p):
    """TÉLÉPORTATION (Chaos Control) : colonne de lumière qui se referme + image aspirée (réfraction) + anneau au sol.
    p : x, y (pieds), h (hauteur du perso monde, 34), couleur, sens (+1 = départ : la colonne se referme ; -1 = arrivée :
    elle s'ouvre), force"""
    age = float(age); t = min(1.0, age / max(1.0, dur)); z = cam.z
    sens = p.get('sens', 1)
    tt = t if sens > 0 else 1 - t
    col = p.get('couleur', 'cyan'); o, m = _pal(col)
    h = p.get('h', 34.0); f = p.get('force', 1.0)
    x, y = p['x'], p['y']
    sx, sy = cam.w2s(x, y + h * 0.5)
    _refr_pinch(dst, sx, sy, h * z * (1.3 - 0.5 * tt), (1 if sens > 0 else -1) * 16.0 * f * (z / 5.0) ** 0.5 * math.sin(min(1.0, tt * 1.15) * math.pi) ** 0.8)
    k = (1 - tt) ** 1.6                                         # la colonne : pleine au début, un fil à la fin
    wcol = h * z * (0.03 + 0.34 * k)
    hcol = h * z * (0.75 + 2.6 * tt ** 0.6)
    a = min(1.0, (1 - tt) * 2.2 + 0.15) * (1.0 if tt < 0.97 else (1 - tt) / 0.03)
    _sglow(dst, sx, sy, wcol * 3.2, hcol * 0.75, o, 0.55 * a * f, p=1.6)
    _sglow(dst, sx, sy, wcol * 1.3, hcol, m, 0.95 * a * f, p=1.3)
    _sglow(dst, sx, sy, max(1.5, wcol * 0.45), hcol * 1.1, BLANC, 1.0 * a * f, p=1.0)
    e0 = max(0.0, 1 - tt * 3.0)
    if e0 > 0:
        _sglow(dst, sx, sy, h * z * 2.6, h * z * 0.07, BLANC, 0.8 * e0 * f, p=1.3)
        _sglow(dst, sx, sy, h * z * 0.8, None, m, 0.7 * e0 * f)
    gx, gy = cam.w2s(x, y)
    _ring_light(dst, gx, gy, h * z * (0.2 + 1.3 * tt), max(2.0, z * 0.6), 0.26, m, 0.8 * (1 - tt) ** 1.5 * f)
    r = rng(seed)
    A = r.random((14, 3))
    segs = []
    for i in range(14):
        px = x + (A[i, 0] - 0.5) * h * 0.9 * (1 - 0.6 * tt)
        y0 = y + A[i, 1] * h * 0.6 + tt * h * (0.8 + 1.4 * A[i, 2])
        segs.append([cam.w2s(px, y0), cam.w2s(px, y0 + h * (0.12 + 0.3 * tt))])
    line_mask_draw(dst, segs, tuple(float(v) for v in m), width=max(1.2, z * 0.3), alpha=0.8 * (1 - tt) ** 0.8 * f, blur=0.7)


@fx('r_trainee')
def r_trainee(dst, cam, age, dur, seed, p):
    """TRAÎNÉE DE VITESSE lumineuse. Trois façons de donner le trajet :
    - pts=[(x, y)…] (du plus ancien au plus récent ; rempli par le moteur si attach=acteur et que le Director connaît ce kind) ;
    - x, y -> x2, y2 (dash rectiligne : la tête est en x2, y2) ;
    - x, y + vx, vy (monde/image) : ruban derrière le perso, opposé à sa vitesse (long = len images).
    p : l (largeur monde, 9), couleur, alpha, len, fadeout"""
    age = float(age); z = cam.z
    al = p.get('alpha', 0.9) * _env(age, dur, 0.0, p.get('fadeout', max(1.0, dur * 0.6)))
    if al <= 0.01: return
    pts = p.get('pts')
    if pts is None:
        if 'x2' in p: pts = [(p['x'], p['y']), (p['x2'], p['y2'])]
        else:
            ln = p.get('len', 8.0); vx = p.get('vx', 0.0); vy = p.get('vy', 0.0)
            pts = [(p['x'] - vx * ln, p['y'] - vy * ln), (p['x'], p['y'])]
    if len(pts) < 2: return
    P = np.array([cam.w2s(a, b) for (a, b) in pts], np.float32)
    if np.abs(P[-1] - P[0]).sum() < 3 and len(P) == 2: return
    if len(P) == 2: P = np.stack([P[0] + (P[1] - P[0]) * u for u in np.linspace(0, 1, 7)]).astype(np.float32)
    d = np.gradient(P, axis=0)
    nn = np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-4
    nrm = np.stack([-d[:, 1], d[:, 0]], 1) / nn
    u = np.linspace(0, 1, len(P), dtype=np.float32)[:, None]
    w = p.get('l', 9.0) * z * 0.5
    o, m = _pal(p.get('couleur', 'bleu'))
    for (kw, c, a, bl) in ((1.0, o, 0.55, w * 0.5), (0.55, m, 0.8, w * 0.2), (0.2, BLANC, 0.9, 1.0)):
        hw = w * kw * u ** 0.7
        poly = np.vstack([P + nrm * hw, (P - nrm * hw)[::-1]]).astype(np.float32)
        fill_poly(dst, poly, tuple(float(v) for v in c), a * al, blur=max(0.6, bl), additive=True)


@fx('r_vent')
def r_vent(dst, cam, age, dur, seed, p):
    """VITESSE en espace écran : traits de vent + (option) flou de filé. p : dir (degrés écran-monde : 0 = le vent file vers
    la droite, 180 vers la gauche, 90 vers le haut), n, vitesse (px/image), longueur (px), epaisseur, alpha, couleur,
    flou (px : flou de filé de TOUT ce qui est déjà dessiné — en couche 'under' il ne floute que le décor), fadein, fadeout"""
    age = float(age)
    e = _env(age, dur, p.get('fadein', 3.0), p.get('fadeout', 4.0))
    if e <= 0.01: return
    Hd, Wd = dst.shape[:2]
    a = math.radians(p.get('dir', 180.0))
    ux, uy = math.cos(a), -math.sin(a)
    fl = float(_kf(p, 'flou', age, 0.0)) * e
    if fl >= 2:
        k = int(fl) | 1
        if abs(ux) >= abs(uy): dst[:] = cv2.blur(dst, (k, 1))
        else: dst[:] = cv2.blur(dst, (1, k))
    n = int(p.get('n', 26))
    if n <= 0: return
    r = rng(seed)
    A = r.random((n, 5))
    sp = p.get('vitesse', 70.0); ln = p.get('longueur', 300.0); th = p.get('epaisseur', 2.2)
    diag = math.hypot(Wd, Hd)
    span = diag + ln * 2
    s = 2
    mask = np.zeros((Hd // s, Wd // s), np.uint8)
    for i in range(n):
        lat = (A[i, 0] - 0.5) * diag                             # position en travers
        v = sp * (0.6 + 0.8 * A[i, 1])
        along = ((A[i, 2] * span + age * v) % span) - span / 2
        L = ln * (0.4 + 1.0 * A[i, 3])
        cx = Wd / 2 + ux * along - uy * lat; cy = Hd / 2 + uy * along + ux * lat
        p0 = (int((cx - ux * L / 2) / s * 16), int((cy - uy * L / 2) / s * 16)); p1 = (int((cx + ux * L / 2) / s * 16), int((cy + uy * L / 2) / s * 16))
        cv2.line(mask, p0, p1, int(90 + 165 * A[i, 4]), max(1, int(round(th * (0.5 + A[i, 4]) / s))), cv2.LINE_AA, 4)
    kb = max(3, int(ln * 0.25 / s)) | 1
    mask = cv2.blur(mask, (kb, 1) if abs(ux) >= abs(uy) else (1, kb))
    mask = cv2.GaussianBlur(mask, (0, 0), 0.8)
    col = _c3(p.get('couleur', '#ffffff'))
    rgb = mask.astype(np.float32)[..., None] * (col / 255.0 * p.get('alpha', 0.5) * e * 3.0)
    _put(dst, 0, 0, s, rgb)


@fx('r_lueur')
def r_lueur(dst, cam, age, dur, seed, p):
    """LUMIÈRE projetée. p : x, y, r (rayon monde), couleur, intensite (pilotable), sol (True : flaque aplatie sur le sol,
    plat 0.24 ; False : halo rond), pulsation (0..1), fadein, fadeout, coeur (True : point blanc au centre)"""
    age = float(age)
    e = _env(age, dur, p.get('fadein', 2.0), p.get('fadeout', 4.0)) * float(_kf(p, 'intensite', age, 0.8))
    e *= 1 + p.get('pulsation', 0.0) * 0.5 * math.sin(age * 0.9 + seed)
    if e <= 0.01: return
    x = _kf(p, 'x', age); y = _kf(p, 'y', age, 0.0)
    r = float(_kf(p, 'r', age, 40.0)); col = _c3(p.get('couleur', 'or'))
    sx, sy = cam.w2s(x, y)
    if p.get('sol', True):
        _sglow(dst, sx, sy, r * cam.z, r * cam.z * p.get('plat', 0.24), col, e, p=1.6)
    else:
        _sglow(dst, sx, sy, r * cam.z, None, col, e, p=p.get('p', 2.0))
        if p.get('coeur'): _sglow(dst, sx, sy, r * cam.z * 0.22, None, BLANC, min(1.0, e * 1.2), p=1.4)


@fx('r_feu')
def r_feu(dst, cam, age, dur, seed, p):
    """FEU (Luna). mode :
    - 'foyer' : flammes qui brûlent sur place — x, y (base), l (demi-largeur), h (hauteur), fumee (True) ;
    - 'jet' : jet de flammes — x, y (départ), dir (degrés), l (longueur monde), largeur (au bout), pousse (images) ;
    - 'braises' : braises qui montent — x, y, l (demi-largeur de la zone), h (hauteur de montée), n.
    p : couleur ('feu' = vraie flamme corps noir ; sinon énergie colorée, ex. 'violet'), intensite, fadein, fadeout, sol"""
    age = float(age); z = cam.z
    mode = p.get('mode', 'foyer')
    e = _env(age, dur, p.get('fadein', 3.0), p.get('fadeout', 6.0)) * float(_kf(p, 'intensite', age, 1.0))
    if e <= 0.01: return
    col = p.get('couleur', 'feu'); bb = (col == 'feu')
    x = _kf(p, 'x', age); y = _kf(p, 'y', age)
    if mode == 'braises':
        n = int(p.get('n', 24)); r = rng(seed); A = r.random((n, 5))
        w = p.get('l', 40.0); h = p.get('h', 70.0)
        o, m = _pal('feu' if bb else col)
        for i in range(n):
            ph = (age / (40.0 + 50.0 * A[i, 0]) + A[i, 1]) % 1.0
            px = x + (A[i, 2] - 0.5) * 2 * w + math.sin(age * 0.07 + i * 1.7) * 5.0 * ph
            py = y + ph * h * (0.5 + 0.8 * A[i, 3])
            sx, sy = cam.w2s(px, py)
            a = e * math.sin(ph * math.pi) ** 0.6 * (0.6 + 0.4 * math.sin(age * 0.8 + i * 2.3))
            _sglow(dst, sx, sy, z * (1.8 + 1.6 * A[i, 4]), None, o, 0.8 * a, p=1.6)
            _sglow(dst, sx, sy, max(1.5, z * 0.7), None, m, 1.0 * a, p=1.2)
        return
    if mode == 'jet':
        L = p.get('l', 80.0); wend = p.get('largeur', 22.0)
        front = min(1.0, (age + 1.0) / max(1.0, p.get('pousse', 6.0)))
        ux, uy = _dirs(cam, p.get('dir', 0.0))
        ax, ay = cam.w2s(x, y)
        Lp = L * z * front
        m_ = wend * z * 1.2 + 8
        bx, by = ax + ux * Lp, ay + uy * Lp
        s = 2
        c = _roi(dst, min(ax, bx) - m_, min(ay, by) - m_, max(ax, bx) + m_, max(ay, by) + m_, s)
        if c is None: return
        X0, Y0, bw, bh = c
        X, Y = _xy(X0, Y0, bw, bh, s)
        dx = X - ax; dy = Y - ay
        U = dx * ux + dy * uy; V = -dx * uy + dy * ux
        uu = np.clip(U / max(1.0, Lp), 0, 1.15)
        hw = (0.3 + 0.7 * uu ** 0.8) * wend * z * 0.5
        so = (seed * 17) % 256
        kn = 46.0 / max(8.0, wend * z * 0.6)
        n = 0.6 * _samp(0, U * kn * 0.55 - age * 16.0 + so, V * kn, (bh, bw)) + 0.4 * _samp(1, U * kn * 1.1 - age * 25.0, V * kn * 1.8 + so, (bh, bw))
        env = np.clip(1 - np.abs(V) / (hw + 1e-3), 0, 1) * np.clip(U / (4.0 + z), 0, 1)
        T = np.clip(env ** 0.6 * (0.42 + 1.35 * n) - 0.16 - 0.6 * uu ** 2.0, 0, None) * 1.7 + 0.7 * env ** 2 * np.clip(1 - uu * 1.8, 0, 1)
        T = (T * e).astype(np.float32)
        sol = p.get('sol', 0.0)
        if sol is not None:
            gx, gy = cam.w2s(x + math.cos(math.radians(p.get('dir', 0.0))) * L * front * 0.5, sol)
            _sglow(dst, gx, gy, Lp * 0.6 + 10, wend * z * 0.5 + 6, _c3('feu' if bb else col), 0.4 * e, p=1.5)
        d = (n - 0.5) * wend * z * 0.12 * env
        _remap(dst, X0, Y0, bw, bh, s, -uy * d, ux * d)
        _put(dst, X0, Y0, s, _feu(T * 0.62) if bb else _ramp(T, col), bloom=0.55)
        return
    w = p.get('l', 14.0); h = p.get('h', 30.0)
    if p.get('sol', True):
        _ground_light(dst, cam, x, y, w * 3.0, _c3('feu' if bb else col), 0.5 * e * (0.85 + 0.15 * math.sin(age * 1.3 + seed)))
    if p.get('fumee', bb):
        r = rng(seed + 9); n = 12; A = r.random((n, 4))
        items = []
        for i in range(n):
            ph = (age / (40.0 + 24.0 * A[i, 0]) + A[i, 1]) % 1.0
            px = x + (A[i, 2] - 0.5) * w * 0.9 + math.sin(ph * 4 + i) * w * 0.3 * ph + ph * w * 0.8
            py = y + h * (0.55 + 1.9 * ph)
            sx, sy = cam.w2s(px, py)
            items.append((sx, sy, w * z * (0.4 + 1.0 * ph), 0.3 * e * math.sin(ph * math.pi) ** 0.8, i))
        items.sort(key=lambda it: it[1])
        _volutes(dst, items, *_pous_pal('feu'))
    _flame(dst, cam, age, seed, x, y - 0.5, w, h, col, e, 0.0, p.get('vitesse', 0.8), False, blackbody=bb)


@fx('r_cristal')
def r_cristal(dst, cam, age, dur, seed, p):
    """CRISTAL SOMBRE (Chronox). mode :
    - 'eclats' : éclats pointus projetés (gravité, rebonds) — x, y, n, force, dir, ouverture, taille, sol ;
    - 'pousse' : pics de cristal qui jaillissent du sol — x, y (sol), n, h (hauteur monde), l (étalement), pousse (images),
      fin (images de retrait à la fin), incline (degrés max).
    p : lueur (couleur des arêtes, 'cristal')"""
    age = float(age); z = cam.z
    gl = _pal(p.get('lueur', 'cristal'))[0]
    if p.get('mode', 'eclats') == 'eclats':
        _chunks(dst, cam, age, seed, p['x'], p['y'], p.get('n', 12), p.get('force', 5.0), p.get('dir', 90.0), p.get('ouverture', 140.0), p.get('g', 0.28),
                p.get('sol', 0.0), 'cristal', p.get('taille', 3.0), float(dur), shape='cristal', glow=gl)
        return
    n = int(p.get('n', 7)); r = rng(seed); A = r.random((n, 6))
    h = p.get('h', 34.0); l = p.get('l', 22.0)
    x, y = p['x'], p.get('y', 0.0)
    c0, c1, c2 = [tuple(float(v) for v in hexc(hx)) for hx in MATIERES['cristal']]
    out = _env(age, dur, 0.0, p.get('fin', 5.0))
    gx, gy = cam.w2s(x, y)
    _sglow(dst, gx, gy, l * z * 1.8, l * z * 0.4, gl, 0.45 * out)
    order = sorted(range(n), key=lambda i: -abs(A[i, 0] - 0.5))                  # les pics du bord d'abord, le grand au milieu devant
    for i in order:
        off = (A[i, 0] - 0.5) * 2
        delay = abs(off) * p.get('pousse', 5.0) * 0.6
        g = min(1.0, max(0.0, (age - delay) / max(1.0, p.get('pousse', 5.0))))
        g = (1 - (1 - g) ** 3) * (1 + 0.12 * math.sin(g * math.pi)) * out
        if g <= 0.02: continue
        hh = h * (0.4 + 0.6 * A[i, 1]) * (1 - 0.45 * abs(off)) * g
        ang = math.radians(90 - off * p.get('incline', 38.0) + (A[i, 2] - 0.5) * 14)
        bw_ = hh * (0.13 + 0.09 * A[i, 3])
        bx = x + off * l
        tip = cam.w2s(bx + math.cos(ang) * hh, y + math.sin(ang) * hh)
        nx, ny = -math.sin(ang), math.cos(ang)
        bl = cam.w2s(bx - nx * bw_, y - ny * bw_ * 0.3 - 0.5); br = cam.w2s(bx + nx * bw_, y + ny * bw_ * 0.3 - 0.5)
        sh = cam.w2s(bx + math.cos(ang) * hh * 0.72 + nx * bw_ * 0.25, y + math.sin(ang) * hh * 0.72)      # arête centrale
        bm = cam.w2s(bx + nx * bw_ * 0.25, y - 0.5)
        fill_poly(dst, np.array([tip, bl, br], np.float32), c2, 1.0, blur=0.5)
        fill_poly(dst, np.array([tip, bl, bm, sh], np.float32), c1, 0.95, blur=0.5)
        fill_poly(dst, np.array([tip, sh, bm], np.float32), c0, 0.35 + 0.3 * A[i, 4], blur=0.6)
        glc = tuple(float(v) for v in gl)
        line_mask_draw(dst, [np.array([bl, tip, br], np.float32)], glc, width=max(1.2, z * 0.3), alpha=0.75, blur=0.8)
        line_mask_draw(dst, [np.array([tip, sh, bm], np.float32)], glc, width=max(1.0, z * 0.2), alpha=0.5, blur=0.5)
        if A[i, 5] > 0.45:
            tw = 0.6 + 0.4 * math.sin(age * 0.5 + i * 2.1)
            _sglow(dst, tip[0], tip[1], z * 2.6, None, BLANC * 0.5 + gl * 0.5, 0.8 * tw * g)


@fx('r_ombre')
def r_ombre(dst, cam, age, dur, seed, p):
    """OMBRE de Chronox. mode :
    - 'fumee' : fumée noire à reflets violets qui rampe et monte — x, y, n, taille, etale, montee, dir ;
    - 'tentacules' : tentacules d'ombre qui jaillissent de (x, y) vers (x2, y2) (ou dir + l) — n, l (longueur monde),
      largeur (à la base, monde), pousse (images), fin (retrait), ondulation.
    p : couleur (reflets, 'sombre' = violet), alpha"""
    age = float(age); z = cam.z
    col = p.get('couleur', 'sombre'); o, m = _pal(col)
    if p.get('mode', 'fumee') == 'fumee':
        sx, sy = cam.w2s(p['x'], p.get('y', 0.0))
        e = _env(age, dur, 2.0, max(2.0, dur * 0.4))
        _sglow(dst, sx, sy - p.get('taille', 10.0) * z * 0.6, p.get('taille', 10.0) * z * 2.6, p.get('taille', 10.0) * z * 1.4, o, 0.32 * e)
        q = dict(p); q.setdefault('couleur', 'sombre'); q['couleur'] = 'sombre'; q.setdefault('alpha', 0.92); q.setdefault('montee', 0.3)
        r_poussiere(dst, cam, age, dur, seed, q)
        return
    n = int(p.get('n', 5)); r = rng(seed); A = r.random((n, 6))
    x, y = p['x'], p['y']
    if 'x2' in p:
        tx = _kf(p, 'x2', age) - x; ty = _kf(p, 'y2', age) - y
        L = math.hypot(tx, ty) or 1.0; base = math.atan2(ty, tx)
    else:
        L = p.get('l', 60.0); base = math.radians(p.get('dir', 0.0))
    g = min(1.0, (age + 1.0) / max(1.0, p.get('pousse', 8.0)))
    g = (1 - (1 - g) ** 2.5) * _env(age, dur, 0.0, p.get('fin', 6.0))
    if g <= 0.02: return
    w0 = p.get('largeur', 7.0); wob = p.get('ondulation', 1.0)
    al = p.get('alpha', 1.0)
    S = np.linspace(0, 1, 26, dtype=np.float32)
    polys = []; cores = []
    for i in range(n):
        a = base + (A[i, 0] - 0.5) * (0.5 if 'x2' in p else 0.9) * (1 - 0.0)
        Li = L * (0.75 + 0.35 * A[i, 1]) * g
        amp = L * 0.09 * wob * (0.6 + 0.8 * A[i, 2])
        ph = A[i, 3] * 6.283
        lat = amp * np.sin(S * (5.0 + 4.0 * A[i, 4]) - age * (0.28 + 0.2 * A[i, 5]) + ph) * S ** 0.8
        if 'x2' in p: lat = lat * (1 - S ** 3)                              # les pointes convergent vers la cible
        ca, sa = math.cos(a if 'x2' not in p else base + (a - base) * 1.0), math.sin(a if 'x2' not in p else base + (a - base) * 1.0)
        if 'x2' in p:
            px = x + math.cos(base) * S * Li + (-math.sin(base)) * (lat + math.sin(a - base) * Li * S * (1 - S) * 1.6)
            py = y + math.sin(base) * S * Li + (math.cos(base)) * (lat + math.sin(a - base) * Li * S * (1 - S) * 1.6)
        else:
            px = x + ca * S * Li - sa * lat; py = y + sa * S * Li + ca * lat
        P = np.array([cam.w2s(float(px[j]), float(py[j])) for j in range(len(S))], np.float32)
        d = np.gradient(P, axis=0); nn = np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-4
        nrm = np.stack([-d[:, 1], d[:, 0]], 1) / nn
        hw = (w0 * z * 0.5 * (1 - S) ** 0.75 * (0.75 + 0.25 * A[i, 2]))[:, None] + 0.6
        polys.append(np.vstack([P + nrm * hw, (P - nrm * hw)[::-1]]).astype(np.float32))
        cores.append(P)
    oc = tuple(float(v) for v in o)
    for poly in polys:                                           # halo violet autour, puis le corps noir
        fill_poly(dst, poly, oc, 0.8 * al, blur=max(2.0, w0 * z * 0.3), additive=True)
    for poly in polys:
        fill_poly(dst, poly, (14, 6, 12), 0.96 * al, blur=0.8)
    line_mask_draw(dst, cores, tuple(float(v) for v in (o * 0.6)), width=max(1.0, w0 * z * 0.1), alpha=0.5 * al, blur=1.0)
    sx, sy = cam.w2s(x, y)
    _sglow(dst, sx, sy, w0 * z * 2.5, None, o, 0.4 * al * g)
