"""Render tools: sheet of frames / mp4 chunk from a display-list pickle."""
import sys, os, pickle, subprocess, time
sys.path.insert(0, '/home/claude/work/clash/engine')
import numpy as np, cv2
import render
from gfx import W, H


def load(path):
    with open(path, 'rb') as fh:
        return pickle.load(fh)


def sheet(dls, idx, out, cols=6, tw=480, th=270, label=True):
    rows = (len(idx) + cols - 1) // cols
    g = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for i, f in enumerate(idx):
        im = render.render_frame(dls[f])
        im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        if label:
            cv2.rectangle(im, (0, 0), (118, 20), (0, 0, 0), -1)
            cv2.putText(im, f'{f} {f/30:.2f}s', (3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 255), 1, cv2.LINE_AA)
        g[(i // cols) * th:(i // cols + 1) * th, (i % cols) * tw:(i % cols + 1) * tw] = im
    cv2.imwrite(out, g, [cv2.IMWRITE_JPEG_QUALITY, 86])
    return out


def encode(dls, a, b, out, crf=17, scale=None, quiet=True):
    tmp = out + '.part.mp4'
    w, h = (W, H) if scale is None else scale
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', '30', '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-g', '30', '-movflags', '+faststart', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(a, b):
        im = render.render_frame(dls[f])
        if scale is not None: im = cv2.resize(im, scale, interpolation=cv2.INTER_AREA)
        p.stdin.write(np.ascontiguousarray(im).tobytes())
        if not quiet and (f - a) % 60 == 0:
            print(f'  {f} ({(time.time() - t0) / max(1, f - a + 1):.3f}s/f)', flush=True)
    p.stdin.close()
    rc = p.wait()
    if rc != 0: raise RuntimeError('ffmpeg failed')
    os.replace(tmp, out)
    return (time.time() - t0) / max(1, b - a)


if __name__ == '__main__':
    cmd = sys.argv[1]
    d = load(sys.argv[2])
    dls = d['frames']
    if cmd == 'sheet':      # sheet pk out.jpg cols start end step
        out = sys.argv[3]; cols = int(sys.argv[4]); a, b, st = int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
        tw = int(sys.argv[8]) if len(sys.argv) > 8 else 480
        sheet(dls, list(range(a, min(b, len(dls)), st)), out, cols, tw, tw * 9 // 16)
        print(out)
    elif cmd == 'frames':   # frames pk out.jpg cols tw f1 f2 ...
        out = sys.argv[3]; cols = int(sys.argv[4]); tw = int(sys.argv[5])
        sheet(dls, [int(x) for x in sys.argv[6:]], out, cols, tw, tw * 9 // 16)
        print(out)
    elif cmd == 'enc':      # enc pk out.mp4 a b [crf] [w h]
        out = sys.argv[3]; a, b = int(sys.argv[4]), int(sys.argv[5])
        crf = int(sys.argv[6]) if len(sys.argv) > 6 else 17
        sc = (int(sys.argv[7]), int(sys.argv[8])) if len(sys.argv) > 8 else None
        spf = encode(dls, a, min(b, len(dls)), out, crf, sc, quiet=False)
        print(out, f'{spf:.3f} s/frame')
