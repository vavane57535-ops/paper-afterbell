"""Ouvre un modèle articulé (modeles/<cle>/<cle>.blend ou .glb) et range tout dans <cle>.npz : points, triangles, UV, matières, poids de la peau, os (noms communs à tous), formes.
Mis à l'échelle : 4 de haut, pieds à z = -3,05, regard vers -y. Aucun script contenu dans le fichier n'est lancé."""
import bpy, sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); cle = sys.argv[1]; D = f'{ICI}/../modeles/{cle}/'; f = next(D + cle + x for x in ('.blend', '.glb') if os.path.exists(D + cle + x))
if f.endswith('.blend'): bpy.ops.wm.open_mainfile(filepath=f, load_ui=False, use_scripts=False)
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
MMD = {'下半身': 'Hips', '上半身': 'Spine', '上半身2': 'Spine1', '首': 'Neck', '頭': 'Head'}; 
for a, b in (('足', 'Thigh'), ('ひざ', 'Calf'), ('足首', 'Foot'), ('つま先', 'Toe'), ('肩', 'Shoulder'), ('腕', 'UpperArm'), ('ひじ', 'ForeArm'), ('手首', 'Hand'), ('親指０', 'Thumb1'), ('親指１', 'Thumb2'), ('親指２', 'Thumb3'), *((f'人指{x}', f'Index{i}') for i, x in enumerate('１２３', 1)), *((f'小指{x}', f'Pinky{i}') for i, x in enumerate('１２３', 1))):
    for c in 'LR': MMD[f'{a}.{c}'] = f'{b}_{c}'
for a, b in (('Left', 'L'), ('Right', 'R')): MMD.update({f'{a} Elbow Bend': f'Elbow_{b}', f'{a} Knee Bend': f'Knee_{b}', f'{a} Wrist Twist': f'Wrist_{b}', f'{a} Sock': f'Socks_{b}'})
arm = max((o for o in bpy.data.objects if o.type == 'ARMATURE'), key=lambda o: len(o.data.bones)); arm.data.pose_position = 'REST'; bpy.context.view_layer.update(); nom = lambda n: MMD.get(n, n)
OS = [b for b in arm.data.bones]; M = arm.matrix_world; idx = {nom(b.name): i for i, b in enumerate(OS)}
def lis(c, a, n, t=np.float32): v = np.empty(len(c) * n, t); c.foreach_get(a, v); return v.reshape(-1, n) if n > 1 else v
P, T, UV, MT, WI, WV, OB, mats, obs, FO = [], [], [], [], [], [], [], [], [], {}; n0 = 0
for o in sorted((o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)), key=lambda o: o.name):
    m = o.data; m.calc_loop_triangles(); A = np.array(o.matrix_world); p = lis(m.vertices, 'co', 3) @ A[:3, :3].T + A[:3, 3]
    g = {v.index: idx.get(nom(v.name), -1) for v in o.vertex_groups}; wi, wv = np.zeros((len(p), 4), np.int32), np.zeros((len(p), 4))
    for v in m.vertices:
        q = sorted(((e.weight, g[e.group]) for e in v.groups if g[e.group] >= 0 and e.weight > 0), reverse=True)[:4]
        for k, (w, b) in enumerate(q): wi[v.index, k], wv[v.index, k] = b, w
    wv /= np.maximum(wv.sum(1, keepdims=True), 1e-9); t = lis(m.loop_triangles, 'loops', 3, np.int32); vi = lis(m.loops, 'vertex_index', 1, np.int32)[t]; u = lis(m.uv_layers[0].data, 'uv', 2)[t]; mi = lis(m.loop_triangles, 'material_index', 1, np.int32); loc = {}
    for k, x in enumerate(m.materials): loc[k] = len(mats); mats.append(x.name if x else '-')
    S = {k.name: lis(k.data, 'co', 3) @ A[:3, :3].T + A[:3, 3] - p for k in m.shape_keys.key_blocks[1:]} if m.shape_keys else {}
    _, pr, inv = np.unique(np.round(np.hstack([p / np.ptp(p), wv, wi / 200.]) * 2e4).astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel()   # recoller les coutures
    P.append(p[pr]); WI.append(wi[pr]); WV.append(wv[pr]); T.append(inv[vi] + n0); UV.append(u); MT.append(np.array([loc[k] for k in mi])); OB.append(np.full(len(pr), len(obs))); obs.append(o.name)
    for k, d in S.items(): FO.setdefault(k, []).append((n0, d[pr]))
    n0 += len(pr)
P, T = np.vstack(P), np.vstack(T); h = np.ptp(P[:, 2]); e = 4. / h; z0 = P[:, 2].min(); R = lambda q: (np.asarray(q) - (0, 0, z0)) * e - (0, 0, 3.05)
UV = np.vstack(UV); UV = np.stack([UV[:, :, 0], 1 - UV[:, :, 1]], 2) if f.endswith('.glb') else UV   # le .glb reçu a ses images à l'envers
ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); F = np.zeros((len(FO), n0, 3), np.float32)
for j, L in enumerate(FO.values()):
    for a, d in L: F[j, a:a + len(d)] = d * e
np.savez_compressed(D + cle + '.npz', P=R(P).astype(np.float32), tri=T[ok].astype(np.int32), uv=UV[ok], mat=np.concatenate(MT)[ok].astype(np.int32), mats=mats, ob=np.concatenate(OB).astype(np.int32), obs=obs, wi=np.vstack(WI), wv=np.vstack(WV).astype(np.float32), formes=list(FO) or [''], df=F, os=[nom(b.name) for b in OS], pere=[OS.index(b.parent) if b.parent else -1 for b in OS], tete=np.array([R(M @ b.head_local) for b in OS]), bout=np.array([R(M @ b.tail_local) for b in OS]), axes=np.array([np.array((M @ b.matrix_local).to_3x3().normalized()) for b in OS]))
print(cle, 'points', len(P), 'triangles', ok.sum(), 'os', len(OS), 'matières', list(enumerate(mats)), 'objets', obs, 'formes', list(FO))
for x in {m.name: m for o in bpy.data.objects if o.type == 'MESH' for m in o.data.materials if m}.values():
    if x.node_tree: b = next((q for q in x.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None); print('  ', x.name, [round(v, 3) for v in b.inputs['Base Color'].default_value] if b else '-', [n.image.name for n in x.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image])
