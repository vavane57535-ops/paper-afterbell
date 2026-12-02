"""Briques de la SCÈNE 18 « La tour et la corbeille » (scenes/s18_la_tour.py), ajoutées SANS modifier les autres fichiers du
moteur : elles s'enregistrent dans fx.FX et ui.UI à l'import (le rendu part d'un fork : les processus les héritent).

  register()        planches de la scène (work/s18/sprites/<clé>/), famille « x2 » (pixels de Metallix et Darky) :
                      's18_sentinelle' : la boule à pointes de la planche de Metallix (r15_0..r15_2, qui tourne) + deux yeux
                                         rouges posés sur le noyau gris (même recette que la scène 11 : jamais un Metallix
                                         recoloré) ;
                      's18_machine'    : la machine de débris de Darky, MÊME composition que la scène 19 (pièces de SA
                                         planche : machine ronde r14_0, roues r14_5, piston r13_2, pince r13_25, panneau
                                         « #memes » en carton) + les étapes du montage (coque seule, + roues, + piston et
                                         pince) pour la voir s'assembler.
  fx 's18_img'      image(s) d'une planche posée(s) dans le monde (copie de s11_img) : pièces qui volent vers la machine.
  fx 's18_logs'     lignes du journal d'audit qui flottent dans la corbeille (cartes sombres translucides, texte net, à une
                    profondeur donnée : parallaxe) ; chaque ligne apparaît à son image.
  fx 's18_ciel'     « SUPPRESSION : MM:SS — CORBEILLE INCLUSE » dans le ciel de la corbeille : compte à rebours calculé à partir
                    du numéro d'image (05:35 à l'image 0 de la scène), texte jamais rogné (rétréci et recalé dans le cadre).
  ui 's18_bouton'   insert TGP : le panneau « Intégrations » et le bouton « Retirer l'autorisation » en très gros plan, le
                    doigt GANTÉ de Sasaki (dessin de la scène 3 : le miroir du clic « Autoriser ») qui tremble au-dessus, puis
                    descend (sans toucher : la scène 19 commence sur l'appui).
  ui 's18_ecrit'    MP de Darky vu par Sasaki : barre « Envoyer un message à @Darky », « Darky est en train d'écrire… » (les
                    points sautent et, cette fois, NE s'arrêtent PAS), puis son message « sasaki. règle ce problème. ».
Couleurs des paramètres : BGR, sauf les chaînes '#rrggbb'."""
import os, json, math
import numpy as np
from PIL import Image
from . import catalog, sprites, fx as _fx, ui as _ui, paths
from .gfx import W, H, tint_sprite, warp_pm, glow, hexc, fill_poly, line_mask_draw, over_pm

ROOT = paths.ROOT
SPR = os.path.join(ROOT, 'work', 's18', 'sprites')


def compte(f, depart=335.0, fps=30.0):
    """texte « MM:SS » du compte à rebours à l'image f de la scène (05:35 à l'image 0, arrondi au-dessus)"""
    s = max(0, int(math.ceil(depart - f / fps - 1e-6)))
    return f'{s // 60:02d}:{s % 60:02d}'


# =========================================================================================== planches
def _save_sheet(key, images, anims, poses=(), regarde='D', hauteur=None, notes=''):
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
    cat = dict(perso=key, key=key, regarde_par_defaut=regarde, hauteur_debout_px=hauteur, animations=anims,
               poses_fixes=list(poses), effets=[], a_eviter=[], meilleure_pose_dialogue='r0_0', notes=notes)
    json.dump(cat, open(os.path.join(d, 'catalogue.json'), 'w'), ensure_ascii=False, indent=1)
    catalog._CATS[key] = catalog.Catalog(key, sprites_dir=d, catalogue_path=os.path.join(d, 'catalogue.json'))
    sprites.FAMILLE[key] = 'x2'
    return d


def _eyes(im):
    """deux yeux rouges (2x2 px chacun, liseré sombre) sur le noyau gris de la boule (recette de la scène 11)"""
    im = im.copy()
    rgb = im[..., :3].astype(int)
    al = im[..., 3] > 0
    grey = al & (abs(rgb[..., 0] - rgb[..., 1]) < 18) & (abs(rgb[..., 1] - rgb[..., 2]) < 18) & (rgb[..., 0] > 120)
    h, w = al.shape
    yy, xx = np.mgrid[0:h, 0:w]
    near = grey & (abs(yy - h / 2) < 9) & (abs(xx - w / 2) < 9)
    ys, xs = np.where(near)
    cy, cx = int(round(ys.mean())), int(round(xs.mean()))
    for ex in (cx - 3, cx + 2):
        im[cy - 2:cy + 2, ex - 1:ex + 3, :3] = (40, 0, 8); im[cy - 2:cy + 2, ex - 1:ex + 3, 3] = 255
        im[cy - 1:cy + 1, ex:ex + 2, :3] = (255, 34, 20)
    im[cy - 1, cx - 3, :3] = (255, 200, 180)
    im[cy - 1, cx + 2, :3] = (255, 200, 180)
    return im


_GLYPH = {   # petite police pixel 5x5 (« #memes » sur le panneau), la même que la scène 19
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
    im[0:h, :, :3] = (226, 206, 160); im[0:h, :, 3] = 255
    im[0, :, :3] = im[h - 1, :, :3] = (120, 86, 52); im[:h, 0, :3] = im[:h, w - 1, :3] = (120, 86, 52)
    x = 2
    for ch in txt:
        g = _GLYPH[ch]
        for j, row in enumerate(g):
            for i, c in enumerate(row):
                if c == '#': im[3 + j, x + i, :3] = (70, 40, 120)
        x += 6
    im[h:h + 6, w // 2 - 1:w // 2 + 1, :3] = (110, 80, 50); im[h:h + 6, w // 2 - 1:w // 2 + 1, 3] = 255
    return im


VIDE_ROWS = 12
MACHINE = {}            # positions des pièces dans l'image de la machine (px, origine en haut à gauche, après recadrage)
_DONE = [False]


def register():
    if _DONE[0]: return
    m = catalog.get('metallix'); dk = catalog.get('darky')
    # ---- sentinelle
    balls = [_eyes(m.crop(g)) for g in ('r15_0', 'r15_1', 'r15_2')]
    out = []
    for b in balls:
        c = np.zeros((48, 48, 4), np.uint8)
        oy = (48 - b.shape[0]) // 2; ox = (48 - b.shape[1]) // 2
        c[oy:oy + b.shape[0], ox:ox + b.shape[1]] = b
        out.append(c)
    _save_sheet('s18_sentinelle', out, [dict(nom='tourne', categorie='special', images=['r0_0', 'r0_1', 'r0_2'], regarde='D',
                                              boucle='propre', impact=None, ancre='centre', fps_conseille=16,
                                              description='boule à pointes de Metallix (r15_0-2) qui tourne, deux yeux rouges sur le noyau'),
                                         dict(nom='fonce', categorie='attaque', images=['r0_0', 'r0_1', 'r0_2'], regarde='D',
                                              boucle='non', impact=2, ancre='centre', fps_conseille=16,
                                              description='la même boule qui fonce sur sa cible (coup de bélier) : touche à la 3e image')],
                hauteur=48, notes='Sentinelle : boule à pointes de la planche de Metallix + yeux rouges (recette de la scène 11).')
    # ---- machine de débris (composition de la scène 19 + étapes du montage)
    wheel = dk.crop('r14_5'); pist = dk.crop('r13_2'); pince = dk.crop('r13_25')
    sign = _panneau_memes()
    Wc, Hc = 100, 124
    bx, by = 20, Hc - 42 - 14
    plein = dk.crop('r14_0')
    vide = plein.copy(); vide[:VIDE_ROWS, :, 3] = 0
    slots = dict(panneau=(0, by + 4, sign), piston=(bx + 28, by + 6, pist), pince=(bx + 33, by + 6 - 31, pince),
                 roue1=(bx - 6, Hc - wheel.shape[0], wheel), roue2=(bx + 44 - 16, Hc - wheel.shape[0], wheel))
    body_xy = (bx + (44 - plein.shape[1]) // 2, Hc - 14 - plein.shape[0])

    def compose(body, parts):
        c = np.zeros((Hc, Wc, 4), np.uint8)

        def over(src, x0, y0):
            h, w = src.shape[:2]
            a = src[..., 3:4] / 255.0
            reg = c[y0:y0 + h, x0:x0 + w]
            reg[..., :3] = (src[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8)
            reg[..., 3] = np.maximum(reg[..., 3], src[..., 3])
        for nm in ('panneau', 'piston', 'pince', 'roue1', 'roue2'):          # même ordre de superposition que la scène 19
            if nm in parts:
                x0, y0, src = slots[nm]; over(src, x0, y0)
        over(body, *body_xy)
        return c
    TOUT = ('panneau', 'piston', 'pince', 'roue1', 'roue2')
    ims = [compose(plein, TOUT), compose(vide, TOUT), compose(vide, ()), compose(vide, ('roue1', 'roue2')),
           compose(vide, ('roue1', 'roue2', 'piston', 'pince')), compose(np.zeros_like(vide), ('panneau',))]
    al = np.zeros(ims[0].shape[:2], bool)
    for c in ims: al |= c[..., 3] > 0
    ys, xs = np.where(al)
    y0c, x0c = ys.min(), xs.min()
    ims = [c[ys.min():ys.max() + 1, xs.min():xs.max() + 1] for c in ims]
    for nm, (x0, y0, src) in slots.items():
        MACHINE[nm] = (x0 - x0c + src.shape[1] / 2.0, y0 - y0c + src.shape[0] / 2.0)
    MACHINE['size'] = (ims[0].shape[1], ims[0].shape[0])
    MACHINE['cockpit'] = (body_xy[0] - x0c + plein.shape[1] / 2.0, body_xy[1] - y0c + VIDE_ROWS * 0.5)
    noms = ['machine', 'vide', 'coque', 'coque_roues', 'coque_roues_pince', 'panneau_seul']
    desc = ['Darky aux commandes de sa machine de débris (pièces de sa planche : machine ronde r14_0, roues r14_5, piston '
            'r13_2, pince r13_25, panneau « #memes ») : la composition de la scène 19',
            'la même machine, cockpit vide (Darky pas encore monté)', 'montage : la coque seule (machine ronde, cockpit vide)',
            'montage : la coque + les deux roues', 'montage : la coque + les roues + le piston et la pince',
            'montage : le panneau « #memes » seul (pièce qui vole vers la machine ; même cadre que les autres images)']
    _save_sheet('s18_machine', ims,
                [dict(nom=n, categorie='special', images=[f'r0_{k}'], regarde='D', boucle='non', impact=None, ancre='pieds',
                      fps_conseille=1, description=d_) for k, (n, d_) in enumerate(zip(noms, desc))],
                poses=[dict(nom=n, image=f'r0_{k}', regarde='D', ancre='pieds', description=d_) for k, (n, d_) in enumerate(zip(noms, desc))],
                hauteur=int(ims[0].shape[0]), notes='Machine de débris de Darky (même composition que la scène 19) + étapes du montage.')
    _DONE[0] = True


# =========================================================================================== fx : image d'une planche
def _sheet(name):
    from .sprites import sheet
    return sheet(name)


@_fx.fx('s18_img')
def s18_img(dst, cam, age, dur, seed, p):
    """image(s) d'une planche posée(s) dans le monde. p: sheet, gk ou frames(+fps), x, y (centre), k (échelle monde par px de
    planche), rot (degrés), flip, alpha, glow, glow_col, mul, add, vx, vy (par image), x1, y1 + e (trajet de x, y vers x1, y1
    sur toute la durée, en décélérant), spin (deg/image), fadein, fadeout"""
    sh = _sheet(p['sheet'])
    frames = p.get('frames') or [p['gk']]
    gk = frames[int(age * p.get('fps', 12) / 30.0) % len(frames)] if len(frames) > 1 else frames[0]
    fr = sh.frame(gk, 'R', False)
    al = p.get('alpha', 1.0)
    if 'fadein' in p: al *= min(1.0, (age + 1) / max(1, p['fadein']))
    if 'fadeout' in p and age >= dur - p['fadeout']: al *= max(0.0, (dur - age) / max(1, p['fadeout']))
    if al <= 0.01: return
    k = p.get('k', sh.scale)
    if 'x1' in p:
        u = min(1.0, (age + 1) / max(1, dur))
        u = 1 - (1 - u) ** 3
        x = p['x'] + (p['x1'] - p['x']) * u; y = p['y'] + (p['y1'] - p['y']) * u + p.get('arc', 0.0) * 4 * u * (1 - u)
    else:
        x = p['x'] + p.get('vx', 0.0) * age; y = p['y'] + p.get('vy', 0.0) * age
    rot = math.radians(p.get('rot', 0.0) + p.get('spin', 0.0) * age * (1.0 - min(1.0, age / max(1, dur)) if 'x1' in p else 1.0))
    fl = -1.0 if p.get('flip') else 1.0
    c, s = math.cos(rot), math.sin(rot)
    w_, h_ = fr.w, fr.h
    A = np.array([[c * k * fl, s * k, 0.0], [s * k * fl, -c * k, 0.0], [0, 0, 1.0]])
    A[0, 2] = x - (c * k * fl * w_ / 2 + s * k * h_ / 2)
    A[1, 2] = y - (s * k * fl * w_ / 2 - c * k * h_ / 2)
    M = cam.M @ A
    pm = tint_sprite(fr.rgba, alpha=al, mul=p.get('mul'), sil=p.get('sil'), add=p.get('add'))
    if p.get('glow'):
        sx, sy = cam.w2s(x, y)
        glow(dst, sx, sy, max(w_, h_) * k * cam.z * 0.9, color=p.get('glow_col', hexc('#ffd040')), gain=p['glow'] * al)
    warp_pm(dst, pm, M)


# =========================================================================================== fx : journal d'audit qui flotte
@_fx.fx('s18_logs')
def fx_logs(dst, cam, age, dur, seed, p):
    """p: lignes = [(texte, couleur '#rrggbb', âge d'apparition)], x, y (monde, coin haut-gauche de la première ligne), d
    (profondeur : > 0 derrière le plan des persos), vy (montée, monde/image), size (taille du texte en px à l'échelle 1 du
    plan des persos à z=5), pas (écart entre les lignes, monde), hi = index d'une ligne mise en valeur (pulse cyan)"""
    lignes = p['lignes']
    x0, y0, d = p['x'], p['y'], p.get('d', 400.0)
    vy = p.get('vy', 0.06)
    al0 = min(1.0, (age + 1) / 8.0) * min(1.0, max(0.0, (dur - age) / 8.0)) * p.get('alpha', 1.0)
    if al0 <= 0.01: return
    pas = p.get('pas', 22.0)
    for i, (txt, col, t_in) in enumerate(lignes):
        ta = age - t_in
        if ta < 0: continue
        ka = al0 * min(1.0, (ta + 1) / 6.0)
        sway = 2.0 * math.sin(0.05 * age + i * 1.7)
        sx, sy, s = cam.depth(x0 + sway + (i % 2) * 14.0, y0 - i * pas + vy * age, d)
        size = int(max(26, min(64, p.get('size', 7.2) * s)))
        tw = _ui.text_w(txt, 'monts', size)
        pad = size * 0.45
        bx0, by0 = sx - pad, sy - size * 0.85
        bx1, by1 = sx + tw + pad, sy + size * 0.85
        if bx1 < -40 or bx0 > W + 40 or by1 < -40 or by0 > H + 40: continue
        hi = (i == p.get('hi', -1))
        pulse = 0.5 + 0.5 * math.sin(ta * 0.35) if hi else 0.0
        fill_poly(dst, _ui.rrect(bx0, by0, bx1, by1, size * 0.35), hexc('#1e1f22'), 0.62 * ka)
        line_mask_draw(dst, [np.vstack([_ui.rrect(bx0, by0, bx1, by1, size * 0.35)])],
                       hexc('#7fe8ff') if hi else hexc('#5a6070'), width=3.0 if hi else 1.6, alpha=(0.5 + 0.5 * pulse if hi else 0.55) * ka,
                       additive=False)
        fill_poly(dst, _ui.rrect(bx0, by0, bx0 + size * 0.18, by1, 3), hexc(col), 0.9 * ka)
        if hi: glow(dst, (bx0 + bx1) / 2, (by0 + by1) / 2, (bx1 - bx0) * 0.6, (by1 - by0) * 1.2, color=hexc('#7fe8ff'), gain=0.25 * pulse * ka)
        _ui.put_text(dst, txt, sx + size * 0.15, sy, 'monts', size, '#ffffff' if hi else '#dbdee1', anchor='lm', alpha=ka)


# =========================================================================================== fx : le compte à rebours dans le ciel
@_fx.fx('s18_ciel')
def fx_ciel(dst, cam, age, dur, seed, p):
    """p: f0 (image de la scène au début de l'effet), x, y (monde), d (profondeur), size (px à s=1), alpha, depart (s)"""
    al = p.get('alpha', 1.0) * min(1.0, (age + 1) / 6.0) * min(1.0, max(0.0, (dur - age) / 6.0))
    if al <= 0.01: return
    f = p.get('f0', 0) + age
    sx, sy, s = cam.depth(p['x'], p['y'], p.get('d', 2400.0))
    size = int(max(46, min(150, p.get('size', 30.0) * s)))
    if 'px' in p: size = int(p['px'])
    if 'sx' in p: sx, sy = p['sx'] * W, p['sy'] * H
    l1 = 'SUPPRESSION : ' + compte(f, p.get('depart', 335.0), p.get('fps', 30.0))
    l2 = 'CORBEILLE INCLUSE'
    s2 = int(size * 0.5)
    tw = max(_ui.text_w(l1, 'montb', size), _ui.text_w(l2, 'montb', s2) + s2)
    if tw > W * 0.86:                                     # jamais rogné : on rétrécit
        size = int(size * W * 0.86 / tw); s2 = int(size * 0.5); tw = W * 0.86
    m = W * 0.07                                          # recalé dans la zone de sécurité
    sx = min(max(sx, m + tw / 2), W - m - tw / 2)
    sy = min(max(sy, H * 0.06 + size * 0.6), H * 0.55)
    flick = 0.88 + 0.12 * math.sin(f * 0.9) * math.sin(f * 0.37)
    gl = p.get('glitch', 0.0)
    glow(dst, sx, sy + size * 0.3, tw * 0.62, size * 1.3, color=(40, 40, 230), gain=0.32 * al * flick)
    if gl > 0.05 and (f // 3) % 4 == 0:
        _ui.glitch_text(dst, l1, sx, sy, 'montb', size, '#ff3b30', f, gl, seed % 97, anchor='c', spacing=2, alpha=al * flick)
    else:
        _ui.put_text(dst, l1, sx, sy, 'montb', size, '#ff3b30', stroke=max(3, size // 18), stroke_fill='#3a0008', anchor='cm',
                     alpha=al * flick)
    _ui.put_text(dst, l2, sx, sy + size * 0.95, 'montb', s2, '#ffd0cc', stroke=max(2, s2 // 14), stroke_fill='#3a0008', anchor='cm',
                 alpha=al * 0.95, spacing=6)


# =========================================================================================== ui : le doigt au-dessus du bouton
def _finger(dst, X, Y, s, al, ang=-28.0, ombre=None):
    """doigt GANTÉ (blanc, contour noir) dont le bout est en (X, Y), venant du bas à droite ; s = échelle (dessin de la
    scène 3, engine/s03_bestof.py : le même gant, pour que le geste soit le miroir du clic « Autoriser »).
    ombre = (couleur BGR, flou) : ne dessine que la silhouette (ombre portée sur le panneau)"""
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def rot(px, py):
        return (X + c * px - sn * py, Y + sn * px + c * py)
    fw = 46 * s; fl = 300 * s
    finger = [rot(px, py) for (px, py) in
              [(-fw / 2, fw * 0.45), (-fw * 0.42, fw * 0.12), (-fw * 0.25, -fw * 0.02), (0, -fw * 0.06), (fw * 0.25, -fw * 0.02),
               (fw * 0.42, fw * 0.12), (fw / 2, fw * 0.45), (fw / 2, fl), (-fw / 2, fl)]]
    palm = [rot(px, py) for (px, py) in [(-fw * 0.7, fl * 0.62), (fw * 2.4, fl * 0.55), (fw * 2.8, fl * 1.4), (-fw * 0.9, fl * 1.4)]]
    if ombre is not None:
        for poly in (palm, finger):
            fill_poly(dst, np.array(poly, np.float32), ombre[0], al, blur=ombre[1])
        return
    for poly, col in ((palm, '#f4f4f0'), (finger, '#ffffff')):
        P = np.array(poly, np.float32)
        line_mask_draw(dst, [np.vstack([P, P[:1]])], (16, 16, 16), width=9 * s, alpha=al, additive=False)
        fill_poly(dst, P, hexc(col), al)
    for k_ in (0.42, 0.56):
        a_, b_ = rot(-fw * 0.32, fl * k_), rot(fw * 0.32, fl * k_)
        line_mask_draw(dst, [np.array([a_, b_], np.float32)], (150, 150, 160), width=4 * s, alpha=al, additive=False)
    a_, b_ = rot(fw * 0.25, fw * 0.5), rot(fw * 0.25, fl * 0.9)
    line_mask_draw(dst, [np.array([a_, b_], np.float32)], (210, 205, 215), width=7 * s, alpha=al * 0.8, additive=False)


def ui_bouton(dst, f, p):
    """insert plein écran : le panneau « Intégrations » vu de face (c'est un écran), le bouton rouge, le doigt ganté
    au-dessus. Le doigt « plane » : il est plus gros et son ombre portée est décalée tant qu'il est loin du panneau ; en
    descendant, il rapetisse et l'ombre rejoint le bout du doigt (sans toucher : l'appui est la 1re image de la scène 19).
    p: t, dur, m (échelle), tremble (px), descente = (âge début, âge fin), sueur (0..1), entree (images), haut (0..1 : niveau
    de survol en fin de descente)"""
    t = p['t']
    m = p.get('m', 1.0)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    grad = (np.array(hexc('#dfe8ff'), np.float32) * yy + np.array(hexc('#fbfcff'), np.float32) * (1 - yy))
    dst[:] = np.broadcast_to(grad, dst.shape).astype(dst.dtype)
    bxc, byc = W * 0.5 - 40 * m, H * 0.62
    for gx in np.arange((bxc % (120 * m)) - 120 * m, W, 120 * m):
        line_mask_draw(dst, [np.array([(gx, 0), (gx, H)], np.float32)], hexc('#c8d6f4'), width=1.5, alpha=0.35, additive=False)
    x_txt = bxc - 560 * m
    hb_y = byc - 430 * m
    fill_poly(dst, _ui.rrect(-40, hb_y - 120 * m, W + 40, hb_y, 0), hexc('#3a7be0'), 1.0)
    _ui.put_text(dst, 'Intégrations', x_txt, hb_y - 60 * m, 'montb', int(82 * m), '#ffffff', anchor='lm')
    _ui.put_text(dst, 'Nitro gratuit (Metallix)', x_txt, byc - 330 * m, 'montbold', int(70 * m), '#4a5878', anchor='lm')
    _ui.put_text(dst, 'Autorisé par : Sasaki', x_txt, byc - 230 * m, 'montbold', int(70 * m), '#4a5878', anchor='lm')
    bx0, bx1 = x_txt - 20 * m, x_txt + 1180 * m
    bh = 170 * m
    fill_poly(dst, _ui.rrect(bx0 + 10 * m, byc - bh / 2 + 18 * m, bx1 + 10 * m, byc + bh / 2 + 18 * m, 40 * m), hexc('#8a1c18'), 0.55)
    fill_poly(dst, _ui.rrect(bx0, byc - bh / 2, bx1, byc + bh / 2, 40 * m), hexc('#ef4a44'), 1.0)
    fill_poly(dst, _ui.rrect(bx0 + 14 * m, byc - bh / 2 + 10 * m, bx1 - 14 * m, byc - bh * 0.05, 34 * m), hexc('#ff7a70'), 0.45)
    _ui.put_text(dst, "Retirer l'autorisation", bx0 + 60 * m, byc + 2 * m, 'montb', int(76 * m), '#ffffff', anchor='lm')
    # le doigt : entre par le bas à droite, plane et tremble au-dessus de la partie libre du bouton, puis descend
    ent = p.get('entree', 10)
    u_in = 1 - (1 - min(1.0, (t + 1) / max(1, ent))) ** 3
    d0, d1 = p.get('descente', (10 ** 6, 10 ** 6))
    u_dn = 0.0 if t < d0 else min(1.0, (t - d0) / max(1, d1 - d0))
    u_dn = u_dn * u_dn * (3 - 2 * u_dn)
    hv = 1.0 - (1.0 - p.get('haut', 0.12)) * u_dn             # survol : 1 = loin du panneau, 0 = posé
    tr = p.get('tremble', 6.0) * (0.5 + 0.5 * hv)
    jx = tr * (0.7 * math.sin(t * 2.9 + 0.4) + 0.3 * math.sin(t * 7.3))
    jy = tr * 0.6 * (0.6 * math.sin(t * 3.7 + 1.1) + 0.4 * math.sin(t * 6.1))
    TX, TY = bx1 - 105 * m, byc + 6 * m
    tx = TX + (1 - u_in) * 700 * m + jx
    ty = TY + (1 - u_in) * 900 * m + jy
    s = 1.9 * m * (1.0 + 0.22 * hv)
    _finger(dst, tx + 64 * m * hv + 6 * m, ty + 46 * m * hv + 5 * m, s * 0.98, 0.30 + 0.22 * (1 - hv), ombre=((60, 30, 70), 6 + 16 * hv))
    _finger(dst, tx, ty, s, 1.0)
    sw = p.get('sueur', 0.0)
    if sw > 0:
        for i in range(3):
            ph = ((t * 0.07) + i * 0.33) % 1.0
            gx, gy = tx - (52 + 34 * i) * m, ty + (30 + 46 * i) * m + ph * 70 * m
            P = np.array([(gx, gy - 18 * m), (gx + 9 * m, gy), (gx, gy + 8 * m), (gx - 9 * m, gy)], np.float32)
            line_mask_draw(dst, [np.vstack([P, P[:1]])], (120, 70, 30), width=3 * m, alpha=sw * (1 - ph), additive=False)
            fill_poly(dst, P, hexc('#8cc8ff'), sw * (1 - ph))


_ui.UI['s18_bouton'] = ui_bouton


# =========================================================================================== ui : « Darky est en train d'écrire… »
def ui_ecrit(dst, f, p):
    """p: t, dur, y (haut de la barre, px), msg (âge où son message s'affiche ; avant : l'indicateur de frappe qui ne s'arrête
    pas), texte (son message), alpha"""
    t = p['t']
    al = p.get('alpha', 1.0) * min(1.0, (t + 1) / 3.0)
    x0, x1 = W * 0.055, W * 0.62
    by0 = p.get('y', H * 0.56); bh = 92
    t_msg = p.get('msg', 10 ** 9)
    # le message de Darky (au-dessus de la barre)
    if t >= t_msg:
        tm = t - t_msg
        k = min(1.0, (tm + 1) / 3.0)
        av = 96
        my0 = by0 - 190
        fill_poly(dst, _ui.rrect(x0 - 10, my0 - 22, x1 + 10, by0 - 26, 18), hexc('#313338'), 0.92 * al * k)
        if tm < 10:
            fill_poly(dst, _ui.rrect(x0 - 10, my0 - 22, x1 + 10, by0 - 26, 18), hexc('#f0b232'), 0.18 * al * (1 - tm / 10.0))
        _ui.cv2_disc(dst, x0 + 18 + av / 2, my0 + av / 2 + 6, av / 2 + 3, hexc('#1e1f22'), al * k)
        over_pm(dst, _ui.avatar_pm('darky', av, '#2b2d31'), int(x0 + 18), int(my0 + 6), al * k)
        tx = x0 + 18 + av + 26
        _ui.put_text(dst, 'Darky', tx, my0 + 26, 'montbold', 44, '#f2f3f5', anchor='lm', alpha=al * k)
        _ui.put_text(dst, "Aujourd'hui à 23:57", tx + _ui.text_w('Darky', 'montbold', 44) + 22, my0 + 30, 'monts', 28,
                     _ui.KIT['muted'], anchor='lm', alpha=al * k)
        _ui.put_text(dst, p.get('texte', 'sasaki. règle ce problème.'), tx, my0 + 92, 'monts', 48, '#f2f3f5', anchor='lm', alpha=al * k)
    # la barre de message
    fill_poly(dst, _ui.rrect(x0 + 5, by0 + 7, x1 + 5, by0 + bh + 7, 18), (0, 0, 0), 0.35 * al)
    fill_poly(dst, _ui.rrect(x0, by0, x1, by0 + bh, 18), hexc(_ui.KIT['card']), 0.94 * al)
    _ui.cv2_disc(dst, x0 + 52, by0 + bh / 2, 24, hexc(_ui.KIT['muted']), al)
    _ui.put_text(dst, '+', x0 + 52, by0 + bh / 2 - 2, 'montbold', 40, _ui.KIT['card'], anchor='cm', alpha=al)
    _ui.put_text(dst, 'Envoyer un message à @Darky', x0 + 100, by0 + bh / 2, 'monts', 38, _ui.KIT['muted'], anchor='lm', alpha=al)
    if t >= t_msg: return
    # l'indicateur de frappe : cette fois, les points NE s'arrêtent PAS
    ty = by0 + bh + 44
    dx0 = x0 + 18
    for i in range(3):
        ph = ((t * 1.0 / 14.0) - i * 0.18) % 1.0
        jump = max(0.0, math.sin(ph * 2 * math.pi)) * 9
        lum = 0.55 + 0.45 * max(0.0, math.sin(ph * 2 * math.pi))
        col = tuple(int(v * lum) for v in hexc('#ffffff'))
        _ui.cv2_disc(dst, dx0 + i * 26, ty - jump, 8.5, col, al)
    tx = dx0 + 3 * 26 + 14
    _ui.put_text(dst, 'Darky', tx, ty, 'montbold', 40, '#ffffff', anchor='lm', alpha=al)
    _ui.put_text(dst, " est en train d'écrire…", tx + _ui.text_w('Darky', 'montbold', 40), ty, 'monts', 40, _ui.KIT['text'],
                 anchor='lm', alpha=al)


_ui.UI['s18_ecrit'] = ui_ecrit
