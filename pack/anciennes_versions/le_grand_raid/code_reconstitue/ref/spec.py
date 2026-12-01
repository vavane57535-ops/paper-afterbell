import sys, numpy as np, scipy.io.wavfile as wf, scipy.signal as ss
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f, out = sys.argv[1], sys.argv[2]
t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; t1 = float(sys.argv[4]) if len(sys.argv) > 4 else None
sr, x = wf.read(f); x = x.astype(np.float32) / 32768
if t1 is None: t1 = len(x) / sr
x = x[int(t0 * sr):int(t1 * sr)]
fig, ax = plt.subplots(2, 1, figsize=(22, 7), sharex=True)
t = np.arange(len(x)) / sr + t0
ax[0].plot(t, x, lw=0.3); ax[0].set_ylim(-1, 1); ax[0].grid(alpha=.3)
fr, tt, S = ss.spectrogram(x, sr, nperseg=1024, noverlap=768)
ax[1].pcolormesh(tt + t0, fr, 10 * np.log10(S + 1e-10), shading='auto', vmin=-110, vmax=-30); ax[1].set_ylim(0, 8000)
ax[1].set_xticks(np.arange(np.floor(t0), t1, 0.5 if t1 - t0 < 20 else 2))
plt.tight_layout(); plt.savefig(out, dpi=70)
