import sys
from sr import api
from PIL import Image
fs = [int(x) for x in sys.argv[1].split(',')]
out = sys.argv[2] if len(sys.argv) > 2 else 'frames.png'
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 3
if not (len(sys.argv) > 4 and sys.argv[4] == 'noopen'):
    api({'cmd': 'project.open', 'args': {'path': '/home/claude/work/fight4/film4.srush'}})
ims = []
for f in fs:
    r = api({'cmd': 'render.frame', 'args': {'f': f, 'scale': 2, 'out': '/tmp/fr_%d.png' % f}})
    ims.append(Image.open(r['path']).convert('RGB'))
W, H = ims[0].size
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (W * cols, H * rows))
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * W, (i // cols) * H))
sheet.save('/home/claude/work/fight4/' + out); print(sheet.size)
