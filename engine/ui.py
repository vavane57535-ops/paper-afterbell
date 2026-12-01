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
FONT_FILES = {'montbold': 'Montserrat-Bold.ttf', 'anton': 'Anton-Regular.ttf', 'bangers': 'Bangers-Regular.ttf', 'mont': 'Montserrat-ExtraBold.ttf', 'montb': 'Montserrat-Black.ttf',
              'mono': 'ShareTechMono-Regular.ttf', 'vt': 'VT323-Regular.ttf', 'monts': 'Montserrat-SemiBold.ttf'}
_F = {}
_T = {}


def font(name, size):
    k = (name, int(size))
    f = _F.get(k)
    if f is None:
        fn = FONTS + FONT_FILES.get(name, FONT_FALLBACK)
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


# Sous-titres : couleurs relevées dans ses vidéos (pack/docs/02). Sasaki et Metallix ne parlent pas dans ses vidéos :
# couleurs PROPOSÉES (bien distinctes), à faire valider.
SUB = {
    'evan': ('Evan', '#003ce4', '#000000'),
    'erzo': ('Erzo', '#f01800', '#000000'),
    'ashura': ('Ashura', '#f01818', '#000000'),
    'hanane': ('Hanane', '#00a800', '#000000'),
    'luna': ('Luna', '#e2b6f0', '#783054'),
    'darky': ('Darky', '#e41818', '#fcd800'),
    'ink': ('Ink', '#788490', '#d8d8d8'),
    'sasaki': ('Sasaki', '#ffa400', '#000000'),        # proposition
    'metallix': ('Metallix', '#d4d8e0', '#8a0012'),    # proposition
    'unknown': ('??????', '#d4d8e0', '#8a0012'),
}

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


def subtitle(dst, f, p):
    """Sous-titre dans le style de l'utilisateur : « Nom: texte », Montserrat ExtraBold, GROS, couleur du perso,
    contour (noir sauf exceptions), centré, 1 à 2 lignes, toujours dans la zone de sécurité (jamais rogné).
    p: who, text, t (images depuis l'apparition), dur, pos ('bas'|'haut'), size, name (remplace le nom)"""
    who = p['who']
    name, fill, stroke_col = SUB.get(who, (who.capitalize(), '#ffffff', '#000000'))
    name = p.get('name', name)
    txt = f'{name}: {p["text"]}' if name else p['text']
    t = p['t']; dur = p.get('dur')
    k_in = min(1.0, (t + 1) / 4.0)
    al = k_in
    if dur is not None: al *= min(1.0, max(0.0, (dur - t) / 4.0))
    if al <= 0.01: return
    sc = 1.0 + 0.10 * (1 - ease(k_in, 'out3'))
    size = int(p.get('size', 68))
    fname = p.get('font', 'mont')
    maxw = W * 0.86
    while True:
        lines = wrap(txt, fname, size, maxw)
        if len(lines) <= 2 or size <= 40: break
        size -= 4
    stroke = max(3, int(round(size * 0.10)))
    lh = int(size * 1.18)
    lb = CTX.get('letterbox', 0.0)
    if p.get('pos', 'bas') == 'haut':
        y0 = max(H * 0.06, H * 0.105 * lb + 20)
    else:
        bottom = H - max(H * 0.065, H * 0.105 * lb + 22)
        y0 = bottom - lh * len(lines)
    for i, ln in enumerate(lines):
        cy = y0 + i * lh + lh / 2
        put_text(dst, ln, W / 2 + 5, cy + 6, fname, size, '#000000', stroke, '#000000', anchor='cm', alpha=0.45 * al, scale=sc)   # ombre douce
        put_text(dst, ln, W / 2, cy, fname, size, fill, stroke, stroke_col, anchor='cm', alpha=al, scale=sc)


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


UI = {'dialog': dialog, 'subtitle': subtitle, 'title_vs': title_vs, 'big_text': big_text, 'panel': panel}


def draw(dst, f, u):
    UI[u[0]](dst, f, u[1])
