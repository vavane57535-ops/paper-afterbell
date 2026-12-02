"""Effets propres à la scène 2 « Le match » (scenes/s02_le_match.py), enregistrés dans fx.FX à l'import :

  s02_rec    (couche 'top')   viseur du téléphone de Sasaki : coins blancs, « ● REC » qui clignote, compteur, batterie.
                              p : t0 (secondes déjà filmées au début de l'effet), alpha
  s02_force  (couche 'under') la force cachée d'Erzo : lueur ORANGE ronde autour du poing / du corps + ondes fines qui
                              s'écartent (aucune flamme : règle de structure.md §9, « ondes de choc, braises, cailloux »).
                              p : x, y (monde), r (rayon monde), amt (0..1), rings (nombre d'ondes)

Ne modifie aucun fichier existant du moteur : les fonctions sont seulement ajoutées au registre fx.FX.
"""
import math
import numpy as np
import cv2
from . import fx as _fx
from .gfx import W, H
from . import ui


def fx_rec(dst, cam, age, dur, seed, p):
    a = float(p.get('alpha', 1.0))
    if a <= 0: return
    ov = dst.copy()
    m = int(0.045 * H); L = int(0.07 * H); th = 6
    col = (245, 245, 245)
    for (x0, y0, sx, sy) in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        cv2.line(ov, (x0, y0), (x0 + sx * L, y0), col, th, cv2.LINE_AA)
        cv2.line(ov, (x0, y0), (x0, y0 + sy * L), col, th, cv2.LINE_AA)
    # point rouge qui clignote (1 s allumé, 0,5 s éteint) + « REC »
    t = p.get('t0', 0.0) + age / 30.0
    if (age // 15) % 3 != 2:
        cv2.circle(ov, (m + 46, m + 52), 17, (30, 30, 235), -1, cv2.LINE_AA)
    ui.put_text(ov, 'REC', m + 76, m + 26, fname='montbold', size=50, fill='#ffffff', stroke=3, stroke_fill='#000000')
    s = int(t)
    ui.put_text(ov, f'00:{s // 60:02d}:{s % 60:02d}', W - m - 330, m + 26, fname='montbold', size=46, fill='#ffffff', stroke=3,
                stroke_fill='#000000')
    # batterie
    bx, by = W - m - 120, H - m - 74
    cv2.rectangle(ov, (bx, by), (bx + 84, by + 40), col, 4)
    cv2.rectangle(ov, (bx + 84, by + 12), (bx + 92, by + 28), col, -1)
    cv2.rectangle(ov, (bx + 8, by + 8), (bx + 50, by + 32), col, -1)
    ui.put_text(ov, '1080p  30', m + 20, H - m - 70, fname='montbold', size=38, fill='#ffffff', stroke=3, stroke_fill='#000000')
    # mise au point au centre (petit carré)
    c = (W // 2, H // 2); q = 46
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        cv2.line(ov, (c[0] - sx * q, c[1] - sy * q), (c[0] - sx * q + sx * 18, c[1] - sy * q), col, 3, cv2.LINE_AA)
        cv2.line(ov, (c[0] - sx * q, c[1] - sy * q), (c[0] - sx * q, c[1] - sy * q + sy * 18), col, 3, cv2.LINE_AA)
    cv2.addWeighted(ov, a, dst, 1 - a, 0, dst=dst)


def fx_force(dst, cam, age, dur, seed, p):
    """lueur orange + ondes (images à peine plus claires au centre) ; additive, sans flammes"""
    amt = float(p.get('amt', 1.0))
    if age >= dur: return
    fade = min(1.0, (dur - age) / 2.0) * amt
    if fade <= 0: return
    sx, sy = cam.w2s(p['x'], p['y'])
    zs = cam.z if hasattr(cam, 'z') else 6.0
    r = max(8.0, p.get('r', 20.0) * zs)
    R = int(r * 2.2)
    x0, y0 = int(sx - R), int(sy - R)
    x1, y1 = int(sx + R), int(sy + R)
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx1 <= cx0 or cy1 <= cy0: return
    yy, xx = np.mgrid[cy0:cy1, cx0:cx1].astype(np.float32)
    d = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2) / r
    glow = np.exp(-d * d * 1.6) * 0.85
    puls = 0.85 + 0.15 * math.sin(age * 1.9 + seed)
    rings = np.zeros_like(d)
    for k in range(int(p.get('rings', 2))):
        rr = ((age + k * 3) % 8) / 8.0 * 1.9 + 0.35
        rings += np.exp(-((d - rr) / 0.05) ** 2) * (1.0 - (rr - 0.35) / 1.9) * 0.7
    a = np.clip((glow * puls + rings) * fade, 0, 1)[..., None]
    col = np.array([40, 140, 255], np.float32)          # orange (BGR)
    roi = dst[cy0:cy1, cx0:cx1].astype(np.float32)
    roi = roi + a * col * 0.9
    dst[cy0:cy1, cx0:cx1] = np.clip(roi, 0, 255).astype(np.uint8)


_fx.FX['s02_rec'] = fx_rec
_fx.FX['s02_force'] = fx_force
