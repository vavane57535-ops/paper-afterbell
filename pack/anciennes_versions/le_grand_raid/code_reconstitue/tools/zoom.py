# Zoom on chosen groups of an analyzed sheet: python3 zoom.py name scale out.png g1 g2 ... (gN or gN:a-b)
import sys, json
from PIL import Image, ImageDraw, ImageFont
name, scale, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
SH = '/home/claude/work/film30/sheets'
an = json.load(open(f'{SH}/{name}_an.json'))
src = {'surge': 'surge_t.png'}.get(name, name + '.png')
im = Image.open(f'{SH}/{src}').convert('RGBA')
S = an['sprites']
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14)
rows = []
for a in sys.argv[4:]:
    gi, _, rng = a.partition(':')
    ids = an['groups'][int(gi.strip('g'))]['sprites']
    loc = list(range(len(ids)))
    if rng:
        lo, hi = map(int, rng.split('-')); loc = [k for k in loc if lo <= k <= hi]
    rows.append((gi, [(k, S[ids[k]]) for k in loc]))
PW = 1900
lines = []
for gi, items in rows:
    x = 60; cur = []
    for k, s in items:
        w = s['w'] * scale + 8
        if x + w > PW and cur: lines.append((gi, cur)); cur = []; x = 60
        cur.append((k, s)); x += w
    if cur: lines.append((gi, cur))
H = sum(max(s['h'] for _, s in c) * scale + 22 for _, c in lines) + 4
can = Image.new('RGB', (PW, H), (40, 40, 52)); d = ImageDraw.Draw(can); y = 0
for gi, c in lines:
    h = max(s['h'] for _, s in c) * scale + 22
    d.line([(0, y), (PW, y)], fill=(90, 90, 120)); d.text((4, y + 4), gi, fill=(255, 220, 60), font=F)
    x = 60
    for k, s in c:
        cr = im.crop((s['x'], s['y'], s['x'] + s['w'], s['y'] + s['h'])).resize((s['w'] * scale, s['h'] * scale), Image.NEAREST)
        b = Image.new('RGBA', cr.size, (70, 70, 90, 255)); b.alpha_composite(cr)
        can.paste(b.convert('RGB'), (x, y + 20)); d.text((x, y + 3), str(k), fill=(140, 240, 140), font=F)
        x += s['w'] * scale + 8
    y += h
can.save(out); print(out, can.size)
