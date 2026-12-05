"""Interface à l'écran : sous-titres « Nom: texte » (style de l'utilisateur), boîtes de dialogue avec portrait,
titres, textes géants, vue scanner (HUD) de Metallix, panneaux."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from . import gfx
from .gfx import W, H, hexc, fill_poly, line_mask_draw, over_pm, glow, ease, rng
from .sprites import sheet
from . import paths
import os

FONTS = paths.FONTS + os.sep
FONT_FALLBACK = 'Montserrat-Black.ttf'
CTX = {'letterbox': 0.0}       # rempli par render.render_frame avant de dessiner l'interface
FONT_FILES = {'montm': 'Montserrat-Medium.ttf', 'montbold': 'Montserrat-Bold.ttf', 'anton': 'Anton-Regular.ttf', 'bangers': 'Bangers-Regular.ttf', 'mont': 'Montserrat-ExtraBold.ttf', 'montb': 'Montserrat-Black.ttf',
              'mono': 'ShareTechMono-Regular.ttf', 'vt': 'VT323-Regular.ttf', 'monts': 'Montserrat-SemiBold.ttf'}
_F = {}
_T = {}


def font(name, size):
    k = (name, int(size))
    f = _F.get(k)
    if f is None:
        fn = FONTS + FONT_FILES.get(name, FONT_FALLBACK)
        if not os.path.exists(fn) and name == 'montm' and os.path.exists(FONTS + 'Montserrat-SemiBold.ttf'):
            fn = FONTS + 'Montserrat-SemiBold.ttf'          # la plus proche de Medium (analysis/ref_serveur.md §2.4)
        if not os.path.exists(fn):
            print(f'  [police] {fn} absente -> {FONT_FALLBACK}')
            fn = FONTS + FONT_FALLBACK
        f = ImageFont.truetype(fn, int(size)); _F[k] = f
    return f


def text_pm(text, fname='mont', size=44, fill='#ffffff', stroke=0, stroke_fill='#000000', spacing=0):
    """-> premultiplied BGRA uint8"""
    key = (text, fname, int(size), fill, stroke, stroke_fill, spacing)
    im = _T.get(key)
    if im is not None: return im
    f = font(fname, size)
    d0 = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    bb = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 8 + spacing * max(0, len(text) - 1), bb[3] - bb[1] + 8
    img = Image.new('RGBA', (max(1, w), max(1, h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if spacing:
        x = 4 - bb[0]
        for ch in text:
            d.text((x, 4 - bb[1]), ch, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
            x += d0.textlength(ch, font=f) + spacing
    else:
        d.text((4 - bb[0], 4 - bb[1]), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    a = np.asarray(img).astype(np.float32)
    al = a[..., 3:4] / 255.0
    out = np.empty(a.shape, np.uint8)
    out[..., :3] = a[..., [2, 1, 0]] * al; out[..., 3] = a[..., 3]
    if len(_T) > 600: _T.clear()
    _T[key] = out
    return out


def text_w(text, fname, size):
    return font(fname, size).getlength(text)


def put_text(dst, text, x, y, fname='mont', size=44, fill='#ffffff', stroke=0, stroke_fill='#000000', anchor='l', alpha=1.0, scale=1.0, rot=0.0, spacing=0, shadow=None):
    """anchor: l/c/r horizontally; y = top (or centre when anchor has 'm')"""
    pm = text_pm(text, fname, size, fill, stroke, stroke_fill, spacing)
    h, w = pm.shape[:2]
    ox = 0 if 'l' in anchor else (w / 2 if 'c' in anchor else w)
    oy = h / 2 if 'm' in anchor else 0
    if shadow:
        sp = text_pm(text, fname, size, shadow[0], stroke, shadow[0], spacing)
        M = np.array([[1, 0, x + shadow[1]], [0, 1, y + shadow[2]], [0, 0, 1.0]]) @ gfx.affine(scale, scale, rot) @ np.array([[1, 0, -ox], [0, 1, -oy], [0, 0, 1.0]])
        gfx.warp_pm(dst, sp, M, opacity=alpha * shadow[3], k=1)
    if abs(scale - 1) < 1e-3 and rot == 0.0:
        over_pm(dst, pm, int(round(x - ox)), int(round(y - oy)), alpha)
    else:
        M = np.array([[1, 0, x], [0, 1, y], [0, 0, 1.0]]) @ gfx.affine(scale, scale, rot) @ np.array([[1, 0, -ox], [0, 1, -oy], [0, 0, 1.0]])
        gfx.warp_pm(dst, pm, M, opacity=alpha, k=1)


def wrap(text, fname, size, maxw):
    words = text.split(' ')
    lines, cur = [], ''
    for wd in words:
        t = (cur + ' ' + wd).strip()
        if text_w(t, fname, size) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = wd
    if cur: lines.append(cur)
    return lines


# Sous-titres : couleurs MESURÉES dans ses vidéos (analysis/ref_serveur.md §2.3, cœur des traits sur la vidéo décodée ;
# elles corrigent la table du doc 02 : Ink était inversé, Luna un peu différente). Sasaki et Metallix ne parlent pas dans
# ses vidéos : couleurs PROPOSÉES (bien distinctes), à faire valider.
SUB = {
    'evan': ('Evan', '#003fe8', '#000000'),
    'erzo': ('Erzo', '#fd1d00', '#000000'),
    'ashura': ('Ashura', '#f71f22', '#000000'),
    'hanane': ('Hanane', '#00b400', '#000000'),
    'luna': ('Luna', '#d7bce4', '#80305c'),
    'darky': ('Darky', '#ec1c1c', '#fedb00'),
    'ink': ('Ink', '#e0dfdf', '#7c8a97'),              # remplissage CLAIR, contour gris-bleu (doc 02 inversé)
    'sasaki': ('Sasaki', '#ffa400', '#000000'),        # proposition (orangé, distinct du rouge d'Erzo/Ashura/Darky)
    'metallix': ('Metallix', '#ffffff', '#d00000'),    # proposition : blanc, contour rouge
    'unknown': ('??????', '#ffffff', '#d00000'),
}
# RECETTE (analysis/ref_serveur.md §2.4, mesurée au pixel sur ses vidéos 0603/0605, ramenée à 1080p) :
# Montserrat MEDIUM (500 ; l'effet « très gras » vient du contour), casse normale, nom et texte de la même couleur,
# contour plein À L'EXTÉRIEUR = 0,12 x hauteur des majuscules, interligne 1,48 x maj. (= 1,04 x taille), 1 ou 2 lignes
# centrées (jamais 3), bloc ANCRÉ PAR SON CENTRE VERTICAL, pas d'ombre / lueur / boîte, apparition et disparition sèches,
# la réplique suivante remplace la précédente à l'image même. Préréglages (taille de police, contour, interligne, centre y) :
SUB_PRESETS = {
    'bas': dict(size=124, stroke=10, pitch=129, yc=905),            # gros plans de dialogue (son style le plus fréquent)
    'haut': dict(size=86, stroke=7, pitch=90, yc=150),              # plans larges / de groupe, ou bas occupé
    'cri': dict(size=155, stroke=13, pitch=161, yc=905, lines=1),   # réplique courte criée, 1 ligne seulement
}
SUB_STYLE = dict(font='montm', maxw=1680, min_size=86, shadow=False, fade_out=0)


def cap_ratio(fname):
    """hauteur des majuscules / taille de police (0,70 pour toutes les graisses de Montserrat)"""
    r = _CAP.get(fname)
    if r is None:
        bb = font(fname, 200).getbbox('H'); r = _CAP[fname] = (bb[3] - bb[1]) / 200.0
    return r


_CAP = {}


def split_lines(text, fname, size, maxw, nmax=2, pad=0):
    """coupe en au plus nmax lignes ÉQUILIBRÉES (la plus longue ligne la plus courte possible) ; None si impossible.
    pad = marge ajoutée à chaque ligne (contour des deux côtés)"""
    words = text.split(' ')
    if text_w(text, fname, size) + pad <= maxw: return [text]
    if nmax >= 2:
        best = None
        for i in range(1, len(words)):
            a, b = ' '.join(words[:i]), ' '.join(words[i:])
            m = max(text_w(a, fname, size), text_w(b, fname, size)) + pad
            if m <= maxw and (best is None or m < best[0]): best = (m, [a, b])
        if best: return best[1]
    if nmax >= 3:
        lines = wrap(text, fname, size, maxw - pad)
        if len(lines) <= nmax and all(text_w(l, fname, size) + pad <= maxw for l in lines): return lines
    return None


def subtitle_layout(text, pos='bas', size=None, cap=None, fname=None, maxw=None):
    """-> (lignes, taille de police, contour, interligne, centre y) selon SUB_PRESETS / SUB_STYLE.
    Si 2 lignes ne suffisent pas, la taille baisse (contour et interligne suivent) jusqu'à min_size ; 3 lignes en dernier
    recours seulement (signalé). 'cri' = 1 ligne, sinon on repasse en 'bas'."""
    st = SUB_STYLE
    fname = fname or st['font']
    pr = SUB_PRESETS.get(pos, SUB_PRESETS['bas'])
    if pr.get('lines') == 1 and size is None and cap is None:
        if text_w(text, fname, pr['size']) + 2 * pr['stroke'] > (maxw or st['maxw']):
            pr = SUB_PRESETS['bas']
    cr = cap_ratio(fname)
    if size is None: size = (cap * H / cr) if cap else pr['size']
    k0 = size / float(pr['size'])
    maxw = maxw or st['maxw']
    nmax = pr.get('lines', 2)
    lines = None
    while True:
        stroke = max(3, int(round(pr['stroke'] * size / pr['size'])))
        lines = split_lines(text, fname, int(size), maxw, nmax, 2 * stroke)
        if lines or size <= st['min_size']: break
        size = max(st['min_size'], size * 0.95)
    if not lines:
        lines = split_lines(text, fname, int(size), maxw, 3, 2 * stroke) or wrap(text, fname, int(size), maxw - 2 * stroke)
        print(f'  [sous-titre] « {text[:40]}… » : {len(lines)} lignes (trop long pour 2 lignes : à raccourcir)')
    size = int(round(size))
    stroke = max(3, int(round(pr['stroke'] * size / pr['size'])))
    pitch = int(round(pr['pitch'] * size / pr['size']))
    return lines, size, stroke, pitch, pr['yc']


def subtitle(dst, f, p):
    """Sous-titre dans le style de l'utilisateur (recette mesurée : analysis/ref_serveur.md §2) : « Nom: texte », Montserrat
    Medium, nom et texte de la couleur du perso, gros contour extérieur, 1 ou 2 lignes équilibrées et centrées, bloc ancré par
    son centre vertical (pos 'bas' y=905 / 'haut' y=150 / 'cri'), jamais rogné (largeur ≤ 1680 px contour compris, bas du bloc
    au-dessus des bandes noires). Apparition sèche à t=0 (la petite voix part à cette image), disparition sèche.
    p: who, text, t, dur, pos, size (taille de police imposée), cap (hauteur des majuscules, fraction de H), x (centre),
       maxw (largeur maximale du bloc, px : bloc plus étroit posé d'un côté, à l'écart du perso qui parle),
       yc (centre vertical du bloc imposé, px ; défaut celui du préréglage ; le garde-fou « jamais rogné » s'applique toujours),
       name (remplace le nom ; '' = pas de nom), fill, stroke_fill, shadow, fade_out"""
    who = p['who']
    name, fill, stroke_col = SUB.get(who, (who.capitalize(), '#ffffff', '#000000'))
    name = p.get('name', name)
    fill = p.get('fill', fill); stroke_col = p.get('stroke_fill', stroke_col)
    txt = f'{name}: {p["text"]}' if name else p['text']
    t = p['t']; dur = p.get('dur')
    al = 1.0
    fo = p.get('fade_out', SUB_STYLE['fade_out'])
    if dur is not None and fo: al = min(1.0, max(0.0, (dur - t) / float(fo)))
    if al <= 0.01: return
    fname = p.get('font', SUB_STYLE['font'])
    pos = p.get('pos', 'bas')
    lines, size, stroke, pitch, yc = subtitle_layout(txt, pos, p.get('size'), p.get('cap'), fname, p.get('maxw'))
    if p.get('yc') is not None: yc = float(p['yc'])                 # centre du bloc imposé (px) : monter un peu un sous-titre
    capp = size * cap_ratio(fname)
    n = len(lines)
    base0 = yc - (capp + (n - 1) * pitch) / 2 + capp              # ancrage par le CENTRE du bloc, comme lui
    # jamais rogné : le bas du bloc (jambages + contour) au-dessus du bord / des bandes noires ; le haut sous le bord
    lb = CTX.get('letterbox', 0.0)
    bottom_lim = H - max(24.0, H * 0.105 * lb + 16)
    low = base0 + (n - 1) * pitch + size * 0.21 + stroke
    if low > bottom_lim: base0 -= low - bottom_lim
    top_lim = max(24.0, H * 0.105 * lb + 16)
    if CTX.get('members'): top_lim = max(top_lim, H * 0.045 + 40 * 1.6 + 14)     # sous le compteur de membres
    high = base0 - capp - stroke - size * 0.05
    if high < top_lim: base0 += top_lim - high
    fo_ = font(fname, size)
    ascent = fo_.getmetrics()[0]
    xc = p.get('x', W / 2)
    for i, ln in enumerate(lines):
        base = base0 + i * pitch
        pm = text_pm(ln, fname, size, fill, stroke, stroke_col)
        # text_pm dessine le texte à (4 - bb[0], 4 - bb[1]) (origine = ligne des ascendantes) : ligne de base = 4 - bb[1] + ascent
        bb = fo_.getbbox(ln, stroke_width=stroke)
        y_top = base - (4 - bb[1] + ascent)
        x = min(max(xc - pm.shape[1] / 2, (W - SUB_STYLE['maxw']) / 2 - 4), (W + SUB_STYLE['maxw']) / 2 + 4 - pm.shape[1])
        if p.get('shadow', SUB_STYLE['shadow']):
            sp = text_pm(ln, fname, size, '#000000', stroke, '#000000')
            over_pm(dst, sp, int(round(x + 5)), int(round(y_top + 6)), 0.45 * al)
        over_pm(dst, pm, int(round(x)), int(round(y_top)), al)


# Boîte de dialogue avec portrait (style de l'ancienne version). talk = animation/ids du portrait qui parle
# (None -> animation « parole » du catalogue, sinon la meilleure pose de dialogue).
CHAR_UI = {
    'evan': dict(name='EVAN', color='#1450ff', dark='#061a66', sheet='evan', talk=None, font='mont', scale=11, dy=0),
    'erzo': dict(name='ERZO', color='#f02810', dark='#5a0a04', sheet='erzo', talk=None, font='mont', scale=11, dy=0),
    'metallix': dict(name='METALLIX', color='#c00018', dark='#16060a', sheet='metallix', talk=None, font='mono', scale=7, dy=40),
    'unknown': dict(name='? ? ? ? ? ?', color='#c00018', dark='#16060a', sheet='metallix', talk=None, font='mono', scale=7, dy=40, sil='#050505'),
}


def char_ui(who):
    c = CHAR_UI.get(who)
    if c is None:
        name, col, _ = SUB.get(who, (who.capitalize(), '#ffffff', '#000000'))
        c = CHAR_UI[who] = dict(name=name.upper(), color=col, dark='#101018', sheet=who, talk=None, font='mont', scale=11, dy=0)
    return c


def talk_frames(ch):
    sh = sheet(ch['sheet'])
    spec = ch.get('talk') or sh.cat.first('parole', 'parle', 'idle') or sh.cat.stand_id
    a = sh.anim(spec)
    return sh, a['frames'], a['faces']


def dialog(dst, f, p):
    """p: who, text, shown (chars), t (frames since appear), out (None or frames left), side"""
    ch = char_ui(p['who'])
    side = p.get('side', 'left')
    t = p['t']
    k = ease(min(1.0, (t + 1) / 6.0), 'back')
    if p.get('out') is not None: k = ease(max(0.0, p['out'] / 4.0), 'out')
    if k <= 0.01: return
    al = min(1.0, k)
    mir = (lambda x: x) if side == 'left' else (lambda x: W - x)
    cy0 = 905
    sq = 0.75 + 0.25 * k

    def P(pts):
        return np.array([(mir(x), cy0 + (y - cy0) * sq) for x, y in pts], np.float32)
    box = P([(352, 806), (1668, 806), (1626, 1004), (310, 1004)])
    fill_poly(dst, P([(362, 818), (1680, 818), (1638, 1016), (322, 1016)]), (0, 0, 0), 0.45 * al)            # drop shadow
    fill_poly(dst, box, (6, 4, 8), 0.93 * al)
    line_mask_draw(dst, [np.vstack([box, box[:1]])], (255, 255, 255), width=6, alpha=al, additive=False)
    inner = P([(366, 818), (1650, 818), (1614, 992), (330, 992)])
    line_mask_draw(dst, [np.vstack([inner, inner[:1]])], hexc(ch['color']), width=2.5, alpha=0.9 * al, additive=False)
    # portrait
    sh, tf, tfaces = talk_frames(ch)
    talking = p['shown'] < len(p['text'])
    gk = tf[(f // 3) % len(tf)] if talking else tf[0]
    fr = sh.frame(gk, tfaces)
    sc = ch['scale']
    face = 1 if side == 'left' else -1
    px = mir(205) - (1 - k) * 260 * face
    py = 1040 + ch.get('dy', 0)
    pm = gfx.tint_sprite(fr.rgba, alpha=al, sil=hexc(ch['sil']) if ch.get('sil') else None)
    M = np.array([[1, 0, px], [0, 1, py], [0, 0, 1.0]]) @ np.array([[face * sc, 0, -face * sc * fr.ax], [0, sc, -sc * fr.ay], [0, 0, 1.0]])
    tmp = dst[:1004].copy() if False else None
    # dark outline (sticker look)
    sil = gfx.tint_sprite(fr.rgba, alpha=al, sil=(8, 6, 10))
    for ox, oy in ((-5, 0), (5, 0), (0, -5), (0, 5), (4, 4), (-4, 4), (4, -4), (-4, -4)):
        Mo = np.array([[1, 0, ox], [0, 1, oy], [0, 0, 1.0]]) @ M
        gfx.warp_pm(dst[:1004], sil, Mo)
    gfx.warp_pm(dst[:1004], pm, M)
    if ch.get('sil'):   # glowing eyes for the unknown speaker
        ex, ey = M[0, 0] * (fr.w * 0.36) + M[0, 2], M[1, 1] * (fr.h * 0.40) + M[1, 2]
        glow(dst, ex, ey, 26, 12, color=(40, 40, 255), gain=1.0)
        glow(dst, ex + face * sc * 9, ey, 26, 12, color=(40, 40, 255), gain=1.0)
    # name tag
    tag = P([(432, 752), (432 + 70 + 34 * len(ch['name']), 752), (420 + 70 + 34 * len(ch['name']), 816), (420, 816)])
    fill_poly(dst, tag, hexc(ch['dark'] if p['who'] in ('metallix', 'unknown') else ch['color']), al)
    line_mask_draw(dst, [np.vstack([tag, tag[:1]])], (255, 255, 255), width=5, alpha=al, additive=False)
    tcx = (tag[0][0] + tag[2][0]) / 2
    put_text(dst, ch['name'], tcx, 784, 'anton', 44, '#ffffff' if p['who'] not in ('metallix', 'unknown') else '#ff3040', 3, '#000000', anchor='cm', alpha=al)
    # text
    fname = ch['font']; size = 46 if fname == 'mont' else 44
    x0 = 478 if side == 'left' else 330
    lines = wrap(p['text'], fname, size, 1090)
    shown = p['shown']
    yy = 848 if len(lines) <= 2 else 832
    for ln in lines:
        if shown <= 0: break
        part = ln[:shown]
        put_text(dst, part, x0, yy, fname, size, '#ffffff', 0, alpha=al, shadow=('#000000', 3, 3, 0.8))
        shown -= len(ln) + 1
        yy += 64 if len(lines) <= 2 else 54
    if not talking and (f // 8) % 2 == 0:
        tx = 1580 if side == 'left' else 1430
        fill_poly(dst, np.array([(tx, 950), (tx + 26, 950), (tx + 13, 972)], np.float32), (255, 255, 255), al)


def title_vs(dst, f, p):
    """intro title: two names slam in. p: t, a, b, ca, cb"""
    t = p['t']
    k = ease(min(1.0, (t + 1) / 5.0), 'out3')
    out = p.get('out')
    al = 1.0 if out is None else max(0.0, out / 6.0)
    sc = 1.0 + (1 - k) * 2.2
    jx = (rng(f).random() - 0.5) * 10 * max(0.0, 1 - t / 8.0)
    y = 500
    fill_poly(dst, np.array([(0, y - 150), (W, y - 190), (W, y + 150), (0, y + 190)], np.float32), (4, 2, 6), 0.72 * al * k)
    put_text(dst, p['a'], W / 2 - 110 - (1 - k) * 900 + jx, y - 20, 'anton', 210, p['ca'], 10, '#ffffff', anchor='rm', alpha=al, rot=4, shadow=('#000000', 10, 10, 0.7))
    put_text(dst, p['b'], W / 2 + 110 + (1 - k) * 900 - jx, y + 20, 'anton', 210, p['cb'], 10, '#ffffff', anchor='lm', alpha=al, rot=4, shadow=('#000000', 10, 10, 0.7))
    if t >= 3:
        k2 = ease(min(1.0, (t - 2) / 4.0), 'back')
        put_text(dst, 'VS', W / 2, y, 'bangers', 150, '#ffe23a', 8, '#1a0a00', anchor='cm', alpha=al, scale=0.4 + 0.6 * k2, rot=-8)


def big_text(dst, f, p):
    """p: text, t, dur, x, y, size, fill, stroke_fill, font, mode ('slam'|'fade'|'type')"""
    t = p['t']; dur = p.get('dur', 60)
    al = min(1.0, (t + 1) / p.get('fin', 3)) * min(1.0, max(0.0, (dur - t) / p.get('fout', 6)))
    sc = 1.0
    if p.get('mode', 'slam') == 'slam':
        sc = 1.0 + 1.6 * (1 - ease(min(1.0, (t + 1) / 5.0), 'out3'))
    txt = p['text']
    if p.get('mode') == 'type': txt = txt[:max(0, int(t * p.get('cps', 1.5)))]
    if not txt: return
    put_text(dst, txt, p.get('x', W / 2), p.get('y', H / 2), p.get('font', 'anton'), p.get('size', 120), p.get('fill', '#ffffff'), p.get('stroke', 6), p.get('stroke_fill', '#000000'),
             anchor=p.get('anchor', 'cm'), alpha=al * p.get('alpha', 1.0), scale=sc, rot=p.get('rot', 0.0), spacing=p.get('spacing', 0), shadow=p.get('shadow'))


_SCAN = None
_HUDLUT = None


def hud(dst, f, p, cam):
    """Metallix POV. p: amt 0..1, targets [(x, y, label, lock 0..1, status)], msg, prog, boot 0..1"""
    global _SCAN, _HUDLUT
    amt = p.get('amt', 1.0)
    if amt <= 0.01: return
    if _HUDLUT is None:
        x = np.arange(256, dtype=np.float32) / 255.0
        lut = np.zeros((256, 1, 3), np.uint8)
        lut[:, 0, 2] = np.clip(30 + 255 * x ** 0.85 * 1.05, 0, 255)
        lut[:, 0, 1] = np.clip(60 * x ** 2.2, 0, 255)
        lut[:, 0, 0] = np.clip(50 * x ** 2.4, 0, 255)
        _HUDLUT = lut
        s = np.ones((H, 1), np.float32); s[::3] = 0.72; s[1::3] = 0.9
        _SCAN = (np.repeat(s, W, 1) * 255).astype(np.uint8)
    g = cv2.cvtColor(dst, cv2.COLOR_BGR2GRAY)
    g = cv2.convertScaleAbs(g, alpha=0.95, beta=6)
    red = cv2.LUT(cv2.merge([g, g, g]), _HUDLUT)
    red = cv2.multiply(red, cv2.merge([_SCAN, _SCAN, _SCAN]), scale=1 / 255.0)
    if amt < 0.999: cv2.addWeighted(dst, 1 - amt, red, amt, 0, dst=dst)
    else: dst[:] = red
    a = amt
    wh = (235, 235, 255); rd = (60, 60, 255)
    r = rng(f * 13 + 5)
    # visor borders
    top = [(0, 0), (W, 0), (W, 76)] + [(W - i * W / 24, 76 - 44 * math.sin(math.pi * i / 24)) for i in range(1, 24)] + [(0, 76)]
    fill_poly(dst, np.array(top, np.float32), (0, 0, 0), a)
    bot = [(0, H), (W, H), (W, H - 76)] + [(W - i * W / 24, H - 76 + 44 * math.sin(math.pi * i / 24)) for i in range(1, 24)] + [(0, H - 76)]
    fill_poly(dst, np.array(bot, np.float32), (0, 0, 0), a)
    # waveform
    pts = [(70 + i * 9, 150 + (r.random() - 0.5) * 70 * (0.3 + 0.7 * abs(math.sin(i * 0.37 + f * 0.5)))) for i in range(46)]
    line_mask_draw(dst, [np.array(pts, np.float32), np.array([(62, 95), (62, 205)], np.float32), np.array([(492, 95), (492, 205)], np.float32)], wh, width=2.5, alpha=0.9 * a, blur=0.6)
    # right gauge
    segs = [np.array([(1806, 780 + i * 14), (1806 + (26 if i % 4 == 0 else 14), 780 + i * 14)], np.float32) for i in range(16)]
    line_mask_draw(dst, segs, wh, width=2.5, alpha=0.8 * a)
    gy = 780 + ((f * 3) % 210)
    fill_poly(dst, np.array([(1780, gy - 8), (1796, gy), (1780, gy + 8)], np.float32), wh, 0.9 * a)
    # radar
    cv2_circle(dst, 150, 930, 58, wh, 2, 0.55 * a); cv2_circle(dst, 150, 930, 30, wh, 1.5, 0.45 * a)
    ang = f * 0.21
    line_mask_draw(dst, [np.array([(150, 930), (150 + 58 * math.cos(ang), 930 + 58 * math.sin(ang))], np.float32)], wh, width=2.5, alpha=0.8 * a)
    # corner readouts
    put_text(dst, 'UNITE M-X  //  SYS %04d' % ((f * 37) % 9999), 1500, 108, 'mono', 26, '#ffd8d8', alpha=0.85 * a)
    put_text(dst, 'REC', 1782, 150, 'mono', 30, '#ff5050', alpha=a * (1.0 if (f // 10) % 2 == 0 else 0.25))
    # targets
    for (x, y, label, lock, status) in p.get('targets', ()):
        sx, sy = cam.w2s(x, y)
        hw = 110 + (1 - lock) * 260; hh = 150 + (1 - lock) * 260
        col = wh if lock < 1 else (90, 90, 255)
        L = 34
        segs = []
        for (cx_, cy_, dx, dy) in ((sx - hw, sy - hh, 1, 1), (sx + hw, sy - hh, -1, 1), (sx + hw, sy + hh, -1, -1), (sx - hw, sy + hh, 1, -1)):
            segs.append(np.array([(cx_ + dx * L, cy_), (cx_, cy_), (cx_, cy_ + dy * L)], np.float32))
        line_mask_draw(dst, segs, col, width=4, alpha=a * (0.5 + 0.5 * lock), blur=0.5)
        if lock >= 1:
            fill_poly(dst, np.array([(sx - hw, sy - hh - 46), (sx - hw + 30 + 22 * len(label), sy - hh - 46), (sx - hw + 30 + 22 * len(label), sy - hh - 8), (sx - hw, sy - hh - 8)], np.float32), (40, 40, 230), 0.9 * a)
            put_text(dst, label, sx - hw + 14, sy - hh - 44, 'mono', 34, '#ffffff', alpha=a)
            if status: put_text(dst, status, sx - hw, sy + hh + 10, 'mono', 26, '#ffd8d8', alpha=0.9 * a)
        cv2_circle(dst, sx, sy, 22 + (1 - lock) * 40, col, 2.5, a * 0.9)
        line_mask_draw(dst, [np.array([(sx - 34, sy), (sx + 34, sy)], np.float32), np.array([(sx, sy - 34), (sx, sy + 34)], np.float32)], col, width=2, alpha=a * 0.8)
    msg = p.get('msg')
    if msg:
        y0 = p.get('msg_y', 830)
        tw = text_w(msg, 'mono', 54)
        put_text(dst, msg, W / 2, y0, 'mono', 54, '#ffffff', anchor='c', alpha=a * (1.0 if (f // 4) % 5 else 0.6), shadow=('#300000', 3, 3, 0.9))
        if p.get('prog') is not None:
            x0, x1 = W / 2 - 330, W / 2 + 330
            line_mask_draw(dst, [np.array([(x0, y0 - 28), (x1, y0 - 28), (x1, y0 - 6), (x0, y0 - 6), (x0, y0 - 28)], np.float32)], wh, width=3, alpha=a)
            fill_poly(dst, np.array([(x0 + 5, y0 - 23), (x0 + 5 + (x1 - x0 - 10) * p['prog'], y0 - 23), (x0 + 5 + (x1 - x0 - 10) * p['prog'], y0 - 11), (x0 + 5, y0 - 11)], np.float32), wh, a)


def cv2_circle(dst, x, y, r, col, width, alpha):
    pad = int(r + width + 4); x0, y0 = int(x) - pad, int(y) - pad
    if gfx.clip_roi(x0, y0, 2 * pad, 2 * pad) is None or pad > 3000: return
    m = np.zeros((2 * pad, 2 * pad), np.uint8)
    cv2.circle(m, (int((x - x0) * 16), int((y - y0) * 16)), int(r * 16), 255, max(1, int(round(width))), cv2.LINE_AA, 4)
    gfx.add_mask(dst, m, col, x0, y0, alpha)


def panel(dst, f, p):
    """filled polygon in screen space. p: pts, color, alpha"""
    fill_poly(dst, np.array(p['pts'], np.float32), hexc(p.get('color', '#000000')), p.get('alpha', 1.0))


# ====================================================================== KIT « DISCORD » (sans logo ni marque)
# Couleurs : gris d'une interface de messagerie sombre (génériques). Rôles du serveur : couleurs PROPOSÉES (sa vraie
# palette de rôles n'est pas connue) ; la hiérarchie est celle du film : propriétaire > fondateur > staff > membres.
KIT = dict(bg='#111214', card='#2b2d31', card2='#1e1f22', text='#dbdee1', muted='#949ba4', red='#f23f43', green='#23a55a')
ROLES = {
    'proprietaire': ('Propriétaire', '#f0b232'),
    'fondateur': ('Fondateur', '#e67e22'),
    'staff': ('Staff', '#3aa0ff'),
    'ancien_staff': ('Ancien staff', '#1abc9c'),
    'ancienne_fondatrice': ('Ancienne fondatrice', '#e91e63'),
    'membre': ('Membre', '#99aab5'),
    'intrus': ('???', '#d00000'),
}
# rôle AFFICHÉ de chacun (Erzo = ancien staff et Hanane = ancienne fondatrice, mais le serveur les montre « membre »)
MEMBER_ROLE = {'evan': 'proprietaire', 'ink': 'fondateur', 'ashura': 'staff', 'luna': 'staff', 'erzo': 'membre',
               'hanane': 'membre', 'sasaki': 'membre', 'darky': 'membre', 'metallix': 'intrus', 'unknown': 'intrus'}
SAFE = (0.05, 0.06, 0.95, 0.94)          # zone de sécurité des textes (fractions de l'écran) : jamais rogné


def rrect(x0, y0, x1, y1, r, n=6):
    """polygone d'un rectangle aux coins arrondis"""
    r = max(0.0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = []
    for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return np.array(pts, np.float32)


def fit_size(text, fname, size, maxw, spacing=0, min_size=18):
    """taille de police réduite pour que le texte tienne dans maxw px"""
    while size > min_size and text_w(text, fname, size) + spacing * max(0, len(text) - 1) > maxw:
        size = int(size * 0.94)
    return size


def role_of(who):
    return MEMBER_ROLE.get(who, 'membre')


_AV = {}


def avatar_pm(who, d, bg='#2b2d31', mono=None):
    """avatar ROND (BGRA prémultiplié, d x d px) : la tête du perso prise sur sa meilleure pose de dialogue, en gros
    pixels. mono = None (couleurs) | 'red' (vue scanner : rouge monochrome) | 'white' (silhouette blanche)"""
    key = (who, int(d), bg, mono)
    im = _AV.get(key)
    if im is not None: return im
    from .sprites import sheet as _sheet
    sh = _sheet(who if who != 'unknown' else 'metallix')
    fr = sh.frame(sh.cat.stand_id, sh.faces)
    rgba = fr.rgba
    al = rgba[..., 3] > 0
    hh = max(4, int(fr.h * 0.48))
    ys, xs = np.where(al[:hh])
    if len(xs) == 0: ys, xs = np.where(al)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    side = int(max(x1 - x0, y1 - y0) * 1.12) + 2
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + side * 0.06
    pad = side
    big = np.zeros((rgba.shape[0] + 2 * pad, rgba.shape[1] + 2 * pad, 4), np.uint8)
    big[pad:pad + rgba.shape[0], pad:pad + rgba.shape[1]] = rgba
    sx0, sy0 = int(round(cx - side / 2)) + pad, int(round(cy - side / 2)) + pad
    crop = big[sy0:sy0 + side, sx0:sx0 + side]
    up = cv2.resize(crop, (int(d), int(d)), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    a = up[..., 3:4] / 255.0
    rgb = up[..., :3]
    if mono == 'red':
        lum = (0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2])[..., None] / 255.0
        rgb = np.concatenate([60 + 195 * lum, 8 + 40 * lum ** 2, 4 + 30 * lum ** 2], -1)
    elif mono == 'white':
        rgb = np.full_like(rgb, 255.0)
    bgc = np.array(hexc(bg)[::-1], np.float32)               # hexc -> BGR ; ici on travaille en RGB
    comp = rgb * a + bgc * (1 - a)
    m = np.zeros((int(d) * 4, int(d) * 4), np.uint8)
    cv2.circle(m, (int(d) * 2, int(d) * 2), int(d) * 2 - 2, 255, -1, cv2.LINE_AA)
    m = cv2.resize(m, (int(d), int(d)), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255.0
    out = np.empty((int(d), int(d), 4), np.uint8)
    out[..., :3] = (comp[..., ::-1] * m).astype(np.uint8)
    out[..., 3] = (m[..., 0] * 255).astype(np.uint8)
    if len(_AV) > 80: _AV.clear()
    _AV[key] = out
    return out


def role_pill(dst, x, y, role, size=32, alpha=1.0, anchor='l', fill=None, text_col=None, upper=True):
    """pastille de rôle : pastille arrondie sombre, rond de la couleur du rôle, nom du rôle. (x, y) = coin haut gauche
    (anchor 'l') ou haut droit ('r'). Renvoie (largeur, hauteur)."""
    label, col = ROLES.get(role, (str(role), '#99aab5'))
    if upper: label = label.upper()
    fname = 'montbold'
    h = size * 1.55; dot = size * 0.62; padl = size * 0.42
    tw = text_w(label, fname, size)
    w = padl + dot + size * 0.4 + tw + size * 0.6
    if anchor == 'r': x = x - w
    fill_poly(dst, rrect(x, y, x + w, y + h, h / 2), hexc(fill or KIT['card2']), 0.92 * alpha)
    cv2_disc(dst, x + padl + dot / 2, y + h / 2, dot / 2, hexc(col), alpha)
    put_text(dst, label, x + padl + dot + size * 0.4, y + h / 2, fname, size, text_col or KIT['text'], anchor='lm', alpha=alpha)
    return w, h


def cv2_disc(dst, x, y, r, col, alpha=1.0):
    pad = int(r + 4); x0, y0 = int(x) - pad, int(y) - pad
    if gfx.clip_roi(x0, y0, 2 * pad, 2 * pad) is None: return
    m = np.zeros((2 * pad, 2 * pad), np.uint8)
    cv2.circle(m, (int((x - x0) * 16), int((y - y0) * 16)), int(r * 16), 255, -1, cv2.LINE_AA, 4)
    gfx.blend_mask(dst, m, col, x0, y0, alpha)


def members(dst, f, p):
    """COMPTEUR DE MEMBRES en haut à droite : « MEMBRES : 9 », pastille sombre sobre, lisible sur téléphone.
    p: n, prev (ancien nombre -> le chiffre défile et clignote en rouge), t (images depuis l'apparition), t_change
       (image, relative à t, du changement ; défaut 0), label ('MEMBRES'), size (40), alpha, dur, fade (0 = apparition sèche)"""
    t = p['t']; dur = p.get('dur')
    fin = p.get('fade', 0)                          # apparition sèche par défaut (fade = n images de fondu)
    al = p.get('alpha', 1.0) * (min(1.0, (t + 1) / float(fin)) if fin else 1.0)
    if dur is not None and fin: al *= min(1.0, max(0.0, (dur - t) / float(fin)))
    if al <= 0.01: return
    size = int(p.get('size', 40))
    label = p.get('label', 'MEMBRES') + ' : '
    n, prev = p['n'], p.get('prev')
    tc = t - p.get('t_change', 0)
    fname = 'montbold'
    wl = text_w(label, fname, size)
    wn = max(text_w(str(n), fname, size), text_w(str(prev), fname, size) if prev is not None else 0)
    hh = size * 1.6
    icon = size * 1.05
    w = size * 0.55 + icon + size * 0.35 + wl + wn + size * 0.65
    x1 = W * (1 - 0.035); y0 = H * 0.045
    x0 = x1 - w
    fill_poly(dst, rrect(x0, y0, x1, y0 + hh, hh * 0.28), hexc(KIT['bg']), 0.80 * al)
    line_mask_draw(dst, [np.vstack([rrect(x0, y0, x1, y0 + hh, hh * 0.28)] * 1)], (255, 255, 255), width=2, alpha=0.10 * al, additive=True)
    # icône « deux personnes »
    ix, iy = x0 + size * 0.55 + icon * 0.42, y0 + hh / 2
    mc = hexc(KIT['muted'])
    for (ox, sc) in ((icon * 0.26, 0.8), (0.0, 1.0)):
        cv2_disc(dst, ix + ox, iy - icon * 0.18 * sc, icon * 0.17 * sc, mc, al)
        fill_poly(dst, rrect(ix + ox - icon * 0.3 * sc, iy + icon * 0.06, ix + ox + icon * 0.3 * sc, iy + icon * 0.42 * sc, icon * 0.2 * sc), mc, al)
    tx = x0 + size * 0.55 + icon + size * 0.35
    put_text(dst, label, tx, iy, fname, size, '#ffffff', anchor='lm', alpha=al)
    nx = tx + wl
    hot = 0.0
    if prev is not None and prev != n and tc >= 0:
        u = ease(min(1.0, tc / 8.0), 'out3')
        hot = max(0.0, 1 - tc / 24.0)
        # l'ancien chiffre monte et s'efface, le nouveau arrive par le bas
        if u < 1: put_text(dst, str(prev), nx, iy - u * size * 0.9, fname, size, '#ffffff', anchor='lm', alpha=al * (1 - u))
        col = KIT['red'] if hot > 0.35 else '#ffffff'
        put_text(dst, str(n), nx, iy + (1 - u) * size * 0.9, fname, size, col, anchor='lm', alpha=al * u)
        if hot > 0: cv2_disc(dst, x1 - size * 0.32, y0 + size * 0.32, size * 0.16 * (1 + 0.4 * math.sin(tc * 0.8)), hexc(KIT['red']), al * hot)
    else:
        put_text(dst, str(prev if (prev is not None and tc < 0) else n), nx, iy, fname, size, '#ffffff', anchor='lm', alpha=al)


def notify(dst, f, p):
    """NOTIFICATION en haut à droite (sous le compteur) : avatar rond, nom dans la couleur du rôle + pastille de rôle,
    message. Glisse depuis la droite (7 images), tient, ressort (6 images).
    p: who (clé du perso, ou None), title (défaut : nom du perso), role (défaut : rôle du perso), text, t, dur, slot (0, 1…)"""
    t = p['t']; dur = p.get('dur', 90)
    who = p.get('who')
    role = p.get('role') or role_of(who)
    title = p.get('title') or (SUB.get(who, (str(who).capitalize(),))[0] if who else '')
    rcol = ROLES.get(role, ('', '#99aab5'))[1]
    k_in = ease(min(1.0, (t + 1) / 7.0), 'out3')
    k_out = ease(min(1.0, max(0.0, (dur - t) / 6.0)), 'out')
    k = min(k_in, k_out)
    if k <= 0.01: return
    s = p.get('scale', 1.0)
    av = int(84 * s); pad = 18 * s
    tsz = int(36 * s); msz = int(32 * s)
    maxw = W * 0.40
    text = p.get('text', '')
    lines = wrap(text, 'monts', msz, maxw - av - 3 * pad)[:2]
    wt = max([text_w(title, 'mont', tsz) + 14 * s + text_w(ROLES.get(role, ('',))[0].upper(), 'montbold', int(22 * s)) + 60 * s]
             + [text_w(l, 'monts', msz) for l in lines])
    w = min(maxw, av + 3 * pad + wt)
    h = max(av + 2 * pad, pad * 2 + tsz * 1.25 + len(lines) * msz * 1.3)
    x1 = W * (1 - 0.035) + (1 - k) * (w + 90)
    y0 = H * 0.045 + 40 * 1.6 + 18 + p.get('slot', 0) * (h + 14) + p.get('dy', 0)
    x0 = x1 - w
    box = rrect(x0, y0, x1, y0 + h, 16 * s)
    fill_poly(dst, rrect(x0 + 6, y0 + 8, x1 + 6, y0 + h + 8, 16 * s), (0, 0, 0), 0.35 * k)
    fill_poly(dst, box, hexc(KIT['card']), 0.96 * k)
    fill_poly(dst, rrect(x0, y0, x0 + 8 * s, y0 + h, 4 * s), hexc(rcol), k)          # liseré de la couleur du rôle
    ax, ay = x0 + pad + 6 * s, y0 + (h - av) / 2
    if who:
        cv2_disc(dst, ax + av / 2, ay + av / 2, av / 2 + 4 * s, hexc(rcol), k)
        over_pm(dst, avatar_pm(who, av, KIT['card2']), int(ax), int(ay), k)
    tx = ax + av + pad
    put_text(dst, title, tx, y0 + pad - 4 * s, 'mont', tsz, rcol, alpha=k)
    role_pill(dst, tx + text_w(title, 'mont', tsz) + 14 * s, y0 + pad + 2 * s, role, int(20 * s), k)
    yy = y0 + pad + tsz * 1.25
    for ln in lines:
        put_text(dst, ln, tx, yy, 'monts', msz, KIT['text'], alpha=k)
        yy += msz * 1.3


# ====================================================================== VUE SCANNER v2 (Metallix)
# Recette : analysis/ref_munkyboi.md §3 (visière en parabole, monochrome rouge, lignes de balayage, oscillogramme, réticule,
# cadres de visée qui clignotent puis « pop » de 50 à 100 %, jauge, radar, zone de texte) ; les émeraudes sont remplacées
# par les rôles du serveur ; fiches façon messagerie ; textes >= 4 % de la hauteur, jamais rognés.
SC = dict(white='#fff9f0', pink='#f3bdb8', trace='#ffe2dc', frame='#be0f00', on='#c4281b', off='#2f0300', text='#ffe2dc', dim='#ad918d')
_SCLUT = {}
_SCANL = None
GLYPHS = '#%&@?!/\\|<>=*+0123456789'


def _scan_lut(contrast=1.0):
    """luminance -> rouge monochrome (noir #200100, médiane ~#3b0400, clairs #bc1106 -> un peu plus haut pour la lisibilité)"""
    k = round(contrast, 2)
    l = _SCLUT.get(k)
    if l is None:
        x = np.arange(256, dtype=np.float32) / 255.0
        L = np.clip((x - 0.05) / 0.85, 0, 1) ** (1.15 / k)
        l = np.zeros((256, 1, 3), np.uint8)
        l[:, 0, 2] = np.clip(26 + 200 * L, 0, 255)
        l[:, 0, 1] = np.clip(1 + 34 * L ** 1.8, 0, 255)
        l[:, 0, 0] = np.clip(4 + 18 * L ** 2.2, 0, 255)
        _SCLUT[k] = l
    return l


_CLAHE = None


def _scan_gray(dst):
    """luminance avec contraste local renforcé (CLAHE) : les persos restent lisibles en rouge monochrome"""
    global _CLAHE
    if _CLAHE is None: _CLAHE = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(6, 6))
    # luminance mêlée à la VALEUR (max des canaux) : un perso saturé (rouge d'Erzo, bleu d'Evan) ressort en clair
    g = cv2.addWeighted(cv2.cvtColor(dst, cv2.COLOR_BGR2GRAY), 0.45, cv2.max(cv2.max(dst[..., 0], dst[..., 1]), dst[..., 2]), 0.55, 0)
    small = cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    e = cv2.resize(_CLAHE.apply(small), (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(g, 0.35, e, 0.65, 0)


def visor_pts(top=True):
    """bord intérieur de la visière : y(x) = 3,3 %h + 4,4 %h x (1 - (2x/l - 1)²) (mesuré), symétrique en bas"""
    pts = [(W * i / 40.0, H * (0.033 + 0.044 * (1 - (2 * i / 40.0 - 1) ** 2))) for i in range(41)]
    if top: return np.array([(0, -2), (W, -2)] + pts[::-1], np.float32)
    return np.array([(0, H + 2), (W, H + 2)] + [(x, H - y) for (x, y) in pts[::-1]], np.float32)


def glitch_text(dst, text, x, y, fname='vt', size=80, fill='#ffffff', f=0, amt=1.0, seed=0, anchor='c', spacing=4, alpha=1.0, ghost='#ff4030'):
    """texte qui GLITCHE : par salves de 4-6 images, caractères remplacés, tranches horizontales décalées, double rouge
    décalé, parfois une image vide. (x, y) = centre (anchor 'c') ou gauche ('l'), y = haut du texte"""
    r = rng(seed * 977 + f * 13 + 1)
    burst = amt > 0 and ((f + seed * 5) % 15) < 5
    if burst and r.random() < 0.12 * amt: return                 # image sautée
    t = list(text)
    if burst:
        for _ in range(int(1 + 2 * amt)):
            i = int(r.random() * len(t))
            if t[i] != ' ': t[i] = GLYPHS[int(r.random() * len(GLYPHS))]
    t = ''.join(t)
    pm = text_pm(t, fname, size, fill, 0, spacing=spacing)
    h, w = pm.shape[:2]
    x0 = x - w / 2 if anchor == 'c' else x
    if burst:
        gp = text_pm(t, fname, size, ghost, 0, spacing=spacing)
        over_pm(dst, gp, int(x0 + (8 + 12 * r.random()) * amt), int(y + 2), 0.65 * alpha)
        yy = 0
        while yy < h:
            sh = int(5 + r.random() * 16)
            dx = int((r.random() - 0.5) * 2 * 36 * amt) if r.random() < 0.6 else 0
            over_pm(dst, np.ascontiguousarray(pm[yy:yy + sh]), int(x0 + dx), int(y + yy), alpha)
            yy += sh
    else:
        over_pm(dst, pm, int(x0), int(y), alpha)


def _reticle(dst, x, y, f, a, R=None):
    R = R or H * 0.0625
    col = hexc(SC['pink'])
    segs = []
    for k in range(4):                         # cercle extérieur à 4 arcs
        a0 = 45 + 90 * k + 12; a1 = a0 + 66
        segs.append(np.array([(x + math.cos(math.radians(u)) * R, y - math.sin(math.radians(u)) * R) for u in np.linspace(a0, a1, 14)], np.float32))
    rot = f * 3.0
    for k in range(3):                         # cercle intérieur à 3 arcs qui tourne
        a0 = rot + 120 * k; a1 = a0 + 80
        segs.append(np.array([(x + math.cos(math.radians(u)) * R * 0.7, y - math.sin(math.radians(u)) * R * 0.7) for u in np.linspace(a0, a1, 12)], np.float32))
    for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        segs.append(np.array([(x + dx * R * 0.32, y + dy * R * 0.32), (x + dx * R * 1.32, y + dy * R * 1.32)], np.float32))
    line_mask_draw(dst, segs, col, width=3.0, alpha=0.95 * a, additive=False)
    cv2_disc(dst, x, y, 3.5, col, a)


def _striped_box(dst, x0, y0, x1, y1, a, fill=None, border=7):
    fill_poly(dst, np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], np.float32), hexc(fill or SC['frame']), 0.92 * a)
    segs = [np.array([(x0, yy), (x1, yy)], np.float32) for yy in np.arange(y0 + 4, y1, 8)]
    if segs: line_mask_draw(dst, segs, (0, 0, 0), width=2.0, alpha=0.22 * a, additive=False)
    line_mask_draw(dst, [np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], np.float32)], hexc(SC['white']), width=border, alpha=a, additive=False)


def _lock(dst, f, L, cam, a):
    """séquence de verrouillage : petit cadre qui clignote 2 images, rien 3 images, grand cadre qui « pop » 50 -> 100 %
    en 5 images en glissant vers le bord (13 % de la largeur), puis reste ; trait fin vers la cible"""
    t = L['t']
    if t < 0: return None
    if 'sx' in L: tx, ty = L['sx'], L['sy']
    else: tx, ty = cam.w2s(L['x'], L['y'])
    if t <= 1:
        w2, h2 = 99 / 2, 86 / 2
        line_mask_draw(dst, [np.array([(tx - w2, ty - h2), (tx + w2, ty - h2), (tx + w2, ty + h2), (tx - w2, ty + h2), (tx - w2, ty - h2)], np.float32)], hexc(SC['white']), width=5, alpha=a, additive=False)
        return None
    if t < 5: return None
    (x0, y0, x1, y1), (cx, cy) = lock_box(tx, ty, L, t - 5)      # « pop » 50 -> 100 % en glissant vers le bord (L['side'])
    k = (x1 - x0) / L.get('w', W * 0.108)
    bw = L.get('w', W * 0.108)
    line_mask_draw(dst, [np.array([(tx, ty), (cx, cy)], np.float32)], hexc(SC['white']), width=2.5, alpha=0.7 * a, additive=False)
    _striped_box(dst, x0, y0, x1, y1, a)
    who = L.get('who')
    if who and k > 0.7:
        d = int(min(x1 - x0, y1 - y0) * 0.74)
        over_pm(dst, avatar_pm(who, d, SC['frame'], 'red'), int(cx - d / 2), int(cy - d / 2), a)
    lab = L.get('label')
    if lab and k >= 0.999:
        sz = fit_size(lab, 'vt', 60, bw + 120, 3)
        put_text(dst, lab, cx, y1 + 10, 'vt', sz, SC['white'], anchor='c', alpha=a, spacing=3)
    return (x0, y0, x1, y1)


def card_size(c):
    """(largeur, hauteur) d'une fiche à sa taille finale"""
    s = c.get('scale', 1.0)
    who = c.get('who')
    name = c.get('name') or SUB.get(who, (str(who),))[0].upper()
    role = c.get('role') or role_of(who)
    threat = c.get('threat', '')
    nsz, psz, tsz = int(60 * s), int(44 * s), int(64 * s)
    w_txt = max(text_w(name, 'mont', nsz), text_w(ROLES.get(role, ('x',))[0].upper(), 'montbold', psz) + psz * 3, text_w(threat, 'vt', tsz) + 3 * len(threat))
    return 22 * s * 3 + int(108 * s) + w_txt + 10 * s, 22 * s * 2 + nsz * 1.05 + psz * 1.55 + 10 * s + tsz * 1.0


def card_place(w, h, near, tgt, side=1, slot=None):
    """place d'une fiche (w x h) à côté du cadre `near` sans recouvrir la cible `tgt` -> (indice de la place, (x0, y0)).
    Places, dans l'ordre : plus loin du côté où le cadre a glissé ; de l'autre côté de la cible ; sous le cadre ; au-dessus du
    cadre ; au-dessus de la cible ; sous la cible. slot = indice imposé (choisi une fois pour toutes : pas de saut)."""
    bx0, by0, bx1, by1 = near
    t = tgt or (bx0, by0, bx0, by0)
    cands = [(bx1 + 24, by0) if side > 0 else (bx0 - 24 - w, by0),
             (t[0] - 30 - w, by0) if side > 0 else (t[2] + 30, by0),
             (bx0 if side > 0 else bx1 - w, by1 + 70), (bx0 if side > 0 else bx1 - w, by0 - 24 - h),
             ((t[0] + t[2]) / 2 - w / 2, t[1] - 30 - h), ((t[0] + t[2]) / 2 - w / 2, t[3] + 30)]

    def clampq(q):
        return (min(max(q[0], W * SAFE[0]), W * SAFE[2] - w), min(max(q[1], H * 0.12), H * 0.88 - h))

    def overlap(q, b):
        if b is None: return 0.0
        return max(0.0, min(q[0] + w, b[2]) - max(q[0], b[0])) * max(0.0, min(q[1] + h, b[3]) - max(q[1], b[1]))
    if slot is not None: return slot, clampq(cands[slot % len(cands)])
    best = None
    for i, q in enumerate(cands):
        q2 = clampq(q)
        sc = overlap(q2, tgt) * 3 + overlap(q2, near) * 2 + abs(q2[0] - q[0]) + abs(q2[1] - q[1]) + i * 40
        if best is None or sc < best[0]: best = (sc, i, q2)
    return best[1], best[2]


def lock_box(tx, ty, L, u=99):
    """boîte écran du grand cadre de visée, u images après le début du « pop » (u >= 5 : taille et place finales)"""
    prof = [0.52, 0.74, 0.89, 0.98, 1.0]
    k = prof[u] if 0 <= u < len(prof) else 1.0
    e = ease(min(1.0, u / 5.0), 'out3')
    sl = L.get('slide') or (W * 0.13 * L.get('side', 1 if tx > W / 2 else -1), 0.0)
    bw, bh = L.get('w', W * 0.108), L.get('h', H * 0.165)
    cx, cy = tx + sl[0] * e, ty + sl[1] * e
    cx = min(max(cx, W * 0.05 + bw / 2), W * 0.95 - bw / 2); cy = min(max(cy, H * 0.12 + bh / 2), H * 0.86 - bh / 2)
    return (cx - bw * k / 2, cy - bh * k / 2, cx + bw * k / 2, cy + bh * k / 2), (cx, cy)


def target_box(tx, ty, L):
    rw, rh = L.get('avoid', (W * 0.07, H * 0.16))
    return (tx - rw, ty - rh, tx + rw, ty + rh)


def _card(dst, f, c, a, near=None):
    """FICHE façon messagerie : liseré de couleur du rôle, avatar rond, NOM, pastille de rôle, ligne de menace tapée.
    c: who, name, role, threat, t, x, y (coin haut gauche ; sinon à côté du cadre `near`), scale, glitch, edge (couleur du liseré),
       edge_w (épaisseur), fond (BGR du fond)"""
    t = c['t']
    if t < 0: return
    s = sfull = c.get('scale', 1.0)
    k = ease(min(1.0, (t + 1) / 4.0), 'out3')
    al = a * min(1.0, (t + 1) / 2.0)
    who = c.get('who')
    name = c.get('name') or SUB.get(who, (str(who),))[0].upper()
    role = c.get('role') or role_of(who)
    threat = c.get('threat', '')
    shown = threat[:max(0, int((t - 3) * c.get('cps', 2.0)))] if t > 3 else ''

    def dims(s):
        nsz, psz, tsz = int(60 * s), int(44 * s), int(64 * s)
        w_txt = max(text_w(name, 'mont', nsz), text_w(ROLES.get(role, ('x',))[0].upper(), 'montbold', psz) + psz * 3, text_w(threat, 'vt', tsz) + 3 * len(threat))
        return 22 * s * 3 + int(108 * s) + w_txt + 10 * s, 22 * s * 2 + nsz * 1.05 + psz * 1.55 + 10 * s + tsz * 1.0
    w, h = dims(s)                                 # placement calculé à la taille finale (pas de saut pendant le « pop »)
    maxw = W * (SAFE[2] - SAFE[0])
    if w > maxw:                                   # trop large : on réduit tout
        c = dict(c); c['scale'] = c.get('scale', 1.0) * maxw / w * 0.98
        return _card(dst, f, c, a, near)
    if 'x' in c: x0, y0 = c['x'], c['y']
    elif near is not None:
        x0, y0 = card_place(w, h, near, c.get('avoid'), c.get('side', 1), c.get('slot'))[1]
    else: x0, y0 = W * 0.5 - w / 2, H * 0.58
    x0 = min(max(x0, W * SAFE[0]), W * SAFE[2] - w); y0 = min(max(y0, H * 0.12), H * 0.88 - h)
    if k < 0.999:                                  # « pop » 50 -> 100 % autour du centre de la place finale
        cx_, cy_ = x0 + w / 2, y0 + h / 2
        s = sfull * (0.5 + 0.5 * k)
        w, h = dims(s)
        x0, y0 = cx_ - w / 2, cy_ - h / 2
    pad = 22 * s; av = int(108 * s)
    nsz = int(60 * s); psz = int(44 * s); tsz = int(64 * s)
    x1, y1 = x0 + w, y0 + h
    fill_poly(dst, rrect(x0, y0, x1, y1, 16 * s), tuple(c.get('fond', (6, 0, 20))), 0.90 * al)
    edge = c.get('edge')                           # liseré imposé (ex. '#ff1a10' : la fiche qui « claque » en rouge sur la cible)
    line_mask_draw(dst, [np.vstack([rrect(x0, y0, x1, y1, 16 * s), rrect(x0, y0, x1, y1, 16 * s)[:1]])], hexc(edge or SC['white']),
                   width=c.get('edge_w', 3), alpha=0.85 * al if edge is None else al, additive=False)
    rcol = ROLES.get(role, ('', '#99aab5'))[1]
    fill_poly(dst, rrect(x0 + 3, y0 + 10 * s, x0 + 3 + 9 * s, y1 - 10 * s, 4 * s), hexc(rcol), al)
    ax, ay = x0 + pad + 8 * s, y0 + pad
    cv2_disc(dst, ax + av / 2, ay + av / 2, av / 2 + 4 * s, hexc(SC['white']), al)
    over_pm(dst, avatar_pm(who, av, '#3a0400', 'red'), int(ax), int(ay), al)
    tx = ax + av + pad
    put_text(dst, name, tx, y0 + pad - 6 * s, 'mont', nsz, '#ffffff', alpha=al)
    role_pill(dst, tx, y0 + pad + nsz * 1.05, role, psz, al, fill='#2a0000', text_col='#ffffff')
    ty = y0 + pad + nsz * 1.05 + psz * 1.55 + 10 * s
    if shown:
        if c.get('glitch', 0) > 0: glitch_text(dst, shown, tx, ty, 'vt', tsz, SC['text'], f, c['glitch'], 7, anchor='l', spacing=3, alpha=al)
        else: put_text(dst, shown, tx, ty, 'vt', tsz, SC['text'], alpha=al, spacing=3)
        if len(shown) < len(threat) and (t // 3) % 2 == 0:
            cx_ = tx + text_w(shown, 'vt', tsz) + 3 * len(shown) + 6
            fill_poly(dst, np.array([(cx_, ty + 6), (cx_ + tsz * 0.4, ty + 6), (cx_ + tsz * 0.4, ty + tsz * 0.85), (cx_, ty + tsz * 0.85)], np.float32), hexc(SC['text']), al)


def _msg(dst, f, m, a):
    """zone de texte du bas : barre blanche + message en police pixel. m: text, t, mode ('plain'|'type'|'analyse'|'glitch'),
    then (texte après l'analyse), t_switch, glitch (0..1), size, y (fraction de H, haut du texte), bar (True),
    stable_at (image à partir de laquelle le texte « then » ne glitche plus : il reste net et lisible)"""
    t = m['t']
    if t < 0: return
    size = int(m.get('size', 86))
    y = H * m.get('y', 0.79)
    mode = m.get('mode', 'plain')
    text = m['text']
    if mode == 'analyse':
        ts = m.get('t_switch', 18)
        if t < ts:
            dots = '.' * (1 + (t // 4) % 3)
            text = text.rstrip('.…') + dots
            mode = 'plain'; prog = t / float(ts)
        else:
            text = m.get('then', 'AUCUNE DONNÉE'); mode = 'glitch'; prog = None
            if m.get('stable_at') is not None and t >= m['stable_at']: mode = 'plain'   # le texte se fige, lisible
    else:
        prog = m.get('prog')
    if mode == 'type': text = text[:max(0, int(t * m.get('cps', 2.0)))]
    if m.get('bar', True):
        bx0, bx1 = W * 0.295, W * 0.705
        line_mask_draw(dst, [np.array([(bx0, y - 34), (bx1, y - 34)], np.float32)], hexc(SC['white']), width=4, alpha=0.9 * a, additive=False)
        if prog is not None:
            fill_poly(dst, np.array([(bx0, y - 46), (bx0 + (bx1 - bx0) * min(1.0, prog), y - 46), (bx0 + (bx1 - bx0) * min(1.0, prog), y - 24), (bx0, y - 24)], np.float32), hexc(SC['white']), a)
    if not text: return
    sp = 6
    size = fit_size(text, 'vt', size, W * 0.86 - sp * len(text), 0, 40)
    if m.get('plate'):
        tw_ = text_w(text, 'vt', size) + sp * len(text)
        fill_poly(dst, rrect(W / 2 - tw_ / 2 - 40, y - 18, W / 2 + tw_ / 2 + 40, y + size * 0.9 + 18, 12), (4, 0, 26), 0.72 * a)
    if mode == 'glitch':
        glitch_text(dst, text, W / 2, y, 'vt', size, '#ffffff', f, m.get('glitch', 1.0), 3, spacing=sp, alpha=a)
    else:
        put_text(dst, text, W / 2, y, 'vt', size, '#ffffff', anchor='c', alpha=a, spacing=sp, shadow=('#300000', 4, 4, 0.9))


def _copy(dst, f, c, a):
    """« DONNÉE COPIÉE : VITESSE DU PROPRIÉTAIRE » : cadre de la donnée copiée à gauche (avatar + pastille de rôle, seule
    couleur de l'image), barre de copie blanche qui se remplit, puis le texte tapé. c: t, who, role, title, label, fill (images)"""
    t = c['t']
    if t < 0: return
    title = c.get('title', 'DONNÉE COPIÉE :'); label = c.get('label', '')
    who = c.get('who'); role = c.get('role') or role_of(who)
    nf = c.get('fill', 16)
    tsz = int(c.get('size', 78)); sp = 5
    bw, bh = 210, 182
    wt = max(text_w(title, 'vt', tsz) + sp * len(title), text_w(label, 'vt', tsz) + sp * len(label), 620)
    gap = 44
    total = bw + gap + wt
    if total > W * 0.9:
        k = W * 0.9 / total; tsz = int(tsz * k); wt *= k; total = bw + gap + wt
    x0 = W / 2 - total / 2
    y0 = H * c.get('y', 0.60)
    k = [0.52, 0.74, 0.89, 0.98, 1.0][t] if t < 5 else 1.0
    if c.get('plate', True):                       # plaque sombre derrière (lisible même sur l'image en couleurs)
        fill_poly(dst, rrect(x0 - 34, y0 - 30, x0 + total + 34, y0 + bh + 70, 14), (4, 0, 26), 0.72 * a * min(1.0, (t + 1) / 3.0))
    cx, cy = x0 + bw / 2, y0 + bh / 2
    _striped_box(dst, cx - bw * k / 2, cy - bh * k / 2, cx + bw * k / 2, cy + bh * k / 2, a)
    if who and k > 0.7:
        d = int(bh * 0.72)
        over_pm(dst, avatar_pm(who, d, SC['frame'], 'red'), int(cx - d / 2), int(cy - d / 2), a)
    if k >= 1.0: _pill_centered(dst, cx, y0 + bh + 16, role, 44, a)
    tx = x0 + bw + gap
    prog = min(1.0, max(0.0, (t - 2) / float(nf)))
    by = y0 + tsz * 2.35
    line_mask_draw(dst, [np.array([(tx, by), (tx + wt, by), (tx + wt, by + 26), (tx, by + 26), (tx, by)], np.float32)], hexc(SC['white']), width=4, alpha=a, additive=False)
    fill_poly(dst, np.array([(tx + 6, by + 6), (tx + 6 + (wt - 12) * prog, by + 6), (tx + 6 + (wt - 12) * prog, by + 20), (tx + 6, by + 20)], np.float32), hexc(SC['white']), a)
    done = t - 2 - nf
    if done == 0 or done == 1:
        glow(dst, tx + wt, by + 13, 160, color=(255, 255, 255), gain=0.8)
    blink = 1.0 if done < 0 or done > 10 or (done // 2) % 2 == 0 else 0.35
    put_text(dst, title, tx, y0, 'vt', tsz, '#ffffff', alpha=a * blink, spacing=sp, shadow=('#300000', 4, 4, 0.9))
    shown = label[:max(0, int((t - 4) * c.get('cps', 2.5)))] if t > 4 else ''
    if shown: put_text(dst, shown, tx, y0 + tsz * 1.1, 'vt', tsz, SC['text'], alpha=a, spacing=sp, shadow=('#300000', 4, 4, 0.9))


def _pill_centered(dst, cx, y, role, size, a):
    label = ROLES.get(role, (str(role),))[0].upper()
    w = size * 0.42 + size * 0.62 + size * 0.4 + text_w(label, 'montbold', size) + size * 0.6
    role_pill(dst, cx - w / 2, y, role, size, a, fill='#1a0000', text_col='#ffffff')


def _roles(dst, f, roles, label, a, size=None):
    """grappe de losanges rayés en haut à droite (à la place des émeraudes) : un par rôle/membre ; 'copie' = vif,
    'cible' = clignote, '' = sombre. Légende dessous (>= 4 % de la hauteur)."""
    n = len(roles)
    if n == 0: return
    rows = {1: [1], 2: [2], 3: [1, 2], 4: [1, 2, 1], 5: [2, 1, 2], 6: [1, 2, 2, 1], 7: [1, 2, 1, 2, 1], 8: [1, 2, 2, 2, 1], 9: [1, 2, 3, 2, 1]}.get(n, [3] * ((n + 2) // 3))
    cx0, cy0 = W * 0.895, H * 0.105
    d = 26; gx, gy = 58, 40
    i = 0
    for r_, cnt in enumerate(rows):
        for j in range(cnt):
            if i >= n: break
            st = roles[i][1] if isinstance(roles[i], (tuple, list)) else roles[i]
            x = cx0 + (j - (cnt - 1) / 2) * gx; y = cy0 + r_ * gy + d
            on = st == 'copie' or (st == 'cible' and (f // 3) % 2 == 0)
            pts = np.array([(x, y - d), (x + d * 0.8, y), (x, y + d), (x - d * 0.8, y)], np.float32)
            fill_poly(dst, pts, hexc(SC['on'] if on else SC['off']), a)
            m, x0, y0 = gfx.poly_mask(pts)
            if m is not None:                       # rayures horizontales (période 8 px)
                m[(np.arange(m.shape[0]) + y0) % 8 < 4] = 0
                gfx.blend_mask(dst, m, (0, 0, 0), x0, y0, 0.35 * a)
            line_mask_draw(dst, [np.vstack([pts, pts[:1]])], hexc(SC['white'] if on else '#7a1a10'), width=2.5, alpha=a * (1.0 if on else 0.7), additive=False)
            i += 1
    if label:
        y = cy0 + len(rows) * gy + 2 * d + 8
        sz = fit_size(label, 'vt', size or 74, W * (0.2 if not size else 0.34), 0, 44)   # >= 4 % de la hauteur (téléphone)
        put_text(dst, label, W * 0.95, y, 'vt', sz, SC['text'], anchor='r', alpha=a, spacing=3)


def scanner(dst, f, p, cam):
    """VUE SCANNER v2 de Metallix (post['hud'] avec v=2 ; voir moves.scan / Stage.scan).
    p: amt, tint (0..1 : image passée en rouge monochrome ; 0 = image normale + interface rouge), contrast,
       visor, wave, gauge, radar (booléens, défaut True), reticle (dict x,y monde ou sx,sy + ox,oy décalage écran),
       locks [dict(x,y | sx,sy, t, who, label, slide, w, h)], card (dict, voir _card ; 'near': index du cadre),
       msg (dict, voir _msg), copy (dict, voir _copy), roles [(nom, état)], roles_label"""
    global _SCANL
    a = p.get('amt', 1.0)
    if a <= 0.01: return
    tint = p.get('tint', 1.0)
    if tint > 0.01:
        g = _scan_gray(dst) if p.get('local', True) else cv2.cvtColor(dst, cv2.COLOR_BGR2GRAY)
        red = cv2.LUT(cv2.merge([g, g, g]), _scan_lut(p.get('contrast', 1.0)))
        if _SCANL is None:
            s_ = np.ones((H, 1), np.float32); s_[0::6] = 0.90; s_[1::6] = 0.94
            _SCANL = (np.repeat(s_, W, 1) * 255).astype(np.uint8)
        red = cv2.multiply(red, cv2.merge([_SCANL] * 3), scale=1 / 255.0)
        k = tint * a
        if k < 0.999: cv2.addWeighted(dst, 1 - k, red, k, 0, dst=dst)
        else: dst[:] = red
    wh = hexc(SC['white'])
    r = rng(f * 13 + 5)
    if p.get('visor', True):
        fill_poly(dst, visor_pts(True), (0, 0, 0), a); fill_poly(dst, visor_pts(False), (0, 0, 0), a)
    if p.get('wave', True):                        # oscillogramme : x 2,3-26,7 % l, y 9,6-23,3 % h, redessiné à chaque image
        x0, x1, y0, y1 = W * 0.023, W * 0.267, H * 0.096, H * 0.233
        ym = (y0 + y1) / 2
        bumps = [(r.random(), 0.04 + 0.08 * r.random(), 0.4 + 0.6 * r.random()) for _ in range(3)]
        pts = []
        for i in range(90):
            u = i / 89.0
            env = 0.12 + sum(h_ * math.exp(-((u - c_) / w_) ** 2) for (c_, w_, h_) in bumps)
            pts.append((x0 + 14 + (x1 - x0 - 28) * u, ym + (r.random() - 0.5) * (y1 - y0) * min(1.0, env)))
        line_mask_draw(dst, [np.array(pts, np.float32)], hexc(SC['trace']), width=3, alpha=0.95 * a, additive=False)
        line_mask_draw(dst, [np.array([(x0, y0), (x0, y1)], np.float32), np.array([(x1, y0), (x1, y1)], np.float32)], wh, width=4, alpha=a, additive=False)
    if p.get('gauge', True):                       # jauge verticale : x 94,6-99 % l, y 73,7-93,5 % h
        gx0, gy0, gy1 = W * 0.952, H * 0.737, H * 0.905
        segs = [np.array([(gx0, gy0 + (gy1 - gy0) * i / 20), (gx0 + (26 if i % 5 == 0 else 13), gy0 + (gy1 - gy0) * i / 20)], np.float32) for i in range(21)]
        line_mask_draw(dst, segs, wh, width=2.5, alpha=0.85 * a, additive=False)
        cy_ = gy0 + (gy1 - gy0) * (0.5 + 0.35 * math.sin(f * 0.07))
        fill_poly(dst, np.array([(gx0 - 22, cy_ - 9), (gx0 - 4, cy_), (gx0 - 22, cy_ + 9)], np.float32), wh, 0.95 * a)
        put_text(dst, '+', gx0 + 8, gy0 - 44, 'vt', 40, SC['white'], anchor='c', alpha=0.85 * a)
    if p.get('radar', True):                       # radar discret en bas à gauche
        cv2_circle(dst, W * 0.075, H * 0.84, H * 0.055, wh, 2, 0.28 * a)
        line_mask_draw(dst, [np.array([(W * 0.075 - H * 0.055, H * 0.84), (W * 0.075 + H * 0.055, H * 0.84)], np.float32),
                             np.array([(W * 0.075, H * 0.84 - H * 0.055), (W * 0.075, H * 0.84 + H * 0.055)], np.float32)], wh, width=1.5, alpha=0.25 * a)
    if p.get('roles'): _roles(dst, f, p['roles'], p.get('roles_label'), a, p.get('roles_size'))
    boxes = []; tboxes = []
    for L in p.get('locks', ()):
        boxes.append(_lock(dst, f, L, cam, a))
        tx, ty = (L['sx'], L['sy']) if 'sx' in L else cam.w2s(L['x'], L['y'])
        tboxes.append(target_box(tx, ty, L))
    rt = p.get('reticle')
    if rt:
        if 'sx' in rt: x, y = rt['sx'], rt['sy']
        else: x, y = cam.w2s(rt['x'], rt['y'])
        _reticle(dst, x + rt.get('ox', 0.0), y + rt.get('oy', 0.0), f, a)
    cd = p.get('card')
    if cd:
        near = None
        ni = cd.get('near')
        if ni is not None and ni < len(boxes):
            near = boxes[ni]
            cd = dict(cd)
            if 'avoid' not in cd: cd['avoid'] = tboxes[ni]
            cd.setdefault('side', p['locks'][ni].get('side', 1))
        _card(dst, f, cd, a, near)
    if p.get('msg'): _msg(dst, f, p['msg'], a)
    if p.get('copy'): _copy(dst, f, p['copy'], a)


UI = {'dialog': dialog, 'subtitle': subtitle, 'title_vs': title_vs, 'big_text': big_text, 'panel': panel, 'members': members, 'notify': notify}


def draw(dst, f, u):
    UI[u[0]](dst, f, u[1])


try:                                   # éléments d'interface du film 2 (carte système…)
    from . import ui2  # noqa: E402,F401
except ImportError:
    pass
