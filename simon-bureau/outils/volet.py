"""Le volet de l'installateur : les deux peluches sur du feutre, d'après deux images de l'atelier (900 x 900, 46 pixels par unité).  python volet.py simon.raw militaire.raw sortie.bmp"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
L, H = 656, 1256; g = np.random.default_rng(3); t = g.normal(0, 1, (H, L)); t = np.asarray(Image.fromarray((t * 40 + 128).clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.1)), 'f4') / 40 - 3.2; y = np.linspace(0, 1, H)[:, None]; f = np.array([47, 42, 53.]) * (1.12 - .42 * y[..., None]) + (t * 9)[..., None]; im = Image.fromarray(f.clip(0, 255).astype('u1')).convert('RGBA'); d = ImageDraw.Draw(im); m = 30
for (x0, y0, x1, y1) in ((m, m, L - m, m), (m, H - m, L - m, H - m), (m, m, m, H - m), (L - m, m, L - m, H - m)):
    n = int(max(x1 - x0, y1 - y0) // 26)
    for i in range(n): a, b = (i + .2) / n, (i + .8) / n; d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=(233, 185, 73, 255), width=5)
def peluche(n, larg, cx, bas):
    a = np.fromfile(n, 'u1').reshape(-1, 900, 900, 4)[-1].astype('f4'); al = a[..., 3:] / 255; c = np.where(al > 0, a[..., 2::-1] / np.maximum(al, 1e-3), 0).clip(0, 255); p = Image.fromarray(np.concatenate([c, a[..., 3:]], -1).astype('u1')); p = p.crop(p.getbbox()); p = p.resize((larg, int(p.height * larg / p.width)), Image.LANCZOS); im.alpha_composite(p, (cx - larg // 2, bas - p.height))
peluche(sys.argv[2], 480, 372, 640); peluche(sys.argv[1], 500, 300, 1180); im.convert('RGB').resize((328, 628), Image.LANCZOS).save(sys.argv[3])
