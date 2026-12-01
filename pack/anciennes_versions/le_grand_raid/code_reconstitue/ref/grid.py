import sys, glob
from PIL import Image, ImageDraw
pat, out, cols = sys.argv[1], sys.argv[2], int(sys.argv[3])
start = int(sys.argv[4]) if len(sys.argv) > 4 else 0
n = int(sys.argv[5]) if len(sys.argv) > 5 else 9999
step = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
fs = sorted(glob.glob(pat))[start:start + n]
ims = [Image.open(f).convert('RGB') for f in fs]
W, H = ims[0].size
rows = (len(ims) + cols - 1) // cols
g = Image.new('RGB', (cols * W, rows * (H + 14)), (20, 20, 30))
d = ImageDraw.Draw(g)
for i, im in enumerate(ims):
    x, y = (i % cols) * W, (i // cols) * (H + 14)
    g.paste(im, (x, y + 14))
    d.text((x + 3, y + 1), f"{(start + i) * step:.1f}s", fill=(255, 220, 80))
g.save(out)
print(out, g.size)
