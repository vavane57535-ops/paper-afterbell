# Two new pixel-art locations for the duel (art px, ground at y=216):
#   "Plaine"  — green plain under a bright afternoon sky (the high-speed chase)
#   "Ruines"  — moonlit temple ruins with torches (the final duel)
import math, random
from PIL import Image, ImageDraw
GROUND = 216
def lerp(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))
def grad(stops, y):
    for k in range(len(stops) - 1):
        if stops[k][0] <= y <= stops[k + 1][0]:
            return lerp(stops[k][1], stops[k + 1][1], (y - stops[k][0]) / max(1, stops[k + 1][0] - stops[k][0]))
    return stops[-1][1]
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def dith(x, y, t):
    """ordered dithering: True with probability t"""
    return t * 16 > BAYER[y % 4][x % 4] + 0.5
def wave(x, W, seeds):
    return sum(a * math.sin(2 * math.pi * f * x / W + ph) for f, a, ph in seeds)

# =================== PLAINE ===================
rnd = random.Random(7)
W, H, OY = 640, 390, 60
sky = Image.new('RGBA', (W, H)); px = sky.load()
stops = [(0, (38, 92, 196)), (OY + 40, (58, 124, 220)), (OY + 110, (98, 168, 236)), (OY + 165, (156, 208, 244)), (OY + 200, (206, 234, 250)), (H, (226, 244, 252))]
for y in range(H):
    c0 = grad(stops, y)
    c1 = grad(stops, y + 6)
    for x in range(W):
        px[x, y] = (c1 if dith(x, y, ((y % 6) / 6.0) * 0.5) else c0) + (255,)
d = ImageDraw.Draw(sky)
def cloud(cx, cy, s, light=(255, 255, 255), mid=(226, 238, 252), shade=(178, 204, 236)):
    # cumulus: stacked circles, flat shaded bottom, pixel edges
    blobs = [(-1.0, 0.1, 0.55), (-0.45, -0.25, 0.7), (0.15, -0.35, 0.8), (0.7, -0.1, 0.6), (1.15, 0.12, 0.45)]
    for (dx, dy, r) in blobs:
        R = r * s
        d.ellipse([cx + dx * s - R, cy + dy * s - R, cx + dx * s + R, cy + dy * s + R], fill=mid)
    for (dx, dy, r) in blobs:
        R = r * s * 0.78
        d.ellipse([cx + dx * s - R - 2, cy + dy * s - R - 3, cx + dx * s + R - 2, cy + dy * s + R - 3], fill=light)
    d.rectangle([cx - 1.5 * s, cy + 0.25 * s, cx + 1.6 * s, cy + 0.9 * s], fill=(0, 0, 0, 0))
    d.rectangle([cx - 1.45 * s, cy + 0.12 * s, cx + 1.55 * s, cy + 0.3 * s], fill=shade)
for (cx, cy, s) in [(70, OY + 64, 22), (260, OY + 40, 30), (470, OY + 76, 24), (600, OY + 30, 16), (170, OY + 126, 13), (380, OY + 118, 11), (540, OY + 140, 9)]:
    cloud(cx, cy, s)
sky.save('bg4p_sky.png')

# far mountains (blue, snow caps)
MW = 960
mt = Image.new('RGBA', (MW, 270), (0, 0, 0, 0)); mp = mt.load()
seeds = [(2, 0.5, 0.3), (5, 0.32, 1.7), (11, 0.16, 0.6), (23, 0.06, 2.2)]
for x in range(MW):
    top = int(170 - 46 * (0.55 + 0.5 * wave(x, MW, seeds)))
    for y in range(top, 270):
        dd = y - top
        h = 170 - top
        snow = dd < max(2, int(h * 0.22)) and h > 26
        c = (236, 244, 252) if snow else (122, 150, 196)
        if not snow and ((x + y) % 7 == 0 or (x // 3) % 9 == 0 and dd < 30): c = (110, 138, 186)
        if snow and dd > 1 and dith(x, y, 0.35): c = (200, 216, 238)
        mp[x, y] = c + (255,)
mt.save('bg4p_mounts.png')

# rolling hills with tree clumps
HW = 960
hl = Image.new('RGBA', (HW, 270), (0, 0, 0, 0)); hp = hl.load()
seeds = [(3, 0.5, 0.9), (7, 0.3, 0.2), (13, 0.12, 1.5)]
tops = []
for x in range(HW):
    top = int(204 - 26 * (0.55 + 0.5 * wave(x, HW, seeds))); tops.append(top)
    for y in range(top, 270):
        dd = y - top
        c = (148, 214, 92) if dd < 2 else (98, 176, 72) if dd < 8 else (80, 152, 64)
        if dd >= 8 and (x // 6 + y // 4) % 13 == 0: c = (72, 140, 60)
        hp[x, y] = c + (255,)
hd = ImageDraw.Draw(hl)
for i in range(16):
    x = int((i + rnd.random() * 0.8) * HW / 16)
    t = tops[x % HW]
    for k in range(rnd.randint(2, 4)):
        r = rnd.randint(5, 9); ox = x + k * rnd.randint(6, 9)
        hd.ellipse([ox - r, t - 2 * r + 2, ox + r, t + 3], fill=(46, 112, 58))
        hd.ellipse([ox - r + 2, t - 2 * r + 2, ox + r - 3, t - r], fill=(70, 146, 70))
hl.save('bg4p_hills.png')

# a row of trees and bushes, nearer
TW = 1200
tr = Image.new('RGBA', (TW, 270), (0, 0, 0, 0)); td = ImageDraw.Draw(tr)
x = 20
while x < TW - 40:
    kind = rnd.random()
    if kind < 0.45:  # round tree
        h = rnd.randint(34, 52); r = rnd.randint(13, 19)
        td.rectangle([x - 2, 212 - h + r, x + 2, 214], fill=(92, 60, 44))
        td.rectangle([x - 2, 212 - h + r, x - 1, 214], fill=(122, 82, 56))
        cy = 212 - h
        for (dx, dy, rr) in [(0, 0, r), (-r * 0.7, r * 0.4, r * 0.7), (r * 0.7, r * 0.45, r * 0.7)]:
            td.ellipse([x + dx - rr, cy + dy - rr, x + dx + rr, cy + dy + rr], fill=(38, 104, 54))
        for (dx, dy, rr) in [(-2, -3, r * 0.75), (-r * 0.75, r * 0.2, r * 0.45)]:
            td.ellipse([x + dx - rr, cy + dy - rr, x + dx + rr, cy + dy + rr], fill=(64, 140, 62))
        td.ellipse([x - 5, cy - r + 4, x + 1, cy - r + 9], fill=(108, 182, 82))
        x += rnd.randint(70, 140)
    else:  # bush
        r = rnd.randint(7, 11)
        td.ellipse([x - r * 1.6, 214 - 2 * r, x + r * 1.6, 216], fill=(44, 116, 56))
        td.ellipse([x - r * 1.2, 214 - 2 * r, x + r * 0.6, 214 - r * 0.6], fill=(78, 156, 66))
        x += rnd.randint(40, 90)
tr.save('bg4p_trees.png')

# ground: grass edge, dirt road where they run, grass below
GW, GH = 640, 430
gr = Image.new('RGBA', (GW, GH), (0, 0, 0, 0)); gp = gr.load()
for x in range(GW):
    for y in range(GROUND - 3, GH):
        dd = y - GROUND
        if dd < -1: c = (126, 196, 82) if (x * 7) % 5 < 2 else None
        elif dd < 1: c = (150, 214, 96)
        elif dd < 3: c = (112, 182, 74)
        elif dd < 22:  # dirt road
            k = dd - 3
            c = (214, 176, 118) if k < 1 else (196, 154, 100)
            if k >= 1 and ((x // 3 + dd) % 11 == 0 or dith(x, y, 0.08)): c = (176, 136, 88)
            if 8 < k < 11 and (x // 5) % 7 < 4: c = (184, 142, 92)
        elif dd < 24: c = (122, 174, 74)
        else:
            band = int((dd - 24) / 9 + 0.6 * math.sin(x / 37.0 + dd / 23.0))
            c = [(92, 160, 66), (84, 148, 62), (76, 138, 58)][band % 3]
        if c: gp[x, y] = c + (255,)
gd = ImageDraw.Draw(gr)
for i in range(60):  # grass tufts on the edge and below
    x = rnd.randint(0, GW - 4)
    y = GROUND - 1 if i < 25 else rnd.randint(GROUND + 26, GH - 4)
    col = (168, 226, 108) if i < 25 else (110, 180, 78)
    gd.line([(x, y), (x - 1, y - 3)], fill=col); gd.line([(x + 2, y), (x + 3, y - 4)], fill=col)
for i in range(30):  # pebbles on the road
    x = rnd.randint(0, GW - 4); y = rnd.randint(GROUND + 5, GROUND + 20)
    gd.rectangle([x, y, x + 1, y], fill=(232, 204, 152)); gd.point((x, y + 1), fill=(150, 116, 76))
for i in range(18):  # flowers in the grass below
    x = rnd.randint(0, GW - 4); y = rnd.randint(GROUND + 28, GH - 6)
    col = rnd.choice([(255, 240, 120), (255, 255, 255), (255, 150, 190)])
    gd.point((x, y), fill=col); gd.point((x + 1, y + 1), fill=col)
gr.save('bg4p_ground.png')

# foreground: tall grass and flowers rushing past (front, fast)
FW = 900
fg = Image.new('RGBA', (FW, 270), (0, 0, 0, 0)); fd = ImageDraw.Draw(fg)
for i in range(110):
    x = rnd.randint(0, FW); h = rnd.randint(8, 30)
    col = rnd.choice([(36, 92, 44), (44, 108, 50), (30, 80, 40)])
    fd.line([(x, 270), (x + rnd.randint(-4, 4), 270 - h)], fill=col, width=2)
for (x, w) in [(120, 60), (520, 80), (780, 50)]:
    fd.ellipse([x, 252, x + w, 290], fill=(28, 72, 38))
fg.save('bg4p_front.png')

# =================== RUINES (moonlit, torches) ===================
rnd = random.Random(23)
sky = Image.new('RGBA', (W, H)); px = sky.load()
stops = [(0, (10, 10, 34)), (OY + 50, (20, 22, 62)), (OY + 120, (40, 40, 98)), (OY + 170, (78, 62, 128)), (OY + 196, (128, 84, 140)), (OY + 214, (176, 110, 132)), (H, (190, 120, 130))]
for y in range(H):
    c0 = grad(stops, y); c1 = grad(stops, y + 7)
    for x in range(W):
        px[x, y] = (c1 if dith(x, y, ((y % 7) / 7.0) * 0.5) else c0) + (255,)
d = ImageDraw.Draw(sky)
for i in range(160):  # stars
    x = rnd.randint(0, W - 1); y = rnd.randint(0, OY + 150)
    b = rnd.random()
    col = (255, 255, 236) if b > 0.85 else (190, 196, 236) if b > 0.4 else (130, 136, 190)
    px[x, y] = col + (255,)
    if b > 0.93 and 0 < x < W - 1 and 0 < y < H - 1:
        for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)]: px[x + dx, y + dy] = (150, 156, 210, 255)
mx, my = 470, OY + 70
for r, col in [(44, (40, 46, 102)), (36, (58, 64, 124)), (29, (86, 92, 150))]:
    d.ellipse([mx - r, my - r, mx + r, my + r], fill=col)  # halo bands
d.ellipse([mx - 22, my - 22, mx + 22, my + 22], fill=(246, 244, 222))
for (cx, cy, r, col) in [(mx - 8, my - 6, 5, (222, 220, 196)), (mx + 9, my + 4, 4, (226, 224, 202)), (mx - 2, my + 11, 3, (222, 220, 196)), (mx + 12, my - 11, 2, (230, 228, 206))]:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
for (cx, cy, w) in [(80, OY + 100, 170), (330, OY + 88, 120), (560, OY + 120, 130), (420, OY + 146, 160)]:
    for k in range(3):
        d.rectangle([cx + k * 8, cy + k * 2, cx + w - k * 12, cy + k * 2 + 1], fill=(64, 58, 116) if k else (92, 84, 146))
sky.save('bg4r_sky.png')

# far jungle mountains
mt = Image.new('RGBA', (MW, 270), (0, 0, 0, 0)); mp = mt.load()
seeds = [(2, 0.45, 2.2), (6, 0.3, 0.4), (14, 0.15, 1.1), (31, 0.06, 0.2)]
for x in range(MW):
    top = int(184 - 50 * (0.55 + 0.5 * wave(x, MW, seeds)))
    for y in range(top, 270):
        dd = y - top
        c = (62, 66, 120) if dd < 2 else (36, 40, 84)
        if dd >= 2 and dith(x, y, 0.12): c = (42, 48, 94)
        mp[x, y] = c + (255,)
mt.save('bg4r_far.png')

# the big temple (stepped pyramid) and broken walls
TW = 1100
tp = Image.new('RGBA', (TW, 270), (0, 0, 0, 0)); tdr = ImageDraw.Draw(tp)
STONE_D, STONE, STONE_L, MOON = (40, 48, 74), (58, 68, 98), (84, 98, 132), (150, 170, 206)
def pyramid(cx, base, steps, sw, sh):
    for i in range(steps):
        w = sw * (steps - i); y1 = base - i * sh; y0 = y1 - sh
        tdr.rectangle([cx - w, y0, cx + w, y1], fill=STONE)
        tdr.rectangle([cx - w, y0, cx + w, y0], fill=MOON)        # moonlit edge on top of each step
        tdr.rectangle([cx + w - 3, y0 + 1, cx + w, y1], fill=STONE_D)
        for bx in range(cx - w + 4, cx + w - 4, 9):               # blocks
            tdr.point((bx, y0 + sh // 2), fill=STONE_D)
    # shrine on top
    top = base - steps * sh
    tdr.rectangle([cx - 14, top - 22, cx + 14, top], fill=STONE)
    tdr.rectangle([cx - 14, top - 22, cx + 14, top - 21], fill=MOON)
    tdr.rectangle([cx - 5, top - 14, cx + 5, top], fill=(18, 18, 36))   # doorway
    tdr.rectangle([cx - 18, top - 26, cx + 18, top - 22], fill=STONE_L)
    # stairway
    tdr.polygon([(cx - 8, base), (cx - 5, top), (cx + 5, top), (cx + 8, base)], fill=STONE_L)
    for yy in range(top + 2, base, 3):
        tdr.line([(cx - 7, yy), (cx + 7, yy)], fill=STONE)
pyramid(330, 214, 7, 16, 11)
for (x0, w, h) in [(40, 90, 40), (560, 120, 30), (820, 80, 46), (980, 70, 26)]:   # broken walls
    pts = [(x0, 214), (x0, 214 - h)]
    xx = x0
    while xx < x0 + w:
        xx += rnd.randint(6, 14); pts.append((min(xx, x0 + w), 214 - h + rnd.randint(-6, 8)))
    pts.append((x0 + w, 214))
    tdr.polygon(pts, fill=STONE_D)
    tdr.line(pts[1:-1], fill=STONE_L)
for i in range(26):  # vines / jungle tufts on the ruins
    x = rnd.randint(0, TW); y = rnd.randint(150, 214)
    if tp.getpixel((min(TW - 1, x), y))[3] == 0: continue
    tdr.line([(x, y), (x, y + rnd.randint(4, 12))], fill=(30, 76, 66))
tp.save('bg4r_temple.png')

# columns and arches in the middle distance, torches
CW = 1300
cl = Image.new('RGBA', (CW, 270), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
C_D, C_M, C_L, C_RIM = (52, 58, 86), (78, 88, 118), (104, 118, 150), (170, 190, 222)
def column(x, h, broken=False, w=14):
    top = 214 - h
    cd.rectangle([x - w // 2, top, x + w // 2, 214], fill=C_M)
    cd.rectangle([x - w // 2, top, x - w // 2 + 2, 214], fill=C_RIM)     # moon rim on the left
    cd.rectangle([x + w // 2 - 3, top, x + w // 2, 214], fill=C_D)
    for fy in range(top + 6, 210, 12): cd.line([(x - w // 2 + 3, fy), (x + w // 2 - 4, fy)], fill=C_D)  # drums
    cd.rectangle([x - w // 2 - 3, 208, x + w // 2 + 3, 214], fill=C_L)  # base
    if broken:
        pts = [(x - w // 2, top), (x - 2, top - 5), (x + 2, top + 2), (x + w // 2, top - 3)]
        cd.polygon(pts + [(x + w // 2, top + 4), (x - w // 2, top + 4)], fill=C_M)
        cd.line(pts, fill=C_RIM)
    else:
        cd.rectangle([x - w // 2 - 4, top - 6, x + w // 2 + 4, top], fill=C_L)  # capital
        cd.line([(x - w // 2 - 4, top - 6), (x + w // 2 + 4, top - 6)], fill=C_RIM)
def torch(x, y):
    for r, col in [(16, (120, 60, 70)), (11, (170, 84, 64)), (7, (230, 130, 60))]:
        for yy in range(y - r, y + r + 1):
            for xx in range(x - r, x + r + 1):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r and dith(xx, yy, 0.45 if r > 10 else 0.7):
                    if 0 <= xx < CW and 0 <= yy < 270: cl.putpixel((xx, yy), col + (255,))
    cd.rectangle([x - 1, y + 2, x + 1, y + 14], fill=(60, 40, 34))
    cd.polygon([(x - 3, y + 2), (x, y - 7), (x + 3, y + 2)], fill=(255, 196, 80))
    cd.polygon([(x - 1, y + 1), (x, y - 4), (x + 1, y + 1)], fill=(255, 248, 200))
xs = [60, 150, 230, 420, 520, 700, 790, 980, 1100, 1210]
for i, x in enumerate(xs):
    column(x, rnd.randint(62, 92), broken=(i % 3 == 1))
# an arch between two columns
cd.rectangle([514, 214 - 98, 714, 214 - 88], fill=C_L)
cd.line([(514, 214 - 98), (714, 214 - 98)], fill=C_RIM)
for (x, y) in [(320, 176), (610, 168), (900, 176), (1160, 172)]:
    torch(x, y)
cl.save('bg4r_cols.png')

# ground: stone plaza
gr = Image.new('RGBA', (GW, GH), (0, 0, 0, 0)); gp = gr.load()
for x in range(GW):
    for y in range(GROUND - 1, GH):
        dd = y - GROUND
        if dd < 1: c = (150, 164, 196)
        elif dd < 3: c = (112, 124, 156)
        else:
            row = int((dd - 3) / 7)
            off = (row % 2) * 13
            seam = ((x + off) % 26 == 0) or ((dd - 3) % 7 == 0)
            base = [(92, 102, 132), (84, 94, 124), (78, 88, 116)][row % 3]
            c = (52, 58, 82) if seam else base
            if not seam and dith(x, y, 0.06): c = (104, 116, 148)
            if dd > 40: c = lerp(c, (40, 44, 66), min(1.0, (dd - 40) / 120.0))
        gp[x, y] = c + (255,)
gd = ImageDraw.Draw(gr)
for i in range(18):  # cracks
    x = rnd.randint(0, GW - 30); y = rnd.randint(GROUND + 6, GH - 30)
    pts = [(x, y)]
    for k in range(rnd.randint(3, 6)):
        x += rnd.randint(3, 8); y += rnd.randint(-2, 3); pts.append((x, y))
    gd.line(pts, fill=(44, 48, 70))
for i in range(30):  # moss
    x = rnd.randint(0, GW - 6); y = rnd.randint(GROUND + 4, GH - 6)
    gd.rectangle([x, y, x + rnd.randint(1, 4), y], fill=(54, 96, 80))
for i in range(10):  # rubble on the edge
    x = rnd.randint(0, GW - 10); w = rnd.randint(4, 9); h = rnd.randint(2, 5)
    gd.polygon([(x, GROUND + 1), (x + 2, GROUND - h), (x + w - 2, GROUND - h + 1), (x + w, GROUND + 1)], fill=(74, 82, 110))
    gd.line([(x + 2, GROUND - h), (x + w - 2, GROUND - h + 1)], fill=(160, 176, 210))
gr.save('bg4r_ground.png')

# foreground rubble (front, dark, low)
fg = Image.new('RGBA', (FW, 270), (0, 0, 0, 0)); fd = ImageDraw.Draw(fg)
dark = (12, 12, 28, 255)
for (x, w, h) in [(60, 22, 12), (430, 16, 9), (700, 26, 14)]:
    fd.polygon([(x, 270), (x + 3, 270 - h), (x + w * 0.5, 270 - h - 4), (x + w - 2, 270 - h + 1), (x + w, 270)], fill=dark)
    fd.line([(x + 3, 270 - h), (x + w * 0.5, 270 - h - 4)], fill=(40, 46, 78, 255))
for i in range(50):
    x = rnd.randint(0, FW); h = rnd.randint(4, 11)
    fd.line([(x, 270), (x + rnd.randint(-3, 3), 270 - h)], fill=(16, 26, 30, 255))
fg.save('bg4r_front.png')

# night vignette
VW, VH = 640, 390
vg = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); vp = vg.load()
cx, cy = VW / 2, VH / 2
for y in range(VH):
    for x in range(VW):
        dx = (x - cx) / 250.0; dy = (y - cy) / 150.0
        r = math.sqrt(dx * dx + dy * dy)
        a = max(0.0, min(1.0, (r - 0.7) / 0.6)) * 0.8
        q = int(a * 4 + ((x % 4) * 4 + (y % 4)) / 16.0) / 4.0
        vp[x, y] = (6, 6, 20, int(255 * min(0.8, q)))
vg.save('bg4r_vignette.png')
print('ok')
