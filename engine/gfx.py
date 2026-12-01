"""Low-level drawing: uint8 BGR frame, premultiplied sprites, AA shapes, glows, noise."""
import math
import numpy as np
import cv2

W, H = 1920, 1080
cv2.setNumThreads(2)


# ------------------------------------------------------------------ noise
def rng(seed):
    return np.random.default_rng(int(seed) & 0x7fffffff)


def fbm(w, h, seed=0, octaves=5, base=4, persistence=0.5, stretch=(1.0, 1.0), tile_x=False, tile_y=False):
    """fractal value noise in [0,1], float32 (h, w). base = cells across the longer side at octave 0; stretch>1 = longer features."""
    r = rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    m = max(w, h)
    for o in range(octaves):
        cells = base * (2 ** o)
        gx = max(1, int(round(cells / stretch[0] * w / m))); gy = max(1, int(round(cells / stretch[1] * h / m)))
        g = r.random((gy + 4, gx + 4)).astype(np.float32)
        if tile_x:
            g[:, :2] = g[:, gx:gx + 2]; g[:, gx + 2:] = g[:, 2:4]
        if tile_y:
            g[:2, :] = g[gy:gy + 2, :]; g[gy + 2:, :] = g[2:4, :]
        mx = int(math.ceil(w / gx)); my = int(math.ceil(h / gy))
        big = cv2.resize(g, ((gx + 4) * mx, (gy + 4) * my), interpolation=cv2.INTER_CUBIC)
        crop = big[2 * my:(gy + 2) * my, 2 * mx:(gx + 2) * mx]
        if crop.shape[0] != h or crop.shape[1] != w:
            crop = cv2.resize(crop, (w, h), interpolation=cv2.INTER_LINEAR)
        out += amp * crop
        tot += amp; amp *= persistence
    out /= tot
    return np.clip(out, 0, 1)


def nfbm(*a, **k):
    """fbm rescaled so that the 2nd..98th percentiles span 0..1"""
    n = fbm(*a, **k)
    lo, hi = np.percentile(n[::4, ::4], [2, 98])
    return np.clip((n - lo) / (hi - lo + 1e-6), 0, 1)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def hexc(s):
    """'#rrggbb' -> (b, g, r) floats 0-255"""
    s = s.lstrip('#')
    return (int(s[4:6], 16), int(s[2:4], 16), int(s[0:2], 16))


# ------------------------------------------------------------------ blending on ROIs
def clip_roi(x0, y0, w, h, Wd=W, Hd=H):
    x1, y1 = max(x0, 0), max(y0, 0); x2, y2 = min(x0 + w, Wd), min(y0 + h, Hd)
    if x2 <= x1 or y2 <= y1: return None
    return x1, y1, x2, y2


def over_pm(dst, bgra, x0, y0, opacity=1.0):
    """premultiplied uint8 BGRA over uint8 BGR dst at (x0, y0)"""
    h, w = bgra.shape[:2]
    c = clip_roi(x0, y0, w, h, dst.shape[1], dst.shape[0])
    if c is None: return
    x1, y1, x2, y2 = c
    s = bgra[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    if opacity < 0.999: s = cv2.convertScaleAbs(s, alpha=opacity)
    d = dst[y1:y2, x1:x2]
    b, g, r, a = cv2.split(s)
    inv = cv2.bitwise_not(a)
    inv3 = cv2.merge([inv, inv, inv])
    t = cv2.multiply(d, inv3, scale=1 / 255.0)
    cv2.add(t, cv2.merge([b, g, r]), dst=t)
    d[:] = t


def add_bgr(dst, img, x0, y0, gain=1.0):
    """additive uint8 BGR"""
    h, w = img.shape[:2]
    c = clip_roi(x0, y0, w, h, dst.shape[1], dst.shape[0])
    if c is None: return
    x1, y1, x2, y2 = c
    s = img[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    if abs(gain - 1.0) > 1e-3: s = cv2.convertScaleAbs(s, alpha=gain)
    d = dst[y1:y2, x1:x2]
    d[:] = cv2.add(d, s)


def blend_mask(dst, mask, color, x0, y0, alpha=1.0):
    """color (b,g,r) through uint8 mask over dst"""
    h, w = mask.shape[:2]
    c = clip_roi(x0, y0, w, h, dst.shape[1], dst.shape[0])
    if c is None: return
    x1, y1, x2, y2 = c
    m = mask[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    if alpha < 0.999: m = cv2.convertScaleAbs(m, alpha=alpha)
    d = dst[y1:y2, x1:x2]
    inv = cv2.bitwise_not(m)
    t = cv2.multiply(d, cv2.merge([inv, inv, inv]), scale=1 / 255.0)
    col = cv2.merge([cv2.convertScaleAbs(m, alpha=color[0] / 255.0), cv2.convertScaleAbs(m, alpha=color[1] / 255.0), cv2.convertScaleAbs(m, alpha=color[2] / 255.0)])
    d[:] = cv2.add(t, col)


def add_mask(dst, mask, color, x0, y0, gain=1.0):
    """additive color through mask"""
    h, w = mask.shape[:2]
    c = clip_roi(x0, y0, w, h, dst.shape[1], dst.shape[0])
    if c is None: return
    x1, y1, x2, y2 = c
    m = mask[y1 - y0:y2 - y0, x1 - x0:x2 - x0]
    d = dst[y1:y2, x1:x2]
    col = cv2.merge([cv2.convertScaleAbs(m, alpha=gain * color[0] / 255.0), cv2.convertScaleAbs(m, alpha=gain * color[1] / 255.0), cv2.convertScaleAbs(m, alpha=gain * color[2] / 255.0)])
    d[:] = cv2.add(d, col)


# ------------------------------------------------------------------ sprites
def tint_sprite(rgba, alpha=1.0, white=0.0, mul=None, sil=None, add=None):
    """straight RGBA uint8 -> premultiplied BGRA uint8 with effects (native resolution)"""
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    bgr = rgba[..., [2, 1, 0]].astype(np.float32)
    if sil is not None:
        bgr = np.empty_like(bgr); bgr[...] = sil
    if mul is not None: bgr = bgr * np.asarray(mul, np.float32)
    if white > 0: bgr = bgr * (1 - white) + 255.0 * white
    if add is not None: bgr = bgr + np.asarray(add, np.float32)
    bgr = np.clip(bgr, 0, 255) * a * alpha
    out = np.empty(rgba.shape, np.uint8)
    out[..., :3] = bgr + 0.5
    out[..., 3:4] = a * alpha * 255.0 + 0.5
    return out


def affine(sx=1.0, sy=1.0, rot=0.0, tx=0.0, ty=0.0):
    """scale, then rotate (deg, counter-clockwise on screen), then translate. 3x3."""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return np.array([[c * sx, s * sy, tx], [-s * sx, c * sy, ty], [0, 0, 1]], np.float64)


def warp_pm(dst, pm, M, blur=None, opacity=1.0, k=None, soft=0.0):
    """draw premultiplied uint8 BGRA 'pm' with 3x3 matrix M mapping sprite EDGE coords (pixel i spans [i,i+1]) to screen EDGE coords.
    blur=(bx,by) screen px motion blur. Integer pre-upscale keeps pixels crisp.
    soft = flou gaussien (sigma, px écran) appliqué après la transformation : flou de profondeur d'un perso loin/près."""
    h, w = pm.shape[:2]
    if h == 0 or w == 0: return
    sc = math.sqrt(abs(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]))
    if sc < 1e-3: return
    if k is None: k = int(min(24, max(1, math.ceil(sc - 0.02))))
    src = cv2.resize(pm, (w * k, h * k), interpolation=cv2.INTER_NEAREST) if k > 1 else pm
    # index-space matrix: T(-.5) * M * S(1/k) * T(.5)
    Mi = np.array([[1, 0, -0.5], [0, 1, -0.5], [0, 0, 1.0]]) @ M @ np.array([[1.0 / k, 0, 0.5 / k], [0, 1.0 / k, 0.5 / k], [0, 0, 1]])
    Hs, Ws = src.shape[:2]
    cor = np.array([[-0.5, -0.5, 1], [Ws - 0.5, -0.5, 1], [Ws - 0.5, Hs - 0.5, 1], [-0.5, Hs - 0.5, 1]]).T
    L = 0.0
    if blur is not None:
        L = math.hypot(blur[0], blur[1])
    if L < 2.5:
        p = Mi @ cor
        sp = int(soft * 3) + 1 if soft > 0.4 else 0
        x0 = int(math.floor(p[0].min())) - 1 - sp; y0 = int(math.floor(p[1].min())) - 1 - sp
        x1 = int(math.ceil(p[0].max())) + 2 + sp; y1 = int(math.ceil(p[1].max())) + 2 + sp
        c = clip_roi(x0, y0, x1 - x0, y1 - y0, dst.shape[1], dst.shape[0])
        if c is None: return
        cx0, cy0, cx1, cy1 = c
        Mr = np.array([[1, 0, -cx0], [0, 1, -cy0], [0, 0, 1.0]]) @ Mi
        out = cv2.warpAffine(src, Mr[:2], (cx1 - cx0, cy1 - cy0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        if sp: out = cv2.GaussianBlur(out, (0, 0), soft)
        over_pm(dst, out, cx0, cy0, opacity)
        return
    # motion blur: rotate so that motion is horizontal, box blur, rotate back
    th = math.atan2(blur[1], blur[0])
    c_, s_ = math.cos(-th), math.sin(-th)
    Rm = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.0]])
    M1 = Rm @ Mi
    p = M1 @ cor
    Lh = int(L / 2) + 2
    x0 = int(math.floor(p[0].min())) - Lh - 1; y0 = int(math.floor(p[1].min())) - 2
    x1 = int(math.ceil(p[0].max())) + Lh + 2; y1 = int(math.ceil(p[1].max())) + 3
    tw, th_ = x1 - x0, y1 - y0
    if tw > 6000 or th_ > 6000 or tw <= 0 or th_ <= 0: return
    Mr = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.0]]) @ M1
    tmp = cv2.warpAffine(src, Mr[:2], (tw, th_), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    kk = int(L) | 1
    tmp = cv2.blur(tmp, (kk, 1), borderType=cv2.BORDER_CONSTANT)
    # back: screen = R(th) * (tmp_idx + (x0,y0))
    c2, s2 = math.cos(th), math.sin(th)
    Rb = np.array([[c2, -s2, 0], [s2, c2, 0], [0, 0, 1.0]]) @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.0]])
    cor2 = np.array([[0, 0, 1], [tw, 0, 1], [tw, th_, 1], [0, th_, 1]]).T
    q = Rb @ cor2
    fx0 = int(math.floor(q[0].min())) - 1; fy0 = int(math.floor(q[1].min())) - 1
    fx1 = int(math.ceil(q[0].max())) + 2; fy1 = int(math.ceil(q[1].max())) + 2
    c = clip_roi(fx0, fy0, fx1 - fx0, fy1 - fy0, dst.shape[1], dst.shape[0])
    if c is None: return
    cx0, cy0, cx1, cy1 = c
    Mb = np.array([[1, 0, -cx0], [0, 1, -cy0], [0, 0, 1.0]]) @ Rb
    out = cv2.warpAffine(tmp, Mb[:2], (cx1 - cx0, cy1 - cy0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    over_pm(dst, out, cx0, cy0, opacity)


# ------------------------------------------------------------------ glows & shapes
_GLOW = {}


def glow_tex(n=256, p=2.0):
    key = (n, p)
    t = _GLOW.get(key)
    if t is None:
        y, x = np.mgrid[0:n, 0:n].astype(np.float32)
        r = np.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / (n / 2)
        g = np.clip(1 - r, 0, 1) ** p
        t = (g * 255).astype(np.uint8)
        _GLOW[key] = t
    return t


def glow(dst, x, y, rx, ry=None, color=(255, 255, 255), gain=1.0, p=2.0, rot=0.0):
    """additive soft blob centred (x,y), radii rx, ry (screen px)"""
    if ry is None: ry = rx
    if rx < 0.6 or ry < 0.6 or gain <= 0.003: return
    if x + rx < 0 or y + ry < 0 or x - rx > dst.shape[1] or y - ry > dst.shape[0]:
        if rot == 0.0: return
    t = glow_tex(256, p)
    if rot == 0.0:
        w, h = max(2, int(2 * rx)), max(2, int(2 * ry))
        if w > 5000 or h > 5000: return
        m = cv2.resize(t, (w, h), interpolation=cv2.INTER_AREA if w < 128 else cv2.INTER_LINEAR)
        add_mask(dst, m, color, int(round(x - w / 2)), int(round(y - h / 2)), gain)
    else:
        R = max(rx, ry)
        w = h = int(2 * R) + 2
        if w > 5000: return
        M = affine(2 * rx / 256.0, 2 * ry / 256.0, rot) @ np.array([[1, 0, -128], [0, 1, -128], [0, 0, 1.0]])
        M[0, 2] += w / 2; M[1, 2] += h / 2
        m = cv2.warpAffine(t, M[:2], (w, h), flags=cv2.INTER_LINEAR)
        add_mask(dst, m, color, int(round(x - w / 2)), int(round(y - h / 2)), gain)


SH = 4
SC = 1 << SH


def poly_mask(pts, pad=2, blur=0.0):
    """AA polygon(s) -> (mask uint8, x0, y0). pts: (N,2) float array or list of arrays (screen coords)."""
    if isinstance(pts, np.ndarray): pts = [pts]
    allp = np.concatenate(pts, 0)
    b = int(math.ceil(blur * 3)) + pad
    x0 = int(math.floor(allp[:, 0].min())) - b; y0 = int(math.floor(allp[:, 1].min())) - b
    x1 = int(math.ceil(allp[:, 0].max())) + b + 1; y1 = int(math.ceil(allp[:, 1].max())) + b + 1
    # clip to an enlarged screen window to bound memory
    X0, Y0 = max(x0, -400), max(y0, -400); X1, Y1 = min(x1, W + 400), min(y1, H + 400)
    if X1 <= X0 or Y1 <= Y0: return None, 0, 0
    m = np.zeros((Y1 - Y0, X1 - X0), np.uint8)
    ip = [np.round((p - np.array([X0, Y0])) * SC).astype(np.int32) for p in pts]
    cv2.fillPoly(m, ip, 255, lineType=cv2.LINE_AA, shift=SH)
    if blur > 0.3:
        m = cv2.GaussianBlur(m, (0, 0), blur)
    return m, X0, Y0


def fill_poly(dst, pts, color, alpha=1.0, blur=0.0, additive=False):
    m, x0, y0 = poly_mask(pts, blur=blur)
    if m is None: return
    if additive: add_mask(dst, m, color, x0, y0, alpha)
    else: blend_mask(dst, m, color, x0, y0, alpha)


def line_mask_draw(dst, segs, color, width=2.0, alpha=1.0, blur=0.0, additive=True):
    """segs: list of (x0,y0,x1,y1) or polylines (N,2) arrays"""
    polys = []
    for s in segs:
        polys.append(np.asarray(s, np.float32).reshape(-1, 2))
    allp = np.concatenate(polys, 0)
    b = int(math.ceil(blur * 3 + width)) + 2
    x0 = max(int(math.floor(allp[:, 0].min())) - b, -200); y0 = max(int(math.floor(allp[:, 1].min())) - b, -200)
    x1 = min(int(math.ceil(allp[:, 0].max())) + b + 1, W + 200); y1 = min(int(math.ceil(allp[:, 1].max())) + b + 1, H + 200)
    if x1 <= x0 or y1 <= y0: return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    ip = [np.round((p - np.array([x0, y0])) * SC).astype(np.int32) for p in polys]
    cv2.polylines(m, ip, False, 255, thickness=max(1, int(round(width))), lineType=cv2.LINE_AA, shift=SH)
    if blur > 0.3: m = cv2.GaussianBlur(m, (0, 0), blur)
    if additive: add_mask(dst, m, color, x0, y0, alpha)
    else: blend_mask(dst, m, color, x0, y0, alpha)


def star_pts(cx, cy, r_out, r_in, n, seed=0, rot=0.0, jitter=0.35, ax=1.0, ay=1.0):
    """spiky burst polygon"""
    r = rng(seed)
    pts = []
    for i in range(n * 2):
        a = rot + math.pi * i / n + (r.random() - 0.5) * 0.5 * math.pi / n
        rad = (r_out * (1 - jitter * r.random())) if i % 2 == 0 else (r_in * (1 + 0.3 * (r.random() - 0.5)))
        pts.append((cx + math.cos(a) * rad * ax, cy + math.sin(a) * rad * ay))
    return np.array(pts, np.float32)


def ease(t, kind='io'):
    t = min(1.0, max(0.0, t))
    if kind == 'lin': return t
    if kind == 'in': return t * t
    if kind == 'out': return 1 - (1 - t) * (1 - t)
    if kind == 'in3': return t ** 3
    if kind == 'out3': return 1 - (1 - t) ** 3
    if kind == 'out5': return 1 - (1 - t) ** 5
    if kind == 'io': return t * t * (3 - 2 * t)
    if kind == 'io3': return 4 * t ** 3 if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2
    if kind == 'back':
        c1 = 1.70158; c3 = c1 + 1
        return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
    if kind == 'elastic':
        if t in (0.0, 1.0): return t
        return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi) / 3) + 1
    return t
