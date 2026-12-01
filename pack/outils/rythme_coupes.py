"""rythme_coupes.py <video> [seuil] -> nombre de changements brusques (coupes + flashs), par minute, longueur moyenne/médiane des plans"""
import sys, subprocess, re, statistics
v = sys.argv[1]; th = float(sys.argv[2]) if len(sys.argv) > 2 else 0.30
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
r = subprocess.run(['ffmpeg', '-v', 'info', '-i', v, '-an', '-vf', f"scale=192:-2,select='gt(scene\\,{th})',showinfo", '-f', 'null', '-'], capture_output=True, text=True)
ts = [float(x) for x in re.findall(r'pts_time:([0-9.]+)', r.stderr)]
ts = [t for i, t in enumerate(ts) if i == 0 or t - ts[i - 1] > 0.15]   # merge flashes counted twice
shots = [b - a for a, b in zip([0] + ts, ts + [dur])]
print(f'{v.split("/")[-1]}: {dur:.1f} s, {len(ts)} coupes, {len(ts) / dur * 60:.1f} coupes/min, plan moyen {statistics.mean(shots):.2f} s, médian {statistics.median(shots):.2f} s')
