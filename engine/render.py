"""Frame renderer: display-list entry -> uint8 BGR 1920x1080."""
import math
import numpy as np
import cv2
from . import gfx, fx, pixfx, backdrop, ui
from .gfx import W, H, hexc, glow
from .camera import Cam
from .sprites import sheet
from .fx import FX
from . import decor2, look2          # décors réalistes + intégration des sprites (film 2) ; sans effet sur les autres fonds

_NOISE = {}


def _streak_tex(seed):
    """tileable streak noise (h=512, w=1024): long horizontal features"""
    t = _NOISE.get(('st', seed))
    if t is None:
        t = gfx.nfbm(1024, 512, seed, octaves=4, base=40, persistence=0.6, stretch=(24.0, 1.0), tile_x=True, tile_y=True)
        t = (t * 255).astype(np.uint8)
        _NOISE[('st', seed)] = t
    return t


def _cloud_tex(seed):
    t = _NOISE.get(('cl', seed))
    if t is None:
        t = gfx.nfbm(1024, 1024, seed, octaves=5, base=5, persistence=0.55, tile_x=True, tile_y=True)
        t = (t * 255).astype(np.uint8)
        _NOISE[('cl', seed)] = t
    return t


def _lut(stops):
    """[(pos 0..1, '#rrggbb'), ...] -> 256x1x3 uint8 LUT (BGR)"""
    pos = [s[0] * 255 for s in stops]; cols = np.array([hexc(s[1]) for s in stops], np.float32)
    x = np.arange(256, dtype=np.float32)
    lut = np.stack([np.interp(x, pos, cols[:, c]) for c in range(3)], -1)
    return lut.astype(np.uint8).reshape(256, 1, 3)


STREAK_PAL = {
    'blue': [(0, '#06102e'), (0.45, '#1648c8'), (0.75, '#5ab4ff'), (1, '#ffffff')],
    'sky': [(0, '#1e6ae0'), (0.5, '#58b8ff'), (0.8, '#c8f0ff'), (1, '#ffffff')],
    'orange': [(0, '#a83c08'), (0.45, '#f08c28'), (0.75, '#ffd070'), (1, '#fff8dc')],
    'red': [(0, '#200004'), (0.45, '#a00818'), (0.75, '#ff4030'), (1, '#ffe0c0')],
    'purple': [(0, '#12041e'), (0.45, '#5a1ea8'), (0.75, '#c070ff'), (1, '#ffffff')],
    'green': [(0, '#0c3a10'), (0.45, '#2c8a24'), (0.75, '#8ee050'), (1, '#f4ffd8')],
    'gold': [(0, '#6a3a00'), (0.45, '#e8a010'), (0.75, '#ffe060'), (1, '#ffffff')],
    'dark': [(0, '#000000'), (0.5, '#16161e'), (0.8, '#5a5a70'), (1, '#ffffff')],
    'white': [(0, '#b8c8e8'), (0.5, '#e8f0ff'), (1, '#ffffff')],
}
_LUTS = {}


def lut_of(name):
    l = _LUTS.get(name)
    if l is None:
        l = _lut(STREAK_PAL[name]); _LUTS[name] = l
    return l


def bg_streak(f, p):
    """abstract speed background. p: pal, ang (deg), speed (px/frame), seed, contrast"""
    tex = _streak_tex(p.get('seed', 1))
    ang = p.get('ang', 0.0); sp = p.get('speed', 90.0)
    sc = p.get('scale', 2.4)
    off = (f * sp) % (1024 * sc)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    # screen -> texture: rotate about centre, scale, scroll
    M = np.array([[c / sc, -s / sc, 0], [s / sc, c / sc, 0]], np.float64)
    M[0, 2] = 512 - (M[0, 0] * W / 2 + M[0, 1] * H / 2) + off / sc
    M[1, 2] = 256 - (M[1, 0] * W / 2 + M[1, 1] * H / 2) + p.get('vy', 0.0) * f
    g = cv2.warpAffine(tex, M, (W // 2, H // 2), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP)
    k = p.get('contrast', 1.6)
    g = cv2.convertScaleAbs(g, alpha=k, beta=-(k - 1) * 128 + p.get('bias', 0))
    g = cv2.blur(g, (41, 1))
    out = cv2.LUT(cv2.merge([g, g, g]), lut_of(p.get('pal', 'blue')))
    return cv2.resize(out, (W, H), interpolation=cv2.INTER_LINEAR)


def bg_radial(f, p):
    """zoom-burst background (lines radiating from a focus). p: pal, sx, sy, seed, speed"""
    tex = _streak_tex(p.get('seed', 2))
    cx, cy = p.get('sx', W / 2) / 2, p.get('sy', H / 2) / 2
    Wq, Hq = W // 2, H // 2
    key = ('rm', int(cx), int(cy))
    m = _NOISE.get(key)
    if m is None:
        yy, xx = np.mgrid[0:Hq, 0:Wq].astype(np.float32)
        a = np.arctan2(yy - cy, xx - cx)
        r = np.hypot(xx - cx, yy - cy)
        m = ((a / (2 * math.pi) + 0.5) * 512 * 2, np.sqrt(r) * 34.0)
        if len(_NOISE) > 40: _NOISE.clear()
        _NOISE[key] = m
    mv = np.mod(m[0], 512).astype(np.float32); mu = np.mod(m[1] - f * p.get('speed', 60.0), 1024).astype(np.float32)
    g = cv2.remap(tex, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    k = p.get('contrast', 1.8)
    g = cv2.convertScaleAbs(g, alpha=k, beta=-(k - 1) * 128 + p.get('bias', 0))
    out = cv2.LUT(cv2.merge([g, g, g]), lut_of(p.get('pal', 'green')))
    return cv2.resize(out, (W, H), interpolation=cv2.INTER_LINEAR)


def bg_void(f, p):
    out = np.empty((H, W, 3), np.uint8)
    c0 = hexc(p.get('top', '#000000')); c1 = hexc(p.get('bottom', p.get('top', '#000000')))
    if c0 == c1:
        out[:] = c0
    else:
        t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        out[:] = (np.array(c0, np.float32) * (1 - t) + np.array(c1, np.float32) * t)
    return out


def smoke_layer(dst, f, dens, pal=('#3a2f28', '#8a7460', '#d8c8a8'), seed=3, speed=1.0, scale=3.2):
    """full-screen drifting smoke with density 0..1 (screen space)"""
    if dens <= 0.004: return
    tex = _cloud_tex(seed); tex2 = _cloud_tex(seed + 1)
    Wq, Hq = W // 4, H // 4
    def samp(t, ox, oy, sc):
        M = np.array([[1 / sc, 0, ox], [0, 1 / sc, oy]], np.float64)
        return cv2.warpAffine(t, M, (Wq, Hq), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP)
    a = samp(tex, f * 1.3 * speed, f * 0.35 * speed, scale / 4 * 2.0).astype(np.float32)
    b = samp(tex2, -f * 0.8 * speed + 300, f * 0.6 * speed + 100, scale / 4 * 3.4).astype(np.float32)
    n = (0.55 * a + 0.45 * b) / 255.0
    cover = np.clip((n - (1 - dens) * 0.9) / 0.35 + dens * dens * 0.6, 0, 1)
    shade = np.clip((n - 0.3) / 0.5, 0, 1)
    c = [np.array(hexc(x), np.float32) for x in pal]
    col = np.where(shade[..., None] < 0.5, c[0] + (c[1] - c[0]) * (shade[..., None] * 2), c[1] + (c[2] - c[1]) * (shade[..., None] * 2 - 1))
    col = cv2.resize(col.astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    al = cv2.resize((cover * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    inv = cv2.bitwise_not(al)
    t = cv2.multiply(dst, cv2.merge([inv, inv, inv]), scale=1 / 255.0)
    dst[:] = cv2.add(t, cv2.multiply(col, cv2.merge([al, al, al]), scale=1 / 255.0))


# ------------------------------------------------------------------ actors
def actor_matrix(cam, fr, a):
    """sprite edge coords -> screen. a: dict(x, y, face, rot, sx, sy, pivot)"""
    face = a.get('face', 1); sx = a.get('sx', 1.0); sy = a.get('sy', 1.0)
    L = np.array([[face * sx, 0, -face * sx * fr.ax], [0, sy, -sy * fr.ay], [0, 0, 1.0]])
    rot = a.get('rot', 0.0)
    if rot:
        pv = a.get('pivot', 0.0)
        A = np.array([[1, 0, 0], [0, 1, -pv], [0, 0, 1.0]]) @ gfx.affine(1, 1, rot) @ np.array([[1, 0, 0], [0, 1, pv], [0, 0, 1.0]])
        L = A @ L
    return cam.M @ np.array([[1, 0, a['x']], [0, -1, a['y']], [0, 0, 1.0]]) @ L


def _col(c, default=(255, 255, 255)):
    """'#rrggbb' ou (b, g, r) -> (b, g, r)"""
    if c is None: return default
    return hexc(c) if isinstance(c, str) else tuple(c)


def sprite_mask(rgba, Mx, pad=0):
    """masque alpha (uint8) du sprite à l'écran (matrice Mx : coordonnées de bord du sprite -> écran) -> (masque, x0, y0)"""
    h, w = rgba.shape[:2]
    cor = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], np.float64).T
    q = Mx @ cor
    x0 = int(math.floor(q[0].min())) - pad - 2; y0 = int(math.floor(q[1].min())) - pad - 2
    x1 = int(math.ceil(q[0].max())) + pad + 2; y1 = int(math.ceil(q[1].max())) + pad + 2
    X0, Y0, X1, Y1 = max(x0, -pad - 2), max(y0, -pad - 2), min(x1, W + pad + 2), min(y1, H + pad + 2)
    if X1 <= X0 or Y1 <= Y0 or (X1 - X0) * (Y1 - Y0) > 9e6: return None, 0, 0
    Mi = np.array([[1, 0, -X0 - 0.5], [0, 1, -Y0 - 0.5], [0, 0, 1.0]]) @ Mx @ np.array([[1, 0, 0.5], [0, 1, 0.5], [0, 0, 1.0]])
    m = cv2.warpAffine(np.ascontiguousarray(rgba[..., 3]), Mi[:2], (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return m, X0, Y0


def _halo(dst, fr, Mx, cam, rim):
    """lueur douce AUTOUR du sprite (contour lumineux, partie floue), additive, côté lumière si rim['light']"""
    amt = rim.get('halo', 0.35) * rim.get('amt', 1.0)
    if amt <= 0.01: return
    px = min(16.0, max(2.0, rim.get('halo_px', 0.9) * cam.z))
    m, x0, y0 = sprite_mask(fr.rgba, Mx, pad=int(px * 3))
    if m is None: return
    lt = rim.get('light')
    if lt is not None:            # décaler le halo vers la lumière : il dépasse surtout de ce côté
        L = math.hypot(lt[0], lt[1]) + 1e-9
        ox, oy = lt[0] / L * px * 0.8, -lt[1] / L * px * 0.8
        m = cv2.warpAffine(m, np.array([[1, 0, ox], [0, 1, oy]], np.float64), (m.shape[1], m.shape[0]))
    m = cv2.GaussianBlur(m, (0, 0), px)
    gfx.add_mask(dst, m, _col(rim.get('halo_color') or rim.get('color'), (255, 230, 205)), x0, y0, amt)


def _light_points(dst, cam, sh, fr, Mx, gk, faces, air, a):
    """lueur du NOYAU (ancrée au torse, image par image) et des YEUX"""
    def scr(dx, dy):     # (unités monde relatives à l'ancre, repère de l'image) -> écran
        px = fr.ax + dx / sh.scale; py = fr.ay - dy / sh.scale
        return Mx[0, 0] * px + Mx[0, 1] * py + Mx[0, 2], Mx[1, 0] * px + Mx[1, 1] * py + Mx[1, 2]
    zk = math.sqrt(abs(Mx[0, 0] * Mx[1, 1] - Mx[0, 1] * Mx[1, 0]))          # px écran par px de planche
    co = a.get('core')
    if co:
        amt = co.get('amt', 1.0)
        dx, dy = sh.core_point(gk, faces, air)
        x, y = scr(dx, dy)
        R = co.get('r', 4.0) * zk
        c = _col(co.get('color'), hexc('#ff2a1a'))
        hot = _col(co.get('hot'), hexc('#ffe0d0'))
        dk = co.get('dark', 0.0)
        if dk > 0.01:                   # noyau ÉTEINT : l'emblème du torse s'assombrit (gris froid, sans lueur)
            m, x0, y0 = sprite_mask(fr.rgba, Mx)
            if m is not None:
                yy, xx = np.ogrid[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
                fall = np.clip(1.25 - np.hypot(xx - x, yy - y) / (R * 1.9), 0, 1) ** 1.5
                gfx.blend_mask(dst, (m * np.clip(fall, 0, 1)).astype(np.uint8), (38, 30, 30), x0, y0, min(1.0, dk))
        if co.get('spill', 0.35) > 0 and amt > 0.004:   # la lumière déborde un peu sur les plaques du torse (masquée par le sprite)
            m, x0, y0 = sprite_mask(fr.rgba, Mx)
            if m is not None:
                yy, xx = np.ogrid[y0:y0 + m.shape[0], x0:x0 + m.shape[1]]
                fall = np.clip(1 - np.hypot(xx - x, yy - y) / (R * 2.6), 0, 1) ** 2.2
                gfx.add_mask(dst, (m * fall).astype(np.uint8), c, x0, y0, co.get('spill', 0.35) * amt)
        glow(dst, x, y, R * 3.6, color=c, gain=0.5 * amt)
        glow(dst, x, y, R * 1.6, color=c, gain=0.9 * amt, p=1.5)
        glow(dst, x, y, R * 0.7, color=hot, gain=1.0 * amt, p=1.2)
    ey = a.get('eyes')
    if ey:
        amt = ey.get('amt', 1.0)
        c = _col(ey.get('color'), hexc('#ff2a1a'))
        R = ey.get('r', 1.6) * zk
        for (dx, dy) in sh.eye_points(gk, faces, air):
            x, y = scr(dx, dy)
            glow(dst, x, y, R * 4.0, color=c, gain=0.6 * amt)
            glow(dst, x, y, R * 1.3, color=(200, 220, 255), gain=0.9 * amt, p=1.3)
            if ey.get('streak', 0) > 0:
                glow(dst, x, y, R * 14 * ey['streak'], R * 0.5, color=c, gain=0.8 * amt, p=1.5)


def depth_cam(cam, d, bg=None):
    """PROFONDEUR d'un perso (ou d'un effet) : caméra équivalente pour un objet posé à la profondeur d (unités monde,
    + = plus loin, - = plus près de la caméra), même projection que le décor peint (distance qui dépend du zoom des décors
    « école » : decor_ecole.distance ; 300 sinon). Sa ligne de sol monte vers l'horizon et il rapetisse avec la distance.
    -> (Cam, sigma du flou de profondeur en px écran)"""
    bg = bg or {}
    df = float(bg.get('focus', 0.0) or 0.0)                  # mise au point en profondeur (combat3) : 0 = le plan des persos
    if not d and not df: return cam, 0.0
    var = str(bg.get('variant', ''))
    vue = var.split('.')[1] if (bg.get('kind', 'world') == 'world' and var.startswith('ecole.') and len(var.split('.')) > 1) else None
    if vue:
        from . import decor_ecole
        Dd = decor_ecole.distance(vue, cam.z)
    else:
        Dd = 300.0
    d = max(float(d), -0.85 * Dd)
    s = cam.z * Dd / (Dd + d)
    if vue:
        sig = decor_ecole.coc(vue, cam.z, d, bg.get('dof'))
    else:
        sig = min(22.0, (0.85 * cam.z * Dd / (Dd + df) + 2.2) * abs(d - df) / max(1.0, Dd + d))
    cy2 = cam.hc + (cam.cy - cam.hc) * cam.z / s
    return Cam(cam.cx, cy2, s, cam.roll, cam.hc, cam.shx, cam.shy), sig


def draw_actor(dst, cam, a, force_sil=None, soft=0.0):
    sh = sheet(a['sheet'])
    skin = a.get('skin')
    rim = a.get('rim') if force_sil is None else None
    fr = sh.frame_skin(a['gk'], a.get('faces'), a.get('air', False), skin)
    face = a.get('face', 1)
    if rim and rim.get('amt', 1.0) > 0.01:
        lt = rim.get('light')
        li = None if lt is None else (round(lt[0] * face, 2), round(-lt[1], 2))     # lumière dans le repère de l'image
        col = _col(rim.get('color'), (255, 230, 205))
        fr = sh.frame_rim(a['gk'], a.get('faces'), a.get('air', False), skin, ((col[2], col[1], col[0]), rim.get('amt', 0.85), int(rim.get('width', 1)), li,
                                                                              bool(rim.get('keep_outline', False))))
    if sh.scale != 1.0:
        a = dict(a); a['sx'] = a.get('sx', 1.0) * sh.scale; a['sy'] = a.get('sy', 1.0) * sh.scale
    sil = force_sil if force_sil is not None else a.get('sil')
    for g in a.get('ghosts', ()):
        gfr = sh.frame_skin(g['gk'], g.get('faces'), g.get('air', False), skin)
        if sh.scale != 1.0:
            g = dict(g); g['sx'] = g.get('sx', 1.0) * sh.scale; g['sy'] = g.get('sy', 1.0) * sh.scale
        pm = gfx.tint_sprite(gfr.rgba, alpha=g['alpha'], sil=sil if force_sil is not None else g.get('sil'), white=g.get('white', 0.0), mul=g.get('mul'))
        gfx.warp_pm(dst, pm, actor_matrix(cam, gfr, g))
    pm = gfx.tint_sprite(fr.rgba, alpha=a.get('alpha', 1.0), white=a.get('white', 0.0), mul=a.get('mul'), sil=sil, add=a.get('add'))
    if a.get('shade') and sil is None: pm = look2.ombrer(pm, a['shade'], face)      # face éclairée / face à l'ombre (look2)
    b = a.get('blur')
    Mx = actor_matrix(cam, fr, a)
    if rim and rim.get('amt', 1.0) > 0.01: _halo(dst, fr, Mx, cam, rim)
    if a.get('outline') and force_sil is None and (b is None or math.hypot(*b) < 2.5):
        ol = gfx.tint_sprite(fr.rgba, alpha=a.get('alpha', 1.0) * a['outline'], sil=(14, 8, 18))
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            gfx.warp_pm(dst, ol, Mx @ np.array([[1, 0, ox], [0, 1, oy], [0, 0, 1.0]]))
    gfx.warp_pm(dst, pm, Mx, blur=b, soft=soft if soft > 0.6 else 0.0)
    if force_sil is None and (a.get('core') or a.get('eyes')):
        _light_points(dst, cam, sh, fr, Mx, a['gk'], a.get('faces'), a.get('air', False), a)


def draw_shadow(dst, cam, a, floor_y=0.0):
    """ombre ovale au sol sous le perso (plus petite et plus pâle quand il est en l'air). a['shadow'] : True (défaut),
    False, ou dict(flat=0.2 (hauteur/largeur de l'ellipse : 0,5-0,7 en plongée, vue d'en haut), amt=1.0 (opacité x))"""
    sho = a.get('shadow', True)
    if not sho or a.get('alpha', 1.0) < 0.3: return
    sho = sho if isinstance(sho, dict) else {}
    alt = max(0.0, a['y'] - floor_y)
    k = 1.0 / (1.0 + alt / 60.0)
    rx = a.get('shw', 11.0) * (0.55 + 0.45 * k) * cam.z
    if rx < 2: return
    ry = max(1.5, rx * sho.get('flat', 0.2))
    x, y = cam.w2s(a['x'], floor_y)
    pad = int(rx) + 6
    x0, y0 = int(x) - pad, int(y) - int(ry) - 6
    w, h = 2 * pad, 2 * int(ry) + 12
    if gfx.clip_roi(x0, y0, w, h) is None: return
    m = np.zeros((h, w), np.uint8)
    cv2.ellipse(m, (int((x - x0) * 16), int((y - y0) * 16)), (int(rx * 16), int(ry * 16)), -cam.roll, 0, 360, 255, -1, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), max(1.0, cam.z * 0.25))
    gfx.blend_mask(dst, m, (20, 30, 12), x0, y0, min(1.0, 0.42 * (0.35 + 0.65 * k) * a.get('alpha', 1.0) * sho.get('amt', 1.0)))


# ------------------------------------------------------------------ post
_VIG = None


def vignette(dst, amt=0.35):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        d = np.hypot((xx - W / 8) / (W / 8), (yy - H / 8) / (H / 8))
        v = np.clip(1 - np.clip(d - 0.55, 0, 1) ** 2 * 1.0, 0, 1)
        _VIG = cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR)
    k = (1 - amt) + amt * _VIG
    k8 = (k * 255).astype(np.uint8)
    dst[:] = cv2.multiply(dst, cv2.merge([k8, k8, k8]), scale=1 / 255.0)


def bloom(dst, thresh=205, gain=0.55, sigma=9):
    small = cv2.resize(dst, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = cv2.subtract(small, np.full_like(small, thresh))
    br = cv2.GaussianBlur(br, (0, 0), sigma)
    br = cv2.convertScaleAbs(br, alpha=gain * 255.0 / (255 - thresh))
    dst[:] = cv2.add(dst, cv2.resize(br, (W, H), interpolation=cv2.INTER_LINEAR))


def zoom_blur(dst, cx, cy, amt=0.06, taps=5):
    acc = dst.astype(np.float32)
    for i in range(1, taps):
        s = 1 + amt * i / (taps - 1)
        M = np.array([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]], np.float64)
        acc += cv2.warpAffine(dst, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    dst[:] = (acc / taps).astype(np.uint8)


def chroma(dst, px=4):
    b, g, r = cv2.split(dst)
    M1 = np.array([[1, 0, px], [0, 1, 0]], np.float64); M2 = np.array([[1, 0, -px], [0, 1, 0]], np.float64)
    r = cv2.warpAffine(r, M1, (W, H), borderMode=cv2.BORDER_REPLICATE); b = cv2.warpAffine(b, M2, (W, H), borderMode=cv2.BORDER_REPLICATE)
    dst[:] = cv2.merge([b, g, r])


_CURVES = {}


def _curve_lut(k, pivot=0.5):
    """courbe en S (contraste doux sans écraser les extrêmes) : k 0..1, pivot = gris moyen conservé"""
    key = (round(k, 3), round(pivot, 3))
    lut = _CURVES.get(key)
    if lut is None:
        t = np.arange(256, dtype=np.float32) / 255.0
        lo = np.clip(t / max(1e-3, pivot), 0, 1); hi = np.clip((t - pivot) / max(1e-3, 1 - pivot), 0, 1)
        s_lo = pivot * (lo * lo * (3 - 2 * lo)); s_hi = pivot + (1 - pivot) * (hi * hi * (3 - 2 * hi))
        sm = np.where(t < pivot, s_lo, s_hi)
        lut = np.clip((t + k * (sm - t)) * 255.0 + 0.5, 0, 255).astype(np.uint8)
        _CURVES[key] = lut
    return lut


def grade(dst, g):
    """g: dict(mul=(b,g,r), sat=float, con=float, lift=(b,g,r),
               curve=0..1 (courbe en S), pivot=0.5, shadows=(b,g,r) (teinte ajoutée aux ombres, ex. violet),
               highlights=(b,g,r) (teinte ajoutée aux hautes lumières, ex. or), floor=(y0, amt, (b,g,r)) (dégradé sombre du bas
               de l'image : y0 fraction de H où il commence, amt opacité au bas))"""
    if not g: return
    if g.get('rapide'): return look2.etalonne(dst, g)      # film 2 : mêmes réglages appliqués par une table (5 fois plus rapide)
    f = dst
    fl = g.get('floor')
    if fl:
        y0 = int(H * fl[0]); amt = fl[1]; col = fl[2] if len(fl) > 2 else (40, 12, 26)
        if y0 < H and amt > 0.003:
            ramp = (np.linspace(0, 1, H - y0, dtype=np.float32) ** 1.4 * amt)[:, None, None]
            seg = f[y0:].astype(np.float32)
            f[y0:] = (seg * (1 - ramp) + np.asarray(col, np.float32) * ramp + 0.5).astype(np.uint8)
    sh_, hl_ = g.get('shadows'), g.get('highlights')
    if sh_ is not None or hl_ is not None:
        lum = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        acc = f.astype(np.float32)
        if sh_ is not None: acc += ((1 - lum) ** 2)[..., None] * np.asarray(sh_, np.float32)
        if hl_ is not None: acc += (lum ** 2)[..., None] * np.asarray(hl_, np.float32)
        f[:] = np.clip(acc + 0.5, 0, 255).astype(np.uint8)
    sat = g.get('sat', 1.0)
    if abs(sat - 1.0) > 0.01:
        gray = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        g3 = cv2.merge([gray, gray, gray])
        f = cv2.addWeighted(f, sat, g3, 1 - sat, 0)
    mul = g.get('mul'); con = g.get('con', 1.0); lift = g.get('lift', (0, 0, 0))
    if mul is not None or abs(con - 1.0) > 0.01 or any(lift):
        mul = mul or (1, 1, 1)
        chans = cv2.split(f)
        out = [cv2.convertScaleAbs(chans[c], alpha=mul[c] * con, beta=lift[c] - (con - 1) * 110 * mul[c]) for c in range(3)]
        f = cv2.merge(out)
    if g.get('curve', 0.0) > 0.003:
        f = cv2.LUT(f, _curve_lut(g['curve'], g.get('pivot', 0.5)))
    dst[:] = f


def letterbox(dst, amt):
    if amt <= 0.002: return
    h = int(H * 0.105 * amt)
    dst[:h] = 0; dst[H - h:] = 0


# ------------------------------------------------------------------ frame
def render_view(dl, view=None):
    f = dl['f']
    cam = Cam(*(view['cam'] if view else dl['cam']))
    bg = dl['bg']
    imp = dl.get('impact')
    kind = bg.get('kind', 'world')
    r2 = decor2.est_r2(bg) and not imp
    if imp:
        frame = bg_void(f, dict(top=imp.get('bg', '#000000')))
    elif kind == 'world' and r2:              # décors réalistes du film 2 (engine/decor2.py) : fond = fonction de l'image et des persos
        frame = decor2.render(cam.as_dict(), bg, f, dl)
        mix = bg.get('mix')
        if mix and mix[1] > 0.004 and str(mix[0]).startswith('r2.'):
            frame = cv2.addWeighted(frame, 1 - mix[1], decor2.render(cam.as_dict(), dict(bg, variant=mix[0]), f, dl), mix[1], 0)
    elif kind == 'world':
        bd = backdrop.get(bg.get('variant', 'gold'))
        frame = backdrop.render_bg(cam.as_dict(), bd, decal=backdrop.decal_tex(bg.get('decals')), dof=bg.get('dof'), blur_x=bg.get('blur_x', 0.0))
        mix = bg.get('mix')
        if mix and mix[1] > 0.004:
            bd2 = backdrop.get(mix[0])
            fr2 = backdrop.render_bg(cam.as_dict(), bd2, decal=backdrop.decal_tex(bg.get('decals')), dof=bg.get('dof'), blur_x=bg.get('blur_x', 0.0))
            frame = cv2.addWeighted(frame, 1 - mix[1], fr2, mix[1], 0)
    elif kind == 'streak':
        frame = bg_streak(f, bg)
    elif kind == 'radial':
        frame = bg_radial(f, bg)
    else:
        frame = bg_void(f, bg)
    dim = bg.get('dim', 0.0)
    if dim > 0.004 and not imp:
        tint = bg.get('dim_color', (0, 0, 0))
        cv2.addWeighted(frame, 1 - dim, np.full_like(frame, tint), dim, 0, dst=frame)
    if bg.get('grade') and not imp:          # étalonnage du DÉCOR seul (les persos, dessinés après, n'y passent pas)
        grade(frame, bg['grade'])
    fxs = dl.get('fx', ())
    acts = dl.get('actors', ())
    only = view.get('only') if view else None
    if only is not None:          # case d'écran partagé : seulement ses persos et les effets qui leur sont attachés
        acts = [a for a in acts if a.get('name') in only]
        fxs = [e for e in fxs if len(e) < 7 or e[6] is None or e[6] in only]
    dcams = [depth_cam(cam, a.get('d', 0.0), bg) for a in acts]          # profondeur propre à chaque perso

    def fcam(p):
        return depth_cam(cam, p['d'], bg)[0] if p.get('d') else cam
    if r2:                                    # ombres portées douces + persos éclairés par le lieu (engine/look2.py)
        for a, (ca, _) in zip(acts, dcams): look2.ombres(frame, ca, a, bg)
        acts = [look2.acteur(a, bg) for a in acts]
    elif kind == 'world' and not imp:
        for a, (ca, _) in zip(acts, dcams): draw_shadow(frame, ca, a)
    if not imp:
        for e in fxs:
            if e[5] == 'under': FX[e[0]](frame, fcam(e[4]), e[1], e[2], e[3], e[4])
    else:
        for e in imp.get('under', ()):
            FX[e[0]](frame, fcam(e[4]), e[1], e[2], e[3], e[4])
    for a, (ca, sg) in zip(acts, dcams):
        draw_actor(frame, ca, a, force_sil=(hexc(imp['fg']) if imp and imp.get('fg') else None), soft=0.0 if imp else sg)
    if r2: decor2.render_front(frame, cam.as_dict(), bg, f, dl)      # premier plan du décor (herbes, poussière) devant les persos
    if imp:
        for e in imp.get('over', ()):
            FX[e[0]](frame, fcam(e[4]), e[1], e[2], e[3], e[4])
    else:
        for e in fxs:
            if e[5] == 'over': FX[e[0]](frame, fcam(e[4]), e[1], e[2], e[3], e[4])
    return frame, cam


_FROZEN = {}


def _compose_split(dl):
    """écran partagé : chaque case rendue avec sa propre caméra (déjà recentrée sur la case), puis le trait noir"""
    frame = np.zeros((H, W, 3), np.uint8)
    cam = None
    whites = dl.get('split_white', ())
    for k, sp_ in enumerate(dl['split']):
        ct, poly = sp_[0], sp_[1]
        only = sp_[2] if len(sp_) > 2 else None
        if k in whites:
            img = np.full((H, W, 3), 255, np.uint8); c = Cam(*ct)
        else:
            img, c = render_view(dl, view={'cam': ct, 'only': only})
        if cam is None: cam = c
        m, x0, y0 = gfx.poly_mask(np.array(poly, np.float32), pad=1)
        if m is None: continue
        x1, y1 = max(0, x0), max(0, y0); x2, y2 = min(W, x0 + m.shape[1]), min(H, y0 + m.shape[0])
        mm = m[y1 - y0:y2 - y0, x1 - x0:x2 - x0].astype(np.float32)[..., None] / 255.0
        frame[y1:y2, x1:x2] = (img[y1:y2, x1:x2] * mm + frame[y1:y2, x1:x2] * (1 - mm)).astype(np.uint8)
    sl = dl.get('split_line')
    if sl:       # v2 : seulement le trait entre les deux cases (rien sur les bords de l'écran)
        xt, xb, wd = sl
        gfx.line_mask_draw(frame, [np.array([(xt, -20), (xb, H + 20)], np.float32)], (0, 0, 0), width=wd, alpha=1.0, additive=False)
    else:        # ancienne API (D.split = [(caméra, polygone)]) : bords des polygones, sauf ceux qui longent l'écran
        segs = []
        for sp_ in dl['split']:
            poly = sp_[1]
            for i in range(len(poly)):
                (ax, ay), (bx, by) = poly[i], poly[(i + 1) % len(poly)]
                on_border = (ax == bx and ax in (0, W)) or (ay == by and ay in (0, H))
                if not on_border: segs.append(np.array([(ax, ay), (bx, by)], np.float32))
        if segs: gfx.line_mask_draw(frame, segs, (0, 0, 0), width=14, alpha=1.0, additive=False)
    return frame, cam


def glitch(dst, f, g):
    """image qui saute : bandes horizontales décalées, couches RVB séparées, saut vertical. g: amt, jump, rgb, seed"""
    amt = g.get('amt', 1.0)
    r = gfx.rng(g.get('seed', f))
    src = dst.copy()
    if g.get('jump', True):
        dy = int((r.random() - 0.5) * 2 * H * 0.045 * amt)
        if dy: src = np.roll(src, dy, axis=0)
    out = src.copy()
    y = 0
    while y < H:
        hgt = int(8 + r.random() * 90)
        if r.random() < 0.55 * amt:
            dx = int((r.random() - 0.5) * 2 * W * 0.06 * amt)
            out[y:y + hgt] = np.roll(src[y:y + hgt], dx, axis=1)
        y += hgt
    if g.get('rgb', True):
        px = int(6 + 14 * amt * r.random())
        b, gg, rr = cv2.split(out)
        rr = np.roll(rr, px, axis=1); b = np.roll(b, -px, axis=1)
        out = cv2.merge([b, gg, rr])
    dst[:] = out


def _crack(dst, c):
    """fissures blanches sur le trait de l'écran partagé (juste avant qu'il se brise)"""
    xt, xb, wd = c['line']
    ax, ay = c['at']
    u = (c['age'] + 1) / max(1, c['n'])
    r = gfx.rng(c['seed'])
    dxl, dyl = (xb - xt) / H, 1.0
    L = math.hypot(dxl, dyl); dxl, dyl = dxl / L, dyl / L
    polys = []
    for sgn_ in (-1, 1):                    # le long du trait, vers le haut et vers le bas
        pts = [(ax, ay)]; x, y = ax, ay
        n = int(6 + 14 * u)
        for i in range(n):
            st = 40 + 30 * r.random()
            x += sgn_ * dxl * st + (r.random() - 0.5) * 26; y += sgn_ * dyl * st
            pts.append((x, y))
        polys.append(np.array(pts, np.float32))
    for i in range(7):                       # branches de part et d'autre
        a = r.random() * 2 * math.pi
        pts = [(ax, ay)]; x, y = ax, ay
        for k in range(int(2 + 5 * u)):
            a += (r.random() - 0.5) * 0.8
            st = 22 + 26 * r.random()
            x += math.cos(a) * st; y += math.sin(a) * st
            pts.append((x, y))
        polys.append(np.array(pts, np.float32))
    gfx.line_mask_draw(dst, polys, (255, 240, 225), width=7, alpha=0.5, blur=3.0)
    gfx.line_mask_draw(dst, polys, (255, 255, 255), width=2.5, alpha=1.0)
    glow(dst, ax, ay, 90 + 80 * u, color=(255, 240, 230), gain=0.7)


def _shards(c):
    """triangles (éclats) dans une bande autour du trait, plus serrés près du point d'impact (graine fixe)"""
    xt, xb, wd = c['line']
    ax, ay = c['at']
    r = gfx.rng(c['seed'] + 7)
    band = c['band']
    def line_x(y): return xt + (xb - xt) * y / H
    pts = []
    for i in range(c['n']):
        y = ay + (r.random() - 0.5) * 2 * H * (0.25 + 0.75 * r.random()) if i % 3 else ay + (r.random() - 0.5) * H * 0.35
        y = min(H + 40, max(-40, y))
        x = line_x(y) + (r.random() - 0.5) * band
        pts.append((x, y))
    for y in np.linspace(-60, H + 60, 9):          # bords de la bande
        for sg in (-1, 1): pts.append((line_x(y) + sg * band * 0.5, y))
    sub = cv2.Subdiv2D((-400, -400, W + 800, H + 800))
    for q in pts: sub.insert((float(q[0]), float(q[1])))
    tris = []
    for t in sub.getTriangleList():
        tri = np.array(t, np.float32).reshape(3, 2)
        cx, cy = tri.mean(0)
        if abs(cx - line_x(cy)) > band * 0.5 or cy < -80 or cy > H + 80: continue
        if np.abs(tri[:, 0] - line_x(cy)).max() > band * 0.9: continue
        tris.append(tri)
    return tris


def _shatter(dst, c):
    """éclats de la vitre (image figée de l'écran partagé) qui volent au-dessus du plan qui suit"""
    fz = _FROZEN.get(c['fkey'])
    if fz is None:
        if len(_FROZEN) > 4: _FROZEN.clear()
        fz = _FROZEN[c['fkey']] = render_frame(c['frozen'], with_ui=False)
    age, dur = c['age'], c['dur']
    ax, ay = c['at']
    r = gfx.rng(c['seed'] + 11)
    pw = c['power']
    t = age + 1
    for tri in _shards(c):
        cx, cy = tri.mean(0)
        dx, dy = cx - ax, cy - ay
        d = math.hypot(dx, dy) + 1e-6
        side = 1 if cx > (c['line'][0] + c['line'][1]) / 2 + (c['line'][1] - c['line'][0]) * (cy / H - 0.5) else -1
        sp = pw * (9 + 16 * r.random()) * (1.6 - min(1.0, d / 500))
        vx = dx / d * sp * 0.6 + side * pw * (6 + 10 * r.random())
        vy = dy / d * sp * 0.6 - pw * (4 + 8 * r.random())
        om = (r.random() - 0.5) * 0.22
        ds = (r.random() - 0.35) * 0.05                       # certains éclats viennent vers la caméra (grossissent)
        g = 1.3
        ox, oy = vx * t, vy * t + 0.5 * g * t * t
        th = om * t; s = max(0.2, 1 + ds * t)
        cs, sn = math.cos(th) * s, math.sin(th) * s
        A = np.array([[cs, -sn, cx + ox - (cs * cx - sn * cy)], [sn, cs, cy + oy - (sn * cx + cs * cy)]], np.float64)
        q = (A[:, :2] @ tri.T).T + A[:, 2]
        x0, y0 = int(math.floor(q[:, 0].min())) - 2, int(math.floor(q[:, 1].min())) - 2
        x1, y1 = int(math.ceil(q[:, 0].max())) + 3, int(math.ceil(q[:, 1].max())) + 3
        cl = gfx.clip_roi(x0, y0, x1 - x0, y1 - y0)
        if cl is None: continue
        X0, Y0, X1, Y1 = cl
        A2 = A.copy(); A2[0, 2] -= X0; A2[1, 2] -= Y0
        piece = cv2.warpAffine(fz, A2, (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        piece = cv2.convertScaleAbs(piece, alpha=1.08, beta=10)          # le verre accroche la lumière
        m = np.zeros((Y1 - Y0, X1 - X0), np.uint8)
        cv2.fillPoly(m, [np.round((q - [X0, Y0]) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        fade = 1.0 if age < dur * 0.6 else max(0.0, (dur - age) / (dur * 0.4))
        a = (m.astype(np.float32) / 255.0 * fade)[..., None]
        roi = dst[Y0:Y1, X0:X1]
        roi[:] = (piece * a + roi * (1 - a)).astype(np.uint8)
        gfx.line_mask_draw(dst, [np.vstack([q, q[:1]])], (255, 255, 255), width=1.6, alpha=0.5 * fade, additive=True)
    if age < 4:
        glow(dst, ax, ay, 260 * (1 + age * 0.4), color=(255, 245, 235), gain=0.9 * (1 - age / 4))


def render_frame(dl, with_ui=True):
    if dl.get('split'):
        frame, cam = _compose_split(dl)
    else:
        frame, cam = render_view(dl)
    post = dl.get('post', {})
    imp = dl.get('impact')
    if not imp:
        sm = post.get('smoke')
        if sm: smoke_layer(frame, dl['f'], sm.get('dens', 0.0), sm.get('pal', ('#3a2f28', '#8a7460', '#d8c8a8')), sm.get('seed', 3), sm.get('speed', 1.0))
        for e in dl.get('fx', ()):
            if e[5] == 'screen': FX[e[0]](frame, cam, e[1], e[2], e[3], e[4])
        if post.get('grade'): grade(frame, post['grade'])
        if post.get('bloom', True): bloom(frame, gain=post.get('bloom_gain', 0.5))
        zb = post.get('zoomblur')
        if zb: zoom_blur(frame, zb[0], zb[1], zb[2])
        if post.get('chroma'): chroma(frame, int(post['chroma']))
        hd = post.get('hud')
        if hd:
            if hd.get('v', 1) >= 2: ui.scanner(frame, dl['f'], hd, cam)
            else: ui.hud(frame, dl['f'], hd, cam)
        vg = post.get('vignette', 0.3)
        if vg and not (hd and hd.get('v', 1) >= 2 and hd.get('tint', 1.0) > 0.5): vignette(frame, vg)
        for e in dl.get('fx', ()):
            if e[5] == 'top': FX[e[0]](frame, cam, e[1], e[2], e[3], e[4])
    if dl.get('crack'): _crack(frame, dl['crack'])
    if dl.get('shatter'): _shatter(frame, dl['shatter'])
    if post.get('glitch'): glitch(frame, dl['f'], post['glitch'])
    letterbox(frame, post.get('letterbox', 0.0))
    if with_ui:
        ui.CTX['letterbox'] = post.get('letterbox', 0.0)
        ui.CTX['members'] = any(u[0] == 'members' for u in dl.get('ui', ()))      # le compteur réserve le haut droit
        for u in dl.get('ui', ()):
            ui.draw(frame, dl['f'], u)
    fade = post.get('fade')
    if fade and fade[1] > 0.003:
        cv2.addWeighted(frame, 1 - fade[1], np.full_like(frame, hexc(fade[0])), fade[1], 0, dst=frame)
    return frame
