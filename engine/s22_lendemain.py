"""Briques de la SCÈNE 22 « Le lendemain » (scenes/s22_le_lendemain.py), ajoutées au moteur SANS modifier ses fichiers :
elles s'enregistrent dans fx.FX et ui.UI à l'import (le rendu par morceaux part d'un fork : les processus les héritent).
Une partie du dessin est copiée de engine/s03_bestof.py (PNJ en papier, cartes de la télé) et de engine/s19_retour.py
(cadre « façon messagerie », barre de commande), pour que la scène ne dépende pas des fichiers des autres scènes.

  fx 's22_pnj'       PNJ en silhouette de papier découpé (aplat pastel, liseré blanc d'autocollant, trait de crayon) avec une
                     pastille de pseudo ; profondeur d (flou du décor) ; petits sauts de rire (`rires`), grands sauts bras
                     levés (`sauts`), vu de dos (`dos` : pas d'yeux), assis par terre (`assis` : plus bas, plus petit)
  fx 's22_cassette'  la SAUVEGARDE d'Ink : une cassette vidéo « BEST-OF » qui flotte dans sa psychokinésie (lueur cyan),
                     trajectoire par images-clés absolues [(f, x, y, angle)]
  fx 's22_tele'      la télé avec un PROGRAMME absolu [(f_debut, contenu)] (contenu de decor_interieurs.contenu_ecran) :
                     l'effet peut être reposé après chaque coupe sans que le programme reparte de zéro
  ui 's22_saisie'    barre de commande compacte en haut à gauche (dessin de s19) : « /role Erzo Staff », envoi, réponse verte
  ui 's22_discord'   insert plein écran façon messagerie : 'salons' (des trous dans la liste : #best-of supprimé) ;
                     'bienvenue' (Hanane crée #bienvenue, écrit le premier message, les réactions et les réponses affluent)
  cartes_tele()      images de la télé : intro du best-of (sauvegarde d'Ink), carte d'Evan, minuteur d'Erzo image par image
Couleurs des paramètres : BGR sauf les '#rrggbb'."""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from . import fx as _fx, ui as _ui, gfx, paths
from . import decor_interieurs as _di
from .gfx import W, H, hexc, fill_poly, over_pm, glow

WORK = os.path.join(paths.ROOT, 'work', 's22')
FONTS = os.path.join(paths.ROOT, 'assets', 'fonts')

VERT = '#23a55a'
SALON = '#313338'
COLONNE = '#2b2d31'
SERVEURS = '#1e1f22'
CHAMP = '#383a40'
NOMS_ROLE = {'evan': '#f0b232', 'ink': '#e67e22', 'ashura': '#3aa0ff', 'luna': '#3aa0ff', 'erzo': '#3aa0ff',
             'hanane': '#dbdee1', 'sasaki': '#dbdee1', 'darky': '#dbdee1'}


def _ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def _smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def nombre(n):
    """1024 -> '1 024' (espace fine insécable remplacée par une espace simple : la police l'a)"""
    s = str(int(n))
    out = ''
    while len(s) > 3:
        out = ' ' + s[-3:] + out; s = s[:-3]
    return s + out


# ------------------------------------------------------------------------------------------- PNJ en papier découpé
def _z_from_s(s, d, vue='general'):
    from . import decor_ecole as de
    z = s
    for _ in range(4):
        Dd = de.distance(vue, z)
        z = s * (Dd + d) / Dd
    return z


def fx_pnj(dst, cam, age, dur, seed, p):
    """p: x, d, h (hauteur monde), col ('#rrggbb'), nom, forme (0..3), f0 (image absolue du début de l'effet),
    rires=[(f0, f1)] petits sauts, sauts=[(f0, f1)] grand saut bras levés, face (1 | -1), dos (bool), assis (bool), vue"""
    from . import decor_ecole as de
    f = p.get('f0', 0) + age
    vue = p.get('vue', 'general')
    hop = 0.0
    up = False
    for (a, b) in p.get('rires', ()):
        if a <= f < b: hop = abs(math.sin((f - a + (seed % 5)) * 0.55)) * 2.2
    for (a, b) in p.get('sauts', ()):
        if a <= f < b:
            u = (f - a) / max(1.0, b - a)
            hop = max(hop, math.sin(min(1.0, u * 1.25) * math.pi) * p.get('h', 30.0) * 0.32); up = True
    x, h = p['x'], p.get('h', 30.0)
    if p.get('assis'): h *= 0.72
    y = hop + p.get('y', 0.0)
    face = p.get('face', 1)
    forme = p.get('forme', 0)
    hw = h * (0.30 + 0.04 * (forme % 2))
    hr = h * 0.17
    body = [(-hw, 0), (hw, 0), (hw * 0.82, h * 0.58), (hw * 0.55, h * 0.66), (-hw * 0.55, h * 0.66), (-hw * 0.82, h * 0.58)]
    if forme == 2:
        body = [(-hw * 1.1, 0), (hw * 1.1, 0), (hw * 0.6, h * 0.64), (-hw * 0.6, h * 0.64)]
    if forme == 3:               # épaules carrées, capuche
        body = [(-hw * 0.95, 0), (hw * 0.95, 0), (hw * 0.95, h * 0.55), (hw * 0.6, h * 0.68), (-hw * 0.6, h * 0.68), (-hw * 0.95, h * 0.55)]
    head_c = (0.0, h * 0.66 + hr * 0.92)
    arm = [(hw * 0.7, h * 0.56), (hw * 1.25, h * 0.30), (hw * 1.08, h * 0.24), (hw * 0.62, h * 0.44)]
    if hop > 0.3 or up: arm = [(hw * 0.7, h * 0.56), (hw * 1.3, h * 0.86), (hw * 1.12, h * 0.9), (hw * 0.62, h * 0.62)]
    if up: arm = [(hw * 0.6, h * 0.58), (hw * 1.05, h * 1.08), (hw * 0.86, h * 1.12), (hw * 0.45, h * 0.64)]

    def scr(pts):
        return np.array([cam.w2s(x + face * px, y + py) for (px, py) in pts], np.float32)
    s = cam.z
    zr = _z_from_s(s, p.get('d', 0.0), vue)
    sig = de.coc(vue, zr, p.get('d', 0.0))
    hx0, hy0 = cam.w2s(x - h * 1.2, y + h * 1.35); hx1, hy1 = cam.w2s(x + h * 1.2, y - 2)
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
    for P in parts:
        q = np.round((P - off) * 4).astype(np.int32)
        cv2.polylines(lay, [q], True, (64, 33, 44), max(1, int(round(0.35 * s))) * 4, cv2.LINE_AA, 2)
    if not p.get('dos'):
        for ex in (-0.35, 0.35):
            Xe, Ye = cam.w2s(x + face * (head_c[0] + ex * hr + 0.25 * hr), y + head_c[1] + 0.1 * hr)
            cv2.circle(lay, (int((Xe - cx0) * 4), int((Ye - cy0) * 4)), max(1, int(0.32 * s)) * 4, (40, 30, 40), -1, cv2.LINE_AA, 2)
            if up:                                            # bouche ouverte (cri)
                Xm, Ym = cam.w2s(x + face * 0.25 * hr, y + head_c[1] - 0.45 * hr)
                cv2.circle(lay, (int((Xm - cx0) * 4), int((Ym - cy0) * 4)), max(1, int(0.45 * s)) * 4, (40, 30, 40), -1, cv2.LINE_AA, 2)
    if sig > 0.6:
        lay = cv2.GaussianBlur(lay, (0, 0), sig); msk = cv2.GaussianBlur(msk, (0, 0), sig)
    m = msk.astype(np.float32)[..., None] / 255.0 * p.get('alpha', 1.0)
    roi = dst[cy0:cy1, cx0:cx1]
    roi[:] = (lay * m + roi * (1 - m)).astype(np.uint8)
    nom = p.get('nom')
    if nom and p.get('pseudo', True):
        Xn, Yn = cam.w2s(x, y + head_c[1] + hr + 4.5)
        sz = int(max(20, min(38, 1.15 * s * 4.2)))
        wn = _ui.text_w(nom, 'montbold', sz)
        fill_poly(dst, _ui.rrect(Xn - wn / 2 - sz * 0.5, Yn - sz * 0.8, Xn + wn / 2 + sz * 0.5, Yn + sz * 0.55, sz * 0.6), hexc(_ui.KIT['card2']), 0.8 * p.get('alpha', 1.0))
        _ui.put_text(dst, nom, Xn, Yn - sz * 0.12, 'montbold', sz, '#dbdee1', anchor='cm', alpha=0.95 * p.get('alpha', 1.0))


# ------------------------------------------------------------------------------------------- la cassette d'Ink
def fx_cassette(dst, cam, age, dur, seed, p):
    """p: kf=[(f_abs, x, y, angle_deg)], f0, w (largeur monde, ~10), aura (0..1), lab"""
    f = p.get('f0', 0) + age
    kf = p['kf']
    if f <= kf[0][0]: k = kf[0][1:]
    elif f >= kf[-1][0]: k = kf[-1][1:]
    else:
        for a, b in zip(kf, kf[1:]):
            if a[0] <= f <= b[0]:
                u = _smooth((f - a[0]) / max(1.0, b[0] - a[0]))
                k = tuple(va + (vb - va) * u for va, vb in zip(a[1:], b[1:]))
                break
    x, y, ang = k
    y += 0.6 * math.sin(f * 0.18)                             # elle flotte
    w = p.get('w', 10.0); hgt = w * 0.58
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def pt(u, v):                                             # u, v en monde autour du centre
        return cam.w2s(x + u * ca - v * sa, y + u * sa + v * ca)
    X, Y = cam.w2s(x, y)
    pxw = w * cam.z
    au = p.get('aura', 1.0) * (0.85 + 0.15 * math.sin(f * 0.5))
    if au > 0.01:
        glow(dst, X, Y, pxw * 1.25, pxw * 0.95, color=(255, 236, 90), gain=0.55 * au)
        glow(dst, X, Y, pxw * 0.75, pxw * 0.55, color=(255, 250, 200), gain=0.35 * au)
    corps = np.array([pt(-w / 2, -hgt / 2), pt(w / 2, -hgt / 2), pt(w / 2, hgt / 2), pt(-w / 2, hgt / 2)], np.float32)
    if au > 0.01:
        cv2.polylines(dst, [np.round(corps * 4).astype(np.int32)], True, (255, 240, 120), max(2, int(pxw * 0.05)) * 4, cv2.LINE_AA, 2)
    fill_poly(dst, corps, hexc('#1d1b24'))
    eti = np.array([pt(-w * 0.38, hgt * 0.05), pt(w * 0.38, hgt * 0.05), pt(w * 0.38, hgt * 0.40), pt(-w * 0.38, hgt * 0.40)], np.float32)
    fill_poly(dst, eti, hexc('#f4efe2'))
    fen = np.array([pt(-w * 0.26, -hgt * 0.30), pt(w * 0.26, -hgt * 0.30), pt(w * 0.26, -hgt * 0.04), pt(-w * 0.26, -hgt * 0.04)], np.float32)
    fill_poly(dst, fen, hexc('#5a5566'))
    for su in (-0.16, 0.16):
        Xr, Yr = pt(w * su, -hgt * 0.17)
        _ui.cv2_disc(dst, Xr, Yr, max(2.0, pxw * 0.075), hexc('#e8e4dc'))
        _ui.cv2_disc(dst, Xr, Yr, max(1.0, pxw * 0.03), hexc('#1d1b24'))
    sz = int(max(10, pxw * 0.17))
    Xl, Yl = pt(0, hgt * 0.225)
    _ui.put_text(dst, p.get('lab', 'BEST-OF'), Xl, Yl, 'montb', sz, '#d8342c', anchor='cm', rot=ang)


# ------------------------------------------------------------------------------------------- télé à programme absolu
def fx_tele(dst, cam, age, dur, seed, p):
    """p: f0 (image absolue du début de l'effet), prog=[(f_debut, contenu)], vue, lueur, titre"""
    f = p.get('f0', 0) + age
    cur, f_s = p['prog'][0][1], p['prog'][0][0]
    for (fs, c) in p['prog']:
        if fs <= f: cur, f_s = c, fs
    q = dict(vue=p.get('vue', 'tele'), contenu=cur, lueur=p.get('lueur', 1.0), titre=p.get('titre', 'BEST-OF'), bombe=None)
    _di.fx_ecran(dst, cam, max(0, f - f_s), dur, seed, q)


# ------------------------------------------------------------------------------------------- messagerie : briques
def _avatar(cv, who, cx, cy, d, al=1.0, ring=None):
    _ui.cv2_disc(cv, cx, cy, d / 2 + 3, hexc(ring or NOMS_ROLE.get(who, '#99aab5')), al)
    over_pm(cv, _ui.avatar_pm(who, int(d), '#1e1f22'), int(cx - d / 2), int(cy - d / 2), al)


def _avatar_pnj(cv, nom, col, cx, cy, r, al=1.0):
    _ui.cv2_disc(cv, cx, cy, r, hexc(col), al)
    _ui.put_text(cv, nom[0].upper(), cx, cy - 2, 'montb', int(r * 1.05), '#2b2d31', anchor='cm', alpha=al)


def _couronne(cv, x, y, s=1.0, col='#f0b232', al=1.0):
    cw = (np.array([[0, 0], [8, -12], [16, 0], [24, -12], [32, 0], [32, 10], [0, 10]], np.float32) * s) + [x, y]
    fill_poly(cv, cw, hexc(col), al)


def _coeur(cv, cx, cy, r, col, al=1.0):
    t = np.linspace(0, 2 * math.pi, 40)
    xs = 16 * np.sin(t) ** 3
    ys = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    pts = np.stack([cx + xs * r / 17.0, cy - ys * r / 17.0], 1).astype(np.float32)
    fill_poly(cv, pts, hexc(col), al)


def _etoile(cv, cx, cy, r, col, al=1.0):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    fill_poly(cv, np.array(pts, np.float32), hexc(col), al)


def _cadre(cv, titre, salons, actif, decal=None):
    """colonne des serveurs + colonne des salons + bandeau du salon. salons = [(nom, etat)] etat 'ok' | 'supp' | 'neuf'
    decal = {nom: (dy, glow)} (glissement d'entrée, lueur)"""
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
    _ui.put_text(cv, 'SALONS TEXTUELS', 130, 128, 'montbold', 24, '#949ba4', anchor='lm')
    y = 182.0
    for nom, etat in salons:
        dy, gl = (decal or {}).get(nom, (0.0, 0.0))
        yy = y + dy
        act = nom == actif
        if etat == 'supp':
            box = _ui.rrect(118, yy - 27, 438, yy + 27, 8)
            for i in range(len(box)):                       # contour pointillé
                if i % 2 == 0:
                    a, b = box[i], box[(i + 1) % len(box)]
                    cv2.line(cv, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), hexc('#4e5058'), 2, cv2.LINE_AA)
            _ui.put_text(cv, '#', 138, yy, 'montbold', 34, '#4e5058', anchor='lm')
            _ui.put_text(cv, nom, 172, yy, 'monts', 31, '#5c5f66', anchor='lm')
            wn = _ui.text_w(nom, 'monts', 31)
            cv[int(yy) - 1:int(yy) + 2, 170:int(176 + wn)] = hexc('#80848e')
            _ui.put_text(cv, 'supprimé', 430, yy, 'montbold', 20, '#da373c', anchor='rm')
        else:
            if act or gl > 0:
                fill_poly(cv, _ui.rrect(118, yy - 27, 438, yy + 27, 8), hexc('#404249'))
            if gl > 0:
                fill_poly(cv, _ui.rrect(118, yy - 27, 438, yy + 27, 8), hexc(VERT), 0.55 * gl)
            _ui.put_text(cv, '#', 138, yy, 'montbold', 38, '#80848e', anchor='lm')
            _ui.put_text(cv, nom, 176, yy, 'montbold' if act else 'monts', 34, '#ffffff' if act else '#949ba4', anchor='lm')
            if etat == 'neuf':
                _ui.put_text(cv, 'NOUVEAU', 430, yy, 'montbold', 20, '#5ee08a', anchor='rm')
        y += 66
    cv[92:94, 452:W] = hexc('#26272b')
    _ui.put_text(cv, '#', 492, 46, 'montbold', 44, '#80848e', anchor='lm')
    _ui.put_text(cv, titre, 530, 46, 'mont', 40, '#ffffff', anchor='lm')
    # compteur de membres dans le bandeau (continuité : ils sont tous revenus)
    _ui.put_text(cv, nombre(1024) + ' membres', W - 40, 46, 'montbold', 32, '#b5bac1', anchor='rm')


def _curseur(cv, x, y, clic=-1.0):
    pts = np.array([[0, 0], [0, 34], [9, 26], [16, 41], [22, 38], [15, 24], [27, 24]], np.float32) + [x, y]
    fill_poly(cv, pts + [2, 3], (0, 0, 0), 0.4)
    fill_poly(cv, pts, (255, 255, 255))
    cv2.polylines(cv, [np.round(pts).astype(np.int32)], True, (20, 20, 20), 2, cv2.LINE_AA)
    if 0 <= clic < 1:
        cv2.circle(cv, (int(x), int(y)), int(10 + 30 * clic), (255, 255, 255), 3, cv2.LINE_AA)


SALONS_APRES = [('général', 'ok'), ('clips', 'ok'), ('vocal-du-soir', 'ok'), ('règles', 'supp'), ('annonces', 'supp'),
                ('mèmes', 'supp'), ('best-of', 'supp')]


def _mode_salons(cv, t, p):
    _cadre(cv, 'général', SALONS_APRES, 'général')
    # la souris descend sur le trou de #best-of
    yb = 182 + 6 * 66
    u = _ease((t - 2) / 14.0)
    cx, cy = 760 + (300 - 760) * u, 640 + (yb + 6 - 640) * u
    if t >= 16:
        k = 0.5 + 0.5 * math.sin((t - 16) * 0.35)
        fill_poly(cv, _ui.rrect(118, yb - 27, 438, yb + 27, 8), hexc('#da373c'), 0.18 + 0.12 * k)
    # au centre : la carte « salon supprimé »
    X0 = (452 + W) / 2
    a = _ease((t - 4) / 8.0)
    if a > 0.01:
        fill_poly(cv, _ui.rrect(X0 - 470, 170, X0 + 470, 650, 30), hexc('#2b2d31'), 0.96 * a)
        # cassette fendue
        cx0, cy0 = X0, 300
        body = np.array([[cx0 - 120, cy0 - 70], [cx0 + 120, cy0 - 70], [cx0 + 120, cy0 + 70], [cx0 - 120, cy0 + 70]], np.float32)
        fill_poly(cv, body, hexc('#1d1b24'), a)
        fill_poly(cv, np.array([[cx0 - 90, cy0 + 8], [cx0 + 90, cy0 + 8], [cx0 + 90, cy0 + 52], [cx0 - 90, cy0 + 52]], np.float32), hexc('#f4efe2'), a)
        _ui.put_text(cv, 'BEST-OF', cx0, cy0 + 30, 'montb', 34, '#d8342c', anchor='cm', alpha=a)
        for su in (-48, 48):
            _ui.cv2_disc(cv, cx0 + su, cy0 - 28, 22, hexc('#e8e4dc'), a)
            _ui.cv2_disc(cv, cx0 + su, cy0 - 28, 8, hexc('#1d1b24'), a)
        crack = np.array([[cx0 + 6, cy0 - 74], [cx0 - 14, cy0 - 30], [cx0 + 10, cy0 - 4], [cx0 - 18, cy0 + 30], [cx0 + 4, cy0 + 74]], np.float32)
        cv2.polylines(cv, [np.round(crack).astype(np.int32)], False, hexc(SALON), 9, cv2.LINE_AA)
        _ui.put_text(cv, '#best-of', X0, 450, 'montb', 84, '#ffffff', anchor='cm', alpha=a)
        _ui.put_text(cv, 'Ce salon a été supprimé.', X0, 540, 'monts', 46, '#b5bac1', anchor='cm', alpha=a)
        _ui.put_text(cv, '(pendant le raid)', X0, 600, 'monts', 34, '#80848e', anchor='cm', alpha=a)
    _curseur(cv, cx, cy)


MSG_HANANE = 'bienvenue. y a du monde, cette fois.'
REPONSES = [('Kévin', '#9ab0d8', 'salut !!!'), ('Inès', '#e8a0b0', 'on est là <3'), ('Yanis', '#a8d8a0', 'présent'),
            ('Tom', '#c0a8e0', 'premier'), ('Lola', '#f0c890', 'trop contente de revenir')]


def _mode_bienvenue(cv, t, p):
    t_new = p.get('t_new', 8)
    t_type = p.get('t_type', 16)
    cps = p.get('cps', 1.5)
    t_send = p.get('t_send', t_type + int(len(MSG_HANANE) / cps) + 5)
    u_new = _ease((t - t_new) / 6.0)
    if t < t_new:
        sal = [('général', 'ok')] + SALONS_APRES[1:]
        dec = None
        actif, titre = 'général', 'général'
    else:
        sal = [('bienvenue', 'neuf')] + [('général', 'ok')] + SALONS_APRES[1:]
        dec = {nm: (-66 * (1 - u_new), 0.0) for nm, _ in sal}
        dec['bienvenue'] = (-40 * (1 - u_new), max(0.0, 1 - (t - t_new) / 24.0))
        actif, titre = 'bienvenue', 'bienvenue'
    _cadre(cv, titre, sal, actif, dec)
    # le « + » de création de salon
    _ui.put_text(cv, '+', 428, 128, 'montb', 40, '#ffffff' if t < t_new + 4 else '#949ba4', anchor='rm')
    if t < t_new + 6:
        u = _ease((t - 0) / max(1.0, t_new - 2))
        _curseur(cv, 760 + (414 - 760) * u, 520 + (132 - 520) * u, clic=(t - (t_new - 2)) / 6.0)
    X0 = 500
    if t < t_new:                                            # #général, vieux messages pâles
        for i, (who, txt) in enumerate((('darky', "ce soir on regarde le best-of"), ('sasaki', "j'ai réparé le bot musique"))):
            yy = 640 + i * 120
            _avatar(cv, who, X0 + 48, yy, 80, 0.5)
            _ui.put_text(cv, who.capitalize(), X0 + 110, yy - 28, 'mont', 36, NOMS_ROLE[who], anchor='lm', alpha=0.5)
            _ui.put_text(cv, txt, X0 + 110, yy + 20, 'monts', 38, '#dbdee1', anchor='lm', alpha=0.5)
    else:
        a = u_new
        _ui.cv2_disc(cv, X0 + 60, 200, 58, hexc('#41434a'), a)
        _ui.put_text(cv, '#', X0 + 60, 196, 'montb', 72, '#ffffff', anchor='cm', alpha=a)
        _ui.put_text(cv, 'Bienvenue dans #bienvenue !', X0 + 150, 178, 'montb', 56, '#ffffff', anchor='lm', alpha=a)
        _ui.put_text(cv, "C'est le début du salon. Salon créé par Hanane.", X0 + 150, 236, 'monts', 34, '#b5bac1', anchor='lm', alpha=a)
        cv[300:302, X0:W - 60] = hexc('#3f4147')
    # zone de saisie
    by0, bh = 968, 84
    fill_poly(cv, _ui.rrect(X0, by0, W - 50, by0 + bh, 16), hexc(CHAMP))
    _ui.cv2_disc(cv, X0 + 46, by0 + bh / 2, 22, hexc('#b5bac1'))
    _ui.put_text(cv, '+', X0 + 46, by0 + bh / 2 - 2, 'montbold', 38, CHAMP, anchor='cm')
    yb = by0 + bh / 2
    if t_type <= t < t_send:
        nc = max(0, min(len(MSG_HANANE), int((t - t_type) * cps) + 1))
        txt = MSG_HANANE[:nc]
        _ui.put_text(cv, txt, X0 + 92, yb, 'monts', 44, '#ffffff', anchor='lm')
        xc = X0 + 92 + _ui.text_w(txt, 'monts', 44) + 4
        if (t // 6) % 2 == 0: cv[int(yb) - 24:int(yb) + 24, int(xc):int(xc) + 4] = (255, 255, 255)
        _ui.put_text(cv, 'Hanane est en train d\'écrire…', X0 + 8, by0 - 26, 'montbold', 28, '#dbdee1', anchor='lm')
    else:
        ph = 'Envoyer un message dans #bienvenue' if t >= t_new else 'Envoyer un message dans #général'
        _ui.put_text(cv, ph, X0 + 92, yb, 'monts', 38, '#6d6f78', anchor='lm')
    if t >= t_send:
        ts = t - t_send
        k = _ease(ts / 4.0)
        ym = 400 - 14 * (1 - k)
        if ts < 5: fill_poly(cv, _ui.rrect(X0 - 10, ym - 70, W - 50, ym + 92, 12), hexc('#3a3c43'), 0.8 * (1 - ts / 5.0))
        _avatar(cv, 'hanane', X0 + 56, ym - 4, 96, k)
        _ui.put_text(cv, 'Hanane', X0 + 130, ym - 40, 'mont', 42, '#dbdee1', anchor='lm', alpha=k)
        _ui.role_pill(cv, X0 + 150 + _ui.text_w('Hanane', 'mont', 42), ym - 40, 'ancienne_fondatrice', 24, k)
        _ui.put_text(cv, MSG_HANANE, X0 + 130, ym + 26, 'monts', 54, '#ffffff', anchor='lm', alpha=k)
        # réactions : le compteur file jusqu'à 1 024
        tr = ts - 6
        if tr >= 0:
            n = 1 + 1023 * _smooth(tr / 34.0) ** 1.6
            a = _ease(tr / 3.0)
            rx, ry = X0 + 130, ym + 110
            lab = nombre(n)
            w1 = 88 + _ui.text_w('1 024', 'montbold', 36)
            fill_poly(cv, _ui.rrect(rx, ry - 30, rx + w1, ry + 30, 14), hexc('#3b405a'), a)
            cv2.polylines(cv, [np.round(_ui.rrect(rx, ry - 30, rx + w1, ry + 30, 14)).astype(np.int32)], True, hexc('#5865f2'), 3, cv2.LINE_AA)
            _coeur(cv, rx + 36, ry + 1, 19, '#f23f43', a)
            _ui.put_text(cv, lab, rx + 66, ry, 'montbold', 36, '#ffffff', anchor='lm', alpha=a)
            if tr >= 8:
                n2 = 1 + 611 * _smooth((tr - 8) / 30.0) ** 1.4
                rx2 = rx + w1 + 18
                w2 = 88 + _ui.text_w('612', 'montbold', 36)
                a2 = _ease((tr - 8) / 3.0)
                fill_poly(cv, _ui.rrect(rx2, ry - 30, rx2 + w2, ry + 30, 14), hexc('#2b2d31'), a2)
                _etoile(cv, rx2 + 36, ry, 20, '#f0b232', a2)
                _ui.put_text(cv, nombre(n2), rx2 + 66, ry, 'montbold', 36, '#ffffff', anchor='lm', alpha=a2)
        # les réponses affluent
        for i, (nm, col, txt) in enumerate(REPONSES):
            tt = ts - 12 - i * 6
            if tt < 0: break
            a = _ease(tt / 4.0)
            yy = 600 + i * 66 + 10 * (1 - a)
            _avatar_pnj(cv, nm, col, X0 + 56, yy, 26, a)
            _ui.put_text(cv, nm, X0 + 100, yy, 'mont', 34, col, anchor='lm', alpha=a)
            _ui.put_text(cv, txt, X0 + 112 + _ui.text_w(nm, 'mont', 34), yy, 'monts', 36, '#dbdee1', anchor='lm', alpha=a)
        if ts >= 20:
            dots = '.' * (1 + (ts // 5) % 3)
            _ui.put_text(cv, f'Kévin, Inès et {nombre(1022)} autres sont en train d\'écrire' + dots, X0 + 8, by0 - 26, 'montbold', 28,
                         '#dbdee1', anchor='lm')


MODES = {'salons': _mode_salons, 'bienvenue': _mode_bienvenue}


def ui_discord(dst, f, p):
    """p: mode, t, t_off (ajouté à t : un 2e plan qui continue l'animation), zoom, pousse (par image), foc=(x, y) px"""
    t = p['t'] + p.get('t_off', 0)
    cv = np.empty((H, W, 3), np.uint8)
    MODES[p['mode']](cv, t, p)
    sc = p.get('zoom', 1.0) * (1.0 + p.get('pousse', 0.0) * p['t'])
    fx_, fy_ = p.get('foc', (W * 0.6, H * 0.45))
    if abs(sc - 1.0) < 1e-4:
        dst[:] = cv
        return
    M = np.array([[sc, 0, (1 - sc) * fx_], [0, sc, (1 - sc) * fy_]], np.float32)
    dst[:] = cv2.warpAffine(cv, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


# ------------------------------------------------------------------------------------------- barre de commande
def ui_saisie(dst, f, p):
    """p: cmd ('/role Erzo Staff'), who ('evan'), t_type, t_send, reponse, t_rep, t, dur"""
    t = p['t']; dur = p.get('dur') or 60
    k = min(_ease((t + 1) / 5.0), _ease((dur - t) / 5.0))
    if k <= 0.01: return
    who = p.get('who', 'evan')
    cmd = p['cmd']
    t_type, t_send = p.get('t_type', 0), p.get('t_send', 14)
    x0 = W * 0.04 - (1 - k) * 700
    x1 = x0 + W * 0.50
    by0 = 192.0; bh = 92
    fill_poly(dst, _ui.rrect(x0 - 20, by0 - 150, x1 + 20, by0 + bh + 22, 24), hexc(SALON), 0.88 * k)
    fill_poly(dst, _ui.rrect(x0, by0, x1, by0 + bh, 18), hexc(CHAMP), 0.98 * k)
    _ui.cv2_disc(dst, x0 + 50, by0 + bh / 2, 23, hexc('#b5bac1'), k)
    _ui.put_text(dst, '+', x0 + 50, by0 + bh / 2 - 2, 'montbold', 40, CHAMP, anchor='cm', alpha=k)
    yb = by0 + bh / 2
    nom = _ui.SUB.get(who, (who.capitalize(),))[0]
    col = NOMS_ROLE.get(who, '#dbdee1')
    if t < t_send:
        nc = max(0, min(len(cmd), int((t - t_type) / 0.8) + 1)) if t >= t_type else 0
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
        _avatar(dst, who, x0 + 46, by0 - 70, 64, k)
        _ui.put_text(dst, nom, x0 + 96, by0 - 92, 'mont', 38, col, anchor='lm', alpha=k)
        if who == 'evan': _couronne(dst, x0 + 110 + _ui.text_w(nom, 'mont', 38), by0 - 104, 1.0, al=k)
        _ui.put_text(dst, 'écrit une commande…', x0 + 96, by0 - 48, 'monts', 30, '#b5bac1', anchor='lm', alpha=k)
    else:
        ts = t - t_send
        _ui.put_text(dst, 'Envoyer un message dans #général', x0 + 96, yb, 'monts', 36, '#6d6f78', anchor='lm', alpha=k)
        _avatar(dst, who, x0 + 46, by0 - 98, 64, k)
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


_fx.FX['s22_pnj'] = fx_pnj
_fx.FX['s22_cassette'] = fx_cassette
_fx.FX['s22_tele'] = fx_tele
_ui.UI['s22_saisie'] = ui_saisie
_ui.UI['s22_discord'] = ui_discord


# ------------------------------------------------------------------------------------------- cartes de la télé
def _pfont(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def _avatar_rgb(who, d):
    pm = _ui.avatar_pm(who, d, '#1e1f22')
    a = pm[..., 3:4].astype(np.float32) / 255.0
    rgb = np.where(a > 0, pm[..., :3].astype(np.float32) / np.maximum(a, 1e-3), 0)[..., ::-1]
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255).astype(np.uint8), pm[..., 3:4]], -1), 'RGBA')


def cartes_tele():
    """écrit work/s22/tele_*.png (512 x 400) et renvoie {nom: chemin} ; 'erzo' = motif « …{i}… » (une image par image)"""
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

    p = os.path.join(WORK, 'tele_intro.png')
    im, d = fond(0)
    texte(d, 'BEST-OF', 64, 150)
    texte(d, "SAUVEGARDE D'INK", 236, 62, fill=(255, 244, 192))
    texte(d, 'RESTAURÉE', 306, 54, fill=(190, 255, 200), stroke=6)
    im.save(p); out['intro'] = p

    p = os.path.join(WORK, 'tele_evan.png')
    im, d = fond(1)
    av = _avatar_rgb('evan', 200)
    im.paste(av, ((Wc - 200) // 2, 28), av)
    texte(d, 'EVAN', 232, 96)
    texte(d, 'LE MEILLEUR', 328, 50, fill=(255, 244, 192), stroke=6)
    f = _pfont('Montserrat-Bold.ttf', 34)
    d.rounded_rectangle((300, 18, 498, 70), 10, fill=(20, 16, 26))
    d.text((314, 24), '12:00', font=f, fill=(120, 230, 120))
    im.save(p); out['evan'] = p

    # Erzo : le minuteur de ses quatre secondes, une image par image (30 i/s)
    base, d0 = fond(3)
    av = _avatar_rgb('erzo', 176)
    base.paste(av, ((Wc - 176) // 2, 18), av)
    texte(d0, 'ERZO', 196, 92)
    fm = _pfont('ShareTechMono-Regular.ttf', 74)
    n_img = 136
    for i in range(n_img):
        im = base.copy(); d = ImageDraw.Draw(im)
        s = min(4, i // 30)
        fini = i >= 120
        d.rounded_rectangle((126, 292, 386, 384), 14, fill=(20, 16, 26))
        col = (255, 80, 70) if (not fini or (i // 4) % 2 == 0) else (255, 230, 120)
        txt = f'00:0{s}'
        w = d.textlength(txt, font=fm)
        d.text(((Wc - w) / 2, 298), txt, font=fm, fill=col)
        u = min(1.0, i / 120.0)
        d.rectangle((140, 372, 140 + int(232 * u), 378), fill=(255, 80, 70))
        im.save(os.path.join(WORK, f'tele_erzo_{i}.png'))
    out['erzo'] = os.path.join(WORK, 'tele_erzo_{i}.png')
    out['erzo_n'] = n_img
    return out


# ------------------------------------------------------------------------------------------- insert : la télé plein cadre
_TP = {}


def _tp_statique():
    """le meuble de la télé autour de l'écran (bois, cadre sombre, boutons, haut-parleur) + masques de l'écran"""
    if 'fond' in _TP: return _TP
    sw, sh = 1180, 922                                       # écran (rapport des cartes 512 x 400)
    x0, y0 = int(W * 0.43 - sw / 2), int(H / 2 - sh / 2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bois = np.empty((H, W, 3), np.float32)
    bois[:] = (38, 78, 128)                                  # BGR : bois brun chaud
    veine = 0.5 + 0.5 * np.sin(yy * 0.045 + 3.0 * np.sin(xx * 0.004 + yy * 0.01))
    bois *= (0.82 + 0.18 * veine)[..., None]
    bois *= (1.05 - 0.35 * ((xx / W - 0.45) ** 2 + (yy / H - 0.5) ** 2))[..., None]
    fond = np.clip(bois, 0, 255).astype(np.uint8)
    cv2.rectangle(fond, (x0 - 46, y0 - 46), (x0 + sw + 46, y0 + sh + 46), (26, 30, 36), -1, cv2.LINE_AA)
    cv2.rectangle(fond, (x0 - 46, y0 - 46), (x0 + sw + 46, y0 + sh + 46), (70, 96, 120), 6, cv2.LINE_AA)
    px = x0 + sw + 120                                       # panneau : deux boutons, une grille de haut-parleur
    for k, cy in enumerate((y0 + 170, y0 + 400)):
        cv2.circle(fond, (px + 90, cy), 70, (22, 26, 30), -1, cv2.LINE_AA)
        cv2.circle(fond, (px + 90, cy), 58, (90, 110, 128), -1, cv2.LINE_AA)
        a = math.radians(-60 + 110 * k)
        cv2.line(fond, (px + 90, cy), (int(px + 90 + 50 * math.cos(a)), int(cy + 50 * math.sin(a))), (24, 28, 32), 8, cv2.LINE_AA)
    for k in range(9):
        yk = y0 + 560 + k * 34
        cv2.line(fond, (px + 20, yk), (px + 160, yk), (24, 46, 78), 10, cv2.LINE_AA)
    u = (xx[y0:y0 + sh, x0:x0 + sw] - x0) / sw * 2 - 1
    v = (yy[y0:y0 + sh, x0:x0 + sw] - y0) / sh * 2 - 1
    rr = np.maximum(np.abs(u) - 0.93, 0) ** 2 + np.maximum(np.abs(v) - 0.91, 0) ** 2
    alpha = np.clip(1.0 - rr / 0.0049, 0, 1)                 # coins arrondis du tube
    vig = 1 - 0.38 * (u * u + v * v) ** 1.5
    lig = 0.88 + 0.12 * (np.mod(np.arange(sh, dtype=np.float32), 4) < 2)[:, None]
    reflet = np.exp(-((u + 0.45) ** 2 / 0.10 + (v + 0.62) ** 2 / 0.05)) * 46.0
    _TP.update(fond=fond, box=(x0, y0, sw, sh), alpha=alpha[..., None], mul=(vig * lig)[..., None], reflet=reflet[..., None])
    return _TP


def _tp_image(cur, age):
    sw, sh = _TP['box'][2], _TP['box'][3]
    if cur in ('neige', 'bestof', 'mire', 'eteint', 'rouge'):
        img = _di.contenu_ecran(cur, age, 7)
        if img is None: return np.zeros((sh, sw, 3), np.float32)
        return cv2.resize(img.astype(np.float32), (sw, sh), interpolation=cv2.INTER_NEAREST if cur == 'neige' else cv2.INTER_LINEAR)
    path = cur
    if '{i}' in cur:
        i = age
        while i > 0 and not os.path.exists(cur.format(i=i)): i -= 1
        path = cur.format(i=i)
    if path not in _TP:
        if len([k for k in _TP if isinstance(k, str) and k.endswith('.png')]) > 40:
            for k in [k for k in _TP if isinstance(k, str) and k.endswith('.png')]: del _TP[k]
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        _TP[path] = cv2.resize(im, (sw, sh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    return _TP[path]


def ui_tele_plein(dst, f, p):
    """INSERT plein cadre sur l'écran de la vieille télé (le meuble en bois autour) : lisible (minuteur d'Erzo).
    p: f0 (image absolue du début), prog=[(f_debut, contenu)] (même programme que 's22_tele'), pousse (par image), t"""
    st = _tp_statique()
    t = p['t']
    fa = p.get('f0', 0) + t
    cur, f_s = p['prog'][0][1], p['prog'][0][0]
    for (fs, c) in p['prog']:
        if fs <= fa: cur, f_s = c, fs
    age = max(0, fa - f_s)
    x0, y0, sw, sh = st['box']
    img = _tp_image(cur, age)
    fl = 0.95 + 0.05 * math.sin(fa * 0.9 + 1.3) * math.sin(fa * 0.37)
    scr = (img * st['mul'] * fl + st['reflet'])
    cv = st['fond'].copy()
    zone = cv[y0:y0 + sh, x0:x0 + sw].astype(np.float32)
    cv[y0:y0 + sh, x0:x0 + sw] = np.clip(zone * (1 - st['alpha']) + scr * st['alpha'], 0, 255).astype(np.uint8)
    sc = 1.0 + p.get('pousse', 0.0) * t
    fx_, fy_ = x0 + sw / 2, y0 + sh / 2
    if abs(sc - 1.0) < 1e-4:
        dst[:] = cv
        return
    M = np.array([[sc, 0, (1 - sc) * fx_], [0, sc, (1 - sc) * fy_]], np.float32)
    dst[:] = cv2.warpAffine(cv, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


_ui.UI['s22_tele_plein'] = ui_tele_plein
