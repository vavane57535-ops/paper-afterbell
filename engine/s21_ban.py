"""Briques de la SCÈNE 21 « /ban » (scenes/s21_ban.py), ajoutées SANS modifier les autres fichiers du moteur : elles
s'enregistrent dans fx.FX, ui.UI et sprites.SKINS à l'import / à register() (le rendu part d'un fork : les processus héritent).

  register()        recoloration « or21 » : Evan DORÉ (même rampe que la scène 20, engine/s20_final.py, recopiée ici pour ne
                    pas écrire dans work/s20) : les bleus saturés du corps -> 5 tons d'or, yeux verts -> rouges.
  fx 's21_scan'     LE SCAN DU SERVEUR, BLEU (l'interface des héros, pas la vue rouge de Metallix) posé sur une cible :
                    crochets qui se resserrent, ligne de balayage qui descend, puis une FICHE à côté (lignes tapées une à une,
                    dernière ligne tamponnée). Jamais rognée : la fiche se pose du côté qui a de la place, dans l'écran.
  fx 's21_ciel'     le ciel abîmé par la suppression : fissures rouge-rose (cœur clair) et pavés de pixels manquants, qui se
                    REFERMENT (repair 0..1) avec un reflet doré qui balaie le ciel. Couche 'under' (sur le décor, sous les persos).
  ui 's21_salons'   insert plein écran façon Discord : la LISTE DES SALONS avec des trous (#bienvenue, #règles, #annonces,
                    #best-of, #memes : cadres en pointillé, nom fantôme barré), #général ouvert à droite (message de ban +
                    arrivées) ; t_focus : le trou de #bienvenue s'éclaire ; zoom / pousse / foc comme s19_discord.
Couleurs des paramètres : BGR sauf les '#rrggbb'."""
import os, math, colorsys
import numpy as np
import cv2
from . import fx as _fx, ui as _ui, sprites, paths
from .gfx import W, H, hexc, fill_poly, glow, line_mask_draw, rng

ROOT = paths.ROOT
GOLD = [(255, 244, 150), (255, 226, 92), (246, 196, 44), (200, 140, 18), (138, 86, 8)]     # clair -> foncé (RGB)
BLEU = '#4fb4ff'          # interface des héros
BLEU_C = '#a8e2ff'
FOND = '#0c1430'


def _ease(u, p=3):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** p


# ------------------------------------------------------------------------------------------- Evan doré
def _gold_map():
    m = {}
    for key in ('evan', 'evan_alt'):
        im = cv2.imread(os.path.join(ROOT, 'assets', 'sprites', key, 'sheet_rgba.png'), cv2.IMREAD_UNCHANGED)
        px = im[..., [2, 1, 0]][im[..., 3] > 0]
        for c in np.unique(px.reshape(-1, 3), axis=0):
            r, g, b = (int(v) for v in c)
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if 208 <= h * 360 <= 250 and s > 0.55 and v > 0.18:
                i = 0 if v > 0.93 else 1 if v > 0.8 else 2 if v > 0.56 else 3 if v > 0.33 else 4
                m[(r, g, b)] = GOLD[i]
    m[(0, 152, 0)] = (214, 24, 20)
    return m


_DONE = [False]


def register():
    if _DONE[0]: return
    sprites.SKINS['or21'] = _gold_map()
    _DONE[0] = True


# ------------------------------------------------------------------------------------------- le scan bleu
def _brackets(dst, x0, y0, x1, y1, L, col, width, a):
    segs = []
    for (cx, cy, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        segs.append(np.array([(cx + dx * L, cy), (cx, cy), (cx, cy + dy * L)], np.float32))
    line_mask_draw(dst, segs, hexc(col), width=width, alpha=a, additive=False)


@_fx.fx('s21_scan')
def fx_scan(dst, cam, age, dur, seed, p):
    """p: x, y (centre de la cible, monde), w, h (boîte monde), t_card, lines=[...], t_threat, threat ('MENACE : NÉGLIGEABLE'),
    side ('auto'|'g'|'d'), sweep=(t0, t1), alpha"""
    al = p.get('alpha', 1.0) * min(1.0, (age + 1) / 3.0) * min(1.0, (dur - age) / 4.0)
    if al <= 0.01: return
    sx, sy = cam.w2s(p['x'], p['y'])
    bw, bh = p['w'] * cam.z, p['h'] * cam.z
    k = 1.0 + 0.8 * (1 - _ease(age / 7.0))
    hw, hh = bw * 0.5 * k + 18, bh * 0.5 * k + 18
    x0, y0, x1, y1 = sx - hw, sy - hh, sx + hw, sy + hh
    # voile bleu + lignes de trame dans la boîte
    fill_poly(dst, np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32), hexc('#2a6cff'), 0.10 * al)
    for yy in np.arange(y0 + 4, y1, 7.0):
        if 0 <= yy < H: dst[int(yy), max(0, int(x0)):min(W, int(x1))] = (dst[int(yy), max(0, int(x0)):min(W, int(x1))] * 0.9
                                                                          + np.array(hexc('#7fc8ff')) * 0.1).astype(np.uint8)
    L = max(22.0, min(hw, hh) * 0.35)
    _brackets(dst, x0, y0, x1, y1, L, BLEU, 6, al)
    glow(dst, sx, sy, hw * 1.1, hh * 1.1, color=hexc('#2a7bff'), gain=0.10 * al)
    # balayage
    s0, s1 = p.get('sweep', (3, 22))
    if s0 <= age <= s1:
        u = (age - s0) / max(1, s1 - s0)
        yl = y0 + (y1 - y0) * u
        for i in range(10):
            yy = yl - i * 5
            if yy < y0: break
            fill_poly(dst, np.array([(x0, yy - 2), (x1, yy - 2), (x1, yy + 2), (x0, yy + 2)], np.float32), hexc('#6fd6ff'),
                      0.30 * al * (1 - i / 10.0), additive=True)
        line_mask_draw(dst, [np.array([(x0 - 10, yl), (x1 + 10, yl)], np.float32)], (255, 255, 255), width=3, alpha=al, additive=False)
        glow(dst, sx, yl, hw * 1.2, 18, color=hexc('#7fd8ff'), gain=0.5 * al)
    # la fiche
    tc = p.get('t_card', 18)
    if age < tc: return
    lines = p.get('lines', [])
    threat = p.get('threat', '')
    hdr = 'SCAN DU SERVEUR'
    fs_h, fs_n, fs_l, fs_t = 30, 64, 48, 58
    pad = 34
    tw = max([_ui.text_w(hdr, 'montbold', fs_h)] + [_ui.text_w(t, 'mont' if i == 0 else 'montbold', fs_n if i == 0 else fs_l)
                                                      for i, t in enumerate(lines)] + [_ui.text_w(threat, 'montb', fs_t) * 1.05])
    cw = tw + 2 * pad + 14
    rows = [fs_h * 1.5] + [(fs_n if i == 0 else fs_l) * 1.3 for i in range(len(lines))] + [fs_t * 1.7]
    ch = sum(rows) + 2 * pad
    side = p.get('side', 'auto')
    room_r, room_l = W - x1, x0
    if side == 'auto': side = 'd' if room_r >= room_l else 'g'
    cx0 = x1 + 40 if side == 'd' else x0 - 40 - cw
    cx0 = min(max(40.0, cx0), W - 40.0 - cw)
    cy0 = min(max(50.0, sy - ch / 2), H - 60.0 - ch)
    ka = al * _ease((age - tc + 1) / 5.0)
    # trait qui relie la boîte à la fiche
    ax_ = x1 if side == 'd' else x0
    bx_ = cx0 if side == 'd' else cx0 + cw
    line_mask_draw(dst, [np.array([(ax_, sy), (bx_, cy0 + ch * 0.35)], np.float32)], hexc(BLEU), width=3, alpha=0.8 * ka, additive=False)
    sc = 1.0 + 0.08 * (1 - _ease((age - tc) / 5.0))
    xm, ym = cx0 + cw / 2, cy0 + ch / 2
    X0, Y0, X1, Y1 = xm - cw / 2 * sc, ym - ch / 2 * sc, xm + cw / 2 * sc, ym + ch / 2 * sc
    fill_poly(dst, _ui.rrect(X0 + 8, Y0 + 10, X1 + 8, Y1 + 10, 22), (0, 0, 0), 0.35 * ka)
    fill_poly(dst, _ui.rrect(X0, Y0, X1, Y1, 22), hexc(FOND), 0.90 * ka)
    line_mask_draw(dst, [_ui.rrect(X0, Y0, X1, Y1, 22)], hexc(BLEU), width=4, alpha=ka, additive=False)
    fill_poly(dst, _ui.rrect(X0, Y0, X0 + 12, Y1, 6), hexc(BLEU), ka)
    x = cx0 + pad + 14
    y = cy0 + pad
    _ui.put_text(dst, hdr, x, y + rows[0] * 0.38, 'montbold', fs_h, BLEU_C, anchor='lm', alpha=ka, spacing=2)
    y += rows[0]
    t_l = age - tc - 4
    for i, t in enumerate(lines):
        ti = t_l - i * 6
        if ti < 0: break
        n = min(len(t), int(ti * 1.6) + 1)
        fn, fs = ('mont', fs_n) if i == 0 else ('montbold', fs_l)
        _ui.put_text(dst, t[:n], x, y + rows[1 + i] * 0.45, fn, fs, '#ffffff' if i == 0 else '#d6ecff', anchor='lm', alpha=ka)
        y += rows[1 + i]
    tt = p.get('t_threat', tc + 4 + 6 * len(lines) + 4)
    if age >= tt and threat:
        u = age - tt
        s2 = 1.0 + 0.45 * (1 - _ease(u / 5.0))
        yt = y + rows[-1] * 0.5
        wt = _ui.text_w(threat, 'montb', fs_t)
        bx0, bx1 = x - 12, x + wt + 12
        fill_poly(dst, _ui.rrect(bx0, yt - fs_t * 0.72, bx1, yt + fs_t * 0.72, 10), hexc('#1d3f8c'), 0.85 * ka)
        line_mask_draw(dst, [_ui.rrect(bx0, yt - fs_t * 0.72, bx1, yt + fs_t * 0.72, 10)], hexc(BLEU_C), width=3, alpha=ka, additive=False)
        _ui.put_text(dst, threat, x + wt / 2, yt, 'montb', fs_t, '#ffffff', anchor='cm', alpha=ka, scale=s2)
        if u < 6: glow(dst, x + wt / 2, yt, wt * 0.7, fs_t * 1.4, color=hexc('#9fdcff'), gain=0.7 * (1 - u / 6.0) * ka)


# ------------------------------------------------------------------------------------------- le ciel qui se répare
_CRACKS = {}


def _cracks(seed, n):
    key = (seed, n)
    if key in _CRACKS: return _CRACKS[key]
    r = rng(seed * 31 + 7)
    out = []
    for i in range(n):
        x = W * (0.06 + 0.88 * (i + r.uniform(0.1, 0.9)) / n)
        y = H * r.uniform(0.04, 0.30)
        ang = r.uniform(-0.6, 0.6) + (math.pi / 2 if r.random() < 0.5 else -math.pi / 2) * 0.4
        pts = [(x, y)]
        for s in range(int(r.integers(6, 10))):
            ang += r.normal(0, 0.45)
            L = r.uniform(28, 64)
            x += math.cos(ang) * L; y += math.sin(ang) * L * 0.6 + r.uniform(4, 14)
            pts.append((x, y))
        br = []
        for b in range(int(r.integers(1, 3))):
            j = int(r.integers(1, len(pts) - 1))
            bx, by = pts[j]; ba = ang + r.choice([-1, 1]) * r.uniform(0.6, 1.2)
            bp = [(bx, by)]
            for s in range(int(r.integers(2, 4))):
                ba += r.normal(0, 0.4)
                bx += math.cos(ba) * r.uniform(18, 40); by += math.sin(ba) * r.uniform(10, 26) + 6
                bp.append((bx, by))
            br.append(np.array(bp, np.float32))
        blocks = []
        for b in range(int(r.integers(3, 6))):
            j = int(r.integers(0, len(pts)))
            bx, by = pts[j]
            s = float(r.uniform(9, 24))
            blocks.append((bx + r.uniform(-30, 30), by + r.uniform(-20, 20), s, float(r.random())))
        out.append((np.array(pts, np.float32), br, blocks))
    _CRACKS[key] = out
    return out


def _part(pts, keep):
    """garde la partie centrale d'une polyligne (keep 0..1 de sa longueur) : la fissure se referme par les deux bouts"""
    if keep >= 0.999: return pts
    if keep <= 0.01: return None
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    Lt = d[-1]
    a, b = Lt * (1 - keep) / 2, Lt * (1 + keep) / 2
    t = np.linspace(a, b, max(2, int(len(pts) * keep * 3) + 2))
    return np.stack([np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], 1).astype(np.float32)


@_fx.fx('s21_ciel')
def fx_ciel(dst, cam, age, dur, seed, p):
    """p: seed, n, amt (0..1), repair_t0, repair_t1 (âges : la fissure se referme), alpha"""
    n = p.get('n', 6)
    t0, t1 = p.get('repair_t0', 10 ** 6), p.get('repair_t1', 10 ** 6 + 1)
    rp = min(1.0, max(0.0, (age - t0) / max(1, t1 - t0)))
    amt = p.get('amt', 1.0) * p.get('alpha', 1.0)
    cr = _cracks(p.get('seed', 21), n)
    keep = 1.0 - _ease(rp, 2)
    fl = 0.85 + 0.15 * math.sin(age * 0.9)
    for (pts, br, blocks) in cr:
        segs = [q for q in [_part(pts, keep)] + [_part(b, keep * 1.2 - 0.2) for b in br] if q is not None]
        if segs and amt * keep > 0.01:
            line_mask_draw(dst, segs, hexc('#ff3a5a'), width=12, alpha=0.22 * amt * fl, blur=6, additive=True)
            line_mask_draw(dst, segs, hexc('#ff5a78'), width=4.5, alpha=0.85 * amt, additive=False)
            line_mask_draw(dst, segs, hexc('#fff0f4'), width=1.6, alpha=0.95 * amt, additive=False)
        for (bx, by, s, ph) in blocks:
            if rp < 0.5 + 0.4 * ph:
                k = 1.0 if rp <= 0 else max(0.0, 1 - rp / (0.5 + 0.4 * ph))
                jx = 3 * math.sin(age * 1.7 + ph * 9)
                fill_poly(dst, np.array([(bx + jx, by), (bx + s + jx, by), (bx + s + jx, by + s * 0.7), (bx + jx, by + s * 0.7)], np.float32),
                          hexc('#3a1a52'), 0.75 * amt * k)
                fill_poly(dst, np.array([(bx + jx + 2, by + s * 0.25), (bx + s + jx - 2, by + s * 0.25), (bx + s + jx - 2, by + s * 0.35),
                                         (bx + jx + 2, by + s * 0.35)], np.float32), hexc('#ff4a6a'), 0.6 * amt * k)
            elif rp < 1.0:
                gk = max(0.0, 1 - (rp - 0.5 - 0.4 * ph) / 0.25)
                if gk > 0: glow(dst, bx + s / 2, by + s / 3, s * 1.6, color=hexc('#ffd88a'), gain=0.8 * gk * p.get('alpha', 1.0))
    if 0 < rp < 1:                                      # le reflet doré qui balaie le ciel
        u = _ease(rp, 2)
        glow(dst, W * (-0.15 + 1.3 * u), H * 0.2, W * 0.22, H * 0.20, color=hexc('#ffd890'), gain=0.35 * math.sin(math.pi * rp) * p.get('alpha', 1.0))


# ------------------------------------------------------------------------------------------- la liste des salons
SALON, COLONNE, SERVEURS = '#313338', '#2b2d31', '#1e1f22'
SALONS = [('bienvenue', True), ('règles', True), ('annonces', True), ('général', False), ('best-of', True), ('memes', True),
          ('clips', False)]
ROW_Y0, ROW_DY = 186, 70


def _dashed_rrect(cv, x0, y0, x1, y1, r, col, a, dash=14, gap=9, width=2.5):
    pts = _ui.rrect(x0, y0, x1, y1, r, n=8)
    pts = np.vstack([pts, pts[:1]])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    segs = []
    s = 0.0
    while s < d[-1]:
        e = min(d[-1], s + dash)
        t = np.linspace(s, e, 4)
        segs.append(np.stack([np.interp(t, d, pts[:, 0]), np.interp(t, d, pts[:, 1])], 1).astype(np.float32))
        s = e + gap
    line_mask_draw(cv, segs, hexc(col), width=width, alpha=a, additive=False)


def salon_y(nom):
    for i, (n, _) in enumerate(SALONS):
        if n == nom: return ROW_Y0 + i * ROW_DY
    return ROW_Y0


def _salons(cv, t, p):
    cv[:] = hexc(SALON)
    fill_poly(cv, np.array([[0, 0], [104, 0], [104, H], [0, H]], np.float32), hexc(SERVEURS))
    for i, c in enumerate(('#f0b232', '#5865f2', '#3ba55c', '#eb459e', '#ed4245')):
        cy = 64 + i * 96
        if i == 0:
            fill_poly(cv, _ui.rrect(18, cy - 36, 86, cy + 36, 22), hexc(c))
            _ui.put_text(cv, 'GR', 52, cy, 'montb', 30, '#1e1f22', anchor='cm')
            fill_poly(cv, _ui.rrect(0, cy - 26, 6, cy + 26, 3), (255, 255, 255))
        else:
            _ui.cv2_disc(cv, 52, cy, 34, hexc('#313338'))
            _ui.cv2_disc(cv, 52, cy, 16, hexc(c), 0.55)
    fill_poly(cv, np.array([[104, 0], [452, 0], [452, H], [104, H]], np.float32), hexc(COLONNE))
    _ui.put_text(cv, 'Le Grand Raid', 130, 46, 'mont', 36, '#ffffff', anchor='lm')
    cv[92:94, 104:452] = hexc('#1f2023')
    _ui.put_text(cv, 'SALONS TEXTUELS', 132, 136, 'montbold', 22, '#949ba4', anchor='lm', spacing=1)
    tf = p.get('t_focus', 10 ** 6)
    for i, (nom, trou) in enumerate(SALONS):
        y = ROW_Y0 + i * ROW_DY
        if not trou:
            act = nom == 'général'
            if act: fill_poly(cv, _ui.rrect(118, y - 28, 438, y + 28, 8), hexc('#404249'))
            _ui.put_text(cv, '#', 138, y, 'montbold', 38, '#80848e', anchor='lm')
            _ui.put_text(cv, nom, 176, y, 'montbold' if act else 'monts', 34, '#ffffff' if act else '#949ba4', anchor='lm')
            continue
        foc = nom == 'bienvenue' and t >= tf
        u = _ease((t - tf) / 10.0) if foc else 0.0
        col = '#4e5058'
        _dashed_rrect(cv, 118, y - 28, 438, y + 28, 8, col, 1.0)
        a_g = 0.45 + 0.4 * u
        _ui.put_text(cv, '#', 138, y, 'montbold', 38, col, anchor='lm', alpha=a_g)
        _ui.put_text(cv, nom, 176, y, 'monts', 34, '#6d6f78', anchor='lm', alpha=a_g)
        wn = _ui.text_w(nom, 'monts', 34)
        line_mask_draw(cv, [np.array([(132, y + 2), (176 + wn + 8, y + 2)], np.float32)], hexc('#6d6f78'), width=2.5, alpha=a_g, additive=False)
        if foc:
            pul = 0.75 + 0.25 * math.sin((t - tf) * 0.18)
            line_mask_draw(cv, [_ui.rrect(114, y - 32, 442, y + 32, 10)], hexc('#f0b232'), width=4, alpha=u, additive=False)
            glow(cv, 278, y, 230, 60, color=hexc('#f0b232'), gain=0.22 * u * pul)
    # le salon ouvert : #général
    cv[92:94, 452:W] = hexc('#26272b')
    _ui.put_text(cv, '#', 492, 46, 'montbold', 42, '#80848e', anchor='lm')
    _ui.put_text(cv, 'général', 528, 46, 'mont', 40, '#ffffff', anchor='lm')
    msgs = p.get('messages', [])
    y = 170
    for j, (kind, txt, tm) in enumerate(msgs):
        k = _ease((t - p.get('t_msgs', -100) - j * 4 + 1) / 4.0)
        if k <= 0.01: break
        col = hexc('#ed4245') if kind == 'ban' else hexc('#23a55a')
        x = 500
        if kind == 'ban':
            fill_poly(cv, _ui.rrect(x - 14, y - 40, W - 60, y + 40, 10), hexc('#3a2a2e'), 0.9 * k)
            fill_poly(cv, _ui.rrect(x - 14, y - 40, x - 8, y + 40, 3), col, k)
        pts = np.array([[0, -3], [22, -3], [22, -11], [38, 1], [22, 13], [22, 5], [0, 5]], np.float32) * 1.2 + [x + 8, y]
        if kind == 'ban':
            _ui.cv2_disc(cv, x + 26, y, 20, col, k)
            _ui.put_text(cv, '×', x + 26, y - 2, 'montb', 34, '#ffffff', anchor='cm', alpha=k)
        else:
            fill_poly(cv, pts, col, k)
        _ui.put_text(cv, txt, x + 72, y, 'montbold', 38, '#ffffff' if kind == 'ban' else '#dbdee1', anchor='lm', alpha=k)
        _ui.put_text(cv, tm, x + 86 + _ui.text_w(txt, 'montbold', 38), y + 4, 'monts', 26, '#949ba4', anchor='lm', alpha=k)
        y += 104 if kind == 'ban' else 74


def ui_salons(dst, f, p):
    """p: t, t_focus, messages=[(kind 'ban'|'join', texte, heure)], t_msgs, zoom, pousse (par image), foc=(x, y) px"""
    t = p['t']
    cv = np.empty((H, W, 3), np.uint8)
    _salons(cv, t, p)
    sc = p.get('zoom', 1.0) * (1.0 + p.get('pousse', 0.0) * t)
    fx_, fy_ = p.get('foc', (W * 0.5, H * 0.5))
    M = np.array([[sc, 0, (1 - sc) * fx_], [0, sc, (1 - sc) * fy_]], np.float32)
    dst[:] = cv2.warpAffine(cv, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


_ui.UI['s21_salons'] = ui_salons
