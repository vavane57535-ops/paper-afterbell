"""Les cadres en 3D où les persos s'installent : cadres.py DOSSIER part/parts [nom…]
Pour chaque cadre : NOM_0 (tout), NOM_1 (le tour seul, passe devant le perso en bas), NOM_2 et NOM_3 (pareil, allumé : quand il parle), NOM_4 (l'ouverture).
Toile de 480 × 600 points pour 4,8 × 6 unités ; x à droite, z en haut, le tour avance vers -y."""
import sys, os, math, json, random, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import bpy
from mathutils import Matrix, Vector
from rend import Studio, lin
L, H = 480, 600; PI = math.pi
# ---------------------------------------------------------------- matières
LUEURS = []            # (entrée « force », éteint, allumé)
def mat(nom, c, rug=.4, metal=0., vernis=0., lueur=None, relief=None, tache=None, alpha=1., grain=.25):
    """relief = (sorte, échelle, force) ; tache = (couleur, échelle, seuil, douceur) ; lueur = (couleur, éteint, allumé)"""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N = nt.nodes.new; K = nt.links.new
    b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = vernis; b.inputs['Coat Roughness'].default_value = .1; b.inputs['Base Color'].default_value = lin(c); b.inputs['Alpha'].default_value = alpha
    co = N('ShaderNodeTexCoord').outputs['Object']
    if tache:
        t = N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = tache[1]; t.inputs['Detail'].default_value = 7; K(co, t.inputs['Vector']); r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = tache[2] - tache[3]; r.inputs['From Max'].default_value = tache[2] + tache[3]; K(t.outputs[0], r.inputs['Value'])
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; K(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = lin(c); x.inputs[7].default_value = lin(tache[0]); K(x.outputs[2], b.inputs['Base Color'])
    if relief:
        s, e, f = relief; v = co
        if s == 'bois':
            mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (e, e, e * .12); K(co, mp.inputs['Vector']); t = N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 3; t.inputs['Detail'].default_value = 9; t.inputs['Distortion'].default_value = 1.2; K(mp.outputs[0], t.inputs['Vector']); h = t.outputs[0]
            r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = [q * .42 for q in lin(c)[:3]] + [1]; r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = [min(1, q * 1.35) for q in lin(c)[:3]] + [1]; K(h, r.inputs[0]); K(r.outputs[0], b.inputs['Base Color'])
        elif s == 'eclats': t = N('ShaderNodeTexVoronoi'); t.feature = 'F1'; t.inputs['Scale'].default_value = e; K(co, t.inputs['Vector']); h = t.outputs['Distance']
        else: t = N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = e; t.inputs['Detail'].default_value = 8; K(co, t.inputs['Vector']); h = t.outputs[0]
        bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = f; bu.inputs['Distance'].default_value = .08; K(h, bu.inputs['Height']); K(bu.outputs[0], b.inputs['Normal'])
    if lueur: b.inputs['Emission Color'].default_value = lin(lueur[0]); LUEURS.append((b.inputs['Emission Strength'], lueur[1], lueur[2])); b.inputs['Emission Strength'].default_value = lueur[1]
    return m
def fissures(nom, c, feu, e, large, eteint, allume):
    """Roche noire fendue, avec de la lumière au fond des fentes."""
    m = mat(nom, c, .85, relief=('bruit', 5, .9)); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N = nt.nodes.new; K = nt.links.new; co = N('ShaderNodeTexCoord').outputs['Object']
    w = N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 2.5; K(co, w.inputs['Vector']); mx = N('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs[0].default_value = .18; K(co, mx.inputs[4]); K(w.outputs[1], mx.inputs[5]); t = N('ShaderNodeTexVoronoi'); t.feature = 'DISTANCE_TO_EDGE'; t.inputs['Scale'].default_value = e; K(mx.outputs[1], t.inputs['Vector'])
    r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = 0; r.inputs['From Max'].default_value = large; r.inputs['To Min'].default_value = 1; r.inputs['To Max'].default_value = 0; K(t.outputs[0], r.inputs['Value']); p = N('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 2.2; K(r.outputs[0], p.inputs[0]); q = N('ShaderNodeMath'); q.operation = 'MULTIPLY'; K(p.outputs[0], q.inputs[0]); K(q.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = lin(feu)
    LUEURS.append((q.inputs[1], eteint, allume)); q.inputs[1].default_value = eteint; return m
def fond(nom, f, lueur=None):
    """Panneau du fond : image calculée par f(x, z) -> rouge, vert, bleu en 0..1 (x, z en unités), un peu lumineuse par elle-même."""
    x, z = np.meshgrid(np.linspace(-2.4, 2.4, L * 2), np.linspace(-3, 3, H * 2)); p = np.stack(f(x, z), -1).clip(0, 1); im = bpy.data.images.new(nom, L * 2, H * 2, float_buffer=False); im.colorspace_settings.name = 'sRGB'; im.pixels.foreach_set(np.concatenate([p, np.ones(p.shape[:2] + (1,))], -1).astype(np.float32).ravel()); im.pack()
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; K = nt.links.new; o = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); t = N('ShaderNodeTexImage'); t.image = im; co = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.vector_type = 'POINT'; mp.inputs['Location'].default_value = (.5, .5, 0); mp.inputs['Scale'].default_value = (1 / 4.8, 1 / 6, 1); sw = N('ShaderNodeSeparateXYZ'); cb = N('ShaderNodeCombineXYZ')
    K(co.outputs['Object'], sw.inputs[0]); K(sw.outputs[0], cb.inputs[0]); K(sw.outputs[2], cb.inputs[1]); K(cb.outputs[0], mp.inputs[0]); K(mp.outputs[0], t.inputs[0]); K(t.outputs[0], b.inputs['Base Color']); K(t.outputs[0], b.inputs['Emission Color']); b.inputs['Roughness'].default_value = .7; b.inputs['Specular IOR Level'].default_value = .2; e = lueur or (.35, .55); LUEURS.append((b.inputs['Emission Strength'], *e)); b.inputs['Emission Strength'].default_value = e[0]; K(b.outputs[0], o.inputs[0]); return m
# ---------------------------------------------------------------- formes
def objet(nom, V, F, m, doux=True):
    me = bpy.data.meshes.new(nom); me.from_pydata(np.asarray(V).tolist(), [], [tuple(map(int, f)) for f in F]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [doux] * len(F)); me.update(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return o
def rectangle(a, b, r, cx=0, cz=-.2, n=14):
    """Tour d'un rectangle arrondi (demi-largeur a, demi-hauteur b, rayon r), sens direct."""
    P = []
    for sx, sz, t0 in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 3 * PI / 2)):
        for k in range(n + 1): t = t0 + PI / 2 * k / n; P.append((cx + sx * (a - r) + r * math.cos(t), cz + sz * (b - r) + r * math.sin(t)))
    Q = []; P = np.array(P)
    for i in range(len(P)): d = np.hypot(*(P[(i + 1) % len(P)] - P[i])); k = max(1, int(d / .12)); Q += [P[i] + (P[(i + 1) % len(P)] - P[i]) * j / k for j in range(k)]
    return np.array(Q)
def rond(a, b=None, cx=0, cz=-.2, n=120): t = np.linspace(0, 2 * PI, n, endpoint=False); return np.stack([cx + a * np.cos(t), cz + (b or a) * np.sin(t)], 1)
def coeur(e, cz=-.1, n=160): t = np.linspace(0, 2 * PI, n, endpoint=False); return np.stack([e * 16 * np.sin(t) ** 3, cz + e * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))], 1)[::-1]
def normales(C): T = np.roll(C, -1, 0) - np.roll(C, 1, 0); T /= np.maximum(np.hypot(*T.T), 1e-9)[:, None]; return np.stack([T[:, 1], -T[:, 0]], 1)
def moulure(nom, C, profil, m, doux=True):
    """Fait glisser un profil [(vers l'extérieur, vers nous)] le long du tour C."""
    N = normales(C); P = np.array(profil, float); n, k = len(C), len(P); V = np.stack([np.stack([C[:, 0] + N[:, 0] * o, np.full(n, -d), C[:, 1] + N[:, 1] * o], 1) for o, d in P], 1).reshape(-1, 3)
    return objet(nom, V, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)], m, doux)
def rondin(r, o=0, d=0, n=18, e=1.): t = np.linspace(0, 2 * PI, n, endpoint=False); return [(o + r * math.cos(a), d + r * e * math.sin(a)) for a in t]
def panneau(nom, C, m, y=.12): c = C.mean(0); V = [(c[0], y, c[1])] + [(x, y, z) for x, z in C]; n = len(C); return objet(nom, V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], m)
def boite(nom, p, t, m, arr=.04, rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=(0, math.radians(rz), 0)); o = bpy.context.object; o.name = nom; o.scale = t; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if arr: q = o.modifiers.new('a', 'BEVEL'); q.width = arr; q.segments = 4; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o
def boule(nom, p, r, m, n=20, e=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=2 * n, ring_count=n, radius=1, location=p); o = bpy.context.object; o.name = nom; o.scale = [r * q for q in e]; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def cylindre(nom, p, r, h, m, rot=(0, 0, 0), n=40, arr=.02, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=h, location=p, rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r2, depth=h, location=p, rotation=rot)
    o = bpy.context.object; o.name = nom; o.data.materials.append(m)
    if arr: q = o.modifiers.new('a', 'BEVEL'); q.width = arr; q.segments = 3; q.limit_method = 'ANGLE'; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o
def cristal(nom, p, r, h, m, rot, n=6):
    V = [(r * math.cos(2 * PI * k / n), r * math.sin(2 * PI * k / n), 0) for k in range(n)] + [(r * .82 * math.cos(2 * PI * k / n), r * .82 * math.sin(2 * PI * k / n), h * .7) for k in range(n)] + [(0, 0, h)]
    o = objet(nom, V, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)], m, False); o.location = p; o.rotation_euler = rot; return o
def copie(o, p, rot=(0, 0, 0), e=1.): c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location = p; c.rotation_euler = rot; c.scale = [e] * 3; return c
def le_long(C, pas):
    """Points espacés régulièrement sur le tour, avec leur normale et leur angle."""
    D = np.r_[0, np.cumsum(np.hypot(*(np.roll(C, -1, 0) - C).T))]; n = max(3, round(D[-1] / pas)); s = np.arange(n) * D[-1] / n; F = np.vstack([C, C[:1]]); X = np.stack([np.interp(s, D, F[:, i]) for i in (0, 1)], 1); N = normales(C); N = np.vstack([N, N[:1]]); M = np.stack([np.interp(s, D, N[:, i]) for i in (0, 1)], 1); return [(x, z, a, b, math.atan2(b, a)) for (x, z), (a, b) in zip(X, M)]
def texte(t, p, taille, m, prof=.03, police='Montserrat-ExtraBold.ttf', rz=0):
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; d = f'{ICI}/../../assets/fonts'; f = next((q for q in (f'{d}/{police}', *[f'{d}/{x}' for x in sorted(os.listdir(d)) if x.endswith('.ttf')]) if os.path.exists(q)), None)
    if f: c.font = bpy.data.fonts.load(f)
    c.size = taille; c.extrude = prof; c.bevel_depth = prof * .25; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m); o = bpy.data.objects.new('texte', c); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (PI / 2, math.radians(rz), 0); return o
def plaque(m, bord=None, y=-.62, z=-2.52, l=2.5, h=.46, arr=.1):
    """Petite plaque du bas, pour le pseudo."""
    if bord: boite('plaque_bord', (0, y + .03, z), (l + .14, .16, h + .14), bord, arr + .03)
    boite('plaque', (0, y, z), (l, .2, h), m, arr)
deg = lambda a, b: lambda x, z: tuple(p + (q - p) * ((z + 3) / 6) for p, q in zip(a, b)); rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def voile(a, b, c=(0, 0), r=2.6):
    """Dégradé rond : couleur a au centre, b au bord."""
    a, b = rgb(a), rgb(b); return lambda x, z: tuple(p + (q - p) * np.clip(np.hypot(x - c[0], z - c[1]) / r, 0, 1) ** 1.3 for p, q in zip(a, b))
CLASSIQUE = [(-.12, 0), (-.12, .22), (-.04, .3), (.02, .26), (.07, .3), (.13, .5), (.24, .6), (.34, .5), (.36, .34), (.42, .3), (.48, .2), (.48, 0)]
# ---------------------------------------------------------------- les cadres : rend l'ouverture, la hauteur où le perso dépasse, et la couleur du pseudo
C_ = {}
def cadre(nom, titre, **k): return lambda f: C_.__setitem__(nom, dict(f=f, nom=titre, **k)) or f
@cadre('or', 'Cadre doré', pseudo='#4a2c05')
def _():
    o = mat('or', '#ffc23a', .24, 1., relief=('bruit', 9, .12)); C = rectangle(1.72, 2.02, .18); moulure('tour', C, CLASSIQUE, o); p = boule('perle', (0, 0, 0), .055, o, 10)
    for x, z, a, b, t in le_long(C, .165): copie(p, (x + a * .03, -.33, z + b * .03), e=.055)
    p.hide_render = True
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 1.9, -.2 + sz * 2.2; boule('coin', (x, -.55, z), .2, o, e=(1, .6, 1))
            for k in range(7): t = k / 7 * 2 * PI; boule('petale', (x + .27 * math.cos(t), -.5, z + .27 * math.sin(t)), .14, o, 12, (1.25, .55, .8)).rotation_euler = (0, -t, 0)
    m = mat('rubis', '#d3123a', .08, 0, 1., lueur=('#ff2050', .15, 1.6)); [boule('pierre', (sx * 1.9, -.66, -.2 + sz * 2.2), .105, m, e=(1, .6, 1)) for sx in (-1, 1) for sz in (-1, 1)]
    plaque(mat('orclair', '#ffdb7a', .3, 1.), o); return C, voile('#8c1230', '#2c0410', (0, .4)), .3
@cadre('anneau', 'Anneau d’or', pseudo='#4a2c05', plaque=(0, -2.46, 2.1, .4))
def _():
    o = mat('or', '#ffbe20', .13, 1., lueur=('#ffb000', .0, .28)); C = rond(1.93); moulure('tour', C, rondin(.25, .1, .2, 28), o); moulure('filet', C, rondin(.05, -.17, .2), mat('or2', '#fff0b0', .1, 1.))
    e = mat('eclat', '#ffffff', .2, lueur=('#fff6cf', 1.2, 5)); random.seed(4)
    for t, r in ((2.3, .15), (.7, .1), (5.5, .12), (3.9, .08)):
        x, z = 2.05 * math.cos(t), -.2 + 2.05 * math.sin(t)
        for a in (0, PI / 2): cristal('eclat', (x, -.55, z), r * .28, r * 2, e, (0, a, 0), 4); cristal('eclat', (x, -.55, z), r * .28, r * 2, e, (0, a + PI, 0), 4)
    plaque(mat('plaque', '#ffd35c', .25, 1.), o, z=-2.46, l=2.2); return C, lambda x, z: tuple(np.clip(p + .16 * (np.sin(np.arctan2(z + .2, x) * 12) > 0) * np.clip(np.hypot(x, z + .2) / 2, 0, 1), 0, 1) for p in voile('#7ed0ff', '#1f6fd6', (0, -.2), 2.)(x, z)), .35
@cadre('neon', 'Néon', pseudo='#ffffff')
def _():
    C = rectangle(1.78, 2.08, .42); n = mat('noir', '#15121f', .35, .3, .5); moulure('tour', C, [(-.1, 0), (-.1, .12), (.02, .2), (.4, .2), (.5, .1), (.5, 0)], n); moulure('rose', rectangle(1.86, 2.16, .46), rondin(.052, 0, .3), mat('rose', '#ffd0f0', .2, lueur=('#ff2fb4', 2.2, 11))); moulure('bleu', rectangle(2.06, 2.36, .6), rondin(.045, 0, .28), mat('bleu', '#d0f6ff', .2, lueur=('#19c8ff', 1.8, 9)))
    v = mat('verre', '#3b3550', .3, .6)
    for x, z, a, b, t in le_long(rectangle(1.96, 2.26, .52), 1.45): boite('patte', (x, -.24, z), (.09, .16, .34), v, .03, -math.degrees(t) + 90)
    plaque(n, mat('neonp', '#ffd0f0', .2, lueur=('#ff2fb4', 1.6, 8)), l=2.3, h=.42)
    def f(x, z): b = ((np.abs((z * 4.2) % 1 - .5) > .44) | (np.abs((x * 2.1 + .5 * (np.floor(z * 4.2) % 2)) % 1 - .5) > .46)) * 1.; g = np.exp(-((np.abs(x) - 1.7) / .5) ** 2) * .5; return (.13 + .35 * g - .05 * b, .09 + .05 * g - .04 * b, .2 + .35 * g - .07 * b)
    return C, f, .3
@cadre('bois', 'Planches', pseudo='#fff3d6', plaque=(0, -2.46, 3.2, .46))
def _():
    random.seed(2); C = rectangle(1.74, 2.04, .03); cl = mat('clou', '#8d8f98', .35, 1.)
    for k, (x, z, l, h) in enumerate(((-1.98, -.2, .5, 4.9), (1.98, -.2, .5, 4.9), (0, 2.08, 4.75, .5), (0, -2.46, 4.75, .56))):
        a = mat(f'bois{k}', ('#9a5f2e', '#8a5226', '#a66a35', '#7c4820')[k], .6, relief=('bois', 1.6 if h > l else 1.6, .5)); o = boite('planche', (x, -.18 - .12 * (k > 1), z), (l, .24, h), a, .05, random.uniform(-1.3, 1.3))
        if l > h: a.node_tree.nodes['Mapping'].inputs['Scale'].default_value = (.2, 1.6, 1.6)
        else: a.node_tree.nodes['Mapping'].inputs['Scale'].default_value = (1.6, 1.6, .2)
    for sx in (-1, 1):
        for z in (2.08, -2.46): [cylindre('clou', (sx * 1.98 + d, -.44, z + e), .06, .08, cl, (PI / 2, 0, 0)) for d, e in ((-.1, .1), (.1, -.1))]
    f = mat('feuille', '#58a83a', .5); [boule('feuille', (-2.0 + .26 * math.cos(t), -.5, 2.28 + .16 * math.sin(t)), .17, f, 10, (1.5, .3, .7)).__setattr__('rotation_euler', (.3, -t, .2)) for t in (.1, .9, 1.9, 2.9)]
    fl = mat('fleur', '#ffd84a', .4, lueur=('#ffc400', .1, .7)); boule('fleur', (-2.0, -.62, 2.3), .1, fl); pe = mat('petale', '#ffffff', .5); [boule('p', (-2.0 + .14 * math.cos(t), -.58, 2.3 + .14 * math.sin(t)), .085, pe, 10, (1, .4, 1)) for t in np.arange(7) / 7 * 2 * PI]
    return C, lambda x, z: tuple(p * (.93 + .07 * np.sin(x * 9 + np.sin(z * 3))) for p in voile('#fff0cc', '#d8a860', (0, .2))(x, z)), .3
@cadre('pierre', 'Temple', pseudo='#eafbe6', plaque=(0, -2.5, 3., .46))
def _():
    random.seed(7); C = rectangle(1.74, 2.04, .1); M = [mat(f'pierre{k}', c, .9, relief=('bruit', 3.5, 1.), tache=('#5f8f4a', 1.6, .58, .07)) for k, c in enumerate(('#9a9a94', '#8a8b88', '#a8a59b'))]
    def bloc(x, z, l, h): boite('bloc', (x, -.2 - random.uniform(0, .1), z), (l - .03, .44 + random.uniform(0, .14), h - .03), random.choice(M), .07, random.uniform(-.8, .8))
    z = -2.3
    while z < 1.9:
        h = random.uniform(.44, .7); h = min(h, 1.95 - z) if 1.95 - z > .2 else .3
        for s in (-1, 1): bloc(s * 2.02, z + h / 2, .56, h)
        z += h
    x = -2.34
    while x < 2.3: l = min(random.uniform(.6, 1.), 2.34 - x); bloc(x + l / 2, 2.12, l, .56); bloc(x + l / 2, -2.5, l, .62); x += l
    g = mat('glyphe', '#1d4a40', .6, lueur=('#35ffb0', .5, 6)); [boite('glyphe', (s * 2.02, -.52, z), (.2, .05, .05), g, .01, r) for s in (-1, 1) for z, r in ((.9, 0), (.75, 60), (.75, -60), (-.5, 90), (-.5, 0), (-.62, 45))]
    v = mat('liane', '#4d9a35', .6); [boule('mousse', (random.uniform(-2.2, 2.2), -.48, 2.36 + random.uniform(-.06, .06)), random.uniform(.09, .2), v, 10, (1.4, .7, .55)) for _ in range(16)]
    return C, voile('#3a5a58', '#0d1b20', (0, .3)), .3
@cadre('glace', 'Glace', pseudo='#083b66')
def _():
    random.seed(11); C = rectangle(1.72, 2.02, .3); g = mat('glace', '#a9e2ff', .06, 0, 1., relief=('bruit', 4, .25), lueur=('#4fc3ff', .12, .75)); moulure('tour', C, rondin(.19, .12, .14, 10), g); K = [mat(f'cristal{k}', c, .05, 0, 1., lueur=('#59c8ff', .1, .9)) for k, c in enumerate(('#c9f0ff', '#8fd6ff', '#e6f9ff'))]
    for x, z, a, b, t in le_long(C, .17):
        for _ in range(2): h = random.uniform(.28, .62) * (1.15 if abs(x) > 1.3 and abs(z + .2) > 1.5 else .85); cristal('c', (x + a * .1, -.1 - random.uniform(0, .25), z + b * .1), random.uniform(.06, .12), h, random.choice(K), (PI * random.uniform(.06, .2), PI / 2 - t + random.uniform(-.5, .5), 0))
    n = mat('neige', '#ffffff', .8, relief=('bruit', 6, .3)); [boule('neige', (x, -.35, 1.98 + .1 * math.cos(x * 2)), random.uniform(.16, .26), n, 12, (1.5, .8, .6)) for x in np.linspace(-1.75, 1.75, 15)]
    plaque(mat('plaque', '#d9f4ff', .1, 0, 1., lueur=('#59c8ff', .05, .4)), g); return C, lambda x, z: tuple(np.clip(p + .12 * np.sin(x * 2.3 + z * 1.7) ** 8, 0, 1) for p in voile('#dff6ff', '#4aa3dd', (0, .3))(x, z)), .3
@cadre('lave', 'Lave', pseudo='#ffe3b0')
def _():
    random.seed(5); C = rectangle(1.74, 2.04, .24); r = fissures('roche', '#2a2224', '#ff5a10', 2.1, .11, 5, 22); o = moulure('tour', C, rondin(.33, .16, .1, 22, 1.15), r); q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 2; t = bpy.data.textures.new('b', 'CLOUDS'); t.noise_scale = .35; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = .22
    [cristal('pointe', (x + a * .25, -.2, z + b * .25), random.uniform(.1, .18), random.uniform(.3, .55), r, (random.uniform(.1, .4), PI / 2 - t_ + random.uniform(-.4, .4), 0), 5) for x, z, a, b, t_ in le_long(C, .62)]
    plaque(mat('plaque', '#1c1416', .6, relief=('bruit', 6, .4)), mat('braise', '#ff7a20', .5, lueur=('#ff5a10', 1.4, 5)), h=.44); return C, lambda x, z: tuple(np.clip(p + q * np.exp(-((z + 2.1) / (.9 + .25 * np.sin(x * 4))) ** 2), 0, 1) for p, q in zip(voile('#7a1c10', '#1a0508', (0, -.4))(x, z), (.9, .38, .05))), .3
@cadre('tele', 'Vieille télé', pseudo='#3a2410', plaque=(-.75, -2.28, 2.2, .34))
def _():
    b = mat('bois', '#a5602c', .4, 0, .6, relief=('bois', 1.4, .2)); C = rectangle(1.66, 1.78, .5, cz=.0); E = rectangle(2.28, 2.5, .34, cz=-.32); moulure('caisse', E, [(-.14, 0), (-.14, .3), (-.06, .42), (.06, .42), (.1, .3), (.1, 0)], b)
    n = 200; u = np.linspace(0, 1, n, endpoint=False); a = lambda Q: np.stack([np.interp(u, np.arange(len(Q) + 1) / len(Q), np.r_[Q[:, i], Q[0, i]]) for i in (0, 1)], 1)
    def aligne(Q, c): t = np.unwrap(np.arctan2(Q[:, 1] - c, Q[:, 0])); k = np.argsort(t % (2 * PI)); return np.stack([np.interp(u * 2 * PI, (t % (2 * PI))[k], Q[k, i], period=2 * PI) for i in (0, 1)], 1)
    I, J = aligne(C, 0.), aligne(rectangle(2.18, 2.4, .3, cz=-.32), 0.); V = [(x, -.3, z) for x, z in J] + [(x, -.34, z) for x, z in I * (1.07, 1.07)] + [(x, -.05, z) for x, z in I]; objet('facade', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in (0, 1) for i in range(n)], mat('creme', '#f1e3c4', .35, 0, .6))
    c = mat('chrome', '#dfe3ea', .12, 1.); moulure('joint', C, rondin(.05, .02, .34), c)
    for x, s in ((1.75, 1), (1.25, .8)): cylindre('bouton', (x, -.42, -2.28), .19 * s, .2, mat('bouton', '#4a2f1a', .3, 0, .6), (PI / 2, 0, 0)); boite('repere', (x, -.54, -2.28 + .09 * s), (.03, .04, .14 * s), c, .01)
    boule('voyant', (.85, -.36, -2.28), .07, mat('voyant', '#ff5040', .2, lueur=('#ff3020', .5, 8)))
    for s in (-1, 1): cylindre('antenne', (s * .62, .1, 2.58), .022, 1.0, c, (0, s * .62, 0)); boule('bout', (s * .91, .1, 2.97), .06, c)
    boule('socle', (0, .1, 2.2), .3, b, e=(1.1, .7, .5)); boite('plaque', (-.75, -.36, -2.28), (2.3, .1, .36), mat('laiton', '#e8c878', .3, .9), .04)
    return C, lambda x, z: tuple(np.clip(p * (.9 + .1 * np.sin(z * 75)), 0, 1) for p in voile('#9fd8e6', '#1c4a66', (0, .2), 2.4)(x, z)), .2
@cadre('arcade', 'Borne d’arcade', pseudo='#ffffff', plaque=(-.1, -2.44, 2.6, .42))
def _():
    n = mat('noir', '#1b1730', .3, .1, .7); C = rectangle(1.66, 1.72, .12, cz=-.28); moulure('tour', C, [(-.08, 0), (-.08, .1), (.04, .34), (.3, .42), (.62, .42), (.66, .3), (.66, 0)], n); r = mat('tranche', '#ff3d7f', .2, 0, .6, lueur=('#ff3d7f', .5, 3.5)); moulure('tranche', rectangle(2.28, 2.34, .16, cz=-.28), rondin(.05, 0, .36), r)
    boite('enseigne', (0, -.36, 2.22), (4.3, .4, .66), n, .08); boite('lumiere', (0, -.54, 2.22), (4.0, .1, .46), mat('lumiere', '#ffe14a', .4, lueur=('#ffb81e', .55, 2.6)), .05); texte('GRAND RAID', (0, -.61, 2.21), .42, mat('titre', '#7a1020', .4))
    boite('pupitre', (0, -.62, -2.42), (4.5, .8, .62), n, .1); cylindre('manche', (-1.75, -1.1, -2.2), .035, .5, mat('chrome', '#dfe3ea', .12, 1.)); boule('boule', (-1.75, -1.1, -1.92), .13, mat('rouge', '#ff2c2c', .15, 0, 1.))
    for k, (c, x) in enumerate((('#35d0ff', 1.55), ('#ffe14a', 1.95))): cylindre('b', (x, -1.05, -2.36 + .1 * k), .13, .14, mat(c, c, .2, 0, .8, lueur=(c, .3, 4)), (PI / 2, 0, 0))
    def f(x, z): g = (np.abs(((x / np.maximum(.35, 1.15 - z * .32)) * 3) % 1 - .5) > .45) * (z < -.4) + (np.abs((np.log(np.maximum(.05, -z + .1)) * 5) % 1 - .5) > .42) * (z < -.4); p = voile('#4b2a9a', '#120a2c', (0, -.2))(x, z); return tuple(np.clip(a + b * g * .5, 0, 1) for a, b in zip(p, (1, .25, .8)))
    return C, f, .15
@cadre('bd', 'Case de BD', pseudo='#111111', plaque=(0, -2.5, 2.7, .36))
def _():
    C = rectangle(1.8, 2.1, .02); b = mat('blanc', '#ffffff', .8, lueur=('#ffffff', .12, .25)); n = mat('noir', '#0c0c10', .7); moulure('marge', C, [(.02, 0), (.02, .1), (.34, .1), (.34, 0)], b, False); moulure('trait', C, [(-.07, .0), (-.07, .13), (.035, .13), (.035, 0)], n, False); moulure('trait2', rectangle(2.14, 2.44, .02), [(0, 0), (0, .12), (.06, .12), (.06, 0)], n, False)
    def etoile(x, z, r, m, y, k=13, s=0):
        random.seed(3); V = [(x, y, z)]; q = 2 * k
        for i in range(q): t = 2 * PI * i / q + s; d = r * (1.15 if i % 2 == 0 else .68) * random.uniform(.9, 1.1); V.append((x + d * 1.3 * math.cos(t), y, z + d * math.sin(t)))
        objet('etoile', V, [(0, 1 + i, 1 + (i + 1) % q) for i in range(q)], m, False)
    etoile(1.62, 2.2, .68, n, -.18); etoile(1.62, 2.2, .58, mat('jaune', '#ffdd1f', .7, lueur=('#ffc800', .25, 1.6)), -.2); texte('POW !', (1.62, -.24, 2.2), .36, mat('rouge', '#e3182d', .5), .02, rz=-9)
    boite('bulle', (0, -.24, -2.5), (2.9, .08, .5), n, .0); boite('bulle2', (0, -.3, -2.5), (2.78, .08, .38), mat('jauneclair', '#fff3a8', .8, lueur=('#ffe56a', .1, .3)), 0)
    def f(x, z):
        t = np.arctan2(z + .3, x); r = np.hypot(x, z + .3); k = (np.sin(t * 16) > 0) * 1.; g = .19; p = np.hypot((x % g) - g / 2, (z % g) - g / 2) < np.clip(.022 + .035 * r, 0, .09); a, b = np.array(rgb('#ffe23a')), np.array(rgb('#ff8a1e')); c = a + (b - a) * k[..., None]; c = np.where((p & (r > .9))[..., None], c * (.92, .55, .5), c); return tuple(c[..., i] for i in range(3))
    return C, f, .35
@cadre('polaroid', 'Polaroïd', pseudo='#2b2b33', plaque=(-.2, -2.24, 2.9, .6))
def _():
    C = rectangle(1.72, 1.78, .03, cz=.06); p = mat('papier', '#fbfaf5', .55, relief=('bruit', 22, .05)); I, J = C, None
    n = 240; u = np.linspace(0, 2 * PI, n, endpoint=False)
    def aligne(Q, c): t = np.arctan2(Q[:, 1] - c, Q[:, 0]) % (2 * PI); k = np.argsort(t); return np.stack([np.interp(u, t[k], Q[k, i], period=2 * PI) for i in (0, 1)], 1)
    def coins(a, b, cz):      # le tour exact d'un rectangle, vu depuis le centre de la photo
        c, s = np.cos(u), np.sin(u); k = np.minimum(a / np.maximum(abs(c), 1e-6), np.where(s > 0, (cz + b - .06), (b - cz + .06)) / np.maximum(abs(s), 1e-6)); return np.stack([c * k, .06 + s * k], 1)
    I, J = aligne(C, .06), coins(2.14, 2.5, -.2); V = [(x, -.16, z) for x, z in J] + [(x, -.16, z) for x, z in I] + [(x, 0, z) for x, z in I] + [(x, 0, z) for x, z in J]; objet('papier', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) % 4 * n + (i + 1) % n, (j + 1) % 4 * n + i) for j in range(4) for i in range(n)], p, False)
    a = mat('scotch', '#ffe7a0', .5, alpha=.82); boite('scotch', (-1.75, -.22, 2.2), (1.25, .02, .36), a, 0, -38); boite('scotch', (1.75, -.22, 2.2), (1.25, .02, .36), a, 0, 38)
    c = mat('coeur', '#ff4d6d', .35, 0, .6, lueur=('#ff2a50', .1, 1.2)); K = coeur(.014, 0.); o = objet('coeur', [(0, 0, 0)] + [(x, 0, z) for x, z in K], [(0, 1 + i, 1 + (i + 1) % len(K)) for i in range(len(K))], c); o.location = (1.72, -.22, -2.24); o.rotation_euler = (0, .25, 0); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .08; q.offset = 0
    return C, lambda x, z: tuple(np.clip(p + .05 * np.cos(x * 1.4 - z), 0, 1) for p in deg(rgb('#ffb28a'), rgb('#6fc3f0'))(x, z)), .25
@cadre('carte', 'Carte rare', pseudo='#3a2200', plaque=(0, -1.78, 3., .32))
def _():
    m = mat('holo', '#ffffff', .18, .85, 1.); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); N = nt.nodes.new; co = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Object'], s.inputs[0]); a = N('ShaderNodeMath'); a.operation = 'ADD'; nt.links.new(s.outputs[0], a.inputs[0]); nt.links.new(s.outputs[2], a.inputs[1]); w = N('ShaderNodeMath'); w.operation = 'MULTIPLY_ADD'; w.inputs[1].default_value = .27; w.inputs[2].default_value = 5.1; nt.links.new(a.outputs[0], w.inputs[0]); f = N('ShaderNodeMath'); f.operation = 'FRACT'; nt.links.new(w.outputs[0], f.inputs[0]); h = N('ShaderNodeCombineColor'); h.mode = 'HSV'; h.inputs[1].default_value = .5; h.inputs[2].default_value = 1; nt.links.new(f.outputs[0], h.inputs[0]); nt.links.new(h.outputs[0], b.inputs['Base Color']); nt.links.new(h.outputs[0], b.inputs['Emission Color']); LUEURS.append((b.inputs['Emission Strength'], .12, .8))
    C = rectangle(1.78, 1.72, .1, cz=.1); moulure('bord', rectangle(2.02, 2.62, .24, cz=-.1), [(-.3, 0), (-.3, .1), (-.22, .2), (.18, .2), (.26, .1), (.26, 0)], m); o = mat('or', '#ffc740', .2, 1.); moulure('filet', C, rondin(.07, .02, .2), o)
    boite('dos', (0, .02, 1.95), (3.7, .1, .9), mat('haut', '#fff2cf', .5, relief=('bruit', 14, .08)), .0); boite('bas', (0, -.08, -2.2), (3.7, .14, .96), mat('bas', '#fff2cf', .5, relief=('bruit', 14, .08)), .03); boite('titre', (0, -.3, -1.78), (3.3, .2, .46), o, .1); boite('titre2', (0, -.36, -1.78), (3.1, .16, .32), mat('creme', '#ffe9a8', .35, .5), .06)
    e = mat('etoile', '#ffd23a', .15, 1., lueur=('#ffb300', .2, 2.4))
    for k in range(5):
        x = -1.0 + k * .5; V = [(0, -.07, 0), (0, .03, 0)] + [((.17 if i % 2 == 0 else .075) * math.sin(i * PI / 5), 0, (.17 if i % 2 == 0 else .075) * math.cos(i * PI / 5)) for i in range(10)]; objet('etoile', V, [(0, 2 + i, 2 + (i + 1) % 10) for i in range(10)], e, False).location = (x, -.2, -2.3)
    g = mat('gemme', '#35b6ff', .05, 0, 1., lueur=('#1ea0ff', .3, 3)); cristal('gemme', (-1.8, -.35, 2.3), .17, .28, g, (PI / 2, 0, 0), 8); cristal('gemme', (1.8, -.35, 2.3), .17, .28, g, (PI / 2, 0, 0), 8)
    return C, lambda x, z: tuple(np.clip(p + .22 * (np.sin(np.arctan2(z + .9, x) * 18) > .0) * np.clip(1.2 - np.hypot(x, z + .9) / 3.2, 0, 1), 0, 1) for p in voile('#9be7ff', '#2547c9', (0, -.4))(x, z)), .3
@cadre('recherche', 'Avis de recherche', pseudo='#4a2a10', plaque=(0, -1.83, 3.2, .52))
def _():
    random.seed(9); C = rectangle(1.55, 1.5, .02, cz=.12); p = mat('parchemin', '#e8cf9a', .9, relief=('bruit', 7, .25), tache=('#b98a4c', 1.3, .6, .12)); E = rectangle(2.1, 2.72, .05, cz=-.12); E = E + normales(E) * np.array([random.uniform(-.06, .05) for _ in E])[:, None]; n = 220; u = np.linspace(0, 2 * PI, n, endpoint=False)
    def aligne(Q, c): t = np.arctan2(Q[:, 1] - c, Q[:, 0]) % (2 * PI); k = np.argsort(t); return np.stack([np.interp(u, t[k], Q[k, i], period=2 * PI) for i in (0, 1)], 1)
    I, J = aligne(C, .12), aligne(E, .12); objet('papier', [(x, -.05 - .1 * max(0, abs(z) - 2.2), z) for x, z in J] + [(x, -.05, z) for x, z in I], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], p)
    e = mat('encre', '#3b2010', .8); moulure('cadre', C, [(0, .03), (0, .1), (.06, .1), (.06, .03)], e, False); texte('RECHERCHÉ', (0, -.1, 2.15), .56, e, .01); texte('100 000 ANNEAUX', (0, -.1, -2.42), .29, e, .01); cl = mat('clou', '#777a84', .3, 1.); [boule('clou', (s * 1.85, -.14, z), .08, cl) for s in (-1, 1) for z in (2.38, -2.62)]
    return C, lambda x, z: tuple(p * (.95 + .05 * np.sin(x * 30) * np.sin(z * 31)) for p in voile('#f6e3b8', '#c9a566', (0, .1))(x, z)), .25
@cadre('hublot', 'Hublot', pseudo='#3a2605')
def _():
    o = mat('laiton', '#d9a441', .25, 1., relief=('bruit', 12, .08)); C = rond(1.82, cz=-.1); moulure('tour', C, [(-.1, 0), (-.1, .3), (0, .42), (.1, .36), (.42, .36), (.5, .26), (.5, 0)], o); [cylindre('ecrou', (x, -.42, z), .1, .14, mat('acier', '#c3c8d2', .3, 1.), (PI / 2, 0, 0), 6) for x, z, *_ in le_long(rond(2.08, cz=-.1), 1.09)]
    b = mat('bulle', '#d8f6ff', .05, 0, 1., alpha=.45, lueur=('#a8ecff', .2, 1.6)); random.seed(3); [boule('bulle', (x, -.3, z), r, b, 14) for x, z, r in ((-1.55, 1.15, .13), (-1.72, 1.5, .08), (1.5, .8, .1), (1.62, 1.1, .06), (-1.35, .75, .07))]
    plaque(mat('plaque', '#f0cf7c', .28, 1.), o, z=-2.5, l=2.4)
    def f(x, z): r = np.clip(np.sin(x * 2.4 + z * .9) * .5 + .5, 0, 1) ** 4 * np.clip((z + 1) / 3, 0, 1); p = deg(rgb('#04344f'), rgb('#4fd0e0'))(x, z); return tuple(np.clip(q + .3 * r, 0, 1) for q in p)
    return C, f, .3
@cadre('cerisier', 'Cerisier', pseudo='#7a2348')
def _():
    random.seed(21); C = rond(1.9, 2.05); b = mat('branche', '#6d4230', .8, relief=('bruit', 8, .6)); [moulure('branche', rond(1.94 + d, 2.09 + d, cx=.02 * k, cz=-.2 + .02 * k), rondin(.09 - .02 * k, .06 * math.sin(k * 2), .1 + .06 * k, 10), b) for k, d in enumerate((0, .09, -.05))]
    P = [mat(f'petale{k}', c, .5, lueur=('#ff9ec8', .05, .45)) for k, c in enumerate(('#ffc4dd', '#ffa6cb', '#ffe1ee'))]; co = mat('coeur', '#ffd84a', .5, lueur=('#ffc400', .1, .6)); fe = mat('feuille', '#7fbf5a', .5)
    def fleur(x, y, z, r, rx, rz):
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X'); m = random.choice(P)
        for k in range(5): o = boule('p', (0, 0, 0), 1, m, 8); o.matrix_world = M @ Matrix.Rotation(k * 2 * PI / 5, 4, 'Y') @ Matrix.Translation((0, 0, r * .62)) @ Matrix.Rotation(.35, 4, 'X') @ Matrix.Diagonal((r * .46, r * .1, r * .55, 1))
        o = boule('c', (0, 0, 0), 1, co, 8); o.matrix_world = M @ Matrix.Translation((0, -r * .1, 0)) @ Matrix.Diagonal((r * .2, r * .14, r * .2, 1))
    for x, z, a, c, t in le_long(C, .3):
        d = 1.15 if z > .9 or z < -1.5 else .75
        for _ in range(2 if d > 1 else 1): fleur(x + a * random.uniform(-.06, .24), -.28 - random.uniform(0, .2), z + c * random.uniform(-.06, .24), random.uniform(.15, .25) * d, random.uniform(-.5, .5), random.uniform(-.5, .5))
        if random.random() < .5: o = boule('f', (x + a * .2, -.14, z + c * .2), .16, fe, 8, (1.3, .2, .55)); o.rotation_euler = (0, -t + random.uniform(-.8, .8), 0)
    plaque(mat('plaque', '#fff0f6', .45, 0, .4), P[1], z=-2.5, l=2.3, h=.42, arr=.18); return C, lambda x, z: tuple(np.clip(p, 0, 1) for p in voile('#fff6fa', '#f7a9c9', (0, .5))(x, z)), .3
@cadre('espace', 'Vaisseau', pseudo='#c8f4ff')
def _():
    m = mat('metal', '#7c8494', .3, 1., relief=('bruit', 16, .05)); f = mat('fonce', '#2b303c', .35, .9); n = 48; a, b, c = 1.76, 2.06, .5; S = [(a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b)]; Q = []
    for i in range(8): p, q = np.array(S[i]), np.array(S[(i + 1) % 8]); k = max(2, int(np.hypot(*(q - p)) / .15)); Q += [p + (q - p) * j / k for j in range(k)]
    C = np.array(Q) + (0, -.2); moulure('tour', C, [(-.08, 0), (-.08, .2), (.06, .34), (.14, .34), (.14, .24), (.24, .24), (.24, .36), (.42, .36), (.5, .2), (.5, 0)], m, False); moulure('led', C, [(.15, .2), (.15, .27), (.23, .27), (.23, .2)], mat('led', '#c9f7ff', .3, lueur=('#20d0ff', 1.5, 10)), False)
    for s in (-1, 1):
        boite('bloc', (s * 2.1, -.34, .7), (.34, .34, 1.1), f, .05); boite('bloc', (s * 2.1, -.34, -1.1), (.34, .34, .8), f, .05); [boite('voyant', (s * 2.1, -.52, .7 + d), (.16, .04, .1), mat(f'v{s}{d}', '#ffe9c0', .3, lueur=(('#ffb020', '#ff4050', '#40ff9a')[k], .5, 6)), .01) for k, d in enumerate((-.3, 0, .3))]
        [cylindre('vis', (s * 1.72, -.38, z), .07, .06, f, (PI / 2, 0, 0), 6) for z in (2.0, -2.38)]
    plaque(f, mat('led2', '#c9f7ff', .3, lueur=('#20d0ff', 1., 6)), h=.42)
    g = np.random.default_rng(8)
    def fo(x, z):
        p = [q.copy() for q in voile('#31246e', '#05060f', (.6, .6), 3.)(x, z)]; w = np.sin(x * 1.7 + np.sin(z * 2.1)) * np.cos(z * 1.3 - x); p = [np.clip(q + k * np.clip(w, 0, 1) ** 2, 0, 1) for q, k in zip(p, (.35, .1, .4))]
        for _ in range(150): X, Z, r, v = g.uniform(-2, 2), g.uniform(-2.4, 2.2), g.uniform(.006, .022), g.uniform(.4, 1); e = v * np.exp(-((x - X) ** 2 + (z - Z) ** 2) / r ** 2); p = [np.clip(q + e, 0, 1) for q in p]
        return tuple(p)
    return C, fo, .3
@cadre('coeur', 'Cœur', pseudo='#a01848', plaque=(0, -2.56, 2., .36))
def _():
    C = coeur(.136, -.02); m = mat('rose', '#ff6fa3', .12, 0, 1., lueur=('#ff2f78', .08, .55)); moulure('tour', C, rondin(.2, .08, .16, 24), m); o = mat('or', '#ffd27a', .18, 1.); moulure('filet', C, rondin(.05, -.13, .2), o); p = mat('perle', '#fff4f8', .15, 0, 1.); q = boule('perle', (0, 0, 0), .07, p, 10); [copie(q, (x + a * .3, -.1, z + b * .3), e=.07) for x, z, a, b, t in le_long(C, .2)]; q.hide_render = True
    plaque(mat('plaque', '#ffe3ee', .3, 0, .6), m, z=-2.56, l=2.1, h=.4, arr=.18); return C, lambda x, z: tuple(np.clip(p + .05 * np.sin(x * 6) * np.sin(z * 6), 0, 1) for p in voile('#fff0f5', '#ff9dbf', (0, .3), 2.2)(x, z)), .6
@cadre('scene', 'Théâtre', pseudo='#5a3200')
def _():
    C = rectangle(1.72, 2.02, .06); o = mat('or', '#f2b63a', .28, 1., relief=('bruit', 9, .1)); moulure('tour', C, [(-.1, 0), (-.1, .3), (0, .42), (.5, .42), (.56, .3), (.56, 0)], o); a = mat('ampoule', '#fff3cf', .2, lueur=('#ffcf6a', .7, 9)); q = boule('ampoule', (0, 0, 0), .085, a, 12); [copie(q, (x, -.5, z), e=.085) for x, z, *_ in le_long(rectangle(1.97, 2.27, .1), .31)]; q.hide_render = True
    v = mat('velours', '#b01020', .75, relief=('bruit', 30, .08))
    for s in (-1, 1):
        V = []; nz, nx = 50, 40
        for i in range(nz):
            z = 1.85 - 3.95 * i / (nz - 1); k = (z + 2.1) / 3.95; w = .42 + .5 * k ** 2.2 + .12 * math.exp(-((k - .42) / .08) ** 2) * 0
            for j in range(nx): t = j / (nx - 1); V.append((s * (1.76 - w * t), -.12 - .07 * math.sin(t * 5.5 * 2 * PI), z))
        objet('rideau', V, [(i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j) for i in range(nz - 1) for j in range(nx - 1)], v)
    V = [(x, -.22 - .06 * math.sin(x * 17), 1.86 - t * (.36 + .16 * abs(math.sin(x * 1.8)))) for t in np.linspace(0, 1, 10) for x in np.linspace(-1.74, 1.74, 120)]; objet('frise', V, [(i * 120 + j, i * 120 + j + 1, (i + 1) * 120 + j + 1, (i + 1) * 120 + j) for i in range(9) for j in range(119)], v)
    plaque(mat('plaque', '#ffe2a0', .3, .8), o, y=-.68); return C, lambda x, z: tuple(np.clip(p, 0, 1) for p in voile('#ffdf9a', '#3a0a18', (0, .5), 2.5)(x, z)), .1
@cadre('jungle', 'Jungle', pseudo='#16391a')
def _():
    random.seed(13); C = rectangle(1.78, 2.06, .5); b = mat('bambou', '#a9b84a', .4, 0, .5, tache=('#7d9a35', 2, .5, .1)); moulure('tour', C, rondin(.15, .08, .1, 16), b); [moulure('noeud', C[i:i + 1].repeat(1, 0), [(0, 0)], b) for i in ()]; F = [mat(f'feuille{k}', c, .45, 0, .3) for k, c in enumerate(('#2f8f3a', '#4fb04a', '#1f6f35', '#76c04f'))]
    def feuille(x, y, z, l, t, m, c=.35):
        V = []; n = 9
        for i in range(n): u = i / (n - 1); w = l * .24 * math.sin(PI * u ** .8) + .002; r = l * u; h = -c * l * u * u; V += [(-w, .03 * math.cos(u * 9), r + h * .3), (0, -.05 * l, r + h * .3), (w, .03 * math.cos(u * 9), r + h * .3)]
        o = objet('feuille', V, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n - 1) for j in (0, 1)], m); o.location = (x, y, z); o.rotation_euler = (random.uniform(-.35, .25), t, random.uniform(-.3, .3))
    for x, z, a, c, t in le_long(C, .24):
        k = 1. if (abs(x) > 1.1 and abs(z + .2) > 1.2) else .6
        for _ in range(2): feuille(x + a * .05, -.14 - random.uniform(0, .25), z + c * .05, random.uniform(.45, .8) * k, PI / 2 - t + random.uniform(-.8, .8), random.choice(F))
    for x, z, h in ((-1.8, 1.95, '#ff5a7a'), (1.85, -2.05, '#ffb02e'), (1.72, 1.85, '#ffffff')):
        m = mat('fl' + h, h, .5, lueur=(h, .05, .6))
        for k in range(6): o = boule('p', (0, 0, 0), 1, m, 8); o.matrix_world = Matrix.Translation((x, -.52, z)) @ Matrix.Rotation(k * PI / 3, 4, 'Y') @ Matrix.Translation((0, 0, .15)) @ Matrix.Rotation(.4, 4, 'X') @ Matrix.Diagonal((.09, .03, .16, 1))
        boule('c', (x, -.56, z), .07, mat('pistil', '#ffe14a', .5))
    plaque(mat('planche', '#c98f4e', .6, relief=('bois', 1.5, .3)), b, l=2.4); return C, lambda x, z: tuple(np.clip(p + .1 * np.clip(np.sin(x * 3 + 1) * np.sin(z * 2.2 + x), 0, 1), 0, 1) for p in deg(rgb('#2d7a4a'), rgb('#d8f59a'))(x, z)), .3
# ---------------------------------------------------------------- calcul
def rend(nom, dos, ech=48, e=100):
    LUEURS.clear(); st = Studio(L * e // 100, H * e // 100, ech); sc = st.sc; cam = sc.camera; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = 6; cam.location = (0, -12, 0); cam.rotation_euler = (PI / 2, 0, 0); cam.data.clip_end = 100; c = C_[nom]
    
    for z, h, e in ((3.4, 2.2, 2.6), (.4, 1.2, .75), (-3.2, 1.6, .55)):      # panneaux lumineux qu'on ne voit que dans les reflets : sans eux, l'or vu de face est noir
        m = bpy.data.materials.new('reflet'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .97, .92, 1); em.inputs[1].default_value = e; nt.links.new(em.outputs[0], o_.inputs[0]); q = objet('reflet', [(-9, -8, z - h), (9, -8, z - h), (9, -8, z + h), (-9, -8, z + h)], [(0, 1, 2, 3)], m); q.visible_camera = q.visible_diffuse = q.visible_shadow = q.visible_transmission = False
    avant = set(bpy.data.objects); C, f, libre = c['f'](); tour = [o for o in bpy.data.objects if o not in avant]; p = panneau('panneau', C, fond('fond', f)); sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 8
    for k, (voit, vif) in enumerate((((1, 1), 0), ((0, 1), 0), ((1, 1), 1), ((0, 1), 1), ((1, 0), 0))):
        g = f'{dos}/{nom}_{k}.png'
        if os.path.exists(g): continue
        # le panneau reste là pour la lumière et les ombres, mais la caméra ne le voit pas quand on veut le tour seul
        p.visible_camera = bool(voit[0])
        for o in tour: o.visible_camera = bool(voit[1]); o.visible_shadow = bool(voit[1])
        for s, a, b in LUEURS: s.default_value = b if vif else a
        sc.cycles.samples = 4 if k == 4 else ech; st.image(g)
    json.dump(dict(nom=c['nom'], plaque=c.get('plaque', (0, -2.52, 2.4, .4)), libre=libre, pseudo=c['pseudo'], ouverture=[float(v) for v in (*C.min(0), *C.max(0))]), open(f'{dos}/{nom}.json', 'w'))
if __name__ == '__main__':
    dos, part = sys.argv[1:3]; a, b = map(int, part.split('/')); os.makedirs(dos, exist_ok=True); noms = sys.argv[3:] or list(C_)
    for n in noms[a::b]: rend(n, dos, int(os.environ.get('ECH', 48)), int(os.environ.get('E', 100)))
