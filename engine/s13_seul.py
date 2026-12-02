"""Effets propres à la SCÈNE 13 « Seul » (scenes/s13_seul.py) — ajoutés au moteur SANS modifier ses fichiers : ils
s'enregistrent dans fx.FX à l'import (le rendu par morceaux part d'un fork : les processus les héritent).

  fx 's13_cage'    CAGE DE BANNISSEMENT de Metallix : barreaux de néon rouge (cœur blanc, halo), rails haut et bas, lumière
                   au sol ; elle TOMBE du ciel en `slam` images et claque ; part='back' (barreaux de derrière, couche 'under')
                   ou 'front' (barreaux de devant + compte à rebours « BANNISSEMENT DANS n » au-dessus, couche 'over').
                   mode='glitch' : la cage n'arrive pas à se refermer sur une cible illisible (Erzo, Hanane) : elle saute,
                   se décale, change de couleur, se défait en pixels ; « CIBLE INTROUVABLE » qui glitche au-dessus.
  fx 's13_eclats'  ÉCLATS DE LA LAME VIOLETTE qui se brise : triangles violets à cœur blanc, projetés DANS LE SENS DU COUP,
                   qui tournent, retombent (gravité) et s'éteignent.
Couleurs : BGR (comme le reste du moteur). Positions : monde (x, y = pieds), profondeur `d` gérée par le rendu."""
import math
import numpy as np
from . import fx as _fx, ui as _ui
from .gfx import W, H, rng, hexc, glow, fill_poly, ease

RED = hexc('#ff2a1a'); RED_HI = hexc('#ff8a70'); WHITE = (250.0, 250.0, 255.0); CYAN = hexc('#40e8ff')


def _count(p, age):
    """valeur du compte à rebours affichée à cet âge (pause : il clignote sur sa dernière valeur)"""
    n0 = int(p.get('count0', 10)); tick = max(1, int(p.get('tick', 30)))
    off = int(p.get('cnt_off', 0))                        # cages qui claquent plus tard : même compte que la première
    t = age - int(p.get('slam', 3)) + off
    if age < int(p.get('slam', 3)): return n0, False
    pause = p.get('pause')
    if pause is not None and age >= pause:
        t = pause - int(p.get('slam', 3)) + off
        return max(int(p.get('min', 1)), n0 - max(0, t) // tick), True
    return max(int(p.get('min', 1)), n0 - t // tick), False


def _bar(dst, cam, x, y0, y1, w, col, alpha, jx=0.0):
    a = cam.w2s(x - w + jx, y0); b = cam.w2s(x + w + jx, y0); c = cam.w2s(x + w + jx, y1); d = cam.w2s(x - w + jx, y1)
    pts = np.array([a, b, c, d], np.float32)
    fill_poly(dst, pts, col, alpha * 0.55, blur=max(1.0, cam.z * 0.9), additive=True)          # halo
    fill_poly(dst, pts, col, alpha)
    a = cam.w2s(x - w * 0.35 + jx, y0); b = cam.w2s(x + w * 0.35 + jx, y0); c = cam.w2s(x + w * 0.35 + jx, y1); d = cam.w2s(x - w * 0.35 + jx, y1)
    fill_poly(dst, np.array([a, b, c, d], np.float32), WHITE, alpha * 0.85)                    # cœur blanc


def _rail(dst, cam, x0, x1, y, h, col, alpha, jx=0.0):
    a = cam.w2s(x0 + jx, y - h); b = cam.w2s(x1 + jx, y - h); c = cam.w2s(x1 + jx, y + h); d = cam.w2s(x0 + jx, y + h)
    pts = np.array([a, b, c, d], np.float32)
    fill_poly(dst, pts, col, alpha * 0.5, blur=max(1.0, cam.z * 1.2), additive=True)
    fill_poly(dst, pts, hexc('#3a0a10'), alpha)
    a = cam.w2s(x0 + jx, y - h * 0.3); b = cam.w2s(x1 + jx, y - h * 0.3); c = cam.w2s(x1 + jx, y + h * 0.3); d = cam.w2s(x0 + jx, y + h * 0.3)
    fill_poly(dst, np.array([a, b, c, d], np.float32), col, alpha)


@_fx.fx('s13_cage')
def fx_cage(dst, cam, age, dur, seed, p):
    x, y = p['x'], p['y']; w, h = p.get('w', 30.0), p.get('h', 40.0)
    part = p.get('part', 'front'); mode = p.get('mode', 'cage')
    age = age + int(p.get('age0', 0))                     # cage recréée après une coupe : le compte continue
    slam = int(p.get('slam', 3))
    r = rng(seed * 31 + age * 7 + 3)
    fade = min(1.0, max(0.0, (dur + int(p.get('age0', 0)) - age) / max(1, p.get('fadeout', 4))))
    al = p.get('alpha', 1.0) * fade
    jx = 0.0; col = RED
    if age < slam:                                         # elle tombe du ciel
        u = ease((age + 1) / float(slam + 1), 'in')
        y = y + h * 2.2 * (1 - u)
    elif mode == 'glitch':
        g0 = age - slam
        brk = p.get('break', 18)
        if g0 >= brk + 10: return
        if (g0 // 2) % 2 == 0: jx = (r.random() - 0.5) * w * 0.8
        col = CYAN if (g0 % 5) in (1, 3) else RED
        al *= 0.85 if g0 < brk else max(0.0, 1 - (g0 - brk) / 10.0)
        if r.random() < 0.18: return                        # image sautée
    else:
        pulse = 0.85 + 0.15 * math.sin(age * 0.9)
        al *= pulse
    nb = int(p.get('bars', 6))
    xs = [x - w / 2 + w * i / (nb - 1) for i in range(nb)]
    bw = max(0.55, w * 0.028)
    if part == 'back':
        glow(dst, *cam.w2s(x, y + 1), w * cam.z * 0.9, w * cam.z * 0.18, color=col, gain=0.55 * al)   # lumière au sol
        for i, bx in enumerate(xs):
            if i % 2 == 1:
                yy = 0.0 if mode != 'glitch' else (r.random() - 0.5) * h * 0.2
                _bar(dst, cam, bx - w * 0.06, y + yy, y + h, bw * 0.8, col, al * 0.6, jx)
        return
    # devant : barreaux pairs, rails, compte à rebours
    for i, bx in enumerate(xs):
        if i % 2 == 0 or i == nb - 1:
            yy = 0.0 if mode != 'glitch' else (r.random() - 0.5) * h * 0.25
            _bar(dst, cam, bx, y + yy, y + h, bw, col, al, jx)
    _rail(dst, cam, x - w / 2 - bw * 2, x + w / 2 + bw * 2, y + h, max(0.9, h * 0.035), col, al, jx)
    _rail(dst, cam, x - w / 2 - bw * 2, x + w / 2 + bw * 2, y + 0.6, max(0.7, h * 0.025), col, al, jx)
    if age == slam and mode != 'glitch':                     # claquement : éclair blanc sur la cage
        glow(dst, *cam.w2s(x, y + h * 0.5), w * cam.z * 1.1, h * cam.z * 0.8, color=WHITE, gain=0.7)
    # texte au-dessus (taille écran bornée, jamais rogné)
    if age < slam or not p.get('label', True): return
    sx, sy = cam.w2s(x, y + h + p.get('lab_dy', 4.0))
    xl, _ = cam.w2s(x - w / 2, y); xr, _ = cam.w2s(x + w / 2, y)
    if max(xl, xr) < 0 or min(xl, xr) > W: return             # cage hors champ : pas d'étiquette ramenée dans l'image
    size = int(max(30, min(78, p.get('lab_k', 0.42) * h * cam.z / 2.4)))
    if p.get('lab_size'): size = int(p['lab_size'])
    if mode == 'glitch':
        txt = p.get('text', 'CIBLE INTROUVABLE')
        tw = _ui.text_w(txt, 'vt', size) + 40
        sx = min(max(sx, tw / 2 + 24), W - tw / 2 - 24); sy = max(24, min(H - 2 * size, sy - size * 1.4))
        _ui.glitch_text(dst, txt, sx, sy, fname='vt', size=size, fill='#ffffff', f=age, amt=1.0, seed=seed, ghost='#ff3020', alpha=fade)
        return
    n, paused = _count(p, age)
    if paused and (age // 6) % 2 == 1: alpha_t = 0.35
    else: alpha_t = 1.0
    txt = f"{p.get('prefix', 'BANNISSEMENT DANS')} {n}"
    tw = _ui.text_w(txt, 'anton', size) + 2 * 5
    sx = min(max(sx, tw / 2 + 24), W - tw / 2 - 24); sy = max(24 + size * 0.6, min(H - size, sy - size * 0.7))
    sc = 1.0
    t_tick = (age - slam + int(p.get('cnt_off', 0))) % max(1, int(p.get('tick', 30)))
    if not paused and t_tick < 4: sc = 1.0 + 0.25 * (1 - t_tick / 4.0)        # le chiffre « tape » à chaque seconde
    _ui.put_text(dst, txt, sx, sy, 'anton', size, '#ff4a3a', 5, '#1a0406', anchor='cm', alpha=alpha_t * fade, scale=sc)


@_fx.fx('s13_eclats')
def fx_eclats(dst, cam, age, dur, seed, p):
    """p: x, y, n, ang (deg, y vers le haut), spread, speed (monde/image), g, size (monde)"""
    r = rng(seed * 17 + 5)
    n = int(p.get('n', 16)); ang0 = math.radians(p.get('ang', 0.0)); spread = math.radians(p.get('spread', 50.0))
    sp = p.get('speed', 3.0); g = p.get('g', 0.18); s0 = p.get('size', 3.0)
    t = float(age)
    fade = 1.0 - max(0.0, (age - dur * 0.55) / (dur * 0.45))
    c_out = hexc('#8a3cf0'); c_mid = hexc('#d08cff'); c_in = (255.0, 245.0, 255.0)
    for i in range(n):
        a = ang0 + (r.random() - 0.5) * 2 * spread
        v = sp * (0.45 + 0.9 * r.random())
        sz = s0 * (0.4 + 0.9 * r.random())
        rot0 = r.random() * 6.28; vr = (r.random() - 0.5) * 0.9
        k = r.random() * 0.4 + 0.6
        drag = 1.0 - math.exp(-0.12 * t)
        px = p['x'] + math.cos(a) * v * drag / 0.12 * k
        py = p['y'] + math.sin(a) * v * drag / 0.12 * k - 0.5 * g * t * t
        if py < p.get('floor', -1e9): py = p.get('floor', -1e9)
        rot = rot0 + vr * t
        tri = []
        for j, (rr, aa) in enumerate(((1.0, 0.0), (0.55, 2.3), (0.75, 4.0))):
            tri.append(cam.w2s(px + math.cos(rot + aa) * sz * rr, py + math.sin(rot + aa) * sz * rr * 0.7))
        pts = np.array(tri, np.float32)
        fill_poly(dst, pts, c_out, 0.5 * fade, blur=max(1.0, cam.z * 0.8), additive=True)
        fill_poly(dst, pts, c_mid, 0.95 * fade)
        cx_ = sum(q[0] for q in tri) / 3; cy_ = sum(q[1] for q in tri) / 3
        inner = np.array([(cx_ + (q[0] - cx_) * 0.45, cy_ + (q[1] - cy_) * 0.45) for q in tri], np.float32)
        fill_poly(dst, inner, c_in, 0.9 * fade)
        if age < 4: glow(dst, cx_, cy_, sz * cam.z * 1.8, color=c_mid, gain=0.5 * fade)


@_fx.fx('s13_label')
def fx_label(dst, cam, age, dur, seed, p):
    """petit texte d'interface de Metallix accroché au monde (x, y ; ou attach) : p text, dy (px écran au-dessus), size, fill,
    mode 'glitch'|'plain' ; jamais rogné (recalé dans l'image)"""
    sx, sy = cam.w2s(p['x'], p['y'])
    size = int(p.get('size', 40)); txt = p['text']
    fname = p.get('font', 'vt')
    tw = _ui.text_w(txt, fname, size) + 40
    sx = min(max(sx + p.get('dx', 0.0), tw / 2 + 24), W - tw / 2 - 24)
    sy = max(24, min(H - 3 * size, sy - p.get('dy', 60.0)))
    fade = min(1.0, (age + 1) / 2.0) * min(1.0, max(0.0, (dur - age) / 3.0))
    if p.get('mode', 'glitch') == 'glitch':
        _ui.glitch_text(dst, txt, sx, sy, fname=fname, size=size, fill=p.get('fill', '#ff4a3a'), f=age, amt=p.get('amt', 0.6),
                        seed=seed, ghost='#ffffff', alpha=fade)
    else:
        _ui.put_text(dst, txt, sx, sy, fname, size, p.get('fill', '#ff4a3a'), 4, '#1a0406', anchor='c', alpha=fade)
