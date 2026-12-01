# Base project v5: the sprites only (v3's re-identified animations), two 3D sets, real CC0 sounds.
import json, os, sys, math, random
from sr import api
D = os.path.dirname(os.path.abspath(__file__))
F2, SFX = '/home/claude/work/fight2', '/home/claude/work/sfx4'
src = open(F2 + '/base3.py').read()
head = src[:src.index("ER = json.load")].replace("from sr import api", "").replace("D = os.path.dirname(os.path.abspath(__file__))", "D = '%s'" % F2)
ns = {}
exec(head, ns)
SONIC, KNUX = ns['SONIC'], ns['KNUX']
F1 = ns['F1']
ER = json.load(open(F2 + '/energie.json'))
an = api({'cmd': 'sheet.analyze', 'args': {'path': F2 + '/energie.png', 'options': {'ignoreText': False}}})
def eidx(name):
    x, y, w, h = ER[name]
    hits = [s['i'] for s in an['sprites'] if x <= s['x'] + s['w'] / 2 <= x + w and y <= s['y'] + s['h'] / 2 <= y + h]
    if len(hits) != 1: raise KeyError(name + ' ' + str(hits))
    return hits[0]
DECOR = [('E Cratère', [eidx('cratere')], 1, 'loop', 'feet')] + [('E Roche %d' % k, [eidx('roche_%d' % k)], 1, 'loop', 'center') for k in range(5)]
def groups(lst): return [{'name': n, 'sprites': s} for n, s, _, _, _ in lst]
TITLE = 'Sonic vs Knuckles — Le vrai combat'
api([{'cmd': 'project.new', 'args': {'name': TITLE, 'seconds': 45}},
     {'cmd': 'sheet.import', 'args': {'path': F1 + '/sonic.png', 'name': 'Sonic', 'groups': groups(SONIC), 'fps': 12, 'align': 'auto'}},
     {'cmd': 'sheet.import', 'args': {'path': F2 + '/kn3.png', 'name': 'Knuckles', 'options': {'gap': 0}, 'groups': groups(KNUX), 'fps': 12, 'align': 'auto'}},
     {'cmd': 'sheet.import', 'args': {'path': F2 + '/energie.png', 'name': 'Décor', 'options': {'ignoreText': False}, 'groups': groups(DECOR), 'fps': 1, 'align': 'feet'}},
     {'cmd': 'char.update', 'args': {'char': 'Knuckles', 'facesLeft': True}}])
C = []
for ch, lst in (('Sonic', SONIC), ('Knuckles', KNUX), ('Décor', DECOR)):
    for n, s, fps, loop, al in lst:
        C.append({'cmd': 'anim.update', 'args': {'char': ch, 'anim': n, 'fps': fps, 'loop': loop}})
        if al != 'auto': C.append({'cmd': 'anim.align', 'args': {'char': ch, 'anim': n, 'mode': al}})
api(C)
for n in ('S Course', 'S Sonne'):
    api({'cmd': 'anim.transform', 'args': {'char': 'Sonic', 'anim': n, 'op': 'flipX'}})

# ---- 3D sets ----
def ring(seed, X0, items, rmin, rmax, n, avoid=None):
    r = random.Random(seed); out = []
    for i in range(n):
        for _ in range(80):
            a = r.uniform(0, 2 * math.pi); rad = r.uniform(rmin, rmax)
            x, z = X0 + rad * math.cos(a), rad * math.sin(a)
            if not (avoid and avoid(x, z)): break
        path, sc = r.choice(items)
        out.append({'path': D + '/' + path, 'x': round(x), 'z': round(z), 'scale': sc, 'flip': r.random() < 0.5})
    return out
XC, XR = 300, 6000      # centres of the canyon and ruins arenas
canyon = ring(1, XC, [('c_spire_a.png', 1.0), ('c_spire_b.png', 1.2), ('c_spire_c.png', 1.0)], 450, 1600, 34, avoid=lambda x, z: z < 120 and abs(x - XC) < 900)
canyon += ring(2, XC, [('c_rock_a.png', 1.0), ('c_rock_b.png', 1.0)], 140, 420, 22, avoid=lambda x, z: abs(z) < 70)
ruins = ring(3, XR, [('r_col_a.png', 1.0), ('r_col_b.png', 1.0), ('r_col_c.png', 1.0)], 260, 900, 26, avoid=lambda x, z: z < 120 and abs(x - XR) < 700)
ruins += ring(4, XR, [('r_wall_a.png', 1.0), ('r_wall_b.png', 1.0)], 500, 1300, 12, avoid=lambda x, z: z < 200 and abs(x - XR) < 900)
ruins += ring(5, XR, [('r_torch.png', 1.0)], 180, 320, 8, avoid=lambda x, z: abs(z) < 90)
api({'cmd': 'env.add', 'args': {'name': 'Canyon', 'sky': D + '/c_sky.png', 'skyRow': 236, 'ground': D + '/c_ground.png', 'fog': '#c88070', 'fogNear': 520, 'fogFar': 2600, 'objects': canyon}})
api({'cmd': 'env.add', 'args': {'name': 'Ruines', 'sky': D + '/r_sky.png', 'skyRow': 236, 'ground': D + '/r_ground.png', 'fog': '#3a3a66', 'fogNear': 420, 'fogFar': 2000, 'objects': ruins}})
C = [{'cmd': 'scene.set', 'args': {'bg': '#14102a', 'frames': 1300, 'name': TITLE}}]
for fn in sorted(os.listdir(SFX)):
    if fn.endswith('.wav'): C.append({'cmd': 'audio.add', 'args': {'path': SFX + '/' + fn, 'f': 0, 'volume': 1}})
api(C)
api({'cmd': 'project.save', 'args': {'path': D + '/base5.srush'}})
print(json.dumps([(c['name'], len(c['anims'])) for c in api({'cmd': 'char.list'})], ensure_ascii=False))
