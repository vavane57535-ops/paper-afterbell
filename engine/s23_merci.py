"""Briques de la SCÈNE 23 « Merci d'avoir regardé ! » (scenes/s23_merci.py), ajoutées SANS modifier les autres fichiers du
moteur (enregistrées dans ui.UI et fx.FX à l'import ; le rendu part d'un fork : les processus en héritent).

  ui 's23_carton'     carton de fin dans SON style (analysis/ref_serveur.md §4.5) : fond animé « vagues de particules »
                      bleu / vert, texte blanc à gros contour noir (Montserrat Medium), petit Evan en bas au centre
                      (pouce levé du catalogue, joué une fois puis image fixe)
  ui 's23_generique'  générique sur son propre fond (bleu nuit, vagues discrètes) : pages de commandes de dessin
                      ('t' texte, 's' sprite), fondu court entre les pages
  fx 's23_tete'       ('over') la tête de Metallix (haut de l'image r7_17 « yeux éteints » du catalogue) qui flotte dans la
                      corbeille, un œil (pris dans r7_18) qui se rallume ; la bulle « Erzo (02:14) : message supprimé »
                      à côté, qui grésille et devient « message restauré »
Couleurs : '#rrggbb' ; les tableaux d'images sont en BGR."""
import math
import numpy as np
import cv2
from . import ui as _ui, fx as _fx, gfx, sprites
from .gfx import W, H, hexc, glow


def _lerp(a, b, t):
    return a + (b - a) * t


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ fond à vagues de particules
_FOND = {}


def _fond(style):
    """dégradé de fond (BGR uint8), calculé une fois par processus"""
    im = _FOND.get(style)
    if im is not None: return im
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    c = lambda h: np.array(hexc(h), np.float32)
    if style == 'carton':
        a, b = c('#1a3245'), c('#132285')
        t = _ss(0.0, 0.85, u * 0.75 + (1 - v) * 0.35)[..., None]
        img = a * (1 - t) + b * t
        g = np.exp(-((u / 0.42) ** 2 + ((1 - v) / 0.55) ** 2))[..., None]          # vert en bas à gauche
        img = img * (1 - 0.85 * g) + c('#488b4d') * 0.85 * g
        g2 = np.exp(-((u / 0.16) ** 2 + ((1 - v) / 0.30) ** 2))[..., None]
        img = img * (1 - 0.6 * g2) + c('#b5f77b') * 0.6 * g2
    else:
        a, b = c('#0a1226'), c('#141f5c')
        t = _ss(0.0, 1.0, u * 0.6 + v * 0.4)[..., None]
        img = a * (1 - t) + b * t
        g = np.exp(-((u / 0.45) ** 2 + ((1 - v) / 0.45) ** 2))[..., None]
        img = img * (1 - 0.35 * g) + c('#1f4a3a') * 0.35 * g
    im = np.clip(img, 0, 255).astype(np.uint8)
    _FOND[style] = im
    return im


def _vagues(dst, t, style='carton'):
    """nappe de points en perspective qui ondule (vagues de particules) ; points additifs + petite lueur"""
    nx, nz = 112, 46
    q = np.linspace(-1.0, 1.0, nx)[None, :]
    zz = np.linspace(0.0, 1.0, nz)[:, None]
    depth = 1.0 + zz ** 1.15 * 6.5
    X = q * 1.35 * depth
    ph = t * 0.05
    Y = (0.20 * np.sin(1.9 * q * 3.0 + 0.85 * depth - ph * 2.2)
         + 0.13 * np.sin(0.9 * q * 3.0 - 1.4 * depth + ph * 1.4)
         + 0.55 * ((1 - q) * 0.5) ** 2 * (1.0 + 0.35 * np.sin(depth * 0.6 - ph)))
    f = 880.0
    hcam = 0.95
    yh = H * 0.30
    sx = W / 2 + f * X / depth
    sy = yh + f * (hcam - Y) / depth
    r = np.clip(8.0 / depth, 0.9, 6.5)
    near = 1.0 - zz
    br = np.clip(0.25 + 0.85 * near, 0, 1) * np.clip(0.45 + 0.55 * np.sin(1.9 * q * 3.0 + 0.85 * depth - ph * 2.2 + 1.2) ** 2, 0, 1)
    if style != 'carton': br = br * 0.28
    green = np.clip((-q + 0.2) * 0.9, 0, 1) * np.clip(near * 1.4, 0, 1)
    wht = np.array(hexc('#d7efe4'), np.float32)
    grn = np.array(hexc('#b5f77b'), np.float32)
    lay = np.zeros((H, W, 3), np.uint8)
    S = 4.0
    m = (sx > -10) & (sx < W + 10) & (sy > -10) & (sy < H + 10)
    rb = np.broadcast_to(r, sx.shape)[m]; bb = np.broadcast_to(br, sx.shape)[m]; gb = np.broadcast_to(green, sx.shape)[m]
    for x, y, rr, b, g in zip(sx[m], sy[m], rb, bb, gb):
        col = (wht * (1 - g) + grn * g) * b
        cv2.circle(lay, (int(x * S), int(y * S)), max(1, int(rr * S)), (float(col[0]), float(col[1]), float(col[2])), -1, cv2.LINE_AA, 2)
    sm = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 3.0)
    cv2.add(dst, lay, dst)
    cv2.addWeighted(dst, 1.0, cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR), 0.9 if style == 'carton' else 0.5, 0, dst=dst)


# ------------------------------------------------------------------ texte qui tient toujours dans l'image
def texte(dst, txt, x, y, fname='montm', size=60, fill='#ffffff', stroke=6, stroke_fill='#000000', anchor='cm', alpha=1.0, maxw=None):
    maxw = maxw or W * 0.88
    w = _ui.text_w(txt, fname, size) + 2 * stroke
    if w > maxw:
        k = maxw / w
        size = int(size * k); stroke = max(1, int(round(stroke * k)))
    _ui.put_text(dst, txt, x, y, fname, size, fill, stroke=stroke, stroke_fill=stroke_fill, anchor=anchor, alpha=alpha)


def fit_size(txt, fname, size, stroke, maxw):
    w = _ui.text_w(txt, fname, size) + 2 * stroke
    return int(size * min(1.0, maxw / w))


# ------------------------------------------------------------------ sprites dessinés à l'écran (cartons, générique)
_SPR = {}


def _spr(key, gk):
    """(BGRA uint8 non prémultiplié, ax, ay, échelle monde/px) d'une image du catalogue, dans le sens de la planche"""
    k = (key, gk)
    v = _SPR.get(k)
    if v is None:
        sh = sprites.sheet(key)
        fr = sh.frame(gk)
        rgba = fr.rgba
        bgra = np.ascontiguousarray(rgba[..., [2, 1, 0, 3]])
        v = (bgra, float(fr.ax), float(fr.h), float(sh.scale))
        _SPR[k] = v
    return v


def sprite(dst, key, gk, x, y_pieds, k_px, alpha=1.0, flip=False):
    """image gk du perso `key` posée pieds au point (x, y_pieds) de l'écran, k_px pixels d'écran par pixel de planche"""
    bgra, ax, ay, _ = _spr(key, gk)
    if flip:
        bgra = bgra[:, ::-1]; ax = bgra.shape[1] - ax
    kk = max(1, int(round(k_px)))
    big = cv2.resize(bgra, (bgra.shape[1] * kk, bgra.shape[0] * kk), interpolation=cv2.INTER_NEAREST)
    x0 = int(round(x - ax * kk)); y0 = int(round(y_pieds - ay * kk))
    a = big[..., 3:4].astype(np.float32) / 255.0 * alpha
    pm = np.concatenate([(big[..., :3].astype(np.float32) * a).astype(np.uint8), (a * 255).astype(np.uint8)], -1)
    gfx.over_pm(dst, pm, x0, y0)


# ------------------------------------------------------------------ ui : le carton « merci d'avoir regardé! »
def ui_carton(dst, f, p):
    t = p['t']
    dst[:] = _fond('carton')
    _vagues(dst, t + p.get('t_off', 0), 'carton')
    for (a, b, lines) in p['cards']:
        if a <= t < b:
            n = len(lines)
            size = min(fit_size(l, 'montm', 150, 13, W * 0.90) for l in lines)
            st = max(8, int(round(size * 0.087)))
            pitch = size * 1.08
            yc = H * (p.get('yc1', 0.47) if n == 1 and a == 0 else p.get('yc', 0.39))
            for i, l in enumerate(lines):
                texte(dst, l, W / 2, yc + (i - (n - 1) / 2) * pitch, 'montm', size, '#fdfbfe', st, '#010003', 'cm', maxw=W * 0.92)
    ev = p.get('evan')
    if ev and t >= ev['t0']:
        u = t - ev['t0']
        ids = ev['images']
        i = min(len(ids) - 1, int(u * ev['fps'] / 30.0))
        sprite(dst, 'evan', ids[i], W / 2, H * 0.975, ev['k'])


# ------------------------------------------------------------------ ui : le générique (pages de commandes de dessin)
def ui_generique(dst, f, p):
    t = p['t']
    dst[:] = _fond('generique')
    _vagues(dst, t + 400, 'generique')
    for (a, b, cmds) in p['pages']:
        if not (a <= t < b): continue
        fi = p.get('fondu', 7)
        al = min(1.0, (t - a + 1) / fi, (b - t) / fi)
        al = max(0.0, al)
        for c in cmds:
            if c[0] == 't':
                _, txt, x, y, fname, size, fill, stroke, sfill, anchor = c
                texte(dst, txt, x, y, fname, size, fill, stroke, sfill, anchor, alpha=al, maxw=W * 0.90)
            elif c[0] == 's':
                _, key, gk, x, yp, k, flip = c
                sprite(dst, key, gk, x, yp, k, alpha=al, flip=flip)
            elif c[0] == 'pill':                    # pastille claire sous un nom foncé (comme le voile des sous-titres)
                _, xc, yc, w, h, col, aa = c
                ov = dst.copy()
                cv2.fillPoly(ov, [_ui.rrect(xc - w / 2, yc - h / 2, xc + w / 2, yc + h / 2, h / 2).astype(np.int32)], hexc(col), cv2.LINE_AA)
                cv2.addWeighted(ov, aa * al, dst, 1 - aa * al, 0, dst=dst)
            elif c[0] == 'r':                       # filet
                _, x0, y0, x1, y1, col, aa = c
                ov = dst.copy()
                cv2.rectangle(ov, (int(x0), int(y0)), (int(x1), int(y1)), hexc(col), -1)
                cv2.addWeighted(ov, aa * al, dst, 1 - aa * al, 0, dst=dst)


# ------------------------------------------------------------------ fx : la tête de Metallix + la bulle d'Erzo
_TETE = {}
EYE = (8.5, 10.0)              # œil (gauche de l'écran) dans le recadrage de la tête (px de planche)


def _tete():
    """(éteinte, un œil rallumé) : BGRA uint8 du haut de l'image r7_17 (yeux éteints), l'œil gauche pris dans r7_18"""
    if _TETE: return _TETE['off'], _TETE['on']
    sh = sprites.sheet('metallix')
    a = sh.frame('r7_17').rgba; b = sh.frame('r7_18').rgba
    off = a[0:13, 13:37].copy(); on = off.copy()
    off[12, :3] = 0; off[12, 20:] = 0
    on[12, :3] = 0; on[12, 20:] = 0
    on[9:11, 7:10] = b[9:11, 20:23]              # l'œil de gauche (cols 20-22 de la planche) se rallume
    for k, im in (('off', off), ('on', on)):
        bgra = np.ascontiguousarray(im[..., [2, 1, 0, 3]])
        big = cv2.resize(bgra, (bgra.shape[1] * 10, bgra.shape[0] * 10), interpolation=cv2.INTER_NEAREST)
        _TETE[k] = big
    return _TETE['off'], _TETE['on']


_BULLE = {}


def _bulle(kind):
    """carte de papier « Erzo (02:14) : message supprimé » (BGRA prémultiplié, haute définition)"""
    v = _BULLE.get(kind)
    if v is not None: return v
    sz = 58
    nom = 'Erzo'
    mid = ' (02:14) : '
    fin = 'message supprimé' if kind == 'supprime' else 'message restauré'
    wn = _ui.text_w(nom, 'montb', sz); wm = _ui.text_w(mid, 'monts', sz); wf = _ui.text_w(fin, 'monts', sz)
    pad = 34; av = 74
    w = int(pad + av + 22 + wn + wm + wf + pad); h = int(sz * 1.9 + 2 * 10)
    img = np.zeros((h, w, 3), np.uint8)
    al = np.zeros((h, w), np.uint8)
    pts = _ui.rrect(4, 4, w - 4, h - 4, 26).astype(np.int32)
    cv2.fillPoly(al, [pts], 255, cv2.LINE_AA)
    img[:] = hexc('#2b2d31') if kind == 'supprime' else hexc('#3a0b0e')          # carte sombre « façon Discord »
    cv2.polylines(img, [pts], True, hexc('#4e5058') if kind == 'supprime' else hexc('#ff2a1a'), 6, cv2.LINE_AA)
    cy = h // 2
    cv2.circle(img, (pad + av // 2, cy), av // 2, hexc('#fd1d00'), -1, cv2.LINE_AA)
    _ui.put_text(img, 'E', pad + av / 2, cy, 'montb', 46, '#ffffff', anchor='cm')
    x = pad + av + 22
    _ui.put_text(img, nom, x, cy, 'montb', sz, '#ff5a40', anchor='lm')
    x += wn
    _ui.put_text(img, mid, x, cy, 'monts', sz, '#949ba4' if kind == 'supprime' else '#ffb3a8', anchor='lm')
    x += wm
    _ui.put_text(img, fin, x, cy, 'monts', sz, '#c4c9d0' if kind == 'supprime' else '#ff4a3a', anchor='lm')
    a = al.astype(np.float32)[..., None] / 255.0
    pm = np.concatenate([(img.astype(np.float32) * a).astype(np.uint8), al[..., None]], -1)
    _BULLE[kind] = pm
    return pm


def _poser(dst, pm, sx, sy, scale, ang, premult=True, interp=cv2.INTER_LINEAR, tint=1.0):
    """pose une image BGRA (centre) à (sx, sy) écran, échelle, angle (degrés)"""
    h, w = pm.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, scale)
    M[0, 2] += sx - w / 2; M[1, 2] += sy - h / 2
    cs = abs(math.cos(math.radians(ang))); sn = abs(math.sin(math.radians(ang)))
    bw, bh = (w * cs + h * sn) * scale, (w * sn + h * cs) * scale
    x0, y0 = int(math.floor(sx - bw / 2)) - 2, int(math.floor(sy - bh / 2)) - 2
    x1, y1 = int(math.ceil(sx + bw / 2)) + 2, int(math.ceil(sy + bh / 2)) + 2
    cl = gfx.clip_roi(x0, y0, x1 - x0, y1 - y0)
    if cl is None: return
    X0, Y0, X1, Y1 = cl
    M2 = M.copy(); M2[0, 2] -= X0; M2[1, 2] -= Y0
    src = pm
    if not premult:
        a = pm[..., 3:4].astype(np.float32) / 255.0
        src = np.concatenate([np.clip(pm[..., :3].astype(np.float32) * a * tint, 0, 255).astype(np.uint8), pm[..., 3:4]], -1)
    out = cv2.warpAffine(src, M2, (X1 - X0, Y1 - Y0), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    gfx.over_pm(dst, out, X0, Y0)


def fx_tete(dst, cam, age, dur, seed, p):
    t = age + p.get('t_off', 0)
    # --- la bulle d'Erzo (derrière la tête)
    bx, by = p.get('bulle', (None, None))
    if bx is not None:
        bob = 1.2 * math.sin(t * 0.045 + 1.0)
        sx, sy = cam.w2s(bx, by + bob)
        g0 = p.get('glitch', 10 ** 6)
        kind = 'supprime'
        dxg = 0.0
        if t >= g0:
            u = t - g0
            if u < 12:
                r = np.random.default_rng(int(t) * 7 + 3)
                kind = 'restaure' if r.random() < min(1.0, u / 10.0) else 'supprime'
                dxg = (r.random() - 0.5) * 30
            else:
                kind = 'restaure'
        pm = _bulle(kind)
        sc = p.get('bulle_h', 11.0) * cam.z / pm.shape[0]
        _poser(dst, pm, sx + dxg, sy, sc, 3.0 + 1.2 * math.sin(t * 0.03))
    # --- la tête
    off, on = _tete()
    x, y = p['x'], p['y'] + 2.0 * math.sin(t * 0.05)
    ang = p.get('ang', -14.0) + 3.0 * math.sin(t * 0.028)
    sx, sy = cam.w2s(x, y)
    k = p.get('k', 1.0)
    sc = k * cam.z / 10.0
    # œil : éteint -> grésille -> allumé
    e0 = p.get('oeil', 10 ** 6)
    u = t - e0
    lit = 0.0
    if u >= 0:
        pat = [1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 1, 1, 0, 1]
        lit = float(pat[int(u)]) if u < len(pat) else 1.0
    tint = 1.0 if u >= 14 else (0.88 if lit > 0.5 else 0.78)          # éteinte : un peu plus sombre
    img = on if lit > 0.5 else off
    _poser(dst, img, sx, sy, sc, ang, premult=False, interp=cv2.INTER_NEAREST, tint=tint)
    if lit > 0.5:
        hw, hh = img.shape[1] / 10.0, img.shape[0] / 10.0
        ex, ey = (EYE[0] - hw / 2) * 10 * sc, (EYE[1] - hh / 2) * 10 * sc
        ca, sa = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
        gx, gy = sx + ex * ca - ey * sa, sy + ex * sa + ey * ca
        R = 1.6 * k * cam.z
        pulse = 1.0 + 0.12 * math.sin(t * 0.25)
        glow(dst, gx, gy, R * 6.0 * pulse, color=hexc('#ff2a1a'), gain=0.75)
        glow(dst, gx, gy, R * 2.0, color=hexc('#ff2a1a'), gain=1.0, p=1.5)
        glow(dst, gx, gy, R * 0.8, color=hexc('#ffe0d0'), gain=1.0, p=1.2)
        if u < 20:
            glow(dst, gx, gy, R * 22 * (1 - u / 20.0), R * 0.6, color=hexc('#ff2a1a'), gain=0.9 * (1 - u / 20.0), p=1.5)


_ui.UI['s23_carton'] = ui_carton
_ui.UI['s23_generique'] = ui_generique
_fx.FX['s23_tete'] = fx_tete
