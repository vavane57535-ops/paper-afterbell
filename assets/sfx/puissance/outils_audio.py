"""Outils de lecture / découpe pour la banque « puissance » (aucune génération de son).

Lecture via ffmpeg, détection d'événements sur l'enveloppe, découpe, enlèvement des silences, fondus 5/10 ms,
normalisation de crête. Repris et adapté de assets/sfx/combat/fabrication.py.
"""
import subprocess
import numpy as np
import librosa

SR = 48000
PEAK = 10 ** (-1 / 20)


def load(path):
    pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                         'stream=sample_rate,channels', '-of', 'csv=p=0', path], capture_output=True, text=True)
    sr, ch = [int(x) for x in pr.stdout.strip().split(',')[:2]]
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-acodec', 'pcm_f32le', '-'],
                         capture_output=True).stdout
    y = np.frombuffer(raw, dtype=np.float32).reshape(-1, ch).T.copy()
    return y, sr


def to48k(y, sr):
    if sr == SR:
        return y, sr
    return np.stack([librosa.resample(c.astype(np.float64), orig_sr=sr, target_sr=SR, res_type='soxr_vhq') for c in y]), SR


def envelope(mono, sr, win=0.005):
    n = max(1, int(sr * win))
    pad = np.pad(mono.astype(np.float64) ** 2, (n // 2, n - n // 2 - 1), mode='edge')
    c = np.cumsum(np.insert(pad, 0, 0))
    return 10 * np.log10((c[n:] - c[:-n]) / n + 1e-14)


def floor_of(env):
    gpk = env.max()
    nz = env[env > -120]
    return max(np.percentile(nz, 10) if len(nz) else -120, gpk - 65)


def split_events(mono, sr, min_gap=0.12, drop=40.0, rise=15.0, min_len=0.03, win=0.005):
    """Événements = zones où l'enveloppe dépasse le fond + rise dB (et pic global - 40 dB) ; fusion si écart < min_gap ;
    chaque événement va jusqu'à ce que l'enveloppe retombe. Renvoie des indices d'échantillons."""
    env = envelope(mono, sr, win)
    gpk = env.max()
    floor = floor_of(env)
    above = env > max(floor + rise, gpk - 40)
    ev, i, N = [], 0, len(env)
    while i < N:
        if not above[i]:
            i += 1
            continue
        s = i
        while i < N and above[i]:
            i += 1
        ev.append([s, i])
    merged = []
    for s, e in ev:
        if merged and (s - merged[-1][1]) / sr < min_gap:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    out = []
    for k, (s, e) in enumerate(merged):
        pk = env[s:e].max()
        stop = max(pk - drop, floor + 4, gpk - 62)
        nxt = merged[k + 1][0] if k + 1 < len(merged) else N
        j = e
        while j < nxt and env[j] > stop:
            j += 1
        b = s
        lim = max(0, s - int(0.02 * sr))
        while b > lim and env[b] > floor + 3:
            b -= 1
        if (j - b) / sr >= min_len:
            out.append((b, j))
    return out


def trim(y, sr, head_db=45, tail_db=55):
    """Enlève le silence de début (et la fin sous le bruit de fond)."""
    env = envelope(y.mean(axis=0), sr)
    pk, floor = env.max(), floor_of(env)
    on = np.nonzero(env > min(max(pk - head_db, floor + 8), pk - 6))[0]
    env50 = envelope(y.mean(axis=0), sr, win=0.05)
    pk50, floor50 = env50.max(), floor_of(env50)
    off = np.nonzero(env50 > min(max(pk50 - tail_db, floor50 + 6), pk50 - 6))[0]
    a = max(0, on[0] - int(0.005 * sr))
    b = min(y.shape[1], off[-1] + int(0.02 * sr))
    return y[:, a:b]


def fades(y, sr, fin=0.005, fout=0.010):
    y = y.copy()
    ni, no = min(int(fin * sr), y.shape[1] // 4), min(int(fout * sr), y.shape[1] // 4)
    if ni > 1:
        y[:, :ni] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, ni))
    if no > 1:
        y[:, -no:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, no))
    return y


def plateau_ratio(y):
    """Part d'échantillons collés à la crête (signe d'écrêtage dans la source)."""
    a = np.abs(y).max(axis=0)
    pk = a.max()
    if pk <= 0:
        return 0.0
    hot = a >= 0.995 * pk
    runs = np.diff(np.flatnonzero(np.diff(np.concatenate([[0], hot.astype(int), [0]]))))[::2]
    return float(sum(r for r in runs if r >= 3)) / a.size


def tonal_ratio(mono):
    """Part de l'énergie dans les 8 raies spectrales les plus fortes (proche de 1 = son quasi pur / synthétique)."""
    S = np.abs(librosa.stft(mono, n_fft=4096, hop_length=1024)) ** 2
    spec = S.mean(axis=1)
    tot = spec.sum() + 1e-20
    taken = np.zeros_like(spec, bool)
    e = 0.0
    n = 0
    for i in np.argsort(spec)[::-1]:
        if taken[max(0, i - 3):i + 4].any():
            continue
        lo, hi = max(0, i - 2), min(len(spec), i + 3)
        e += spec[lo:hi].sum()
        taken[lo:hi] = True
        n += 1
        if n >= 8:
            break
    return float(e / tot)


def harmonic_regularity(mono, sr):
    """Mesure grossière de « synthétique » : proportion de trames où le spectre a un peigne harmonique très régulier
    (pics à intervalles constants, très au-dessus du fond). Les sons naturels bruités restent bas."""
    S = np.abs(librosa.stft(mono, n_fft=4096, hop_length=2048))
    if S.shape[1] == 0:
        return 0.0
    hits = 0
    for t in range(S.shape[1]):
        col = S[:, t]
        if col.max() <= 0:
            continue
        db = 20 * np.log10(col / col.max() + 1e-9)
        peaks = np.flatnonzero((db[1:-1] > db[:-2]) & (db[1:-1] > db[2:]) & (db[1:-1] > -30)) + 1
        if len(peaks) >= 5:
            d = np.diff(peaks[:8])
            if d.std() < 0.08 * d.mean() and np.median(db) < -55:
                hits += 1
    return hits / S.shape[1]
