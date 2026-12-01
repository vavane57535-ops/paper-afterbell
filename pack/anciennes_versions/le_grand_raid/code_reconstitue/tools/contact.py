# Analyze a sheet with SpriteRush and draw contact pages: each detected group on a row, labeled with its index
# and each sprite's index inside the group, so animations can be identified by eye.
import sys, json, os
from PIL import Image, ImageDraw, ImageFont
from sr import api
sheet, name = sys.argv[1], sys.argv[2]
opts = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
scale = int(sys.argv[4]) if len(sys.argv) > 4 else 2
OUT = '/home/claude/work/film30/sheets'
an = api({'cmd': 'sheet.analyze', 'args': {'path': sheet, 'options': opts}})
json.dump(an, open(f'{OUT}/{name}_an.json', 'w'))
im = Image.open(sheet).convert('RGBA')
S = an['sprites']
print(name, 'sprites', len(S), 'groups', len(an['groups']), 'bg', an['background'])
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
except Exception: F = ImageFont.load_default()
PW = 1900
pages, cur, y = [], [], 0
rows = []
for gi, g in enumerate(an['groups']):
    spr = [S[i] for i in g['sprites']]
    h = max(s['h'] for s in spr) * scale + 18
    # wrap long groups
    x = 70; line = []; lines = []
    for k, s in enumerate(spr):
        w = s['w'] * scale + 6
        if x + w > PW and line: lines.append(line); line = []; x = 70
        line.append((k, s)); x += w
    if line: lines.append(line)
    for li, line in enumerate(lines): rows.append((gi, li, line, h))
pg = []; y = 0; page = []
for r in rows:
    if y + r[3] > 2400 and page: pg.append(page); page = []; y = 0
    page.append((y, r)); y += r[3]
if page: pg.append(page)
for pi, page in enumerate(pg):
    H = page[-1][0] + page[-1][1][3] + 4
    can = Image.new('RGB', (PW, H), (34, 34, 46)); d = ImageDraw.Draw(can)
    for y, (gi, li, line, h) in page:
        if li == 0:
            d.line([(0, y), (PW, y)], fill=(90, 90, 120))
            d.text((4, y + 4), 'g%d' % gi, fill=(255, 220, 60), font=F)
            d.text((4, y + 20), '(%d)' % len(an['groups'][gi]['sprites']), fill=(180, 180, 200), font=F)
        x = 70
        for k, s in line:
            c = im.crop((s['x'], s['y'], s['x'] + s['w'], s['y'] + s['h'])).resize((s['w'] * scale, s['h'] * scale), Image.NEAREST)
            bgc = Image.new('RGBA', c.size, (60, 60, 78, 255)); bgc.alpha_composite(c)
            can.paste(bgc.convert('RGB'), (x, y + 16))
            d.text((x, y + 2), str(k), fill=(140, 230, 140), font=F)
            x += s['w'] * scale + 6
    p = f'{OUT}/{name}_p{pi}.png'; can.save(p); print(p, can.size)
