"""Procedural pixel-art puffs (dust / smoke / fire) and debris. Crisp pixels, drawn through the sprite path."""
import math
import numpy as np
import cv2
from . import gfx
from .gfx import rng, hexc, warp_pm, tint_sprite
from .fx import fx

PALS = {
    'dust': ['#fff8e2', '#ecdfb8', '#cbb78c', '#9c8864'],
    'smoke': ['#8a8a94', '#666670', '#484852', '#2c2c36'],
    'dark': ['#4a4450', '#34303c', '#24202c', '#16141c'],
    'fire': ['#ffffff', '#fff6a0', '#ffb62a', '#ee5a1c'],
    'ember': ['#fff2a0', '#ffa828', '#e04c18', '#7a2410'],
    'white': ['#ffffff', '#eef4ff', '#cfdcf4', '#a8b8dc'],
    'grass': ['#b8e45c', '#77bd38', '#479328', '#2c6a22'],
    'blue': ['#ffffff', '#c8f4ff', '#6ac8ff', '#2a7ae8'],
}


def make_puff(seed, size, T, pal='dust', spread=1.0, rise=1.0, flat=1.0):
    r = rng(seed)
    w = int(size * 2.6 * spread) + 6; h = int(size * 1.9 * max(0.6, rise)) + 6
    ox, oy = w / 2.0, h - 2.0
    n = 6 + size // 7
    blobs = []
    for i in range(n):
        th = math.radians(18 + 144 * r.random())
        d = size * (0.2 + 0.75 * r.random())
        rad = size * (0.17 + 0.2 * r.random())
        blobs.append((math.cos(th) * d * spread, math.sin(th) * d * rise * flat, rad, int(r.integers(0, 3)), 0.7 + 0.6 * r.random()))
    noise = cv2.GaussianBlur(r.random((h, w)).astype(np.float32), (0, 0), 0.9)
    noise = (noise - noise.min()) / (noise.max() - noise.min() + 1e-6)
    cols = np.array([hexc(c)[::-1] for c in PALS[pal]], np.uint8)      # RGB
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    frames = []
    for t in range(T):
        tone = np.full((h, w), -1, np.int8)
        e = 1 - (1 - min(1.0, (t + 1) / (0.62 * T))) ** 2
        order = sorted(range(n), key=lambda i: -blobs[i][1])
        for i in order:
            bx, by, rad, born, life = blobs[i]
            if t < born: continue
            g = min(1.0, (t - born + 1) / 3.0)
            sh = 1 - 0.55 * max(0.0, (t - 0.5 * T * life) / (0.5 * T)) ** 1.0
            rr = rad * g * max(0.0, sh)
            if rr < 0.8: continue
            cx, cy = ox + bx * e, oy - by * e - rr * 0.6 - t * 0.18 * rise
            d2 = (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2
            inside = d2 <= rr * rr
            v = (yy + 0.5 - cy) / rr + (xx + 0.5 - cx) / rr * 0.35
            tn = np.where(v < 0.05, 0, np.where(v < 0.62, 1, 2)).astype(np.int8)
            edge = inside & (d2 > (rr - 1.05) ** 2) & (v > 0.3)
            tn[edge] = 3
            tone[inside] = tn[inside]
        thr = max(0.0, (t - 0.42 * T) / (0.58 * T)) ** 1.3 * 0.95
        tone[noise < thr] = -1
        tone[int(oy):, :] = -1 if False else tone[int(oy):, :]
        img = np.zeros((h, w, 4), np.uint8)
        m = tone >= 0
        img[m, :3] = cols[tone[m]]
        img[m, 3] = 255
        frames.append(img)
    return frames, (ox, oy)


BANK = {}


def bank(kind, variant=0):
    key = (kind, variant % 3)
    b = BANK.get(key)
    if b is None:
        specs = {
            'dust_s': (11, 10, 'dust', 1.2, 0.8), 'dust_m': (19, 14, 'dust', 1.1, 1.0), 'dust_l': (32, 18, 'dust', 1.1, 1.0), 'dust_xl': (56, 24, 'dust', 1.15, 1.0),
            'skid': (13, 12, 'dust', 1.9, 0.55),
            'fire_s': (10, 8, 'fire', 1.0, 1.0), 'fire_m': (20, 10, 'fire', 1.0, 1.1), 'fire_l': (36, 12, 'fire', 1.05, 1.1), 'fire_xl': (60, 14, 'fire', 1.1, 1.1),
            'smoke_m': (22, 22, 'smoke', 1.0, 1.4), 'smoke_l': (38, 28, 'smoke', 1.05, 1.4), 'smoke_xl': (62, 34, 'smoke', 1.1, 1.4),
            'dark_l': (38, 28, 'dark', 1.05, 1.4),
            'white_m': (18, 10, 'white', 1.1, 1.0), 'blue_m': (18, 10, 'blue', 1.1, 1.0), 'ember_m': (18, 12, 'ember', 1.0, 1.2),
        }
        size, T, pal, spread, rise = specs[kind]
        b = make_puff(hash(kind) % 9973 + 31 * (variant % 3), size, T, pal, spread, rise)
        BANK[key] = b
    return b


@fx('puff')
def puff(dst, cam, age, dur, seed, p):
    """p: x, y (world, ground anchor), kind, scale, flip, vx, vy (world px/frame drift), alpha, rot"""
    frames, (ax, ay) = bank(p.get('kind', 'dust_m'), seed)
    i = min(len(frames) - 1, int(age * len(frames) / max(1, dur)))
    img = frames[i]
    sc = p.get('scale', 1.0); fl = -1 if p.get('flip', False) else 1
    x = p['x'] + p.get('vx', 0.0) * age; y = p['y'] + p.get('vy', 0.0) * age
    pm = tint_sprite(img, alpha=p.get('alpha', 1.0), mul=p.get('mul'))
    L = np.array([[fl * sc, 0, -fl * sc * ax], [0, sc, -sc * ay], [0, 0, 1.0]])
    A = gfx.affine(1, 1, p.get('rot', 0.0))
    M = cam.M @ np.array([[1, 0, x], [0, -1, y], [0, 0, 1.0]]) @ A @ L
    warp_pm(dst, pm, M)


def _rock(seed, pal):
    r = rng(seed)
    s = int(r.integers(3, 8))
    img = np.zeros((s, s, 4), np.uint8)
    cols = [hexc(c)[::-1] for c in pal]
    cx = cy = (s - 1) / 2
    for y in range(s):
        for x in range(s):
            d = math.hypot(x - cx, y - cy) / (s / 2)
            if d < 0.75 + 0.3 * r.random():
                tone = 0 if (x + y) < s - 1 else (1 if (x + y) < s + 1 else 2)
                img[y, x, :3] = cols[tone]; img[y, x, 3] = 255
    return img


ROCKS = {}


@fx('debris')
def debris(dst, cam, age, dur, seed, p):
    """flying chunks. p: x,y, n, speed, ang, spread, g, pal ('rock'|'grass'|'metal'), size"""
    pal = {'rock': ['#b9a27c', '#8a7658', '#5a4a38'], 'grass': ['#86cf40', '#51a52e', '#2c6a22'], 'metal': ['#dfe6f4', '#8a94b0', '#3a4468'], 'dark': ['#5a5560', '#3a3640', '#201c26']}[p.get('pal', 'rock')]
    r = rng(seed)
    n = p.get('n', 10); sp = p.get('speed', 6.0); g = p.get('g', 0.5)
    a0 = math.radians(p.get('ang', 90)); spread = math.radians(p.get('spread', 120))
    t = age + 0.5
    for i in range(n):
        a = a0 + (r.random() - 0.5) * spread
        v = sp * (0.4 + 0.9 * r.random())
        rs = int(r.integers(0, 12)); spin = (r.random() - 0.5) * 60
        key = (p.get('pal', 'rock'), rs)
        if key not in ROCKS: ROCKS[key] = _rock(1000 + rs, pal)
        img = ROCKS[key]
        x = p['x'] + math.cos(a) * v * t; y = p['y'] + math.sin(a) * v * t - 0.5 * g * t * t
        if y < 0 and p.get('ground', True):
            continue
        fade = 1.0 if age < dur - 4 else max(0.0, (dur - age) / 4.0)
        sc = p.get('size', 1.0) * (0.8 + 0.8 * r.random())
        pm = tint_sprite(img, alpha=fade)
        s = img.shape[0]
        L = np.array([[sc, 0, -sc * s / 2], [0, sc, -sc * s / 2], [0, 0, 1.0]])
        M = cam.M @ np.array([[1, 0, x], [0, -1, y], [0, 0, 1.0]]) @ gfx.affine(1, 1, spin * t) @ L
        warp_pm(dst, pm, M)
