"""Effets propres à la SCÈNE 9 « Le jour où tout a commencé » (scenes/s09_flashback.py) — ajoutés au moteur SANS modifier ses
fichiers : ils s'enregistrent dans fx.FX et ui.UI à l'import (le rendu par morceaux part d'un fork : les processus en héritent).

  ui 's09_transfert'  fenêtre « Transférer la propriété » façon messagerie (thème sombre, sans logo) : avatar de la cible,
                      « Transférer la propriété à <nom> ? », « Cette action est irréversible. » en rouge, [Annuler] [Confirmer] ;
                      le curseur glisse jusqu'à [Confirmer] et clique (bouton enfoncé, petite onde), puis la fenêtre se ferme.
                      Réutilisable à la scène 14 (cible='l'application Metallix (autorisée par Sasaki)', avatar=None, t_clic=…).
  fx 's09_craie'      ce qui écrit le tableau de #bienvenue (di.tableau) : l'ÉCLAIR vert du doigt d'Hanane (mode 'eclair') ou la
                      craie qui flotte dans une lueur cyan, la psychokinésie d'Ink (mode 'psy') ; la tête d'écriture suit le
                      texte lettre à lettre, projetée avec la caméra du décor (le tableau est au fond, d = 160).
  fx 's09_halo'       halo orange derrière la victime d'un coup lourd (ref_combat §2.3 : ~2 H, 3-6 images).
  craie_segments(texte, taille) -> segments des lignes du tableau (pour 's09_craie').
Couleurs des paramètres : BGR (comme le reste du moteur) sauf les '#rrggbb'."""
import math
import numpy as np
import cv2
from . import fx as _fx, ui as _ui, gfx
from . import decor_interieurs as di
from .gfx import W, H, hexc


def _ease(u, p=3):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** p


# ------------------------------------------------------------------------------------------- tableau : tête d'écriture
def craie_segments(texte, taille=None, police='Bangers-Regular.ttf', vue='bienvenue'):
    """[(x0, x1, y, nch)] en px monde (au plan du tableau) : une entrée par ligne, dans l'ordre d'écriture de di.tableau"""
    B = di.TABLEAUX[vue]
    t = di._tab_tex(vue, texte, taille, '#f4f2ea', police)
    k = t['k']
    out = []
    for (Y0, Y1, X0, X1, nch) in t['spans']:
        out.append((B['x0'] + X0 / k, B['x0'] + X1 / k, B['y1'] - (Y0 + Y1) / 2.0 / k, int(nch)))
    return out


def _tete(p, age):
    """position monde (x, y) de la tête d'écriture à l'âge age, ou None (pas encore / fini)"""
    n = max(1, int(p.get('duree', 1)))
    u = (age - p.get('debut', 0)) / float(n)
    if u < 0 or u > 1.0: return None
    segs = p['segs']
    tot = sum(s[3] for s in segs) or 1
    left = u * tot
    for (x0, x1, y, nch) in segs:
        if nch <= 0: continue
        if left <= nch:
            return x0 + (x1 - x0) * (left / nch), y
        left -= nch
    x0, x1, y, _ = [s for s in segs if s[3] > 0][-1]
    return x1, y


def fx_craie(dst, cam, age, dur, seed, p):
    """p: segs (craie_segments), debut, duree (comme di.tableau), mode 'eclair' | 'psy', doigt=(x, y) monde au plan d = 0
    (mode 'eclair'), vue ('bienvenue')"""
    hd = _tete(p, age)
    if hd is None: return
    vue = p.get('vue', 'bienvenue')
    B = di.TABLEAUX[vue]
    P, R = di._proj_fx(cam, vue)
    X, Y, s = di._pt(P, R, hd[0], hd[1] - 4.0, B['d'] - 0.5)
    r = gfx.rng(seed * 13 + age * 7)
    if p.get('mode', 'eclair') == 'psy':
        # craie qui flotte (petit bâton blanc incliné) dans une lueur cyan
        rad = max(6.0, 3.2 * s)
        gfx.glow(dst, X, Y, rad * 3.2, rad * 3.2, color=(255, 225, 90), gain=0.55)
        gfx.glow(dst, X, Y, rad * 1.2, rad * 1.2, color=(255, 250, 200), gain=0.6)
        a = math.radians(-35 + 12 * math.sin(age * 0.6))
        L = max(8.0, 2.6 * s)
        pts = np.array([(X + math.cos(a) * L - math.sin(a) * L * 0.18, Y + math.sin(a) * L + math.cos(a) * L * 0.18),
                        (X + math.cos(a) * L + math.sin(a) * L * 0.18, Y + math.sin(a) * L - math.cos(a) * L * 0.18),
                        (X - math.cos(a) * L * 0.2 + math.sin(a) * L * 0.18, Y - math.sin(a) * L * 0.2 - math.cos(a) * L * 0.18),
                        (X - math.cos(a) * L * 0.2 - math.sin(a) * L * 0.18, Y - math.sin(a) * L * 0.2 + math.cos(a) * L * 0.18)], np.float32)
        gfx.fill_poly(dst, pts, (240, 248, 250), 1.0)
        for i in range(5):                                   # grains cyan qui montent
            ph = r.random() * 6.28
            gx = X + math.cos(ph) * rad * (1.2 + r.random() * 1.6)
            gy = Y + math.sin(ph) * rad * (1.0 + r.random()) - (age % 6) * 0.8
            gfx.glow(dst, gx, gy, 3.5, 3.5, color=(255, 235, 120), gain=0.8)
        return
    # ÉCLAIR vert du doigt d'Hanane jusqu'à la tête d'écriture (scintille : nouveau tracé toutes les 2 images)
    fx_, fy_ = p['doigt']
    F = cam.w2s(fx_, fy_)
    x0, y0 = float(F[0]), float(F[1])
    rb = gfx.rng(seed * 31 + (age // 2) * 101)
    n = 9
    dx, dy = X - x0, Y - y0
    ln = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / ln, dx / ln
    pts = []
    for i in range(n + 1):
        t = i / n
        off = 0.0 if i in (0, n) else (rb.random() - 0.5) * ln * 0.10 * math.sin(math.pi * t) * 2
        pts.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
    pts = np.array(pts, np.float32)
    w = max(2.0, 0.35 * s)
    gfx.line_mask_draw(dst, [pts], (70, 235, 110), width=w * 5, alpha=0.45, blur=w * 2.5)
    gfx.line_mask_draw(dst, [pts], (215, 255, 225), width=w * 1.4, alpha=1.0)
    # petite branche
    k = 3 + int(rb.random() * 4)
    bx, by = pts[k]
    br = np.array([(bx, by), (bx + nx * ln * 0.06 + dx * 0.05, by + ny * ln * 0.06 + dy * 0.05),
                   (bx + nx * ln * 0.03 + dx * 0.10, by + ny * ln * 0.10 + dy * 0.10)], np.float32)
    gfx.line_mask_draw(dst, [br], (180, 255, 200), width=w, alpha=0.8)
    gfx.glow(dst, X, Y, 9 + 2.2 * s, 9 + 2.2 * s, color=(120, 255, 150), gain=0.75)
    gfx.glow(dst, x0, y0, 6 + 1.5 * s, 6 + 1.5 * s, color=(150, 255, 170), gain=0.7)
    for i in range(4):                                       # étincelles sur le tableau
        a = rb.random() * 6.28; d = (2 + rb.random() * 6) * max(1.0, s * 0.6)
        gfx.glow(dst, X + math.cos(a) * d, Y + math.sin(a) * d, 2.5, 2.5, color=(210, 255, 220), gain=0.9)


# ------------------------------------------------------------------------------------------- halo orange (coup lourd)
def fx_halo(dst, cam, age, dur, seed, p):
    """p: x, y (monde, centre de la victime), r (monde) ; s'éteint sur la durée"""
    X, Y = cam.w2s(p['x'], p['y'])
    s = cam.z
    rr = p.get('r', 30.0) * s
    k = (1 - age / max(1.0, dur)) ** 1.5
    gfx.glow(dst, X, Y, rr * 1.3, rr * 1.15, color=(29, 80, 221), gain=0.55 * k)       # #dd501d
    gfx.glow(dst, X, Y, rr * 0.9, rr * 0.8, color=(65, 201, 235), gain=0.65 * k)        # #ebc941
    gfx.glow(dst, X, Y, rr * 0.45, rr * 0.4, color=(148, 224, 234), gain=0.7 * k)       # #eae094


# ------------------------------------------------------------------------------------------- fenêtre « Transférer la propriété »
_POINTEUR = np.array([(0, 0), (0, 46), (11, 35), (19, 54), (27, 50), (19, 32), (34, 32)], np.float32)


def ui_transfert(dst, f, p):
    """p: t, dur, cible ('Evan'), avatar ('evan' | None), t_clic (image de clic, relative), t_ferme (relative ; défaut
    t_clic + 10), voile (assombrissement derrière, 0..1), titre, texte (remplace la question), avert (texte rouge)"""
    t = p['t']; dur = p.get('dur', 90)
    t_clic = p.get('t_clic', 50)
    t_ferme = p.get('t_ferme', t_clic + 10)
    k_in = _ease((t + 1) / 6.0)
    k_out = 1.0 - _ease((t - t_ferme) / 6.0) if t >= t_ferme else 1.0
    k = min(k_in, k_out, max(0.0, (dur - t) / 3.0))
    if k <= 0.01: return
    # voile derrière la fenêtre
    v = p.get('voile', 0.45) * k
    if v > 0:
        dst[:] = (dst.astype(np.float32) * (1 - v)).astype(np.uint8)
    bw, bh = 940.0, 430.0
    x0 = W / 2 - bw / 2
    y0 = H * 0.44 - bh / 2 + (1 - k) * 26
    x1, y1 = x0 + bw, y0 + bh
    _ui.fill_poly(dst, _ui.rrect(x0 + 8, y0 + 12, x1 + 8, y1 + 12, 20), (0, 0, 0), 0.45 * k)
    _ui.fill_poly(dst, _ui.rrect(x0, y0, x1, y1, 20), hexc('#313338'), 0.98 * k)
    fy = y1 - 118                                                     # bande des boutons
    _ui.fill_poly(dst, _ui.rrect(x0, fy, x1, y1, 20), hexc('#2b2d31'), k)
    _ui.fill_poly(dst, np.array([(x0, fy), (x1, fy), (x1, fy + 24), (x0, fy + 24)], np.float32), hexc('#2b2d31'), k)
    pad = 44
    _ui.put_text(dst, p.get('titre', 'Transférer la propriété'), x0 + pad, y0 + 42, 'montbold', 46, '#f2f3f5', alpha=k)
    av = p.get('avatar', 'evan')
    tx = x0 + pad
    ty = y0 + 140
    if av:
        d = 104
        _ui.cv2_disc(dst, tx + d / 2, ty + d / 2 - 6, d / 2 + 5, hexc(_ui.ROLES['proprietaire'][1]), k)
        _ui.over_pm(dst, _ui.avatar_pm(av, d, '#1e1f22'), int(tx), int(ty - 6), k)
        tx += d + 30
    maxw = x1 - pad - tx
    q = p.get('texte') or f"Transférer la propriété à {p.get('cible', 'Evan')} ?"
    lines = _ui.wrap(q, 'mont', 38, maxw)[:2]
    yy = ty + (6 if len(lines) == 1 else -14)
    for ln in lines:
        _ui.put_text(dst, ln, tx, yy, 'mont', 38, '#dbdee1', alpha=k)
        yy += 50
    _ui.put_text(dst, p.get('avert', 'Cette action est irréversible.'), tx, yy + 8, 'montbold', 34, '#f23f43', alpha=k)
    # boutons
    bh_ = 76.0
    by0 = fy + (118 - bh_) / 2
    cw = 260.0
    cx1 = x1 - pad; cx0 = cx1 - cw
    clic = 0 <= t - t_clic < 5
    col = '#a12828' if clic else '#da373c'
    _ui.fill_poly(dst, _ui.rrect(cx0, by0, cx1, by0 + bh_, 12), hexc(col), k)
    _ui.put_text(dst, 'Confirmer', (cx0 + cx1) / 2, by0 + bh_ / 2, 'montbold', 36, '#ffffff', anchor='cm', alpha=k)
    ax1 = cx0 - 26; ax0 = ax1 - 220
    _ui.put_text(dst, 'Annuler', (ax0 + ax1) / 2, by0 + bh_ / 2, 'mont', 36, '#dbdee1', anchor='cm', alpha=k)
    if 0 <= t - t_clic < 9:                                           # petite onde au clic
        u = (t - t_clic) / 9.0
        _ui.cv2_circle(dst, (cx0 + cx1) / 2 + 30, by0 + bh_ / 2 + 10, 20 + 70 * u, (255, 255, 255), 4, 0.6 * (1 - u) * k)
    # curseur : arrive de la droite, ralentit, se pose sur [Confirmer] (clic à t_clic)
    t_dep = p.get('t_curseur', max(8, t_clic - 24))
    tgt = ((cx0 + cx1) / 2 + 30, by0 + bh_ / 2 + 10)
    src = (W * 0.86, H * 0.93)
    u = _ease((t - t_dep) / max(1.0, t_clic - 2 - t_dep), 3)
    px = src[0] + (tgt[0] - src[0]) * u
    py = src[1] + (tgt[1] - src[1]) * u
    if t >= t_dep - 2:
        sc = 0.86 if clic and t - t_clic < 3 else 1.0
        P = _POINTEUR * sc + np.array([px, py], np.float32)
        gfx.fill_poly(dst, P + np.array([3, 4], np.float32), (0, 0, 0), 0.35 * k)
        gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], (0, 0, 0), width=5, alpha=k, additive=False)
        gfx.fill_poly(dst, P, (255, 255, 255), k)


_ui.UI['s09_transfert'] = ui_transfert
_fx.FX['s09_craie'] = fx_craie
_fx.FX['s09_halo'] = fx_halo
