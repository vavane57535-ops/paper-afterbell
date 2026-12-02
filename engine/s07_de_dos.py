"""Effets propres à la SCÈNE 7 « De dos » (scenes/s07_de_dos.py) — ajoutés au moteur SANS modifier ses fichiers :
ils s'enregistrent dans fx.FX et ui.UI à l'import (le rendu par morceaux part d'un fork : les processus les héritent).

  fx 's07_objets'   objets du couloir SOULEVÉS par psychokinèse (pupitres, chaises, piles de livres, cartables du décor
                    peints par decor_interieurs, portes de casier peintes ici dans le même style, feuilles de cahier) :
                    chaque objet = (nom, x, y, d, rot, lueur 0..1, couleur BGR de la lueur, taille) ; contour lumineux
                    (cyan d'Ink, rouge de Metallix). L'effet est émis UNE image à la fois par la scène (paramètres frais).
  fx 's07_flux'     courant psychique entre deux points (brins ondulés additifs) : cyan (Ink) ou rouge (Metallix),
                    `clash` = boule d'énergie et éclairs au bout (bras de fer)
  fx 's07_dissout'  un perso qui se défait EN PIXELS GRIS (bannissement) : reprise de l'effet de la scène 12
                    (engine/s12_darky.py, recopié ici pour ne pas dépendre d'un autre lot), pixels qui pâlissent vers le gris
  ui 's07_liste'    liste des membres façon Discord (à droite) : le nom d'Ink devient gris puis disparaît ; message système
                    « Ink a été banni du serveur. »
Couleurs des paramètres : BGR (comme le reste du moteur)."""
import math, os
import numpy as np
import cv2
from . import fx as _fx, ui as _ui, gfx, sprites
from . import decor_interieurs as di, decor_ecole as de
from .gfx import W, H, rng

# ------------------------------------------------------------------------------------------- objets soulevés
LOCKER_COLS = {'casier_r': '#cc6e5c', 'casier_m': '#dca05c', 'casier_v': '#70ac9e'}
LOCKER_SIZE = (20.0, 64.0)              # largeur, hauteur (unités monde) d'une porte de casier
PX = 6                                   # pixels de texture par unité monde
_LOCK = {}


def _locker_tex(name, lum_mul=(0.70, 0.66, 0.78)):
    """porte de casier en carton (BGRA prémultiplié uint8), même style que les casiers peints du couloir"""
    t = _LOCK.get(name)
    if t is not None: return t
    w, h = int(LOCKER_SIZE[0] * PX), int(LOCKER_SIZE[1] * PX)
    col = np.array(gfx.hexc(LOCKER_COLS[name]), np.float32)
    img = np.zeros((h, w, 3), np.float32) + col
    r = rng(sum(map(ord, name)) * 31)
    g = cv2.resize(r.random((h // 6 + 1, w // 6 + 1)).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
    img *= (0.92 + 0.12 * g)[..., None]
    pen = np.array(gfx.hexc('#2c2140'), np.float32)
    dark = col * 0.62
    m = 7
    cv2.rectangle(img, (m, m), (w - m, h - m), tuple(float(v) for v in dark), 3)
    for k in range(4):                                   # aérations
        y = int(h * 0.08) + k * 14
        cv2.rectangle(img, (int(w * 0.22), y), (int(w * 0.78), y + 6), tuple(float(v) for v in col * 0.35), -1)
    cv2.rectangle(img, (int(w * 0.30), int(h * 0.30)), (int(w * 0.70), int(h * 0.30) + 18), tuple(float(v) for v in np.array(gfx.hexc('#f2e8d4'), np.float32)), -1)
    cv2.rectangle(img, (int(w * 0.72), int(h * 0.50)), (int(w * 0.82), int(h * 0.62)), tuple(float(v) for v in np.array(gfx.hexc('#c8c8d0'), np.float32)), -1)
    cv2.circle(img, (int(w * 0.5), int(h * 0.72)), 9, tuple(float(v) for v in np.array(gfx.hexc('#f0c050'), np.float32)), -1)   # autocollant
    # trait de crayon légèrement tremblé
    pts = []
    for (x0, y0, x1, y1) in ((2, 2, w - 3, 2), (w - 3, 2, w - 3, h - 3), (w - 3, h - 3, 2, h - 3), (2, h - 3, 2, 2)):
        for u in np.linspace(0, 1, 9):
            pts.append((x0 + (x1 - x0) * u + r.normal(0, 0.8), y0 + (y1 - y0) * u + r.normal(0, 0.8)))
    cv2.polylines(img, [np.array(pts, np.int32)], True, tuple(float(v) for v in pen), 4, cv2.LINE_AA)
    img *= np.array(lum_mul, np.float32)[None, None, :]
    a = np.full((h, w, 1), 255.0, np.float32)
    t = np.concatenate([np.clip(img, 0, 255), a], 2).astype(np.uint8)
    _LOCK[name] = t
    return t


def _paper_tex():
    t = _LOCK.get('feuille')
    if t is None:
        try:
            t = de.textures('cour', 'nuit')['feuille_sol']
        except Exception:
            w, h = 60, 78
            img = np.zeros((h, w, 4), np.uint8); img[..., :3] = (225, 228, 238); img[..., 3] = 255
            for y in range(12, h, 8): cv2.line(img, (4, y), (w - 4, y), (214, 160, 120, 255), 1)
            t = img
        _LOCK['feuille'] = t
    return t


def _obj(name, vue, lum):
    """(texture, (x0, x1, y0, y1) monde relatifs au centre)"""
    if name in LOCKER_COLS:
        w, h = LOCKER_SIZE
        return _locker_tex(name), (-w / 2, w / 2, -h / 2, h / 2)
    if name == 'feuille':
        return _paper_tex(), (-4.0, 4.0, -5.0, 5.0)
    ta = di.textures_avant(vue, lum)
    x0, x1, y0, y1 = di.AVANT[name][1]
    hh = (y1 - y0) / 2
    return ta[name], (x0, x1, -hh, hh)


def _glow_mask(dst, tex, M, color, amt, spread):
    """lueur du contour : alpha de l'objet déformé, dilaté et flouté, ajouté en couleur"""
    h, w = tex.shape[:2]
    cor = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.0]])
    pad = int(spread * 3) + 4
    bx0, by0 = int(cor[0].min()) - pad, int(cor[1].min()) - pad
    bx1, by1 = int(cor[0].max()) + pad, int(cor[1].max()) + pad
    X0, Y0, X1, Y1 = max(0, bx0), max(0, by0), min(W, bx1), min(H, by1)
    if X1 <= X0 or Y1 <= Y0: return
    Mr = np.array([[1, 0, -bx0], [0, 1, -by0], [0, 0, 1.0]]) @ M
    a = cv2.warpAffine(tex[..., 3], Mr[:2], (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderValue=0)
    k = max(1, int(spread))
    a = cv2.dilate(a, np.ones((2 * k + 1, 2 * k + 1), np.uint8))
    a = cv2.GaussianBlur(a, (0, 0), max(0.8, spread))
    gfx.add_mask(dst, a[Y0 - by0:Y1 - by0, X0 - bx0:X1 - bx0], color, X0, Y0, amt)


@_fx.fx('s07_objets')
def fx_objets(dst, cam, age, dur, seed, p):
    vue, lum = p.get('vue', 'couloir'), p.get('lum', 'lune')
    P, R = di._proj_fx(cam, vue)
    for o in sorted(p.get('objs', ()), key=lambda o: -o[3]):
        name, x, y, d, rot, gl, gcol = o[:7]
        sz = o[7] if len(o) > 7 else 1.0
        flip = o[8] if len(o) > 8 else 1.0
        if P.D + d < 0.12 * P.D: continue
        tex, (x0, x1, y0, y1) = _obj(name, vue, lum)
        M = di._rect_M(P, R, x + x0 * sz, x + x1 * sz, y + y0 * sz, y + y1 * sz, d, tex.shape[1], tex.shape[0])
        X, Y, _ = di._pt(P, R, x, y, d)
        th = math.radians(-rot)
        c, s = math.cos(th), math.sin(th)
        Rot = np.array([[c * flip, -s, X - (c * flip) * X + s * Y], [s * flip, c, Y - (s * flip) * X - c * Y], [0, 0, 1.0]])
        M2 = Rot @ M
        sg = min(de.DOF_MAX * 1.3, (de.DOF_A * P.z + de.DOF_B) * abs(d) / max(1.0, P.D + d))
        if gl > 0.01:
            spx = abs(M2[0, 0]) + abs(M2[0, 1])
            _glow_mask(dst, tex, M2, tuple(gcol), 0.9 * gl, max(2.0, 1.4 * P.z * (1 if spx > 0 else 1)))
        di._place(dst, tex, M2, sg)
        if gl > 0.01:
            _glow_mask(dst, tex, M2, tuple(gcol), 0.25 * gl, 1.0)


# ------------------------------------------------------------------------------------------- courant psychique
FLUX = {'cyan': ((255, 255, 255), (255, 250, 170), (240, 216, 32)), 'red': ((255, 255, 255), (150, 170, 255), (30, 40, 255))}


@_fx.fx('s07_flux')
def fx_flux(dst, cam, age, dur, seed, p):
    """p: x, y, x2, y2 (monde), scheme 'cyan'|'red', w (demi-largeur monde), n (brins), alpha, f (image absolue : phase),
    clash (boule au bout, rayon monde), grow (0..1 : le courant s'allonge)"""
    c0, c1, c2 = FLUX.get(p.get('scheme', 'cyan'), FLUX['cyan'])
    f = p.get('f', age)
    ax, ay = cam.w2s(p['x'], p['y'])
    bx, by = cam.w2s(p['x2'], p['y2'])
    g = p.get('grow', 1.0)
    bx, by = ax + (bx - ax) * g, ay + (by - ay) * g
    L = math.hypot(bx - ax, by - ay)
    if L < 2: return
    ux, uy = (bx - ax) / L, (by - ay) / L
    nx, ny = -uy, ux
    zs = cam.z * getattr(cam, 'zmul', 1.0)
    wpx = p.get('w', 3.0) * zs
    al = p.get('alpha', 1.0)
    r = rng(seed)
    polys = []
    for k in range(p.get('n', 5)):
        ph = r.random() * 6.28; fr_ = 1.5 + r.random() * 2.5; amp = wpx * (0.4 + 0.8 * r.random())
        sp = 0.35 + 0.3 * r.random()
        us = np.linspace(0, 1, 40)
        env = np.sin(np.pi * us) ** 0.6
        off = amp * env * np.sin(us * fr_ * 6.28 - f * sp + ph)
        xs = ax + ux * us * L + nx * off; ys = ay + uy * us * L + ny * off
        polys.append(np.stack([xs, ys], 1).astype(np.float32))
    gfx.line_mask_draw(dst, polys, c2, width=max(3.0, wpx * 0.9), alpha=0.55 * al, blur=max(2.0, wpx * 0.8))
    gfx.line_mask_draw(dst, polys, c1, width=max(2.0, wpx * 0.35), alpha=0.9 * al, blur=1.0)
    gfx.line_mask_draw(dst, polys[:2], c0, width=max(1.0, wpx * 0.14), alpha=al)
    gfx.glow(dst, ax, ay, wpx * 3.0, color=c1, gain=0.8 * al)
    cl = p.get('clash')
    if cl:
        rr = cl * zs * (0.9 + 0.15 * math.sin(f * 1.7))
        gfx.glow(dst, bx, by, rr * 3.2, color=c2, gain=0.9 * al)
        gfx.glow(dst, bx, by, rr * 1.6, color=c1, gain=1.0 * al)
        gfx.glow(dst, bx, by, rr * 0.8, color=(255, 255, 255), gain=1.0 * al, p=1.3)


# ------------------------------------------------------------------------------------------- dissolution en pixels gris
_THR = {}


def _thresholds(key, gk, faces):
    k = (key, gk, faces)
    v = _THR.get(k)
    if v is not None: return v
    fr = sprites.sheet(key).frame(gk, faces, False)
    a = (fr.rgba[..., 3] > 0).astype(np.uint8)
    dist = cv2.distanceTransform(a, cv2.DIST_L2, 3)
    dn = dist / max(1.0, float(dist.max()))
    r = rng(97)
    h, w = a.shape
    coarse = cv2.resize(r.random((max(2, h // 3), max(2, w // 3))).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST)
    fine = r.random((h, w)).astype(np.float32)
    thr = 0.40 * dn + 0.35 * coarse + 0.25 * fine
    thr = (thr - thr[a > 0].min()) / max(1e-6, (thr[a > 0].max() - thr[a > 0].min()))
    thr[a == 0] = -1
    v = (fr, thr.astype(np.float32))
    _THR[k] = v
    return v


def _prog(keys, f):
    return float(np.interp(f, [k[0] for k in keys], [k[1] for k in keys]))


def _detach_frame(keys, thr):
    fs = np.array([k[0] for k in keys], np.float32); ps = np.array([k[1] for k in keys], np.float32)
    ps = np.maximum.accumulate(ps)
    out = np.full(thr.shape, 1e9, np.float32)
    for i in range(len(fs) - 1):
        p0, p1 = ps[i], ps[i + 1]
        if p1 <= p0: continue
        sel = (thr > p0) & (thr <= p1)
        out[sel] = fs[i] + (thr[sel] - p0) / (p1 - p0) * (fs[i + 1] - fs[i])
    out[thr <= ps[0]] = fs[0] - 1000
    return out


def _matrix(cam, w, h, ax, ay, x, y, face, s):
    L = np.array([[face * s, 0, -face * s * ax], [0, s, -s * ay], [0, 0, 1.0]])
    return cam.M @ np.array([[1, 0, x], [0, -1, y], [0, 0, 1.0]]) @ L


@_fx.fx('s07_dissout')
def fx_dissout(dst, cam, age, dur, seed, p):
    """p: key, gk, faces, x, y (pieds, monde), face, f0 (image absolue de la 1re image de l'effet), keys [(image abs, prog)],
    life, rise, glitch (0..1), shadow, rim (couleur BGR d'un liseré, ou None), gris (couleur BGR finale des pixels)"""
    f = p['f0'] + age
    key = p['key']
    fr, thr = _thresholds(key, p['gk'], p.get('faces'))
    pr = _prog(p['keys'], f)
    s = sprites.sheet(key).scale
    face = p.get('face', 1)
    x, y = p['x'], p['y']
    rgba = fr.rgba
    h, w = rgba.shape[:2]
    M = _matrix(cam, w, h, fr.ax, fr.ay, x, y, face, s)
    spx = abs(M[0, 0]) if abs(M[0, 0]) > 1e-6 else abs(M[0, 1])
    sha = p.get('shadow', 0.35) * (1 - pr)
    if sha > 0.01:
        sx0, sy0 = cam.w2s(x, y)
        rx = w * spx * 0.45
        pts = cv2.ellipse2Poly((int(sx0), int(sy0)), (int(rx), max(2, int(rx * 0.16))), 0, 0, 360, 10).astype(np.float32)
        gfx.fill_poly(dst, pts, (10, 6, 12), sha, blur=rx * 0.15)
    gris = np.array(p.get('gris', (175, 172, 168)), np.float32)
    if p.get('body', True) and pr < 1.0:
        c = rgba.copy()
        keep = thr > pr
        c[..., 3] = np.where(keep, c[..., 3], 0).astype(np.uint8)
        g = p.get('glitch', 0.0)
        rg = rng(seed * 13 + f)
        if g > 0 and (f % 7) < 2:
            for _ in range(1 + int(2 * g)):
                yy = int(rg.random() * h); hh = 1 + int(rg.random() * 3)
                sft = int(rg.choice([-2, -1, 1, 2]))
                c[yy:yy + hh] = np.roll(c[yy:yy + hh], sft, axis=1)
        cc = c[..., :3].astype(np.float32)
        dg = p.get('desat', 0.0)                                    # le corps se décolore (gris) au fil de la dissolution
        if dg > 0:
            lum_ = cc.mean(2, keepdims=True)
            cc = cc * (1 - dg) + lum_ * dg
        soon = keep & (thr < pr + 0.08) & (rgba[..., 3] > 0)
        cc[soon] = cc[soon] * 0.45 + gris[::-1] * 0.55            # RGB : les pixels qui vont partir pâlissent
        c[..., :3] = np.clip(cc, 0, 255).astype(np.uint8)
        white = 0.0
        if g > 0 and (f % 11) == 0: white = 0.3 * g
        pm = gfx.tint_sprite(c, alpha=1.0, white=white)
        gfx.warp_pm(dst, pm, M)
        if g > 0 and (f % 9) in (3, 4):
            off = 2.0 * spx * (1 if (f % 2) else -1)
            Ms = M.copy(); Ms[0, 2] += off
            gfx.warp_pm(dst, gfx.tint_sprite(c, alpha=0.25, mul=(0.2, 0.2, 1.4)), Ms)
    if not p.get('parts', True): return
    life = p.get('life', 40.0)
    fd = _detach_frame(p['keys'], thr)
    ys, xs = np.nonzero((thr >= 0) & (fd <= f) & (f - fd < life))
    if len(xs):
        a_ = (f - fd[ys, xs]).astype(np.float32)
        rr = rng((sum(ord(ch) for ch in key + p['gk']) * 7919) % 100003)
        ph = rr.random((h, w)).astype(np.float32)[ys, xs]
        rise = p.get('rise', 0.55)
        drift = p.get('drift', 0.0)
        pxw = x + face * ((xs + 0.5) - fr.ax) * s
        pyw = y + (fr.ay - (ys + 0.5)) * s
        pxw = pxw + np.sin(a_ * 0.13 + ph * 6.28) * 1.6 * s + (ph - 0.5) * a_ * 0.22 * s + drift * a_
        pyw = pyw + rise * a_ + 0.006 * a_ * a_
        sxs = cam.M[0, 0] * pxw + cam.M[0, 1] * pyw + cam.M[0, 2]
        sys_ = cam.M[1, 0] * pxw + cam.M[1, 1] * pyw + cam.M[1, 2]
        k = np.clip(a_ / life, 0, 1)
        al = (1 - k) ** 1.2
        size = spx * (1.0 - 0.45 * k) * (0.8 + 0.4 * ph)
        col = rgba[ys, xs, :3].astype(np.float32)[:, ::-1]
        mix = np.clip(0.35 + 0.65 * k, 0, 1)[:, None]
        col = col * (1 - mix) + gris[None, :] * mix
        order = np.argsort(-a_)
        ov = dst.copy()
        for i in order:
            hs = size[i] / 2
            x0_, y0_ = int(round(sxs[i] - hs)), int(round(sys_[i] - hs))
            x1_, y1_ = int(round(sxs[i] + hs)), int(round(sys_[i] + hs))
            if x1_ < 0 or y1_ < 0 or x0_ >= W or y0_ >= H: continue
            cv2.rectangle(ov, (x0_, y0_), (max(x0_, x1_ - 1), max(y0_, y1_ - 1)), tuple(float(v) for v in col[i]), -1)
        amean = float(al.mean()) if len(al) else 0.0
        np.copyto(dst, cv2.addWeighted(ov, 0.35 + 0.65 * amean, dst, 0.65 - 0.65 * amean, 0))
        if p.get('glow', 0.3) > 0:
            for i in order[::max(1, len(order) // 20)]:
                gfx.glow(dst, float(sxs[i]), float(sys_[i]), size[i] * 2.0, color=(225, 225, 220), gain=0.12 * p.get('glow', 0.3) * al[i])


# ------------------------------------------------------------------------------------------- liste des membres
# rôle fondateur retiré juste avant le ban : Ink est rangé parmi les membres (nom gris de membre, plus orange)
LISTE = [('PROPRIÉTAIRE', ['evan']), ('STAFF', ['ashura', 'luna']), ('MEMBRES', ['ink', 'erzo', 'hanane', 'sasaki', 'darky'])]


def _grey_pm(pm, k):
    if k <= 0: return pm
    g = pm[..., :3].astype(np.float32)
    l = g.mean(2, keepdims=True) * 0.8
    out = pm.copy()
    out[..., :3] = np.clip(g * (1 - k) + l * k, 0, 255).astype(np.uint8)
    return out


def ui_liste(dst, f, p):
    """p: t, t_gris (image relative où le nom d'Ink devient gris), t_parti (il disparaît, la liste se resserre), t_msg (message
    système « Ink a été banni du serveur. »), x0 (bord gauche, px), fade (images d'apparition)"""
    t = p['t']
    fin = p.get('fade', 5)
    al = min(1.0, (t + 1) / float(fin)) if fin else 1.0
    dur = p.get('dur')
    if dur is not None: al *= min(1.0, max(0.0, (dur - t) / 6.0))
    if al <= 0.01: return
    tg, tp, tm = p.get('t_gris', 10 ** 6), p.get('t_parti', 10 ** 6), p.get('t_msg', 10 ** 6)
    kg = min(1.0, max(0.0, (t - tg) / 10.0))                       # gris
    kp = min(1.0, max(0.0, (t - tp) / 9.0))                        # parti (la ligne se replie)
    kp = gfx.ease(kp, 'io')
    x0 = p.get('x0', W * 0.705); x1 = W * 0.965
    y0 = H * 0.155
    row, head, av = 68, 46, 50
    rows = []
    y = y0 + 22
    for title, who in LISTE:
        n_vis = len(who) - (kp if 'ink' in who else 0.0)
        hh = head * (1 - kp) if (title == 'FONDATEUR') else head
        rows.append(('h', title, y, hh, n_vis, (1 - kp) if title == 'FONDATEUR' else 1.0))
        y += hh
        for w_ in who:
            if w_ == 'ink':
                rows.append(('m', w_, y, row * (1 - kp), 1, 1 - kp))
                y += row * (1 - kp)
            else:
                rows.append(('m', w_, y, row, 1, 1.0))
                y += row
        y += 10 * (1 - kp) if title == 'FONDATEUR' else 10
    y1 = y + 12
    gfx.fill_poly(dst, _ui.rrect(x0 + 8, y0 + 10, x1 + 8, y1 + 10, 22), (0, 0, 0), 0.35 * al)
    gfx.fill_poly(dst, _ui.rrect(x0, y0, x1, y1, 22), gfx.hexc(_ui.KIT['card2']), 0.93 * al)
    for kind, a, yy, hh, n, k in rows:
        if hh < 3 or k <= 0.02: continue
        if kind == 'h':
            nm = a + ' — ' + str(int(math.floor(n + 0.5)))
            _ui.put_text(dst, nm, x0 + 30, yy + hh * 0.5, 'montbold', 30, _ui.KIT['muted'], anchor='lm', alpha=al * k)
            continue
        role = 'membre' if a == 'ink' else _ui.MEMBER_ROLE.get(a, 'membre')
        col = _ui.ROLES.get(role, ('', '#99aab5'))[1]
        if a == 'ink' and kg > 0:
            cg = np.array(gfx.hexc(col), np.float32) * (1 - kg) + np.array(gfx.hexc('#6d6f78'), np.float32) * kg
            col = '#%02x%02x%02x' % (int(cg[2]), int(cg[1]), int(cg[0]))
        cy = yy + hh * 0.5
        sc = min(1.0, hh / row)
        pm = _ui.avatar_pm(a, av, _ui.KIT['card2'])
        if a == 'ink': pm = _grey_pm(pm, kg)
        if sc > 0.3:
            d_ = int(av * sc)
            pm2 = cv2.resize(pm, (d_, d_), interpolation=cv2.INTER_AREA) if d_ != av else pm
            gfx.over_pm(dst, pm2, int(x0 + 30), int(cy - d_ / 2), al * k)
            nm = _ui.SUB.get(a, (a.capitalize(),))[0]
            _ui.put_text(dst, nm, x0 + 30 + av + 18, cy, 'mont', int(40 * sc), col, anchor='lm', alpha=al * k)
            if a == 'ink' and kg > 0.5:                              # barré
                wn = _ui.text_w(nm, 'mont', int(40 * sc))
                gfx.line_mask_draw(dst, [np.array([[x0 + 30 + av + 14, cy + 2], [x0 + 30 + av + 22 + wn * min(1, (kg - 0.5) * 2), cy + 2]], np.float32)],
                                   gfx.hexc('#9a9ca4'), width=4, alpha=al * k, additive=False)
    # message système
    if t >= tm:
        km = min(1.0, (t - tm + 1) / 5.0)
        txt1, txt2 = 'Ink', ' a été banni du serveur.'
        sz = 54
        wt = _ui.text_w(txt1, 'mont', sz) + _ui.text_w(txt2, 'montm', sz)
        bw = wt + 150
        bx0 = (W - bw) / 2; by0 = H * 0.80; bh = 104
        gfx.fill_poly(dst, _ui.rrect(bx0 + 8, by0 + 10, bx0 + bw + 8, by0 + bh + 10, 20), (0, 0, 0), 0.35 * al * km)
        gfx.fill_poly(dst, _ui.rrect(bx0, by0, bx0 + bw, by0 + bh, 20), gfx.hexc(_ui.KIT['card']), 0.96 * al * km)
        # flèche rouge (message système de sortie)
        ax_, ay_ = bx0 + 56, by0 + bh / 2
        red = gfx.hexc(_ui.KIT['red'])
        gfx.fill_poly(dst, np.array([[ax_ - 22, ay_ - 5], [ax_ + 4, ay_ - 5], [ax_ + 4, ay_ - 16], [ax_ + 24, ay_], [ax_ + 4, ay_ + 16],
                                     [ax_ + 4, ay_ + 5], [ax_ - 22, ay_ + 5]], np.float32), red, al * km)
        tx = bx0 + 100
        _ui.put_text(dst, txt1, tx, ay_, 'mont', sz, _ui.ROLES.get('membre', ('', '#c9ccd3'))[1] if kg < 0.5 else '#9a9ca4', anchor='lm', alpha=al * km)
        _ui.put_text(dst, txt2, tx + _ui.text_w(txt1, 'mont', sz), ay_, 'montm', sz, _ui.KIT['text'], anchor='lm', alpha=al * km)


_ui.UI['s07_liste'] = ui_liste
