"""Frame renderer: display-list entry -> uint8 BGR 1920x1080."""
import math
import numpy as np
import cv2
from . import gfx, fx, pixfx, backdrop, ui
from .gfx import W, H, hexc
from .camera import Cam
from .sprites import sheet
from .fx import FX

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


def draw_actor(dst, cam, a, force_sil=None):
    sh = sheet(a['sheet'])
    skin = a.get('skin')
    fr = sh.frame_skin(a['gk'], a.get('faces'), a.get('air', False), skin)
    if sh.scale != 1.0:
        a = dict(a); a['sx'] = a.get('sx', 1.0) * sh.scale; a['sy'] = a.get('sy', 1.0) * sh.scale
    sil = force_sil if force_sil is not None else a.get('sil')
    for g in a.get('ghosts', ()):
        gfr = sh.frame_skin(g['gk'], g.get('faces'), g.get('air', False), skin)
        pm = gfx.tint_sprite(gfr.rgba, alpha=g['alpha'], sil=sil if force_sil is not None else g.get('sil'), white=g.get('white', 0.0), mul=g.get('mul'))
        gfx.warp_pm(dst, pm, actor_matrix(cam, gfr, g))
    pm = gfx.tint_sprite(fr.rgba, alpha=a.get('alpha', 1.0), white=a.get('white', 0.0), mul=a.get('mul'), sil=sil, add=a.get('add'))
    b = a.get('blur')
    Mx = actor_matrix(cam, fr, a)
    if a.get('outline') and force_sil is None and (b is None or math.hypot(*b) < 2.5):
        ol = gfx.tint_sprite(fr.rgba, alpha=a.get('alpha', 1.0) * a['outline'], sil=(14, 8, 18))
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            gfx.warp_pm(dst, ol, Mx @ np.array([[1, 0, ox], [0, 1, oy], [0, 0, 1.0]]))
    gfx.warp_pm(dst, pm, Mx, blur=b)


def draw_shadow(dst, cam, a, floor_y=0.0):
    if not a.get('shadow', True) or a.get('alpha', 1.0) < 0.3: return
    alt = max(0.0, a['y'] - floor_y)
    k = 1.0 / (1.0 + alt / 60.0)
    rx = a.get('shw', 11.0) * (0.55 + 0.45 * k) * cam.z
    if rx < 2: return
    ry = max(1.5, rx * 0.2)
    x, y = cam.w2s(a['x'], floor_y)
    pad = int(rx) + 6
    x0, y0 = int(x) - pad, int(y) - int(ry) - 6
    w, h = 2 * pad, 2 * int(ry) + 12
    if gfx.clip_roi(x0, y0, w, h) is None: return
    m = np.zeros((h, w), np.uint8)
    cv2.ellipse(m, (int((x - x0) * 16), int((y - y0) * 16)), (int(rx * 16), int(ry * 16)), -cam.roll, 0, 360, 255, -1, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), max(1.0, cam.z * 0.25))
    gfx.blend_mask(dst, m, (20, 30, 12), x0, y0, 0.42 * (0.35 + 0.65 * k) * a.get('alpha', 1.0))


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


def grade(dst, g):
    """g: dict(mul=(b,g,r), sat=float, con=float, lift=(b,g,r))"""
    if not g: return
    f = dst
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
    if imp:
        frame = bg_void(f, dict(top=imp.get('bg', '#000000')))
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
    fxs = dl.get('fx', ())
    acts = dl.get('actors', ())
    if kind == 'world' and not imp:
        for a in acts: draw_shadow(frame, cam, a)
    if not imp:
        for e in fxs:
            if e[5] == 'under': FX[e[0]](frame, cam, e[1], e[2], e[3], e[4])
    else:
        for e in imp.get('under', ()):
            FX[e[0]](frame, cam, e[1], e[2], e[3], e[4])
    for a in acts:
        draw_actor(frame, cam, a, force_sil=(hexc(imp['fg']) if imp and imp.get('fg') else None))
    if imp:
        for e in imp.get('over', ()):
            FX[e[0]](frame, cam, e[1], e[2], e[3], e[4])
    else:
        for e in fxs:
            if e[5] == 'over': FX[e[0]](frame, cam, e[1], e[2], e[3], e[4])
    return frame, cam


def render_frame(dl):
    if dl.get('split'):
        frame = np.zeros((H, W, 3), np.uint8)
        cam = None
        for (ct, poly) in dl['split']:
            img, c = render_view(dl, view={'cam': ct})
            if cam is None: cam = c
            m, x0, y0 = gfx.poly_mask(np.array(poly, np.float32), pad=1)
            if m is None: continue
            x1, y1 = max(0, x0), max(0, y0); x2, y2 = min(W, x0 + m.shape[1]), min(H, y0 + m.shape[0])
            mm = m[y1 - y0:y2 - y0, x1 - x0:x2 - x0].astype(np.float32)[..., None] / 255.0
            frame[y1:y2, x1:x2] = (img[y1:y2, x1:x2] * mm + frame[y1:y2, x1:x2] * (1 - mm)).astype(np.uint8)
        for (ct, poly) in dl['split']:
            p = np.array(poly + [poly[0]], np.float32)
            gfx.line_mask_draw(frame, [p], (0, 0, 0), width=14, alpha=1.0, additive=False)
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
        if post.get('hud'): ui.hud(frame, dl['f'], post['hud'], cam)
        vg = post.get('vignette', 0.3)
        if vg: vignette(frame, vg)
        for e in dl.get('fx', ()):
            if e[5] == 'top': FX[e[0]](frame, cam, e[1], e[2], e[3], e[4])
    letterbox(frame, post.get('letterbox', 0.0))
    ui.CTX['letterbox'] = post.get('letterbox', 0.0)
    for u in dl.get('ui', ()):
        ui.draw(frame, dl['f'], u)
    fade = post.get('fade')
    if fade and fade[1] > 0.003:
        cv2.addWeighted(frame, 1 - fade[1], np.full_like(frame, hexc(fade[0])), fade[1], 0, dst=frame)
    return frame
