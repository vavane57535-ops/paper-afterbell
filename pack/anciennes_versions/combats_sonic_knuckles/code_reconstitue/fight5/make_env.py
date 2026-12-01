# 3D sets for the duel: 360° sky panoramas, tileable grounds, standing objects (billboards).
import math, random
from PIL import Image, ImageDraw
BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def dith(x, y, t): return t * 16 > BAYER[y % 4][x % 4] + 0.5
def lerp(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))
def grad(stops, y):
    for k in range(len(stops) - 1):
        if stops[k][0] <= y <= stops[k + 1][0]:
            return lerp(stops[k][1], stops[k + 1][1], (y - stops[k][0]) / max(1, stops[k + 1][0] - stops[k][0]))
    return stops[-1][1]
def wave(x, W, seeds): return sum(a * math.sin(2 * math.pi * f * x / W + ph) for f, a, ph in seeds)

# ======================= CANYON (sunset) =======================
rnd = random.Random(5)
SW, SH, HR = 1440, 320, 236          # panorama 360°, horizon row
sky = Image.new('RGBA', (SW, SH)); px = sky.load()
stops = [(0, (30, 16, 54)), (70, (62, 30, 92)), (140, (138, 54, 108)), (185, (224, 102, 86)), (215, (255, 166, 92)), (236, (255, 214, 132)), (SH, (255, 214, 132))]
for y in range(SH):
    c0 = grad(stops, y); c1 = grad(stops, y + 6)
    for x in range(SW): px[x, y] = (c1 if dith(x, y, (y % 6) / 12.0) else c0) + (255,)
d = ImageDraw.Draw(sky)
SUNX = 300
for r, col in [(64, (255, 190, 118)), (48, (255, 204, 132)), (36, (255, 222, 152)), (26, (255, 240, 190))]:
    d.ellipse([SUNX - r, HR - 8 - r, SUNX + r, HR - 8 + r], fill=col)
for (cx, cy, w, col) in [(120, 120, 220, (186, 92, 118)), (420, 96, 260, (170, 76, 112)), (700, 150, 200, (224, 112, 110)), (980, 110, 280, (176, 80, 112)), (1250, 140, 180, (214, 106, 112)), (560, 176, 120, (246, 150, 108)), (1120, 186, 140, (248, 160, 112))]:
    for k in range(3):
        d.rectangle([cx + k * 10, cy + k * 2, cx + w - k * 14, cy + k * 2 + 1], fill=col)
    d.rectangle([cx + 14, cy + 6, cx + w - 34, cy + 6], fill=tuple(min(255, v + 26) for v in col))
# far mesas on the horizon
for x in range(SW):
    v = 0
    for (c, w, h) in [(80, 150, 46), (330, 110, 60), (520, 200, 38), (780, 130, 54), (990, 170, 44), (1230, 140, 58)]:
        dx = abs(((x - c + SW / 2) % SW) - SW / 2)
        if dx < w / 2: v = max(v, h)
        elif dx < w / 2 + 16: v = max(v, h * (1 - (dx - w / 2) / 16) ** 1.4)
    top = int(HR - v - 4 * math.sin(x / 19.0) - 2)
    for y in range(max(0, top), HR + 1):
        c = (176, 104, 128) if y - top < 2 else (124, 68, 108)
        if y - top >= 2 and (x // 3 + y // 6) % 9 == 0: c = (114, 62, 100)
        px[x, y] = c + (255,)
for y in range(HR + 1, SH):
    for x in range(SW): px[x, y] = (196, 120, 96, 255)
sky.save('c_sky.png')

# ground: sand and rock, cracks, pebbles (tileable 256)
T = 256
g = Image.new('RGBA', (T, T)); gp = g.load()
def tnoise(x, y, seeds):
    return sum(a * math.sin(2 * math.pi * (fx * x + fy * y) / T + ph) for fx, fy, a, ph in seeds)
S1 = [(1, 2, 0.5, 0.3), (3, -1, 0.35, 1.1), (5, 4, 0.2, 2.0), (9, -7, 0.12, 0.7)]
S2 = [(2, 3, 0.5, 1.7), (-4, 5, 0.3, 0.2), (7, 2, 0.2, 2.6)]
pal = [(210, 132, 86), (196, 118, 78), (180, 104, 70), (164, 92, 64), (228, 150, 98)]
for y in range(T):
    for x in range(T):
        n = tnoise(x, y, S1); m = tnoise(x, y, S2)
        v = n * 0.8 + m * 0.4
        i = 1 if v > 0.25 else 2 if v < -0.25 else 0
        if v > 0.55: i = 4
        if v < -0.6: i = 3
        c = pal[i]
        if dith(x, y, 0.08 + 0.1 * (m > 0)) and i != 3: c = pal[min(4, i + 1)] if (x + y) % 3 else pal[max(0, i - 1)]
        gp[x, y] = c + (255,)
gd = ImageDraw.Draw(g)
for i in range(16):   # cracks (wrap)
    x, y = rnd.randint(0, T), rnd.randint(0, T)
    for k in range(rnd.randint(4, 9)):
        nx, ny = x + rnd.randint(-8, 9), y + rnd.randint(-8, 9)
        for ox in (-T, 0, T):
            for oy in (-T, 0, T):
                gd.line([(x + ox, y + oy), (nx + ox, ny + oy)], fill=(120, 60, 46))
        x, y = nx, ny
for i in range(140):  # pebbles
    x, y = rnd.randint(0, T - 1), rnd.randint(0, T - 1)
    gp[x, y] = (238, 170, 112, 255); gp[(x + 1) % T, y] = (150, 82, 58, 255)
g.save('c_ground.png')

def spire(w, h, seed, base=(150, 70, 58), lit=(232, 140, 92), dark=(104, 46, 46)):
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h)); dr = ImageDraw.Draw(im)
    pts = [(0, h), (int(w * 0.12), int(h * 0.35)), (int(w * 0.3), int(h * 0.06)), (int(w * 0.62), 0), (int(w * 0.82), int(h * 0.3)), (w - 1, h)]
    dr.polygon(pts, fill=base)
    dr.polygon([(int(w * 0.62), 0), (int(w * 0.82), int(h * 0.3)), (w - 1, h), (int(w * 0.66), h)], fill=dark)
    for yy in range(4, h, 7):  # strata
        dr.line([(0, yy), (w, yy + r.randint(-1, 1))], fill=(132, 60, 52))
    dr.line(pts[1:4], fill=lit)
    a = Image.new('RGBA', (w, h)); a.paste(im, (0, 0), im)
    # keep the silhouette only
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    out = Image.new('RGBA', (w, h)); out.paste(im, (0, 0), mask)
    return out
spire(28, 90, 1).save('c_spire_a.png')
spire(40, 130, 2).save('c_spire_b.png')
spire(22, 60, 3).save('c_spire_c.png')
def boulder(w, h, seed):
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h)); dr = ImageDraw.Draw(im)
    dr.ellipse([0, 2, w - 1, h + h // 2], fill=(140, 66, 54))
    dr.ellipse([2, 3, w - 6, h], fill=(176, 92, 66))
    dr.arc([2, 3, w - 6, h], 200, 320, fill=(236, 150, 100))
    return im
boulder(26, 14, 4).save('c_rock_a.png')
boulder(16, 9, 5).save('c_rock_b.png')

# ======================= RUINS (moonlit) =======================
rnd = random.Random(9)
sky = Image.new('RGBA', (SW, SH)); px = sky.load()
stops = [(0, (8, 8, 30)), (90, (18, 20, 58)), (170, (38, 38, 94)), (210, (74, 60, 124)), (236, (118, 82, 136)), (SH, (118, 82, 136))]
for y in range(SH):
    c0 = grad(stops, y); c1 = grad(stops, y + 7)
    for x in range(SW): px[x, y] = (c1 if dith(x, y, (y % 7) / 14.0) else c0) + (255,)
d = ImageDraw.Draw(sky)
for i in range(420):
    x, y = rnd.randint(0, SW - 1), rnd.randint(0, 200)
    b = rnd.random()
    px[x, y] = ((255, 255, 236) if b > 0.85 else (186, 192, 236) if b > 0.45 else (120, 126, 184)) + (255,)
MX, MY = 900, 110
for r, col in [(46, (40, 46, 104)), (37, (58, 64, 126)), (30, (88, 94, 152))]:
    d.ellipse([MX - r, MY - r, MX + r, MY + r], fill=col)
d.ellipse([MX - 22, MY - 22, MX + 22, MY + 22], fill=(246, 244, 222))
for (cx, cy, r) in [(MX - 8, MY - 6, 5), (MX + 9, MY + 4, 4), (MX - 2, MY + 11, 3)]:
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(222, 220, 196))
for x in range(SW):  # jungle mountains
    top = int(HR - 22 - 26 * (0.5 + 0.5 * wave(x, SW, [(3, 0.5, 0.2), (7, 0.3, 1.9), (17, 0.15, 0.6)])))
    for y in range(top, HR + 1):
        px[x, y] = ((60, 64, 118) if y - top < 2 else (32, 36, 78)) + (255,)
for x in range(SW):  # nearer jungle canopy line
    top = int(HR - 8 - 6 * (0.5 + 0.5 * wave(x, SW, [(23, 0.6, 0.4), (61, 0.4, 1.3)])))
    for y in range(top, HR + 1):
        px[x, y] = (22, 40, 52, 255)
for y in range(HR + 1, SH):
    for x in range(SW): px[x, y] = (40, 44, 70, 255)
sky.save('r_sky.png')

g = Image.new('RGBA', (T, T)); gp = g.load()
for y in range(T):
    for x in range(T):
        row = y // 16
        off = (row % 2) * 12
        seam = (x + off) % 24 == 0 or y % 16 == 0
        base = [(96, 106, 138), (88, 98, 128), (82, 92, 120), (100, 110, 140)][(row + (x + off) // 24) % 4]
        c = (50, 56, 80) if seam else base
        if not seam and dith(x, y, 0.07): c = (110, 122, 154)
        if not seam and (x * 7 + y * 3) % 97 == 0: c = (60, 96, 84)
        gp[x, y] = c + (255,)
gd = ImageDraw.Draw(g)
for i in range(18):
    x, y = rnd.randint(0, T), rnd.randint(0, T)
    for k in range(rnd.randint(3, 6)):
        nx, ny = x + rnd.randint(-6, 7), y + rnd.randint(-6, 7)
        gd.line([(x, y), (nx, ny)], fill=(48, 52, 74)); x, y = nx, ny
for i in range(40):
    x, y = rnd.randint(0, T - 5), rnd.randint(0, T - 2)
    gd.rectangle([x, y, x + rnd.randint(1, 4), y], fill=(58, 92, 80))
g.save('r_ground.png')

def column(h, broken=False, w=16):
    im = Image.new('RGBA', (w + 10, h + 8)); dr = ImageDraw.Draw(im)
    W2 = w + 10
    top = 8
    dr.rectangle([5, top, 5 + w, h + 7], fill=(80, 90, 120))
    dr.rectangle([5, top, 7, h + 7], fill=(170, 190, 222))
    dr.rectangle([5 + w - 3, top, 5 + w, h + 7], fill=(52, 58, 86))
    for fy in range(top + 8, h, 12): dr.line([(8, fy), (5 + w - 4, fy)], fill=(52, 58, 86))
    dr.rectangle([1, h + 1, W2 - 2, h + 7], fill=(104, 118, 150))
    if broken:
        dr.polygon([(5, top), (9, top - 6), (13, top + 2), (5 + w, top - 4), (5 + w, top + 4), (5, top + 4)], fill=(80, 90, 120))
        dr.rectangle([0, 0, W2, top - 7], fill=(0, 0, 0, 0))
    else:
        dr.rectangle([0, top - 7, W2 - 1, top], fill=(104, 118, 150))
        dr.line([(0, top - 7), (W2 - 1, top - 7)], fill=(170, 190, 222))
    return im
column(96).save('r_col_a.png')
column(70, broken=True).save('r_col_b.png')
column(120, w=20).save('r_col_c.png')
def torch():
    im = Image.new('RGBA', (20, 44)); dr = ImageDraw.Draw(im)
    for r, col in [(9, (170, 84, 64)), (6, (230, 130, 60))]:
        for yy in range(10 - r, 10 + r + 1):
            for xx in range(10 - r, 10 + r + 1):
                if (xx - 10) ** 2 + (yy - 10) ** 2 <= r * r and dith(xx, yy, 0.5 if r > 7 else 0.8): im.putpixel((xx, yy), col + (255,))
    dr.rectangle([9, 12, 11, 43], fill=(60, 40, 34))
    dr.polygon([(6, 12), (10, 1), (14, 12)], fill=(255, 196, 80))
    dr.polygon([(8, 11), (10, 5), (12, 11)], fill=(255, 248, 200))
    return im
torch().save('r_torch.png')
def wall(w, h, seed):
    r = random.Random(seed)
    im = Image.new('RGBA', (w, h)); dr = ImageDraw.Draw(im)
    pts = [(0, h), (0, r.randint(4, 14))]
    x = 0
    while x < w:
        x += r.randint(6, 14); pts.append((min(x, w - 1), r.randint(0, 18)))
    pts.append((w - 1, h))
    dr.polygon(pts, fill=(64, 72, 100))
    for yy in range(6, h, 9):
        for xx in range((yy // 9 % 2) * 6, w, 12): dr.line([(xx, yy), (xx, yy + 8)], fill=(46, 52, 76))
        dr.line([(0, yy), (w, yy)], fill=(46, 52, 76))
    dr.line(pts[1:-1], fill=(150, 170, 206))
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    out = Image.new('RGBA', (w, h)); out.paste(im, (0, 0), mask)
    return out
wall(90, 46, 1).save('r_wall_a.png')
wall(60, 34, 2).save('r_wall_b.png')
print('ok')
