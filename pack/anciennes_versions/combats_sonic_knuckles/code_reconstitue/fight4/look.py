import sys
from sr import api
f0, f1, step = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
out = sys.argv[4] if len(sys.argv) > 4 else 'strip.png'
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 6
api({'cmd': 'project.open', 'args': {'path': '/home/claude/work/fight4/film4.srush'}})
r = api({'cmd': 'render.strip', 'args': {'from': f0, 'to': f1, 'step': step, 'cols': cols, 'scale': 1, 'out': '/home/claude/work/fight4/' + out}})
print(r.get('path'))
