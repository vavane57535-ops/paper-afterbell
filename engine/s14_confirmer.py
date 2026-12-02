"""Effets propres à la SCÈNE 14 « Confirmer » (scenes/s14_confirmer.py) — ajoutés au moteur SANS modifier ses fichiers : ils
s'enregistrent dans fx.FX et ui.UI à l'import (le rendu par morceaux part d'un fork : les processus en héritent).

  fx 's14_cage'      CAGE DE BANNISSEMENT de Metallix (dessin repris de s13_cage, recopié ici) ATTACHÉE au perso (attach=a :
                     elle suit sa place et sa profondeur, même quand un cadrage triche) ; part='back' (couche 'under') /
                     'front' (couche 'over', + « BANNISSEMENT DANS n » au-dessus). Le compte est piloté par la scène :
                     p n (chiffre), blink (compte figé : il clignote), tick_f / f0 (le chiffre « tape » à chaque seconde),
                     van (âge où la cage se défait en pixels rouges qui s'envolent).
  ui 's14_fenetre'   FENÊTRE « Transférer la propriété » (reprise de s09_transfert, élargie pour un texte de 2-3 lignes) :
                     curseur piloté par images-clés (path) + tremblement (trem), clic (t_clic), zoom (très gros plan sur le
                     bouton : zoom, focus), version souvenir (sepia : plein écran sépia, grain).
  ui 's14_liste'     LISTE DES MEMBRES : la couronne change de nom (Evan -> Metallix, Evan redescend parmi les membres) ;
                     message système « La propriété du serveur a été transférée à Metallix. »
  ui 's14_banniere'  ÉCRAN DE METALLIX (rouge) : « SUPPRESSION DU SERVEUR EN COURS : 09:00 » / « CORBEILLE INCLUSE ».
  ui 's14_salons'    LISTE DES SALONS : « # règles » rougit et s'efface en pixels, la liste se resserre.
  fx 's14_chiffres'  le compte à rebours « 09:00 » qui s'allume DANS LE NOYAU de Metallix (attach=M, off='core').
  fx 's14_cadran'    le cadran de la tour (vue cour, au fond) qui devient le compte à rebours (net, lueur, chiffres).
Couleurs des paramètres : BGR (comme le reste du moteur) sauf les '#rrggbb'. Textes : jamais rognés (recalés dans l'image)."""
import math
import numpy as np
import cv2
from . import fx as _fx, ui as _ui, gfx
from .gfx import W, H, rng, hexc, glow, fill_poly, ease

RED = hexc('#ff2a1a'); WHITE = (250.0, 250.0, 255.0)


def _e(u, p=3):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** p


# ------------------------------------------------------------------------------------------- la cage
def _bar(dst, cam, x, y0, y1, w, col, alpha, jx=0.0):
    a = cam.w2s(x - w + jx, y0); b = cam.w2s(x + w + jx, y0); c = cam.w2s(x + w + jx, y1); d = cam.w2s(x - w + jx, y1)
    pts = np.array([a, b, c, d], np.float32)
    fill_poly(dst, pts, col, alpha * 0.55, blur=max(1.0, cam.z * 0.9), additive=True)
    fill_poly(dst, pts, col, alpha)
    a = cam.w2s(x - w * 0.35 + jx, y0); b = cam.w2s(x + w * 0.35 + jx, y0); c = cam.w2s(x + w * 0.35 + jx, y1); d = cam.w2s(x - w * 0.35 + jx, y1)
    fill_poly(dst, np.array([a, b, c, d], np.float32), WHITE, alpha * 0.85)


def _rail(dst, cam, x0, x1, y, h, col, alpha):
    a = cam.w2s(x0, y - h); b = cam.w2s(x1, y - h); c = cam.w2s(x1, y + h); d = cam.w2s(x0, y + h)
    pts = np.array([a, b, c, d], np.float32)
    fill_poly(dst, pts, col, alpha * 0.5, blur=max(1.0, cam.z * 1.2), additive=True)
    fill_poly(dst, pts, hexc('#3a0a10'), alpha)
    a = cam.w2s(x0, y - h * 0.3); b = cam.w2s(x1, y - h * 0.3); c = cam.w2s(x1, y + h * 0.3); d = cam.w2s(x0, y + h * 0.3)
    fill_poly(dst, np.array([a, b, c, d], np.float32), col, alpha)


def _cage_vanish(dst, cam, t, seed, p, part):
    """la cage se défait : les barreaux éclatent en carrés rouges qui s'envolent et s'éteignent (18 images)"""
    if t >= 20: return
    x, y = p['x'], p['y']; w, h = p['w'], p['h']
    if part == 'back':
        if t < 4: glow(dst, *cam.w2s(x, y + h * 0.5), w * cam.z * 1.3, h * cam.z * 0.9, color=WHITE, gain=0.8 * (1 - t / 4.0))
        return
    r = rng(seed * 7 + 11)
    nb = int(p.get('bars', 7))
    k = 1.0 - t / 20.0
    for i in range(nb):
        bx = x - w / 2 + w * i / (nb - 1)
        for j in range(9):
            yy = y + h * (j + 0.5) / 9
            vx = (r.random() - 0.5) * 1.6 + (bx - x) * 0.05
            vy = 0.4 + r.random() * 1.4
            px = bx + vx * t
            py = yy + vy * t - 0.02 * t * t
            s = max(0.5, w * 0.03) * (0.6 + r.random() * 0.8) * (0.4 + 0.6 * k)
            col = RED if r.random() < 0.7 else hexc('#ffb0a0')
            X, Y = cam.w2s(px, py)
            sz = max(1.5, s * cam.z)
            fill_poly(dst, np.array([(X - sz, Y - sz), (X + sz, Y - sz), (X + sz, Y + sz), (X - sz, Y + sz)], np.float32), col, 0.9 * k)
    if t < 6:
        glow(dst, *cam.w2s(x, y + h * 0.5), w * cam.z * 1.1, h * cam.z * 0.8, color=RED, gain=0.6 * (1 - t / 6.0))


@_fx.fx('s14_cage')
def fx_cage(dst, cam, age, dur, seed, p):
    if p.get('hide'): return                                            # perso caché dans ce plan : sa cage aussi
    x, y = p['x'], p['y']; w, h = p.get('w', 30.0), p.get('h', 40.0)
    part = p.get('part', 'front')
    van = p.get('van')
    if van is not None and age >= van:
        _cage_vanish(dst, cam, age - van, seed, p, part)
        return
    al = p.get('alpha', 1.0) * (0.85 + 0.15 * math.sin(age * 0.9))
    col = RED
    nb = int(p.get('bars', 7))
    xs = [x - w / 2 + w * i / (nb - 1) for i in range(nb)]
    bw = max(0.55, w * 0.028)
    if part == 'back':
        glow(dst, *cam.w2s(x, y + 1), w * cam.z * 0.9, w * cam.z * 0.18, color=col, gain=0.55 * al)
        for i, bx in enumerate(xs):
            if i % 2 == 1: _bar(dst, cam, bx - w * 0.06, y, y + h, bw * 0.8, col, al * 0.6)
        return
    for i, bx in enumerate(xs):
        if i % 2 == 0 or i == nb - 1: _bar(dst, cam, bx, y, y + h, bw, col, al)
    _rail(dst, cam, x - w / 2 - bw * 2, x + w / 2 + bw * 2, y + h, max(0.9, h * 0.035), col, al)
    _rail(dst, cam, x - w / 2 - bw * 2, x + w / 2 + bw * 2, y + 0.6, max(0.7, h * 0.025), col, al)
    if not p.get('label', True): return
    sx, sy = cam.w2s(x, y + h + p.get('lab_dy', 4.0))
    if not (0 <= cam.w2s(x, y)[0] <= W): return                      # cage hors champ : pas d'étiquette recalée au bord
    size = int(max(30, min(78, p.get('lab_k', 0.42) * h * cam.z / 2.4)))
    if p.get('lab_size'): size = int(p['lab_size'])
    n = int(p.get('n', 6))
    f = int(p.get('f0', 0)) + age
    alpha_t = 0.35 if (p.get('blink') and (f // 6) % 2 == 1) else 1.0
    txt = f"BANNISSEMENT DANS {n}"
    tw = _ui.text_w(txt, 'anton', size) + 10
    sx = min(max(sx, tw / 2 + 24), W - tw / 2 - 24); sy = max(24 + size * 0.6, min(H - size, sy - size * 0.7))
    sc = 1.0
    tt = f - int(p.get('tick_f', -100))
    if 0 <= tt < 5: sc = 1.0 + 0.3 * (1 - tt / 5.0)                           # le chiffre « tape » à chaque seconde
    _ui.put_text(dst, txt, sx, sy, 'anton', size, '#ff4a3a', 5, '#1a0406', anchor='cm', alpha=alpha_t, scale=sc)


# ------------------------------------------------------------------------------------------- la fenêtre de transfert
_POINTEUR = np.array([(0, 0), (0, 46), (11, 35), (19, 54), (27, 50), (19, 32), (34, 32)], np.float32)


def _fen_geom(p):
    """géométrie de la fenêtre en px écran (zoom 1) : boîte, lignes de la question, boutons"""
    bw = 1240.0
    pad = 46.0
    av = 112.0 if p.get('avatar') else 0.0
    tx0 = pad + (av + 32 if av else 0)
    maxw = bw - pad - tx0
    q = p.get('texte') or f"Transférer la propriété à {p.get('cible', 'Evan')} ?"
    lines = _ui.wrap(q, 'monts', 40, maxw)[:3]
    body = max(av + 10, len(lines) * 54 + 58)
    bh = 96 + body + 30 + 118
    x0 = W / 2 - bw / 2
    y0 = H * 0.43 - bh / 2
    fy = y0 + bh - 118
    bh_ = 78.0
    by0 = fy + (118 - bh_) / 2
    cw = 270.0
    cx1 = x0 + bw - pad; cx0 = cx1 - cw
    ax1 = cx0 - 26; ax0 = ax1 - 230
    return dict(x0=x0, y0=y0, x1=x0 + bw, y1=y0 + bh, fy=fy, pad=pad, av=av, tx0=x0 + tx0, lines=lines, by0=by0, bh_=bh_,
                conf=(cx0, cx1), ann=(ax0, ax1))


def _cur_pt(G, name):
    if name == 'confirmer': return ((G['conf'][0] + G['conf'][1]) / 2 + 34, G['by0'] + G['bh_'] / 2 + 12)
    if name == 'annuler': return ((G['ann'][0] + G['ann'][1]) / 2 + 20, G['by0'] + G['bh_'] / 2 + 12)
    if name == 'depart': return (W * 0.86, H * 0.97)
    if name == 'entre': return ((G['ann'][1] + G['conf'][0]) / 2 + 8, G['by0'] + G['bh_'] / 2 + 16)
    return name


def _interp_path(path, t, G):
    """path = [(t, point)] (point = 'confirmer' | 'annuler' | 'depart' | 'entre' | (x, y)) ; interpolation douce"""
    if not path: return _cur_pt(G, 'confirmer')
    if t <= path[0][0]: return _cur_pt(G, path[0][1])
    for (ta, a), (tb, b) in zip(path, path[1:]):
        if ta <= t < tb:
            u = ease((t - ta) / max(1.0, tb - ta), 'io')
            A, B = _cur_pt(G, a), _cur_pt(G, b)
            return (A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u)
    return _cur_pt(G, path[-1][1])


def _keyval(keys, t, default=0.0):
    if not keys: return default
    if t <= keys[0][0]: return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if ta <= t < tb: return a + (b - a) * (t - ta) / max(1.0, tb - ta)
    return keys[-1][1]


def _draw_fenetre(dst, p, t, k, s, ox, oy):
    """dessine la fenêtre ; s = échelle, (ox, oy) = translation (écran = ox + x*s)"""
    G = _fen_geom(p)
    T = lambda x, y: (ox + x * s, oy + y * s)
    R = lambda x0, y0, x1, y1, r: _ui.rrect(*T(x0, y0), *T(x1, y1), r * s)
    x0, y0, x1, y1, fy, pad = G['x0'], G['y0'], G['x1'], G['y1'], G['fy'], G['pad']
    fill_poly(dst, R(x0 + 8, y0 + 12, x1 + 8, y1 + 12, 20), (0, 0, 0), 0.45 * k)
    fill_poly(dst, R(x0, y0, x1, y1, 20), hexc('#313338'), 0.98 * k)
    fill_poly(dst, R(x0, fy, x1, y1, 20), hexc('#2b2d31'), k)
    a, b = T(x0, fy), T(x1, fy + 24)
    fill_poly(dst, np.array([a, (b[0], a[1]), b, (a[0], b[1])], np.float32), hexc('#2b2d31'), k)
    txt_on = p.get('textes', True)
    if txt_on:
        _ui.put_text(dst, p.get('titre', 'Transférer la propriété'), *T(x0 + pad, y0 + 40), 'montbold', int(48 * s), '#f2f3f5', alpha=k)
    av = p.get('avatar') if txt_on else None
    ty = y0 + 124
    if av:
        d = G['av']
        ring = p.get('ring', '#d00000')
        cx_, cy_ = T(x0 + pad + d / 2, ty + d / 2)
        _ui.cv2_disc(dst, cx_, cy_, (d / 2 + 5) * s, hexc(ring), k)
        pm = _ui.avatar_pm(av, int(d * s), '#1e1f22')
        _ui.over_pm(dst, pm, int(cx_ - d * s / 2), int(cy_ - d * s / 2), k)
    yy = ty + (4 if len(G['lines']) > 1 else 22)
    for ln in (G['lines'] if txt_on else ()):
        _ui.put_text(dst, ln, *T(G['tx0'], yy), 'monts', int(40 * s), '#dbdee1', alpha=k)
        yy += 54
    if txt_on:
        _ui.put_text(dst, p.get('avert', 'Cette action est irréversible.'), *T(G['tx0'], yy + 8), 'montbold', int(36 * s), '#f23f43', alpha=k)
    # boutons
    t_clic = p.get('t_clic', 10 ** 6)
    clic = 0 <= t - t_clic < 6
    (cx0, cx1), by0, bh_ = G['conf'], G['by0'], G['bh_']
    hov = p.get('hover_conf', 0.0)
    col = '#a12828' if clic else ('#e0484c' if hov > 0.5 else '#da373c')
    fill_poly(dst, R(cx0, by0, cx1, by0 + bh_, 12), hexc(col), k)
    _ui.put_text(dst, 'Confirmer', *T((cx0 + cx1) / 2, by0 + bh_ / 2), 'montbold', int(38 * s), '#ffffff', anchor='cm', alpha=k)
    ax0, ax1 = G['ann']
    _ui.put_text(dst, 'Annuler', *T((ax0 + ax1) / 2, by0 + bh_ / 2), 'mont', int(38 * s), '#dbdee1', anchor='cm', alpha=k)
    if 0 <= t - t_clic < 10:
        u = (t - t_clic) / 10.0
        cx_, cy_ = T((cx0 + cx1) / 2 + 34, by0 + bh_ / 2 + 12)
        _ui.cv2_circle(dst, cx_, cy_, (20 + 80 * u) * s, (255, 255, 255), max(2, int(4 * s)), 0.65 * (1 - u) * k)
    # curseur
    if p.get('curseur', True):
        px, py = _interp_path(p.get('path'), t, G)
        amp = _keyval(p.get('trem'), t, 0.0)
        if amp > 0:
            r = rng(int(p.get('seed', 3)) * 977 + t * 13)
            px += (math.sin(t * 1.9) * 0.6 + (r.random() - 0.5) * 0.9) * amp
            py += (math.cos(t * 2.3) * 0.5 + (r.random() - 0.5) * 0.9) * amp
        sc = 0.86 if clic and t - t_clic < 3 else 1.0
        P = _POINTEUR * sc * s + np.array(T(px, py), np.float32)
        gfx.fill_poly(dst, P + np.array([3 * s, 4 * s], np.float32), (0, 0, 0), 0.35 * k)
        gfx.line_mask_draw(dst, [np.vstack([P, P[:1]])], (0, 0, 0), width=max(3.0, 5 * s), alpha=k, additive=False)
        gfx.fill_poly(dst, P, (255, 255, 255), k)
    return G


def _sepia(dst, amt=1.0, seed=0):
    g = cv2.cvtColor(dst, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    sep = np.stack([g * 150 + 40, g * 200 + 35, g * 230 + 30], -1)              # B, G, R : sépia clair
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1.0 - 0.45 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    sep *= np.clip(v, 0.35, 1.0)[..., None]
    r = np.random.default_rng(seed)
    sep += r.normal(0, 7, (H // 4, W // 4, 1)).repeat(4, 0).repeat(4, 1)
    out = dst.astype(np.float32) * (1 - amt) + sep * amt
    dst[:] = np.clip(out, 0, 255).astype(np.uint8)


def ui_fenetre(dst, f, p):
    """p: t, dur, cible / texte, avatar, t_clic, t_ferme, voile, path=[(t, point)], trem=[(t, px)], zoom=[(t, z)],
    focus='confirmer' (point fixé au centre de l'écran quand zoom > 1), sepia (souvenir plein écran), ouverture (images)"""
    t = p['t']; dur = p.get('dur', 90)
    ta = t + int(p.get('tabs', 0))                     # temps absolu (images de la scène) : path, trem, t_clic, t_ferme
    t_clic = p.get('t_clic', 10 ** 6)
    t_ferme = p.get('t_ferme', t_clic + 12)
    oo = p.get('ouverture', 6)
    k_in = _e((t + 1) / float(oo)) if oo else 1.0
    k_out = 1.0 - _e((ta - t_ferme) / 6.0) if ta >= t_ferme else 1.0
    k = min(k_in, k_out, max(0.0, (dur - t) / 3.0) if p.get('fin_douce', True) else 1.0)
    if k <= 0.01: return
    if p.get('sepia'):
        dst[:] = (dst.astype(np.float32) * 0.35 + np.array([30, 40, 52], np.float32) * 0.65).astype(np.uint8)
    v = p.get('voile', 0.45) * k
    if v > 0 and not p.get('sepia'):
        dst[:] = (dst.astype(np.float32) * (1 - v)).astype(np.uint8)
    z = _keyval(p.get('zoom'), t, 1.0)
    G = _fen_geom(p)
    if z > 1.001:
        fx_, fy_ = _cur_pt(G, p.get('focus', 'confirmer'))
        fx_ -= 30; fy_ -= 10
        ox, oy = W / 2 - fx_ * z, H / 2 - fy_ * z
    else:                                              # échelle de base et place de la fenêtre (centre en px écran)
        z = float(p.get('echelle', 1.0))
        pcx, pcy = p.get('pos', (W / 2, H * 0.43))
        ox, oy = pcx - (W / 2) * z, pcy - (H * 0.43) * z + (1 - k_in) * 26
    _draw_fenetre(dst, p, ta, k, z, ox, oy)
    if p.get('sepia'): _sepia(dst, 1.0, seed=f)


# ------------------------------------------------------------------------------------------- liste des membres
def _couronne(dst, x, y, s, col, a):
    pts = np.array([(0, 18), (0, 4), (7, 11), (13, 0), (19, 11), (26, 4), (26, 18)], np.float32) * s + np.array([x, y], np.float32)
    fill_poly(dst, pts, hexc(col), a)


def ui_liste(dst, f, p):
    """p: t, dur, t_swap (la couronne change de nom), t_msg (message système), x0"""
    t = p['t']; dur = p.get('dur')
    al = min(1.0, (t + 1) / 5.0)
    if dur is not None: al *= min(1.0, max(0.0, (dur - t) / 6.0))
    if al <= 0.01: return
    ks = _e((t - p.get('t_swap', 10 ** 6)) / 10.0, 2) if t >= p.get('t_swap', 10 ** 6) else 0.0
    x0 = p.get('x0', W * 0.695); x1 = W * 0.965
    y0 = H * 0.15
    row, head, av = 66, 46, 50
    membres = ['ashura', 'luna', 'erzo', 'hanane', 'sasaki']
    items = [('h', 'PROPRIÉTAIRE — 1', 1.0, None)]
    items.append(('o', None, 1.0, None))
    items.append(('h', f"MEMBRES — {5 + (1 if ks > 0.5 else 0)}", 1.0, None))
    items.append(('m', 'evan', ks, 'membre'))
    for m_ in membres: items.append(('m', m_, 1.0, 'membre'))
    y = y0 + 22
    rows = []
    for kind, a, k, role in items:
        hh = head if kind == 'h' else row * (k if kind == 'm' else 1.0)
        rows.append((kind, a, y, hh, k, role))
        y += hh + (8 if kind == 'o' else 0)
    y1 = y + 14
    fill_poly(dst, _ui.rrect(x0 + 8, y0 + 10, x1 + 8, y1 + 10, 22), (0, 0, 0), 0.35 * al)
    fill_poly(dst, _ui.rrect(x0, y0, x1, y1, 22), hexc(_ui.KIT['card2']), 0.94 * al)
    for kind, a, yy, hh, k, role in rows:
        if kind == 'h':
            _ui.put_text(dst, a, x0 + 30, yy + hh * 0.5, 'montbold', 30, _ui.KIT['muted'], anchor='lm', alpha=al)
            continue
        cy = yy + hh * 0.5
        if kind == 'o':                                         # la ligne du propriétaire : Evan, puis Metallix
            for who, kk in (('evan', 1 - ks), ('metallix', ks)):
                if kk <= 0.02: continue
                col = '#f0b232' if who == 'evan' else '#ff4a3a'
                dy = (1 - kk) * (row * 0.6) * (1 if who == 'evan' else -1)
                pm = _ui.avatar_pm(who, av, _ui.KIT['card2'])
                gfx.over_pm(dst, pm, int(x0 + 30), int(cy + dy - av / 2), al * kk)
                nm = _ui.SUB.get(who, (who.capitalize(),))[0]
                _ui.put_text(dst, nm, x0 + 30 + av + 18, cy + dy, 'mont', 40, col, anchor='lm', alpha=al * kk)
                _couronne(dst, x0 + 30 + av + 30 + _ui.text_w(nm, 'mont', 40), cy + dy - 12, 1.0, '#f0b232', al * kk)
            continue
        if hh < 4 or k <= 0.05: continue
        sc = min(1.0, hh / row)
        col = _ui.ROLES.get(role, ('', '#99aab5'))[1]
        pm = _ui.avatar_pm(a, av, _ui.KIT['card2'])
        d_ = max(4, int(av * sc))
        pm2 = cv2.resize(pm, (d_, d_), interpolation=cv2.INTER_AREA) if d_ != av else pm
        gfx.over_pm(dst, pm2, int(x0 + 30), int(cy - d_ / 2), al * k)
        nm = _ui.SUB.get(a, (a.capitalize(),))[0]
        _ui.put_text(dst, nm, x0 + 30 + av + 18, cy, 'mont', max(8, int(40 * sc)), col, anchor='lm', alpha=al * k)
    tm = p.get('t_msg', 10 ** 6)
    if t >= tm:
        km = min(1.0, (t - tm + 1) / 5.0) * al
        sz = 46
        a1, a2 = 'La propriété du serveur a été transférée à ', 'Metallix.'
        wt = _ui.text_w(a1, 'montm', sz) + _ui.text_w(a2, 'mont', sz)
        bw = wt + 140
        bx0 = (W - bw) / 2; by0 = H * 0.80; bh = 100
        fill_poly(dst, _ui.rrect(bx0 + 8, by0 + 10, bx0 + bw + 8, by0 + bh + 10, 20), (0, 0, 0), 0.35 * km)
        fill_poly(dst, _ui.rrect(bx0, by0, bx0 + bw, by0 + bh, 20), hexc(_ui.KIT['card']), 0.96 * km)
        _couronne(dst, bx0 + 40, by0 + bh / 2 - 13, 1.1, '#f0b232', km)
        tx = bx0 + 98
        _ui.put_text(dst, a1, tx, by0 + bh / 2, 'montm', sz, _ui.KIT['text'], anchor='lm', alpha=km)
        _ui.put_text(dst, a2, tx + _ui.text_w(a1, 'montm', sz), by0 + bh / 2, 'mont', sz, '#ff4a3a', anchor='lm', alpha=km)


# ------------------------------------------------------------------------------------------- l'écran de Metallix
def ui_banniere(dst, f, p):
    """p: t, dur, l1, l2 ; apparaît en glitch (4 images), les chiffres clignotent une fois ; centrée, jamais rognée"""
    t = p['t']; dur = p.get('dur', 90)
    k = min(1.0, (t + 1) / 3.0) * min(1.0, max(0.0, (dur - t) / 5.0))
    if k <= 0.01: return
    l1 = p.get('l1', 'SUPPRESSION DU SERVEUR EN COURS : 09:00'); l2 = p.get('l2', 'CORBEILLE INCLUSE')
    s1 = _ui.fit_size(l1, 'anton', 92, W * 0.80); s2 = _ui.fit_size(l2, 'anton', 64, W * 0.80)
    w1 = _ui.text_w(l1, 'anton', s1); w2 = _ui.text_w(l2, 'anton', s2)
    bw = max(w1, w2) + 110; bh = s1 * 1.35 + s2 * 1.35 + 60
    cy = H * p.get('y', 0.30)
    x0, x1 = W / 2 - bw / 2, W / 2 + bw / 2
    y0, y1 = cy - bh / 2, cy + bh / 2
    if t < 4:                                                         # entrée en glitch : la boîte saute
        r = rng(t * 31 + 7)
        dx = (r.random() - 0.5) * 60
        x0 += dx; x1 += dx
    fill_poly(dst, np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32), hexc('#1a0306'), 0.86 * k)
    segs = [np.array([(x0, yy), (x1, yy)], np.float32) for yy in np.arange(y0 + 4, y1, 8)]
    gfx.line_mask_draw(dst, segs, hexc('#5a0a10'), width=2.0, alpha=0.35 * k, additive=False)
    gfx.line_mask_draw(dst, [np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], np.float32)], hexc('#ff2a1a'),
                       width=6, alpha=k, additive=False)
    glow(dst, W / 2, cy, bw * 0.6, bh * 0.8, color=hexc('#ff2a1a'), gain=0.18 * k)
    ya = y0 + 30 + s1 * 0.67; yb = ya + s1 * 0.67 + 26 + s2 * 0.67
    if t < 6:
        _ui.glitch_text(dst, l1, W / 2, ya, fname='anton', size=s1, fill='#ff4a3a', f=t, amt=1.0, seed=5, ghost='#ffffff', alpha=k)
        _ui.glitch_text(dst, l2, W / 2, yb, fname='anton', size=s2, fill='#ffd8d0', f=t, amt=1.0, seed=9, ghost='#ff3020', alpha=k)
    else:
        a1 = k if not (12 <= t < 30 and (t // 4) % 2 == 1) else 0.45 * k      # les chiffres clignotent deux fois
        _ui.put_text(dst, l1, W / 2, ya, 'anton', s1, '#ff4a3a', 5, '#1a0406', anchor='cm', alpha=a1)
        _ui.put_text(dst, l2, W / 2, yb, 'anton', s2, '#ffd8d0', 4, '#1a0406', anchor='cm', alpha=k)


# ------------------------------------------------------------------------------------------- la liste des salons
SALONS = ['règles', 'général', 'annonces', 'best-of', 'clips', 'mèmes']


def ui_salons(dst, f, p):
    """p: t, dur, t_del (le salon # règles rougit puis s'efface en pixels), x0"""
    t = p['t']; dur = p.get('dur', 90)
    al = min(1.0, (t + 1) / 5.0) * min(1.0, max(0.0, (dur - t) / 6.0))
    if al <= 0.01: return
    td = p.get('t_del', 10)
    u = (t - td) / 14.0                                               # 0..1 : effacement ; puis la ligne se replie
    kr = min(1.0, max(0.0, (t - td + 8) / 8.0))                       # il rougit juste avant
    kc = _e((t - td - 14) / 8.0, 2) if t >= td + 14 else 0.0
    x0 = W * 0.035; x1 = x0 + W * 0.27
    y0 = H * 0.15
    row = 68
    y = y0 + 70
    rows = []
    for i, s in enumerate(SALONS):
        hh = row * (1 - kc) if i == 0 else row
        rows.append((s, y, hh))
        y += hh
    y1 = y + 16
    fill_poly(dst, _ui.rrect(x0 + 8, y0 + 10, x1 + 8, y1 + 10, 22), (0, 0, 0), 0.35 * al)
    fill_poly(dst, _ui.rrect(x0, y0, x1, y1, 22), hexc(_ui.KIT['card2']), 0.94 * al)
    _ui.put_text(dst, 'SALONS TEXTUELS', x0 + 30, y0 + 40, 'montbold', 30, _ui.KIT['muted'], anchor='lm', alpha=al)
    for i, (s, yy, hh) in enumerate(rows):
        if hh < 4: continue
        cy = yy + hh / 2
        if i == 0:
            if u >= 1.0: continue
            col = tuple(np.array(hexc('#949ba4'), np.float32) * (1 - kr) + np.array(hexc('#ff4a3a'), np.float32) * kr)
            if kr > 0.2:
                fill_poly(dst, _ui.rrect(x0 + 14, yy + 6, x1 - 14, yy + hh - 6, 10), hexc('#5a1014'), 0.6 * al * (1 - max(0.0, u)))
            tmp = np.zeros((int(hh) + 4, int(x1 - x0), 3), np.uint8)
            colhex = '#%02x%02x%02x' % (int(col[2]), int(col[1]), int(col[0]))
            _ui.put_text(tmp, '#', 30, tmp.shape[0] / 2, 'mont', 42, colhex, anchor='lm')
            _ui.put_text(tmp, s, 72, tmp.shape[0] / 2, 'monts', 40, colhex, anchor='lm')
            m = tmp.max(2) > 8
            if u > 0:                                                  # effacement en pixels, de gauche à droite
                bs = 8
                hh_, ww_ = m.shape
                r = rng(97)
                for by in range(0, hh_, bs):
                    for bx in range(0, ww_, bs):
                        if not m[by:by + bs, bx:bx + bs].any(): continue
                        th = bx / ww_ * 0.7 + r.random() * 0.3
                        if u > th:
                            m[by:by + bs, bx:bx + bs] = False
                            tt = (u - th) * 14
                            if tt < 8:
                                X = x0 + bx + tt * (2 + r.random() * 3); Y = yy + by - tt * (1 + r.random() * 3)
                                fill_poly(dst, np.array([(X, Y), (X + bs, Y), (X + bs, Y + bs), (X, Y + bs)], np.float32),
                                          hexc('#ff4a3a'), al * (1 - tt / 8.0))
            sub = dst[int(yy):int(yy) + tmp.shape[0], int(x0):int(x1)]
            hh2 = min(sub.shape[0], tmp.shape[0]); ww2 = min(sub.shape[1], tmp.shape[1])
            mm = m[:hh2, :ww2]
            sub[:hh2, :ww2][mm] = (sub[:hh2, :ww2][mm] * (1 - al) + tmp[:hh2, :ww2][mm] * al).astype(np.uint8)
            continue
        _ui.put_text(dst, '#', x0 + 30, cy, 'mont', 42, '#80848e', anchor='lm', alpha=al)
        _ui.put_text(dst, s, x0 + 72, cy, 'monts', 40, '#949ba4', anchor='lm', alpha=al)
    if p.get('msg') and t >= td + 12:                                  # « # règles a été supprimé » sous la liste
        km = min(1.0, (t - td - 11) / 5.0) * al
        txt = p['msg']; sz = 40
        tw = _ui.text_w(txt, 'montbold', sz)
        mx0 = x0; mx1 = max(x1, x0 + tw + 60); my0 = y1 + 22; my1 = my0 + 74
        fill_poly(dst, _ui.rrect(mx0 + 6, my0 + 8, mx1 + 6, my1 + 8, 16), (0, 0, 0), 0.35 * km)
        fill_poly(dst, _ui.rrect(mx0, my0, mx1, my1, 16), hexc('#3a0a10'), 0.94 * km)
        rr = _ui.rrect(mx0, my0, mx1, my1, 16)
        gfx.line_mask_draw(dst, [np.vstack([rr, rr[:1]])], hexc('#ff2a1a'), width=3, alpha=km, additive=False)
        _ui.put_text(dst, txt, mx0 + 30, (my0 + my1) / 2, 'montbold', sz, '#ff6a5a', anchor='lm', alpha=km)


# ------------------------------------------------------------------------------------------- chiffres dans le noyau
@_fx.fx('s14_chiffres')
def fx_chiffres(dst, cam, age, dur, seed, p):
    """p: x, y (noyau, via attach + off='core'), size (hauteur des chiffres, unités monde), txt"""
    X, Y = cam.w2s(p['x'], p['y'])
    on = min(1.0, (age + 1) / 8.0)
    if age < 8 and age % 3 == 1: on *= 0.3                            # ils s'allument en grésillant
    k = on * min(1.0, max(0.0, (dur - age) / 4.0))
    if k <= 0.01: return
    sz = max(14, int(p.get('size', 4.0) * cam.z))
    pulse = 0.85 + 0.15 * math.sin(age * 0.35)
    glow(dst, X, Y, sz * 2.4, sz * 1.2, color=hexc('#ff2a1a'), gain=0.75 * k * pulse)
    glow(dst, X, Y, sz * 1.2, sz * 0.6, color=hexc('#ffd0c0'), gain=0.35 * k * pulse)
    _ui.put_text(dst, p.get('txt', '09:00'), X, Y, 'vt', int(sz * 1.25), '#ff5a40', max(2, sz // 14), '#2a0204', anchor='cm', alpha=k)
    if age < 6:
        glow(dst, X, Y, sz * 4, sz * 2, color=(255, 255, 255), gain=0.5 * (1 - age / 6.0))


# ------------------------------------------------------------------------------------------- le cadran de la tour
_CAD = {}


@_fx.fx('s14_cadran')
def fx_cadran(dst, cam, age, dur, seed, p):
    """p: on (âge où il devient le compte à rebours), txt ('09:00'), dof (sigma de base du plan), vue ('cour')"""
    from . import decor_ecole as de, decor_tour as dt
    cd = de._cam_dict(cam)
    if abs(cd.get('roll', 0.0)) > 0.01: return
    T = de.TOUR
    vue = p.get('vue', 'cour')
    P = de.Proj(cd, vue, 1.0, W, H, cd['shx'], cd['shy'])
    X, Y = P.pt(0.0, T['hor_y'], T['d'])
    r = T['hor_r'] * P.s(T['d'])
    if r < 6 or X < -r or X > W + r or Y < -r or Y > H + r: return
    on = p.get('on', 0)
    if age < on: return
    t = age - on
    txt = p.get('txt', '09:00')
    key = (txt, int(r * 4))
    spr = _CAD.get(key)
    if spr is None:
        R = int(r * 1.12) + 4
        c = de.Card(-R, R, -R, R, 1.0)
        c.ellipse(0, 0, r * 0.97, r * 0.97, de.C('#fbf6ec'), grain=0)
        c.pencil([(math.cos(a) * r * 0.97, math.sin(a) * r * 0.97) for a in np.linspace(0, 6.3, 40)], de.C('#1c1424'),
                 max(1.0, r * 0.04), 0.8, seed=3, wob=0.1, over=0)
        dt._txt(c, txt, 0, -r * 0.02, r * 0.42, de.C('#1c1424'), 1.0, 'Black')
        gl = np.zeros((c.h, c.w), np.float32)
        cv2.circle(gl, (R, R), int(r), 1.0, -1)
        gl = cv2.GaussianBlur(gl, (0, 0), max(1.0, r * 0.25))
        c.P += de.C('#ffffff')[None, None, :] * (gl * 0.25)[..., None]
        spr = c.pm8()
        if len(_CAD) > 24: _CAD.clear()
        _CAD[key] = spr
    sig = de.coc(vue, P.z, T['d'], p.get('dof', 1.0))
    img = de.soft_blur(spr, sig) if sig > 0.4 else spr
    h, w = img.shape[:2]
    if t < 10:                                                          # il s'allume : éclair blanc puis lueur rouge
        glow(dst, X, Y, r * 2.6, r * 2.6, color=(255, 255, 255), gain=0.9 * (1 - t / 10.0))
    k = min(1.0, (t + 1) / 4.0)
    if k < 1.0:
        img = (img.astype(np.float32) * k).astype(np.uint8)
    de._over(dst, img, int(round(X - w / 2)), int(round(Y - h / 2)))
    pulse = 0.6 + 0.4 * math.sin(t * 0.25)
    glow(dst, X, Y, r * 1.8, r * 1.8, color=hexc('#ff3a3a'), gain=0.22 * pulse)


_ui.UI['s14_fenetre'] = ui_fenetre
_ui.UI['s14_liste'] = ui_liste
_ui.UI['s14_banniere'] = ui_banniere
_ui.UI['s14_salons'] = ui_salons
