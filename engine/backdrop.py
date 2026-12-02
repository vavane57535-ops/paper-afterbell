"""Original procedural painted backdrops (sky, hills, pixel tree line, perspective floor) + per-frame background render."""
import math, os
import numpy as np
import cv2
from .gfx import W, H, fbm, nfbm, smoothstep, lerp, hexc, rng, over_pm, glow
from . import paths

ASSETS = paths.CACHE          # décors peints mis en cache ici (work/engine/cache/bg_<variante>.npz)
Z0C = 300.0      # camera distance to the gameplay plane (world px) -> floor foreshortening
ZREF = 5.0       # zoom at which far layers are 1:1
TS = 1024        # floor texture tile

PAL = {
    'gold': dict(
        sky=['#1c2466', '#3f3a92', '#7d52a6', '#d0789e', '#f7a67c', '#ffd98c', '#fff3c4'], sky_pos=[0.0, 0.24, 0.46, 0.64, 0.80, 0.93, 1.0],
        cloud_dark='#3a2f78', cloud_mid='#8a4f98', cloud_lit='#ffb47e', cloud_rim='#fff0b8', sun='#ffe6a0', sun_x=0.38,
        cover=(0.50, 0.66), hill_far=('#3f4486', '#6a62a4', '#f4a98e'), hill_near=('#1c4a2a', '#3c7c32', '#d6cf62'), haze='#f2bc90',
        tree=('#173d22', '#27602a', '#4e8a30', '#8fae3c'), trunk='#4a3220',
        grass=('#2c6a22', '#479328', '#77bd38', '#a5d250'), floor_haze='#b9c66a', floor_near=0.72, amb=(1.0, 1.0, 1.0)),
    'storm': dict(
        sky=['#0c0718', '#1c0f30', '#3a1644', '#6e1c44', '#b2303a', '#f0703a', '#ffb060'], sky_pos=[0.0, 0.25, 0.5, 0.7, 0.86, 0.96, 1.0],
        cloud_dark='#120a20', cloud_mid='#3a1a40', cloud_lit='#c03a44', cloud_rim='#ff8a4a', sun='#ff8040', sun_x=0.55,
        cover=(0.36, 0.52), hill_far=('#241a38', '#4a2c4a', '#b0483e'), hill_near=('#0f1f1c', '#1f3a26', '#8a4a30'), haze='#b04a3c',
        tree=('#0a1a14', '#12301c', '#1f4a24', '#5a4a2a'), trunk='#20140e',
        grass=('#16321a', '#24501e', '#3c7026', '#6a8a30'), floor_haze='#6a4a34', floor_near=0.6, amb=(0.92, 0.86, 1.0)),
    'dawn': dict(
        sky=['#2f58b8', '#4f86d8', '#86b8ee', '#c2dcf4', '#f6e6c8', '#ffe6a4', '#fff6d8'], sky_pos=[0.0, 0.25, 0.5, 0.7, 0.86, 0.95, 1.0],
        cloud_dark='#8fa4d0', cloud_mid='#e4dcee', cloud_lit='#fff4dc', cloud_rim='#ffffff', sun='#fff2c0', sun_x=0.62,
        cover=(0.50, 0.66), hill_far=('#5f84b0', '#8fb4d0', '#e8eccc'), hill_near=('#2a6a34', '#4c9a3c', '#d8e070'), haze='#e8f0d0',
        tree=('#1c4a2a', '#2e7030', '#58a038', '#a8cc48'), trunk='#4a3220',
        grass=('#327a26', '#51a52e', '#86cf40', '#b8e45c'), floor_haze='#c8dc88', floor_near=0.78, amb=(1.0, 1.0, 1.0)),
}
SEEDS = {'gold': 100, 'storm': 300, 'dawn': 500}
SKY_W, SKY_H = 3072, 1500          # sky panorama (period SKY_W), base row = SKY_H - 60
HILL_W, HILL_H = 3072, 520
TREE_W, TREE_H = 1536, 64          # pixel art, upscaled x TREE_K when stored
TREE_K = 3


def _ramp(t, cols, pos):
    """t (h,w) in [0,1] -> BGR float image through colour stops"""
    cols = np.array([hexc(c) for c in cols], np.float32)
    out = np.zeros(t.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(t, pos, cols[:, c])
    return out


def paint_sky(p, seed):
    base_row = SKY_H - 60
    yy = np.arange(SKY_H, dtype=np.float32)[:, None] * np.ones((1, SKY_W), np.float32)
    ty = np.clip(yy / base_row, 0, 1)
    sky = _ramp(ty ** 1.1, p['sky'], p['sky_pos'])
    var = nfbm(SKY_W, SKY_H, seed + 1, octaves=3, base=3, stretch=(2.5, 1), tile_x=True)
    sky *= (0.93 + 0.14 * var)[..., None]
    sx = p['sun_x'] * SKY_W
    xx = np.arange(SKY_W, dtype=np.float32)[None, :]
    dx = np.minimum(np.abs(xx - sx), SKY_W - np.abs(xx - sx))
    d = np.sqrt((dx / 1000.0) ** 2 + ((yy - base_row) / 520.0) ** 2)
    near_sun = np.exp(-d * d * 1.3)
    sc = np.array(hexc(p['sun']), np.float32)
    sky = sky + (np.exp(-d * d * 2.4))[..., None] * sc * 0.50
    n = nfbm(SKY_W, SKY_H, seed + 2, octaves=6, base=4, persistence=0.56, stretch=(2.6, 1), tile_x=True)
    n2 = nfbm(SKY_W, SKY_H, seed + 3, octaves=5, base=18, persistence=0.5, stretch=(3.4, 1), tile_x=True)
    dens = 0.72 * n + 0.28 * n2
    lo, hi = p['cover']
    thr = lo + 0.22 * smoothstep(0.78, 1.0, ty) + 0.10 * smoothstep(0.25, 0.0, ty)
    cov = smoothstep(thr, thr + (hi - lo) * 0.7, dens)
    below = np.roll(dens, -20, axis=0)
    lit = smoothstep(0.0, 0.11, dens - below)                 # undersides (sun is low)
    top = smoothstep(0.0, 0.11, dens - np.roll(dens, 20, axis=0))   # tops, in shadow
    cd, cm, cl, cr = [np.array(hexc(p[k]), np.float32) for k in ('cloud_dark', 'cloud_mid', 'cloud_lit', 'cloud_rim')]
    body = lerp(cm, cd, (top * 0.75)[..., None])
    col = lerp(body, cl, ((lit ** 1.3) * (0.35 + 0.65 * near_sun))[..., None])
    rim = cov * (1 - smoothstep(thr, thr + 0.08, np.roll(dens, -9, axis=0)))
    col = lerp(col, cr, (np.clip(rim, 0, 1) * (0.25 + 0.75 * near_sun))[..., None])
    sky = lerp(sky, col, (cov * 0.95)[..., None])
    # thin high streaks
    st = nfbm(SKY_W, SKY_H, seed + 4, octaves=4, base=26, persistence=0.5, stretch=(9.0, 1), tile_x=True)
    sm = smoothstep(0.62, 0.9, st) * (1 - cov) * smoothstep(0.95, 0.4, ty) * 0.35
    sky = lerp(sky, cl, sm[..., None])
    sky = cv2.GaussianBlur(sky, (0, 0), 1.4)
    return np.clip(sky, 0, 255).astype(np.uint8), base_row


def _ridge(w, seed, amp, base, rough):
    n = nfbm(w, 8, seed, octaves=rough, base=5, persistence=0.5, tile_x=True)[3]
    n2 = nfbm(w, 8, seed + 7, octaves=2, base=2, persistence=0.5, tile_x=True)[3]
    return base + amp * (0.6 * n + 0.4 * n2)


def paint_hills(p, seed):
    """far + near hills composited into one premultiplied BGRA layer; base row = HILL_H - 40"""
    base_row = HILL_H - 40
    out = np.zeros((HILL_H, HILL_W, 4), np.float32)
    yy = np.arange(HILL_H, dtype=np.float32)[:, None]
    haze = np.array(hexc(p['haze']), np.float32)
    for li, (key, amp, base, rough, hz, sd) in enumerate([('hill_far', 250, 120, 4, 0.30, 11), ('hill_near', 170, 30, 5, 0.06, 23)]):
        cd, cm, cl = [np.array(hexc(c), np.float32) for c in p[key]]
        rid = base_row - _ridge(HILL_W, seed + sd, amp, base, rough)
        d = yy - rid[None, :]
        alpha = smoothstep(-1.2, 1.2, d)
        big = nfbm(HILL_W, HILL_H, seed + sd + 3, octaves=3, base=10, persistence=0.5, stretch=(1.6, 1), tile_x=True)
        col = lerp(cd, cm, (0.25 + 0.6 * big)[..., None])
        if li == 1:
            clump = nfbm(HILL_W, HILL_H, seed + sd + 5, octaves=3, base=70, persistence=0.6, stretch=(1.3, 1), tile_x=True)
            cl_top = smoothstep(0.0, 0.10, clump - np.roll(clump, 4, axis=0)) * smoothstep(0.45, 0.8, clump)
            col = lerp(col, cl, (cl_top * (0.20 + 0.45 * np.exp(-np.maximum(d, 0) / 90.0)))[..., None])
            col = col * (0.86 + 0.28 * clump)[..., None]
        rimw = np.exp(-np.maximum(d, 0) / (7.0 if li == 1 else 16.0)) * (0.55 if li == 1 else 0.40)
        col = lerp(col, cl, rimw[..., None])
        depth = np.clip(d / 240.0, 0, 1)
        col = lerp(col, haze, (hz + (0.38 if li == 0 else 0.16) * depth ** 1.5)[..., None])
        a = alpha[..., None]
        out[..., :3] = out[..., :3] * (1 - a) + col * a
        out[..., 3:4] = out[..., 3:4] * (1 - a) + a
    out[..., :3] = cv2.GaussianBlur(out[..., :3], (0, 0), 1.8)
    res = np.empty((HILL_H, HILL_W, 4), np.uint8)
    res[..., :3] = np.clip(out[..., :3] * out[..., 3:4], 0, 255); res[..., 3] = np.clip(out[..., 3] * 255, 0, 255)
    return res, base_row


def paint_trees(p, seed):
    """pixel-art pine tree line (premultiplied BGRA, already upscaled x TREE_K); base row = (TREE_H-6)*TREE_K"""
    r = rng(seed)
    img = np.zeros((TREE_H, TREE_W, 4), np.uint8)
    cols = [hexc(c) for c in p['tree']]; trunk = hexc(p['trunk'])
    base = TREE_H - 6

    def pine(x, h, shade):
        tiers = max(3, h // 6)
        th = h / tiers
        for j in range(h):
            ti = int(j / th); tj = j - ti * th
            hw = int(1 + ti * 1.5 + tj * 0.9)
            yrow = base - h + j
            for dx in range(-hw, hw + 1):
                xx = (x + dx) % TREE_W
                c = cols[1]
                if dx <= -hw + 1 and tj > 1: c = cols[2 if shade else 1]
                if dx < -hw // 2: c = cols[2]
                if dx > hw // 2: c = cols[0]
                if dx == -hw and tj >= th - 2: c = cols[3]
                if shade == 0: c = cols[0] if dx > -hw // 3 else cols[1]
                img[yrow, xx, :3] = c; img[yrow, xx, 3] = 255
        img[base - 1:base + 2, (x - 1) % TREE_W:(x - 1) % TREE_W + 2, :3] = trunk
        img[base - 1:base + 2, (x - 1) % TREE_W:(x - 1) % TREE_W + 2, 3] = 255

    x = 0
    while x < TREE_W:           # back row (darker, taller)
        pine(x, int(r.integers(26, 44)), 0); x += int(r.integers(6, 11))
    x = 3
    while x < TREE_W:           # front row
        pine(x, int(r.integers(16, 30)), 1); x += int(r.integers(7, 13))
    img[base:TREE_H, :, :3] = cols[0]; img[base:TREE_H, :, 3] = 255
    for xx in range(TREE_W):   # undergrowth bumps
        if r.random() < 0.5: img[base - 1, xx, :3] = cols[1]; img[base - 1, xx, 3] = 255
    big = cv2.resize(img, (TREE_W * TREE_K, TREE_H * TREE_K), interpolation=cv2.INTER_NEAREST)
    return big, base * TREE_K


def _blur_wrap(img, sigma):
    """flou gaussien d'une texture qui se répète (OpenCV 5 refuse BORDER_WRAP dans GaussianBlur)"""
    pad = int(math.ceil(sigma * 4)) + 1
    pw = ((pad, pad), (pad, pad)) + ((0, 0),) * (img.ndim - 2)
    big = np.pad(img, pw, mode='wrap')
    return cv2.GaussianBlur(big, (0, 0), sigma)[pad:-pad, pad:-pad]


def paint_floor(p, seed):
    n = nfbm(TS, TS, seed, octaves=4, base=5, tile_x=True, tile_y=True)
    n2 = nfbm(TS, TS, seed + 1, octaves=4, base=22, tile_x=True, tile_y=True)
    n3 = nfbm(TS, TS, seed + 2, octaves=3, base=90, tile_x=True, tile_y=True)
    t = np.clip(0.50 * n + 0.32 * n2 + 0.18 * n3, 0, 1)
    t = smoothstep(0.22, 0.78, t)
    col = _ramp(t, list(p['grass']), [0.0, 0.40, 0.78, 1.0])
    r = rng(seed + 5)
    grain = _blur_wrap(r.random((TS, TS)).astype(np.float32), 0.7)
    col *= (0.90 + 0.42 * (grain - 0.5) * 2 * 0.5 + 0.0)[..., None]
    sharp = np.clip(col, 0, 255).astype(np.uint8)
    soft = _blur_wrap(sharp, 7)
    return sharp, soft


_CACHE = {}


def get(variant):
    """load (or paint + cache) a backdrop variant"""
    b = _CACHE.get(variant)
    if b is not None: return b
    import hashlib, json
    hk = hashlib.md5(json.dumps(PAL[variant], sort_keys=True).encode()).hexdigest()[:8]   # change de palette -> nouveau cache
    path = os.path.join(ASSETS, f'bg_{variant}_{hk}.npz')
    if os.path.exists(path):
        d = np.load(path)
        b = {k: d[k] for k in d.files}
    else:
        p = PAL[variant]; seed = SEEDS.get(variant, 700 + sum(map(ord, variant)))
        sky, sb = paint_sky(p, seed)
        hills, hb = paint_hills(p, seed + 20)
        trees, tb = paint_trees(p, seed + 40)
        fs, ff = paint_floor(p, seed + 60)
        b = dict(sky=sky, sky_base=np.array(sb), hills=hills, hills_base=np.array(hb), trees=trees, trees_base=np.array(tb), floor=fs, floor_soft=ff)
        os.makedirs(ASSETS, exist_ok=True)
        tmp = path[:-4] + f'.{os.getpid()}.tmp.npz'          # écriture atomique (rendu parallèle)
        np.savez_compressed(tmp, **b)
        os.replace(tmp, path)
    # pre-tile far layers x2 horizontally so any window fits
    b = dict(b)
    b['sky2'] = np.concatenate([b['sky'], b['sky'], b['sky']], 1)
    b['hills2'] = np.concatenate([b['hills'], b['hills'], b['hills']], 1)
    b['trees2'] = np.concatenate([b['trees'], b['trees'], b['trees']], 1)
    b['pal'] = PAL[variant]
    b['haze_bgr'] = np.array(hexc(PAL[variant]['floor_haze']), np.float32)
    _CACHE[variant] = b
    return b


# layer: (key, base key, period, parallax, zoom exponent, native scale)
LAYERS = [('sky2', 'sky_base', SKY_W, 0.035, 0.22, 1.0), ('hills2', 'hills_base', HILL_W, 0.10, 0.42, 1.0), ('trees2', 'trees_base', TREE_W * TREE_K, 0.30, 0.62, 1.0 / TREE_K * 2.2)]


def render_bg(cam, bd, decal=None, dof=None, blur_x=0.0):
    """cam: dict(cx, cy, z, roll, hc, shx, shy). returns uint8 BGR (H, W, 3)."""
    z = cam['z']; roll = cam.get('roll', 0.0); hc = max(3.0, cam['hc'])
    shx, shy = cam.get('shx', 0.0), cam.get('shy', 0.0)
    if dof is None:
        dof = max(0.0, math.log2(max(z, 1e-3) / 4.0)) * 2.2          # far-layer blur sigma (full-res px)
    q = 0.5
    if abs(roll) > 0.01:
        c, s = abs(math.cos(math.radians(roll))), abs(math.sin(math.radians(roll)))
        Wf, Hf = int(W * c + H * s) + 8, int(W * s + H * c) + 8
    else:
        Wf, Hf = W, H
    Wb, Hb = int(math.ceil(Wf * q)), int(math.ceil(Hf * q))
    ox, oy = (shx * q, shy * q) if abs(roll) <= 0.01 else (0.0, 0.0)
    yf = Hb / 2 + cam['cy'] * z * q + oy          # feet line (y=0) in buffer
    yh = yf - hc * z * q                          # horizon
    cxb = Wb / 2 + ox
    # ---- far layers
    buf = None
    for key, bk, period, par, ex, nat in LAYERS:
        s = nat * (z / ZREF) ** ex * q
        lcx = (cam['cx'] * par * ZREF / nat) % period + period
        base = float(bd[bk])
        M = np.array([[s, 0, cxb - lcx * s], [0, s, yh - base * s]], np.float64)
        img = bd[key]
        if key == 'sky2':
            buf = cv2.warpAffine(img, M, (Wb, Hb), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        else:
            lay = cv2.warpAffine(img, M, (Wb, Hb), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            # fill below the layer base with its bottom colour is not needed: the floor covers it
            over_pm(buf, lay, 0, 0)
    sig = dof * q
    if sig > 0.35:
        buf = cv2.GaussianBlur(buf, (0, 0), sig)
    if blur_x * q * 0.35 > 2:
        buf = cv2.blur(buf, (int(blur_x * q * 0.35) | 1, 1))
    # ---- floor
    y0 = int(max(0, math.floor(yh)))
    if y0 < Hb:
        rows = np.arange(y0, Hb, dtype=np.float32) + 0.5 - yh
        rows = np.maximum(rows, 0.35)
        xs = np.arange(Wb, dtype=np.float32) + 0.5 - cxb
        u = cam['cx'] + xs[None, :] * (hc / rows)[:, None]    # world x  (1/z world px per screen px at the feet line)
        v = Z0C * (z * hc * q / rows - 1.0)                   # world depth behind the gameplay line
        mu = np.mod(u, TS).astype(np.float32)
        mv = np.mod(np.broadcast_to(v[:, None], u.shape), TS).astype(np.float32)
        fl = cv2.remap(bd['floor'], mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        fs = cv2.remap(bd['floor_soft'], mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        rel = rows / (hc * z * q)                             # 1 at the feet line, 0 at horizon
        wsoft = np.clip(1.25 - rel * 1.6, 0, 1)[:, None, None]  # far rows -> soft texture
        fl = fl.astype(np.float32) * (1 - wsoft) + fs.astype(np.float32) * wsoft
        hz = np.exp(-rel * 5.0)[:, None, None] * 0.85
        fl = fl * (1 - hz) + bd['haze_bgr'] * hz
        near = np.clip((rel - 1.0) / 1.5, 0, 1)[:, None, None]
        fl *= (1 - (1 - bd['pal']['floor_near']) * near)
        if decal is not None:
            du = (u - decal['u0']).astype(np.float32); dv = np.broadcast_to((v[:, None] - decal['v0']), u.shape).astype(np.float32)
            dc = cv2.remap(decal['img'], du, dv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
            a = dc[..., 3:4].astype(np.float32) / 255.0
            fl = fl * (1 - a) + dc[..., :3].astype(np.float32)
        fl = np.clip(fl, 0, 255).astype(np.uint8)
        if dof * q > 0.6:
            fb = cv2.GaussianBlur(fl, (0, 0), min(6.0, dof * q * 0.8))
            wb = np.clip(np.abs(rel - 1.0) * 1.3, 0, 1)[:, None, None]
            fl = (fl.astype(np.float32) * (1 - wb) + fb.astype(np.float32) * wb).astype(np.uint8)
        if blur_x * q > 3:
            fl = cv2.blur(fl, (int(blur_x * q) | 1, 1))
        # soft join with the tree line
        buf[y0:Hb] = fl
    # ---- to frame
    if abs(roll) > 0.01:
        c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])
        M = np.array([[1, 0, W / 2 + shx], [0, 1, H / 2 + shy], [0, 0, 1.0]]) @ R @ np.array([[1 / q, 0, -Wb / (2 * q)], [0, 1 / q, -Hb / (2 * q)], [0, 0, 1.0]])
        out = cv2.warpAffine(buf, M[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else:
        out = cv2.resize(buf, (W, H), interpolation=cv2.INTER_LINEAR)
    return out


# ------------------------------------------------------------------ floor decals (scorch marks, cracks, craters)
DEC_K = 2            # texels per world px
DEC_W, DEC_H = 2048 * DEC_K, 800 * DEC_K
DEC_U0, DEC_V0 = -1024.0, -200.0
_DEC = {}


def decal_tex(decals):
    """decals: tuple of (kind, u, v, r, seed) in world/floor coords (u = world x, v = depth behind the gameplay line)."""
    if not decals: return None
    d = _DEC.get(decals)
    if d is not None: return d
    col = np.zeros((DEC_H, DEC_W, 3), np.float32); al = np.zeros((DEC_H, DEC_W), np.float32)

    def stamp(mask, c, x0, y0):
        h, w = mask.shape
        X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(DEC_W, x0 + w), min(DEC_H, y0 + h)
        if X1 <= X0 or Y1 <= Y0: return
        m = mask[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        col[Y0:Y1, X0:X1] = col[Y0:Y1, X0:X1] * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
        al[Y0:Y1, X0:X1] = al[Y0:Y1, X0:X1] + (1 - al[Y0:Y1, X0:X1]) * m

    for (kind, u, v, r, seed) in decals:
        cx, cy = (u - DEC_U0) * DEC_K, (v - DEC_V0) * DEC_K
        R = r * DEC_K
        rr = rng(seed)
        size = int(R * 2.6) + 8
        yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
        dd = np.hypot(xx - size / 2, yy - size / 2) / max(1.0, R)
        nz = cv2.resize(rr.random((max(2, size // 24), max(2, size // 24))).astype(np.float32), (size, size), interpolation=cv2.INTER_CUBIC)
        dn = dd * (1 + 0.35 * (nz - 0.5))
        x0, y0 = int(cx - size / 2), int(cy - size / 2)
        if kind == 'scorch':
            stamp(np.clip(1.15 - dn, 0, 1) ** 0.8 * 0.55, hexc('#5a4630'), x0, y0)
            stamp(np.clip(0.8 - dn, 0, 1) ** 0.7 * 0.9, hexc('#2c2018'), x0, y0)
        elif kind == 'dirt':
            stamp(smoothstep(1.0, 0.8, dn) * 0.95, hexc('#8c6e48'), x0, y0)
            stamp(smoothstep(0.75, 0.2, dn) * 0.55 * nz, hexc('#a88a5c'), x0, y0)
        elif kind == 'crater':
            stamp(smoothstep(1.1, 0.9, dn) * 0.9, hexc('#9a7c54'), x0, y0)
            stamp(smoothstep(0.85, 0.7, dn) * 0.95, hexc('#3a2a1c'), x0, y0)
            stamp(smoothstep(0.6, 0.1, dn) * 0.6, hexc('#1c140e'), x0, y0)
        if kind in ('crack', 'crater'):
            m = np.zeros((size, size), np.uint8)
            n = 7 + int(rr.integers(0, 5))
            for i in range(n):
                a = 2 * math.pi * i / n + rr.random() * 0.6
                px, py = size / 2, size / 2
                L = R * (0.6 + 0.6 * rr.random())
                steps = 5
                for s in range(steps):
                    a += (rr.random() - 0.5) * 0.7
                    qx, qy = px + math.cos(a) * L / steps, py + math.sin(a) * L / steps * 1.0
                    cv2.line(m, (int(px), int(py)), (int(qx), int(qy)), 255, max(1, int(DEC_K * 1.6 * (1 - s / steps)) + 1), cv2.LINE_AA)
                    if rr.random() < 0.35:
                        b = a + (1 if rr.random() < 0.5 else -1) * 0.9
                        cv2.line(m, (int(qx), int(qy)), (int(qx + math.cos(b) * L * 0.25), int(qy + math.sin(b) * L * 0.25)), 255, 1 + DEC_K // 2, cv2.LINE_AA)
                    px, py = qx, qy
            stamp(m.astype(np.float32) / 255.0 * 0.92, hexc('#14100c'), x0, y0)
    img = np.empty((DEC_H, DEC_W, 4), np.uint8)
    img[..., :3] = np.clip(col * al[..., None], 0, 255); img[..., 3] = np.clip(al * 255, 0, 255)
    if len(_DEC) > 6: _DEC.clear()
    d = dict(img=img, u0=DEC_U0, v0=DEC_V0, k=DEC_K)
    _DEC[decals] = d
    return d
from . import decor_ecole  # noqa: E402,F401  décor D2 « cour de l'école » : variantes 'ecole.<vue>.<lumière>' (voir decor_ecole.py)
from . import decor_tour  # noqa: E402,F401  décors D6/D7 « la tour de l'horloge » + cour en ruines / toits : 'ecole.toit|escalier|puits|toits|ruines…' (voir decor_tour.py)
from . import decor_cyber  # noqa: E402,F401  décors D1 « le cyberespace » / D8 « la corbeille » : 'cyber.large|ile|corbeille.<lumière>' (voir decor_cyber.py)
from . import decor_interieurs  # noqa: E402,F401  décors D3-D5 (#général, couloir, #bienvenue) : variantes 'ecole.<vue>.<lumière>' (voir decor_interieurs.py)
