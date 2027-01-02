"""Monte la vidéo d'essai : demo3d.py LISTE DOSSIER son.wav sortie.mp4 [hauteur]  (légendes dans <son>.txt : début fin texte)
LISTE vient de « apercu FICHE SON liste3d » : scène image yeux bouche [ancienne_scène image part] ; les trois derniers = fondu entre deux mouvements."""
import sys, subprocess, os, numpy as np, cv2, skia
ICI = os.path.dirname(os.path.abspath(__file__)); liste, dos, son, sortie = sys.argv[1:5]; H = int(sys.argv[5]) if len(sys.argv) > 5 else 1080; L = H * 4 // 3; IPS = 30
leg = [l.strip().split(' ', 2) for l in open(son[:-4] + '.txt')]; pol = skia.Font(skia.Typeface.MakeFromFile(f'{ICI}/../../assets/fonts/Montserrat-Bold.ttf'), H * .036)
yy, xx = np.mgrid[0:H, 0:L].astype(np.float32); r = np.hypot((xx - L / 2) / L, (yy - H * .45) / H)[..., None]; fond = np.float32([112, 88, 74]) * (1 - np.clip(r * 1.3, 0, 1)) + np.float32([44, 32, 28]) * np.clip(r * 1.3, 0, 1)
o_ = np.exp(-((xx - L * .5) / (L * .17)) ** 2 - ((yy - H * .955) / (H * .022)) ** 2)[..., None]; fond *= 1 - .55 * o_; cache = {}
def perso(n):
    if n not in cache:
        q = cv2.imread(f'{dos}/{n}.png', -1); e = H * .90 / q.shape[0]; q = cv2.resize(q.astype(np.float32) * np.float32([1, 1, 1, 1]), None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); cache[n] = (q[..., :3] * q[..., 3:] / 255, 1 - q[..., 3:] / 255)
        if len(cache) > 120: cache.pop(next(iter(cache)))
    return cache[n]
f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{L}x{H}', '-r', str(IPS), '-i', '-', '-i', son, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'veryfast', '-crf', '16', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', sortie], stdin=subprocess.PIPE); bandes = {}
for i, x in enumerate(open(liste)):
    m = x.split(); c, a = perso('_'.join(m[:4]))
    if len(m) > 4: c2, a2 = perso('_'.join(m[4:6] + ['0', '0'])); w = int(m[6]) / 4; c, a = c * (1 - w) + c2 * w, a * (1 - w) + a2 * w
    h, l = c.shape[:2]; X, Y = (L - l) // 2, H - h - int(H * .025); o = fond.copy(); o[Y:Y + h, X:X + l] = o[Y:Y + h, X:X + l] * a + c; o = np.clip(o, 0, 255).astype(np.uint8)
    for d, g, t in leg:
        if float(d) <= i / IPS < float(g):
            if t not in bandes:
                w = int(pol.measureText(t) + H * .05); hh = int(H * .062); s = skia.Surface(w, hh); k = s.getCanvas(); k.drawRoundRect(skia.Rect.MakeWH(w, hh), hh / 2, hh / 2, skia.Paint(AntiAlias=True, Color=skia.Color(10, 12, 26, 190))); k.drawString(t, H * .025, hh * .70, pol, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); b = s.toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32); bandes[t] = b
            b = bandes[t]; hh, w = b.shape[:2]; X2, Y2 = (L - w) // 2, int(H * .012); al = b[..., 3:] / 255; z = o[Y2:Y2 + hh, X2:X2 + w]; z[:] = np.clip(z * (1 - al) + b[..., :3] * al, 0, 255)
    f.stdin.write(o.tobytes())
f.stdin.close(); sys.exit(f.wait())
