"""Montage, son et rendu des combats en plans composés (voir compo.py).

    M = Montage('s29_combat', musique, segments, mesures)
    @M.plan(2, sons=[(0, 'dash'), (8, 'coup3', .9)])       # durée en TEMPS de musique
    def mon_plan(S): ...
Les plans s'enchaînent ; chaque image est une fonction pure de (plan, S.t) : rendu parallèle, reprise possible.
"""
import glob
import json
import os
import subprocess
import sys
import time
from multiprocessing import Pool

import cv2
import numpy as np

from engine import compo
from engine.compo import Image

FPS = 30
RACINE = compo.RACINE
SR = 48000


class Montage:
    def __init__(M, nom, musique, segments, mesures, fin_s, gain_musique=.8):
        """segments = [(debut_s, fin_s)] de la musique mis bout à bout ; mesures = débuts de mesure (s) de la musique."""
        M.nom, M.musique, M.segments, M.gm = nom, musique, segments, gain_musique
        M.temps = []                      # temps (s, dans le film) de chaque battement
        off = 0.
        for k, (a, b) in enumerate(segments):
            ms = [m for m in mesures if a - .2 <= m <= b + .2]
            for i in range(len(ms) - 1):
                for j in range(4):
                    M.temps.append(off + ms[i] + (ms[i + 1] - ms[i]) * j / 4 - a)
            if k == len(segments) - 1:
                M.temps.append(off + ms[-1] - a)
            off += b - a
        M.duree_mus = off
        M.duree = off + fin_s
        M.plans, M.b = [], 0.
        M.sons_abs = []

    def f(M, b):
        """numéro d'image du battement b (interpolé ; prolongé après la fin)."""
        T = M.temps
        i = int(b)
        if i >= len(T) - 1:
            s = T[-1] + (b - len(T) + 1) * .534
        else:
            s = T[i] + (T[i + 1] - T[i]) * (b - i)
        return int(round(s * FPS))

    def repere(M, b, nom=''):
        assert abs(M.b - b) < 1e-6, f'repère {nom} attendu au temps {b}, on est à {M.b}'

    def plan(M, d, sons=(), **kw):
        def deco(fn):
            a, z = (0 if not M.plans else M.f(M.b)), M.f(M.b + d)
            M.plans.append(dict(fn=fn, a=a, z=z, b=M.b, d=d, sons=sons, nom=fn.__name__, kw=kw))
            M.b += d
            return fn
        return deco

    @property
    def nb(M):
        return M.plans[-1]['z']

    def quel(M, N):
        for p in M.plans:
            if p['a'] <= N < p['z']:
                return p
        return M.plans[-1]

    def image(M, N, H=1080):
        p = M.quel(N)
        S = Image(H * 16 // 9, H, N - p['a'], p['z'] - p['a'], p['nom'], N)
        p['fn'](S, **p['kw'])
        return S.finit()

    # ------------------------------------------------------------- son
    def mixe(M, sortie, voix=()):
        import librosa
        n = int((M.nb / FPS + .1) * SR)
        mix = np.zeros((n, 2), np.float32)
        mu, _ = librosa.load(os.path.join(RACINE, M.musique), sr=SR, mono=False)
        if mu.ndim == 1:
            mu = np.stack([mu, mu])
        x = int(.02 * SR)
        pos = 0.
        for k, (a, b) in enumerate(M.segments):
            i0, i1 = int(a * SR), int(b * SR)
            fin = 0 if k == len(M.segments) - 1 else x
            s = mu[:, i0:i1 + fin].T.copy()
            r = np.linspace(0, 1, x)[:, None] ** .5
            if k:
                s[:x] *= r
            if fin:
                s[-x:] *= r[::-1]
            else:
                q = int(.004 * SR)
                s[-q:] *= np.linspace(1, 0, q)[:, None]
            o = int(pos * SR)
            e = min(n, o + len(s))
            mix[o:e] += s[:e - o] * M.gm
            pos += b - a
        fx = np.zeros_like(mix)
        vu = {}
        ev = [(p['a'] + s[0], *s[1:]) for p in M.plans for s in p['sons']] + list(M.sons_abs)
        manq = set()
        ev2 = []
        for e in ev:                       # un nom composé = plusieurs couches
            e = tuple(e) + (1., 0., 1.)[len(e) - 2:]
            ev2 += [(e[0], n, e[2] * k, e[3], e[4]) for n, k in M.COUCHES.get(e[1], [(e[1], 1.)])]
        for e in ev2:
            fr, nom = e[0], e[1]
            g = e[2] if len(e) > 2 else 1.
            pan = e[3] if len(e) > 3 else 0.
            v = e[4] if len(e) > 4 else 1.
            fic = M.son(nom, vu)
            if fic is None:
                manq.add(nom)
                continue
            d = _charge(fic, v)
            mx = M.COUPE.get(nom) or next((c for q, c in M.COUPE.items() if '/' in q and nom.startswith(q)), None)
            if mx:                                               # pas de traîne : le son s'éteint vite après son pic
                f0, f1 = int((_impact(fic) / v + mx) * SR), int(.18 * SR)
                if len(d) > f0 + f1:
                    d = d[:f0 + f1].copy()
                    d[f0:] *= np.linspace(1, 0, f1) ** 2
            o = max(0, int((fr / FPS - _impact(fic) / v) * SR))      # le pic du son tombe sur l'image du choc
            if o >= n:
                continue
            z = min(n, o + len(d))
            fx[o:z, 0] += d[:z - o] * g * (1 - max(0, pan))
            fx[o:z, 1] += d[:z - o] * g * (1 + min(0, pan))
        if manq:
            print('sons introuvables :', manq)
        # la musique s'efface un peu sous les gros coups
        env = np.abs(fx).max(1)
        k = int(.05 * SR)
        env = np.convolve(env, np.ones(k) / k, 'same')
        mix *= (1 - .38 * np.clip(env / .28, 0, 1))[:, None]
        mix += fx * .62
        for fr, fic, g in voix:
            d = _charge(fic, 1.)
            o = int(fr / FPS * SR)
            z = min(n, o + len(d))
            mix[o:z] += d[:z - o, None] * g
        mix = np.tanh(mix * M.sortie_gain) * .94
        import soundfile
        soundfile.write(sortie, mix, SR)

    GROUPES, COUCHES, COUPE, sortie_gain = {}, {}, {}, .82       # COUPE : durée maxi (s) gardée après le pic

    def son(M, nom, vu):
        """nom = groupe de bruitages (tour à tour) ou chemin relatif à assets/sfx."""
        if '/' in nom:
            p = os.path.join(RACINE, 'assets/sfx', nom + ('' if nom.endswith('.wav') else '.wav'))
            return p if os.path.exists(p) else None
        g = M.GROUPES.get(nom)
        if not g:
            return None
        i = vu.get(nom, 0)
        vu[nom] = i + 1
        return M.son(g[i % len(g)], vu)

    # ------------------------------------------------------------- rendu
    def rendu(M, H=1080, a=0, z=None, sortie=None, crf=17, voix=(), proc=4):
        z = z or M.nb
        out = os.path.join(RACINE, 'out/film3')
        tmp = os.path.join(out, f'_{M.nom}_{H}')
        os.makedirs(tmp, exist_ok=True)
        pas = 90
        T = [(H, i, min(z, i + pas), os.path.join(tmp, f'{i:06d}.mp4'), crf) for i in range(a, z, pas)]
        t0 = time.time()
        global _M
        _M = M
        with Pool(proc) as P:
            for k, _ in enumerate(P.imap_unordered(_troncon, T)):
                if k % 8 == 0:
                    print(f'{k + 1}/{len(T)} tronçons, {time.time() - t0:.0f} s', flush=True)
        li = os.path.join(tmp, 'liste.txt')
        open(li, 'w').write(''.join(f"file '{t[3]}'\n" for t in T))
        wav = os.path.join(tmp, 'son.wav')
        M.mixe(wav, voix)
        sortie = sortie or os.path.join(out, f'{M.nom}_{H}p.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', li, '-ss', f'{a / FPS:.4f}', '-i', wav,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-t', f'{(z - a) / FPS:.4f}',
                        '-movflags', '+faststart', sortie], check=True)
        print(sortie, f'{os.path.getsize(sortie) / 1e6:.0f} Mo', f'{time.time() - t0:.0f} s')

    def planche(M, a, z, pas, sortie, col=6, l=480):
        """Planche-contact (images a..z tous les `pas`)."""
        fr = list(range(a, z, pas))
        global _M
        _M = M
        with Pool(4) as P:
            ims = P.starmap(_vig, [(f, l) for f in fr], chunksize=4)
        h = ims[0].shape[0]
        lg = (len(ims) + col - 1) // col
        can = np.zeros((lg * h, col * l, 3), np.uint8)
        for i, im in enumerate(ims):
            can[i // col * h:i // col * h + h, i % col * l:i % col * l + l] = im
        cv2.imwrite(sortie, can, [1, 88])
        print(sortie, can.shape, len(fr))


_M = None


def _vig(f, l):
    im = _M.image(f, 540)
    im = cv2.resize(im, (l, l * 9 // 16), interpolation=cv2.INTER_AREA)
    p = _M.quel(f)
    cv2.putText(im, f'{f} {p["nom"]}+{f - p["a"]}', (4, 12), 0, .38, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(im, f'{f} {p["nom"]}+{f - p["a"]}', (4, 12), 0, .38, (255, 255, 255), 1, cv2.LINE_AA)
    return im


def _troncon(a):
    H, i0, i1, fic, crf = a
    W = H * 16 // 9
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p',
                          '-threads', '1', '-video_track_timescale', '15360', fic], stdin=subprocess.PIPE)
    for f in range(i0, i1):
        p.stdin.write(_M.image(f, H).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError(fic)
    return fic


_SONS, _IMP = {}, {}


def _impact(fic):
    """Instant (s) du pic du son, lu dans les catalogues de bruitages."""
    if not _IMP:
        for c in glob.glob(os.path.join(RACINE, 'assets/sfx/**/catalog.json'), recursive=True):
            for x in json.load(open(c)):
                if isinstance(x, dict) and x.get('impact_s'):
                    _IMP[x['fichier'].replace('.wav', '')] = x['impact_s']
    return min(.7, _IMP.get(os.path.relpath(fic, os.path.join(RACINE, 'assets/sfx')).replace('.wav', ''), 0.))


def _charge(fic, v):
    if (fic, v) not in _SONS:
        import soundfile
        d, sr = soundfile.read(fic, dtype='float32', always_2d=True)
        d = d.mean(1)
        r = sr / SR * v
        if abs(r - 1) > 1e-3:
            d = np.interp(np.arange(0, len(d), r), np.arange(len(d)), d).astype(np.float32)
        _SONS[(fic, v)] = d
    return _SONS[(fic, v)]


def principal(M, voix=()):
    a = sys.argv[1:] or ['aide']
    print(f'{M.nom} : {len(M.plans)} plans, {M.nb} images ({M.nb / FPS:.1f} s), {M.b} temps')
    if a[0] == 'planche':                    # planche debut fin pas sortie [col] [largeur]
        M.planche(int(a[1]), int(a[2]), int(a[3]), a[4], int(a[5]) if len(a) > 5 else 6, int(a[6]) if len(a) > 6 else 480)
    elif a[0] == 'png':                      # png dossier f1 f2 ...
        os.makedirs(a[1], exist_ok=True)      # cv2.imwrite ne dit rien si le dossier manque
        for f in a[2:]:
            fic = os.path.join(a[1], f'f{int(f):05d}.jpg')
            if not cv2.imwrite(fic, M.image(int(f)), [1, 92]):
                raise OSError(fic)
    elif a[0] == 'liste':
        for p in M.plans:
            print(p['a'], p['z'] - p['a'], f"t{p['b']:g}+{p['d']:g}", p['nom'])
    elif a[0] == 'rendu':                    # rendu [H] [debut] [fin] [sortie] [crf]
        M.rendu(int(a[1]) if len(a) > 1 else 1080, int(a[2]) if len(a) > 2 else 0,
                int(a[3]) if len(a) > 3 and int(a[3]) else None, a[4] if len(a) > 4 else None,
                int(a[5]) if len(a) > 5 else 17, voix)
