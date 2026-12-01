#!/usr/bin/env python3
"""stills.py <video> <out.jpg> <cols> <tw> <th> t1 t2 ...  -> grid of exact frames (labelled)"""
import sys, subprocess, io
from PIL import Image, ImageDraw, ImageFont
v, out, cols, tw, th = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
ts = [float(x) for x in sys.argv[6:]]
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
rows = (len(ts) + cols - 1) // cols
sh = Image.new('RGB', (cols * tw, rows * th), (20, 20, 20)); dr = ImageDraw.Draw(sh)
for i, t in enumerate(ts):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', v, '-map', '0:v:0', '-frames:v', '1', '-vf', f'scale={tw}:{th}:flags=bicubic', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    im = Image.open(io.BytesIO(p.stdout)).convert('RGB')
    x, y = (i % cols) * tw, (i // cols) * th
    sh.paste(im, (x, y)); lab = f'{int(t // 60)}:{t % 60:05.2f}'
    dr.rectangle([x, y, x + 10 + 11 * len(lab), y + 23], fill=(0, 0, 0)); dr.text((x + 4, y + 1), lab, font=font, fill=(255, 255, 0))
sh.save(out, quality=88); print(out)
