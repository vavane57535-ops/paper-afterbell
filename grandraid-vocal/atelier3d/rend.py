"""Studio photo : lumières, matières, et calcul des images (Blender / Cycles, processeur seul)."""
import bpy, os, numpy as np, math
from mathutils import Matrix
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c] + [1.]

class Studio:
    def __init__(s, l=800, h=800, ech=12, regard=(0, 0, -1.35), dist=14., champ=5.6, hauteur=.25):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.threads_mode = 'FIXED' if os.environ.get('FILS') else 'AUTO'; r.threads = int(os.environ.get('FILS') or 1); c = sc.cycles; c.device = 'CPU'; c.samples = ech; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'NONE'; c.denoising_quality = 'FAST'; c.use_light_tree = False; c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 0; c.caustics_reflective = c.caustics_refractive = False
        r.use_persistent_data = True; r.film_transparent = True; r.resolution_x, r.resolution_y = l, h; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.compression = 20; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; r.filter_size = 1.2
        cam = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', cam); sc.collection.objects.link(o); cam.type = 'PERSP'; cam.sensor_width = cam.sensor_height = 36; cam.lens = 36 * dist / champ; cam.sensor_fit = 'VERTICAL' if h > l else 'HORIZONTAL'; cible = np.array(regard, float); pos = cible + (0, -dist * math.cos(hauteur * .5), dist * math.sin(hauteur * .5)); o.location = pos; d = cible - pos; o.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(-d[0], d[1])); sc.camera = o
        w = bpy.data.worlds.new('w'); sc.world = w; w.cycles.sampling_method = 'NONE'; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld'); g = nt.nodes.new('ShaderNodeTexGradient'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, math.pi / 2, 0); ra = nt.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].color = lin('#3a3f66'); ra.color_ramp.elements[1].color = lin('#dfe9ff'); ra.color_ramp.elements[0].position = .25; ra.color_ramp.elements[1].position = .85
        nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], g.inputs['Vector']); nt.links.new(g.outputs['Color'], ra.inputs['Fac']); nt.links.new(ra.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .62; nt.links.new(bg.outputs[0], out.inputs[0])
        for nom, p, t, e, c in (('eclat', (-2.2, -7, 3.4), .7, 60, '#ffffff'), ('cle', (-3.6, -6.5, 4.6), 3.2, 620, '#fff3e0'), ('debouche', (5.5, -5.5, 0.), 4., 130, '#cfe0ff'), ('liseG', (-4.2, 4.2, 2.6), 2.4, 620, '#8fc0ff'), ('liseD', (4.6, 3.6, 2.2), 2.2, 560, '#ffd2f2')):
            L = bpy.data.lights.new(nom, 'AREA'); L.size = t; L.energy = e; L.color = lin(c)[:3]; lo = bpy.data.objects.new(nom, L); sc.collection.objects.link(lo); lo.location = p; lo.visible_glossy = nom not in ('debouche', 'cle'); d = np.array((0, 0, -.7)) - p; lo.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(-d[0], d[1]))
        s.mat, s.ob, s.me = {}, {}, {}
    def matiere(s, nom, base, couches=(), rug=.42, vernis=.0, sss=0., spec=.4):
        """base = couleur ; couches = [(attribut, couleur, rugosité)] : chaque couleur couvre la précédente là où l'attribut est positif (bord net)."""
        m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs[0]); b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = vernis; b.inputs['Coat Roughness'].default_value = .12
        if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .05, .03); b.inputs['Subsurface Scale'].default_value = .5
        co = N('ShaderNodeRGB'); co.outputs[0].default_value = lin(base); col = co.outputs[0]; ru = N('ShaderNodeValue'); ru.outputs[0].default_value = rug; rg = ru.outputs[0]
        for a, c, r in couches:
            at = N('ShaderNodeAttribute'); at.attribute_name = a; mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = -.004; mr.inputs['From Max'].default_value = .004; nt.links.new(at.outputs['Fac'], mr.inputs['Value'])
            mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(col, mx.inputs[6])
            if isinstance(c, tuple): a2 = N('ShaderNodeAttribute'); a2.attribute_name = c[0]; rp = N('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = lin(c[1]); rp.color_ramp.elements[1].color = lin(c[2]); nt.links.new(a2.outputs['Fac'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], mx.inputs[7])
            else: mx.inputs[7].default_value = lin(c)
            col = mx.outputs[2]; m2 = N('ShaderNodeMix'); nt.links.new(mr.outputs[0], m2.inputs[0]); nt.links.new(rg, m2.inputs[2]); m2.inputs[3].default_value = r; rg = m2.outputs[0]
        nt.links.new(col, b.inputs['Base Color']); nt.links.new(rg, b.inputs['Roughness']); s.mat[nom] = m
    def maillage(s, cle, V, T, mat, attr={}):
        me = bpy.data.meshes.new(cle); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(3 * len(T)); me.loops.foreach_set('vertex_index', T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(T), 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); me.update(calc_edges=True); me.materials.append(s.mat[mat])
        for n, v in attr.items(): me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, np.float32))
        s.me[cle] = me
    def bouge(s, cle, V=None, attr={}):
        me = s.me[cle]
        if V is not None: me.vertices.foreach_set('co', V.astype(np.float32).ravel())
        for n, v in attr.items(): me.attributes[n].data.foreach_set('value', np.asarray(v, np.float32))
        me.update()
    def pose(s, L):
        """L = {objet: (maillage, matrice 4×4)} ; le reste est caché."""
        for n, (c, M) in L.items():
            if n not in s.ob: s.ob[n] = bpy.data.objects.new(n, s.me[c]); s.sc.collection.objects.link(s.ob[n])
            o = s.ob[n]
            if o.data != s.me[c]: o.data = s.me[c]
            o.matrix_world = Matrix(np.asarray(M).tolist()); o.hide_render = False
        for n, o in s.ob.items():
            if n not in L: o.hide_render = True
    def image(s, f): s.sc.render.filepath = f; bpy.ops.render.render(write_still=True)
