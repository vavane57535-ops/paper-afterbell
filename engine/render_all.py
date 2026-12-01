"""Rendu parallèle par morceaux + assemblage ffmpeg (+ son).

  python3 -I engine/render_all.py <film.pk> <sortie.mp4> [--workers 2] [--chunk 300] [--crf 18]
                                  [--audio mix.wav] [--audio-gain-db -1.5] [--force]

1. Les images sont découpées en morceaux de --chunk images ; chaque processus rend des morceaux entiers
   (out/<nom>_morceaux/cNNN.mp4, mêmes réglages x264 -> assemblables sans réencodage). Un morceau déjà rendu est
   gardé (relancer après une coupure reprend où on en était ; --force pour tout refaire).
2. Assemblage : ffmpeg -f concat -c copy (aucun réencodage vidéo).
3. Son : le .wav mixé (engine/audio.py) est ajouté avec -c:v copy, AAC 256 k, 48 kHz, +faststart.
"""
import sys, os, time, argparse, subprocess
from multiprocessing import Pool

if __package__ in (None, ''):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from engine import rtool
else:
    from . import rtool

_DLS = None


def _init(pk):
    global _DLS
    _DLS = rtool.load(pk)['frames']


def _job(args):
    i, a, b, out, crf = args
    t = time.time()
    spf = rtool.encode(_DLS, a, b, out, crf=crf)
    return i, a, b, spf, time.time() - t


def concat(chunks, out_video):
    lst = out_video + '.concat.txt'
    with open(lst, 'w') as fh:
        for c in chunks: fh.write(f"file '{os.path.abspath(c)}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', out_video], check=True)
    os.remove(lst)
    return out_video


def mux(video, wav, out, gain_db=-1.5):
    tmp = out + '.part.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', f'volume={gain_db}dB', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)
    return out


def render_film(pk, out, workers=2, chunk=300, crf=18, audio=None, gain_db=-1.5, force=False):
    n = len(rtool.load(pk)['frames'])
    base = os.path.splitext(out)[0]
    cdir = base + '_morceaux'
    os.makedirs(cdir, exist_ok=True)
    jobs, chunks = [], []
    for i, a in enumerate(range(0, n, chunk)):
        b = min(n, a + chunk)
        c = os.path.join(cdir, f'c{i:03d}.mp4')
        chunks.append(c)
        if force or not os.path.exists(c): jobs.append((i, a, b, c, crf))
    t0 = time.time()
    spfs = []
    if jobs:
        with Pool(max(1, workers), initializer=_init, initargs=(pk,)) as pool:
            for i, a, b, spf, dt in pool.imap_unordered(_job, jobs):
                spfs.append(spf)
                print(f'  morceau {i} [{a},{b}) {spf:.3f} s/image ({dt:.0f} s)', flush=True)
    wall = time.time() - t0
    video = base + '_video.mp4' if audio else out
    concat(chunks, video)
    if audio:
        mux(video, audio, out, gain_db)
        os.remove(video)
    rendered = sum(j[2] - j[1] for j in jobs)
    if rendered:
        print(f'{rendered} images rendues en {wall:.1f} s avec {workers} processus : {wall / rendered:.3f} s/image (mur), '
              f'{sum(spfs) / len(spfs):.3f} s/image par processus')
    print('->', out)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('pk'); ap.add_argument('out')
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument('--chunk', type=int, default=300)
    ap.add_argument('--crf', type=int, default=18)
    ap.add_argument('--audio'); ap.add_argument('--audio-gain-db', type=float, default=-1.5)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    render_film(a.pk, a.out, a.workers, a.chunk, a.crf, a.audio, a.audio_gain_db, a.force)
