"""Vidéo d'essai d'un perso avec de vrais enregistrements : demo.py cle sortie.mp4 L H ech x0 y0 [son.wav] ; légendes dans <son>.txt (début fin texte)."""
import sys, subprocess, os, numpy as np, skia, cv2
ICI = os.path.dirname(os.path.abspath(__file__)); cle, sortie, L, H, e, x0, y0, son = sys.argv[1:9]; L, H = int(L), int(H); IPS = 24
leg = [l.strip().split(' ', 2) for l in open(son[:-4] + '.txt')]; tf = skia.Typeface.MakeFromFile(f'{ICI}/../../assets/fonts/Montserrat-Bold.ttf') if os.path.exists(f'{ICI}/../../assets/fonts/Montserrat-Bold.ttf') else None; pol = skia.Font(tf, 30)
p = subprocess.Popen([f'{ICI}/../target/release/examples/apercu', f'{ICI}/../assets/persos/{cle}.grv', son, str(L), str(H), e, x0, y0], stdout=subprocess.PIPE)
f = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{L}x{H}', '-r', str(IPS), '-i', '-', '-i', son, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-c:a', 'aac', '-b:a', '128k', sortie], stdin=subprocess.PIPE)
yy = np.linspace(0, 1, H)[:, None, None]; fond = (np.float32([92, 74, 66]) * (1 - yy) + np.float32([58, 42, 38]) * yy) * np.ones((H, L, 1)); i = 0
while True:
    b = p.stdout.read(L * H * 4)
    if len(b) < L * H * 4: break
    a = np.frombuffer(b, np.uint8).reshape(H, L, 4).astype(np.float32); o = np.dstack([a[..., :3] + fond * (1 - a[..., 3:] / 255), np.full((H, L), 255)]).clip(0, 255).astype(np.uint8).copy()
    for d, g, t in leg:
        if float(d) <= i / IPS < float(g):
            s = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(L, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType), o, L * 4); c = s.getCanvas(); w = pol.measureText(t)
            c.drawRoundRect(skia.Rect.MakeXYWH(L / 2 - w / 2 - 20, 16, w + 40, 50), 25, 25, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 150))); c.drawString(t, L / 2 - w / 2, 51, pol, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); del c, s
    f.stdin.write(o.tobytes()); i += 1
f.stdin.close(); f.wait()
