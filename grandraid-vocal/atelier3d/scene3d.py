"""Met le modèle reçu dans le studio : matières d'après ses textures."""
import bpy, numpy as np, os
from rend import *
ICI = os.path.dirname(os.path.abspath(__file__))
def matieres(cle):
    M = []
    for nom, f, rug, ver, gain in (('gants', 'gants.png', .55, 0, 'gant'), ('chaussures', 'chaussures.png', .28, .35, None), ('corps', 'corps.jpg', .42, .08, 'corps'), ('yeux', 'yeux_vifs.png', .10, .5, None)):
        m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; o = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{ICI}/../modeles/{cle}/{f}'); t.interpolation = 'Cubic'; nt.links.new(b.outputs[0], o.inputs[0]); col = t.outputs[0]; b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = ver; b.inputs['Coat Roughness'].default_value = .1; b.inputs['Specular IOR Level'].default_value = .4
        if gain == 'gant': r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .02; r.color_ramp.elements[0].color = (.16, .17, .22, 1); r.color_ramp.elements[1].position = .56; r.color_ramp.elements[1].color = (.93, .94, .97, 1); nt.links.new(col, r.inputs[0]); col = r.outputs[0]
        if gain == 'corps': g = N('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'ADD'; sp = N('ShaderNodeSeparateColor'); nt.links.new(col, sp.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .01; mr.inputs['From Max'].default_value = .12; nt.links.new(sp.outputs[2], mr.inputs['Value']); nt.links.new(mr.outputs[0], g.inputs[0]); nt.links.new(col, g.inputs[6]); g.inputs[7].default_value = (.004, .035, .16, 1); h = N('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = 1.12; nt.links.new(g.outputs[2], h.inputs['Color']); col = h.outputs[0]
        nt.links.new(col, b.inputs['Base Color']); M.append(m)
    return M
def maillage(c, cle, subdiv=1):
    me = bpy.data.meshes.new(cle); t = c.tri; me.vertices.add(len(c.P)); me.vertices.foreach_set('co', c.P.astype(np.float32).ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index', t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, t.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(t), bool)); me.polygons.foreach_set('material_index', c.mat); me.update(calc_edges=True); me.uv_layers.new(name='uv').data.foreach_set('uv', c.uv.astype(np.float32).ravel())
    for m in matieres(cle): me.materials.append(m)
    o = bpy.data.objects.new(cle, me); bpy.context.scene.collection.objects.link(o)
    if subdiv: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = subdiv; q.uv_smooth = 'PRESERVE_BOUNDARIES'
    return o, me
