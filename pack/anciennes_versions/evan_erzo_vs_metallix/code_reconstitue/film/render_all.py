"""Render chunks of the film. python3 render_all.py <worker_index> <n_workers> [crf]"""
import sys, os, time
sys.path.insert(0, '/home/claude/work/clash/film')
import rtool
wi, nw = int(sys.argv[1]), int(sys.argv[2])
crf = int(sys.argv[3]) if len(sys.argv) > 3 else 18
d = rtool.load('/home/claude/work/clash/out/film_render.pk')
dls = d['frames']
N = len(dls)
CH = 400
chunks = [(a, min(N, a + CH)) for a in range(0, N, CH)]
os.makedirs('/home/claude/work/clash/out/chunks', exist_ok=True)
for i, (a, b) in enumerate(chunks):
    if i % nw != wi: continue
    out = f'/home/claude/work/clash/out/chunks/c{i:03d}.mp4'
    if os.path.exists(out): continue
    t = time.time()
    spf = rtool.encode(dls, a, b, out, crf=crf)
    print(f'chunk {i} [{a},{b}) {spf:.3f} s/f  {time.time() - t:.0f}s', flush=True)
print('worker', wi, 'done', flush=True)
