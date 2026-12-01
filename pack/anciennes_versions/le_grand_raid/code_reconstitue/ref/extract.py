# Pull the character voice clips out of his videos, removing the quiet music bed (spectral subtraction with a
# noise print taken just before each clip), fade the edges, save 48 kHz stereo WAVs.
import numpy as np, scipy.io.wavfile as wf, scipy.signal as ss, sys, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = '/home/claude/work/film30/audio/voices'
src = {'0605': wf.read('a0605_48.wav'), '0603': wf.read('a0603_48.wav')}
CL = [  # name, video, t0, t1, noise window (n0, n1)
    ('hanane_1', '0605', 1.86, 2.22, (1.50, 1.84)),
    ('erzo_1', '0605', 5.06, 5.48, (4.60, 5.02)),
    ('evan_1', '0605', 7.52, 7.88, (7.05, 7.48)),
    ('evan_2', '0605', 39.13, 39.52, (38.60, 39.10)),
    ('ink_1', '0605', 21.96, 22.72, (21.20, 21.80)),
    ('luna_1', '0605', 28.68, 29.06, (28.10, 28.62)),
    ('raven_1', '0605', 25.78, 26.65, (25.25, 25.74)),
    ('ashura_1', '0605', 36.36, 36.74, (35.80, 36.30)),
    ('darky_1', '0605', 46.22, 46.68, (45.60, 46.18)),
    ('darky_4', '0605', 44.32, 44.88, (43.70, 44.10)),
]
def stft(x): return ss.stft(x, 48000, nperseg=1024, noverlap=768)
res = []
fig, axs = plt.subplots(len(CL), 2, figsize=(14, 2.2 * len(CL)))
for i, (name, vid, t0, t1, (n0, n1)) in enumerate(CL):
    sr, x = src[vid]; x = x.astype(np.float32) / 32768
    seg = x[int(t0 * sr):int(t1 * sr)]; noi = x[int(n0 * sr):int(n1 * sr)]
    out = np.zeros_like(seg)
    for ch in range(2):
        f, t, S = stft(seg[:, ch]); _, _, N = stft(noi[:, ch])
        nmag = np.median(np.abs(N), axis=1, keepdims=True)
        mag = np.abs(S); ph = np.angle(S)
        clean = np.maximum(mag - 1.8 * nmag, 0.06 * mag)
        _, y = ss.istft(clean * np.exp(1j * ph), 48000, nperseg=1024, noverlap=768)
        out[:, ch] = y[:len(seg)]
    n = len(out); fade = int(0.012 * sr)
    w = np.ones(n); w[:fade] = np.linspace(0, 1, fade); w[-fade * 3:] = np.linspace(1, 0, fade * 3)
    out *= w[:, None]
    pk = np.abs(out).max(); out = out / pk * 0.89
    wf.write(f'{OUT}/{name}.wav', 48000, (out * 32767).astype(np.int16))
    res.append((name, round(n / sr, 2), round(float(20 * np.log10(pk)), 1)))
    for j, (sig, ttl) in enumerate(((seg[:, 0], 'raw'), (out[:, 0], 'clean'))):
        fq, tt, SS = ss.spectrogram(sig, sr, nperseg=512, noverlap=448)
        axs[i, j].pcolormesh(tt, fq, 10 * np.log10(SS + 1e-11), shading='auto', vmin=-115, vmax=-35); axs[i, j].set_ylim(0, 7000)
        axs[i, j].set_title(f'{name} {ttl}', fontsize=8)
plt.tight_layout(); plt.savefig('voices_check.png', dpi=55)
print(res)
