"""Effets propres à la SCÈNE 3 « Le best-of » (scenes/s03_best_of.py) — ajoutés au moteur SANS modifier ses fichiers :
ils s'enregistrent dans fx.FX et ui.UI à l'import (le rendu par morceaux part d'un fork : les processus les héritent).

  ui 's03_etiquette'  étiquette de présentation façon messagerie (avatar rond, NOM dans la couleur du rôle, pastille de rôle,
                      statut perso en gris) qui glisse depuis le bord à la première apparition d'un perso
  ui 's03_tel'        insert du téléphone de Sasaki : 'nitro' (le message piégé « Nitro gratuit… ») ou 'auth' (la fenêtre
                      « Metallix souhaite : Administrateur [Annuler] [Autoriser] », le doigt ganté qui appuie) ; zoom = très
                      gros plan sur le bouton ; tout est dessiné à l'échelle (textes nets à tout zoom)
  fx 's03_reflet'     la fenêtre rouge qui se reflète dans les yeux de Sasaki + lueur rouge de l'écran sur son visage
  fx 's03_pnj'        PNJ en silhouette de papier découpé (aplat pastel, liseré blanc d'autocollant, trait de crayon) avec une
                      pastille de pseudo ; posé à une profondeur d (flou de profondeur du décor) ; petit sautillement (rire)
  cartes_tele()       images de la télé (intro du best-of, carte d'Ashura, carte d'Erzo « 00:04 », carte d'Evan)
Couleurs des paramètres : BGR (comme le reste du moteur) sauf les '#rrggbb'."""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from . import fx as _fx, ui as _ui, gfx, paths
from .gfx import W, H, hexc

WORK = os.path.join(paths.ROOT, 'work', 's03')
FONTS = os.path.join(paths.ROOT, 'assets', 'fonts')


def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


# ------------------------------------------------------------------------------------------- étiquette de présentation
def ui_etiquette(dst, f, p):
    """p: who, role (clé de ui.ROLES), statut (texte gris), side ('l' | 'r'), y (fraction de H, haut de la carte), t, dur"""
    t = p['t']; dur = p.get('dur', 70)
    k_in = _ease((t + 1) / 6.0)
    k_out = _ease((dur - t) / 5.0)
    k = min(k_in, k_out)
    if k <= 0.01: return
    who = p['who']
    role = p.get('role') or _ui.role_of(who)
    rname, rcol = _ui.ROLES.get(role, ('Membre', '#99aab5'))
    name = _ui.SUB.get(who, (who.capitalize(),))[0]
    statut = p.get('statut', '')
    s = p.get('scale', 1.0)
    av = int(112 * s); pad = 22 * s
    nsz = int(64 * s); ssz = int(36 * s); psz = int(26 * s)
    wn = _ui.text_w(name, 'mont', nsz)
    wpill = _ui.text_w(rname.upper(), 'montbold', psz) + psz * 2.6
    ws = _ui.text_w(statut, 'monts', ssz) if statut else 0
    w = av + 3 * pad + max(wn + 18 * s + wpill, ws) + pad * 0.5
    h = av + 2 * pad
    side = p.get('side', 'r')
    y0 = H * p.get('y', 0.075)
    if side == 'r':
        x1 = W * 0.955 + (1 - k) * (w + 120); x0 = x1 - w
    else:
        x0 = W * 0.045 - (1 - k) * (w + 120); x1 = x0 + w
    _ui.fill_poly(dst, _ui.rrect(x0 + 7, y0 + 9, x1 + 7, y0 + h + 9, 22 * s), (0, 0, 0), 0.38 * k)
    _ui.fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + h, 22 * s), hexc(_ui.KIT['card']), 0.96 * k)
    _ui.fill_poly(dst, _ui.rrect(x0, y0, x0 + 10 * s, y0 + h, 5 * s), hexc(rcol), k)
    ax, ay = x0 + pad + 8 * s, y0 + pad
    _ui.cv2_disc(dst, ax + av / 2, ay + av / 2, av / 2 + 5 * s, hexc(rcol), k)
    gfx.over_pm(dst, _ui.avatar_pm(who, av, _ui.KIT['card2']), int(ax), int(ay), k)
    # pastille « en ligne » verte
    _ui.cv2_disc(dst, ax + av * 0.86, ay + av * 0.86, 15 * s, hexc(_ui.KIT['card']), k)
    _ui.cv2_disc(dst, ax + av * 0.86, ay + av * 0.86, 10 * s, hexc(_ui.KIT['green']), k)
    tx = ax + av + pad
    ty = y0 + pad + (4 * s if statut else (h - 2 * pad - nsz) / 2)
    _ui.put_text(dst, name, tx, ty - 6 * s, 'mont', nsz, rcol, alpha=k)
    _ui.role_pill(dst, tx + wn + 18 * s, ty + nsz * 0.22, role, psz, k)
    if statut:
        _ui.put_text(dst, statut, tx, ty + nsz * 1.08, 'monts', ssz, _ui.KIT['muted'], alpha=k)


# ------------------------------------------------------------------------------------------- le téléphone de Sasaki
PH_W, PH_H = 600.0, 1010.0            # téléphone (px à zoom 1)


def _gift(dst, T, s, x, y, r, al):
    """petite icône de cadeau (boîte + ruban) centrée en (x, y) dans les coordonnées du téléphone"""
    X, Y = T(x, y)
    rr = r * s
    _ui.fill_poly(dst, _ui.rrect(X - rr, Y - rr * 0.55, X + rr, Y + rr, rr * 0.15), hexc('#e84a5f'), al)
    _ui.fill_poly(dst, _ui.rrect(X - rr * 1.12, Y - rr * 0.85, X + rr * 1.12, Y - rr * 0.35, rr * 0.12), hexc('#ff6b81'), al)
    _ui.fill_poly(dst, _ui.rrect(X - rr * 0.16, Y - rr * 0.85, X + rr * 0.16, Y + rr, 2), hexc('#ffd166'), al)
    for sg in (-1, 1):
        _ui.fill_poly(dst, np.array([(X, Y - rr * 0.85), (X + sg * rr * 0.75, Y - rr * 1.35), (X + sg * rr * 0.45, Y - rr * 0.8)], np.float32),
                      hexc('#ffd166'), al)


def _check(dst, X, Y, r, col, al, width=6.0):
    pts = np.array([(X - r, Y), (X - r * 0.3, Y + r * 0.7), (X + r, Y - r * 0.8)], np.float32)
    gfx.line_mask_draw(dst, [pts], hexc(col), width=width, alpha=al, additive=False)


def _finger(dst, X, Y, s, al, ang=-28.0):
    """doigt GANTÉ (blanc, contour noir) dont le bout est en (X, Y), venant du bas à droite ; s = échelle"""
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def rot(px, py):
        return (X + c * px - sn * py, Y + sn * px + c * py)
    fw = 46 * s; fl = 300 * s
    finger = [rot(px, py) for (px, py) in
              [(-fw / 2, fw * 0.45), (-fw * 0.42, fw * 0.12), (-fw * 0.25, -fw * 0.02), (0, -fw * 0.06), (fw * 0.25, -fw * 0.02),
               (fw * 0.42, fw * 0.12), (fw / 2, fw * 0.45), (fw / 2, fl), (-fw / 2, fl)]]
    palm = [rot(px, py) for (px, py) in [(-fw * 0.7, fl * 0.62), (fw * 2.4, fl * 0.55), (fw * 2.8, fl * 1.4), (-fw * 0.9, fl * 1.4)]]
    for poly, col in ((palm, '#f4f4f0'), (finger, '#ffffff')):
        P = np.array(poly, np.float32)
        gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], (16, 16, 16), width=9 * s, alpha=al, additive=False)
        _ui.fill_poly(dst, P, hexc(col), al)
    # plis du gant + ombre douce
    for k_ in (0.42, 0.56):
        a_, b_ = rot(-fw * 0.32, fl * k_), rot(fw * 0.32, fl * k_)
        gfx.line_mask_draw(dst, [np.array([a_, b_], np.float32)], (150, 150, 160), width=4 * s, alpha=al, additive=False)
    a_, b_ = rot(fw * 0.25, fw * 0.5), rot(fw * 0.25, fl * 0.9)
    gfx.line_mask_draw(dst, [np.array([a_, b_], np.float32)], (210, 205, 215), width=7 * s, alpha=al * 0.8, additive=False)


def ui_tel(dst, f, p):
    """p: mode ('nitro' | 'auth'), t, dur, zoom (1 = téléphone entier), foc=(fx, fy) point du téléphone (0..PH) mis au centre
    quand zoom > 1, voile (assombrissement du fond), doigt=(t_entree, t_clic) pour 'auth', drift (px/image de dérive)"""
    t = p['t']
    z = p.get('zoom', 1.0) * (1.0 + p.get('pousse', 0.0) * t)
    foc = p.get('foc', (PH_W / 2, PH_H / 2))
    cx = W / 2 + p.get('dx', 0.0); cy = H / 2 + p.get('dy', 0.0)

    def T(x, y):
        return (cx + (x - foc[0]) * z, cy + (y - foc[1]) * z)
    s = z
    al = 1.0
    vo = p.get('voile', 0.72)
    if vo > 0:
        ov = np.zeros_like(dst); cv2.addWeighted(dst, 1 - vo, ov, vo, 0, dst=dst)
    # coque + écran
    x0, y0 = T(0, 0); x1, y1 = T(PH_W, PH_H)
    _ui.fill_poly(dst, _ui.rrect(x0 + 14 * s, y0 + 18 * s, x1 + 14 * s, y1 + 18 * s, 70 * s), (0, 0, 0), 0.45)
    _ui.fill_poly(dst, _ui.rrect(x0, y0, x1, y1, 70 * s), hexc('#f0b030'), al)              # coque jaune (Sasaki)
    _ui.fill_poly(dst, _ui.rrect(x0 + 6 * s, y0 + 6 * s, x1 - 6 * s, y1 - 6 * s, 64 * s), hexc('#1b1b1f'), al)
    sx0, sy0 = T(24, 24); sx1, sy1 = T(PH_W - 24, PH_H - 24)
    _ui.fill_poly(dst, _ui.rrect(sx0, sy0, sx1, sy1, 48 * s), hexc(_ui.KIT['bg']), al)
    # encoche + barre d'état
    nx0, ny0 = T(PH_W / 2 - 70, 34); nx1, ny1 = T(PH_W / 2 + 70, 62)
    _ui.fill_poly(dst, _ui.rrect(nx0, ny0, nx1, ny1, 14 * s), (8, 8, 10), al)
    X, Y = T(62, 48); _ui.put_text(dst, '21:47', X, Y, 'montbold', int(28 * s), '#ffffff', anchor='lm', alpha=al)
    bx0, by0 = T(PH_W - 112, 38); bx1, by1 = T(PH_W - 64, 58)
    _ui.fill_poly(dst, _ui.rrect(bx0, by0, bx1, by1, 5 * s), hexc('#ffffff'), al)
    bx2, _ = T(PH_W - 74, 0)
    _ui.fill_poly(dst, _ui.rrect(bx0 + 3 * s, by0 + 3 * s, bx2, by1 - 3 * s, 3 * s), hexc(_ui.KIT['green']), al)
    # en-tête « messages privés »
    hx, hy = T(48, 112)
    _ui.put_text(dst, 'Messages privés', hx, hy, 'mont', int(38 * s), '#ffffff', anchor='lm', alpha=al)
    lx0, ly0 = T(24, 150); lx1, _ = T(PH_W - 24, 150)
    gfx.line_mask_draw(dst, [np.array([(lx0, ly0), (lx1, ly0)], np.float32)], (60, 60, 64), width=max(1.0, 2 * s), alpha=al, additive=False)
    # le message piégé
    mx, my = 48, 190
    ax_, ay_ = T(mx, my)
    _ui.cv2_disc(dst, ax_ + 38 * s, ay_ + 38 * s, 38 * s, hexc('#5a3fd0'), al)
    _gift(dst, T, s, mx + 38, my + 42, 20, al)
    nx, ny = T(mx + 96, my + 4)
    _ui.put_text(dst, 'Cadeau Anniv', nx, ny, 'montbold', int(32 * s), '#ffffff', alpha=al)
    wtag = _ui.text_w('Cadeau Anniv', 'montbold', int(32 * s))
    _ui.fill_poly(dst, _ui.rrect(nx + wtag + 10 * s, ny + 6 * s, nx + wtag + 96 * s, ny + 38 * s, 6 * s), hexc('#5a6cf0'), al)
    _ui.put_text(dst, 'APPLI', nx + wtag + 53 * s, ny + 22 * s, 'montbold', int(20 * s), '#ffffff', anchor='cm', alpha=al)
    lines = ['Nitro gratuit pour', "l'anniversaire de ton", 'serveur !', 'Offert à tous les membres']
    for i, ln in enumerate(lines):
        X, Y = T(mx + 96, my + 52 + i * 46)
        _ui.put_text(dst, ln, X, Y, 'monts', int(34 * s), _ui.KIT['text'] if i < 3 else '#ffd166', alpha=al)
    # carte « cadeau » + bouton Récupérer
    cx0, cy0 = T(mx + 96, my + 250); cx1, cy1 = T(PH_W - 48, my + 470)
    _ui.fill_poly(dst, _ui.rrect(cx0, cy0, cx1, cy1, 20 * s), hexc(_ui.KIT['card']), al)
    _gift(dst, T, s, (mx + 96 + PH_W - 48) / 2, my + 320, 40, al)
    gx0, gy0 = T(mx + 120, my + 392); gx1, gy1 = T(PH_W - 72, my + 450)
    _ui.fill_poly(dst, _ui.rrect(gx0, gy0, gx1, gy1, 12 * s), hexc(_ui.KIT['green']), al)
    _ui.put_text(dst, 'Récupérer', (gx0 + gx1) / 2, (gy0 + gy1) / 2, 'montbold', int(32 * s), '#ffffff', anchor='cm', alpha=al)
    if p.get('mode') == 'auth':
        _auth(dst, T, s, t, p)


def _auth(dst, T, s, t, p):
    """fenêtre d'autorisation par-dessus le message + le doigt ganté qui appuie sur [Autoriser]"""
    k = _ease((t - p.get('t_fen', 0) + 1) / 5.0)
    if k <= 0.01: return
    # voile du téléphone
    sx0, sy0 = T(24, 24); sx1, sy1 = T(PH_W - 24, PH_H - 24)
    _ui.fill_poly(dst, _ui.rrect(sx0, sy0, sx1, sy1, 48 * s), (0, 0, 0), 0.6 * k)
    sc = 0.9 + 0.1 * k
    cx, cy = PH_W / 2, 560.0

    def Tm(x, y):
        return T(cx + (x - cx) * sc, cy + (y - cy) * sc)
    m = s * sc
    wx0, wy0 = Tm(46, 290); wx1, wy1 = Tm(PH_W - 46, 850)
    _ui.fill_poly(dst, _ui.rrect(wx0 + 8 * m, wy0 + 10 * m, wx1 + 8 * m, wy1 + 10 * m, 26 * m), (0, 0, 0), 0.5 * k)
    _ui.fill_poly(dst, _ui.rrect(wx0, wy0, wx1, wy1, 26 * m), hexc('#313338'), k)
    # icône de l'appli (avatar rouge)
    av = int(132 * m)
    ix, iy = Tm(PH_W / 2, 380)
    _ui.cv2_disc(dst, ix, iy, av / 2 + 6 * m, hexc('#d00000'), k)
    gfx.over_pm(dst, _ui.avatar_pm('metallix', av, '#1e1f22', mono='red'), int(ix - av / 2), int(iy - av / 2), k)
    X, Y = Tm(PH_W / 2, 482)
    _ui.put_text(dst, 'Metallix', X, Y, 'mont', int(46 * m), '#ffffff', anchor='cm', alpha=k)
    X, Y = Tm(PH_W / 2, 532)
    _ui.put_text(dst, 'souhaite :', X, Y, 'monts', int(34 * m), _ui.KIT['muted'], anchor='cm', alpha=k)
    # la permission
    rx0, ry0 = Tm(80, 568); rx1, ry1 = Tm(PH_W - 80, 650)
    _ui.fill_poly(dst, _ui.rrect(rx0, ry0, rx1, ry1, 14 * m), hexc('#2b2d31'), k)
    cxk, cyk = Tm(126, 609)
    _ui.cv2_disc(dst, cxk, cyk, 22 * m, hexc(_ui.KIT['green']), k)
    _check(dst, cxk, cyk, 11 * m, '#ffffff', k, width=5 * m)
    X, Y = Tm(166, 609)
    _ui.put_text(dst, 'Administrateur', X, Y, 'montbold', int(36 * m), '#ffffff', anchor='lm', alpha=k)
    # boutons
    t_clic = p.get('doigt', (None, None))[1]
    pressed = t_clic is not None and t >= t_clic
    a0x, a0y = Tm(80, 700); a1x, a1y = Tm(PH_W / 2 - 12, 790)
    _ui.fill_poly(dst, _ui.rrect(a0x, a0y, a1x, a1y, 14 * m), hexc('#4e5058'), k)
    _ui.put_text(dst, 'Annuler', (a0x + a1x) / 2, (a0y + a1y) / 2, 'montbold', int(34 * m), '#ffffff', anchor='cm', alpha=k)
    b0x, b0y = Tm(PH_W / 2 + 12, 700); b1x, b1y = Tm(PH_W - 80, 790)
    col = '#3a4bc0' if pressed else '#5865e8'
    _ui.fill_poly(dst, _ui.rrect(b0x, b0y, b1x, b1y, 14 * m), hexc(col), k)
    lab = 'Autorisé' if (pressed and t >= t_clic + 3) else 'Autoriser'
    _ui.put_text(dst, lab, (b0x + b1x) / 2, (b0y + b1y) / 2, 'montbold', int(34 * m), '#ffffff', anchor='cm', alpha=k)
    if pressed:
        u = (t - t_clic) / 10.0
        if u < 1:
            r_ = (30 + 140 * _ease(u)) * m
            P = np.array([((b0x + b1x) / 2 + math.cos(a) * r_, (b0y + b1y) / 2 + math.sin(a) * r_ * 0.55) for a in np.linspace(0, 2 * math.pi, 48)], np.float32)
            gfx.line_mask_draw(dst, [P], (255, 255, 255), width=6 * m * (1 - u) + 1, alpha=k * (1 - u), additive=True)
        if t - t_clic < 3:          # la fenêtre « claque » en rouge une image ou deux
            _ui.fill_poly(dst, _ui.rrect(wx0, wy0, wx1, wy1, 26 * m), (20, 20, 220), 0.28 * k)
    # le doigt
    d = p.get('doigt')
    if d:
        te, tc = d
        if t >= te:
            bx, by = (b0x + b1x) / 2 + 20 * m, (b0y + b1y) / 2 + 6 * m
            u = _ease((t - te) / max(1.0, (tc if tc is not None else te + 16) - te - 2))
            ox, oy = (1 - u) * 520 * m, (1 - u) * 760 * m
            press = 0.0
            if tc is not None and t >= tc - 1: press = 1.0 if t < tc + 4 else max(0.0, 1 - (t - tc - 4) / 5.0)
            _finger(dst, bx + ox, by + oy + press * 10 * m, m * (1 - 0.04 * press), 1.0)


# ------------------------------------------------------------------------------------------- reflet dans les yeux
def fx_reflet(dst, cam, age, dur, seed, p):
    """p: yeux = [(x, y) monde], px = taille d'un pixel de planche (monde), visage = (x, y, r) monde, amt, t_clic (âge du clic)"""
    amt = p.get('amt', 1.0)
    tc = p.get('t_clic')
    flick = 0.85 + 0.15 * math.sin(age * 1.7) * math.sin(age * 0.53)
    if tc is not None and age >= tc: flick *= 1.6 if age < tc + 3 else 1.15
    vx, vy, vr = p['visage']
    X, Y = cam.w2s(vx, vy)
    R = vr * cam.z
    gfx.glow(dst, X, Y + R * 0.55, R * 1.5, R * 1.0, color=(40, 40, 255), gain=0.55 * amt * flick)
    pxs = p['px'] * cam.z
    for (ex, ey) in p['yeux']:
        X, Y = cam.w2s(ex, ey)
        w_, h_ = pxs * 1.25, pxs * 1.6
        _ui.fill_poly(dst, np.array([(X - w_ / 2, Y - h_ / 2), (X + w_ / 2, Y - h_ / 2), (X + w_ / 2, Y + h_ / 2), (X - w_ / 2, Y + h_ / 2)], np.float32),
                      (36, 30, 235), min(1.0, 0.92 * amt))
        # la fenêtre : un petit rectangle clair et le bouton (une ligne plus claire)
        _ui.fill_poly(dst, np.array([(X - w_ * 0.32, Y - h_ * 0.30), (X + w_ * 0.32, Y - h_ * 0.30), (X + w_ * 0.32, Y + h_ * 0.05), (X - w_ * 0.32, Y + h_ * 0.05)], np.float32),
                      (150, 140, 255), 0.9 * amt)
        _ui.fill_poly(dst, np.array([(X + w_ * 0.02, Y + h_ * 0.14), (X + w_ * 0.32, Y + h_ * 0.14), (X + w_ * 0.32, Y + h_ * 0.30), (X + w_ * 0.02, Y + h_ * 0.30)], np.float32),
                      (220, 220, 255), 0.95 * amt)
        gfx.glow(dst, X, Y, pxs * 2.4, pxs * 2.4, color=(30, 30, 255), gain=0.45 * amt * flick)


# ------------------------------------------------------------------------------------------- PNJ en papier découpé
def _z_from_s(s, d, vue='general'):
    from . import decor_ecole as de
    z = s
    for _ in range(4):
        Dd = de.distance(vue, z)
        z = s * (Dd + d) / Dd
    return z


def fx_pnj(dst, cam, age, dur, seed, p):
    """p: x, d (profondeur ; la caméra reçue est déjà celle de cette profondeur), h (hauteur monde), col ('#rrggbb'), nom,
    forme (0..3), f0 (image absolue du début de l'effet), rires=[(f_debut, f_fin)] : petits sauts de rire, face (1 | -1)"""
    from . import decor_ecole as de
    f = p.get('f0', 0) + age
    hop = 0.0
    for (a, b) in p.get('rires', ()):
        if a <= f < b: hop = abs(math.sin((f - a) * 0.55)) * 2.2
    x, h = p['x'], p.get('h', 30.0)
    y = hop
    face = p.get('face', 1)
    forme = p.get('forme', 0)
    hw = h * (0.30 + 0.04 * (forme % 2))
    hr = h * 0.17
    # silhouette en coordonnées monde (x à droite, y en haut) : corps (trapèze arrondi), tête, bras
    body = [(-hw, 0), (hw, 0), (hw * 0.82, h * 0.58), (hw * 0.55, h * 0.66), (-hw * 0.55, h * 0.66), (-hw * 0.82, h * 0.58)]
    if forme == 2:               # robe / sweat long
        body = [(-hw * 1.1, 0), (hw * 1.1, 0), (hw * 0.6, h * 0.64), (-hw * 0.6, h * 0.64)]
    head_c = (0.0, h * 0.66 + hr * 0.92)
    arm = [(hw * 0.7, h * 0.56), (hw * 1.25, h * 0.30), (hw * 1.08, h * 0.24), (hw * 0.62, h * 0.44)]
    if hop > 0.3: arm = [(hw * 0.7, h * 0.56), (hw * 1.3, h * 0.86), (hw * 1.12, h * 0.9), (hw * 0.62, h * 0.62)]

    def scr(pts):
        return np.array([cam.w2s(x + face * px, y + py) for (px, py) in pts], np.float32)
    s = cam.z
    zr = _z_from_s(s, p.get('d', 0.0))
    sig = de.coc('general', zr, p.get('d', 0.0))
    # calque local (pour le flou de profondeur)
    hx0, hy0 = cam.w2s(x - h, y + h * 1.25); hx1, hy1 = cam.w2s(x + h, y - 2)
    pad = int(6 + sig * 3)
    x0, y0 = int(min(hx0, hx1)) - pad, int(min(hy0, hy1)) - pad
    x1, y1 = int(max(hx0, hx1)) + pad, int(max(hy0, hy1)) + pad + 60
    c = gfx.clip_roi(x0, y0, x1 - x0, y1 - y0, W, H)
    if c is None: return
    cx0, cy0, cx1, cy1 = c
    lay = np.zeros((cy1 - cy0, cx1 - cx0, 3), np.uint8)
    msk = np.zeros((cy1 - cy0, cx1 - cx0), np.uint8)
    off = np.array([cx0, cy0], np.float32)
    col = hexc(p.get('col', '#9ab0d8'))
    head = np.array([(head_c[0] + math.cos(a) * hr, head_c[1] + math.sin(a) * hr) for a in np.linspace(0, 2 * math.pi, 28)])
    parts = [scr(body), scr([tuple(v) for v in head]), scr(arm), scr([(-ax_, ay_) for (ax_, ay_) in arm])]
    bord = max(2, int(round(1.3 * s)))
    for P in parts:                                           # liseré blanc d'autocollant
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.fillPoly(msk, [q], 255, cv2.LINE_AA, 2)
        cv2.polylines(msk, [q], True, 255, bord * 8, cv2.LINE_AA, 2)
        cv2.fillPoly(lay, [q], (240, 244, 246), cv2.LINE_AA, 2)
        cv2.polylines(lay, [q], True, (240, 244, 246), bord * 8, cv2.LINE_AA, 2)
    for P in parts:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.fillPoly(lay, [q], col, cv2.LINE_AA, 2)
    # trait de crayon + petit visage (deux points)
    for P in parts:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.polylines(lay, [q], True, (64, 33, 44), max(1, int(round(0.35 * s))) * 4, cv2.LINE_AA, 2)
    for ex in (-0.35, 0.35):
        Xe, Ye = cam.w2s(x + face * (head_c[0] + ex * hr + 0.25 * hr), y + head_c[1] + 0.1 * hr)
        cv2.circle(lay, (int((Xe - cx0) * 4), int((Ye - cy0) * 4)), max(1, int(0.32 * s)) * 4, (40, 30, 40), -1, cv2.LINE_AA, 2)
    if sig > 0.6:
        lay = cv2.GaussianBlur(lay, (0, 0), sig); msk = cv2.GaussianBlur(msk, (0, 0), sig)
    m = msk.astype(np.float32)[..., None] / 255.0
    roi = dst[cy0:cy1, cx0:cx1]
    roi[:] = (lay * m + roi * (1 - m)).astype(np.uint8)
    # pastille de pseudo au-dessus de la tête
    nom = p.get('nom')
    if nom:
        Xn, Yn = cam.w2s(x, y + head_c[1] + hr + 4.5)
        sz = int(max(20, min(40, 1.15 * s * 4.2)))
        wn = _ui.text_w(nom, 'montbold', sz)
        _ui.fill_poly(dst, _ui.rrect(Xn - wn / 2 - sz * 0.5, Yn - sz * 0.8, Xn + wn / 2 + sz * 0.5, Yn + sz * 0.55, sz * 0.6), hexc(_ui.KIT['card2']), 0.8)
        _ui.put_text(dst, nom, Xn, Yn - sz * 0.12, 'montbold', sz, '#dbdee1', anchor='cm', alpha=0.95)


_ui.UI['s03_etiquette'] = ui_etiquette
_ui.UI['s03_tel'] = ui_tel
_fx.FX['s03_reflet'] = fx_reflet
_fx.FX['s03_pnj'] = fx_pnj


# ------------------------------------------------------------------------------------------- cartes de la télé
def _pfont(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def _avatar_rgb(who, d):
    pm = _ui.avatar_pm(who, d, '#1e1f22')
    a = pm[..., 3:4].astype(np.float32) / 255.0
    rgb = np.where(a > 0, pm[..., :3].astype(np.float32) / np.maximum(a, 1e-3), 0)[..., ::-1]
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255).astype(np.uint8), pm[..., 3:4]], -1), 'RGBA')


def cartes_tele(ans=3):
    """écrit work/s03/tele_*.png (512 x 400, redimensionnées par la télé) et renvoie {nom: chemin}"""
    os.makedirs(WORK, exist_ok=True)
    out = {}
    Wc, Hc = 512, 400
    cols = [(232, 106, 90), (240, 192, 80), (106, 176, 224), (124, 192, 112), (196, 122, 208)]

    def fond(seed):
        im = Image.new('RGB', (Wc, Hc))
        d = ImageDraw.Draw(im)
        for i in range(-20, 40):
            c = cols[(i + seed) % 5]
            d.polygon([(i * 34, 0), (i * 34 + 34, 0), (i * 34 + 34 - Hc, Hc), (i * 34 - Hc, Hc)], fill=c)
        return im, d

    def texte(d, txt, y, size, fill=(255, 255, 255), font='Bangers-Regular.ttf', stroke=8):
        f = _pfont(font, size)
        w = d.textlength(txt, font=f)
        d.text(((Wc - w) / 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(26, 20, 32))

    im, d = fond(0)
    texte(d, 'BEST-OF', 70, 150)
    texte(d, f'{ans} ANS DU SERVEUR', 250, 58, fill=(255, 244, 192))
    p = os.path.join(WORK, 'tele_intro.png'); im.save(p); out['intro'] = p

    for who, l1, l2, seed in (('ashura', 'ASHURA', 'AIME LES LATINOS', 2), ('erzo', 'ERZO', '', 3), ('evan', 'EVAN', 'LE MEILLEUR', 1)):
        im, d = fond(seed)
        av = _avatar_rgb(who, 200)
        im.paste(av, ((Wc - 200) // 2, 28), av)
        texte(d, l1, 232, 96)
        if l2: texte(d, l2, 328, 50, fill=(255, 244, 192), stroke=6)
        if who == 'erzo':                     # le minuteur de ses 4 secondes
            f = _pfont('ShareTechMono-Regular.ttf', 44) if os.path.exists(os.path.join(FONTS, 'ShareTechMono-Regular.ttf')) else _pfont('Montserrat-Bold.ttf', 40)
            d.rounded_rectangle((330, 336, 500, 392), 10, fill=(20, 16, 26))
            d.text((344, 340), '00:04', font=f, fill=(255, 90, 80))
        if who == 'evan':
            f = _pfont('Montserrat-Bold.ttf', 34)
            d.rounded_rectangle((300, 18, 498, 70), 10, fill=(20, 16, 26))
            d.text((314, 24), '12:00', font=f, fill=(120, 230, 120))
        p = os.path.join(WORK, f'tele_{who}.png'); im.save(p); out[who] = p
    return out
