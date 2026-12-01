"""Outils de rendu à partir d'un fichier de listes d'affichage (.pk produit par Director.save) :
planche d'images, images PNG pleine taille, encodage MP4 d'un intervalle d'images.

Chaque image est une fonction pure de sa liste d'affichage : on peut rendre n'importe quelle image directement.

CLI (depuis la racine du dépôt) :
  python3 -I engine/rtool.py sheet  <film.pk> <sortie.jpg> <colonnes> <début> <fin> <pas> [largeur_vignette]
  python3 -I engine/rtool.py frames <film.pk> <sortie.jpg> <colonnes> <largeur_vignette> f1 f2 ...
  python3 -I engine/rtool.py png    <film.pk> <préfixe_sortie> f1 f2 ...          (-> <préfixe>_<f>.png, 1920x1080)
  python3 -I engine/rtool.py enc    <film.pk> <sortie.mp4> <début> <fin> [crf]
"""
import sys, os, pickle, subprocess, time
import numpy as np, cv2

if __package__ in (None, ''):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from engine import render
    from engine.gfx import W, H
else:
    from . import render
    from .gfx import W, H

FPS = 30


def load(path):
    with open(path, 'rb') as fh:
        return pickle.load(fh)


def frame(dls, f):
    return render.render_frame(dls[f])


def sheet(dls, idx, out, cols=6, tw=480, th=270, label=True):
    rows = (len(idx) + cols - 1) // cols
    g = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for i, f in enumerate(idx):
        im = render.render_frame(dls[f])
        im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        if label:
            cv2.rectangle(im, (0, 0), (118, 20), (0, 0, 0), -1)
            cv2.putText(im, f'{f} {f / FPS:.2f}s', (3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 255), 1, cv2.LINE_AA)
        g[(i // cols) * th:(i // cols + 1) * th, (i % cols) * tw:(i % cols + 1) * tw] = im
    cv2.imwrite(out, g, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return out


def pngs(dls, idx, prefix):
    outs = []
    for f in idx:
        p = f'{prefix}_{f:04d}.png'
        cv2.imwrite(p, render.render_frame(dls[f]))
        outs.append(p)
    return outs


def ffmpeg_cmd(out, w=W, h=H, crf=18, preset='veryfast', tune='animation'):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', preset, '-crf', str(crf)]
    if tune: cmd += ['-tune', tune]
    return cmd + ['-pix_fmt', 'yuv420p', '-g', str(FPS), '-movflags', '+faststart', out]


def encode(dls, a, b, out, crf=18, scale=None, quiet=True, preset='veryfast', tune='animation'):
    """rend les images [a, b) et les encode en H.264 (mêmes réglages pour tous les morceaux -> concat sans réencodage).
    Renvoie le temps moyen par image (s)."""
    tmp = out + '.part.mp4'
    w, h = (W, H) if scale is None else scale
    p = subprocess.Popen(ffmpeg_cmd(tmp, w, h, crf, preset, tune), stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(a, b):
        im = render.render_frame(dls[f])
        if scale is not None: im = cv2.resize(im, scale, interpolation=cv2.INTER_AREA)
        p.stdin.write(np.ascontiguousarray(im).tobytes())
        if not quiet and (f - a) % 30 == 0:
            print(f'  image {f} ({(time.time() - t0) / max(1, f - a + 1):.3f} s/image)', flush=True)
    p.stdin.close()
    rc = p.wait()
    if rc != 0: raise RuntimeError('ffmpeg a échoué')
    os.replace(tmp, out)
    return (time.time() - t0) / max(1, b - a)


if __name__ == '__main__':
    cmd = sys.argv[1]
    d = load(sys.argv[2])
    dls = d['frames']
    if cmd == 'sheet':
        out = sys.argv[3]; cols = int(sys.argv[4]); a, b, st = int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
        tw = int(sys.argv[8]) if len(sys.argv) > 8 else 480
        sheet(dls, list(range(a, min(b, len(dls)), st)), out, cols, tw, tw * 9 // 16)
        print(out)
    elif cmd == 'frames':
        out = sys.argv[3]; cols = int(sys.argv[4]); tw = int(sys.argv[5])
        sheet(dls, [int(x) for x in sys.argv[6:]], out, cols, tw, tw * 9 // 16)
        print(out)
    elif cmd == 'png':
        print('\n'.join(pngs(dls, [int(x) for x in sys.argv[4:]], sys.argv[3])))
    elif cmd == 'enc':
        out = sys.argv[3]; a, b = int(sys.argv[4]), int(sys.argv[5])
        crf = int(sys.argv[6]) if len(sys.argv) > 6 else 18
        spf = encode(dls, a, min(b, len(dls)), out, crf, quiet=False)
        print(out, f'{spf:.3f} s/image')
