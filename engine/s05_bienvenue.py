"""Effets propres à la scène 5 « Bienvenue » (scenes/s05_bienvenue.py), enregistrés dans fx.FX à l'import.

  s05_rayon  ('over')  rayon GLITCHÉ entre deux points monde (x, y, d) d'une vue intérieure : halo rouge, corps rouge,
                       cœur blanc, tracé brisé qui saute à chaque image, fantôme cyan décalé, lueur au point d'arrivée.
                       p : a=(x, y, d), b=(x, y, d), vue, w (px de large), grow (images pour atteindre b), fade, glow
  s05_fiche  ('top')   FICHE ROUGE qui claque sur le visage d'un perso (la fiche du scanner + des lignes en plus).
                       p : who, threat, lignes=[(texte, '#hex', clignote)], x, y (coin haut gauche, écran), scale, slam
  s05_vitres ('over')  éclats de vitre soufflés vers la caméra depuis des rectangles écran (fenêtres).
                       p : rects=[(x0, y0, x1, y1)], n, speed, g
  s05_nb     ('top')   image réduite à 2 tons (noir / blanc cassé) : l'image d'après le blanc (recette MunkyBoi §2).
  s05_lueur  ('under') lueur douce posée dans le monde (propulseurs sous la fumée, braises du tableau).
                       p : x, y, d, vue, r (monde), color (BGR), gain, pulse
  s05_zone   ('screen') ROUGE DU SCANNER LIMITÉ AU CADRE : la cible (boîte monde) passe en rouge monochrome du scanner
                       dans un cadre à bords doux ; le reste de l'image garde ses couleurs (un peu assombri).
                       p : box=(x0, x1, y0, y1) monde, marge (fraction de la hauteur de la boîte), feather (px), dim

Ne modifie aucun fichier existant du moteur : les fonctions sont seulement ajoutées au registre fx.FX.
"""
import math
import numpy as np
import cv2
from . import fx as _fx
from . import ui
from . import decor_interieurs as di
from .gfx import W, H, glow, hexc


def _proj(cam, vue, x, y, d):
    P, R = di._proj_fx(cam, vue)
    X, Y, s = di._pt(P, R, x, y, d)
    return X, Y, s


def fx_rayon(dst, cam, age, dur, seed, p):
    vue = p.get('vue', 'general')
    ax, ay, sa = _proj(cam, vue, *p['a'])
    bx, by, sb = _proj(cam, vue, *p['b'])
    g = max(1, int(p.get('grow', 2)))
    u = min(1.0, (age + 1) / g)
    ex, ey = ax + (bx - ax) * u, ay + (by - ay) * u
    fade = max(1, int(p.get('fade', 4)))
    k = 1.0 if age < dur - fade else max(0.0, (dur - age) / fade)
    if k <= 0.01: return
    w = float(p.get('w', 40)) * (0.55 + 0.45 * k)
    L = math.hypot(ex - ax, ey - ay) + 1e-6
    nx, ny = -(ey - ay) / L, (ex - ax) / L
    r = np.random.default_rng(int(seed) * 7919 + age * 31 + 3)
    n = 10
    pts = []
    for i in range(n + 1):
        t = i / n
        off = 0.0 if i in (0, n) else r.normal(0.0, w * 0.32)
        pts.append((ax + (ex - ax) * t + nx * off, ay + (ey - ay) * t + ny * off))
    pts = np.array(pts, np.float32)
    # halo (quart de résolution, flou), additif
    q = 4
    sm = np.zeros((H // q, W // q, 3), np.float32)
    cv2.polylines(sm, [np.round(pts / q).astype(np.int32)], False, (40.0, 30.0, 255.0), max(1, int(w * 2.2 / q)), cv2.LINE_AA)
    sm = cv2.GaussianBlur(sm, (0, 0), max(1.0, w * 0.9 / q))
    big = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR) * (0.9 * k * p.get('glow', 1.0))
    dst[:] = np.clip(dst.astype(np.float32) + big, 0, 255).astype(np.uint8)
    ip = np.round(pts).astype(np.int32)
    # fantôme cyan décalé (couches RVB séparées du glitch)
    sh = int(w * 0.35) * (1 if (age // 2) % 2 == 0 else -1)
    cv2.polylines(dst, [ip + np.array([sh, 0], np.int32)], False, (255, 230, 90), max(2, int(w * 0.30)), cv2.LINE_AA)
    cv2.polylines(dst, [ip], False, (36, 24, 240), max(3, int(w * 0.80)), cv2.LINE_AA)
    cv2.polylines(dst, [ip], False, (235, 240, 255), max(2, int(w * 0.30)), cv2.LINE_AA)
    # tranches horizontales qui sautent le long du rayon
    for j in range(4):
        t = r.random()
        cx, cy = ax + (ex - ax) * t, ay + (ey - ay) * t
        hw, hh = w * (0.8 + 1.6 * r.random()), max(2.0, w * 0.12)
        dx = r.normal(0, w * 0.8)
        x0, x1 = int(cx - hw + dx), int(cx + hw + dx)
        y0, y1 = int(cy - hh), int(cy + hh)
        cv2.rectangle(dst, (x0, y0), (x1, y1), (60, 40, 255) if j % 2 else (230, 235, 255), -1)
    glow(dst, ex, ey, w * 3.4, w * 1.6, color=(70, 60, 255), gain=0.95 * k)
    glow(dst, ax, ay, w * 1.8, w * 1.8, color=(90, 80, 255), gain=0.7 * k)


def fx_fiche(dst, cam, age, dur, seed, p):
    """fiche du scanner (ui._card : avatar, NOM, pastille de rôle, menace) liseré rouge épais + lignes en plus dessous"""
    s0 = float(p.get('scale', 1.0))
    sl = int(p.get('slam', 3))
    s = s0 * (1.0 + 0.32 * max(0.0, 1.0 - age / max(1, sl)) ** 2) if sl else s0
    al = 1.0
    fade = int(p.get('fade', 0))
    if fade and age > dur - fade: al = max(0.0, (dur - age) / fade)
    c0 = dict(who=p['who'], threat=p.get('threat', ''), scale=s0)
    w0, h0 = ui.card_size(c0)
    lignes = p.get('lignes', ())
    tsz0 = int(56 * s0)
    hl0 = (tsz0 * 1.25) * len(lignes) + (24 * s0 if lignes else 0)
    # place finale (bloc complet carte + lignes), centre conservé pendant le « slam »
    x0, y0 = float(p.get('x', W * 0.55)), float(p.get('y', H * 0.16))
    x0 = min(max(x0, W * ui.SAFE[0]), W * ui.SAFE[2] - w0)
    y0 = min(max(y0, H * 0.12), H * 0.86 - h0 - hl0)
    cx, cy = x0 + w0 / 2, y0 + (h0 + hl0) / 2
    k = s / s0
    w, h = w0 * k, h0 * k
    hl = hl0 * k
    xs, ys = cx - w / 2, cy - (h + hl) / 2
    jit = 0
    if age < 2: jit = int(10 * (1 - age))
    xs += jit
    c = dict(who=p['who'], threat=p.get('threat', ''), t=200, x=xs, y=ys, scale=s, edge=p.get('edge', '#ff1a10'),
             edge_w=int(p.get('edge_w', 7)), fond=tuple(p.get('fond', (4, 0, 60))), glitch=1.0 if age < 2 else 0)
    if lignes:                                     # plaque des lignes (même largeur que la fiche, collée dessous)
        tsz = int(tsz0 * k)
        px0, py0, px1, py1 = xs, ys + h - 14 * k, xs + w, ys + h + hl
        ui.fill_poly(dst, ui.rrect(px0, py0, px1, py1, 14 * k), tuple(p.get('fond', (4, 0, 60))), 0.90 * al)
        ui.line_mask_draw(dst, [np.vstack([ui.rrect(px0, py0, px1, py1, 14 * k), ui.rrect(px0, py0, px1, py1, 14 * k)[:1]])],
                          hexc(p.get('edge', '#ff1a10')), width=int(p.get('edge_w', 7)), alpha=al, additive=False)
        y = py0 + 22 * k
        for (txt, col, blink) in lignes:
            on = True
            if blink: on = (age // 4) % 2 == 0
            if on:
                sz = ui.fit_size(txt, 'vt', tsz, w - 50 * k - 3 * len(txt), 0, 20)
                ui.put_text(dst, txt, px0 + 26 * k, y, 'vt', sz, col, alpha=al, spacing=3)
            y += tsz0 * 1.25 * k
    ui._card(dst, int(seed) + age, c, al)


_VITRES = {}


def fx_vitres(dst, cam, age, dur, seed, p):
    key = (int(seed), tuple(map(tuple, p['rects'])), int(p.get('n', 40)))
    sh = _VITRES.get(key)
    if sh is None:
        r = np.random.default_rng(int(seed) * 104729 + 11)
        sh = []
        rects = p['rects']
        for i in range(int(p.get('n', 40))):
            x0, y0, x1, y1 = rects[i % len(rects)]
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            ang = r.uniform(0, 2 * math.pi)
            sp = float(p.get('speed', 26.0)) * r.uniform(0.5, 1.4)
            cxr, cyr = (x0 + x1) / 2, (y0 + y1) / 2
            vx = (x - cxr) * 0.08 + r.normal(0, 1) * sp * 0.5 + float(p.get('vx', 0.0))
            vy = (y - cyr) * 0.08 - sp * r.uniform(0.0, 0.6)
            size = r.uniform(10, 34) * float(p.get('size', 1.0))
            pts = [(math.cos(ang + a_) * size * r.uniform(0.5, 1.2), math.sin(ang + a_) * size * r.uniform(0.5, 1.2))
                   for a_ in (0.0, 2.2 + r.normal(0, 0.3), 4.1 + r.normal(0, 0.3))]
            sh.append((x, y, vx, vy, np.array(pts, np.float32), r.uniform(-0.4, 0.4), r.uniform(1.02, 1.06), r.random()))
        _VITRES[key] = sh
    g = float(p.get('g', 1.4))
    fade = 6
    al = 1.0 if age < dur - fade else max(0.0, (dur - age) / fade)
    ov = dst.copy()
    for (x, y, vx, vy, pts, rot, grow, ph) in sh:
        t = age
        X = x + vx * t; Y = y + vy * t + 0.5 * g * t * t
        sc = grow ** t
        a = rot * t
        ca, sa = math.cos(a), math.sin(a)
        P = np.stack([pts[:, 0] * ca - pts[:, 1] * sa, pts[:, 0] * sa + pts[:, 1] * ca], 1) * sc + np.array([X, Y], np.float32)
        ip = np.round(P).astype(np.int32)
        shine = 0.5 + 0.5 * math.sin(ph * 6.28 + t * 0.9)
        col = (int(235 + 20 * shine), int(215 + 30 * shine), int(190 + 40 * shine))
        cv2.fillPoly(ov, [ip], col, cv2.LINE_AA)
        cv2.polylines(ov, [ip], True, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.addWeighted(ov, 0.62 * al, dst, 1 - 0.62 * al, 0, dst=dst)


def fx_nb(dst, cam, age, dur, seed, p):
    g = cv2.cvtColor(dst, cv2.COLOR_BGR2GRAY)
    thr = float(p.get('thr', np.median(g) + 6))
    m = g > thr
    dst[:] = np.array(p.get('dark', (24, 10, 18)), np.uint8)
    dst[m] = np.array(p.get('light', (238, 244, 248)), np.uint8)


def fx_lueur(dst, cam, age, dur, seed, p):
    X, Y, s = _proj(cam, p.get('vue', 'general'), p['x'], p['y'], p.get('d', 0.0))
    fin = int(p.get('fadein', 0)); fo = int(p.get('fadeout', 0))
    k = 1.0
    if fin and age < fin: k = (age + 1) / fin
    if fo and age > dur - fo: k = min(k, max(0.0, (dur - age) / fo))
    pu = p.get('pulse', 0.0)
    if pu: k *= 1.0 - pu * 0.5 * (1 + math.sin(age * 0.7 + seed))
    r = float(p.get('r', 30.0)) * s
    glow(dst, X, Y, r * p.get('sx', 1.0), r * p.get('sy', 1.0), color=tuple(p.get('color', (60, 140, 255))), gain=float(p.get('gain', 0.8)) * k)


def fx_zone(dst, cam, age, dur, seed, p):
    x0, x1, y0, y1 = p['box']
    ax, ay = cam.w2s(x0, y0); bx, by = cam.w2s(x1, y1)
    X0, X1 = min(ax, bx), max(ax, bx); Y0, Y1 = min(ay, by), max(ay, by)
    m_ = (Y1 - Y0) * float(p.get('marge', 0.25))
    X0, X1, Y0, Y1 = X0 - m_, X1 + m_, Y0 - m_, Y1 + m_ * 0.6
    fin = int(p.get('fadein', 2)); k = min(1.0, (age + 1) / max(1, fin))
    q = 8                                                           # masque calculé à 1/8 puis agrandi (bords doux)
    m = np.zeros((H // q, W // q), np.float32)
    fe = max(1, int(p.get('feather', 40) / q)) | 1
    ins = fe * 0.7                                                  # le flou reste à l'intérieur du liseré
    cv2.rectangle(m, (int(X0 / q + ins), int(Y0 / q + ins)), (int(X1 / q - ins), int(Y1 / q - ins)), 1.0, -1)
    m = cv2.GaussianBlur(m, (fe * 2 + 1, fe * 2 + 1), 0)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * k
    g = ui._scan_gray(dst)
    red = cv2.LUT(cv2.merge([g, g, g]), ui._scan_lut(p.get('contrast', 1.0))).astype(np.float32)
    red[0::6] *= 0.90; red[1::6] *= 0.94
    dim = float(p.get('dim', 0.85))
    out = dst.astype(np.float32) * (dim + (1 - dim) * m) * (1 - m) + red * m
    dst[:] = np.clip(out, 0, 255).astype(np.uint8)
    col = (40, 40, 220)                                             # liseré du cadre (BGR)
    cv2.rectangle(dst, (int(X0), int(Y0)), (int(X1), int(Y1)), col, 2, cv2.LINE_AA)


_fx.FX['s05_rayon'] = fx_rayon
_fx.FX['s05_fiche'] = fx_fiche
_fx.FX['s05_vitres'] = fx_vitres
_fx.FX['s05_nb'] = fx_nb
_fx.FX['s05_lueur'] = fx_lueur
_fx.FX['s05_zone'] = fx_zone
