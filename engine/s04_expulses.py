"""Effets propres à la SCÈNE 4 « Expulsés » (scenes/s04_expulses.py) — ajoutés au moteur SANS modifier ses fichiers :
ils s'enregistrent dans fx.FX et ui.UI à l'import (le rendu part d'un fork : les processus les héritent).

  fx 's04_pnj'       PNJ en papier découpé (même dessin que s03_bestof.fx_pnj : aplat pastel, liseré blanc, trait de crayon,
                     pastille de pseudo) + DÉPART EN PIXELS (expulsé : 2 images de glitch RVB, puis la silhouette se défait en
                     carrés qui s'envolent et s'éteignent) + PROJECTION (éjecté par la fenêtre : anticipation qui grésille,
                     vol rapide qui décélère avec images fantômes et bascule en arrière, écrasé contre la vitre pendant
                     l'arrêt sur image, puis traverse la vitre en pixels). Tout est fonction de l'image (paramètres absolus).
  ui 's04_compteur'  compteur « MEMBRES : n » (même dessin que ui.members) avec une LISTE de valeurs datées : chaque chute fait
                     défiler le chiffre, rougir, palpiter le point rouge, trembler la pastille si la chute est grosse.
  ui 's04_notif'     notification en haut à droite (même dessin que ui.notify) avec avatar de PNJ (rond de couleur + initiale),
                     flèche rouge d'expulsion et place qui change dans le temps (moves) : les anciennes descendent, sortent.
  ui 's04_discord'   insert plein écran façon messagerie (thème sombre, sans logo) : 'audit' (journal d'audit qui défile et
                     s'arrête sur « Metallix — ajouté par Sasaki — Administrateur »), 'ban' (/ban tapé -> ERREUR), 'params'
                     (Retirer les droits -> PARAMÈTRES : VERROUILLÉS PAR METALLIX), 'antiraid' (Metallix : non. /
                     Invitations : désactivées), 'membres' (la liste des membres qui se vide). Zoom lent + secousses.
  ui 's04_ecrit'     « Metallix est en train d'écrire… » (rouge) en bas du salon, puis son message « Bienvenue. ».
Couleurs des paramètres : BGR (comme le reste du moteur) sauf les '#rrggbb'."""
import math
import numpy as np
import cv2
from . import fx as _fx, ui as _ui
from .gfx import W, H, hexc, fill_poly, over_pm, glow

ROUGE = '#ff2a1a'
SALON = '#313338'
COLONNE = '#2b2d31'
SERVEURS = '#1e1f22'
CHAMP = '#383a40'


def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def _h(s):
    return sum((i + 7) * ord(c) for i, c in enumerate(str(s))) % 100003


# =========================================================================================== PNJ
def _z_from_s(s, d, vue='general'):
    from . import decor_ecole as de
    z = s
    for _ in range(4):
        Dd = de.distance(vue, z)
        z = s * (Dd + d) / Dd
    return z


def _parts(cam, x, y, h, forme, face, tilt, hop, sqx=1.0):
    """polygones écran de la silhouette (corps, tête, bras) ; tilt en degrés (+ = bascule vers l'arrière du regard),
    rotation autour du bassin ; sqx = écrasement horizontal (contre la vitre)"""
    hw = h * (0.30 + 0.04 * (forme % 2))
    hr = h * 0.17
    body = [(-hw, 0), (hw, 0), (hw * 0.82, h * 0.58), (hw * 0.55, h * 0.66), (-hw * 0.55, h * 0.66), (-hw * 0.82, h * 0.58)]
    if forme == 2:
        body = [(-hw * 1.1, 0), (hw * 1.1, 0), (hw * 0.6, h * 0.64), (-hw * 0.6, h * 0.64)]
    head_c = (0.0, h * 0.66 + hr * 0.92)
    arm = [(hw * 0.7, h * 0.56), (hw * 1.25, h * 0.30), (hw * 1.08, h * 0.24), (hw * 0.62, h * 0.44)]
    if hop > 0.3 or abs(tilt) > 4:          # rire, ou projeté : les bras partent en l'air
        arm = [(hw * 0.7, h * 0.56), (hw * 1.3, h * 0.86), (hw * 1.12, h * 0.9), (hw * 0.62, h * 0.62)]
    head = [(head_c[0] + math.cos(a) * hr, head_c[1] + math.sin(a) * hr) for a in np.linspace(0, 2 * math.pi, 28)]
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    piv = h * 0.35

    def tr(px, py):
        qx, qy = px, py - piv
        rx, ry = qx * ca - qy * sa, qx * sa + qy * ca            # rotation (y vers le haut)
        return x + face * (rx * sqx), y + ry + piv

    def scr(pts):
        return np.array([cam.w2s(*tr(px, py)) for (px, py) in pts], np.float32)
    polys = [scr(body), scr(head), scr(arm), scr([(-ax_, ay_) for (ax_, ay_) in arm])]
    eyes = [cam.w2s(*tr(head_c[0] + ex * hr + 0.25 * hr, head_c[1] + 0.1 * hr)) for ex in (-0.35, 0.35)]
    return polys, eyes, tr(0.0, head_c[1] + hr)


def _layer(polys, eyes, col, s, sig, pad=8, white=0.0):
    """calque local (BGR, masque, x0, y0) de la silhouette ; None si hors écran"""
    allp = np.vstack(polys)
    x0 = int(math.floor(allp[:, 0].min())) - pad - int(sig * 3)
    y0 = int(math.floor(allp[:, 1].min())) - pad - int(sig * 3)
    x1 = int(math.ceil(allp[:, 0].max())) + pad + int(sig * 3)
    y1 = int(math.ceil(allp[:, 1].max())) + pad + int(sig * 3)
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H or x1 - x0 > 3 * W: return None
    lay = np.zeros((y1 - y0, x1 - x0, 3), np.uint8)
    msk = np.zeros((y1 - y0, x1 - x0), np.uint8)
    off = np.array([x0, y0], np.float32)
    bord = max(2, int(round(1.3 * s)))
    c = hexc(col)
    if white > 0: c = tuple(v + (255 - v) * white for v in c)
    for P in polys:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.fillPoly(msk, [q], 255, cv2.LINE_AA, 2)
        cv2.polylines(msk, [q], True, 255, bord * 8, cv2.LINE_AA, 2)
        cv2.fillPoly(lay, [q], (240, 244, 246), cv2.LINE_AA, 2)
        cv2.polylines(lay, [q], True, (240, 244, 246), bord * 8, cv2.LINE_AA, 2)
    for P in polys:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.fillPoly(lay, [q], c, cv2.LINE_AA, 2)
    for P in polys:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.polylines(lay, [q], True, (64, 33, 44), max(1, int(round(0.35 * s))) * 4, cv2.LINE_AA, 2)
    for (Xe, Ye) in eyes:
        cv2.circle(lay, (int((Xe - x0) * 4), int((Ye - y0) * 4)), max(1, int(0.32 * s)) * 4, (40, 30, 40), -1, cv2.LINE_AA, 2)
    if sig > 0.6:
        lay = cv2.GaussianBlur(lay, (0, 0), sig); msk = cv2.GaussianBlur(msk, (0, 0), sig)
    return lay, msk, x0, y0


def _paste(dst, lay, msk, x0, y0, alpha=1.0, dx=0, dy=0, tint=None):
    x0 += int(dx); y0 += int(dy)
    h, w = msk.shape
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    m = msk[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)[..., None] / 255.0 * alpha
    src = lay[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)
    if tint is not None:
        src = np.empty_like(src); src[:] = tint
    roi = dst[Y0:Y1, X0:X1]
    roi[:] = (src * m + roi * (1 - m)).astype(np.uint8)


def _pixels(dst, lay, msk, x0, y0, t, seed, bs, vdir=(0.0, -3.2), spread=1.6, life=11, dmax=6):
    """la silhouette se défait en carrés de bs px : chaque carré attend 0-dmax images puis s'envole selon vdir (px/image,
    + dispersion) en s'éteignant (life images) ; quelques carrés virent au cyan / au blanc (glitch)"""
    h, w = msk.shape
    r = np.random.default_rng(seed)
    ny, nx = (h + bs - 1) // bs, (w + bs - 1) // bs
    for by in range(ny):
        for bx in range(nx):
            m = msk[by * bs:(by + 1) * bs, bx * bs:(bx + 1) * bs]
            dl = r.random() * dmax * (0.4 + 0.6 * (1 - by / max(1, ny)))       # le haut part d'abord
            sv = 0.6 + r.random() * 0.9
            vx = vdir[0] * sv + (r.random() - 0.5) * 2 * spread
            vy = vdir[1] * sv + (r.random() - 0.5) * 2 * spread * 0.6
            cy_ = r.random()
            if m.size == 0 or m.mean() < 50: continue
            tt = t - dl
            col = lay[by * bs:(by + 1) * bs, bx * bs:(bx + 1) * bs].reshape(-1, 3).mean(0)
            if tt < 0:
                a, px, py, sz = 1.0, 0.0, 0.0, bs
            else:
                a = max(0.0, 1.0 - tt / life)
                if a <= 0: continue
                k = tt * (1.0 - tt / (3.0 * life))                       # rapide puis freine
                px, py = vx * k, vy * k
                sz = max(2, int(round(bs * (1.0 - 0.35 * tt / life))))
                if cy_ < 0.22: col = np.array([255, 245, 120], np.float32) if cy_ < 0.11 else np.array([250, 250, 250], np.float32)
            X = int(x0 + bx * bs + px); Y = int(y0 + by * bs + py)
            X0, Y0, X1, Y1 = max(0, X), max(0, Y), min(W, X + sz), min(H, Y + sz)
            if X1 <= X0 or Y1 <= Y0: continue
            roi = dst[Y0:Y1, X0:X1]
            roi[:] = (np.asarray(col, np.float32) * a + roi * (1 - a)).astype(np.uint8)


def _ej_pos(ej, x0, f):
    """position (x, y, tilt, u) du PNJ projeté à l'image f (vol rapide qui décélère)"""
    fe, n = ej['f'], ej.get('n', 6)
    u = min(1.0, max(0.0, (f - fe) / float(n)))
    k = 1 - (1 - u) ** 2.4
    x = x0 + (ej['x1'] - x0) * k
    y = ej['y1'] * k + ej.get('arc', 10.0) * 4 * u * (1 - u)
    tilt = ej.get('tilt', 26.0) * min(1.0, u * 1.8)
    return x, y, tilt, u


def fx_pnj(dst, cam, age, dur, seed, p):
    """p: x, d, h, col, nom, forme, face, f0 (image absolue du début de l'effet), rires=[(f0, f1)],
    part (image absolue : départ en pixels), ej=dict(f, n, hold, x1, y1, tilt, arc, vdir) (projeté par la fenêtre)"""
    from . import decor_ecole as de
    f = p.get('f0', 0) + age
    hop = 0.0
    for (a, b) in p.get('rires', ()):
        if a <= f < b: hop = abs(math.sin((f - a) * 0.55)) * 2.2
    x, h = p['x'], p.get('h', 30.0)
    y = hop
    face = p.get('face', 1)
    forme = p.get('forme', 0)
    col = p.get('col', '#9ab0d8')
    s = cam.z
    zr = _z_from_s(s, p.get('d', 0.0))
    sig = de.coc('general', zr, p.get('d', 0.0))
    ej = p.get('ej')
    part = p.get('part')
    tilt, sqx, white, rgb, jit = 0.0, 1.0, 0.0, 0.0, (0.0, 0.0)
    vdir = (0.0, -3.2 * max(1.0, s / 3.0))
    ghosts = []
    if ej:
        fe, n, hold = ej['f'], ej.get('n', 6), ej.get('hold', 5)
        part = fe + n + hold
        vdir = ej.get('vdir', vdir)
        if fe - 4 <= f < fe:                                   # anticipation : il grésille, tassé
            rgb = 0.7; jit = ((f * 37) % 5 - 2.0, 0.0); y = 0.0
            sqx = 1.08
        elif f >= fe:
            x, y, tilt, u = _ej_pos(ej, p['x'], f)
            tilt = abs(tilt) * face * (1 if ej['x1'] > p['x'] else -1)       # la tête traîne derrière le mouvement
            if u < 1:
                for k in (1, 2, 3):
                    gx, gy, gt, gu = _ej_pos(ej, p['x'], f - k * 0.7)
                    ghosts.append((gx, gy, tilt * gu / max(u, 1e-3), 0.42 - 0.12 * k))
            elif f < part:                                     # écrasé contre la vitre (arrêt sur image vivant)
                sqx = 0.72 + 0.05 * ((f - fe - n) % 2)
                white = 0.55 if f - fe - n < 2 else 0.0
                rgb = 1.0
                jit = (((f * 53) % 7) - 3.0, ((f * 31) % 5) - 2.0)
    if part is not None and f >= part + 30: return
    polys, eyes, top = _parts(cam, x, y, h, forme, face, tilt, hop, sqx)
    # images fantômes (projection) : silhouettes pâles bleutées aux positions précédentes
    for (gx, gy, gt, ga) in ghosts:
        gp, ge, _ = _parts(cam, gx, gy, h, forme, face, gt, hop)
        L = _layer(gp, ge, col, s, sig, white=0.5)
        if L: _paste(dst, L[0], L[1], L[2], L[3], alpha=ga, tint=(255, 228, 200))
    L = _layer(polys, eyes, col, s, sig, white=white)
    if L is None: return
    lay, msk, x0, y0 = L
    t_part = None if part is None else f - part
    if t_part is not None and t_part >= 0:
        if t_part < 2:                                         # 2 images de glitch RVB + flash
            _paste(dst, lay, msk, x0, y0, 0.8, dx=-6, tint=(255, 230, 40))
            _paste(dst, lay, msk, x0, y0, 0.8, dx=6, tint=(40, 40, 255))
            L2 = _layer(polys, eyes, col, s, sig, white=0.6)
            _paste(dst, L2[0], L2[1], L2[2], L2[3], 1.0)
        else:
            bs = max(4, int(round(h * zr / 15.0)))
            _pixels(dst, lay, msk, x0, y0, t_part - 2, _h(p.get('nom', '')) + 11, bs, vdir=vdir,
                    spread=1.4 * max(1.0, s / 3.0), life=12, dmax=6)
        return
    if rgb > 0:
        _paste(dst, lay, msk, x0, y0, 0.55 * rgb, dx=-5 + jit[0], dy=jit[1], tint=(255, 230, 40))
        _paste(dst, lay, msk, x0, y0, 0.55 * rgb, dx=5 + jit[0], dy=jit[1], tint=(40, 40, 255))
    _paste(dst, lay, msk, x0, y0, 1.0, dx=jit[0], dy=jit[1])
    nom = p.get('nom')
    if nom and not ej:
        Xn, Yn = cam.w2s(top[0], top[1] + 4.5)
        sz = int(max(20, min(40, 1.15 * s * 4.2)))
        wn = _ui.text_w(nom, 'montbold', sz)
        fill_poly(dst, _ui.rrect(Xn - wn / 2 - sz * 0.5, Yn - sz * 0.8, Xn + wn / 2 + sz * 0.5, Yn + sz * 0.55, sz * 0.6), hexc(_ui.KIT['card2']), 0.8)
        _ui.put_text(dst, nom, Xn, Yn - sz * 0.12, 'montbold', sz, '#dbdee1', anchor='cm', alpha=0.95)


# =========================================================================================== compteur de membres
def _valeur(vals, fa):
    cur, prev, fc = vals[0][1], None, vals[0][0]
    for (fv, v) in vals[1:]:
        if fa >= fv: prev, cur, fc = cur, v, fv
    return cur, prev, fc


def _num(v):
    try: return int(str(v).replace(' ', ''))
    except ValueError: return 0


def ui_compteur(dst, f, p):
    """p: vals=[(image absolue, 'texte')], f0, t, size (44), label ('MEMBRES')"""
    t = p['t']; fa = p.get('f0', 0) + t
    al = p.get('alpha', 1.0)
    size = int(p.get('size', 44))
    label = p.get('label', 'MEMBRES') + ' : '
    n, prev, fc = _valeur(p['vals'], fa)
    tc = fa - fc
    fname = 'montbold'
    wl = _ui.text_w(label, fname, size)
    wn = max(_ui.text_w(str(n), fname, size), _ui.text_w(str(prev), fname, size) if prev is not None else 0)
    hh = size * 1.6
    icon = size * 1.05
    w = size * 0.55 + icon + size * 0.35 + wl + wn + size * 0.65
    big = prev is not None and _num(prev) - _num(n) > 100 and tc < 10
    sh = ((fa * 37) % 9 - 4) * (1 - tc / 10.0) * 2.0 if big else 0.0
    x1 = W * (1 - 0.035) + sh; y0 = H * 0.045
    x0 = x1 - w
    hot = max(0.0, 1 - tc / 22.0) if prev is not None else 0.0
    fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + hh, hh * 0.28), hexc(_ui.KIT['bg']), 0.82 * al)
    if hot > 0:
        fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + hh, hh * 0.28), hexc('#f23f43'), 0.28 * hot * al)
    ix, iy = x0 + size * 0.55 + icon * 0.42, y0 + hh / 2
    mc = hexc(_ui.KIT['muted'])
    for (ox, sc) in ((icon * 0.26, 0.8), (0.0, 1.0)):
        _ui.cv2_disc(dst, ix + ox, iy - icon * 0.18 * sc, icon * 0.17 * sc, mc, al)
        fill_poly(dst, _ui.rrect(ix + ox - icon * 0.3 * sc, iy + icon * 0.06, ix + ox + icon * 0.3 * sc, iy + icon * 0.42 * sc, icon * 0.2 * sc), mc, al)
    tx = x0 + size * 0.55 + icon + size * 0.35
    _ui.put_text(dst, label, tx, iy, fname, size, '#ffffff', anchor='lm', alpha=al)
    nx = tx + wl
    if prev is not None and tc < 7:
        u = _ease(tc / 6.0)
        _ui.put_text(dst, str(prev), nx, iy - u * size * 0.9, fname, size, '#ffffff', anchor='lm', alpha=al * (1 - u))
        _ui.put_text(dst, str(n), nx, iy + (1 - u) * size * 0.9, fname, size, _ui.KIT['red'], anchor='lm', alpha=al * u)
    else:
        _ui.put_text(dst, str(n), nx, iy, fname, size, _ui.KIT['red'] if hot > 0.3 else '#ffffff', anchor='lm', alpha=al)
    if hot > 0:
        _ui.cv2_disc(dst, x1 - size * 0.32, y0 + size * 0.32, size * 0.16 * (1 + 0.4 * math.sin(tc * 0.8)), hexc(_ui.KIT['red']), al * hot)


# =========================================================================================== notification
def _fleche(dst, x, y, s, col, al):
    pts = np.array([[x, y - 3 * s], [x + 22 * s, y - 3 * s], [x + 22 * s, y - 11 * s], [x + 38 * s, y + 1 * s],
                    [x + 22 * s, y + 13 * s], [x + 22 * s, y + 5 * s], [x, y + 5 * s]], np.float32)
    fill_poly(dst, pts, hexc(col), al)


def _avatar_initiale(dst, cx, cy, r, col, lettre, al):
    _ui.cv2_disc(dst, cx, cy, r, hexc(col), al)
    _ui.put_text(dst, lettre, cx, cy, 'montb', int(r * 1.1), '#ffffff', anchor='cm', alpha=al)


def ui_notif(dst, f, p):
    """p: nom, texte, col (avatar), role ('membre'), who (perso ou None), t, dur, f0, moves=[(image absolue, place)], scale"""
    t = p['t']; dur = p.get('dur', 60); fa = p.get('f0', 0) + t
    mv = p.get('moves') or [(p.get('f0', 0), 0)]
    cur = float(mv[0][1])
    for (fm, sl) in mv[1:]:
        if fa >= fm: cur = cur + (sl - cur) * _ease((fa - fm + 1) / 5.0)
    k_in = _ease((t + 1) / 6.0)
    k_out = _ease((dur - t) / 5.0)
    k_slot = max(0.0, min(1.0, 4.2 - cur))                  # au-delà de la 4e place : elle s'efface
    k = min(k_in, k_out, k_slot)
    if k <= 0.01: return
    s = p.get('scale', 1.0)
    who = p.get('who')
    role = p.get('role') or (_ui.role_of(who) if who else 'membre')
    title = p.get('nom') or _ui.SUB.get(who, (str(who).capitalize(),))[0]
    rcol = _ui.ROLES.get(role, ('', '#99aab5'))[1]
    av = int(84 * s); pad = 18 * s
    tsz = int(38 * s); msz = int(34 * s)
    text = p.get('texte', '')
    wt = max(_ui.text_w(title, 'mont', tsz) + 14 * s + _ui.text_w(_ui.ROLES.get(role, ('',))[0].upper(), 'montbold', int(22 * s)) + 60 * s,
             _ui.text_w(text, 'monts', msz) + 48 * s)
    w = min(W * 0.42, av + 3 * pad + wt)
    h = av + 2 * pad
    x1 = W * (1 - 0.035) + (1 - min(k_in, k_out)) * (w + 90) + (1 - k_slot) * 60
    y0 = H * 0.045 + 44 * 1.6 + 18 + cur * (h + 12 * s)
    x0 = x1 - w
    fill_poly(dst, _ui.rrect(x0 + 6, y0 + 8, x1 + 6, y0 + h + 8, 16 * s), (0, 0, 0), 0.35 * k)
    fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + h, 16 * s), hexc(_ui.KIT['card']), 0.96 * k)
    fill_poly(dst, _ui.rrect(x0, y0, x0 + 8 * s, y0 + h, 4 * s), hexc(p.get('liseré', '#f23f43')), k)
    ax, ay = x0 + pad + 6 * s, y0 + (h - av) / 2
    if who:
        _ui.cv2_disc(dst, ax + av / 2, ay + av / 2, av / 2 + 4 * s, hexc(rcol), k)
        over_pm(dst, _ui.avatar_pm(who, av, _ui.KIT['card2']), int(ax), int(ay), k)
    else:
        _avatar_initiale(dst, ax + av / 2, ay + av / 2, av / 2, p.get('col', '#9ab0d8'), title[:1].upper(), k)
    tx = ax + av + pad
    _ui.put_text(dst, title, tx, y0 + pad - 4 * s, 'mont', tsz, rcol if who else '#ffffff', alpha=k)
    _ui.role_pill(dst, tx + _ui.text_w(title, 'mont', tsz) + 14 * s, y0 + pad + 2 * s, role, int(20 * s), k)
    yy = y0 + pad + tsz * 1.25
    _fleche(dst, tx, yy + msz * 0.55, s, '#f23f43', k)
    _ui.put_text(dst, text, tx + 46 * s, yy, 'monts', msz, _ui.KIT['text'], alpha=k)


# =========================================================================================== insert plein écran
NOMS_ROLE = {'evan': '#f0b232', 'ink': '#e67e22', 'ashura': '#3aa0ff', 'luna': '#3aa0ff', 'erzo': '#dbdee1',
             'hanane': '#dbdee1', 'sasaki': '#ffa400', 'darky': '#dbdee1', 'metallix': ROUGE}


def _cadre(cv, titre, salon_actif='général'):
    cv[:] = hexc(SALON)
    fill_poly(cv, np.array([[0, 0], [104, 0], [104, H], [0, H]], np.float32), hexc(SERVEURS))
    for i, c in enumerate(('#f0b232', '#5865f2', '#3ba55c', '#eb459e', '#ed4245')):
        cy = 64 + i * 96
        if i == 0:
            fill_poly(cv, _ui.rrect(18, cy - 36, 86, cy + 36, 22), hexc(c))
            _ui.put_text(cv, 'LS', 52, cy, 'montb', 30, '#1e1f22', anchor='cm')
            fill_poly(cv, _ui.rrect(0, cy - 26, 6, cy + 26, 3), (255, 255, 255))
        else:
            _ui.cv2_disc(cv, 52, cy, 34, hexc('#313338'))
            _ui.cv2_disc(cv, 52, cy, 16, hexc(c), 0.55)
    fill_poly(cv, np.array([[104, 0], [452, 0], [452, H], [104, H]], np.float32), hexc(COLONNE))
    _ui.put_text(cv, 'Le Serveur', 130, 46, 'mont', 38, '#ffffff', anchor='lm')
    cv[92:94, 104:452] = hexc('#1f2023')
    for i, nom in enumerate(('règles', 'annonces', 'général', 'best-of', 'mèmes', 'clips')):
        y = 140 + i * 66
        act = nom == salon_actif
        if act: fill_poly(cv, _ui.rrect(118, y - 27, 438, y + 27, 8), hexc('#404249'))
        _ui.put_text(cv, '#', 138, y, 'montbold', 38, '#80848e', anchor='lm')
        _ui.put_text(cv, nom, 176, y, 'montbold' if act else 'monts', 34, '#ffffff' if act else '#949ba4', anchor='lm')
    cv[92:94, 452:W] = hexc('#26272b')
    _ui.put_text(cv, titre, 492, 46, 'mont', 40, '#ffffff', anchor='lm')


def _segments(cv, segs, x, y, size, al=1.0):
    """texte en morceaux colorés [(texte, '#hex', police)] ; renvoie le x de fin"""
    for (tx, col, fn) in segs:
        _ui.put_text(cv, tx, x, y, fn, size, col, anchor='lm', alpha=al)
        x += _ui.text_w(tx, fn, size)
    return x


def _pill(cv, x, y, texte, col, size=30, plein=True, al=1.0):
    w = _ui.text_w(texte, 'montbold', size) + size * 1.2
    h = size * 1.55
    fill_poly(cv, _ui.rrect(x, y - h / 2, x + w, y + h / 2, h / 2), hexc(col), (0.95 if plein else 0.25) * al)
    _ui.put_text(cv, texte, x + w / 2, y, 'montbold', size, '#ffffff', anchor='cm', alpha=al)
    return x + w


def _avatar(cv, who, cx, cy, d):
    _ui.cv2_disc(cv, cx, cy, d / 2 + 3, hexc(NOMS_ROLE.get(who, '#99aab5')))
    over_pm(cv, _ui.avatar_pm(who, int(d), '#1e1f22'), int(cx - d / 2), int(cy - d / 2))


def _curseur(cv, x, y, clic=-1):
    pts = np.array([[0, 0], [0, 46], [12, 35], [21, 56], [30, 52], [21, 32], [37, 32]], np.float32) + [x, y]
    fill_poly(cv, pts + [3, 4], (0, 0, 0), 0.4)
    cv2.polylines(cv, [np.round(pts * 4).astype(np.int32)], True, (20, 20, 20), 20, cv2.LINE_AA, 2)
    fill_poly(cv, pts, (255, 255, 255))
    if 0 <= clic < 10:
        r = 12 + clic * 7
        cv2.circle(cv, (int(x * 4), int(y * 4)), int(r * 4), (255, 255, 255), 12, cv2.LINE_AA, 2)


def _bandeau(cv, texte, y, t, sous=None, col='#a3121a'):
    """bandeau d'erreur rouge qui claque (1,25 -> 1 en 3 images)"""
    base = 62
    while base > 36 and _ui.text_w(texte, 'mont', base) + 220 > W * 0.86: base -= 2      # jamais rogné
    sc = 1.0 + 0.12 * max(0.0, 1 - t / 3.0)
    size = int(base * sc)
    w = _ui.text_w(texte, 'mont', size) + 220 * sc
    h = (150 if sous else 124) * sc
    cx = min(max(492 + (W - 492) / 2, W * 0.07 + w / 2), W * 0.93 - w / 2)
    x0, x1 = cx - w / 2, cx + w / 2
    fill_poly(cv, _ui.rrect(x0 + 10, y - h / 2 + 14, x1 + 10, y + h / 2 + 14, 26), (0, 0, 0), 0.5)
    fill_poly(cv, _ui.rrect(x0, y - h / 2, x1, y + h / 2, 26), hexc(col))
    cv2.polylines(cv, [np.round(_ui.rrect(x0, y - h / 2, x1, y + h / 2, 26) * 4).astype(np.int32)], True, hexc('#ff6b6b'), 24, cv2.LINE_AA, 2)
    ix = x0 + 90 * sc
    tri = np.array([[ix, y - 40 * sc], [ix + 44 * sc, y + 34 * sc], [ix - 44 * sc, y + 34 * sc]], np.float32)
    fill_poly(cv, tri, (255, 255, 255))
    _ui.put_text(cv, '!', ix, y + 6 * sc, 'montb', int(52 * sc), '#a3121a', anchor='cm')
    _ui.put_text(cv, texte, ix + 70 * sc, y - (18 * sc if sous else 0), 'mont', size, '#ffffff', anchor='lm')
    if sous: _ui.put_text(cv, sous, ix + 70 * sc, y + 40 * sc, 'monts', int(36 * sc), '#ffd6d6', anchor='lm')
    if t < 2: cv[:] = np.clip(cv.astype(np.int16) + 40, 0, 255).astype(np.uint8)


def _ligne_systeme(cv, x, y, segs, size=38, al=1.0):
    _fleche(cv, x, y - 4, 1.2, '#f23f43', al)
    _segments(cv, segs, x + 64, y, size, al)


def _mode_audit(cv, t, p):
    _cadre(cv, "Paramètres du serveur  ›  Journal d'audit", salon_actif=None)
    rows = [('metallix', [('Metallix', ROUGE, 'montbold'), (' a expulsé ', '#dbdee1', 'monts'), (n, '#ffffff', 'montbold')], "à l'instant")
            for n in p.get('expulses', ('Max', 'Tom', 'Sami', 'Lola', 'Yanis', 'Nina', 'Inès', 'Kévin', 'Mehdi', 'Clara', 'Lucas'))]
    rows.append(('metallix', [('Metallix', ROUGE, 'montbold'), ('  —  ajouté par ', '#dbdee1', 'monts'), ('Sasaki', '#ffa400', 'montbold'),
                              ('  —  ', '#dbdee1', 'monts')], 'il y a 3 min'))
    pitch = 112
    key_y = p.get('key_y', 470)
    y_end = key_y - (len(rows) - 1) * pitch
    ts = p.get('t_stop', 26)
    u = _ease(t / float(ts))
    y_top = 150 + (y_end - 150) * u
    for i, (who, segs, quand) in enumerate(rows):
        y = y_top + i * pitch
        if y < 60 or y > H + 60: continue
        key = i == len(rows) - 1
        fill_poly(cv, _ui.rrect(492, y - 46, 1880, y + 46, 14), hexc('#2b2d31' if not key else '#3a1f24'))
        _avatar(cv, who, 556, y, 66)
        xe = _segments(cv, segs, 612, y, 42)
        if key: _pill(cv, xe + 6, y, 'ADMINISTRATEUR', '#da373c', 32)
        else: _ui.put_text(cv, quand, 1850, y, 'monts', 30, '#949ba4', anchor='rm')
        if key and t >= ts:
            k = 0.5 + 0.5 * math.sin((t - ts) * 0.6)
            cv2.polylines(cv, [np.round(_ui.rrect(488, y - 50, 1884, y + 50, 16) * 4).astype(np.int32)], True,
                          hexc('#ff3b30'), int(4 * (5 + 4 * k)), cv2.LINE_AA, 2)
    cv[0:94, 452:W] = hexc(SALON); cv[92:94, 452:W] = hexc('#26272b')
    _ui.put_text(cv, "Paramètres du serveur  ›  Journal d'audit", 492, 46, 'mont', 40, '#ffffff', anchor='lm')


def _champ_saisie(cv, texte, t_caret, placeholder='Envoyer un message dans #général'):
    fill_poly(cv, _ui.rrect(492, 950, 1880, 1040, 18), hexc(CHAMP))
    _ui.cv2_disc(cv, 546, 995, 24, hexc('#b5bac1'))
    _ui.put_text(cv, '+', 546, 993, 'montb', 40, CHAMP, anchor='cm')
    if texte:
        x = 594
        if texte.startswith('/'):
            cmd = texte.split(' ')[0]
            x = _pill(cv, 594, 995, cmd, '#5865f2', 36) + 12
            reste = texte[len(cmd):].strip()
            if reste: x = _segments(cv, [(reste, '#ffffff', 'montbold')], x, 995, 42)
        else:
            x = _segments(cv, [(texte, '#ffffff', 'monts')], x, 995, 42)
        if (t_caret // 8) % 2 == 0: cv[968:1022, int(x) + 4:int(x) + 8] = (255, 255, 255)
    else:
        _ui.put_text(cv, placeholder, 594, 995, 'monts', 38, '#6d6f78', anchor='lm')


def _message(cv, who, y, segs, size=44, nom=None, pill=None):
    _avatar(cv, who, 556, y + 34, 76)
    nom = nom or _ui.SUB.get(who, (who.capitalize(),))[0]
    xe = _segments(cv, [(nom, NOMS_ROLE.get(who, '#ffffff'), 'mont')], 616, y + 4, 40)
    if pill: xe = _pill(cv, xe + 14, y + 6, pill[0], pill[1], 24)
    _ui.put_text(cv, "aujourd'hui à 21:47", xe + 18, y + 6, 'monts', 28, '#949ba4', anchor='lm')
    _segments(cv, segs, 616, y + 62, size)


def _mode_ban(cv, t, p):
    _cadre(cv, '# général')
    y = 150
    for n in ('Nina', 'Yanis', 'Max', 'Lola', 'Sami', 'Tom'):
        _ligne_systeme(cv, 500, y, [(n, '#ffffff', 'montbold'), (' a été expulsé du serveur.', '#949ba4', 'monts')], 36)
        y += 62
    cmd = '/ban Metallix'
    t_type, t_send, t_err = p.get('t_type', 2), p.get('t_send', 18), p.get('t_err', 23)
    if t < t_send:
        nc = max(0, min(len(cmd), int((t - t_type) / 1.1) + 1)) if t >= t_type else 0
        _champ_saisie(cv, cmd[:nc], t)
    else:
        _champ_saisie(cv, '', t)
        _message(cv, 'evan', 560, [('/ban ', '#c9cdfb', 'montbold'), ('Metallix', '#ffffff', 'montbold')], 46)
    if t >= t_err:
        _bandeau(cv, 'ERREUR : UTILISATEUR INTROUVABLE', 800, t - t_err, sous='« Metallix » n\'est pas membre de ce serveur.')


def _mode_params(cv, t, p):
    _cadre(cv, 'Paramètres du serveur  ›  Membres', salon_actif=None)
    t_click, t_lock = p.get('t_click', 14), p.get('t_lock', 18)
    fill_poly(cv, _ui.rrect(520, 200, 1840, 520, 22), hexc('#2b2d31'))
    _avatar(cv, 'sasaki', 640, 300, 140)
    _ui.put_text(cv, 'Sasaki', 740, 270, 'montb', 64, '#ffa400', anchor='lm')
    x = _pill(cv, 744, 352, 'MEMBRE', '#4e5058', 30)
    _pill(cv, x + 14, 352, 'ADMIN (APPLI METALLIX)', '#da373c', 30)
    _ui.put_text(cv, 'Peut gérer les applications du serveur', 600, 450, 'monts', 34, '#b5bac1', anchor='lm')
    bx0, by0, bx1, by1 = 1420, 410, 1800, 490
    press = 0 <= t - t_click < 3
    fill_poly(cv, _ui.rrect(bx0, by0, bx1, by1, 14), hexc('#a12d2f' if press else '#da373c'))
    _ui.put_text(cv, 'Retirer les droits', (bx0 + bx1) / 2, (by0 + by1) / 2, 'montbold', 36, '#ffffff', anchor='cm')
    u = _ease(t / float(max(1, t_click)))
    cx, cy = 1700 + (1600 - 1700) * u, 860 + (455 - 860) * u
    if t >= t_lock:
        cv[:] = (cv.astype(np.float32) * 0.45).astype(np.uint8)
        _bandeau(cv, 'PARAMÈTRES : VERROUILLÉS PAR METALLIX', 700, t - t_lock, col='#8f0f16')
    _curseur(cv, cx, cy, t - t_click)


def _interrupteur(cv, x, y, on, col_on='#23a55a'):
    fill_poly(cv, _ui.rrect(x, y - 34, x + 124, y + 34, 34), hexc(col_on if on else '#80848e'))
    _ui.cv2_disc(cv, x + (90 if on else 34), y, 27, (255, 255, 255))


def _mode_antiraid(cv, t, p):
    _cadre(cv, 'Paramètres du serveur  ›  Sécurité', salon_actif=None)
    t_click, t_non, t_inv = p.get('t_click', 10), p.get('t_non', 15), p.get('t_inv', 24)
    fill_poly(cv, _ui.rrect(520, 150, 1840, 360, 22), hexc('#2b2d31'))
    _ui.put_text(cv, 'Mode anti-raid', 580, 215, 'montb', 56, '#ffffff', anchor='lm')
    _ui.put_text(cv, 'Bloque les arrivées et expulse les intrus.', 580, 295, 'monts', 34, '#b5bac1', anchor='lm')
    on = t_click <= t < t_non
    _interrupteur(cv, 1640, 255, on)
    if t >= t_non and t - t_non < 6:
        fill_poly(cv, _ui.rrect(1630, 215, 1774, 295, 40), hexc('#f23f43'), 0.6 * (1 - (t - t_non) / 6.0))
    u = _ease(t / float(max(1, t_click)))
    _curseur(cv, 1760 + (1700 - 1760) * u, 760 + (262 - 760) * u, t - t_click)
    # le salon, en dessous
    fill_poly(cv, _ui.rrect(520, 410, 1840, 1030, 22), hexc('#2b2d31'), 0.85)
    _ui.put_text(cv, '# général', 560, 460, 'mont', 36, '#949ba4', anchor='lm')
    if t >= t_non:
        k = 1.0 + 0.2 * max(0.0, 1 - (t - t_non) / 3.0)
        _message(cv, 'metallix', 530, [('non.', '#ffffff', 'montb')], int(66 * k), pill=('???', '#d00000'))
    if t >= t_inv:
        _ligne_systeme(cv, 560, 740, [('Invitations : ', '#f23f43', 'mont'), ('désactivées', '#f23f43', 'mont')], 50)
        _ui.put_text(cv, 'par Metallix', 624, 800, 'monts', 32, '#949ba4', anchor='lm')


PNJ_NOMS = ('Kévin', 'Inès', 'Nina', 'Yanis', 'Max', 'Lola', 'Sami', 'Tom', 'Mehdi', 'Clara', 'Lucas', 'Sofia', 'Rayan', 'Emma',
            'Noah', 'Léa', 'Adam', 'Chloé', 'Ilyes', 'Manon', 'Hugo', 'Jade', 'Enzo', 'Lina', 'Nathan', 'Zoé', 'Bilal', 'Camille')


def _mode_membres(cv, t, p):
    _cadre(cv, 'Membres', salon_actif='général')
    n0, n1 = p.get('n0', 612), p.get('n1', 87)
    tdur = p.get('t_vide', 26)
    u = _ease(t / float(tdur))
    nn = int(round(n0 + (n1 - n0) * u))
    col_x = [520, 1000, 1480]
    y = 150
    _ui.put_text(cv, 'PROPRIÉTAIRE — 1', 520, y, 'montbold', 30, '#949ba4', anchor='lm')
    _avatar(cv, 'evan', 548, y + 60, 56)
    _ui.put_text(cv, 'Evan', 594, y + 60, 'mont', 40, '#f0b232', anchor='lm')
    cw = np.array([[0, 0], [8, -12], [16, 0], [24, -12], [32, 0], [32, 10], [0, 10]], np.float32) + [594 + _ui.text_w('Evan', 'mont', 40) + 14, y + 56]
    fill_poly(cv, cw, hexc('#f0b232'))
    _ui.put_text(cv, 'FONDATEUR — 1', 1000, y, 'montbold', 30, '#949ba4', anchor='lm')
    _avatar(cv, 'ink', 1028, y + 60, 56); _ui.put_text(cv, 'Ink', 1074, y + 60, 'mont', 40, '#e67e22', anchor='lm')
    _ui.put_text(cv, 'STAFF — 2', 1480, y, 'montbold', 30, '#949ba4', anchor='lm')
    _avatar(cv, 'ashura', 1508, y + 60, 56); _ui.put_text(cv, 'Ashura', 1554, y + 60, 'mont', 40, '#3aa0ff', anchor='lm')
    _avatar(cv, 'luna', 1508, y + 130, 56); _ui.put_text(cv, 'Luna', 1554, y + 130, 'mont', 40, '#3aa0ff', anchor='lm')
    y2 = 360
    _ui.put_text(cv, f'MEMBRES — {nn}', 520, y2, 'montbold', 34, '#f23f43' if u > 0 else '#949ba4', anchor='lm')
    heros = [('darky', 'Darky'), ('erzo', 'Erzo'), ('hanane', 'Hanane'), ('sasaki', 'Sasaki')]
    for i, (k, nm) in enumerate(heros):
        cx = col_x[i % 3]; cy = y2 + 70 + (i // 3) * 70
        _avatar(cv, k, cx + 28, cy, 52); _ui.put_text(cv, nm, cx + 70, cy, 'montbold', 38, '#dbdee1', anchor='lm')
    r = np.random.default_rng(4)
    ordre = r.permutation(len(PNJ_NOMS))
    for j, nm in enumerate(PNJ_NOMS):
        i = j + len(heros)
        cx = col_x[i % 3]; cy = y2 + 70 + (i // 3) * 70
        if cy > H - 30: break
        tg = 2 + ordre[j] * (tdur - 4) / len(PNJ_NOMS)          # chaque pseudo part à son tour
        if t >= tg + 4: continue
        al = 1.0 if t < tg else max(0.0, 1 - (t - tg) / 4.0)
        dx = 0 if t < tg else (t - tg) * 22
        col = ['#9ab0d8', '#e8a0b0', '#a8d8a0', '#f0c890', '#c0a8e0', '#f4b6c2'][j % 6]
        _avatar_initiale(cv, cx + 28 + dx, cy, 26, col, nm[0], al)
        _ui.put_text(cv, nm, cx + 70 + dx, cy, 'monts', 38, '#f23f43' if t >= tg else '#949ba4', anchor='lm', alpha=al)


MODES = dict(audit=_mode_audit, ban=_mode_ban, params=_mode_params, antiraid=_mode_antiraid, membres=_mode_membres)


def ui_discord(dst, f, p):
    """p: mode, t, zoom (1.0), pousse (par image), foc=(x, y) px, secousses=[(t, amplitude px)] + paramètres du mode"""
    t = p['t']
    cv = np.empty((H, W, 3), np.uint8)
    MODES[p['mode']](cv, t, p)
    sc = p.get('zoom', 1.0) * (1.0 + p.get('pousse', 0.0) * t)
    fx_, fy_ = p.get('foc', (W * 0.6, H * 0.45))
    ox = oy = 0.0
    for (t0, amp) in p.get('secousses', ()):
        if t >= t0:
            a = amp * (0.7 ** (t - t0))
            if a > 0.5:
                ox += a * (1 if (t * 7 + t0) % 2 else -1) * 0.6
                oy += a * (1 if (t * 3 + t0) % 3 else -1)
    M = np.array([[sc, 0, (1 - sc) * fx_ + ox], [0, sc, (1 - sc) * fy_ + oy]], np.float32)
    out = cv2.warpAffine(cv, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a = p.get('alpha', 1.0)
    if a >= 0.999: dst[:] = out
    else: dst[:] = (out.astype(np.float32) * a + dst * (1 - a)).astype(np.uint8)


# =========================================================================================== « en train d'écrire… »
def ui_ecrit(dst, f, p):
    """barre de message compacte en bas à gauche + « • • • Metallix est en train d'écrire… » (rouge) ; puis (t >= msg) son
    message « Bienvenue. » en PLEIN ÉCRAN (insert : le salon #général, le message qui claque). p: t, msg (images depuis
    l'apparition), texte ('Bienvenue.')"""
    t = p['t']
    msg = p.get('msg', 10 ** 9)
    if t < msg:
        x0, x1 = W * 0.045, W * 0.50
        by0 = H * 0.765; bh = 90
        fill_poly(dst, _ui.rrect(x0 - 22, H * 0.735, x1 + 22, H * 0.968, 24), hexc(SALON), 0.80)
        fill_poly(dst, _ui.rrect(x0, by0, x1, by0 + bh, 18), hexc(_ui.KIT['card']), 0.96)
        _ui.cv2_disc(dst, x0 + 50, by0 + bh / 2, 23, hexc(_ui.KIT['muted']))
        _ui.put_text(dst, '+', x0 + 50, by0 + bh / 2 - 2, 'montbold', 40, _ui.KIT['card'], anchor='cm')
        _ui.put_text(dst, 'Envoyer un message dans #général', x0 + 96, by0 + bh / 2, 'monts', 36, _ui.KIT['muted'], anchor='lm')
        ty = by0 + bh + 38
        for i in range(3):
            ph = ((t / 16.0) - i * 0.18) % 1.0
            jump = max(0.0, math.sin(ph * 2 * math.pi)) * 9
            lum = 0.6 + 0.4 * max(0.0, math.sin(ph * 2 * math.pi))
            col = tuple(v * lum for v in hexc(ROUGE))
            _ui.cv2_disc(dst, x0 + 20 + i * 26, ty - jump, 9.0, col)
        tx = x0 + 20 + 3 * 26 + 14
        _ui.put_text(dst, 'Metallix', tx, ty, 'mont', 42, ROUGE, anchor='lm')
        _ui.put_text(dst, " est en train d'écrire…", tx + _ui.text_w('Metallix', 'mont', 42), ty, 'montbold', 42, '#ff6a5c', anchor='lm')
        return
    tm = t - msg
    # plein écran : le salon #général, sombre ; le message de Metallix au centre
    dst[:] = (dst.astype(np.float32) * 0.10 + np.array(hexc(SALON), np.float32) * 0.90).astype(np.uint8)
    fill_poly(dst, _ui.rrect(-4, -4, W + 4, 92, 2), hexc(_ui.KIT['card']), 0.9)
    _ui.put_text(dst, '#  général', 60, 46, 'montbold', 40, '#dbdee1', anchor='lm')
    k = 1.0 + 0.30 * max(0.0, 1 - tm / 3.0)
    sh = (6 if tm < 2 else 0) * (1 if tm % 2 == 0 else -1)
    cx0, my = W * 0.20 + sh, H * 0.42
    _ui.cv2_disc(dst, cx0 + 80, my + 80, 92, hexc('#d00000'))
    over_pm(dst, _ui.avatar_pm('metallix', 168, '#1e1f22'), int(cx0 - 4), int(my - 4))
    tx = cx0 + 210
    _ui.put_text(dst, 'Metallix', tx, my + 18, 'mont', 64, ROUGE, anchor='lm')
    xe = tx + _ui.text_w('Metallix', 'mont', 64)
    _ui.role_pill(dst, xe + 20, my - 4, 'intrus', 34)
    txt = p.get('texte', 'Bienvenue.')
    if tm < 3:
        glow(dst, tx + 330, my + 140, 620, 170, color=(40, 40, 255), gain=0.6 * (1 - tm / 3.0))
    _ui.put_text(dst, txt, tx, my + 140, 'montb', int(150 * k), '#ffffff', anchor='lm')
    by0 = H * 0.86; bh = 90
    fill_poly(dst, _ui.rrect(W * 0.05, by0, W * 0.95, by0 + bh, 18), hexc(_ui.KIT['card']), 0.96)
    _ui.put_text(dst, 'Envoyer un message dans #général', W * 0.05 + 60, by0 + bh / 2, 'monts', 36, _ui.KIT['muted'], anchor='lm')


_fx.FX['s04_pnj'] = fx_pnj
_ui.UI['s04_compteur'] = ui_compteur
_ui.UI['s04_notif'] = ui_notif
_ui.UI['s04_discord'] = ui_discord
_ui.UI['s04_ecrit'] = ui_ecrit
