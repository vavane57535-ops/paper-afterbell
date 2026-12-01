#!/usr/bin/env python3
"""Contact sheets with time labels.  sheet.py <frames_glob_dir> <prefix> <out_prefix> <fps> [cols rows tw th start_index]"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
d, pre, out, fps = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 5
rows = int(sys.argv[6]) if len(sys.argv) > 6 else 5
tw = int(sys.argv[7]) if len(sys.argv) > 7 else 384
th = int(sys.argv[8]) if len(sys.argv) > 8 else 216
t0 = float(sys.argv[9]) if len(sys.argv) > 9 else 0.0
files = sorted(glob.glob(os.path.join(d, pre + '*.jpg')) + glob.glob(os.path.join(d, pre + '*.png')))
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
per = cols * rows
for s in range(0, len(files), per):
    sh = Image.new('RGB', (cols * tw, rows * th), (20, 20, 20))
    dr = ImageDraw.Draw(sh)
    for i, f in enumerate(files[s:s + per]):
        im = Image.open(f).convert('RGB').resize((tw, th), Image.BICUBIC)
        x, y = (i % cols) * tw, (i // cols) * th
        sh.paste(im, (x, y))
        t = t0 + (s + i) / fps
        lab = f'{int(t // 60)}:{t % 60:05.2f}'
        dr.rectangle([x, y, x + 8 + 9 * len(lab), y + 19], fill=(0, 0, 0))
        dr.text((x + 3, y + 1), lab, font=font, fill=(255, 255, 0))
    o = f'{out}_{s // per:02d}.jpg'
    sh.save(o, quality=82)
    print(o)
