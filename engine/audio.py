"""Mixage de la bande son : musique + bruitages + petites voix, placés par les évènements audio du Director.
Uniquement de vrais enregistrements (aucun son synthétisé).

Chaque évènement (créé par D.sfx / S.snd / S.blip pendant la construction de la scène) :
    dict(f=<image>, name=<nom>, vol, pan, rate, [dur, fi, fo, start])   (secondes pour dur/fi/fo/start)
Il commence à l'échantillon round(f / 30 * 48000) : le son est donc calé à l'image près sur l'action.

Résolution d'un nom (fonction resolve) :
  1. chemin de fichier existant (absolu ou relatif à la racine du dépôt)
  2. 'voix/<fichier>'        -> pack/references/son/petites_voix/<fichier>.wav
  3. '<catégorie>/<fichier>' -> assets/sfx/<catégorie>/<fichier>.(wav|flac|ogg|mp3)
  4. nom de groupe (ex. 'hit_m', 'whoosh_s') -> GROUPS[nom] (rempli par la scène) ; sinon dossier assets/sfx/<nom>/ ;
     sinon entrées des assets/sfx/*/catalog.json dont 'groupe'/'tags' contient le nom. Le fichier est choisi en alternance
     (selon l'évènement) pour varier.
  5. nom nu -> premier assets/sfx/**/<nom>.*
Un son introuvable est signalé et ignoré (le reste du mixage se fait).

Mixage : bus des effets (panoramique à puissance constante) ; la musique est baissée sous les effets et les voix
(side-chain, attaque immédiate, relâchement 220 ms) ; normalisation de sonie facultative (LUFS, pyloudnorm) ; limiteur
à anticipation (plafond -1 dBFS par défaut).

CLI : python3 -I engine/audio.py <film.pk> <sortie.wav> [--music fichier] [--music-start s] [--lufs -15] [--dur s]
"""
import sys, os, json, math, glob, pickle, zlib
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

if __package__ in (None, ''):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from engine import paths
else:
    from . import paths

SR = 48000
FPS = 30
EXT = ('.wav', '.flac', '.ogg', '.mp3')
RAW = os.sep + '_raw' + os.sep      # assets/sfx/_raw = téléchargements non triés : ignorés
GROUPS = {}          # nom de groupe -> [noms] (prioritaire)
_C = {}
USED = set()
MISSING = set()
_CATIDX = None


def _sfx_catalogs():
    """index tolérant des assets/sfx/*/catalog.json : groupe/tag -> [chemins]"""
    global _CATIDX
    if _CATIDX is not None: return _CATIDX
    idx = {}
    for cj in glob.glob(os.path.join(paths.SFX, '*', 'catalog.json')):
        d0 = os.path.dirname(cj)
        try:
            data = json.load(open(cj, encoding='utf-8'))
        except Exception:
            continue
        items = data if isinstance(data, list) else next((data[k] for k in ('sons', 'files', 'fichiers', 'items', 'entries') if isinstance(data, dict) and isinstance(data.get(k), list)), [])
        for it in items:
            if not isinstance(it, dict): continue
            fn = it.get('fichier') or it.get('file') or it.get('nom') or it.get('name')
            if not fn: continue
            pth = fn if os.path.isabs(fn) else os.path.join(d0, fn)
            if not os.path.splitext(pth)[1]:
                pth = next((pth + e for e in EXT if os.path.exists(pth + e)), pth)
            if not os.path.exists(pth): continue
            tags = []
            for k in ('groupe', 'group', 'groupes', 'tags', 'usage', 'categorie'):
                v = it.get(k)
                if isinstance(v, str): tags += [t.strip() for t in v.replace(';', ',').split(',')]
                elif isinstance(v, list): tags += [str(t) for t in v]
            for t in tags:
                if t: idx.setdefault(t, []).append(pth)
    _CATIDX = idx
    return idx


def _with_ext(base):
    if os.path.splitext(base)[1].lower() in EXT and os.path.exists(base): return base
    for e in EXT:
        if os.path.exists(base + e): return base + e
    return None


def resolve(name, idx=0):
    """nom d'évènement -> chemin de fichier (ou None)"""
    if not name: return None
    for cand in (name, os.path.join(paths.ROOT, name)):
        if os.path.isfile(cand): return cand
    if name.startswith('voix/'):
        return _with_ext(os.path.join(paths.VOICES, name[5:]))
    if '/' in name:
        p = _with_ext(os.path.join(paths.SFX, name))
        if p: return p
    g = GROUPS.get(name)
    if g:
        return resolve(g[idx % len(g)], 0)
    d = os.path.join(paths.SFX, name)
    if os.path.isdir(d) and not name.startswith('_'):
        fs = sorted(f for f in glob.glob(os.path.join(d, '*')) if os.path.splitext(f)[1].lower() in EXT)
        if fs: return fs[idx % len(fs)]
    c = _sfx_catalogs().get(name)
    if c: return c[idx % len(c)]
    hits = sorted(glob.glob(os.path.join(paths.SFX, '**', os.path.basename(name) + '.*'), recursive=True))
    hits = [h for h in hits if os.path.splitext(h)[1].lower() in EXT and RAW not in h]   # jamais les téléchargements bruts
    return hits[0] if hits else None


def load(path, rate=1.0):
    key = (path, round(rate, 3))
    a = _C.get(key)
    if a is not None: return a
    x, sr = sf.read(path, dtype='float32', always_2d=True)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    elif x.shape[1] > 2: x = x[:, :2]
    eff = sr * rate            # jouer plus vite = considérer le fichier à une fréquence plus haute
    if abs(eff - SR) > 1:
        g = math.gcd(int(round(eff)), SR)
        up, down = SR // g, int(round(eff)) // g
        if up > 2000 or down > 2000:
            up, down = int(round(SR / eff * 441)), 441
        x = resample_poly(x, up, down, axis=0).astype(np.float32)
    _C[key] = x
    return x


def load_music(path, start=0.0, n_samples=None):
    x = load(path)
    s0 = int(round(start * SR))
    if s0 < 0: x = np.vstack([np.zeros((-s0, 2), np.float32), x]); s0 = 0
    x = x[s0:]
    if n_samples is not None:
        if len(x) < n_samples: x = np.vstack([x, np.zeros((n_samples - len(x), 2), np.float32)])
        x = x[:n_samples]
    return x.copy()


def mix(events, n_samples, music=None, music_start=0.0, music_gain=0.80, sfx_gain=1.0, duck=0.45, lufs=None, ceil=0.89):
    """-> (stéréo float32 mixé et limité, bus des effets seul)"""
    bus = np.zeros((n_samples, 2), np.float32)
    for k, e in enumerate(events):
        idx = zlib.crc32(f"{e['name']}:{e['f']}".encode()) % 9973      # alternance déterministe dans un groupe
        p = resolve(e['name'], idx)
        if p is None:
            if e['name'] not in MISSING: print('  !! son introuvable :', e['name'])
            MISSING.add(e['name']); continue
        try:
            x = load(p, e.get('rate', 1.0))
        except Exception as ex:
            print('  !! son illisible :', p, ex); continue
        USED.add(os.path.relpath(p, paths.ROOT))
        st = int(e.get('start', 0.0) * SR)
        if st: x = x[st:]
        if 'dur' in e: x = x[:int(e['dur'] * SR)]
        x = x.copy()
        n = len(x)
        if n == 0: continue
        fi = int(e.get('fi', 0.0) * SR); fo = int(e.get('fo', 0.0) * SR)
        if fi > 0: x[:min(fi, n)] *= np.linspace(0, 1, min(fi, n), dtype=np.float32)[:, None]
        if fo > 0: x[max(0, n - fo):] *= np.linspace(1, 0, min(fo, n), dtype=np.float32)[:, None]
        elif n > 400: x[-400:] *= np.linspace(1, 0, 400, dtype=np.float32)[:, None]
        pan = e.get('pan', 0.0); v = e.get('vol', 1.0)
        th = (pan + 1) * math.pi / 4
        gl, gr = math.cos(th) * 1.414 * v, math.sin(th) * 1.414 * v
        s0 = int(round(e['f'] / float(FPS) * SR))
        if s0 >= n_samples or s0 < 0: continue
        m = min(n, n_samples - s0)
        mono = x[:m].mean(1)
        bus[s0:s0 + m, 0] += mono * gl * 0.5 + x[:m, 0] * gl * 0.5
        bus[s0:s0 + m, 1] += mono * gr * 0.5 + x[:m, 1] * gr * 0.5
    bus *= sfx_gain
    if music:
        mus = load_music(music, music_start, n_samples)
        # side-chain : la musique baisse sous les effets et les voix
        env = np.abs(bus).max(1)
        win = int(0.012 * SR)
        pad = (-len(env)) % win
        env = np.maximum.reduceat(np.pad(env, (0, pad)), np.arange(0, len(env) + pad, win))
        out = np.zeros_like(env); a = 0.0
        rel = math.exp(-win / (0.22 * SR))
        for i, v in enumerate(env):
            a = v if v > a else a * rel + v * (1 - rel)
            out[i] = a
        g = 1.0 - duck * np.clip(out / 0.5, 0, 1)
        g = np.repeat(g, win)[:n_samples]
        k = int(0.004 * SR)
        g = np.convolve(g, np.ones(k) / k, mode='same').astype(np.float32)
        y = mus * (music_gain * g)[:, None] + bus
    else:
        y = bus.copy()
    if lufs is not None:
        y = loudness_normalize(y, lufs)
    return limit(y, ceil=ceil), bus


def loudness_normalize(y, target=-15.0):
    try:
        import pyloudnorm as pyln
    except Exception:
        print('  (pyloudnorm absent : pas de normalisation)'); return y
    if len(y) < SR // 2 or np.abs(y).max() < 1e-6: return y
    meter = pyln.Meter(SR)
    L = meter.integrated_loudness(y.astype(np.float64))
    if not np.isfinite(L): return y
    return (y * (10 ** ((target - L) / 20.0))).astype(np.float32)


def limit(y, ceil=0.89, look=0.005, rel=0.15):
    """limiteur à anticipation (crête)"""
    from scipy.ndimage import maximum_filter1d
    pk = np.abs(y).max(1)
    L = int(look * SR)
    pm = maximum_filter1d(pk, size=2 * L + 1, mode='nearest')
    need = np.minimum(1.0, ceil / np.maximum(pm, 1e-9))
    dec = 32
    m = len(need) // dec * dec
    nd = need[:m].reshape(-1, dec).min(1)
    gd = np.empty_like(nd); a = 1.0
    rr = math.exp(-dec / (rel * SR))
    for i, v in enumerate(nd):
        a = 1 - (1 - a) * rr
        if v < a: a = v
        gd[i] = a
    g = np.repeat(gd, dec)
    if len(g) < len(need): g = np.concatenate([g, np.full(len(need) - len(g), gd[-1] if len(gd) else 1.0)])
    k = max(1, L // 2)
    g = np.convolve(g, np.ones(k) / k, mode='same')
    out = y * g[:, None].astype(np.float32)
    return np.clip(out, -ceil - 0.03, ceil + 0.03)


def report(y, bus=None):
    def db(v): return 20 * math.log10(max(float(v), 1e-9))
    s = f'crête {db(np.abs(y).max()):.2f} dBFS  rms {db(np.sqrt((y ** 2).mean())):.2f} dB'
    try:
        import pyloudnorm as pyln
        s += f'  sonie {pyln.Meter(SR).integrated_loudness(y.astype(np.float64)):.1f} LUFS'
    except Exception:
        pass
    if bus is not None: s += f'  | bus effets crête {db(np.abs(bus).max()):.2f} dBFS'
    return s


def mix_film(pk_path, out_wav, music=None, music_start=0.0, lufs=None, dur=None, **kw):
    d = pickle.load(open(pk_path, 'rb'))
    dur = dur if dur is not None else d['n'] / float(FPS)
    n = int(round(dur * SR))
    y, bus = mix(d['audio'], n, music=music, music_start=music_start, lufs=lufs, **kw)
    sf.write(out_wav, y, SR, subtype='PCM_16')
    print(f'audio : {len(d["audio"])} évènements, {dur:.2f} s, {report(y, bus)}, {len(USED)} fichiers, {len(MISSING)} introuvables')
    with open(os.path.splitext(out_wav)[0] + '_sons.txt', 'w') as fh:
        fh.write('# sons utilisés (à reporter dans CREDITS-SONS.txt)\n' + '\n'.join(sorted(USED)) + '\n')
        if MISSING: fh.write('# introuvables\n' + '\n'.join(sorted(MISSING)) + '\n')
    return out_wav


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('pk'); ap.add_argument('out')
    ap.add_argument('--music'); ap.add_argument('--music-start', type=float, default=0.0)
    ap.add_argument('--lufs', type=float); ap.add_argument('--dur', type=float)
    a = ap.parse_args()
    mix_film(a.pk, a.out, a.music, a.music_start, a.lufs, a.dur)
