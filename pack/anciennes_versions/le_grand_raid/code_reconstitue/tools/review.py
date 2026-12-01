# Review sheet of a scene: one thumbnail per shot (or every N frames) with the subtitle active at that frame.
#   python3 review.py s02_general shots [start_index] [count]     python3 review.py s02_general every 60 [from] [to]
import json, sys, os
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from sr import api
FILM = '/home/claude/work/film30'
name, mode = sys.argv[1], sys.argv[2]
meta = json.load(open(f'{FILM}/scenes/{name}.json'))
P = json.load(open(f'{FILM}/scenes/{name}.srush'))
api({'cmd': 'project.open', 'args': {'path': f'{FILM}/scenes/{name}.srush'}})
if mode == 'shots':
    zk = P['scene']['camera']['keys']['x']
    starts = [0] + [k['f'] + 1 for k in zk if k['e'] == 'step']
    a = int(sys.argv[3]) if len(sys.argv) > 3 else 0; n = int(sys.argv[4]) if len(sys.argv) > 4 else 48
    nxt = starts[1:] + [meta['len']]
    frames = [min(s + max(3, (e - s) // 2), e - 1) for s, e in zip(starts, nxt)][a:a + n]
elif mode == 'every':
    step = int(sys.argv[3]); f0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0; f1 = int(sys.argv[5]) if len(sys.argv) > 5 else meta['len']
    frames = list(range(f0, f1, step))
else:
    frames = [int(x) for x in sys.argv[3].split(',')]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
TW, TH = 240, 135
cols = 8
rows = (len(frames) + cols - 1) // cols
g = Image.new('RGB', (cols * TW, rows * (TH + 28)), (16, 16, 22)); d = ImageDraw.Draw(g)
os.makedirs('/tmp/claude-0/rev', exist_ok=True)
for i, f in enumerate(frames):
    p = f'/tmp/claude-0/rev/{name}_{f}.png'
    api({'cmd': 'render.frame', 'args': {'f': f, 'scale': 1, 'out': p}})
    im = Image.open(p).convert('RGB').resize((TW, TH))
    x, y = (i % cols) * TW, (i // cols) * (TH + 28)
    g.paste(im, (x, y))
    s = [e for e in meta['subs'] if e['f0'] <= f < e['f1']]
    txt = (s[0]['who'] + ': ' + s[0]['text']) if s else ''
    d.text((x + 2, y + TH + 1), f'{f}', fill=(255, 220, 90), font=F)
    d.text((x + 36, y + TH + 1), txt[:34], fill=(220, 220, 230), font=F)
    d.text((x + 2, y + TH + 14), txt[34:72], fill=(220, 220, 230), font=F)
out = f'{FILM}/test/rev_{name}_{mode}_{frames[0]}.png'
g.save(out); print(out, len(frames), 'frames', g.size)
