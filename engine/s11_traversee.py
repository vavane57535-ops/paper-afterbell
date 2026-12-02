"""Briques de la scène 11 « La traversée » (ajoutées sans toucher aux autres fichiers du moteur).

- register() : planches de la scène, fabriquées à partir des planches du pack (work/s11/sprites/<clé>/) :
    * 'sentinelle'  : la boule à pointes de la planche de Metallix (r15_0..r15_2, de face, qui tourne) + deux yeux rouges
                      posés sur le noyau gris (la fiche : « boules à pointes aux yeux rouges »). Jamais un Metallix recoloré.
    * 'darkymobile' : la Darkymobile composée comme l'indique le catalogue de Darky (soucoupe_avec_darky : r10_1 d'abord,
                      coin haut-gauche à (+5, -11) du coin de r12_0, puis r12_0 par-dessus).
  Elles sont rangées dans la famille « x2 » (pixels de 2/3, comme Metallix et Darky).
- effets enregistrés dans engine.fx.FX :
    * 's11_img'  : une image d'une planche (ou une suite d'images) posée dans le monde : x, y (centre), k (échelle monde par
                   px de planche), rot (degrés), flip, alpha, glow (lueur additive), mul/add (teinte), frames + fps.
    * 's11_chain': chaîne de maillons (images de la planche de Darky) entre deux points + boule au bout.
    * 's11_fireball' : boule de feu pixel (image de Luna) ou boule chaos+feu (teinte rouge et noire), qui tourne.
"""
import os, json, math
import numpy as np
from PIL import Image
from . import catalog, sprites, fx as _fx, paths
from .gfx import tint_sprite, warp_pm, glow, hexc

ROOT = paths.ROOT
SPR = os.path.join(ROOT, 'work', 's11', 'sprites')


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


def _eyes(im):
    """deux yeux rouges (2x2 px chacun, liseré sombre) sur le noyau gris de la boule"""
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


_DONE = [False]


def register():
    if _DONE[0]: return
    m = catalog.get('metallix'); dk = catalog.get('darky')
    balls = [_eyes(m.crop(g)) for g in ('r15_0', 'r15_1', 'r15_2')]
    # cadre commun 48x48 (r15_2 fait 46 de haut) : centré
    out = []
    for b in balls:
        c = np.zeros((48, 48, 4), np.uint8)
        oy = (48 - b.shape[0]) // 2; ox = (48 - b.shape[1]) // 2
        c[oy:oy + b.shape[0], ox:ox + b.shape[1]] = b
        out.append(c)
    _save_sheet('sentinelle', out, [dict(nom='tourne', categorie='special', images=['r0_0', 'r0_1', 'r0_2'], regarde='D', boucle='propre',
                                         impact=None, ancre='centre', fps_conseille=16,
                                         description='boule à pointes de Metallix (r15_0-2) qui tourne, deux yeux rouges sur le noyau')],
                hauteur=48, notes='Sentinelle : boule à pointes de la planche de Metallix + yeux rouges (scène 11).')
    dome = dk.crop('r10_1'); sou = dk.crop('r12_0')
    Hc = sou.shape[0] + 11; Wc = max(sou.shape[1], dome.shape[1] + 5)
    c = np.zeros((Hc, Wc, 4), np.uint8)

    def over(dst, src, x0, y0):
        a = src[..., 3:4] / 255.0
        reg = dst[y0:y0 + src.shape[0], x0:x0 + src.shape[1]]
        reg[..., :3] = (src[..., :3] * a + reg[..., :3] * (1 - a)).astype(np.uint8)
        reg[..., 3] = np.maximum(reg[..., 3], src[..., 3])
    over(c, dome, 5, 0)
    over(c, sou, 0, 11)
    _save_sheet('darkymobile', [c], [dict(nom='vole', categorie='deplacement', images=['r0_0'], regarde='D', boucle='non', impact=None,
                                         ancre='centre', fps_conseille=1, description='Darky aux commandes de la Darkymobile (composition du catalogue)')],
                hauteur=46, notes='Darkymobile = soucoupe_avec_darky (catalogue de Darky).')
    for key in ('sentinelle', 'darkymobile'):
        d = os.path.join(SPR, key)
        catalog._CATS[key] = catalog.Catalog(key, sprites_dir=d, catalogue_path=os.path.join(d, 'catalogue.json'))
        sprites.FAMILLE[key] = 'x2'
    _DONE[0] = True


# ------------------------------------------------------------------ effets
def _sheet(name):
    from .sprites import sheet
    return sheet(name)


@_fx.fx('s11_img')
def s11_img(dst, cam, age, dur, seed, p):
    """image(s) d'une planche posée(s) dans le monde. p: sheet, gk ou frames(+fps), x, y (centre), k, rot, flip, alpha,
    glow (0..), glow_col, mul, add, sil, vx, vy (déplacement par image), fadein, fadeout, spin (deg/image)"""
    sh = _sheet(p['sheet'])
    frames = p.get('frames') or [p['gk']]
    gk = frames[int(age * p.get('fps', 12) / 30.0) % len(frames)] if len(frames) > 1 else frames[0]
    fr = sh.frame(gk, 'R', False)
    al = p.get('alpha', 1.0)
    if 'fadein' in p: al *= min(1.0, (age + 1) / max(1, p['fadein']))
    if 'fadeout' in p and age >= dur - p['fadeout']: al *= max(0.0, (dur - age) / max(1, p['fadeout']))
    if al <= 0.01: return
    k = p.get('k', sh.scale) * (1.0 + p.get('grow', 0.0) * age)
    x = p['x'] + p.get('vx', 0.0) * age; y = p['y'] + p.get('vy', 0.0) * age
    rot = math.radians(p.get('rot', 0.0) + p.get('spin', 0.0) * age)
    fl = -1.0 if p.get('flip') else 1.0
    c, s = math.cos(rot), math.sin(rot)
    w_, h_ = fr.w, fr.h
    # pixel (u, v) (v vers le bas) -> monde : centre + R( (u - w/2) k fl, -(v - h/2) k )
    A = np.array([[c * k * fl, s * k, 0.0], [s * k * fl, -c * k, 0.0], [0, 0, 1.0]])
    A[0, 2] = x - (c * k * fl * w_ / 2 + s * k * h_ / 2)
    A[1, 2] = y - (s * k * fl * w_ / 2 - c * k * h_ / 2)
    M = cam.M @ A
    pm = tint_sprite(fr.rgba, alpha=al, mul=p.get('mul'), sil=p.get('sil'), add=p.get('add'))
    if p.get('glow'):
        sx, sy = cam.w2s(x, y)
        glow(dst, sx, sy, max(w_, h_) * k * cam.z * 0.9, color=p.get('glow_col', hexc('#ff8a1c')), gain=p['glow'] * al)
    warp_pm(dst, pm, M)


@_fx.fx('s11_chain')
def s11_chain(dst, cam, age, dur, seed, p):
    """chaîne de maillons (planche de Darky r13_23) de (x0, y0) à (x1, y1) + boule à pointes (r12_5) au bout"""
    sh = _sheet('darky')
    fr = sh.frame('r13_23', 'R', False)
    k = p.get('k', sh.scale)
    x0, y0, x1, y1 = p['x0'], p['y0'], p['x1'], p['y1']
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / (fr.h * k * 0.9)))
    pm = tint_sprite(fr.rgba)
    for i in range(n):
        u = (i + 0.5) / n
        x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
        ang = math.atan2(y1 - y0, x1 - x0) - math.pi / 2
        c, s = math.cos(ang), math.sin(ang)
        A = np.array([[c * k, s * k, 0.0], [s * k, -c * k, 0.0], [0, 0, 1.0]])
        A[0, 2] = x - (c * k * fr.w / 2 + s * k * fr.h / 2)
        A[1, 2] = y - (s * k * fr.w / 2 - c * k * fr.h / 2)
        warp_pm(dst, pm, cam.M @ A)
    s11_img(dst, cam, age, dur, seed, dict(sheet='darky', gk='r12_5', x=x1, y=y1, k=k * 1.15, rot=p.get('rot', 0.0)))
