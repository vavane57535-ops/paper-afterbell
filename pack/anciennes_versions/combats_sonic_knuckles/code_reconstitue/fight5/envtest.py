import math, random, json
from sr import api
D = '/home/claude/work/fight5'
def ring(seed, X0, items, rmin, rmax, n, avoid=None):
    r = random.Random(seed); out = []
    for i in range(n):
        for _ in range(50):
            a = r.uniform(0, 2 * math.pi); rad = r.uniform(rmin, rmax)
            x, z = X0 + rad * math.cos(a), rad * math.sin(a)
            if avoid and avoid(x, z): continue
            break
        path, sc = r.choice(items)
        out.append({'path': D + '/' + path, 'x': round(x), 'z': round(z), 'scale': sc, 'flip': r.random() < 0.5})
    return out
X0 = 240
objs = ring(1, X0, [('c_spire_a.png', 1.0), ('c_spire_b.png', 1.2), ('c_spire_c.png', 1.0)], 420, 1500, 26, avoid=lambda x, z: z < 0 and abs(x - X0) < 700)
objs += ring(2, X0, [('c_rock_a.png', 1.0), ('c_rock_b.png', 1.0)], 150, 400, 18, avoid=lambda x, z: abs(z) < 60)
api({'cmd': 'project.open', 'args': {'path': '/home/claude/work/fight2/base3.srush'}})
C = [{'cmd': 'scene.set', 'args': {'frames': 200}},
     {'cmd': 'env.add', 'args': {'name': 'Canyon 3D', 'sky': D + '/c_sky.png', 'skyRow': 236, 'ground': D + '/c_ground.png', 'fog': '#c88070', 'fogNear': 500, 'fogFar': 2400, 'objects': objs}},
     {'cmd': 'actor.add', 'args': {'char': 'Sonic', 'anim': 'S Garde', 'x': 215, 'name': 'S'}},
     {'cmd': 'actor.add', 'args': {'char': 'Knuckles', 'anim': 'K Garde', 'x': 265, 'flip': True, 'name': 'K'}},
     {'cmd': 'camera.key', 'args': {'f': 0, 'x': 240, 'y': 190, 'zoom': 2.2, 'yaw': -60, 'height': 30, 'dist': 320, 'ease': 'linear'}},
     {'cmd': 'camera.key', 'args': {'f': 100, 'x': 240, 'y': 190, 'zoom': 2.2, 'yaw': 60, 'height': 30, 'dist': 320, 'ease': 'linear'}},
     {'cmd': 'camera.key', 'args': {'f': 120, 'x': 240, 'y': 175, 'zoom': 1.6, 'yaw': 0, 'height': 160, 'dist': 400}},
     {'cmd': 'camera.key', 'args': {'f': 140, 'x': 240, 'y': 200, 'zoom': 3.0, 'yaw': 20, 'height': 4, 'dist': 260}},
     {'cmd': 'camera.key', 'args': {'f': 160, 'x': 240, 'y': 190, 'zoom': 2.2, 'yaw': 150, 'height': 40, 'dist': 320}}]
for r in api(C): pass
api({'cmd': 'project.save', 'args': {'path': D + '/envtest.srush'}})
from PIL import Image
ims = []
for f in (0, 30, 50, 70, 100, 120, 140, 160):
    r = api({'cmd': 'render.frame', 'args': {'f': f, 'scale': 2, 'out': D + '/e_%d.png' % f}})
    ims.append(Image.open(r['path']).convert('RGB'))
W, H = ims[0].size
o = Image.new('RGB', (W * 2, H * 4))
for i, im in enumerate(ims): o.paste(im, ((i % 2) * W, (i // 2) * H))
o.save(D + '/envtest.png'); print(o.size)
