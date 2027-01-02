"""Les matières d'Ink, Luna et Erzo pour le studio (rend.py)."""
import bpy, numpy as np, os
ICI = os.path.dirname(os.path.abspath(__file__))
def M_(nom, cle, tex=None, coul=(1, 1, 1), rug=.5, ver=0., gain=1., gamma=1., sat=1., alpha=False, lueur=None, teinte=None, rampe=None, sss=0.):
    """tex × coul ; gain/gamma/sat = réglages ; alpha = transparence de l'image ; lueur = force d'émission des zones très colorées (circuits) ; rampe = [(position, couleur)] appliquée au gris de l'image."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, K = nt.nodes.new, nt.links.new; o = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); K(b.outputs[0], o.inputs[0]); b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = ver; b.inputs['Coat Roughness'].default_value = .1; b.inputs['Specular IOR Level'].default_value = .4
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .05, .03); b.inputs['Subsurface Scale'].default_value = .5
    if not tex: b.inputs['Base Color'].default_value = (*coul, 1); return m
    t = N('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{ICI}/../modeles/{cle}/{tex}', check_existing=True); t.interpolation = 'Cubic'; c = t.outputs[0]
    if rampe:
        r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(rampe): e.new(.5)
        for q, (p, k) in zip(e, rampe): q.position = p; q.color = (*k, 1)
        K(c, r.inputs[0]); c = r.outputs[0]
    if gamma != 1: g = N('ShaderNodeGamma'); g.inputs[1].default_value = gamma; K(c, g.inputs[0]); c = g.outputs[0]
    if gain != 1 or sat != 1: h = N('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = gain; h.inputs['Saturation'].default_value = sat; K(c, h.inputs['Color']); c = h.outputs[0]
    if tuple(coul) != (1, 1, 1): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; K(c, x.inputs[6]); x.inputs[7].default_value = (*coul, 1); c = x.outputs[2]
    K(c, b.inputs['Base Color'])
    if alpha: K(t.outputs[1], b.inputs['Alpha'])
    if lueur:                                                                  # cyan vif : vert et bleu forts, rouge faible
        sp = N('ShaderNodeSeparateColor'); K(t.outputs[0], sp.inputs[0]); a = N('ShaderNodeMath'); a.operation = 'SUBTRACT'; K(sp.outputs[1], a.inputs[0]); K(sp.outputs[0], a.inputs[1]); d = N('ShaderNodeMapRange'); d.inputs['From Min'].default_value = .30; d.inputs['From Max'].default_value = .75; K(a.outputs[0], d.inputs['Value']); f = N('ShaderNodeMath'); f.operation = 'MULTIPLY'; f.inputs[1].default_value = lueur; f.name = 'lueur'; K(d.outputs[0], f.inputs[0]); K(t.outputs[0], b.inputs['Emission Color']); K(f.outputs[0], b.inputs['Emission Strength'])
    return m
def matieres(cle):
    """{numéro de matière du modèle: matière}"""
    m = lambda n, **k: M_(n, cle, **k); OEIL = dict(rug=.08, ver=.6)
    if cle == 'ink':
        F = m('fourrure', tex='fourrure.png', rug=.8, alpha=True, gain=1.25); corps = m('corps', tex='corps.png', rug=.5, ver=.05, gain=1.28)
        return {0: corps, 12: corps, 1: m('tenue', tex='tenue.png', rug=.42, ver=.15, lueur=1.6, gain=1.1), 2: m('yeux', tex='yeux.png', **OEIL), 3: F, **{k: m('poil', coul=(.82, .84, .87), rug=.9) for k in (4,)}, 11: m('lumiere', tex='lumiere.png', alpha=True, lueur=2.5)}
    if cle == 'luna':
        blanc = m('blanc', coul=(.86, .85, .88), rug=.55); rouge = m('rouge', coul=(.58, .03, .11), rug=.28, ver=.4)
        return {1: m('veste', coul=(.19, .07, .42), rug=.5, ver=.08), 2: m('collants', coul=(.74, .74, .78), rug=.6), 3: m('poils', tex='peau.png', rug=.5, ver=.05, sat=1.18), 4: m('museau', coul=(.84, .58, .40), rug=.5), 5: blanc, 6: m('nez', coul=(.01, .01, .012), rug=.15, ver=.6), 7: m('langue', coul=(.50, .08, .12), rug=.4), 8: m('dents', coul=(.92, .92, .95), rug=.25), 9: m('rouge2', coul=(.46, .0, .02), rug=.4), 10: m('poil', coul=(.90, .89, .92), rug=.95), 11: m('or', coul=(.85, .45, .02), rug=.2, ver=.5), 12: rouge, 13: blanc, 14: m('semelle', coul=(.20, .20, .22), rug=.7), 15: m('yeux', tex='yeux.png', **OEIL), 16: m('gants', coul=(.90, .90, .93), rug=.6), 26: m('cils', coul=(.01, .01, .015), rug=.5), 30: m('paupieres', coul=(.30, .10, .62), rug=.5, ver=.05)}
    if cle == 'erzo':
        corps = m('corps', tex='corps.png', rug=.45, ver=.08, gain=1.12); return {0: corps, 1: corps, 2: corps, 7: corps, 8: corps, 3: m('gants', coul=(.90, .90, .92), rug=.6), 4: m('yeux', tex='yeux.png', **OEIL), 5: m('chaussures', tex='chaussures.png', rug=.3, ver=.3), 6: m('semelles', tex='semelles.png', rug=.7)}
def maillage(c, subdiv=1):
    """Met le corps c (osseux.Corps) dans la scène."""
    me = bpy.data.meshes.new(c.cle); t = c.tri; me.vertices.add(len(c.P)); me.vertices.foreach_set('co', c.P.astype(np.float32).ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index', t.ravel()); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, t.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(t), bool)); M = matieres(c.cle); L = sorted(M); num = {k: i for i, k in enumerate(L)}; me.polygons.foreach_set('material_index', np.array([num[k] for k in c.mat], np.int32)); me.update(calc_edges=True); me.uv_layers.new(name='uv').data.foreach_set('uv', c.uv.astype(np.float32).ravel())
    for k in L: me.materials.append(M[k])
    o = bpy.data.objects.new(c.cle, me); bpy.context.scene.collection.objects.link(o)
    if subdiv: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = subdiv; q.uv_smooth = 'PRESERVE_BOUNDARIES'
    return o, me
SANS = dict(ink=(5, 6, 7, 8, 9, 10), luna=(0, 17, 18, 19, 20, 21, 22, 23, 24, 25), erzo=(7,))
