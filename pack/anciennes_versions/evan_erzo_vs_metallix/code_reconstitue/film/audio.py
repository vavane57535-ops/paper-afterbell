"""Mix the soundtrack: music + event-driven SFX (real recordings only). python3 audio.py film.pk out.wav [dur_s]"""
import sys, os, pickle, math
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, butter, sosfilt

SR = 48000
ROOTS = {'sfx4': '/home/claude/work/sfx4/%s.wav', 'f30': '/home/claude/work/film30/audio/sfx/%s.wav', 'v': '/home/claude/work/film30/audio/voices/%s.wav',
         'vd': '/home/claude/work/film30/audio/voices_dl/%s.wav', 'fa': '/home/claude/work/fight/assets/sfx/%s.ogg', 'x': '/home/claude/work/clash/audio/extra/%s.wav'}
MUSIC = '/home/claude/work/clash/audio/music.wav'
_C = {}
USED = set()


def path_of(name):
    pre, base = name.split('/', 1)
    return ROOTS[pre] % base


def load(name, rate=1.0):
    key = (name, round(rate, 3))
    a = _C.get(key)
    if a is not None: return a
    p = path_of(name)
    x, sr = sf.read(p, dtype='float32', always_2d=True)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    elif x.shape[1] > 2: x = x[:, :2]
    eff = sr * rate            # playing faster = treating the file as a higher sample rate
    if abs(eff - SR) > 1:
        g = math.gcd(int(round(eff)), SR)
        up, down = SR // g, int(round(eff)) // g
        if up > 2000 or down > 2000:
            up, down = int(round(SR / eff * 441)), 441
        x = resample_poly(x, up, down, axis=0).astype(np.float32)
    _C[key] = x
    USED.add(name)
    return x


def mix(events, n_samples, music_gain=0.80, sfx_gain=1.0, duck=0.45):
    bus = np.zeros((n_samples, 2), np.float32)
    for e in events:
        try:
            x = load(e['name'], e.get('rate', 1.0))
        except Exception as ex:
            print('  !! missing sound', e['name'], ex); continue
        st = int(e.get('start', 0.0) * SR)
        if st: x = x[st:]
        if 'dur' in e: x = x[:int(e['dur'] * SR)]
        x = x.copy()
        n = len(x)
        fi = int(e.get('fi', 0.0) * SR); fo = int(e.get('fo', 0.0) * SR)
        if fi > 0: x[:min(fi, n)] *= np.linspace(0, 1, min(fi, n), dtype=np.float32)[:, None]
        if fo > 0: x[max(0, n - fo):] *= np.linspace(1, 0, min(fo, n), dtype=np.float32)[:, None]
        elif n > 400: x[-400:] *= np.linspace(1, 0, 400, dtype=np.float32)[:, None]
        pan = e.get('pan', 0.0); v = e.get('vol', 1.0)
        th = (pan + 1) * math.pi / 4
        gl, gr = math.cos(th) * 1.414 * v, math.sin(th) * 1.414 * v
        s0 = int(round(e['f'] / 30.0 * SR))
        if s0 >= n_samples: continue
        m = min(n, n_samples - s0)
        mono = x[:m].mean(1)
        bus[s0:s0 + m, 0] += mono * gl * 0.5 + x[:m, 0] * gl * 0.5
        bus[s0:s0 + m, 1] += mono * gr * 0.5 + x[:m, 1] * gr * 0.5
    bus *= sfx_gain
    mus, sr = sf.read(MUSIC, dtype='float32', always_2d=True)
    assert sr == SR
    if len(mus) < n_samples: mus = np.vstack([mus, np.zeros((n_samples - len(mus), 2), np.float32)])
    mus = mus[:n_samples].copy()
    # side-chain: duck the music under the effects bus
    env = np.abs(bus).max(1)
    win = int(0.012 * SR)
    env = np.maximum.reduceat(np.pad(env, (0, (-len(env)) % win)), np.arange(0, len(env) + (-len(env)) % win, win))
    # attack/release smoothing on the block envelope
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
    return limit(y), bus


def limit(y, ceil=0.89, look=0.005, rel=0.15):
    """look-ahead peak limiter"""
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


if __name__ == '__main__':
    pk, outp = sys.argv[1], sys.argv[2]
    d = pickle.load(open(pk, 'rb'))
    dur = float(sys.argv[3]) if len(sys.argv) > 3 else d['n'] / 30.0
    n = int(round(dur * SR))
    y, bus = mix(d['audio'], n)
    sf.write(outp, y, SR, subtype='PCM_16')
    def db(v): return 20 * math.log10(max(v, 1e-9))
    print(f'events {len(d["audio"])}  dur {dur:.2f}s  peak {db(np.abs(y).max()):.2f} dB  rms {db(np.sqrt((y ** 2).mean())):.2f} dB  sfx bus peak {db(np.abs(bus).max()):.2f} dB rms {db(np.sqrt((bus ** 2).mean())):.2f} dB')
    print('sounds used:', len(USED))
    with open(os.path.splitext(outp)[0] + '_used.txt', 'w') as fh:
        fh.write('\n'.join(sorted(USED)))
