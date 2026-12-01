# HD overlay pictures (drawn for a 1920x1080 frame): Discord-like notifications and messages, the hacker's red HUD,
# title cards. Each function returns a PIL RGBA image; save() writes it and returns the path.
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/home/claude/work/film30/fonts'
OUT = '/home/claude/work/film30/hd'
os.makedirs(OUT, exist_ok=True)
_fc = {}
def font(name, size, var=None):
    k = (name, size, var)
    if k not in _fc:
        f = ImageFont.truetype(f'{FD}/{name}', size)
        if var:
            try: f.set_variation_by_name(var)
            except Exception: pass
        _fc[k] = f
    return _fc[k]
def noto(size, w='Regular'): return font('NotoSans.ttf', size, w)
def mono(size): return font('ShareTechMono-Regular.ttf', size)
def pix(size): return font('VT323-Regular.ttf', size)

ROLE_COL = {'proprio': (241, 196, 15), 'fondateur': (230, 126, 34), 'staff': (155, 89, 182), 'membre': (219, 222, 225),
            'bot': (88, 101, 242), 'hacker': (237, 66, 69)}

def save(img, name):
    p = f'{OUT}/{name}.png'
    img.save(p)
    return p

def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

def circle_avatar(sprite_img, size=72, bg=(60, 63, 70)):
    """a round avatar from an RGBA crop (nearest-neighbour upscale, like a pixel-art profile picture)"""
    a = Image.new('RGBA', (size, size), bg + (255,))
    if sprite_img is not None:
        s = sprite_img.copy()
        k = max(1, int(size * 0.92 / max(s.size)))
        s = s.resize((s.width * k, s.height * k), Image.NEAREST)
        a.alpha_composite(s, ((size - s.width) // 2, size - s.height + int(size * 0.08)))
    m = Image.new('L', (size * 4, size * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    m = m.resize((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    out.paste(a, (0, 0), m)
    return out

def shadowed(img, rad=10, off=(0, 6), alpha=150):
    W, H = img.size
    pad = rad * 3
    can = Image.new('RGBA', (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: alpha if v > 0 else 0)
    sh.paste((0, 0, 0, 255), (pad + off[0], pad + off[1]), a)
    sh = sh.filter(ImageFilter.GaussianBlur(rad))
    can.alpha_composite(sh)
    can.alpha_composite(img, (pad, pad))
    return can

def text_w(d, s, f): return d.textlength(s, font=f)

# ---------- Discord-like ----------
ICONS = {'join': ((35, 165, 90), '→'), 'kick': ((237, 66, 69), '←'), 'ban': ((237, 66, 69), '⛔'), 'info': ((88, 101, 242), 'i'),
         'error': ((237, 66, 69), '!'), 'crown': ((241, 196, 15), '♛'), 'role': ((155, 89, 182), '@'), 'restore': ((35, 165, 90), '↺')}

def system_line(text_parts, kind='kick', width=None, time='Aujourd’hui à 21:47'):
    """one Discord system message line: icon + rich text [(text, colour, bold)]"""
    f, fb, fs = noto(34), noto(34, 'Bold'), noto(24)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = sum(text_w(tmp, t, fb if b else f) for t, c, b in text_parts)
    W = width or int(tw + 80 + 60 + text_w(tmp, time, fs) + 40)
    H = 74
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    rrect(d, (0, 0, W - 1, H - 1), 14, fill=(43, 45, 49, 245), outline=(30, 31, 34, 255), width=2)
    col, ch = ICONS[kind]
    d.ellipse((22, 18, 60, 56), fill=col)
    W8 = (255, 255, 255)
    if kind in ('join', 'kick', 'restore'):
        sx = 1 if kind != 'kick' else -1
        d.line((41 - 9 * sx, 37, 41 + 9 * sx, 37), fill=W8, width=5)
        d.polygon([(41 + 11 * sx, 37), (41 + 2 * sx, 28), (41 + 2 * sx, 46)], fill=W8)
    elif kind == 'ban':
        d.rectangle((30, 26, 46, 34), fill=W8); d.line((38, 30, 50, 46), fill=W8, width=5)
    elif kind == 'crown':
        d.polygon([(28, 46), (28, 28), (35, 36), (41, 24), (47, 36), (54, 28), (54, 46)], fill=W8)
    else:
        d.text((41, 37), '!' if kind == 'error' else ('i' if kind == 'info' else '@'), font=font('NotoSans.ttf', 26, 'Bold'), fill=W8, anchor='mm')
    x = 80
    for t, c, b in text_parts:
        ff = fb if b else f
        d.text((x, 37), t, font=ff, fill=c, anchor='lm'); x += text_w(d, t, ff)
    d.text((x + 24, 40), time, font=fs, fill=(148, 155, 164), anchor='lm')
    return img

def chat_msg(user, text, role='membre', avatar=None, time='Aujourd’hui à 21:48', width=1100, lines=None):
    f, fu, fs = noto(34), noto(34, 'Bold'), noto(24)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    # wrap
    words, ls, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if text_w(tmp, t, f) > width - 150 and cur: ls.append(cur); cur = w
        else: cur = t
    if cur: ls.append(cur)
    H = 70 + 44 * len(ls) + 10
    img = Image.new('RGBA', (width, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    rrect(d, (0, 0, width - 1, H - 1), 14, fill=(49, 51, 56, 245), outline=(30, 31, 34, 255), width=2)
    av = circle_avatar(avatar, 72)
    img.alpha_composite(av, (20, 16))
    d.text((112, 20), user, font=fu, fill=ROLE_COL.get(role, ROLE_COL['membre']))
    d.text((112 + text_w(d, user, fu) + 18, 30), time, font=fs, fill=(148, 155, 164))
    for i, l in enumerate(ls): d.text((112, 64 + 44 * i), l, font=f, fill=(219, 222, 225))
    return img

def command_box(cmd, reply=None, ok=False, width=1100):
    """the message input with a slash command, and the bot's ephemeral answer above it"""
    f, fb, fm = noto(34), noto(34, 'Bold'), noto(26)
    H = 96 + (110 if reply else 0)
    img = Image.new('RGBA', (width, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    y = 0
    if reply:
        rrect(d, (0, 0, width - 1, 98), 14, fill=(43, 45, 49, 245), outline=(30, 31, 34, 255), width=2)
        d.ellipse((20, 18, 80, 78), fill=(88, 101, 242))
        d.text((50, 48), 'B', font=fb, fill=(255, 255, 255), anchor='mm')
        d.text((100, 14), 'ServeurBot', font=fb, fill=(88, 101, 242))
        d.text((100 + text_w(d, 'ServeurBot', fb) + 14, 22), 'BOT', font=fm, fill=(255, 255, 255))
        d.text((100, 56), reply, font=f, fill=(35, 165, 90) if ok else (237, 66, 69))
        y = 110
    rrect(d, (0, y, width - 1, y + 84), 16, fill=(56, 58, 64, 250), outline=(30, 31, 34, 255), width=2)
    d.text((34, y + 42), '+', font=noto(48, 'Bold'), fill=(181, 186, 193), anchor='lm')
    parts = cmd.split(' ', 1)
    d.text((90, y + 42), parts[0], font=fb, fill=(88, 101, 242) if parts[0].startswith('/') else (219, 222, 225), anchor='lm')
    if len(parts) > 1:
        d.text((90 + text_w(d, parts[0] + ' ', fb), y + 42), parts[1], font=f, fill=(219, 222, 225), anchor='lm')
    return img

def member_counter(n, width=520):
    img = Image.new('RGBA', (width, 92), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    rrect(d, (0, 0, width - 1, 91), 18, fill=(30, 31, 34, 235), outline=(70, 72, 80, 255), width=2)
    d.ellipse((28, 34, 52, 58), fill=(35, 165, 90) if n > 50 else (237, 66, 69))
    s = f'{n:,}'.replace(',', ' ') + ' membres'
    d.text((74, 46), s, font=noto(44, 'Bold'), fill=(242, 243, 245), anchor='lm')
    return img

# ---------- hacker HUD (red) ----------
RED, RED2, RED_DK = (255, 46, 64), (255, 120, 120), (60, 0, 8)
def scanlines(img, alpha=40, step=4):
    d = ImageDraw.Draw(img)
    for y in range(0, img.height, step): d.line((0, y, img.width, y), fill=(0, 0, 0, alpha))
    return img

def hud_panel(lines, width=760, title=None, big=None, glow=True, bar=None):
    """lines: [(text, colour or None)]; big: a large word (e.g. ERREUR); bar: 0..1 progress"""
    fh, fl, fb = mono(40), mono(34), mono(72)
    H = 30 + (60 if title else 0) + (90 if big else 0) + 46 * len(lines) + (50 if bar is not None else 0) + 24
    img = Image.new('RGBA', (width, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle((0, 0, width - 1, H - 1), fill=(20, 0, 4, 200))
    # corner brackets
    L = 34
    for (x, y, sx, sy) in ((0, 0, 1, 1), (width - 1, 0, -1, 1), (0, H - 1, 1, -1), (width - 1, H - 1, -1, -1)):
        d.line((x, y, x + sx * L, y), fill=RED, width=5); d.line((x, y, x, y + sy * L), fill=RED, width=5)
    y = 22
    if title:
        d.rectangle((18, y, width - 18, y + 46), fill=RED)
        d.text((32, y + 23), title, font=fh, fill=(20, 0, 4), anchor='lm'); y += 60
    if big:
        d.text((width // 2, y + 44), big, font=fb, fill=RED, anchor='mm'); y += 90
    for t, c in lines:
        d.text((30, y + 22), t, font=fl, fill=c or RED2, anchor='lm'); y += 46
    if bar is not None:
        d.rectangle((30, y + 10, width - 30, y + 34), outline=RED, width=3)
        d.rectangle((34, y + 14, 34 + int((width - 68) * bar), y + 30), fill=RED)
    scanlines(img, 50)
    if glow:
        g = img.filter(ImageFilter.GaussianBlur(8))
        out = Image.new('RGBA', (width + 40, H + 40), (0, 0, 0, 0))
        out.alpha_composite(g, (20, 20)); out.alpha_composite(img, (20, 20))
        return out
    return img

def hud_reticle(size=360, label=None):
    img = Image.new('RGBA', (size, size + (70 if label else 0)), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    c = size // 2
    d.ellipse((10, 10, size - 10, size - 10), outline=RED, width=5)
    d.ellipse((c - 70, c - 70, c + 70, c + 70), outline=RED2, width=3)
    for a in range(0, 360, 30):
        r0, r1 = size // 2 - 30, size // 2 - 12
        x0, y0 = c + r0 * math.cos(math.radians(a)), c + r0 * math.sin(math.radians(a))
        x1, y1 = c + r1 * math.cos(math.radians(a)), c + r1 * math.sin(math.radians(a))
        d.line((x0, y0, x1, y1), fill=RED, width=4)
    for (x0, y0, x1, y1) in ((c, 0, c, c - 90), (c, c + 90, c, size), (0, c, c - 90, c), (c + 90, c, size, c)):
        d.line((x0, y0, x1, y1), fill=RED, width=3)
    if label: d.text((c, size + 34), label, font=mono(40), fill=RED, anchor='mm')
    g = img.filter(ImageFilter.GaussianBlur(6)); out = img.copy(); out = Image.alpha_composite(g, out)
    return out

def red_frame(W=1920, H=1080, text='INTRUSION', t=0):
    """full-screen red HUD frame: borders, corner text, scanlines"""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for i in range(6): d.rectangle((14 + i, 14 + i, W - 15 - i, H - 15 - i), outline=(255, 46, 64, 200 - i * 30))
    d.text((40, 40), '▲ ' + text, font=mono(44), fill=RED)
    d.text((W - 40, 40), 'METALLIX.EXE', font=mono(44), fill=RED, anchor='ra')
    d.text((40, H - 40), 'ROOT ACCESS: GRANTED', font=mono(34), fill=RED2, anchor='ls')
    d.text((W - 40, H - 40), f'0x{0x3fa1 + t:04X}', font=mono(34), fill=RED2, anchor='rs')
    return scanlines(img, 22, 3)

def title_card(title, sub=None, W=1920, H=1080, col=(255, 46, 64)):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    ft = font('Bangers-Regular.ttf', 230)
    # thick outline + drop shadow, slightly italic look
    txt = Image.new('RGBA', (W, 360), (0, 0, 0, 0)); dt = ImageDraw.Draw(txt)
    dt.text((W // 2 + 10, 190), title, font=ft, fill=(0, 0, 0, 200), anchor='mm', stroke_width=22, stroke_fill=(0, 0, 0, 200))
    dt.text((W // 2, 180), title, font=ft, fill=(255, 255, 255), anchor='mm', stroke_width=18, stroke_fill=(20, 10, 30))
    dt.text((W // 2, 180), title, font=ft, fill=col, anchor='mm')
    hi = Image.new('RGBA', txt.size, (0, 0, 0, 0)); dh = ImageDraw.Draw(hi)
    dh.text((W // 2, 180), title, font=ft, fill=(255, 210, 120), anchor='mm')
    mask = Image.new('L', txt.size, 0); ImageDraw.Draw(mask).rectangle((0, 0, W, 150), fill=255)
    txt.paste(hi, (0, 0), Image.composite(hi.split()[3], Image.new('L', txt.size, 0), mask))
    txt = txt.transform(txt.size, Image.AFFINE, (1, 0.18, -30, 0, 1, 0), Image.BICUBIC)
    img.alpha_composite(txt, (0, H // 2 - 230))
    if sub:
        fs = font('Montserrat-ExtraBold.ttf', 64)
        d.text((W // 2, H // 2 + 170), sub, font=fs, fill=(255, 255, 255), anchor='mm', stroke_width=8, stroke_fill=(20, 10, 30))
    return img

def caption(text, W=1920, size=72, col=(255, 255, 255), outline=(10, 10, 20), font_name='Montserrat-ExtraBold.ttf'):
    f = font(font_name, size)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    w = int(text_w(tmp, text, f)) + 60
    img = Image.new('RGBA', (w, size + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.text((w // 2, (size + 60) // 2), text, font=f, fill=col, anchor='mm', stroke_width=max(4, size // 10), stroke_fill=outline)
    return img

if __name__ == '__main__':
    # quick preview sheet
    can = Image.new('RGBA', (1920, 1080), (90, 110, 130, 255))
    can.alpha_composite(shadowed(system_line([('Kévin', (255, 255, 255), True), (' a été expulsé du serveur.', (219, 222, 225), False)], 'kick')), (40, 30))
    can.alpha_composite(shadowed(system_line([('Ink', (230, 126, 34), True), (' a été banni du serveur.', (219, 222, 225), False)], 'ban')), (40, 140))
    can.alpha_composite(shadowed(chat_msg('Raven', "c'est pas moi je vous jure", 'membre', None)), (40, 250))
    can.alpha_composite(shadowed(command_box('/ban Metallix', 'Erreur : permission refusée.')), (40, 470))
    can.alpha_composite(shadowed(member_counter(1024)), (40, 760))
    can.alpha_composite(hud_panel([('RÔLE : PROPRIÉTAIRE', None), ('MENACE : ÉLEVÉE', (255, 255, 255))], title='SCAN : EVAN', bar=0.8), (1140, 30))
    can.alpha_composite(hud_panel([('CHAOS SPEAR', (255, 255, 255))], title='DONNÉE COPIÉE', width=640), (1180, 470))
    can.alpha_composite(hud_reticle(300, 'CIBLE'), (1480, 700))
    can.convert('RGB').resize((960, 540), Image.LANCZOS).save(OUT + '/_preview.png')
    title_card('LE GRAND RAID', 'un film du serveur').save(OUT + '/_title_test.png')
    print('ok')
