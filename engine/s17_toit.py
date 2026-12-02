"""Briques de la SCÈNE 17 « Le toit » (scenes/s17_le_toit.py), ajoutées au moteur SANS modifier ses fichiers : elles
s'enregistrent dans fx.FX et ui.UI à l'import (le rendu par morceaux part d'un fork : les processus en héritent).

  fx 's17_mur'      pilier de briques de la tour (monde) le long duquel Erzo grimpe à mains nues : briques lilas, joints clairs,
                    liseré de lune à droite, ombre à gauche ; p['trous'] = [(x, y)] creux laissés par ses poings.
  fx 's17_dalle'    la DALLE du toit arrachée par psychokinésie : galette de carton épaisse (bord en carton ondulé), vue du
                    dessus (tuiles + morceau du cadran) ou du dessous (carton sombre, poutre, engrenage), contour de lévitation
                    ROUGE (à distance : jamais de prise à la gorge). p : x, y (centre monde), rx, fl (aplatissement), T
                    (épaisseur), rot (degrés), face ('dessus'|'dessous'), glow (0..1), seed, morceaux (fragments cassés).
  fx 's17_psy'      la lévitation rouge à distance : rubans ondulants rouges entre la main de Metallix et la zone (x1,y1)->(x2,y2).
  fx 's17_fissure'  la fissure sur le torse de Metallix (« ARMURE : FISSURÉE ») : lignes brisées noires à cœur incandescent
                    orange-blanc ; p : x, y (attaché au noyau), r (rayon monde), grow (images pour s'ouvrir).
  ui 's17_role'     fenêtre « Metallix veut vous attribuer le rôle Staff. » [Accepter] [Refuser] façon messagerie (thème
                    sombre, sans logo) ; le curseur file vers [Accepter], s'y arrête et tremble (il hésite), recule, glisse
                    vers [Refuser] et clique (bouton enfoncé, onde) ; la fenêtre se brise en glitch.
"""
import math
import numpy as np
import cv2
from . import fx as _fx, ui as _ui, gfx
from .gfx import W, H, hexc, rng, glow, fill_poly, line_mask_draw, poly_mask

_POINTEUR = np.array([(0, 0), (0, 46), (11, 35), (19, 54), (27, 50), (19, 32), (34, 32)], np.float32)


def _ease(u, p=3):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** p


def _blend_layer(dst, layer, mask, x0, y0, alpha=1.0):
    """layer (h,w,3 uint8) posé sur dst à (x0, y0) selon mask (h,w uint8)"""
    h, w = mask.shape
    X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(dst.shape[1], x0 + w), min(dst.shape[0], y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    m = mask[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)[..., None] * (alpha / 255.0)
    l = layer[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)
    d = dst[Y0:Y1, X0:X1].astype(np.float32)
    dst[Y0:Y1, X0:X1] = (d * (1 - m) + l * m).astype(np.uint8)


# ------------------------------------------------------------------------------------------- le pilier de la tour
@_fx.fx('s17_mur')
def fx_mur(dst, cam, age, dur, seed, p):
    x0, x1, y0, y1 = p['x0'], p['x1'], p['y0'], p['y1']
    a = p.get('alpha', 1.0)
    sx0, sy1 = cam.w2s(x0, y0); sx1, sy0 = cam.w2s(x1, y1)
    X0, X1 = int(math.floor(min(sx0, sx1))), int(math.ceil(max(sx0, sx1)))
    Y0, Y1 = int(math.floor(min(sy0, sy1))), int(math.ceil(max(sy0, sy1)))
    cX0, cX1, cY0, cY1 = max(0, X0), min(W, X1), max(0, Y0), min(H, Y1)
    if cX1 <= cX0 or cY1 <= cY0: return
    z = cam.z
    face, mort, ombre, lune = hexc(p.get('face', '#9c8ac6')), hexc(p.get('joint', '#d6c6ee')), hexc('#3a2c64'), hexc('#f0dcff')
    reg = np.empty((cY1 - cY0, cX1 - cX0, 3), np.float32)
    reg[:] = face
    yy, xx = np.mgrid[cY0:cY1, cX0:cX1].astype(np.float32)
    # coordonnées monde de chaque pixel
    wx = x0 + (xx - min(sx0, sx1)) / max(1e-3, abs(sx1 - sx0)) * (x1 - x0)
    wy = y1 - (yy - min(sy0, sy1)) / max(1e-3, abs(sy1 - sy0)) * (y1 - y0)
    bh, bw = 11.0, 26.0
    row = np.floor(wy / bh)
    off = (row % 2) * bw * 0.5
    jx = np.abs(((wx + off) % bw)) < 1.1
    jy = np.abs(wy % bh) < 1.1
    # variation de teinte par brique (papier) : bruit déterministe sur (rangée, colonne)
    col = np.floor((wx + off) / bw)
    v = (np.sin(row * 12.9898 + col * 78.233 + seed * 0.37) * 43758.5453) % 1.0
    reg *= (0.9 + 0.16 * v)[..., None]
    reg[jx | jy] = mort
    # ombre propre à gauche, liseré de lune à droite
    u = (wx - x0) / max(1e-3, (x1 - x0))
    sh = np.clip(1.0 - u * 3.0, 0, 1) * 0.55
    reg = reg * (1 - sh[..., None]) + np.array(ombre, np.float32) * sh[..., None]
    rim = np.clip((u - 0.93) / 0.07, 0, 1) * 0.85
    reg = reg * (1 - rim[..., None]) + np.array(lune, np.float32) * rim[..., None]
    # creux des poings
    for (tx, ty) in p.get('trous', ()):
        d2 = ((wx - tx) / 4.2) ** 2 + ((wy - ty) / 3.4) ** 2
        k = np.clip(1.2 - d2, 0, 1)
        reg = reg * (1 - 0.8 * k[..., None]) + np.array(hexc('#1c1236'), np.float32) * (0.8 * k[..., None])
    d = dst[cY0:cY1, cX0:cX1].astype(np.float32)
    dst[cY0:cY1, cX0:cX1] = (d * (1 - a) + reg * a).astype(np.uint8)


# ------------------------------------------------------------------------------------------- la dalle
def _dalle_pts(p, n=44):
    """(dessus, dessous) : contours monde (x, y) de la galette, déchiquetés, tournés de rot autour du centre"""
    r = rng(p.get('seed', 5))
    jit = 1.0 + 0.10 * (r.random(n) - 0.5) + 0.07 * np.sin(np.arange(n) * 2.7 + r.random() * 6)
    rx, fl, T = p['rx'], p.get('fl', 0.3), p.get('T', 12.0)
    ry = rx * fl
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    top = np.stack([rx * jit * np.cos(t), ry * jit * np.sin(t)], 1)
    bot = top + np.array([0.0, -T])
    a = math.radians(p.get('rot', 0.0)); c, s = math.cos(a), math.sin(a)
    R = np.array([[c, -s], [s, c]])
    o = np.array([p['x'], p['y']])
    return top @ R.T + o, bot @ R.T + o, t


@_fx.fx('s17_dalle')
def fx_dalle(dst, cam, age, dur, seed, p):
    al = p.get('alpha', 1.0)
    if al <= 0.01: return
    top, bot, t = _dalle_pts(p)
    S = lambda P: np.array([cam.w2s(x, y) for (x, y) in P], np.float32)
    st, sb = S(top), S(bot)
    up = np.sin(t) >= 0
    # silhouette : moitié haute du dessus + moitié basse du dessous
    sil = np.concatenate([st[up], sb[~up]], 0)
    sil = cv2.convexHull(sil.reshape(-1, 1, 2)).reshape(-1, 2).astype(np.float32)
    m, x0, y0 = poly_mask(sil, pad=4)
    if m is None: return
    h, w = m.shape
    side = np.empty((h, w, 3), np.uint8); side[:] = hexc('#4a3a6a')
    # carton ondulé du bord : rayures verticales
    xs = np.arange(w)
    k = max(3, int(cam.z * 1.6))
    side[:, (xs // k) % 2 == 0] = hexc('#5e4c82')
    _blend_layer(dst, side, m, x0, y0, al)
    face = p.get('face', 'dessus')
    fp = st if face == 'dessus' else sb
    mf, fx0, fy0 = poly_mask(fp, pad=4)
    if mf is not None:
        hh, ww = mf.shape
        lay = np.empty((hh, ww, 3), np.uint8)
        if face == 'dessus':
            lay[:] = hexc(p.get('tile', '#b8a6d2'))
            kk = max(4, int(cam.z * 5))
            yy, xx = np.mgrid[0:hh, 0:ww]
            lay[((xx + (yy // kk) * kk // 2) % kk == 0) | (yy % kk == 0)] = hexc('#9a88b8')
            # morceau du cadran (crème, liseré bordeaux) : disque centré hors de la galette
            dcx, dcy = cam.w2s(p['x'] + p['rx'] * 0.55, p['y'] + p['rx'] * p.get('fl', 0.3) * 0.25)
            R = p['rx'] * 0.85 * cam.z
            cv2.ellipse(lay, (int(dcx - fx0), int(dcy - fy0)), (int(R), int(R * p.get('fl', 0.3) * 1.1)), p.get('rot', 0.0), 0, 360,
                        hexc('#7a1e2e'), -1, cv2.LINE_AA)
            cv2.ellipse(lay, (int(dcx - fx0), int(dcy - fy0)), (int(R * 0.92), int(R * p.get('fl', 0.3) * 1.0)), p.get('rot', 0.0), 0, 360,
                        hexc('#f6ecda'), -1, cv2.LINE_AA)
            for i in range(12):                           # graduations
                aa = math.radians(i * 30 + p.get('rot', 0.0))
                ex = dcx - fx0 + math.cos(aa) * R * 0.86; ey = dcy - fy0 + math.sin(aa) * R * p.get('fl', 0.3) * 0.94
                cv2.circle(lay, (int(ex), int(ey)), max(2, int(cam.z * 0.8)), hexc('#2a2040'), -1, cv2.LINE_AA)
        else:
            lay[:] = hexc('#2e2446')
            kk = max(3, int(cam.z * 1.3))
            yy = np.arange(hh)
            lay[(yy // kk) % 3 == 0] = hexc('#43355f')
            # poutre + engrenage arrachés
            bx, by = cam.w2s(p['x'] - p['rx'] * 0.3, p['y'] - p.get('T', 12) - 2)
            cv2.rectangle(lay, (int(bx - fx0 - p['rx'] * cam.z * 0.5), int(by - fy0 - cam.z * 3)),
                          (int(bx - fx0 + p['rx'] * cam.z * 0.6), int(by - fy0 + cam.z * 3)), hexc('#5a2a1e'), -1)
            gx, gy = cam.w2s(p['x'] + p['rx'] * 0.35, p['y'] - p.get('T', 12) - 1)
            Rg = p['rx'] * 0.22 * cam.z
            for i in range(10):
                aa = i * math.pi / 5 + age * 0.05
                cv2.circle(lay, (int(gx - fx0 + math.cos(aa) * Rg), int(gy - fy0 + math.sin(aa) * Rg * 0.6)), max(2, int(Rg * 0.18)),
                           hexc('#c88a2a'), -1, cv2.LINE_AA)
            cv2.ellipse(lay, (int(gx - fx0), int(gy - fy0)), (int(Rg), int(Rg * 0.6)), 0, 0, 360, hexc('#c88a2a'), -1, cv2.LINE_AA)
            cv2.ellipse(lay, (int(gx - fx0), int(gy - fy0)), (int(Rg * 0.4), int(Rg * 0.24)), 0, 0, 360, hexc('#2e2446'), -1, cv2.LINE_AA)
        _blend_layer(dst, lay, mf, fx0, fy0, al)
    # contour crayon
    line_mask_draw(dst, [np.vstack([sil, sil[:1]])], hexc('#140c26'), width=max(2.0, cam.z * 0.5), alpha=0.9 * al, additive=False)
    # lévitation rouge : contour lumineux qui palpite + braises rouges qui montent
    g = p.get('glow', 0.0)
    if g > 0:
        pulse = 0.75 + 0.25 * math.sin(age * 0.7)
        line_mask_draw(dst, [np.vstack([sil, sil[:1]])], hexc('#ff2a1a'), width=max(3.0, cam.z * 1.3), alpha=0.9 * g * pulse, blur=max(2.0, cam.z * 1.2))
        line_mask_draw(dst, [np.vstack([sil, sil[:1]])], hexc('#ffb0a0'), width=max(1.5, cam.z * 0.4), alpha=0.8 * g * pulse)
        r = rng(seed)
        n = len(sil)
        for i in range(14):
            j = int(r.integers(0, n)); ph = r.random()
            ux, uy = sil[j]
            life = ((age * 0.04 + ph) % 1.0)
            glow(dst, ux + (r.random() - 0.5) * 6, uy - life * 60 * cam.z / 5, 5 + 4 * cam.z / 5, color=hexc('#ff3a20'), gain=0.8 * g * (1 - life))


# ------------------------------------------------------------------------------------------- la lévitation (rubans rouges)
@_fx.fx('s17_psy')
def fx_psy(dst, cam, age, dur, seed, p):
    a = p.get('alpha', 1.0) * min(1.0, (age + 1) / 4.0) * min(1.0, (dur - age) / 4.0)
    if a <= 0.01: return
    x1, y1 = cam.w2s(p['x1'], p['y1']); x2, y2 = cam.w2s(p['x2'], p['y2'])
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 4: return
    nx, ny = -(y2 - y1) / L, (x2 - x1) / L
    segs = []
    for k in range(p.get('n', 4)):
        u = np.linspace(0, 1, 40)
        amp = (18 + 10 * k) * (cam.z / 5) * np.sin(math.pi * u)
        ph = age * 0.35 + k * 1.7
        off = amp * np.sin(u * (5 + k) + ph)
        xs = x1 + (x2 - x1) * u + nx * off; ys = y1 + (y2 - y1) * u + ny * off
        segs.append(np.stack([xs, ys], 1))
    line_mask_draw(dst, segs, hexc('#ff2a1a'), width=max(3, cam.z * 0.9), alpha=0.85 * a, blur=max(2.0, cam.z * 0.8))
    line_mask_draw(dst, segs, hexc('#ffc0b0'), width=1.6, alpha=0.7 * a)
    glow(dst, x1, y1, 40 * cam.z / 5, color=hexc('#ff2a1a'), gain=0.9 * a)
    glow(dst, x2, y2, 60 * cam.z / 5, color=hexc('#ff2a1a'), gain=0.5 * a)


# ------------------------------------------------------------------------------------------- la fissure du torse
@_fx.fx('s17_fissure')
def fx_fissure(dst, cam, age, dur, seed, p):
    if p.get('cache'): return                     # perso hors champ (masqué) : pas de fissure flottante
    x, y = cam.w2s(p['x'], p['y'])
    rr = p.get('r', 9.0) * cam.z
    g = _ease((age + 1) / max(1.0, p.get('grow', 6)), 2)
    r = rng(p.get('seed', 17))
    segs = []
    for b in range(6):
        ang = b * math.pi / 3 + r.random() * 0.6
        px, py = x, y
        L = rr * (0.55 + 0.6 * r.random()) * g
        n = 4
        pts = [(px, py)]
        for i in range(n):
            ang += (r.random() - 0.5) * 1.1
            px += math.cos(ang) * L / n; py += math.sin(ang) * L / n
            pts.append((px, py))
            if i == 1 and r.random() < 0.6:                # petite branche
                a2 = ang + (0.8 if r.random() < 0.5 else -0.8)
                segs.append(np.array([(px, py), (px + math.cos(a2) * L * 0.3, py + math.sin(a2) * L * 0.3)], np.float32))
        segs.append(np.array(pts, np.float32))
    wk = max(2.0, cam.z * 0.55)
    line_mask_draw(dst, segs, (8, 4, 12), width=wk * 1.8, alpha=0.95, additive=False)
    hot = 0.75 + 0.25 * math.sin(age * 0.5)
    line_mask_draw(dst, segs, hexc('#ff8a2a'), width=wk * 0.9, alpha=0.9 * hot, blur=wk * 0.6)
    line_mask_draw(dst, segs, hexc('#fff2c0'), width=max(1.0, wk * 0.35), alpha=0.9 * hot)
    glow(dst, x, y, rr * 0.9, color=hexc('#ff6a1a'), gain=0.35 * hot * g)


# ------------------------------------------------------------------------------------------- la fenêtre « rôle Staff »
def ui_role(dst, f, p):
    """p: t, t_off (décalage du temps : 2e morceau après une coupe), dur, t_accepter (curseur posé sur [Accepter]), t_recul, t_clic (clic sur [Refuser]), voile, y (centre, fraction H)"""
    t = p['t'] + p.get('t_off', 0); dur = p.get('dur', 90) + p.get('t_off', 0)
    t_clic = p.get('t_clic', 60)
    t_ferme = t_clic + 6
    k_in = _ease((t + 1) / 5.0)
    k = min(k_in, max(0.0, (dur - t) / 3.0)) if t < t_ferme else 1.0
    if t >= t_ferme: k = min(k, max(0.0, 1.0 - (t - t_ferme) / 5.0))
    if k <= 0.01: return
    v = p.get('voile', 0.35) * k
    if v > 0: dst[:] = (dst.astype(np.float32) * (1 - v)).astype(np.uint8)
    bw, bh = 1000.0, 400.0
    sc = p.get('scale', 1.0)
    bw *= sc; bh *= sc
    x0 = p.get('x', W / 2) - bw / 2
    y0 = H * p.get('y', 0.42) - bh / 2 + (1 - k_in) * 30
    if t >= t_ferme:                                     # elle se brise : glitch horizontal
        x0 += (rng(f).random() - 0.5) * 60 * (t - t_ferme)
    x1, y1 = x0 + bw, y0 + bh
    _ui.fill_poly(dst, _ui.rrect(x0 + 8, y0 + 12, x1 + 8, y1 + 12, 20), (0, 0, 0), 0.45 * k)
    _ui.fill_poly(dst, _ui.rrect(x0, y0, x1, y1, 20), hexc('#313338'), 0.98 * k)
    fy = y1 - 116 * sc
    _ui.fill_poly(dst, _ui.rrect(x0, fy, x1, y1, 20), hexc('#2b2d31'), k)
    _ui.fill_poly(dst, np.array([(x0, fy), (x1, fy), (x1, fy + 24), (x0, fy + 24)], np.float32), hexc('#2b2d31'), k)
    pad = 44 * sc
    _ui.put_text(dst, 'Nouveau rôle', x0 + pad, y0 + 40 * sc, 'montbold', int(44 * sc), '#f2f3f5', alpha=k)
    d = int(100 * sc); tx = x0 + pad; ty = y0 + 118 * sc
    _ui.cv2_disc(dst, tx + d / 2, ty + d / 2, d / 2 + 5, hexc('#ff2a1a'), k)
    _ui.over_pm(dst, _ui.avatar_pm('metallix', d, '#1e1f22'), int(tx), int(ty), k)
    tx += d + 30 * sc
    _ui.put_text(dst, 'Metallix veut vous attribuer', tx, ty + 4 * sc, 'mont', int(38 * sc), '#dbdee1', alpha=k)
    _ui.put_text(dst, 'le rôle', tx, ty + 58 * sc, 'mont', int(38 * sc), '#dbdee1', alpha=k)
    _ui.role_pill(dst, tx + _ui.text_w('le rôle ', 'mont', int(38 * sc)) + 8, ty + 60 * sc, 'staff', int(36 * sc), k)
    # boutons
    bh_ = 76.0 * sc
    by0 = fy + (116 * sc - bh_) / 2
    cw = 250.0 * sc
    ax1 = x1 - pad; ax0 = ax1 - cw                          # [Accepter] à droite (vert)
    rx1 = ax0 - 24 * sc; rx0 = rx1 - cw                     # [Refuser] à gauche
    t_acc = p.get('t_accepter', 22); t_rec = p.get('t_recul', t_acc + 30)
    hover_acc = t_acc <= t < t_rec
    clic = 0 <= t - t_clic < 5
    hover_ref = t >= t_clic - 8
    _ui.fill_poly(dst, _ui.rrect(ax0, by0, ax1, by0 + bh_, 12), hexc('#2d9d56' if hover_acc else '#248046'), k)
    _ui.put_text(dst, 'Accepter', (ax0 + ax1) / 2, by0 + bh_ / 2, 'montbold', int(36 * sc), '#ffffff', anchor='cm', alpha=k)
    colr = '#a12828' if clic else ('#da373c' if hover_ref else '#4e5058')
    _ui.fill_poly(dst, _ui.rrect(rx0, by0, rx1, by0 + bh_, 12), hexc(colr), k)
    _ui.put_text(dst, 'Refuser', (rx0 + rx1) / 2, by0 + bh_ / 2, 'montbold', int(36 * sc), '#ffffff', anchor='cm', alpha=k)
    if 0 <= t - t_clic < 9:
        u = (t - t_clic) / 9.0
        _ui.cv2_circle(dst, (rx0 + rx1) / 2 + 20, by0 + bh_ / 2 + 10, 20 + 70 * u, (255, 255, 255), 4, 0.6 * (1 - u) * k)
    # curseur
    src = (W * 0.88, H * 0.95)
    acc = ((ax0 + ax1) / 2 + 24, by0 + bh_ / 2 + 8)
    back = ((ax0 + ax1) / 2 + 60, by0 + bh_ + 70 * sc)
    ref = ((rx0 + rx1) / 2 + 20, by0 + bh_ / 2 + 10)
    t_dep = max(4, t_acc - 14)
    if t < t_dep - 2: return
    if t < t_acc:
        u = _ease((t - t_dep) / max(1.0, t_acc - t_dep), 3); a_, b_ = src, acc
    elif t < t_rec:                                         # posé sur [Accepter] : il tremble (il hésite)
        u = 1.0; a_, b_ = acc, acc
    elif t < t_rec + 10:
        u = _ease((t - t_rec) / 10.0, 2); a_, b_ = acc, back
    else:
        u = _ease((t - t_rec - 10) / max(1.0, t_clic - 2 - t_rec - 10), 3); a_, b_ = back, ref
    px = a_[0] + (b_[0] - a_[0]) * u; py = a_[1] + (b_[1] - a_[1]) * u
    if t_acc <= t < t_rec:
        rr = rng(f * 7 + 3)
        px += (rr.random() - 0.5) * 5; py += (rr.random() - 0.5) * 4
    sc_c = (0.86 if clic and t - t_clic < 3 else 1.0) * sc
    P = _POINTEUR * sc_c + np.array([px, py], np.float32)
    gfx.fill_poly(dst, P + np.array([3, 4], np.float32), (0, 0, 0), 0.35 * k)
    gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], (0, 0, 0), width=5, alpha=k, additive=False)
    gfx.fill_poly(dst, P, (255, 255, 255), k)


_ui.UI['s17_role'] = ui_role


# ------------------------------------------------------------------------------------------- la dalle, en perspective du toit
def _proj_sol(cam, variant, pts, y=0.0, tilt=0.0, xc=0.0, seed=0, jit=0.0):
    """points du sol (x, profondeur) -> écran (projection du décor, render.depth_cam), soulevés de y (+ tilt * (x - xc))"""
    from . import render
    bg = dict(kind='world', variant=variant)
    out = []
    r = rng(seed)
    for (x, d) in pts:
        c2, _ = render.depth_cam(cam, d, bg)
        out.append(c2.w2s(x + (r.random() - 0.5) * jit, y + tilt * (x - xc)))
    return np.array(out, np.float32)


def _subdiv(pts, k=3):
    out = []
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        for j in range(k):
            u = j / k
            out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    return out


@_fx.fx('s17_dalle_toit')
def fx_dalle_toit(dst, cam, age, dur, seed, p):
    """la dalle (contour dt.TROU, au sol) vue avec la caméra du toit : p : pts [(x, d)], variant (décor non arraché), y (levée),
    T (épaisseur), tilt, glow (contour rouge), fissures (0..1 : seulement le contour fissuré qui rougeoie, dalle encore au sol),
    alpha"""
    al = p.get('alpha', 1.0)
    pts = _subdiv(p['pts'], 3)
    var = p['variant']; y = p.get('y', 0.0); T = p.get('T', 14.0); tilt = p.get('tilt', 0.0)
    xs = [q[0] for q in pts]; xc = (min(xs) + max(xs)) / 2
    g = p.get('glow', 0.0)
    if p.get('fissures', 0.0) > 0 and y <= 0.01:
        st = _proj_sol(cam, var, pts, 0.0, 0.0, xc, seed=3, jit=3.0)
        k = p['fissures']
        line_mask_draw(dst, [np.vstack([st, st[:1]])], (8, 4, 14), width=max(2.0, cam.z * 0.7), alpha=0.9 * k, additive=False)
        pulse = 0.7 + 0.3 * math.sin(age * 0.8)
        line_mask_draw(dst, [np.vstack([st, st[:1]])], hexc('#ff2a1a'), width=max(3.0, cam.z * 1.4), alpha=0.9 * k * pulse, blur=max(2.0, cam.z))
        line_mask_draw(dst, [np.vstack([st, st[:1]])], hexc('#ffd0c0'), width=max(1.2, cam.z * 0.3), alpha=0.8 * k * pulse)
        return
    st = _proj_sol(cam, var, pts, y, tilt, xc)
    sb = _proj_sol(cam, var, pts, y - T, tilt, xc)
    sil = cv2.convexHull(np.concatenate([st, sb], 0).reshape(-1, 1, 2)).reshape(-1, 2).astype(np.float32)
    m, x0, y0 = poly_mask(sil, pad=4)
    if m is None: return
    h, w = m.shape
    side = np.empty((h, w, 3), np.uint8); side[:] = hexc('#4a3a6a')
    kk = max(3, int(cam.z * 1.4))
    side[:, (np.arange(w) // kk) % 2 == 0] = hexc('#5e4c82')
    _blend_layer(dst, side, m, x0, y0, al)
    mt, tx0, ty0 = poly_mask(st, pad=4)
    if mt is not None:
        hh, ww = mt.shape
        lay = np.empty((hh, ww, 3), np.uint8); lay[:] = hexc('#bcaad6')
        kt = max(4, int(cam.z * 6))
        yy, xx = np.mgrid[0:hh, 0:ww]
        lay[((xx + ((yy // kt) % 2) * kt // 2) % kt == 0) | (yy % kt == 0)] = hexc('#9886b8')
        # le cadran (crème, anneau bordeaux) : cercle de rayon R au centre (0, cv), projeté à la même levée
        for (R_, col) in ((186.0, '#a2405c'), (176.0, '#742c46'), (172.0, '#fff6e4')):
            circ = [(math.cos(a) * R_, 78.0 + math.sin(a) * R_) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
            sc_ = _proj_sol(cam, var, circ, y, tilt, xc) - np.array([tx0, ty0], np.float32)
            cv2.fillPoly(lay, [np.round(sc_ * 16).astype(np.int32)], hexc(col), lineType=cv2.LINE_AA, shift=4)
        for i in range(60):                               # graduations
            a = i * math.pi / 30
            l0 = 172 * (0.83 if i % 5 == 0 else 0.90)
            seg = [(math.sin(a) * l0, 78 + math.cos(a) * l0), (math.sin(a) * 165, 78 + math.cos(a) * 165)]
            sc_ = _proj_sol(cam, var, seg, y, tilt, xc) - np.array([tx0, ty0], np.float32)
            cv2.line(lay, tuple(np.round(sc_[0]).astype(int)), tuple(np.round(sc_[1]).astype(int)), (60, 30, 40), max(1, int(cam.z * 0.5)), cv2.LINE_AA)
        _blend_layer(dst, lay, mt, tx0, ty0, al)
    line_mask_draw(dst, [np.vstack([sil, sil[:1]])], hexc('#140c26'), width=max(2.0, cam.z * 0.5), alpha=0.9 * al, additive=False)
    if g > 0:
        pulse = 0.75 + 0.25 * math.sin(age * 0.7)
        line_mask_draw(dst, [np.vstack([sil, sil[:1]])], hexc('#ff2a1a'), width=max(3.0, cam.z * 1.3), alpha=0.9 * g * pulse, blur=max(2.0, cam.z * 1.2))
        line_mask_draw(dst, [np.vstack([sil, sil[:1]])], hexc('#ffb0a0'), width=max(1.5, cam.z * 0.4), alpha=0.8 * g * pulse)
