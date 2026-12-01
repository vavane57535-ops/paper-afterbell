"""planche_contact.py <video> <sortie.jpg> <t_debut> <t_fin> <pas_en_s> [colonnes] [largeur]  -> planche-contact avec minutage (une image tous les <pas> secondes)"""
import sys, subprocess, io
from PIL import Image, ImageDraw
v, out, t0, t1, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 6
W = int(sys.argv[7]) if len(sys.argv) > 7 else 320
ims = []
t = t0
while t <= t1 + 1e-6:
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', v, '-frames:v', '1', '-vf', f'scale={W}:-2', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
    if r.stdout:
        im = Image.open(io.BytesIO(r.stdout)).convert('RGB'); d = ImageDraw.Draw(im)
        lab = f'{int(t // 60)}:{t % 60:05.2f}'; d.rectangle([0, 0, 8 * len(lab) + 6, 14], fill=(0, 0, 0)); d.text((3, 1), lab, fill=(255, 230, 80))
        ims.append(im)
    t += step
if not ims: sys.exit('no frames')
w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
g = Image.new('RGB', (cols * w, rows * h), (15, 15, 15))
for i, im in enumerate(ims): g.paste(im, ((i % cols) * w, (i // cols) * h))
g.save(out, quality=82); print(out, len(ims), 'frames', g.size)
