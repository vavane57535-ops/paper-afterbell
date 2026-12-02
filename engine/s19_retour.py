"""Briques de la SCÈNE 19 « Le retour du propriétaire » (scenes/s19_retour_proprio.py), ajoutées SANS modifier les autres
fichiers du moteur : elles s'enregistrent dans fx.FX et ui.UI à l'import (le rendu part d'un fork : les processus héritent).
Une partie du dessin est copiée de engine/s04_expulses.py (PNJ en papier, compteur, notifications, cadre « façon Discord »).

  register()          planche 's19_machine' (work/s19/sprites/) : la machine de débris de Darky composée avec les pièces de
                      SA planche (catalogue de Darky : r14_0 Darky aux commandes de la machine ronde, roues r14_5, piston
                      r13_2, pince r13_25) + un petit panneau « #memes » en carton. Famille « x2 » (pixels de Darky).
  fx 's19_noyau'      le compte à rebours affiché par le NOYAU de Metallix (attach=M, off='core') : petit écran rouge
                      holographique « MM:SS » relié au noyau (calculé à partir du numéro d'image : 03:32 à l'image 0).
  fx 's19_colonne'    COLONNE DE PIXELS du /unban : faisceau cyan-blanc qui tombe du ciel, carrés qui pleuvent et
                      convergent vers le point d'arrivée, éclat + anneau à l'atterrissage.
  fx 's19_foule'      la COUR QUI SE REMPLIT (vue plongee de decor_ecole) : PNJ en papier (dessin de s04) qui arrivent
                      chacun dans une petite colonne de pixels à son image, sautillent, et dont la lumière monte.
  fx 's19_montee'     LUMIÈRES QUI MONTENT vers Evan (écran) : traînées dorées qui partent du bas et convergent vers un point.
  ui 's19_bandeau'    grand bandeau système qui claque (« AUTORISATION RETIRÉE ») : style 'serveur' (sombre, coche verte) ou
                      'metallix' (rouge, texte qui grésille).
  ui 's19_discord'    insert plein écran façon messagerie : 'propriete' (TRANSFERT DE PROPRIÉTÉ : ANNULÉ), 'membres' (la
                      couronne quitte Metallix et revient à côté du nom d'Evan), 'invitations' (interrupteur qui repasse au vert).
  ui 's19_saisie'     barre de commande compacte en bas à gauche : Evan tape « /unban Ink », l'envoie, réponse verte.
  ui 's19_compteur'   compteur « MEMBRES : n » (dessin de ui.members) avec une LISTE de valeurs datées ; chaque hausse
                      défile vers le haut et flashe en vert.
  ui 's19_notif'      notification en haut à droite (dessin de ui.notify) : avatar du perso ou initiale du PNJ, flèche verte
                      « a rejoint le serveur », place qui change dans le temps (les anciennes descendent et s'effacent).
Couleurs des paramètres : BGR sauf les '#rrggbb'."""
import os, json, math
import numpy as np
import cv2
from PIL import Image
from . import fx as _fx, ui as _ui, catalog, sprites, paths
from .gfx import W, H, hexc, fill_poly, over_pm, glow, line_mask_draw

VERT = '#23a55a'
ROUGE = '#ff2a1a'
SALON = '#313338'
COLONNE = '#2b2d31'
SERVEURS = '#1e1f22'
CHAMP = '#383a40'
NOMS_ROLE = {'evan': '#f0b232', 'ink': '#e67e22', 'ashura': '#3aa0ff', 'luna': '#3aa0ff', 'erzo': '#dbdee1',
             'hanane': '#dbdee1', 'sasaki': '#ffa400', 'darky': '#dbdee1', 'metallix': ROUGE}
PNJ_COLS = ['#9ab0d8', '#e8a0b0', '#a8d8a0', '#f0c890', '#c0a8e0', '#f4b6c2', '#8fd0d8', '#e0b890']


def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def compte(f, depart=212.0, fps=30.0):
    """texte « MM:SS » du compte à rebours à l'image f (03:32 à l'image 0, arrondi au-dessus)"""
    s = max(0, int(math.ceil(depart - f / fps - 1e-6)))
    return f'{s // 60:02d}:{s % 60:02d}'


# =========================================================================================== la machine de Darky
SPR = os.path.join(paths.ROOT, 'work', 's19', 'sprites')
_DONE = [False]
VIDE_ROWS = 12

_GLYPH = {   # petite police pixel 5x5 (« #memes » sur le panneau)
    '#': ['.#.#.', '#####', '.#.#.', '#####', '.#.#.'],
    'm': ['.....', '##.#.', '#.#.#', '#.#.#', '#.#.#'],
    'e': ['.....', '.###.', '#####', '#....', '.###.'],
    's': ['.....', '.####', '###..', '..###', '####.'],
}


def _panneau_memes():
    txt = '#memes'
    w = 2 + sum(6 for _ in txt) + 1
    h = 11
    im = np.zeros((h + 6, w, 4), np.uint8)
    im[0:h, :, :3] = (226, 206, 160); im[0:h, :, 3] = 255                  # carton
    im[0, :, :3] = im[h - 1, :, :3] = (120, 86, 52); im[:h, 0, :3] = im[:h, w - 1, :3] = (120, 86, 52)
    x = 2
    for ch in txt:
        g = _GLYPH[ch]
        for j, row in enumerate(g):
            for i, c in enumerate(row):
                if c == '#': im[3 + j, x + i, :3] = (70, 40, 120)
        x += 6
    im[h:h + 6, w // 2 - 1:w // 2 + 1, :3] = (110, 80, 50); im[h:h + 6, w // 2 - 1:w // 2 + 1, 3] = 255   # piquet
    return im


def register():
    """planche 's19_machine' (une image) : la machine de débris de Darky"""
    if _DONE[0]: return
    dk = catalog.get('darky')
    wheel = dk.crop('r14_5'); pist = dk.crop('r13_2'); pince = dk.crop('r13_25')
    sign = _panneau_memes()
    Wc, Hc = 100, 124

    def compose(body):
        c = np.zeros((Hc, Wc, 4), np.uint8)

        def over(src, x0, y0):
            h, w = src.shape[:2]
            a = src[..., 3:4] / 255.0
            reg = c[y0:y0 + h, x0:x0 + w]
            reg[..., :3] = (src[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8)
            reg[..., 3] = np.maximum(reg[..., 3], src[..., 3])
        bx, by = 20, Hc - 42 - 14
        # composée en miroir (la machine regarde à GAUCHE sur la planche) : le panneau « #memes » reste lisible, il n'est
        # jamais retourné (le perso regarde G par défaut -> face=-1 ne retourne rien)
        def ovm(src, x0, y0, flip=True):
            over(src[:, ::-1] if flip else src, Wc - x0 - src.shape[1], y0)
        ovm(sign, 0, by + 4, flip=False)                              # le panneau planté derrière, à droite
        ovm(pist, bx + 28, by + 6)                                    # le piston qui sort de la coque
        ovm(pince, bx + 33, by + 6 - 31)                              # la pince au bout du piston
        ovm(wheel, bx - 6, Hc - wheel.shape[0])                       # roues derrière
        ovm(wheel, bx + 44 - 16, Hc - wheel.shape[0])
        ovm(body, bx + (44 - body.shape[1]) // 2, Hc - 14 - body.shape[0])
        return c
    vide = dk.crop('r14_0').copy(); vide[:VIDE_ROWS, :, 3] = 0       # Darky sorti : le haut du cockpit (sa tête) enlevé
    ims = [compose(dk.crop('r14_0')), compose(vide)]                  # avec Darky dedans / vide
    al = np.maximum(ims[0][..., 3], ims[1][..., 3]) > 0
    ys, xs = np.where(al)
    ims = [c[ys.min():ys.max() + 1, xs.min():xs.max() + 1] for c in ims]
    d = os.path.join(SPR, 's19_machine')
    os.makedirs(d, exist_ok=True)
    h0, w0 = ims[0].shape[:2]
    can = np.zeros((h0 + 2, 2 * w0 + 4, 4), np.uint8)
    can[1:-1, 1:1 + w0] = ims[0]; can[1:-1, 3 + w0:3 + 2 * w0] = ims[1]
    Image.fromarray(can).save(os.path.join(d, 'sheet_rgba.png'))
    json.dump(dict(boxes=[dict(id='r0_0', row=0, k=0, x=1, y=1, w=w0, h=h0), dict(id='r0_1', row=0, k=1, x=3 + w0, y=1, w=w0, h=h0)]),
              open(os.path.join(d, 'boxes.json'), 'w'))
    cat = dict(perso='Darky', key='s19_machine', regarde_par_defaut='G', hauteur_debout_px=int(h0),
               animations=[dict(nom='machine', categorie='special', images=['r0_0'], regarde='G', boucle='non', impact=None,
                                ancre='pieds', fps_conseille=1,
                                description='Darky aux commandes de sa machine de débris (pièces de sa planche : machine ronde r14_0, '
                                            'roues r14_5, piston r13_2, pince r13_25, panneau « #memes »)'),
                           dict(nom='vide', categorie='special', images=['r0_1'], regarde='G', boucle='non', impact=None,
                                ancre='pieds', fps_conseille=1, description='la même machine, cockpit vide (Darky sorti)')],
               poses_fixes=[dict(nom='machine', image='r0_0', regarde='G', ancre='pieds', description='la machine, Darky dedans'),
                            dict(nom='vide', image='r0_1', regarde='G', ancre='pieds', description='la machine vide')],
               effets=[], a_eviter=[], meilleure_pose_dialogue='r0_0', notes='Composition pour la scène 19 (catalogue de Darky).')
    json.dump(cat, open(os.path.join(d, 'catalogue.json'), 'w'), ensure_ascii=False, indent=1)
    catalog._CATS['s19_machine'] = catalog.Catalog('s19_machine', sprites_dir=d, catalogue_path=os.path.join(d, 'catalogue.json'))
    sprites.FAMILLE['s19_machine'] = 'x2'
    _DONE[0] = True


# =========================================================================================== fx : le noyau qui décompte
def fx_noyau(dst, cam, age, dur, seed, p):
    """p: x, y (noyau, attach off='core'), f0 (image absolue du début), side (+1 : l'écran à droite du noyau), alpha,
    glitch (0..1 : l'écran grésille)"""
    f = p.get('f0', 0) + age
    al = p.get('alpha', 1.0) * min(1.0, (age + 1) / 4.0) * min(1.0, max(0.0, (dur - age) / 4.0))
    if al <= 0.01: return
    X, Y = cam.w2s(p['x'], p['y'])
    z = cam.z
    side = p.get('side', 1)
    size = int(max(30, min(96, 6.0 * z)))
    txt = compte(f)
    tw = _ui.text_w('00:00', 'vt', size) + size * 0.5
    th = size * 1.05
    cx = X + side * (size * 0.9 + tw / 2)
    cy = Y - size * 1.15
    gl = p.get('glitch', 0.0)
    jx = ((f * 37) % 7 - 3) * gl * 2.0
    # faisceau noyau -> écran
    pts = np.array([(X, Y), (cx - side * tw / 2, cy - th / 2), (cx - side * tw / 2, cy + th / 2)], np.float32)
    fill_poly(dst, pts, (40, 40, 255), 0.18 * al, additive=True)
    glow(dst, X, Y, size * 0.9, color=(40, 50, 255), gain=0.55 * al)
    box = _ui.rrect(cx - tw / 2 + jx, cy - th / 2, cx + tw / 2 + jx, cy + th / 2, size * 0.18)
    fill_poly(dst, box, (12, 6, 40), 0.78 * al)
    line_mask_draw(dst, [np.vstack([box, box[:1]])], (60, 60, 255), width=max(2.0, size / 16), alpha=0.9 * al, additive=True)
    glow(dst, cx + jx, cy, tw * 0.6, th * 0.8, color=(30, 30, 200), gain=0.35 * al)
    blink = 1.0 if (f // 15) % 2 == 0 else 0.82
    if gl > 0.05:
        _ui.glitch_text(dst, txt, cx + jx, cy - size * 0.55, 'vt', size, '#ff5a40', f, gl, seed % 97, anchor='c', spacing=2, alpha=al * blink)
    else:
        _ui.put_text(dst, txt, cx + jx, cy - size * 0.55, 'vt', size, '#ff5a40', anchor='c', alpha=al * blink, spacing=2)


# =========================================================================================== fx : colonne de pixels
def fx_colonne(dst, cam, age, dur, seed, p):
    """p: x, y (point d'arrivée, monde), h (hauteur du corps, monde), t_land (âge de l'atterrissage), col (BGR), w (largeur
    du faisceau, monde)"""
    X, Y = cam.w2s(p['x'], p['y'])
    z = cam.z
    tl = p.get('t_land', 30)
    col = p.get('col', (255, 240, 150))
    wb = p.get('w', 22.0) * z
    hb = p.get('h', 34.0) * z
    r = np.random.default_rng(seed)
    out = max(0.0, 1.0 - max(0, age - tl) / 14.0)                         # le faisceau s'éteint après l'arrivée
    grow = _ease((age + 1) / 7.0)
    ytop = -40
    ybot = ytop + (Y + 10 - ytop) * grow
    if out > 0:
        # faisceau : cœur blanc + halo cyan, plus large en bas
        k = (0.55 + 0.45 * math.sin(age * 0.9)) * out
        for (ww, gain, c_) in ((wb * 1.6, 0.35, col), (wb * 0.8, 0.55, col), (wb * 0.25, 0.9, (255, 255, 255))):
            poly = np.array([(X - ww * 0.55, ytop), (X + ww * 0.55, ytop), (X + ww / 2, ybot), (X - ww / 2, ybot)], np.float32)
            fill_poly(dst, poly, c_, gain * k, blur=max(1.0, ww * 0.12), additive=True)
        glow(dst, X, Y, wb * 1.4, wb * 0.45, color=col, gain=0.8 * out)
    # carrés qui pleuvent puis convergent vers le corps
    n = int(p.get('n', 70))
    bs = max(3, int(round(2.0 * z)))
    for i in range(n):
        t0 = r.random() * max(1.0, tl - 6)
        sp = 0.6 + r.random() * 0.8
        tx = X + (r.random() - 0.5) * wb * 0.9
        ty = Y - r.random() * hb
        sx0 = X + (r.random() - 0.5) * wb * 2.4
        u = (age - t0) / (10.0 * sp)
        if u < 0 or u > 1.25: continue
        uu = _ease(min(1.0, u))
        x = sx0 + (tx - sx0) * uu
        y = -20 + (ty + 20) * uu
        a = 1.0 if u <= 1 else max(0.0, 1 - (u - 1) / 0.25)
        c_ = (255, 255, 255) if r.random() < 0.35 else col
        X0, Y0 = int(x), int(y)
        X1, Y1 = min(W, X0 + bs), min(H, Y0 + bs)
        X0, Y0 = max(0, X0), max(0, Y0)
        if X1 > X0 and Y1 > Y0:
            roi = dst[Y0:Y1, X0:X1]
            roi[:] = (np.asarray(c_, np.float32) * a + roi * (1 - a)).astype(np.uint8)
    # atterrissage : éclat + anneau au sol
    ta = age - tl
    if 0 <= ta < 16:
        k = 1 - ta / 16.0
        glow(dst, X, Y - hb * 0.4, hb * (0.8 + ta * 0.08), color=(255, 255, 255), gain=1.1 * k)
        rr = (20 + ta * 9) * z / 3.0
        cv2.ellipse(dst, (int(X), int(Y)), (int(rr * 2.2), int(rr * 0.5)), 0, 0, 360,
                    tuple(int(v * k + 0) for v in col), max(2, int(5 * k)), cv2.LINE_AA)


# =========================================================================================== fx : la foule (PNJ en papier)
def _parts(cam, x, y, h, forme, face, hop, wave):
    """polygones écran d'une silhouette de papier (corps, tête, bras) ; wave : un bras levé qui salue"""
    hw = h * (0.30 + 0.04 * (forme % 2))
    hr = h * 0.17
    body = [(-hw, 0), (hw, 0), (hw * 0.82, h * 0.58), (hw * 0.55, h * 0.66), (-hw * 0.55, h * 0.66), (-hw * 0.82, h * 0.58)]
    if forme == 2:
        body = [(-hw * 1.1, 0), (hw * 1.1, 0), (hw * 0.6, h * 0.64), (-hw * 0.6, h * 0.64)]
    head_c = (0.0, h * 0.66 + hr * 0.92)
    arm_d = [(hw * 0.7, h * 0.56), (hw * 1.25, h * 0.30), (hw * 1.08, h * 0.24), (hw * 0.62, h * 0.44)]
    arm_u = [(hw * 0.7, h * 0.56), (hw * 1.3, h * (0.86 + 0.06 * wave)), (hw * 1.12, h * (0.9 + 0.06 * wave)), (hw * 0.62, h * 0.62)]
    arm_g = arm_u if hop > 0.3 else arm_d
    arm_r = arm_u if (wave > -0.5 or hop > 0.3) else arm_d
    head = [(head_c[0] + math.cos(a) * hr, head_c[1] + math.sin(a) * hr) for a in np.linspace(0, 2 * math.pi, 20)]

    def scr(pts):
        return np.array([cam.w2s(x + face * px, y + py) for (px, py) in pts], np.float32)
    polys = [scr(body), scr(head), scr(arm_r), scr([(-ax_, ay_) for (ax_, ay_) in arm_g])]
    eyes = [cam.w2s(x + face * (head_c[0] + ex * hr + 0.25 * hr), y + head_c[1] + 0.1 * hr) for ex in (-0.35, 0.35)]
    return polys, eyes


def _draw_pnj(dst, polys, eyes, col, s, alpha=1.0, white=0.0):
    allp = np.vstack(polys)
    pad = 6
    x0 = int(math.floor(allp[:, 0].min())) - pad; y0 = int(math.floor(allp[:, 1].min())) - pad
    x1 = int(math.ceil(allp[:, 0].max())) + pad; y1 = int(math.ceil(allp[:, 1].max())) + pad
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H or x1 - x0 > W: return
    lay = np.zeros((y1 - y0, x1 - x0, 3), np.uint8)
    msk = np.zeros((y1 - y0, x1 - x0), np.uint8)
    off = np.array([x0, y0], np.float32)
    bord = max(1, int(round(1.0 * s)))
    c = hexc(col)
    if white > 0: c = tuple(v + (255 - v) * white for v in c)
    for P in polys:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.fillPoly(msk, [q], 255, cv2.LINE_AA, 2)
        cv2.polylines(msk, [q], True, 255, bord * 8, cv2.LINE_AA, 2)
        cv2.fillPoly(lay, [q], (240, 244, 246), cv2.LINE_AA, 2)
        cv2.polylines(lay, [q], True, (240, 244, 246), bord * 8, cv2.LINE_AA, 2)
    for P in polys:
        cv2.fillPoly(lay, [np.round((P - off) * 4).astype(np.int32)], c, cv2.LINE_AA, 2)
    for P in polys:
        cv2.polylines(lay, [np.round((P - off) * 4).astype(np.int32)], True, (64, 33, 44), max(1, int(round(0.3 * s))) * 4, cv2.LINE_AA, 2)
    for (Xe, Ye) in eyes:
        cv2.circle(lay, (int((Xe - x0) * 4), int((Ye - y0) * 4)), max(1, int(0.3 * s)) * 4, (40, 30, 40), -1, cv2.LINE_AA, 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    m = msk[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0].astype(np.float32)[..., None] / 255.0 * alpha
    roi = dst[Y0:Y1, X0:X1]
    roi[:] = (lay[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * m + roi * (1 - m)).astype(np.uint8)


def fx_foule(dst, cam, age, dur, seed, p):
    """p: gens=[dict(x, d, f (image absolue d'arrivée), col, forme, face, h)], f0, bg (dict du décor, pour la profondeur),
    lum (0..1 : lumière qui monte de chacun), hop_from (image absolue : tout le monde saute de joie)"""
    from .render import depth_cam
    f = p.get('f0', 0) + age
    bg = p.get('bg')
    gens = sorted(p['gens'], key=lambda g: -g['d'])                    # du fond vers l'avant
    lum = p.get('lum', 0.0)
    for i, g in enumerate(gens):
        ta = f - g['f']
        if ta < -10: continue
        c2, sig = depth_cam(cam, g['d'], bg)
        h = g.get('h', 30.0)
        X, Y = c2.w2s(g['x'], 0.0)
        s = c2.z
        if X < -80 or X > W + 80 or Y < -80 or Y > H + 160: continue
        hb = h * s
        if ta < 0:                                     # la petite colonne de lumière qui arrive
            k = (ta + 10) / 10.0
            glow(dst, X, Y - hb * 0.5, hb * 0.35, hb * (0.6 + 0.6 * k), color=(255, 240, 170), gain=0.9 * k)
            continue
        hop = 0.0
        hf = p.get('hop_from')
        if hf is not None and f >= hf + (g['f'] % 7):
            hop = abs(math.sin((f + g['f'] * 3) * 0.42)) * 4.5
        wave = math.sin((f + g['f']) * 0.35) if ta > 6 else -1.0
        polys, eyes = _parts(c2, g['x'], hop, h, g.get('forme', 0), g.get('face', 1), hop, wave)
        white = max(0.0, 1.0 - ta / 6.0)
        if ta < 8:
            glow(dst, X, Y - hb * 0.5, hb * 0.5, hb * 1.1, color=(255, 240, 170), gain=0.8 * (1 - ta / 8.0))
        _draw_pnj(dst, polys, eyes, g.get('col', '#9ab0d8'), s, alpha=1.0, white=white)
        if lum > 0.01 and ta > 4:                       # sa lumière : un point doré au-dessus de la tête
            pulse = 0.75 + 0.25 * math.sin((f + i * 5) * 0.5)
            glow(dst, X, Y - hb * 1.15 - hop * s, hb * 0.32, color=(120, 220, 255), gain=0.9 * lum * pulse)


# =========================================================================================== fx : lumières qui montent
def fx_montee(dst, cam, age, dur, seed, p):
    """traînées dorées qui partent du bas de l'écran et convergent vers (sx, sy) écran ou (x, y) monde ; n, life (images
    de vol), rate (départs par image), spread (largeur de départ, px), col (BGR)"""
    if 'x' in p: tx, ty = cam.w2s(p['x'], p['y'])
    else: tx, ty = p['sx'], p['sy']
    col = p.get('col', (90, 210, 255))
    life = p.get('life', 16)
    rate = p.get('rate', 3.0)
    r = np.random.default_rng(seed)
    nmax = int(rate * dur) + 1
    starts = np.sort(r.random(nmax) * dur)
    sx0 = (r.random(nmax) - 0.5) * 2 * p.get('spread', W * 0.6) + W / 2
    curv = (r.random(nmax) - 0.5) * 2 * p.get('curve', 240)
    segs, segs_w = [], []
    for i in range(nmax):
        u = (age - starts[i]) / life
        if u < 0 or u > 1: continue
        def pos(uu):
            k = uu ** 1.6
            x = sx0[i] + (tx - sx0[i]) * k + curv[i] * math.sin(math.pi * k) * (1 - k)
            y = H + 40 + (ty - H - 40) * k
            return (x, y)
        pts = [pos(max(0.0, u - j * 0.06)) for j in range(6)]
        segs.append(np.array(pts, np.float32))
        segs_w.append(pts[0])
    if segs:
        line_mask_draw(dst, segs, col, width=p.get('w', 7.0), alpha=0.85 * p.get('alpha', 1.0), blur=2.0, additive=True)
        line_mask_draw(dst, segs, (235, 250, 255), width=p.get('w', 7.0) * 0.35, alpha=0.9 * p.get('alpha', 1.0), additive=True)
        for (x, y) in segs_w:
            glow(dst, x, y, 26, color=col, gain=0.6 * p.get('alpha', 1.0))
    gk = p.get('glow_target', 0.0)
    if gk > 0:
        glow(dst, tx, ty, 160 + 60 * math.sin(age * 0.4), color=col, gain=gk * min(1.0, age / 10.0))


# =========================================================================================== ui : bandeau système
def ui_bandeau(dst, f, p):
    """p: texte, sous, style ('serveur' | 'metallix'), y (centre, px), t, dur, size"""
    t = p['t']; dur = p.get('dur') or 60
    k_out = _ease((dur - t) / 5.0)
    if k_out <= 0.01: return
    style = p.get('style', 'serveur')
    texte = p['texte']; sous = p.get('sous')
    base = p.get('size', 78)
    fn = 'mont' if style == 'serveur' else 'vt'
    while base > 36 and _ui.text_w(texte, fn, base) + 260 > W * 0.88: base -= 2          # jamais rogné
    sc = 1.0 + 0.25 * max(0.0, 1 - t / 3.0)
    size = int(base * sc)
    w = _ui.text_w(texte, fn, size) + 240 * sc
    if sous: w = max(w, _ui.text_w(sous, 'monts', int(36 * sc)) + 240 * sc)
    h = (176 if sous else 140) * sc
    y = p.get('y', H * 0.5)
    cx = W / 2
    x0, x1 = cx - w / 2, cx + w / 2
    a = k_out
    if style == 'serveur':
        fill_poly(dst, _ui.rrect(x0 + 12, y - h / 2 + 16, x1 + 12, y + h / 2 + 16, 28), (0, 0, 0), 0.5 * a)
        fill_poly(dst, _ui.rrect(x0, y - h / 2, x1, y + h / 2, 28), hexc('#1e1f22'), 0.96 * a)
        fill_poly(dst, _ui.rrect(x0, y - h / 2, x0 + 14, y + h / 2, 7), hexc(VERT), a)
        cv2.polylines(dst, [np.round(_ui.rrect(x0, y - h / 2, x1, y + h / 2, 28) * 4).astype(np.int32)], True, hexc('#3ccf7a'), 16, cv2.LINE_AA, 2)
        ix = x0 + 100 * sc
        _ui.cv2_disc(dst, ix, y - (18 * sc if sous else 0), 44 * sc, hexc(VERT), a)
        ck = np.array([(ix - 22 * sc, y - (18 * sc if sous else 0)), (ix - 6 * sc, y + 16 * sc - (18 * sc if sous else 0)),
                       (ix + 24 * sc, y - 18 * sc - (18 * sc if sous else 0))], np.float32)
        line_mask_draw(dst, [ck], (255, 255, 255), width=9 * sc, alpha=a, additive=False)
        _ui.put_text(dst, texte, ix + 70 * sc, y - (24 * sc if sous else 0), fn, size, '#ffffff', anchor='lm', alpha=a)
        if sous: _ui.put_text(dst, sous, ix + 70 * sc, y + 46 * sc, 'monts', int(36 * sc), '#b5f0c8', anchor='lm', alpha=a)
    else:
        fill_poly(dst, _ui.rrect(x0, y - h / 2, x1, y + h / 2, 10), (8, 4, 30), 0.82 * a)
        line_mask_draw(dst, [np.vstack([_ui.rrect(x0, y - h / 2, x1, y + h / 2, 10)] * 1)], (40, 40, 230), width=5, alpha=a, additive=False)
        gl = p.get('glitch', 0.6)
        _ui.glitch_text(dst, texte, cx, y - (34 * sc if sous else 0) - size * 0.5, 'vt', size, '#ffe2dc', f, gl, 11, anchor='c', spacing=4, alpha=a)
        if sous: _ui.put_text(dst, sous, cx, y + 30 * sc, 'vt', int(44 * sc), '#ff8a7a', anchor='c', alpha=a, spacing=2)
    if t < 2:
        glow(dst, cx, y, w * 0.6, h, color=(255, 255, 255), gain=0.5 * (1 - t / 2.0))


# =========================================================================================== ui : inserts plein écran
def _cadre(cv, titre, salon_actif='général'):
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
    for i, nom in enumerate(('général', 'best-of', 'mèmes', 'clips')):
        y = 140 + i * 66
        act = nom == salon_actif
        if act: fill_poly(cv, _ui.rrect(118, y - 27, 438, y + 27, 8), hexc('#404249'))
        _ui.put_text(cv, '#', 138, y, 'montbold', 38, '#80848e', anchor='lm')
        _ui.put_text(cv, nom, 176, y, 'montbold' if act else 'monts', 34, '#ffffff' if act else '#949ba4', anchor='lm')
    cv[92:94, 452:W] = hexc('#26272b')
    _ui.put_text(cv, titre, 492, 46, 'mont', 40, '#ffffff', anchor='lm')


def _avatar(cv, who, cx, cy, d, al=1.0):
    _ui.cv2_disc(cv, cx, cy, d / 2 + 3, hexc(NOMS_ROLE.get(who, '#99aab5')), al)
    over_pm(cv, _ui.avatar_pm(who, int(d), '#1e1f22'), int(cx - d / 2), int(cy - d / 2), al)


def _couronne(cv, x, y, s=1.0, col='#f0b232', al=1.0):
    cw = (np.array([[0, 0], [8, -12], [16, 0], [24, -12], [32, 0], [32, 10], [0, 10]], np.float32) * s) + [x, y]
    fill_poly(cv, cw, hexc(col), al)


def _interrupteur(cv, x, y, u, s=1.0):
    """u 0 = éteint (gris), 1 = allumé (vert)"""
    w, h = 92 * s, 50 * s
    col = np.array(hexc('#80848e'), np.float32) * (1 - u) + np.array(hexc(VERT), np.float32) * u
    fill_poly(cv, _ui.rrect(x, y - h / 2, x + w, y + h / 2, h / 2), tuple(float(v) for v in col))
    _ui.cv2_disc(cv, x + h / 2 + (w - h) * u, y, h * 0.4, (255, 255, 255))


def _mode_propriete(cv, t, p):
    _cadre(cv, 'Paramètres du serveur  ›  Propriété', salon_actif=None)
    x0, x1 = 560, 1820
    fill_poly(cv, _ui.rrect(x0, 170, x1, 640, 22), hexc('#2b2d31'))
    _ui.put_text(cv, 'Transférer la propriété', x0 + 50, 230, 'mont', 50, '#ffffff', anchor='lm')
    _ui.put_text(cv, 'Propriétaire actuel', x0 + 50, 320, 'montbold', 32, '#949ba4', anchor='lm')
    ts = p.get('t_annule', 10)
    u = _ease((t - ts) / 6.0) if t >= ts else 0.0
    # avant : Metallix (barré puis remplacé) ; après : Evan + couronne
    ya = 400
    if u < 1:
        _avatar(cv, 'metallix', x0 + 100, ya, 84, 1 - u)
        _ui.put_text(cv, 'Metallix', x0 + 170, ya, 'mont', 48, ROUGE, anchor='lm', alpha=1 - u)
        if t >= ts:
            ww = _ui.text_w('Metallix', 'mont', 48)
            k = _ease((t - ts) / 3.0)
            line_mask_draw(cv, [np.array([(x0 + 160, ya), (x0 + 160 + (ww + 30) * k, ya)], np.float32)], (255, 255, 255), width=8, alpha=1 - u, additive=False)
    if u > 0:
        _avatar(cv, 'evan', x0 + 100, ya, 84, u)
        _ui.put_text(cv, 'Evan', x0 + 170, ya, 'mont', 48, '#f0b232', anchor='lm', alpha=u)
        _couronne(cv, x0 + 190 + _ui.text_w('Evan', 'mont', 48), ya - 12, 1.4, al=u)
    _ui.put_text(cv, 'Transfert demandé par : Metallix (application)', x0 + 50, 520, 'monts', 34, '#b5bac1', anchor='lm')
    if t >= ts:
        y = 800
        k = 1.0 + 0.18 * max(0.0, 1 - (t - ts) / 3.0)
        txt = 'TRANSFERT DE PROPRIÉTÉ : ANNULÉ'
        size = int(62 * k)
        w = _ui.text_w(txt, 'mont', size) + 120
        cx = (x0 + x1) / 2
        fill_poly(cv, _ui.rrect(cx - w / 2, y - 92 * k, cx + w / 2, y + 92 * k, 24), hexc('#1a4d2e'))
        cv2.polylines(cv, [np.round(_ui.rrect(cx - w / 2, y - 92 * k, cx + w / 2, y + 92 * k, 24) * 4).astype(np.int32)], True, hexc('#3ccf7a'), 20, cv2.LINE_AA, 2)
        _ui.put_text(cv, txt, cx, y - 26 * k, 'mont', size, '#ffffff', anchor='cm')
        _ui.put_text(cv, '(application supprimée)', cx, y + 46 * k, 'monts', int(38 * k), '#b5f0c8', anchor='cm')


def _mode_membres(cv, t, p):
    _cadre(cv, 'Membres', salon_actif='général')
    tc = p.get('t_couronne', 8)
    u = _ease((t - tc) / 8.0) if t >= tc else 0.0
    y = 170
    _ui.put_text(cv, 'PROPRIÉTAIRE — 1', 520, y, 'montbold', 34, '#949ba4', anchor='lm')
    # la ligne de Metallix (rouge, glitch) qui s'efface quand la couronne repart
    ym, ye = y + 80, y + 260
    _ui.put_text(cv, 'MEMBRES', 520, ye - 80, 'montbold', 34, '#949ba4', anchor='lm')
    if u < 1:
        jx = ((t * 37) % 9 - 4) * 1.5 if t >= tc - 4 else 0
        _avatar(cv, 'metallix', 560 + jx, ym, 70, 1 - u)
        _ui.put_text(cv, 'Metallix', 610 + jx, ym, 'mont', 48, ROUGE, anchor='lm', alpha=1 - u)
    if t >= tc - 2 and u < 1 and t < tc + 8:
        _ui.put_text(cv, 'application supprimée', 1000, ym, 'monts', 34, '#ff8a7a', anchor='lm', alpha=1 - u)
    # Evan : d'abord dans MEMBRES, puis remonte en PROPRIÉTAIRE
    yev = ye + (ym - ye) * u
    _avatar(cv, 'evan', 560, yev, 70)
    _ui.put_text(cv, 'Evan', 610, yev, 'mont', 48, '#f0b232' if u > 0.5 else '#dbdee1', anchor='lm')
    # la couronne vole de Metallix à Evan
    xw = 610 + _ui.text_w('Metallix', 'mont', 48) + 24
    xe = 610 + _ui.text_w('Evan', 'mont', 48) + 20
    cx = xw + (xe - xw) * u
    cy = ym - 14 + (yev - ym) * u - math.sin(math.pi * u) * 90
    _couronne(cv, cx, cy, 1.5)
    if 0 < t - tc - 8 < 8:
        glow(cv, xe + 24, yev - 6, 90, color=(60, 200, 255), gain=0.9 * (1 - (t - tc - 8) / 8.0))
    others = [('ink', 'Ink'), ('darky', 'Darky'), ('ashura', 'Ashura'), ('luna', 'Luna'), ('erzo', 'Erzo'), ('hanane', 'Hanane'), ('sasaki', 'Sasaki')]
    for i, (k, nm) in enumerate(others):
        cx_ = 520 + (i % 3) * 460; cy_ = ye + 80 + (i // 3) * 76 + (1 - u) * 0
        if i == 0 and False: pass
        banni = k in ('ink', 'darky')
        _avatar(cv, k, cx_ + 34, cy_ + 20, 56, 0.45 if banni else 1.0)
        _ui.put_text(cv, nm + (' (banni)' if banni else ''), cx_ + 76, cy_ + 20, 'montbold', 36, '#6d6f78' if banni else '#dbdee1', anchor='lm')


def _mode_invitations(cv, t, p):
    _cadre(cv, 'Paramètres du serveur  ›  Invitations', salon_actif=None)
    x0, x1 = 560, 1820
    fill_poly(cv, _ui.rrect(x0, 200, x1, 520, 22), hexc('#2b2d31'))
    _ui.put_text(cv, 'Autoriser les invitations', x0 + 50, 290, 'mont', 54, '#ffffff', anchor='lm')
    ts = p.get('t_on', 6)
    u = _ease((t - ts) / 4.0) if t >= ts else 0.0
    _interrupteur(cv, x1 - 230, 290, u, 1.9)
    _ui.put_text(cv, 'Liens expirés : 14', x0 + 50, 400, 'monts', 36, '#949ba4', anchor='lm')
    if t >= ts:
        k = 1.0 + 0.2 * max(0.0, 1 - (t - ts) / 3.0)
        txt = 'Invitations : réactivées'
        size = int(78 * k)
        cx = (x0 + x1) / 2; y = 760
        w = _ui.text_w(txt, 'mont', size) + 140
        fill_poly(cv, _ui.rrect(cx - w / 2, y - 90 * k, cx + w / 2, y + 90 * k, 26), hexc('#1a4d2e'))
        cv2.polylines(cv, [np.round(_ui.rrect(cx - w / 2, y - 90 * k, cx + w / 2, y + 90 * k, 26) * 4).astype(np.int32)], True, hexc('#3ccf7a'), 20, cv2.LINE_AA, 2)
        _ui.put_text(cv, txt, cx, y, 'mont', size, '#ffffff', anchor='cm')
    else:
        _ui.put_text(cv, 'Invitations désactivées', (x0 + x1) / 2, 760, 'mont', 60, '#80848e', anchor='cm')


MODES = dict(propriete=_mode_propriete, membres=_mode_membres, invitations=_mode_invitations)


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
    dst[:] = cv2.warpAffine(cv, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# =========================================================================================== ui : barre de commande
def ui_saisie(dst, f, p):
    """p: cmd ('/unban Ink'), t_type (début de la frappe), t_send (envoi), reponse ('Ink a été débanni.'), t, dur"""
    t = p['t']; dur = p.get('dur') or 60
    k = min(_ease((t + 1) / 5.0), _ease((dur - t) / 5.0))
    if k <= 0.01: return
    cmd = p['cmd']
    t_type, t_send = p.get('t_type', 0), p.get('t_send', 14)
    x0 = W * 0.04 - (1 - k) * 700
    x1 = x0 + W * 0.50
    by0 = 192.0; bh = 92                 # en haut à gauche : les sous-titres sont en bas, compteur/notifs à droite
    fill_poly(dst, _ui.rrect(x0 - 20, by0 - 150, x1 + 20, by0 + bh + 22, 24), hexc(SALON), 0.86 * k)
    fill_poly(dst, _ui.rrect(x0, by0, x1, by0 + bh, 18), hexc(CHAMP), 0.98 * k)
    _ui.cv2_disc(dst, x0 + 50, by0 + bh / 2, 23, hexc('#b5bac1'), k)
    _ui.put_text(dst, '+', x0 + 50, by0 + bh / 2 - 2, 'montbold', 40, CHAMP, anchor='cm', alpha=k)
    yb = by0 + bh / 2
    if t < t_send:
        nc = max(0, min(len(cmd), int((t - t_type) / 1.0) + 1)) if t >= t_type else 0
        txt = cmd[:nc]
        x = x0 + 96
        if txt:
            c0 = txt.split(' ')[0]
            w = _ui.text_w(c0, 'montbold', 38) + 40
            fill_poly(dst, _ui.rrect(x, yb - 28, x + w, yb + 28, 28), hexc('#5865f2'), k)
            _ui.put_text(dst, c0, x + w / 2, yb, 'montbold', 38, '#ffffff', anchor='cm', alpha=k)
            x += w + 12
            reste = txt[len(c0):].strip()
            if reste:
                _ui.put_text(dst, reste, x, yb, 'montbold', 42, '#ffffff', anchor='lm', alpha=k)
                x += _ui.text_w(reste, 'montbold', 42)
            if (t // 6) % 2 == 0: fill_poly(dst, np.array([(x + 6, yb - 26), (x + 10, yb - 26), (x + 10, yb + 26), (x + 6, yb + 26)], np.float32), (255, 255, 255), k)
        else:
            _ui.put_text(dst, 'Envoyer un message dans #général', x, yb, 'monts', 36, '#6d6f78', anchor='lm', alpha=k)
        # le nom de qui tape, au-dessus
        _avatar(dst, 'evan', x0 + 46, by0 - 70, 64, k)
        _ui.put_text(dst, 'Evan', x0 + 96, by0 - 92, 'mont', 38, '#f0b232', anchor='lm', alpha=k)
        _couronne(dst, x0 + 110 + _ui.text_w('Evan', 'mont', 38), by0 - 104, 1.0, al=k)
        _ui.put_text(dst, 'écrit une commande…', x0 + 96, by0 - 48, 'monts', 30, '#b5bac1', anchor='lm', alpha=k)
    else:
        ts = t - t_send
        _ui.put_text(dst, 'Envoyer un message dans #général', x0 + 96, yb, 'monts', 36, '#6d6f78', anchor='lm', alpha=k)
        # le message envoyé (Evan) + la réponse verte
        _avatar(dst, 'evan', x0 + 46, by0 - 98, 64, k)
        c0 = cmd.split(' ')[0]; reste = cmd[len(c0):].strip()
        _ui.put_text(dst, c0 + ' ', x0 + 96, by0 - 118, 'montbold', 40, '#c9cdfb', anchor='lm', alpha=k)
        _ui.put_text(dst, reste, x0 + 96 + _ui.text_w(c0 + ' ', 'montbold', 40), by0 - 118, 'montbold', 40, '#ffffff', anchor='lm', alpha=k)
        if ts >= p.get('t_rep', 3) and p.get('reponse'):
            u = _ease((ts - p.get('t_rep', 3)) / 4.0)
            yr = by0 - 62
            pts = np.array([[0, -3], [22, -3], [22, -11], [38, 1], [22, 13], [22, 5], [0, 5]], np.float32) * 1.1 + [x0 + 96, yr]
            fill_poly(dst, pts, hexc(VERT), k * u)
            _ui.put_text(dst, p['reponse'], x0 + 150, yr, 'montbold', 38, '#b5f0c8', anchor='lm', alpha=k * u)
        if ts < 3:
            glow(dst, x0 + 300, by0 - 110, 380, 60, color=(255, 230, 200), gain=0.6 * (1 - ts / 3.0))


# =========================================================================================== ui : compteur et notifications
def _num(v):
    try: return int(str(v).replace(' ', '').replace(' ', ''))
    except ValueError: return 0


def _valeur(vals, fa):
    cur, prev, fc = vals[0][1], None, vals[0][0]
    for (fv, v) in vals[1:]:
        if fa >= fv: prev, cur, fc = cur, v, fv
    return cur, prev, fc


def ui_compteur(dst, f, p):
    """p: vals=[(image absolue, 'texte')], f0, t, size (44), label ('MEMBRES'), gold (0..1 : la pastille dorée)"""
    t = p['t']; fa = p.get('f0', 0) + t
    al = p.get('alpha', 1.0) * _ease((t + 1) / 5.0)
    size = int(p.get('size', 44))
    label = p.get('label', 'MEMBRES') + ' : '
    n, prev, fc = _valeur(p['vals'], fa)
    tc = fa - fc
    fname = 'montbold'
    wl = _ui.text_w(label, fname, size)
    wn = max(_ui.text_w('1 024', fname, size), _ui.text_w(str(n), fname, size))
    hh = size * 1.6
    icon = size * 1.05
    w = size * 0.55 + icon + size * 0.35 + wl + wn + size * 0.65
    x1 = W * (1 - 0.035); y0 = H * 0.045
    x0 = x1 - w
    hot = max(0.0, 1 - tc / 14.0) if prev is not None else 0.0
    gold = p.get('gold', 0.0)
    fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + hh, hh * 0.28), hexc(_ui.KIT['bg']), 0.84 * al)
    if hot > 0:
        fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + hh, hh * 0.28), hexc(VERT), 0.30 * hot * al)
    if gold > 0:
        line_mask_draw(dst, [np.vstack([_ui.rrect(x0, y0, x1, y0 + hh, hh * 0.28)])], hexc('#f0b232'), width=4, alpha=gold * al, additive=False)
    ix, iy = x0 + size * 0.55 + icon * 0.42, y0 + hh / 2
    mc = hexc(_ui.KIT['muted'])
    for (ox, sc) in ((icon * 0.26, 0.8), (0.0, 1.0)):
        _ui.cv2_disc(dst, ix + ox, iy - icon * 0.18 * sc, icon * 0.17 * sc, mc, al)
        fill_poly(dst, _ui.rrect(ix + ox - icon * 0.3 * sc, iy + icon * 0.06, ix + ox + icon * 0.3 * sc, iy + icon * 0.42 * sc, icon * 0.2 * sc), mc, al)
    tx = x0 + size * 0.55 + icon + size * 0.35
    _ui.put_text(dst, label, tx, iy, fname, size, '#ffffff', anchor='lm', alpha=al)
    nx = tx + wl
    vert = '#57f287'
    if prev is not None and tc < 6:
        u = _ease(tc / 5.0)
        _ui.put_text(dst, str(prev), nx, iy - u * size * 0.9, fname, size, '#ffffff', anchor='lm', alpha=al * (1 - u))
        _ui.put_text(dst, str(n), nx, iy + (1 - u) * size * 0.9, fname, size, vert, anchor='lm', alpha=al * u)
    else:
        _ui.put_text(dst, str(n), nx, iy, fname, size, vert if hot > 0.3 else ('#f0d060' if gold > 0.5 else '#ffffff'), anchor='lm', alpha=al)


def _fleche(dst, x, y, s, col, al):
    pts = np.array([[x, y - 3 * s], [x + 22 * s, y - 3 * s], [x + 22 * s, y - 11 * s], [x + 38 * s, y + 1 * s],
                    [x + 22 * s, y + 13 * s], [x + 22 * s, y + 5 * s], [x, y + 5 * s]], np.float32)
    fill_poly(dst, pts, hexc(col), al)


def ui_notif(dst, f, p):
    """p: nom, texte, col (avatar PNJ), role ('membre'), who (perso ou None), t, dur, f0, moves=[(image absolue, place)],
    scale, fleche ('#23a55a')"""
    t = p['t']; dur = p.get('dur', 60); fa = p.get('f0', 0) + t
    mv = p.get('moves') or [(p.get('f0', 0), 0)]
    cur = float(mv[0][1])
    for (fm, sl) in mv[1:]:
        if fa >= fm: cur = cur + (sl - cur) * _ease((fa - fm + 1) / 4.0)
    k_in = _ease((t + 1) / 5.0)
    k_out = _ease((dur - t) / 5.0)
    nmax = p.get('nmax', 4.2)
    k_slot = max(0.0, min(1.0, nmax - cur))
    k = min(k_in, k_out, k_slot)
    if k <= 0.01: return
    s = p.get('scale', 1.0)
    who = p.get('who')
    role = p.get('role') or (_ui.role_of(who) if who else 'membre')
    title = p.get('nom') or _ui.SUB.get(who, (str(who).capitalize(),))[0]
    rcol = _ui.ROLES.get(role, ('', '#99aab5'))[1]
    av = int(84 * s); pad = 18 * s
    tsz = int(38 * s); msz = int(34 * s)
    text = p.get('texte', 'a rejoint le serveur')
    wt = max(_ui.text_w(title, 'mont', tsz) + 14 * s + _ui.text_w(_ui.ROLES.get(role, ('',))[0].upper(), 'montbold', int(22 * s)) + 60 * s,
             _ui.text_w(text, 'monts', msz) + 48 * s)
    w = min(W * 0.44, av + 3 * pad + wt)
    h = av + 2 * pad
    x1 = W * (1 - 0.035) + (1 - min(k_in, k_out)) * (w + 90) + (1 - k_slot) * 60
    y0 = H * 0.045 + 44 * 1.6 + 18 + cur * (h + 12 * s)
    x0 = x1 - w
    fill_poly(dst, _ui.rrect(x0 + 6, y0 + 8, x1 + 6, y0 + h + 8, 16 * s), (0, 0, 0), 0.35 * k)
    fill_poly(dst, _ui.rrect(x0, y0, x1, y0 + h, 16 * s), hexc(_ui.KIT['card']), 0.96 * k)
    fill_poly(dst, _ui.rrect(x0, y0, x0 + 8 * s, y0 + h, 4 * s), hexc(p.get('fleche', VERT)), k)
    ax, ay = x0 + pad + 6 * s, y0 + (h - av) / 2
    if who:
        _ui.cv2_disc(dst, ax + av / 2, ay + av / 2, av / 2 + 4 * s, hexc(rcol), k)
        over_pm(dst, _ui.avatar_pm(who, av, _ui.KIT['card2']), int(ax), int(ay), k)
    else:
        _ui.cv2_disc(dst, ax + av / 2, ay + av / 2, av / 2, hexc(p.get('col', '#9ab0d8')), k)
        _ui.put_text(dst, title[:1].upper(), ax + av / 2, ay + av / 2, 'montb', int(av * 0.55), '#ffffff', anchor='cm', alpha=k)
    tx = ax + av + pad
    _ui.put_text(dst, title, tx, y0 + pad - 4 * s, 'mont', tsz, rcol if who else '#ffffff', alpha=k)
    _ui.role_pill(dst, tx + _ui.text_w(title, 'mont', tsz) + 14 * s, y0 + pad + 2 * s, role, int(20 * s), k)
    yy = y0 + pad + tsz * 1.25
    _fleche(dst, tx, yy + msz * 0.55, s, p.get('fleche', VERT), k)
    _ui.put_text(dst, text, tx + 46 * s, yy, 'monts', msz, _ui.KIT['text'], alpha=k)


_fx.FX['s19_noyau'] = fx_noyau
_fx.FX['s19_colonne'] = fx_colonne
_fx.FX['s19_foule'] = fx_foule
_fx.FX['s19_montee'] = fx_montee
_ui.UI['s19_bandeau'] = ui_bandeau
_ui.UI['s19_discord'] = ui_discord
_ui.UI['s19_saisie'] = ui_saisie
_ui.UI['s19_compteur'] = ui_compteur
_ui.UI['s19_notif'] = ui_notif
