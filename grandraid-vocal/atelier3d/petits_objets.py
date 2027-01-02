"""Petits objets qui volent autour des persos (cœurs, pétales, gemmes, couronne…), vus sous 24 angles : petits_objets.py DOSSIER part/parts [nom…]"""
import sys, os, math, random, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import bpy
from mathutils import Matrix
from rend import Studio
from cadres import mat, objet, coeur, cristal, boule, cylindre, moulure, rondin, rond, boite, LUEURS, PI
TAILLES = dict(couronne=(168, 120), aureole=(168, 76)); N = 24
def epais(nom, P, m, e=.16, arr=.05, sub=1):
    o = objet(nom, [(0, 0, sum(p[1] for p in P) / len(P))] + [(x, 0, z) for x, z in P], [(0, 1 + i, 1 + (i + 1) % len(P)) for i in range(len(P))], m); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = e; q.offset = 0; b = o.modifiers.new('b', 'BEVEL'); b.width = arr; b.segments = 4; b.limit_method = 'ANGLE'; b.angle_limit = .9; return o
def etoile(k=5, r=.9, c=.45): return [((r if i % 2 == 0 else c) * math.sin(i * PI / k), (r if i % 2 == 0 else c) * math.cos(i * PI / k)) for i in range(2 * k)]
def f_coeur(): epais('c', [tuple(p) for p in coeur(.052, .08, 60)], mat('m', '#ff3d6e', .2, 0, 1., lueur=('#ff2050', .25, .25)), .42, .16)
def f_etoile(): epais('e', etoile(), mat('m', '#ffd02e', .25, .3, 1., lueur=('#ffb300', .35, .35)), .3, .09)
def f_petale():
    m = mat('m', '#ffb0d0', .5, lueur=('#ff8fbd', .2, .2)); V = []
    for i in range(11):
        u = i / 10; w = .52 * math.sin(PI * min(1, u * .92 + .04)) ** .7
        for j in range(7): t = (j - 3) / 3; V.append((w * t, .3 * (t * t) * w - .35 * (u - .5) ** 2, -.8 + 1.6 * u - (.16 if i == 10 and j == 3 else 0)))
    objet('p', V, [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(10) for j in range(6)], m)
def f_feuille():
    m = mat('m', '#e07a24', .55, tache=('#c0392b', 2, .5, .2), lueur=('#ff7a20', .1, .1)); V = []
    for i in range(13):
        u = i / 12; w = .42 * math.sin(PI * u ** .8)
        for j in range(5): t = (j - 2) / 2; V.append((w * t, .22 * abs(t) * w + .25 * (u - .5) ** 2, -.85 + 1.7 * u))
    objet('p', V, [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(12) for j in range(4)], m)
def f_note():
    m = mat('m', '#8f6bff', .2, .1, 1., lueur=('#7a4dff', .4, .4)); boule('n', (-.5, 0, -.58), .28, m, e=(1.15, .7, .85)); boule('n', (.42, 0, -.42), .28, m, e=(1.15, .7, .85)); boite('q', (-.24, 0, .1), (.09, .1, 1.3), m, .03); boite('q', (.68, 0, .26), (.09, .1, 1.3), m, .03); boite('b', (.22, 0, .78), (1.02, .12, .22), m, .04, -10)
def f_bulle():
    o = boule('b', (0, 0, 0), .86, mat('m', '#dff6ff', .03, 0, 1., alpha=.16, lueur=('#a8ecff', .18, .18)), 40); moulure('t', rond(.84, cz=0), rondin(.035, 0, 0), mat('t', '#c9f2ff', .1, alpha=.7, lueur=('#a8ecff', .5, .5))); boule('r', (-.36, -.6, .42), .13, mat('r', '#ffffff', .1, lueur=('#ffffff', 2, 2)), e=(1.3, .5, .8))
def f_flocon():
    m = mat('m', '#eaf8ff', .15, 0, 1., lueur=('#bfe9ff', .6, .6))
    for k in range(6):
        M = Matrix.Rotation(k * PI / 3, 4, 'Y')
        for p, t, r in (((0, 0, .45), (.1, .12, .9), 0), ((.16, 0, .62), (.07, .1, .36), 45), ((-.16, 0, .62), (.07, .1, .36), -45), ((.1, 0, .34), (.06, .1, .24), 45), ((-.1, 0, .34), (.06, .1, .24), -45)): o = boite('b', (0, 0, 0), t, m, .02); o.matrix_world = M @ Matrix.Translation(p) @ Matrix.Rotation(math.radians(r), 4, 'Y')
def f_anneau(): moulure('a', rond(.68, cz=0), rondin(.2, 0, 0, 24), mat('m', '#ffc224', .12, 1., lueur=('#ffb000', .12, .12)))
def f_gemme():
    m = mat('m', '#f4f4fa', .07, .8, 1., lueur=('#ffffff', .2, .2)); k = 8; V = [(0, 0, -.9)] + [(.78 * math.cos(2 * PI * i / k), .78 * math.sin(2 * PI * i / k), .22) for i in range(k)] + [(.46 * math.cos(2 * PI * (i + .5) / k), .46 * math.sin(2 * PI * (i + .5) / k), .6) for i in range(k)]
    objet('g', V, [(0, 1 + (i + 1) % k, 1 + i) for i in range(k)] + [(1 + i, 1 + (i + 1) % k, 1 + k + i) for i in range(k)] + [(1 + (i + 1) % k, 1 + k + (i + 1) % k, 1 + k + i) for i in range(k)] + [tuple(1 + k + i for i in range(k))], m, False)
def f_fleur():
    m = mat('m', '#ffffff', .45, lueur=('#ffffff', .1, .1)); [boule('p', (0, 0, 0), 1, m, 10).__setattr__('matrix_world', Matrix.Rotation(k * 2 * PI / 6, 4, 'Y') @ Matrix.Translation((0, 0, .52)) @ Matrix.Rotation(.3, 4, 'X') @ Matrix.Diagonal((.3, .08, .44, 1))) for k in range(6)]; boule('c', (0, -.08, 0), .24, mat('c', '#ffcf2e', .5, lueur=('#ffb000', .2, .2)))
def f_couronne():
    m = mat('m', '#ffc22e', .17, 1., relief=('bruit', 9, .05)); n = 120; t = np.arange(n) / n * 2 * PI; V = []
    for r, f in ((.95, lambda a: -.4), (1.0, lambda a: -.12), (1.08, lambda a: .08 + .5 * abs(math.cos(a * 2.5)) ** 2.5), (1.03, lambda a: .08 + .5 * abs(math.cos(a * 2.5)) ** 2.5), (.95, lambda a: -.12), (.9, lambda a: -.4)): V += [(r * math.cos(a), r * math.sin(a), f(a)) for a in t]
    objet('c', V, [(j * n + i, j * n + (i + 1) % n, ((j + 1) % 6) * n + (i + 1) % n, ((j + 1) % 6) * n + i) for j in range(6) for i in range(n)], m); r = [mat('r', '#ff1f4a', .05, 0, 1., lueur=('#ff1040', .5, .5)), mat('b', '#1f8bff', .05, 0, 1., lueur=('#1060ff', .5, .5))]; p = mat('p', '#fff6e6', .1, 0, 1.)
    for k in range(5): a = k * 2 * PI / 5; boule('p', (1.08 * math.cos(a), 1.08 * math.sin(a), .64), .09, p); b = a + PI / 5; boule('r', (1.0 * math.cos(b), 1.0 * math.sin(b), -.2), .11, r[k % 2])
    moulure_h = [(.99, -.42), (1.03, -.36), (.99, -.3)]
    for z in (-.38, -.06):
        bpy.ops.mesh.primitive_torus_add(major_radius=.985, minor_radius=.045, major_segments=100, minor_segments=14, location=(0, 0, z)); o = bpy.context.object; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
def f_aureole(): bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=.1, major_segments=120, minor_segments=24); o = bpy.context.object; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.materials.append(mat('m', '#fff0b8', .2, .2, 1., lueur=('#ffd95a', 1.5, 1.5)))
F = {n[2:]: f for n, f in list(globals().items()) if n.startswith('f_')}
def rend(nom, dos, ech):
    LUEURS.clear(); l, h = TAILLES.get(nom, (88, 88)); st = Studio(l, h, ech); sc = st.sc; cam = sc.camera; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = 2.5 if nom in TAILLES else 2.1; inc = .32 if nom in TAILLES else 0; cam.location = (0, -12 * math.cos(inc), 12 * math.sin(inc) + (.1 if nom == 'couronne' else 0)); cam.rotation_euler = (PI / 2 - inc, 0, 0); cam.data.clip_end = 100
    for z, hh, e in ((3.4, 2.2, 2.6), (.4, 1.2, .9), (-3.2, 1.6, .6)):
        m = bpy.data.materials.new('reflet'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = e; nt.links.new(em.outputs[0], o_.inputs[0]); q = objet('reflet', [(-9, -8, z - hh), (9, -8, z - hh), (9, -8, z + hh), (-9, -8, z + hh)], [(0, 1, 2, 3)], m); q.visible_camera = q.visible_diffuse = q.visible_shadow = q.visible_transmission = False
    avant = set(bpy.data.objects); F[nom](); piv = bpy.data.objects.new('pivot', None); sc.collection.objects.link(piv); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o not in avant and o is not piv]: m = o.matrix_world.copy(); o.parent = piv; o.matrix_world = m
    for k in range(N):
        f = f'{dos}/{nom}_{k:02}.png'
        if os.path.exists(f): continue
        t = 2 * PI * k / N
        # les objets plats tournent sur eux-mêmes et se balancent ; couronne et auréole tournent à plat
        piv.rotation_euler = (0, 0, t / (5 if nom == 'couronne' else 1)) if nom in TAILLES else (.5 * math.sin(t), .45 * math.sin(t + 1), t) if nom in ('petale', 'feuille', 'flocon', 'fleur') else (0, 0, t) if nom in ('anneau', 'gemme') else (.12 * math.sin(t), .22 * math.sin(t), .75 * math.sin(t + .6)); bpy.context.view_layer.update(); st.image(f)
if __name__ == '__main__':
    dos, part = sys.argv[1:3]; a, b = map(int, part.split('/')); os.makedirs(dos, exist_ok=True); [rend(n, dos, int(os.environ.get('ECH', 32))) for n in (sys.argv[3:] or list(F))[a::b]]
