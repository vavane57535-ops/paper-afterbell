"""Effets propres à la scène 8 « #bienvenue » (scenes/s08_salon_bienvenue.py). S'enregistrent dans fx.FX à l'import.
  fx 's08_halo'     halo orange derrière ce qui encaisse un coup lourd (ref_combat §2.3 : ~2 H, 3-6 images) ; p['d'] = profondeur
  fx 's08_platre'   plâtre et craie qui tombent du mur après le coup de poing (grains clairs + filets de poussière), en monde,
                    à la profondeur p['d'] (le mur du fond) : ils tombent, ralentissent et pâlissent
Couleurs BGR."""
import math
import numpy as np
from . import fx as _fx, gfx
from .gfx import hexc


def fx_halo(dst, cam, age, dur, seed, p):
    """p: x, y (monde, centre), r (monde) ; s'éteint sur la durée"""
    X, Y = cam.w2s(p['x'], p['y'])
    rr = p.get('r', 30.0) * cam.z
    k = (1 - age / max(1.0, dur)) ** 1.5
    gfx.glow(dst, X, Y, rr * 1.3, rr * 1.15, color=(29, 80, 221), gain=0.55 * k)       # #dd501d
    gfx.glow(dst, X, Y, rr * 0.9, rr * 0.8, color=(65, 201, 235), gain=0.65 * k)        # #ebc941
    gfx.glow(dst, X, Y, rr * 0.45, rr * 0.4, color=(148, 224, 234), gain=0.7 * k)       # #eae094


def fx_platre(dst, cam, age, dur, seed, p):
    """p: x, y (monde : point de départ), w (largeur de la zone, monde), n (grains), alpha"""
    r = gfx.rng(seed + 811)
    n = int(p.get('n', 40))
    w = float(p.get('w', 14.0))
    al = float(p.get('alpha', 1.0)) * max(0.0, 1.0 - age / max(1.0, dur)) ** 0.7
    cols = [hexc('#efe6d6'), hexc('#d9cdb8'), hexc('#f7f3ea'), hexc('#bfb2a0')]
    for i in range(n):
        t0 = r.random() * dur * 0.45
        t = age - t0
        if t < 0: continue
        x0 = p['x'] + (r.random() - 0.5) * w
        vx = (r.random() - 0.5) * 0.25
        g = 0.035 + 0.05 * r.random()
        y = p['y'] + (r.random() - 0.3) * w * 0.5 - 0.5 * g * t * t
        if y < 0: continue
        x = x0 + vx * t + 0.6 * math.sin(t * 0.2 + i)
        X, Y = cam.w2s(x, y)
        sz = max(1.5, (0.35 + 0.5 * r.random()) * cam.z * 0.45)
        c = cols[i % len(cols)]
        a = al * (0.55 + 0.45 * r.random())
        x0i, y0i = int(X - sz / 2), int(Y - sz / 2)
        x1i, y1i = int(X + sz / 2) + 1, int(Y + sz / 2) + 1
        h, wd = dst.shape[:2]
        if x1i <= 0 or y1i <= 0 or x0i >= wd or y0i >= h: continue
        x0i, y0i = max(0, x0i), max(0, y0i)
        sub = dst[y0i:y1i, x0i:x1i].astype(np.float32)
        sub += (np.array(c, np.float32) - sub) * a
        dst[y0i:y1i, x0i:x1i] = sub.astype(dst.dtype)


_fx.FX['s08_halo'] = fx_halo
_fx.FX['s08_platre'] = fx_platre
