"""Effects. World-space fx take the camera; screen-space fx ignore it. All are pure functions of (age, seed, params)."""
import math
import numpy as np
import cv2
from . import gfx
from .gfx import W, H, rng, hexc, glow, fill_poly, poly_mask, add_mask, blend_mask, warp_pm, tint_sprite, ease, line_mask_draw

FX = {}


def fx(name):
    def deco(fn):
        FX[name] = fn
        return fn
    return deco


SCHEMES = {   # core, mid, outer  (BGR)
    'fire': (hexc('#ffffff'), hexc('#ffe45a'), hexc('#ff7a14')),
    'blue': (hexc('#ffffff'), hexc('#a8f0ff'), hexc('#2a8cff')),
    'red': (hexc('#ffffff'), hexc('#ffc0a0'), hexc('#ff3020')),
    'pink': (hexc('#ffffff'), hexc('#ffc0f4'), hexc('#e63ad2')),
    'white': (hexc('#ffffff'), hexc('#e8f4ff'), hexc('#9ab8ff')),
    'gold': (hexc('#ffffff'), hexc('#fff29a'), hexc('#ffb81e')),
    'gold_aura': (hexc('#fff4b0'), hexc('#ffb428'), hexc('#d86400')),
    'fire_aura': (hexc('#ffe8a0'), hexc('#ff8a1c'), hexc('#c83008')),
    'purple': (hexc('#ffffff'), hexc('#e0b0ff'), hexc('#8a3cf0')),
    'green': (hexc('#ffffff'), hexc('#c8ffb0'), hexc('#3cd040')),
    'cyan': (hexc('#ffffff'), hexc('#c0ffff'), hexc('#20d8f0')),
}


def sch(name):
    return SCHEMES[name] if isinstance(name, str) else name


# ------------------------------------------------------------------ hits
@fx('hit')
def hit(dst, cam, age, dur, seed, p):
    """spiky HD burst. p: x, y (world), r (world px), scheme, ang (deg, direction the blow travels), n"""
    x, y = cam.w2s(p['x'], p['y'])
    R = p.get('r', 14) * cam.z
    c0, c1, c2 = sch(p.get('scheme', 'fire'))
    ang = math.radians(p.get('ang', 0.0)) - math.radians(cam.roll)
    n = p.get('n', 11)
    t = age / max(1, dur - 1)
    sd = seed + (age // 2) * 7
    if age <= 1:
        k = 0.8 + 0.25 * age
        glow(dst, x, y, R * 2.6 * k, color=c2, gain=0.8)
        fill_poly(dst, gfx.star_pts(x, y, R * 1.75 * k, R * 0.62 * k, n, sd + 2, rot=ang), c2, 0.9, blur=1.2)
        fill_poly(dst, gfx.star_pts(x, y, R * 1.35 * k, R * 0.5 * k, n, sd + 1, rot=ang + 0.2), c1, 1.0, blur=0.8)
        fill_poly(dst, gfx.star_pts(x, y, R * 1.0 * k, R * 0.42 * k, n, sd, rot=ang + 0.1), c0, 1.0)
        glow(dst, x, y, R * 0.9, color=(255, 255, 255), gain=1.0, p=1.2)
    elif age <= 3:
        k = 1.25 + 0.2 * (age - 2)
        a = 0.85 - 0.3 * (age - 2)
        glow(dst, x, y, R * 2.4 * k, color=c2, gain=0.45 * a)
        fill_poly(dst, gfx.star_pts(x, y, R * 1.7 * k, R * 0.85 * k, n, sd + 2, rot=ang), c2, 0.75 * a, blur=1.5)
        fill_poly(dst, gfx.star_pts(x, y, R * 1.3 * k, R * 0.78 * k, n, sd + 1, rot=ang), c1, 0.9 * a, blur=0.8)
        ring, x0, y0 = poly_mask(gfx.star_pts(x, y, R * 0.75 * k, R * 0.5 * k, n, sd, rot=ang))
        if ring is not None: add_mask(dst, ring, c0, x0, y0, 0.55 * a)
    # radiating streaks
    r = rng(seed + 99)
    m = p.get('streaks', 10)
    segs = []
    for i in range(m):
        a = r.random() * 2 * math.pi
        sp = (0.9 + 1.6 * r.random()) * R
        ln = (0.35 + 0.8 * r.random()) * R
        d0 = R * 0.5 + sp * (1 - (1 - t) ** 2)
        d1 = d0 + ln * (1 - t * 0.6)
        segs.append([(x + math.cos(a) * d0, y + math.sin(a) * d0), (x + math.cos(a) * d1, y + math.sin(a) * d1)])
    if segs and t < 1:
        line_mask_draw(dst, segs, c1, width=max(1.5, R * 0.05), alpha=(1 - t) ** 0.7, blur=0.6)
        line_mask_draw(dst, segs, (255, 255, 255), width=max(1.0, R * 0.025), alpha=(1 - t), blur=0.0)


@fx('sparks')
def sparks(dst, cam, age, dur, seed, p):
    """flying sparks with gravity. p: x,y, n, speed (world px/frame), ang, spread (deg), scheme, g"""
    r = rng(seed)
    n = p.get('n', 14); sp = p.get('speed', 5.0); g = p.get('g', 0.35)
    a0 = math.radians(p.get('ang', 90)); spread = math.radians(p.get('spread', 360))
    c0, c1, c2 = sch(p.get('scheme', 'fire'))
    t = age + 0.5
    segs = []; widths = []
    life = dur
    for i in range(n):
        a = a0 + (r.random() - 0.5) * spread
        v = sp * (0.35 + r.random())
        lf = life * (0.5 + 0.5 * r.random())
        if t > lf: continue
        vx, vy = math.cos(a) * v, math.sin(a) * v
        drag = 0.90
        k = (1 - drag ** t) / (1 - drag)
        k2 = (1 - drag ** max(0.0, t - 1.4)) / (1 - drag)
        px, py = p['x'] + vx * k, p['y'] + vy * k - 0.5 * g * t * t
        qx, qy = p['x'] + vx * k2, p['y'] + vy * k2 - 0.5 * g * max(0.0, t - 1.4) ** 2
        s0 = cam.w2s(px, py); s1 = cam.w2s(qx, qy)
        segs.append([s0, s1])
    if segs:
        fade = max(0.0, 1 - age / max(1, dur)) ** 0.6
        line_mask_draw(dst, segs, c2, width=max(2.0, cam.z * 0.7), alpha=fade, blur=1.2)
        line_mask_draw(dst, segs, c1, width=max(1.5, cam.z * 0.4), alpha=fade)


@fx('smear')
def smear(dst, cam, age, dur, seed, p):
    """crescent swoosh. p: x, y (centre), r, w, a0, a1 (deg, CCW from +x, world y up), scheme, face"""
    c0, c1, c2 = sch(p.get('scheme', 'white'))
    face = p.get('face', 1)
    a0, a1 = p['a0'], p['a1']
    t = (age + 1) / dur
    lead = a0 + (a1 - a0) * min(1.0, t * 1.9)
    tail = a0 + (a1 - a0) * max(0.0, (t - 0.42) / 0.58) ** 1.2
    if abs(lead - tail) < 2: return
    r = p.get('r', 22); w = p.get('w', 9)
    al = (1.0 if t < 0.6 else max(0.0, 1 - (t - 0.6) / 0.4)) * p.get('alpha', 0.95)
    N = 26

    def band(rr, ww, grow=0.0):
        outer, inner = [], []
        for i in range(N + 1):
            u = i / N
            a = math.radians(tail + (lead - tail) * u)
            th = ww * (math.sin(math.pi * u) ** 0.7) * (0.35 + 0.65 * u)
            ox = p['x'] + face * math.cos(a) * (rr + grow); oy = p['y'] + math.sin(a) * (rr + grow) * p.get('sy', 1.0)
            ix = p['x'] + face * math.cos(a) * (rr - th - grow); iy = p['y'] + math.sin(a) * (rr - th - grow) * p.get('sy', 1.0)
            outer.append(cam.w2s(ox, oy)); inner.append(cam.w2s(ix, iy))
        return np.array(outer + inner[::-1], np.float32)
    fill_poly(dst, band(r, w, 1.6), c2, 0.55 * al, blur=cam.z * 0.9, additive=True)
    fill_poly(dst, band(r, w, 0.8), c1, 0.9 * al, blur=1.0)
    fill_poly(dst, band(r, w * 0.72, 0.0), c0, al)


@fx('ring')
def ring(dst, cam, age, dur, seed, p):
    """expanding shock ring. p: x,y, r0, r1 (world), flat (ry/rx), color, width (world px)"""
    t = (age + 0.5) / dur
    e = 1 - (1 - t) ** 2.4
    rr = (p.get('r0', 6) + (p.get('r1', 60) - p.get('r0', 6)) * e) * cam.z
    flat = p.get('flat', 0.28)
    x, y = cam.w2s(p['x'], p['y'])
    col = p.get('color', (255, 255, 255))
    wd = max(1.0, p.get('width', 3.0) * cam.z * (1 - t) ** 0.8)
    al = (1 - t) ** 1.2 * p.get('alpha', 0.9)
    pad = int(rr + wd * 2 + 6)
    x0, y0 = int(x) - pad, int(y - rr * flat) - int(wd * 2) - 6
    w, h = 2 * pad, int(2 * rr * flat + wd * 4) + 12
    c = gfx.clip_roi(x0, y0, w, h)
    if c is None or w > 6000: return
    m = np.zeros((h, w), np.uint8)
    cv2.ellipse(m, (int((x - x0) * 16), int((y - y0) * 16)), (int(rr * 16), int(max(1, rr * flat) * 16)), -cam.roll, 0, 360, 255, max(1, int(wd)), cv2.LINE_AA, 4)
    if p.get('soft', 1.0) > 0: m = cv2.GaussianBlur(m, (0, 0), p.get('soft', 1.0))
    if p.get('add', True): add_mask(dst, m, col, x0, y0, al)
    else: blend_mask(dst, m, col, x0, y0, al)


@fx('flare')
def flare(dst, cam, age, dur, seed, p):
    """lens-flare glint. p: x,y (world) or sx,sy (screen), size (screen px), scheme"""
    if 'sx' in p: x, y = p['sx'], p['sy']
    else: x, y = cam.w2s(p['x'], p['y'])
    c0, c1, c2 = sch(p.get('scheme', 'pink'))
    t = (age + 0.5) / dur
    env = math.sin(math.pi * min(1.0, t)) ** 0.6
    s = p.get('size', 60) * (0.35 + 0.65 * env)
    rot = p.get('rot', 0.0) + cam.roll * 0
    glow(dst, x, y, s * 1.6, color=c2, gain=0.55 * env)
    glow(dst, x, y, s * 6.0, s * 0.16, color=c1, gain=0.95 * env, p=1.6, rot=rot)
    glow(dst, x, y, s * 0.14, s * 2.6, color=c1, gain=0.75 * env, p=1.6, rot=rot)
    glow(dst, x, y, s * 3.2, s * 0.07, color=(255, 255, 255), gain=env, p=1.3, rot=rot)
    glow(dst, x, y, s * 0.55, color=(255, 255, 255), gain=env, p=1.1)
    if p.get('halo', True):
        rr = s * 1.15
        pad = int(rr + 12); x0, y0 = int(x) - pad, int(y) - pad
        if gfx.clip_roi(x0, y0, 2 * pad, 2 * pad) is not None and pad < 2500:
            m = np.zeros((2 * pad, 2 * pad), np.uint8)
            cv2.circle(m, (int((x - x0) * 16), int((y - y0) * 16)), int(rr * 16), 255, max(1, int(s * 0.06)), cv2.LINE_AA, 4)
            m = cv2.GaussianBlur(m, (0, 0), max(1.0, s * 0.05))
            add_mask(dst, m, c2, x0, y0, 0.8 * env)


@fx('orb')
def orb(dst, cam, age, dur, seed, p):
    """energy ball. p: x,y, r (world), scheme, pulse"""
    x, y = cam.w2s(p['x'], p['y'])
    c0, c1, c2 = sch(p.get('scheme', 'blue'))
    r = p.get('r', 8) * cam.z * (1 + 0.08 * math.sin(age * 1.9 + seed))
    a = p.get('alpha', 1.0)
    glow(dst, x, y, r * 2.6, color=c2, gain=0.55 * a)
    glow(dst, x, y, r * 1.6, color=c1, gain=0.7 * a, p=1.5)
    m, x0, y0 = poly_mask(gfx.star_pts(x, y, r * 1.0, r * 0.93, 18, seed + age, jitter=0.08))
    if m is not None: blend_mask(dst, m, c0, x0, y0, a)
    glow(dst, x, y, r * 1.3, color=(255, 255, 255), gain=0.8 * a, p=1.2)


@fx('beam')
def beam(dst, cam, age, dur, seed, p):
    """energy beam from (x,y) along ang (deg) with length ln and half-width w (world px). grow: frames to full length"""
    c0, c1, c2 = sch(p.get('scheme', 'blue'))
    ang = math.radians(p.get('ang', 0.0))
    grow = p.get('grow', 3)
    ln = p.get('ln', 600) * min(1.0, (age + 1) / max(1, grow))
    fade = 1.0
    if 'fade' in p and age > dur - p['fade']: fade = max(0.0, (dur - age) / p['fade'])
    w = p.get('w', 8) * (0.9 + 0.12 * math.sin(age * 2.3)) * (0.4 + 0.6 * fade)
    dx, dy = math.cos(ang), math.sin(ang)
    nx, ny = -dy, dx
    r = rng(seed + age)

    def quad(ww, jit=0.0):
        pts_a, pts_b = [], []
        N = 14
        for i in range(N + 1):
            u = i / N
            wv = ww * (1 + jit * (r.random() - 0.5)) * (0.75 + 0.25 * min(1.0, u * 6))
            bx, by = p['x'] + dx * ln * u, p['y'] + dy * ln * u
            pts_a.append(cam.w2s(bx + nx * wv, by + ny * wv)); pts_b.append(cam.w2s(bx - nx * wv, by - ny * wv))
        return np.array(pts_a + pts_b[::-1], np.float32)
    fill_poly(dst, quad(w * 2.3, 0.3), c2, 0.55 * fade, blur=cam.z * 1.6, additive=True)
    fill_poly(dst, quad(w * 1.35, 0.25), c1, 0.95 * fade, blur=1.5)
    fill_poly(dst, quad(w * 0.8, 0.12), c0, fade)
    ex, ey = cam.w2s(p['x'], p['y'])
    glow(dst, ex, ey, w * cam.z * 3.2, color=c1, gain=0.9 * fade)
    glow(dst, ex, ey, w * cam.z * 1.6, color=(255, 255, 255), gain=fade, p=1.2)
    hx, hy = cam.w2s(p['x'] + dx * ln, p['y'] + dy * ln)
    glow(dst, hx, hy, w * cam.z * 2.6, color=c1, gain=0.8 * fade)


@fx('bolt')
def bolt(dst, cam, age, dur, seed, p):
    """lightning arcs around a point. p: x,y, r (world), n, scheme, or x2,y2 for a bolt between two points"""
    c0, c1, c2 = sch(p.get('scheme', 'blue'))
    r = rng(seed + age * 31)
    n = p.get('n', 3)
    polys = []
    for i in range(n):
        if 'x2' in p:
            ax, ay, bx, by = p['x'], p['y'], p['x2'], p['y2']
        else:
            a = r.random() * 2 * math.pi; R = p.get('r', 24) * (0.5 + 0.7 * r.random())
            a2 = a + (r.random() - 0.5) * 2.2
            ax, ay = p['x'] + math.cos(a) * R * 0.25, p['y'] + math.sin(a) * R * 0.25
            bx, by = p['x'] + math.cos(a2) * R, p['y'] + math.sin(a2) * R
        pts = [(ax, ay), (bx, by)]
        amp = math.hypot(bx - ax, by - ay) * 0.28
        for it in range(4):
            new = [pts[0]]
            for j in range(len(pts) - 1):
                mx, my = (pts[j][0] + pts[j + 1][0]) / 2, (pts[j][1] + pts[j + 1][1]) / 2
                ddx, ddy = pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]
                L = math.hypot(ddx, ddy) + 1e-6
                o = (r.random() - 0.5) * amp
                new += [(mx - ddy / L * o, my + ddx / L * o), pts[j + 1]]
            pts = new; amp *= 0.55
        polys.append(np.array([cam.w2s(q[0], q[1]) for q in pts], np.float32))
    a = p.get('alpha', 1.0)
    line_mask_draw(dst, polys, c2, width=max(2.0, cam.z * 1.1), alpha=0.9 * a, blur=max(1.5, cam.z * 0.5))
    line_mask_draw(dst, polys, c1, width=max(1.5, cam.z * 0.5), alpha=a, blur=0.6)
    line_mask_draw(dst, polys, (255, 255, 255), width=max(1.0, cam.z * 0.22), alpha=a)


@fx('aura')
def aura(dst, cam, age, dur, seed, p):
    """flame aura. p: x,y (feet, world), h (height, world px), w, scheme, power 0..1"""
    c0, c1, c2 = sch(p.get('scheme', 'blue'))
    pw = p.get('power', 1.0)
    if 'fadein' in p: pw *= min(1.0, (age + 1) / p['fadein'])
    if 'fadeout' in p and age > dur - p['fadeout']: pw *= max(0.0, (dur - age) / p['fadeout'])
    if pw <= 0.01: return
    hgt = p.get('h', 46) * (0.75 + 0.25 * pw); wid = p.get('w', 20) * (0.8 + 0.2 * pw)
    cx_, cy_ = p['x'], p['y'] + hgt * 0.36
    N = 46
    ph = age * 0.9 + seed

    def shape(k, sp):
        pts = []
        for i in range(N):
            a = 2 * math.pi * i / N
            up = max(0.0, math.sin(a))
            spike = (0.5 + 0.5 * math.sin(a * 7 + ph * 1.7 + sp)) * (0.5 + 0.5 * math.sin(a * 3 - ph * 1.1 + sp * 2)) + 0.35 * math.sin(a * 13 + ph * 2.3)
            rx = wid * k * (1 + 0.16 * spike)
            ry = hgt * (0.42 + 0.58 * up) * k * (1 + (0.42 * spike) * up)
            pts.append(cam.w2s(cx_ + math.cos(a) * rx, cy_ + math.sin(a) * ry - (1 - up) * hgt * 0.0))
        return np.array(pts, np.float32)
    sx, sy = cam.w2s(cx_, cy_)
    glow(dst, sx, sy, wid * cam.z * 2.6, hgt * cam.z * 1.5, color=c2, gain=0.42 * pw)
    fill_poly(dst, shape(1.0, 0.0), c2, 0.55 * pw, blur=cam.z * 1.2, additive=True)
    fill_poly(dst, shape(0.78, 1.3), c1, 0.38 * pw, blur=cam.z * 0.8, additive=True)
    fill_poly(dst, shape(0.5, 2.1), c0, 0.16 * pw, blur=cam.z * 0.9, additive=True)


@fx('trail')
def trail(dst, cam, age, dur, seed, p):
    """ribbon through world points p['pts'] (newest last), width w (world px), scheme"""
    pts = p['pts']
    if len(pts) < 2: return
    c0, c1, c2 = sch(p.get('scheme', 'blue'))
    w = p.get('w', 10)
    n = len(pts)
    L, Rr = [], []
    for i in range(n):
        j0, j1 = max(0, i - 1), min(n - 1, i + 1)
        dx, dy = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]
        d = math.hypot(dx, dy) + 1e-6
        nx, ny = -dy / d, dx / d
        ww = w * ((i + 1) / n) ** 1.3
        L.append((pts[i][0] + nx * ww, pts[i][1] + ny * ww)); Rr.append((pts[i][0] - nx * ww, pts[i][1] - ny * ww))
    al = p.get('alpha', 0.8)

    def poly(k):
        a = [(pts[i][0] + (L[i][0] - pts[i][0]) * k, pts[i][1] + (L[i][1] - pts[i][1]) * k) for i in range(n)]
        b = [(pts[i][0] + (Rr[i][0] - pts[i][0]) * k, pts[i][1] + (Rr[i][1] - pts[i][1]) * k) for i in range(n)]
        return np.array([cam.w2s(q[0], q[1]) for q in a + b[::-1]], np.float32)
    fill_poly(dst, poly(1.5), c2, 0.5 * al, blur=cam.z * 1.4, additive=True)
    fill_poly(dst, poly(0.9), c1, 0.65 * al, blur=cam.z * 0.5, additive=True)
    fill_poly(dst, poly(0.38), c0, 0.7 * al, blur=1.0, additive=True)


@fx('swirl')
def swirl(dst, cam, age, dur, seed, p):
    """spinning arcs around a ball. p: x,y (centre), r, scheme, flat"""
    c0, c1, c2 = sch(p.get('scheme', 'blue'))
    r = p.get('r', 17)
    sx, sy = cam.w2s(p['x'], p['y'])
    al = p.get('alpha', 1.0)
    glow(dst, sx, sy, r * cam.z * 1.9, color=c2, gain=0.55 * al)
    for i in range(3):
        a0 = (age * 67 + i * 120 + seed * 13) % 360
        q = dict(x=p['x'], y=p['y'], r=r * (1.0 - 0.1 * i), w=r * 0.42, a0=a0, a1=a0 + 150, scheme=(c0, c1, c2), face=p.get('face', 1), sy=p.get('flat', 1.0), alpha=0.9 * al)
        smear(dst, cam, 1, 3, seed, q)


# ------------------------------------------------------------------ screen-space
@fx('lines_r')
def lines_r(dst, cam, age, dur, seed, p):
    """radial speed lines toward a focus. p: sx, sy (screen) or x,y (world), inner (0..1), n, alpha, color"""
    if 'x' in p: fx_, fy_ = cam.w2s(p['x'], p['y'])
    else: fx_, fy_ = p.get('sx', W / 2), p.get('sy', H / 2)
    r = rng(seed + (age // p.get('hold', 2)) * 17)
    n = p.get('n', 46)
    inner = p.get('inner', 0.42)
    D = math.hypot(W, H) * 0.62
    al = p.get('alpha', 0.75)
    if 'fadein' in p: al *= min(1.0, (age + 1) / p['fadein'])
    if 'fadeout' in p and age >= dur - p['fadeout']: al *= max(0.0, (dur - age) / p['fadeout'])
    polys = []
    for i in range(n):
        a = r.random() * 2 * math.pi
        wd = (0.004 + 0.02 * r.random() ** 2) * p.get('thick', 1.0)
        ri = D * (inner + (1 - inner) * 0.55 * r.random())
        ro = D * 1.25
        c, s = math.cos(a), math.sin(a)
        polys.append(np.array([(fx_ + c * ri, fy_ + s * ri), (fx_ + math.cos(a - wd) * ro, fy_ + math.sin(a - wd) * ro), (fx_ + math.cos(a + wd) * ro, fy_ + math.sin(a + wd) * ro)], np.float32))
    m = np.zeros((H // 2, W // 2), np.uint8)
    cv2.fillPoly(m, [np.round(q * 8).astype(np.int32) for q in polys], 255, cv2.LINE_AA, 4)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    col = p.get('color', (255, 255, 255))
    if p.get('add', False): add_mask(dst, m, col, 0, 0, al)
    else: blend_mask(dst, m, col, 0, 0, al)


@fx('lines_d')
def lines_d(dst, cam, age, dur, seed, p):
    """directional streaks. p: ang (deg), n, alpha, color, speed (px/frame), len"""
    r = rng(seed)
    n = p.get('n', 36)
    ang = math.radians(p.get('ang', 0.0))
    sp = p.get('speed', 260.0)
    al = p.get('alpha', 0.6)
    if 'fadein' in p: al *= min(1.0, (age + 1) / p['fadein'])
    if 'fadeout' in p and age >= dur - p['fadeout']: al *= max(0.0, (dur - age) / p['fadeout'])
    c, s = math.cos(ang), math.sin(ang)
    span = math.hypot(W, H) * 1.3
    polys = []
    for i in range(n):
        off = (r.random() - 0.5) * span
        ln = p.get('len', 700) * (0.4 + 1.2 * r.random())
        th = (1.5 + 7 * r.random() ** 2) * p.get('thick', 1.0)
        ph = r.random() * (span + ln)
        u = ((ph + sp * age * (0.7 + 0.6 * r.random())) % (span + ln)) - (span + ln) / 2
        cx_, cy_ = W / 2 + c * u - s * off, H / 2 + s * u + c * off
        hx, hy = c * ln / 2, s * ln / 2
        nx, ny = -s * th, c * th
        polys.append(np.array([(cx_ - hx, cy_ - hy), (cx_ + hx, cy_ + hy - 0), (cx_ + hx + nx * 0.2, cy_ + hy + ny * 0.2), (cx_ - hx + nx, cy_ - hy + ny)], np.float32))
    m = np.zeros((H // 2, W // 2), np.uint8)
    cv2.fillPoly(m, [np.round(q * 8).astype(np.int32) for q in polys], 255, cv2.LINE_AA, 4)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    col = p.get('color', (255, 255, 255))
    if p.get('add', False): add_mask(dst, m, col, 0, 0, al)
    else: blend_mask(dst, m, col, 0, 0, al)


@fx('flash')
def flash(dst, cam, age, dur, seed, p):
    """full-frame flash. p: color, alpha, curve ('out' decays, 'in' grows, 'hold')"""
    t = age / max(1, dur)
    cv = p.get('curve', 'out')
    a = p.get('alpha', 1.0) * ((1 - t) ** p.get('pow', 1.5) if cv == 'out' else (t ** 1.5 if cv == 'in' else 1.0))
    if a <= 0.004: return
    col = np.array(p.get('color', (255, 255, 255)), np.float32)
    if p.get('add', False):
        dst[:] = cv2.add(dst, np.full((1, 1, 3), 0, np.uint8) + (col * a).astype(np.uint8))
    else:
        cv2.addWeighted(dst, 1 - a, np.full_like(dst, col.astype(np.uint8)), a, 0, dst=dst)


@fx('jag')
def jag(dst, cam, age, dur, seed, p):
    """flat jagged burst (impact frames). p: x,y (world) or sx,sy; r (screen px), n, color, rin, ax, ay"""
    if 'sx' in p: x, y = p['sx'], p['sy']
    else: x, y = cam.w2s(p['x'], p['y'])
    R = p.get('r', 520) * (1 + 0.12 * age)
    pts = gfx.star_pts(x, y, R, R * p.get('rin', 0.3), p.get('n', 18), seed + age * 3, rot=p.get('rot', 0.0), jitter=0.5, ax=p.get('ax', 1.0), ay=p.get('ay', 1.0))
    fill_poly(dst, pts, p.get('color', (255, 255, 255)), p.get('alpha', 1.0))


@fx('rays')
def rays(dst, cam, age, dur, seed, p):
    """soft god rays fanning from a point (world x,y or screen sx,sy). p: n, len (screen px), color, alpha, spread"""
    if 'sx' in p: x, y = p['sx'], p['sy']
    else: x, y = cam.w2s(p['x'], p['y'])
    r = rng(seed)
    n = p.get('n', 14); L = p.get('len', 1400)
    al = p.get('alpha', 0.35)
    if 'fadein' in p: al *= min(1.0, (age + 1) / p['fadein'])
    if 'fadeout' in p and age >= dur - p['fadeout']: al *= max(0.0, (dur - age) / p['fadeout'])
    polys = []
    rotv = age * p.get('spin', 0.004)
    for i in range(n):
        a = r.random() * 2 * math.pi + rotv * (1 if i % 2 else -1)
        wd = 0.02 + 0.06 * r.random()
        polys.append(np.array([(x, y), (x + math.cos(a - wd) * L, y + math.sin(a - wd) * L), (x + math.cos(a + wd) * L, y + math.sin(a + wd) * L)], np.float32))
    m = np.zeros((H // 4, W // 4), np.uint8)
    cv2.fillPoly(m, [np.round(q * 4).astype(np.int32) for q in polys], 255, cv2.LINE_AA, 4)
    m = cv2.GaussianBlur(m, (0, 0), 3.0)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    add_mask(dst, m, p.get('color', (255, 255, 255)), 0, 0, al)


@fx('streak')
def streak(dst, cam, age, dur, seed, p):
    """straight speed streak between two world points (dash line). p: x,y,x2,y2, w (world px), scheme"""
    c0, c1, c2 = sch(p.get('scheme', 'white'))
    t = (age + 0.5) / dur
    al = (1 - t) ** 1.3 * p.get('alpha', 1.0)
    w = p.get('w', 5) * (1 - 0.6 * t)
    ax, ay = cam.w2s(p['x'], p['y']); bx, by = cam.w2s(p['x2'], p['y2'])
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / L * w * cam.z, dx / L * w * cam.z
    def poly(k):
        return np.array([(ax, ay), ((ax + bx) / 2 + nx * k, (ay + by) / 2 + ny * k), (bx, by), ((ax + bx) / 2 - nx * k, (ay + by) / 2 - ny * k)], np.float32)
    fill_poly(dst, poly(1.8), c2, 0.6 * al, blur=cam.z * 1.0, additive=True)
    fill_poly(dst, poly(1.0), c1, 0.9 * al, blur=1.0, additive=True)
    fill_poly(dst, poly(0.45), c0, al, additive=True)


@fx('motes')
def motes(dst, cam, age, dur, seed, p):
    """ambient drifting particles in screen space. p: n, kind ('leaf'|'ember'|'dust'), wind (px/frame), color list"""
    r = rng(seed)
    n = p.get('n', 26); kind = p.get('kind', 'leaf')
    al = p.get('alpha', 1.0)
    if 'fadein' in p: al *= min(1.0, (age + 1) / p['fadein'])
    if 'fadeout' in p and age >= dur - p['fadeout']: al *= max(0.0, (dur - age) / p['fadeout'])
    wx, wy = p.get('wind', (9.0, 1.0))
    cols = p.get('cols') or {'leaf': [hexc('#a8d848'), hexc('#6fb030'), hexc('#e8d858')], 'ember': [hexc('#ffb040'), hexc('#ff6020'), hexc('#ffe090')], 'dust': [hexc('#fff0c8'), hexc('#e8d8a8')]}[kind]
    for i in range(n):
        ph = r.random() * 1000; sp = 0.5 + r.random(); sz = (3 + 5 * r.random()) * p.get('size', 1.0)
        x = (r.random() * (W + 200) + (age + ph) * wx * sp) % (W + 200) - 100
        y = (r.random() * (H + 200) + (age + ph) * wy * sp + 40 * math.sin((age + ph) * 0.08 * sp)) % (H + 200) - 100
        c = cols[i % len(cols)]
        if kind == 'ember':
            fl = 0.6 + 0.4 * math.sin((age + ph) * 0.5)
            glow(dst, x, y, sz * 2.2, color=c, gain=0.9 * al * fl)
            glow(dst, x, y, sz * 0.8, color=(255, 255, 255), gain=0.8 * al * fl, p=1.2)
        else:
            a = (age + ph) * 0.3 * sp
            hx, hy = math.cos(a) * sz, math.sin(a) * sz * 0.6
            pts = np.array([(x - hx, y - hy), (x + hy * 0.5, y - hx * 0.5), (x + hx, y + hy), (x - hy * 0.5, y + hx * 0.5)], np.float32)
            fill_poly(dst, pts, c, 0.9 * al)
