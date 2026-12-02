"""Briques de la scène 20 « Tous ensemble » (ajoutées sans toucher aux autres fichiers du moteur).

register() :
  - recoloration « or20 » : Evan DORÉ sur ses deux planches (evan, evan_alt). Toutes les couleurs BLEUES du corps (teinte
    208-250°, saturées) passent sur une rampe dorée selon leur valeur (5 tons, du jaune pâle à l'ocre foncé) ; les yeux verts
    deviennent rouges (forme dorée). Les couleurs des effets (cyan clair) et du reste (gants, chaussures, peau) ne bougent pas.
    Utilisation : a.skin = 'or20'.
  - planche « darkymachine » : la machine de débris de Darky, MÊME composition que la scène 19 (engine/s19_retour.py, copiée) :
    machine ronde r14_0 (Darky aux commandes), roues r14_5, piston r13_2, pince r13_25, panneau « #memes ». Deux images :
    r0_0 = pince sur le piston (comme en 19), r0_1 = pince partie (elle est au bout de la chaîne / du bras : effets s20_chain,
    s20_arm qui partent du bout du piston, MACHINE_TIP). Famille x2 (pixels de 2/3, comme Darky).
Effets (engine.fx.FX) :
  - 's20_img'    : une image d'une planche posée dans le monde (x, y = centre ; k, rot, flip, alpha, glow, mul/add/sil).
  - 's20_chain'  : chaîne de maillons (planche de Darky) de (x0, y0) à (x1, y1), PINCE refermée au bout (ancre).
  - 's20_arm'    : bras articulé (segments de piston de la planche de Darky) avec un coude, pince au bout (ouverte ou
                   fermée) ; label='LANCE-ERZO' : petite plaque peinte sur le bras (le gag « y a mon nom dessus »).
  - 's20_slab'   : dalle de carton arrachée au toit, qui flotte (psychokinésie d'Ink : liseré cyan) : x, y, w, h, rot.
  - 's20_ribbon' : traînée de couleur d'un pouvoir volé qui s'échappe : de (x0, y0) vers (x1, y1) en arc, tête lumineuse.
  - 's20_core'   : le NOYAU mis à nu (armure du torse éclatée) avec les chiffres du compte à rebours : attach=M, off='core'.
Interface (engine.ui.UI) :
  - 's20_compte' : « SUPPRESSION : MM:SS » en haut à gauche (pastille sombre, chiffres rouges ; figé = blanc sur rouge).
"""
import os, json, math, colorsys
import numpy as np
import cv2
from PIL import Image
from . import catalog, sprites, fx as _fx, paths, ui
from .gfx import tint_sprite, warp_pm, glow, hexc, line_mask_draw, fill_poly, W, H

ROOT = paths.ROOT
SPR = os.path.join(ROOT, 'work', 's20', 'sprites')
GOLD = [(255, 244, 150), (255, 226, 92), (246, 196, 44), (200, 140, 18), (138, 86, 8)]     # clair -> foncé (RGB)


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
    m[(0, 152, 0)] = (214, 24, 20)                       # yeux de la forme dorée
    return m


def _save_sheet(key, images, anims, regarde='D', hauteur=None, notes=''):
    d = os.path.join(SPR, key)
    os.makedirs(d, exist_ok=True)
    W_ = sum(im.shape[1] + 2 for im in images) + 2
    H_ = max(im.shape[0] for im in images) + 2
    can = np.zeros((H_, W_, 4), np.uint8)
    boxes = []
    x = 1
    for k, im in enumerate(images):
        can[1:1 + im.shape[0], x:x + im.shape[1]] = im
        boxes.append(dict(id=f'r0_{k}', row=0, k=k, x=x, y=1, w=im.shape[1], h=im.shape[0]))
        x += im.shape[1] + 2
    Image.fromarray(can).save(os.path.join(d, 'sheet_rgba.png'))
    json.dump(dict(boxes=boxes), open(os.path.join(d, 'boxes.json'), 'w'))
    cat = dict(perso=key, key=key, regarde_par_defaut=regarde, hauteur_debout_px=hauteur, animations=anims, poses_fixes=[],
               effets=[], a_eviter=[], meilleure_pose_dialogue='r0_0', notes=notes)
    json.dump(cat, open(os.path.join(d, 'catalogue.json'), 'w'), ensure_ascii=False, indent=1)
    return d


def _over(dst, src, x0, y0):
    a = src[..., 3:4] / 255.0
    reg = dst[y0:y0 + src.shape[0], x0:x0 + src.shape[1]]
    reg[..., :3] = (src[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8)
    reg[..., 3] = np.maximum(reg[..., 3], src[..., 3])


_DONE = [False]
MACHINE_TIP = [0.0, 0.0]          # bout du piston (pixels de l'image r0_1, origine en haut à gauche)

_GLYPH = {   # petite police pixel 5x5 (« #memes » sur le panneau) — copiée de engine/s19_retour.py
    '#': ['.#.#.', '#####', '.#.#.', '#####', '.#.#.'],
    'm': ['.....', '##.#.', '#.#.#', '#.#.#', '#.#.#'],
    'e': ['.....', '.###.', '#####', '#....', '.###.'],
    's': ['.....', '.####', '###..', '..###', '####.'],
}


def _panneau_memes():
    txt = '#memes'
    w = 2 + 6 * len(txt) + 1
    h = 11
    im = np.zeros((h + 6, w, 4), np.uint8)
    im[0:h, :, :3] = (226, 206, 160); im[0:h, :, 3] = 255
    im[0, :, :3] = im[h - 1, :, :3] = (120, 86, 52); im[:h, 0, :3] = im[:h, w - 1, :3] = (120, 86, 52)
    x = 2
    for ch in txt:
        for j, row in enumerate(_GLYPH[ch]):
            for i, c in enumerate(row):
                if c == '#': im[3 + j, x + i, :3] = (70, 40, 120)
        x += 6
    im[h:h + 6, w // 2 - 1:w // 2 + 1, :3] = (110, 80, 50); im[h:h + 6, w // 2 - 1:w // 2 + 1, 3] = 255
    return im


def _machine():
    """la machine de débris de Darky (composition de la scène 19, copiée) ; r0_1 = sans la pince"""
    dk = catalog.get('darky')
    wheel = dk.crop('r14_5'); pist = dk.crop('r13_2'); pince = dk.crop('r13_25')
    sign = _panneau_memes()
    Wc, Hc = 100, 124
    bx, by = 20, Hc - 42 - 14

    def compose(with_pince):
        c = np.zeros((Hc, Wc, 4), np.uint8)
        _over(c, sign, 0, by + 4)
        _over(c, pist, bx + 28, by + 6)
        if with_pince: _over(c, pince, bx + 33, by + 6 - 31)
        _over(c, wheel, bx - 6, Hc - wheel.shape[0])
        _over(c, wheel, bx + 44 - 16, Hc - wheel.shape[0])
        body = dk.crop('r14_0')
        _over(c, body, bx + (44 - body.shape[1]) // 2, Hc - 14 - body.shape[0])
        return c
    ims = [compose(True), compose(False)]
    al = np.maximum(ims[0][..., 3], ims[1][..., 3]) > 0
    ys, xs = np.where(al)
    y0, x0 = ys.min(), xs.min()
    ims = [c[y0:ys.max() + 1, x0:xs.max() + 1] for c in ims]
    # bout du piston : pixel opaque le plus haut du piston dans l'image sans pince
    pa = pist[..., 3] > 0
    py, pxs = np.where(pa)
    top = py.min()
    MACHINE_TIP[0] = float(bx + 28 + pxs[py == top].mean() - x0)
    MACHINE_TIP[1] = float(by + 6 + top - y0)
    h0 = ims[0].shape[0]
    _save_sheet('darkymachine', ims,
                [dict(nom='machine', categorie='idle', images=['r0_0'], regarde='D', boucle='non', impact=None, ancre='pieds',
                      fps_conseille=1, description='Darky aux commandes de sa machine de débris (composition de la scène 19)'),
                 dict(nom='pince_partie', categorie='idle', images=['r0_1'], regarde='D', boucle='non', impact=None, ancre='pieds',
                      fps_conseille=1, description='la même machine, la pince est partie au bout de la chaîne / du bras')],
                hauteur=int(h0), notes='Machine de Darky (scène 20) : même composition que la scène 19 (r14_0, r14_5, r13_2, r13_25).')
    d = os.path.join(SPR, 'darkymachine')
    catalog._CATS['darkymachine'] = catalog.Catalog('darkymachine', sprites_dir=d, catalogue_path=os.path.join(d, 'catalogue.json'))
    sprites.FAMILLE['darkymachine'] = 'x2'


def register():
    if _DONE[0]: return
    sprites.SKINS['or20'] = _gold_map()
    _machine()
    ui.UI['s20_compte'] = compte_ui
    _DONE[0] = True


# ------------------------------------------------------------------ effets
def _sheet(name):
    return sprites.sheet(name)


def _put_img(dst, cam, sheet, gk, x, y, k, rot=0.0, flip=False, alpha=1.0, mul=None, add=None, sil=None, glow_=0.0, glow_col=None):
    sh = _sheet(sheet)
    fr = sh.frame(gk, 'R', False)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    fl = -1.0 if flip else 1.0
    w_, h_ = fr.w, fr.h
    A = np.array([[c * k * fl, s * k, 0.0], [s * k * fl, -c * k, 0.0], [0, 0, 1.0]])
    A[0, 2] = x - (c * k * fl * w_ / 2 + s * k * h_ / 2)
    A[1, 2] = y - (s * k * fl * w_ / 2 - c * k * h_ / 2)
    pm = tint_sprite(fr.rgba, alpha=alpha, mul=mul, sil=sil, add=add)
    if glow_:
        sx, sy = cam.w2s(x, y)
        glow(dst, sx, sy, max(w_, h_) * k * cam.z * 0.9, color=glow_col or hexc('#ff8a1c'), gain=glow_ * alpha)
    warp_pm(dst, pm, cam.M @ A)


@_fx.fx('s20_img')
def s20_img(dst, cam, age, dur, seed, p):
    sh = _sheet(p['sheet'])
    frames = p.get('frames') or [p['gk']]
    gk = frames[int(age * p.get('fps', 12) / 30.0) % len(frames)] if len(frames) > 1 else frames[0]
    al = p.get('alpha', 1.0)
    if 'fadein' in p: al *= min(1.0, (age + 1) / max(1, p['fadein']))
    if 'fadeout' in p and age >= dur - p['fadeout']: al *= max(0.0, (dur - age) / max(1, p['fadeout']))
    if al <= 0.01: return
    k = p.get('k', sh.scale) * (1.0 + p.get('grow', 0.0) * age)
    _put_img(dst, cam, p['sheet'], gk, p['x'] + p.get('vx', 0.0) * age, p['y'] + p.get('vy', 0.0) * age, k,
             rot=p.get('rot', 0.0) + p.get('spin', 0.0) * age, flip=p.get('flip', False), alpha=al, mul=p.get('mul'),
             add=p.get('add'), sil=p.get('sil'), glow_=p.get('glow', 0.0), glow_col=p.get('glow_col'))


def _pince(dst, cam, x, y, ang, k, open_=False):
    """pince de Darky : mâchoires vers la direction `ang` (degrés, monde), fixation de l'autre côté ; (x, y) = bout des mâchoires"""
    gk = 'r13_25' if open_ else 'r13_27'
    fr = _sheet('darky').frame(gk, 'R', False)
    L = fr.h * k
    a = math.radians(ang)
    cx, cy = x - math.cos(a) * L * 0.5, y - math.sin(a) * L * 0.5
    _put_img(dst, cam, 'darky', gk, cx, cy, k, rot=ang + 90.0)


@_fx.fx('s20_chain')
def s20_chain(dst, cam, age, dur, seed, p):
    """chaîne (planche de Darky r13_24) de (x0, y0) vers (x1, y1) + pince refermée au bout ; sag = flèche (monde)"""
    k = p.get('k', _sheet('darky').scale)
    x0, y0 = p['x0'], p['y0']
    x1, y1 = (p['x'], p['y']) if 'x' in p else (p['x1'], p['y1'])      # attach= : le bout suit le perso tenu
    sag = p.get('sag', 0.0)
    fr = _sheet('darky').frame('r13_24', 'R', False)
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(L / (fr.h * k * 0.85)))
    pts = []
    for i in range(n + 1):
        u = i / n
        pts.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - sag * 4 * u * (1 - u)))
    pm = tint_sprite(fr.rgba)
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        x, y = (ax + bx) / 2, (ay + by) / 2
        ang = math.atan2(by - ay, bx - ax) - math.pi / 2
        c, s = math.cos(ang), math.sin(ang)
        A = np.array([[c * k, s * k, 0.0], [s * k, -c * k, 0.0], [0, 0, 1.0]])
        A[0, 2] = x - (c * k * fr.w / 2 + s * k * fr.h / 2)
        A[1, 2] = y - (s * k * fr.w / 2 - c * k * fr.h / 2)
        warp_pm(dst, pm, cam.M @ A)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    _pince(dst, cam, x1, y1, math.degrees(math.atan2(by - ay, bx - ax)), k * p.get('kp', 0.6), open_=p.get('open', False))


@_fx.fx('s20_arm')
def s20_arm(dst, cam, age, dur, seed, p):
    """bras articulé : épaule (x0, y0) -> coude -> poignet (x1, y1) ; bend = décalage du coude (monde, perpendiculaire) ;
    pince au bout (open) ; label = plaque peinte (texte) sur le premier segment."""
    sh = _sheet('darky')
    k = p.get('k', 0.42)
    x0, y0 = p['x0'], p['y0']
    x1, y1 = (p['x'], p['y']) if 'x' in p else (p['x1'], p['y1'])
    bend = p.get('bend', 20.0)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    L = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    ex, ey = mx + nx * bend, my + ny * bend
    ids = ['r13_0', 'r13_1', 'r13_2', 'r13_3', 'r13_4', 'r13_5', 'r13_6', 'r13_7']       # 8 angles
    for (ax, ay, bx, by) in ((x0, y0, ex, ey), (ex, ey, x1, y1)):
        Ls = math.hypot(bx - ax, by - ay)
        ang = math.degrees(math.atan2(by - ay, bx - ax))
        gk = ids[int(round(((ang % 180.0) / 180.0) * 8)) % 8]
        n = max(2, int(Ls / (16 * k * 0.8)))
        for i in range(n):
            u = (i + 0.5) / n
            _put_img(dst, cam, 'darky', gk, ax + (bx - ax) * u, ay + (by - ay) * u, k)
    # articulations
    for (jx, jy) in ((x0, y0), (ex, ey)):
        _put_img(dst, cam, 'darky', 'r13_20', jx, jy, k * 0.55)
    if p.get('label'):
        sx0, sy0 = cam.w2s((x0 + ex) / 2, (y0 + ey) / 2)
        size = max(14, int(5.5 * cam.z))
        tw = ui.text_w(p['label'], 'montb', size)
        ang = -math.degrees(math.atan2(-(ey - y0), ex - x0))
        pad = size * 0.35
        plate = np.zeros((int(size * 1.6), int(tw + pad * 2), 4), np.uint8)
        plate[..., :3] = (40, 200, 250); plate[..., 3] = 255                    # BGR : jaune (opaque : prémultiplié = couleur)
        cv2.rectangle(plate, (0, 0), (plate.shape[1] - 1, plate.shape[0] - 1), (20, 20, 20, 255), max(2, size // 8))
        rgb = np.ascontiguousarray(plate[..., :3])
        ui.put_text(rgb, p['label'], plate.shape[1] / 2, plate.shape[0] / 2, 'montb', size, '#1a1a1a', anchor='cm')
        plate[..., :3] = rgb
        ph, pw = plate.shape[:2]
        Mr = cv2.getRotationMatrix2D((pw / 2, ph / 2), ang if abs(ang) < 90 else ang - 180, 1.0)
        M3 = np.vstack([Mr, [0, 0, 1]])
        T = np.array([[1, 0, sx0 - pw / 2], [0, 1, sy0 - ph / 2 - size * 0.9], [0, 0, 1.0]])
        warp_pm(dst, plate, T @ M3, k=1)
    a1 = math.degrees(math.atan2(y1 - ey, x1 - ex))
    _pince(dst, cam, x1, y1, a1, k * p.get('kp', 1.25), open_=p.get('open', False))


@_fx.fx('s20_slab')
def s20_slab(dst, cam, age, dur, seed, p):
    """dalle de carton du toit qui flotte : x, y (centre), w, h (monde), rot (deg), col (BGR), aura (0..1 : liseré cyan d'Ink),
    bob (amplitude), fadein"""
    al = p.get('alpha', 1.0) * min(1.0, (age + 1) / max(1, p.get('fadein', 1)))
    x = p['x']; y = p['y'] + p.get('bob', 0.0) * math.sin(age * 0.11 + seed)
    w, h = p.get('w', 34.0), p.get('h', 9.0)
    a = math.radians(p.get('rot', 0.0) + p.get('spin', 0.0) * age)
    c, s = math.cos(a), math.sin(a)
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2 + 1.5), (w / 2 - 2, h / 2), (-w / 2 + 3, h / 2 - 1)]
    pts = np.array([cam.w2s(x + cx_ * c - cy_ * s, y + cx_ * s + cy_ * c) for (cx_, cy_) in corners], np.float32)
    top = np.array([cam.w2s(x + cx_ * c - cy_ * s, y + cx_ * s + cy_ * c) for (cx_, cy_) in
                    [(-w / 2, h / 2 - 2.5), (w / 2 - 2, h / 2 - 2.5), (w / 2 - 2, h / 2), (-w / 2 + 3, h / 2 - 1)]], np.float32)
    if p.get('aura', 0) > 0:
        sx, sy = pts.mean(0)
        glow(dst, sx, sy, w * cam.z * 0.75, h * cam.z * 1.6, color=hexc('#30e0ff'), gain=0.55 * p['aura'] * al)
    fill_poly(dst, pts, p.get('col', hexc('#94683c')), al)
    fill_poly(dst, top, hexc('#c4965e'), al * 0.9)
    edge = [np.vstack([pts, pts[:1]])]
    line_mask_draw(dst, edge, hexc('#2a1a14'), width=max(1.5, cam.z * 0.7), alpha=al, additive=False)
    if p.get('aura', 0) > 0:
        line_mask_draw(dst, edge, hexc('#7ff4ff'), width=max(1.0, cam.z * 0.45), alpha=0.8 * p['aura'] * al, additive=True)


@_fx.fx('s20_ribbon')
def s20_ribbon(dst, cam, age, dur, seed, p):
    """traînée d'un pouvoir qui s'échappe : de (x0, y0) à (x1, y1), arc de hauteur arc ; tête lumineuse ; col (BGR), col2 (cœur)"""
    x0, y0, x1, y1 = p['x0'], p['y0'], p['x1'], p['y1']
    arc = p.get('arc', 60.0)
    u_head = min(1.0, (age + 1) / max(1.0, dur * 0.7))
    tail = p.get('tail', 0.45)
    fade = 1.0 if age < dur * 0.7 else max(0.0, (dur - age) / (dur * 0.3))
    n = 26
    us = [max(0.0, u_head - tail) + (u_head - max(0.0, u_head - tail)) * i / n for i in range(n + 1)]
    wob = p.get('wob', 8.0)
    pts = []
    for i, u in enumerate(us):
        x = x0 + (x1 - x0) * u + wob * math.sin(u * 9.0 + seed) * (1 - u)
        y = y0 + (y1 - y0) * u + arc * 4 * u * (1 - u)
        pts.append(cam.w2s(x, y))
    pts = np.array(pts, np.float32)
    col = p.get('col', hexc('#30e0ff')); col2 = p.get('col2', (255, 255, 255))
    wd = p.get('w', 5.0) * cam.z
    for k in range(3):
        seg = pts[int(n * k / 3):]
        if len(seg) < 2: continue
        line_mask_draw(dst, [seg], col, width=wd * (0.6 + 0.35 * k), alpha=0.85 * fade, blur=wd * 0.3, additive=False)
    line_mask_draw(dst, [pts[2 * n // 3:]], col2, width=wd * 0.25, alpha=0.7 * fade, additive=True)
    hx, hy = pts[-1]
    glow(dst, hx, hy, wd * 2.2, color=col, gain=1.0 * fade)
    glow(dst, hx, hy, wd * 0.9, color=col2, gain=0.9 * fade)


@_fx.fx('s20_core')
def s20_core(dst, cam, age, dur, seed, p):
    """noyau à nu dans le torse : trou d'armure aux bords déchiquetés, disque rouge qui pulse, chiffres « MM:SS » ;
    p: x, y (attach off='core'), r (monde), sec (secondes affichées), frozen (bool), crack (0..1)"""
    sx, sy = cam.w2s(p['x'], p['y'])
    r = p.get('r', 6.0) * cam.z
    if r < 4: return
    rng = np.random.default_rng(7)
    n = 13
    hole = []
    for i in range(n):
        a = i / n * 2 * math.pi
        rr = r * (1.18 + 0.28 * rng.random())
        hole.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr * 0.92))
    fill_poly(dst, np.array(hole, np.float32), (30, 18, 16), 1.0)
    puls = 0.75 + 0.25 * math.sin(age * 0.5)
    glow(dst, sx, sy, r * 3.2, color=hexc('#ff2a1a'), gain=0.75 * puls)
    cv2.circle(dst, (int(sx), int(sy)), int(r), hexc('#c81008'), -1, cv2.LINE_AA)
    cv2.circle(dst, (int(sx), int(sy)), int(r * 0.78), hexc('#ff3a20'), -1, cv2.LINE_AA)
    glow(dst, sx, sy, r * 1.1, color=hexc('#ffb0a0'), gain=0.5 * puls)
    sec = int(p.get('sec', 0))
    txt = f'{sec // 60:02d}:{sec % 60:02d}'
    size = max(10, int(r * 0.62))
    fill = '#ffffff' if not p.get('frozen') or (age // 4) % 2 == 0 else '#ffd0c8'
    ui.put_text(dst, txt, sx, sy, 'vt', int(size * 1.6), fill, stroke=max(1, size // 9), stroke_fill='#5a0000', anchor='cm')
    if p.get('crack', 0) > 0:
        rr = np.random.default_rng(11)
        segs = []
        for i in range(7):
            a = rr.random() * 2 * math.pi
            L = r * (0.6 + 1.4 * rr.random()) * p['crack']
            r0 = r * 0.86                     # les fissures partent du bord : les chiffres restent lisibles
            segs.append(np.array([(sx + math.cos(a) * r0, sy + math.sin(a) * r0),
                                  (sx + math.cos(a) * (r0 + L * 0.5) + rr.normal() * r * 0.1, sy + math.sin(a) * (r0 + L * 0.5)),
                                  (sx + math.cos(a) * (r0 + L), sy + math.sin(a) * (r0 + L))], np.float32))
        line_mask_draw(dst, segs, (255, 255, 255), width=max(1.5, r * 0.06), alpha=0.95, additive=False)


# ------------------------------------------------------------------ interface : le compte à rebours
def compte_ui(dst, f, p):
    """« SUPPRESSION : MM:SS » en haut à gauche. p: sec (int), frozen (bool), alpha"""
    al = p.get('alpha', 1.0)
    if al <= 0.01: return
    sec = int(p['sec'])
    size = int(p.get('size', 40))
    fname = 'montbold'
    label = 'SUPPRESSION : '
    num = f'{sec // 60:02d}:{sec % 60:02d}'
    wl = ui.text_w(label, fname, size); wn = ui.text_w('00:00', fname, size)
    hh = size * 1.6
    x0 = W * 0.035; y0 = H * 0.045
    x1 = x0 + size * 0.6 + wl + wn + size * 0.6
    frozen = p.get('frozen', False)
    bg = hexc('#b00a0a') if frozen else hexc(ui.KIT['bg'])
    fill_poly(dst, ui.rrect(x0, y0, x1, y0 + hh, hh * 0.28), bg, 0.82 * al)
    line_mask_draw(dst, [ui.rrect(x0, y0, x1, y0 + hh, hh * 0.28)], (60, 60, 255), width=2, alpha=0.35 * al, additive=True)
    iy = y0 + hh / 2
    ui.put_text(dst, label, x0 + size * 0.6, iy, fname, size, '#ffffff', anchor='lm', alpha=al)
    col = '#ffffff' if frozen else '#ff4a3a'
    ui.put_text(dst, num, x0 + size * 0.6 + wl, iy, fname, size, col, anchor='lm', alpha=al)
