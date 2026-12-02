"""Effets propres à la SCÈNE 16 « Illisibles » (scenes/s16_illisibles.py), enregistrés dans fx.FX à l'import (le rendu par
morceaux part d'un fork : les processus en héritent). Ne modifie aucun fichier existant du moteur.

  s16_cailloux  cailloux et éclats de dalle qui TREMBLENT au sol, puis MONTENT en lévitation (lente, ils flottent et tournent),
                peuvent bondir plus haut (boost) puis être SOUFFLÉS vers l'extérieur (burst) et retomber. Dessin « papier » :
                polygone gris lilas, reflet clair, trait de crayon sombre, lueur orange par-dessous (glow), ombre au sol.
                p : x (centre), w (demi-largeur), n, seed, size, h (hauteur max), dv (étalement en profondeur), stagger,
                t_lift (âge du décollage), rise (images pour monter), t_boost, h2 (facteur de hauteur après le boost),
                t_burst, cx_burst, glow (0..1), ombre (bool), flat (aplatissement du sol)
  s16_fissures  fissures du sol qui s'ouvrent depuis un point, cœur incandescent ORANGE (la force d'Erzo : de la lumière, pas
                du feu). p : x, n (branches), L (longueur monde), grow (images), heat (0..1), flat, seed, fade
  s16_aura      AURA DE FORCE d'Erzo : lueur orange ovale qui pulse + traits de lumière droits qui montent + ondes au sol
                (aucune flamme : structure.md §9). p : x, y (pieds), h, w, amt, fadein, fadeout
  s16_arc       éclairs (vert / blanc) autour d'un point ou entre deux points, épaisseur plafonnée (lisible en gros plan).
                p : x, y, r | x2, y2, n, scheme ('green'|'white'|BGR…), alpha, wmax (px)
  s16_halo      lueur ronde colorée qui pulse (derrière une perso). p : x, y, r, color (BGR), gain, puls
"""
import math
import numpy as np
import cv2
from . import fx as _fx
from .gfx import W, H, hexc, rng, glow, fill_poly, line_mask_draw

PIERRES = ('#8d8198', '#a79bb2', '#6e6480', '#bdb1c6', '#7b7088', '#9a8f9e')
TRAIT = (40, 26, 36)
ORANGE = (40, 140, 255)
JAUNE = (150, 228, 255)


def _ease_out(u, p=3):
    u = min(1.0, max(0.0, u))
    return 1.0 - (1.0 - u) ** p


def _fade(age, dur, fi=0, fo=0):
    a = 1.0
    if fi: a = min(a, (age + 1) / float(fi))
    if fo: a = min(a, (dur - age) / float(fo))
    return max(0.0, min(1.0, a))


# ------------------------------------------------------------------------------------------- cailloux en lévitation
def _stones(p):
    r = rng(int(p.get('seed', 7)))
    n = int(p.get('n', 24)); w = float(p.get('w', 60.0))
    out = []
    for i in range(n):
        u = r.random() * 2 - 1
        k = 6 + int(r.random() * 3)
        a0 = r.random() * 0.8
        shape = []
        for j in range(k):
            a = a0 + 2 * math.pi * j / k + (r.random() - 0.5) * 0.5
            rad = 0.62 + 0.38 * r.random()
            shape.append((math.cos(a) * rad, math.sin(a) * rad * (0.7 + 0.3 * r.random())))
        xx = float(p['x']) + u * w
        tr = float(p.get('trou', 0.0))
        if tr > 0: xx = float(p['x']) + math.copysign(tr + abs(u) * (w - tr), u)
        out.append(dict(x=xx, u=u, v=float(p.get('v0', 0.0)) + (r.random() - 0.35) * float(p.get('dv', 14.0)),
                        s=float(p.get('size', 2.2)) * (0.45 + r.random() * 0.95),
                        h=float(p.get('h', 30.0)) * (0.22 + 0.78 * r.random()), lag=r.random() * float(p.get('stagger', 20)),
                        ph=r.random() * 6.283, spin=(r.random() - 0.5) * 0.10, col=hexc(PIERRES[i % len(PIERRES)]),
                        shape=shape, bv=0.6 + r.random() * 1.4, bu=0.5 + r.random() * 1.2, seed=int(r.random() * 1e6)))
    return out


def _stone_pos(st, age, p):
    """(x, y, rot, alpha) monde d'un caillou à l'âge `age` (fonction pure)"""
    t_lift = float(p.get('t_lift', 0)) + st['lag']
    rise = float(p.get('rise', 40))
    hb = st['h']
    tb = p.get('t_boost')
    if tb is not None and age > tb:
        hb = st['h'] * (1.0 + (float(p.get('h2', 1.8)) - 1.0) * _ease_out((age - tb) / 9.0, 2))

    def lev(t):
        if t < t_lift:                                     # tremble au sol
            rr = rng(st['seed'] + int(t) * 13)
            amp = min(1.0, (t + 1) / 12.0) * 0.35
            return st['x'] + (rr.random() - 0.5) * 2 * amp, abs(rr.random() - 0.5) * amp * 1.6, st['ph']
        u = (t - t_lift) / rise
        y = hb * _ease_out(u, 2) + math.sin(t * 0.09 + st['ph']) * 0.9 * min(1.0, u)
        x = st['x'] + math.sin(t * 0.05 + st['ph'] * 2) * 0.6 * min(1.0, u)
        return x, y, st['ph'] + st['spin'] * (t - t_lift)

    tbu = p.get('t_burst')
    if tbu is None or age < tbu:
        x, y, rot = lev(age)
        return x, y, rot, 1.0
    x0, y0, rot0 = lev(tbu)
    dt = age - tbu
    cxb = float(p.get('cx_burst', p['x']))
    sgn = 1.0 if x0 >= cxb else -1.0
    vx = sgn * st['bu'] * float(p.get('burst_v', 2.2))
    vy = st['bv'] * float(p.get('burst_vy', 1.2))
    g = float(p.get('burst_g', 0.09))
    # décélération (frottement de l'air) : la trajectoire file puis ralentit
    k = 0.06
    xs = x0 + vx * (1 - math.exp(-k * dt)) / k
    y = y0 + vy * dt - 0.5 * g * dt * dt
    if y < 0: y = 0.0
    al = max(0.0, 1.0 - max(0, dt - 18) / 14.0)
    return xs, y, rot0 + st['spin'] * 6 * dt, al


def fx_cailloux(dst, cam, age, dur, seed, p):
    sts = _stones(p)
    flat = float(p.get('flat', 0.28))
    fade = _fade(age, dur, p.get('fadein', 0), p.get('fadeout', 0))
    if fade <= 0: return
    gl = float(p.get('glow', 0.0))
    if p.get('glow_t') is not None: gl *= min(1.0, max(0.0, (age - float(p['glow_t'])) / 6.0))
    wk = max(1.2, min(cam.z * 0.30, 5.0))
    ombre = p.get('ombre', True)
    order = sorted(range(len(sts)), key=lambda i: -sts[i]['v'])          # les plus loin d'abord
    for i in order:
        st = sts[i]
        x, y, rot, al = _stone_pos(st, age, p)
        al *= fade
        if al <= 0.02: continue
        kk = 1.0 - st['v'] * 0.012
        gx, gy = cam.w2s(x, 0.0)
        gy -= st['v'] * flat * cam.z
        sx, sy = cam.w2s(x, y)
        sy -= st['v'] * flat * cam.z
        rp = st['s'] * cam.z * kk
        if rp < 0.8 or sx < -rp * 3 or sx > W + rp * 3 or sy < -rp * 3 or sy > H + rp * 3: continue
        if ombre and y > 0.3:
            sh = max(0.0, 1.0 - y / 70.0)
            ov = dst.copy()
            cv2.ellipse(ov, (int(gx), int(gy)), (max(1, int(rp * 1.3 * sh + 1)), max(1, int(rp * 0.35 * sh + 1))), 0, 0, 360,
                        (30, 20, 34), -1, cv2.LINE_AA)
            cv2.addWeighted(ov, 0.35 * sh * al, dst, 1 - 0.35 * sh * al, 0, dst)
        c, s_ = math.cos(rot), math.sin(rot)
        pts = [(sx + (a * c - b * s_) * rp, sy + (a * s_ + b * c) * rp) for a, b in st['shape']]
        col = st['col']
        if gl > 0:                                      # lueur orange de l'aura, par-dessous
            glow(dst, sx, sy + rp * 0.4, rp * 2.2, color=ORANGE, gain=0.22 * gl * al)
        fill_poly(dst, np.array(pts, np.float32), col, alpha=al)
        hi = [(sx - rp * 0.18 + (a * c - b * s_) * rp * 0.55, sy - rp * 0.22 + (a * s_ + b * c) * rp * 0.55) for a, b in st['shape']]
        fill_poly(dst, np.array(hi, np.float32), tuple(min(255, int(v * 1.22 + 18)) for v in col), alpha=0.55 * al)
        ring = np.array(pts + [pts[0]], np.float32)
        line_mask_draw(dst, [ring], TRAIT, width=wk, alpha=0.9 * al, additive=False)
        if gl > 0:
            low = [q for q in pts if q[1] >= sy - rp * 0.1]
            if len(low) >= 2:
                line_mask_draw(dst, [np.array(low, np.float32)], ORANGE, width=wk * 0.9, alpha=0.75 * gl * al, blur=wk * 0.5)


# ------------------------------------------------------------------------------------------- fissures incandescentes
def fx_fissures(dst, cam, age, dur, seed, p):
    r = rng(int(p.get('seed', 3)))
    x0 = float(p['x']); L = float(p.get('L', 60.0)); nb = int(p.get('n', 7)); flat = float(p.get('flat', 0.24))
    g = _ease_out((age + 1) / max(1.0, float(p.get('grow', 8))), 3)
    fade = _fade(age, dur, 0, p.get('fadeout', 0))
    heat = float(p.get('heat', 1.0)) * fade
    segs = []

    def scr(dx, dv):
        sx, sy = cam.w2s(x0 + dx, 0.0)
        return (sx, sy - dv * flat * cam.z)
    for b in range(nb):
        ang = b / nb * 2 * math.pi + r.random() * 0.6
        px = pv = 0.0
        LL = L * (0.45 + 0.7 * r.random()) * g
        n = 5
        pts = [scr(0, 0)]
        for i in range(n):
            ang += (r.random() - 0.5) * 0.9
            px += math.cos(ang) * LL / n; pv += math.sin(ang) * LL / n
            pts.append(scr(px, pv))
            if i in (1, 3) and r.random() < 0.6:
                a2 = ang + (0.9 if r.random() < 0.5 else -0.9)
                q = (px + math.cos(a2) * LL * 0.22, pv + math.sin(a2) * LL * 0.22)
                segs.append(np.array([scr(px, pv), scr(*q)], np.float32))
        segs.append(np.array(pts, np.float32))
    wk = max(2.0, min(cam.z * 0.5, 9.0))
    line_mask_draw(dst, segs, (22, 12, 26), width=wk * 1.7, alpha=0.9 * fade, additive=False)
    if heat > 0.01:
        hot = (0.8 + 0.2 * math.sin(age * 0.6 + seed)) * heat
        line_mask_draw(dst, segs, ORANGE, width=wk * 1.1, alpha=0.9 * hot, blur=wk * 0.9)
        line_mask_draw(dst, segs, JAUNE, width=max(1.0, wk * 0.35), alpha=0.85 * hot)


# ------------------------------------------------------------------------------------------- aura de force (Erzo)
def fx_aura(dst, cam, age, dur, seed, p):
    amt = float(p.get('amt', 1.0)) * _fade(age, dur, p.get('fadein', 0), p.get('fadeout', 0))
    if amt <= 0.01: return
    x, y = float(p['x']), float(p.get('y', 0.0))
    h = float(p.get('h', 40.0)); w = float(p.get('w', 16.0))
    sx, sy = cam.w2s(x, y + h * 0.45)
    z = cam.z
    puls = 0.85 + 0.15 * math.sin(age * 0.9 + seed)
    glow(dst, sx, sy, w * z * 1.35, h * 0.66 * z, color=ORANGE, gain=0.55 * amt * puls)
    glow(dst, sx, sy + h * 0.1 * z, w * z * 0.75, h * 0.48 * z, color=JAUNE, gain=0.22 * amt)
    # traits de lumière droits qui montent (pas de flammes)
    r = rng(int(p.get('seed', seed)))
    buckets = ([], [], [])
    nn = int(10 + 16 * amt)
    for i in range(nn):
        u = r.random() * 2 - 1
        ph = r.random()
        spd = 0.03 + 0.035 * r.random()
        t = (ph + age * spd) % 1.0
        xx = x + u * w * (1.0 - 0.35 * t)
        y0 = y - 0.05 * h + t * h * 1.3
        ln = h * (0.10 + 0.16 * r.random())
        a = math.sin(math.pi * t)
        p0 = cam.w2s(xx, y0); p1 = cam.w2s(xx, y0 + ln)
        buckets[min(2, int(a * 3))].append(np.array([p0, p1], np.float32))
    wk = max(1.5, min(z * 0.35, 6.0))
    for k, segs in enumerate(buckets):
        if segs:
            line_mask_draw(dst, segs, ORANGE, width=wk * 1.6, alpha=(0.25 + 0.3 * k) * amt, blur=wk * 0.8)
            line_mask_draw(dst, segs, JAUNE, width=wk * 0.6, alpha=(0.2 + 0.3 * k) * amt)
    # ondes au sol
    fx_, fy_ = cam.w2s(x, y)
    ov = np.zeros((H, W), np.uint8)
    for k in range(2):
        rr = ((age + k * 7) % 14) / 14.0
        R = w * z * (0.7 + 2.4 * rr)
        cv2.ellipse(ov, (int(fx_), int(fy_)), (int(R), max(1, int(R * 0.2))), 0, 0, 360, int(255 * (1 - rr)), max(2, int(wk)),
                    cv2.LINE_AA)
    if ov.any():
        ov = cv2.GaussianBlur(ov, (0, 0), 1.2)
        m = ov.astype(np.float32)[..., None] / 255.0 * 0.7 * amt
        dst[:] = np.clip(dst.astype(np.float32) + m * np.array(ORANGE, np.float32), 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------- éclairs (épaisseur plafonnée)
def fx_arc(dst, cam, age, dur, seed, p):
    c0, c1, c2 = _fx.sch(p.get('scheme', 'green'))
    r = rng(seed + age * 31)
    n = int(p.get('n', 3))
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
    a = float(p.get('alpha', 1.0))
    wm = float(p.get('wmax', 12.0))
    w0 = min(max(2.0, cam.z * 1.1), wm)
    line_mask_draw(dst, polys, c2, width=w0, alpha=0.9 * a, blur=max(1.5, w0 * 0.45))
    line_mask_draw(dst, polys, c1, width=max(1.5, w0 * 0.45), alpha=a, blur=0.6)
    line_mask_draw(dst, polys, (255, 255, 255), width=max(1.0, w0 * 0.2), alpha=a)


def fx_halo(dst, cam, age, dur, seed, p):
    fade = _fade(age, dur, p.get('fadein', 0), p.get('fadeout', 0))
    sx, sy = cam.w2s(p['x'], p['y'])
    puls = 1.0 + float(p.get('puls', 0.15)) * math.sin(age * 0.8 + seed)
    rr = float(p.get('r', 20.0)) * cam.z
    glow(dst, sx, sy, rr, float(p.get('ry', p.get('r', 20.0))) * cam.z, color=tuple(p.get('color', (90, 255, 120))),
         gain=float(p.get('gain', 0.5)) * fade * puls)


_fx.FX['s16_cailloux'] = fx_cailloux
_fx.FX['s16_fissures'] = fx_fissures
_fx.FX['s16_aura'] = fx_aura
_fx.FX['s16_arc'] = fx_arc
_fx.FX['s16_halo'] = fx_halo
