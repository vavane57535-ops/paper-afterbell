"""Petits objets et effets en 3D (ce qu'Ink fait flotter, la flamme de Luna, les cailloux d'Erzo…), faits de formes simples bien lisses."""
import bpy, math, numpy as np
from mathutils import Matrix
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c] + [1.]
_m = {}
def plastique(h, rug=.35, ver=.3, lueur=0.):
    k = (h, rug, ver, lueur)
    if k in _m: return _m[k]
    m = bpy.data.materials.new('o' + h); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(h); b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = ver; b.inputs['Coat Roughness'].default_value = .1
    if lueur: b.inputs['Emission Color'].default_value = lin(h); b.inputs['Emission Strength'].default_value = lueur
    _m[k] = m; return m
def grille(X):
    """Surface (u, v) → points et faces ; v fait le tour."""
    a, b = X.shape[:2]; return X.reshape(-1, 3), [(i * b + j, i * b + (j + 1) % b, (i + 1) * b + (j + 1) % b, (i + 1) * b + j) for i in range(a - 1) for j in range(b)]
def boule(r=(1, 1, 1), e=1., n=16):
    """Ellipsoïde ; e < 1 = plus carré."""
    u = np.linspace(-math.pi / 2, math.pi / 2, n)[:, None]; v = np.linspace(0, 2 * math.pi, 2 * n, endpoint=False)[None]; f = lambda x: np.sign(x) * np.abs(x) ** e; r = np.broadcast_to(r, 3); return grille(np.stack([r[0] * f(np.cos(u)) * f(np.cos(v)), r[1] * f(np.cos(u)) * f(np.sin(v)), r[2] * f(np.sin(u)) * np.ones_like(v)], -1))
def tour(P, n=36): v = np.linspace(0, 2 * math.pi, n, endpoint=False); P = np.array(P, float); return grille(np.stack([P[:, :1] * np.cos(v), P[:, :1] * np.sin(v), np.repeat(P[:, 1:], n, 1)], -1))
def tube(C, r, n=14):
    C = np.array(C, float); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.array((0, 1., 0)) if abs(T[:, 1]).max() < .9 else np.array((0, 0, 1.)); N = np.cross(T, a); N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N); v = np.linspace(0, 2 * math.pi, n, endpoint=False); r = np.broadcast_to(r, len(C))[:, None, None]; return grille(C[:, None] + r * (N[:, None] * np.cos(v)[None, :, None] + B[:, None] * np.sin(v)[None, :, None]))
def piece(nom, L):
    """L = [((points, faces), matrice 4×4 ou None, matière)] → un seul maillage."""
    V, F, K, mats, n = [], [], [], [], 0
    for (v, f), M, m in L:
        M = np.eye(4) if M is None else M; v = v @ M[:3, :3].T + M[:3, 3]; V.append(v); F += [tuple(i + n for i in q) for q in f]; n += len(v)
        if m not in mats: mats.append(m)
        K += [mats.index(m)] * len(f)
    me = bpy.data.meshes.new(nom); me.from_pydata(np.vstack(V).tolist(), [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', K); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update()
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return me
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, e=1.): return np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Scale(e, 4))
def obj(me): o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); return o
def met(o, M, vis=True):
    o.hide_render = not vis
    if vis: o.matrix_world = Matrix(np.asarray(M, float).tolist())
def manette():
    n, g = plastique('#20242f'), plastique('#3a4152'); L = [(boule((.27, .085, .135), .75), None, n)] + [(boule((.105, .085, .19), .9), T(x * .225, .0, -.095, ry=-x * 20), n) for x in (-1, 1)] + [(boule((.15, .02, .07), .6), T(0, -.075, .045), g)]
    for x, z in ((-.10, -.035), (.10, -.035)): L += [(tour([(0, .03), (.035, .03), (.045, .02), (.04, 0), (.022, -.005), (.022, -.04), (0, -.04)]), T(x, -.10, z, rx=90), plastique('#555e74'))]
    for dx, dz, c in ((0, .045, '#ffd23d'), (.045, 0, '#ff4d5e'), (0, -.045, '#3ddc84'), (-.045, 0, '#3d9bff')): L.append((boule((.021, .016, .021)), T(.185 + dx, -.083, .035 + dz), plastique(c, .2, .6)))
    L += [(boule((.055, .014, .018), .4), T(-.185, -.083, .035), plastique('#aab3c8')), (boule((.018, .014, .055), .4), T(-.185, -.083, .035), plastique('#aab3c8')), (boule((.018, .01, .018)), T(0, -.095, .05), plastique('#4df3ff', .2, .3, 2.))]; return piece('manette', L)
def tasse():
    a = np.linspace(-math.pi * .5, math.pi * .5, 16); p = [(0, -.16), (.11, -.16), (.135, -.145), (.15, 0), (.155, .15), (.15, .165), (.138, .155), (.13, .05), (.0, .05)]; return piece('tasse', [(tour(p), None, plastique('#f4f1ea', .25, .5)), (tube(np.stack([.14 + .095 * np.cos(a), 0 * a, .095 * np.sin(a)], 1), .024), None, plastique('#f4f1ea', .25, .5)), (tour([(0, .095), (.136, .095)]), None, plastique('#4a2413', .2, .6)), (tour([(.1485, -.05), (.1575, -.045), (.1605, .035), (.1535, .04)]), None, plastique('#19b8c9', .3, .4))])
def casque():
    a = np.linspace(-.15, math.pi + .15, 26); b = plastique('#1fb6c9', .3, .4); n = plastique('#22262f'); arc = np.stack([.235 * np.cos(a), 0 * a, .235 * np.sin(a)], 1); m = np.linspace(0, 1, 12); mic = np.stack([-.24 + .03 * m + .11 * m ** 2, -.03 - .20 * m, -.08 - .10 * np.sin(m * 1.5)], 1)
    return piece('casque', [(tube(arc, .03), None, b), (tube(arc[4:-4] * .93, .03), None, n)] + [(tour([(0, -.05), (.085, -.05), (.10, -.03), (.10, .02), (.085, .045), (0, .045)]), T(x * .235, 0, -.05, ry=90 * x), n) for x in (-1, 1)] + [(tour([(0, .04), (.06, .04), (.07, .052), (.05, .062), (0, .062)]), T(x * .235, 0, -.05, ry=90 * x), b) for x in (-1, 1)] + [(tube(mic, .010, 8), None, n), (boule((.028, .028, .028)), T(*mic[-1]), n)])
def livre():
    c = plastique('#8a2f5e', .5, .1); return piece('livre', [(boule((.20, .035, .26), .08, 20), T(0, -.045), c), (boule((.20, .035, .26), .08, 20), T(0, .045), c), (boule((.19, .05, .245), .08, 20), T(.008), plastique('#f3ead3', .8, 0.)), (boule((.03, .075, .255), .25, 16), T(-.185), c), (boule((.07, .012, .07), 1.), T(.01, -.082, .05), plastique('#ffcf4a', .2, .5))])
def _noeuds(nom): m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, nt.nodes.new, nt.links.new
def contour(nom, coul, force):
    """Trait lumineux autour d'un objet : seule la face arrière d'une coque un peu plus grande se voit."""
    m, nt, N, K = _noeuds(nom); o = N('ShaderNodeOutputMaterial'); g = N('ShaderNodeNewGeometry'); t = N('ShaderNodeBsdfTransparent'); e = N('ShaderNodeEmission'); e.inputs[0].default_value = lin(coul); e.inputs[1].default_value = force; x = N('ShaderNodeMixShader'); K(g.outputs['Backfacing'], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); return m
def coque(me, ep, mat):
    b = bpy.data.meshes.new(me.name + '_c'); v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); n = np.zeros_like(v); me.vertices.foreach_get('normal', n); b.from_pydata((v + n * ep).reshape(-1, 3).tolist(), [], [tuple(p.vertices) for p in me.polygons]); b.materials.append(mat); b.polygons.foreach_set('use_smooth', [True] * len(b.polygons)); return b
def halo(nom, coul, force=1.):
    """Disque de lumière douce tourné vers la caméra ; la force se règle avec halo_force."""
    m, nt, N, K = _noeuds(nom); o = N('ShaderNodeOutputMaterial'); c = N('ShaderNodeTexCoord'); v = N('ShaderNodeVectorMath'); v.operation = 'LENGTH'; r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHERSTEP'; r.inputs['From Min'].default_value = 1.; r.inputs['From Max'].default_value = 0.; p = N('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 1.5; q = N('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.name = 'f'; q.inputs[1].default_value = force; t = N('ShaderNodeBsdfTransparent'); e = N('ShaderNodeEmission'); e.inputs[0].default_value = lin(coul); e.inputs[1].default_value = 1.2; x = N('ShaderNodeMixShader'); K(c.outputs['Object'], v.inputs[0]); K(v.outputs['Value'], r.inputs['Value']); K(r.outputs[0], p.inputs[0]); K(p.outputs[0], q.inputs[0]); K(q.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(e.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0])
    a = np.linspace(0, 2 * math.pi, 32, endpoint=False); me = bpy.data.meshes.new(nom); me.from_pydata([(math.cos(t), 0, math.sin(t)) for t in a], [], [tuple(range(32))]); me.materials.append(m); o = obj(me); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; return o
def halo_force(o, f): o.data.materials[0].node_tree.nodes['f'].inputs[1].default_value = f
def lampe(nom, coul, rayon=.1): L = bpy.data.lights.new(nom, 'POINT'); L.color = lin(coul)[:3]; L.shadow_soft_size = rayon; L.use_shadow = False; L.energy = 0; o = bpy.data.objects.new(nom, L); bpy.context.scene.collection.objects.link(o); return o
def flamme(nom='flamme', n=22, k=24):
    """Flamme : hauteur dans l'attribut « h », la forme est donnée image par image (flamme_forme)."""
    m, nt, N, K = _noeuds(nom); o = N('ShaderNodeOutputMaterial'); a = N('ShaderNodeAttribute'); a.attribute_name = 'h'; r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0.; e[0].color = lin('#2f6bff'); e[1].position = 1.; e[1].color = lin('#ff3a0a')
    for p, c in ((.14, '#ff8a1e'), (.34, '#ffe27a'), (.62, '#ffb02e')): q = e.new(p); q.color = lin(c)
    w = N('ShaderNodeLayerWeight'); w.inputs[0].default_value = .35; mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .25; mr.inputs['From Max'].default_value = .95; mr.inputs['To Min'].default_value = .97; mr.inputs['To Max'].default_value = .12; K(w.outputs['Facing'], mr.inputs['Value']); t = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); em.inputs[1].default_value = 1.35; x = N('ShaderNodeMixShader'); K(a.outputs['Fac'], r.inputs[0]); K(r.outputs[0], em.inputs[0]); K(mr.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(em.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0])
    V, F = grille(np.zeros((n, k, 3))); me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], F); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.attributes.new('h', 'FLOAT', 'POINT').data.foreach_set('value', np.repeat(np.linspace(0, 1, n), k).astype(np.float32)); ob = obj(me); ob.visible_shadow = False; ob['n'], ob['k'] = n, k; return ob
def flamme_forme(o, r, h, t, vent=(0, 0, 0), graine=0.):
    """t en tours (0 → 1 = une boucle) ; vent = décalage de la pointe."""
    n, k = o['n'], o['k']; u = np.linspace(0, 1, n); R = r * np.sin(math.pi * np.clip(u, 0, 1) ** .62) ** .9 * (1 - .25 * u); R[0] = r * .05; R[-1] = 0; a = np.linspace(0, 2 * math.pi, k, endpoint=False); w = 2 * math.pi * t
    R = R[:, None] * (1 + .10 * u[:, None] * np.sin(3 * a[None] + 5 * u[:, None] - 3 * w + graine)); x = .22 * r * u ** 1.5 * (np.sin(4.2 * u - 2 * w + graine) * 1.6 + np.sin(7 * u - 5 * w + graine * 2)); y = .16 * r * u ** 1.5 * np.sin(5 * u - 3 * w + 1 + graine); H = h * (1 + .07 * math.sin(3 * w + graine) + .05 * math.sin(7 * w + 2 * graine)); q = u ** 1.6
    X = np.stack([R * np.cos(a) + (x + vent[0] * q)[:, None], R * np.sin(a) + (y + vent[1] * q)[:, None], np.repeat((H * u + vent[2] * q)[:, None], k, 1)], -1); o.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); o.data.update()
def fumee(nom, coul='#e8ecf4', alpha=.6, lueur=.5):
    """Bouffée douce : pleine au milieu, transparente au bord."""
    m, nt, N, K = _noeuds(nom); o = N('ShaderNodeOutputMaterial'); w = N('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = .15; r.inputs['From Max'].default_value = .95; r.inputs['To Min'].default_value = alpha; r.inputs['To Max'].default_value = 0.; r.name = 'f'; K(w.outputs['Facing'], r.inputs['Value']); d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = lin(coul); e = N('ShaderNodeEmission'); e.inputs[0].default_value = lin(coul); e.inputs[1].default_value = lueur; ad = N('ShaderNodeAddShader'); K(d.outputs[0], ad.inputs[0]); K(e.outputs[0], ad.inputs[1]); t = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); K(r.outputs[0], x.inputs[0]); K(t.outputs[0], x.inputs[1]); K(ad.outputs[0], x.inputs[2]); K(x.outputs[0], o.inputs[0]); me = piece(nom, [(boule(), None, m)]); return me
def caillou(nom, graine, coul='#8d8378'):
    V, F = boule((1, 1, 1), 1., 9); al = np.random.default_rng(graine); D = al.normal(size=(7, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; U = V / (np.linalg.norm(V, axis=1)[:, None] + 1e-9); r = np.minimum(1.15, (1 / np.maximum(U @ D.T, 1e-3) * al.uniform(.78, .95, 7)).min(1)); me = piece(nom, [((U * np.minimum(r, 1.15)[:, None], F), None, plastique(coul, .85, 0.))]); me.polygons.foreach_set('use_smooth', [False] * len(me.polygons)); return me
