import sys, numpy as np, scipy.io.wavfile as wf, scipy.signal as ss
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f, out = sys.argv[1], sys.argv[2]; ts = [float(v) for v in sys.argv[3].split(',')]; w = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2
sr, x = wf.read(f); x = x.astype(np.float32) / 32768
n = len(ts); cols = 4; rows = (n + cols - 1) // cols
fig, axs = plt.subplots(rows, cols, figsize=(cols * 5, rows * 3.2))
for i, t in enumerate(ts):
    ax = axs.flat[i]; seg = x[int((t - 0.2) * sr):int((t - 0.2 + w) * sr)]
    fr, tt, S = ss.spectrogram(seg, sr, nperseg=512, noverlap=448)
    ax.pcolormesh(tt + t - 0.2, fr, 10 * np.log10(S + 1e-10), shading='auto', vmin=-110, vmax=-35); ax.set_ylim(0, 6000); ax.set_title(f't={t}')
for j in range(n, rows * cols): axs.flat[j].axis('off')
plt.tight_layout(); plt.savefig(out, dpi=60)
