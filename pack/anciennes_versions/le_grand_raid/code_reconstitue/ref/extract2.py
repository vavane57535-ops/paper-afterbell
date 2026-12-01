import numpy as np, scipy.io.wavfile as wf, scipy.signal as ss
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
OUT = '/home/claude/work/film30/audio/voices'
src = {'0605': wf.read('a0605_48.wav')[1].astype(np.float32) / 32768, '0603': wf.read('a0603_48.wav')[1].astype(np.float32) / 32768}
SR = 48000
# name, video, clip start, voiced [a, b] relative to start, noise window
CL = [
    ('hanane_1', '0605', 1.86, (0.0, 0.17), (1.50, 1.84)),
    ('erzo_1', '0605', 5.06, (0.02, 0.31), (4.60, 5.02)),
    ('evan_1', '0605', 7.52, (0.09, 0.30), (7.05, 7.48)),
    ('evan_2', '0605', 39.13, (0.03, 0.32), (38.60, 39.10)),
    ('ink_1', '0605', 21.96, (0.22, 0.68), (21.20, 21.80)),
    ('luna_1', '0605', 28.68, (0.0, 0.15), (28.10, 28.62)),
    ('luna_2', '0605', 22.72, (0.0, 0.36), (21.20, 21.80)),
    ('raven_1', '0605', 25.78, (0.0, 0.62), (25.25, 25.74)),
    ('ashura_1', '0605', 36.36, (0.05, 0.21), (35.80, 36.30)),
    ('darky_1', '0605', 46.22, (0.04, 0.37), (45.60, 46.18)),
    ('darky_4', '0605', 44.32, (0.05, 0.53), (43.70, 44.10)),
]
def proc(x, noise):
    f, t, S = ss.stft(x, SR, nperseg=1024, noverlap=768); _, _, N = ss.stft(noise, SR, nperseg=1024, noverlap=768)
    nm = np.median(np.abs(N), axis=1, keepdims=True)
    mag = np.abs(S)
    g = np.clip((mag - 2.4 * nm) / (mag + 1e-9), 0.04, 1)
    g = ss.medfilt2d(g.astype(np.float64), (3, 5))     # smooth the gain -> less "musical noise"
    _, y = ss.istft(S * g, SR, nperseg=1024, noverlap=768)
    return y[:len(x)]
fig, axs = plt.subplots(len(CL), 1, figsize=(8, 1.6 * len(CL)))
for i, (name, vid, t0, (a, b), (n0, n1)) in enumerate(CL):
    x = src[vid]
    tail = 0.06
    seg = x[int((t0 + a - 0.01) * SR):int((t0 + b + tail) * SR)]
    noi = x[int(n0 * SR):int(n1 * SR)]
    out = np.stack([proc(seg[:, c], noi[:, c]) for c in range(2)], 1)
    n = len(out); fi = int(0.008 * SR); fo = int(tail * SR)
    w = np.ones(n); w[:fi] = np.linspace(0, 1, fi); w[-fo:] = np.linspace(1, 0, fo) ** 2
    out *= w[:, None]
    rms = np.sqrt(np.mean(out[fi:-fo] ** 2)) + 1e-9
    out *= 10 ** (-17 / 20) / rms
    pk = np.abs(out).max()
    if pk > 0.9: out *= 0.9 / pk
    wf.write(f'{OUT}/{name}.wav', SR, (out * 32767).astype(np.int16))
    fq, tt, SS = ss.spectrogram(out[:, 0], SR, nperseg=512, noverlap=448)
    axs[i].pcolormesh(tt, fq, 10 * np.log10(SS + 1e-11), shading='auto', vmin=-110, vmax=-30); axs[i].set_ylim(0, 7000); axs[i].set_ylabel(name, fontsize=7)
plt.tight_layout(); plt.savefig('voices_check2.png', dpi=55)
print('ok')
