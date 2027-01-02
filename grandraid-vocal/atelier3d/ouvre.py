"""Ouvre modeles/<cle>/<cle>.fbx et range tout dans un fichier numpy : points, triangles, UV, matières, formes, os."""
import bpy, sys, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); cle = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'{ICI}/../modeles/{cle}/{cle}.fbx'); bpy.context.view_layer.update()
me = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices)); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); m = me.data; m.calc_loop_triangles(); A = np.array(me.matrix_world); k = A[0, 0]
def lis(c, a, n, t=np.float32): v = np.empty(len(c) * n, t); c.foreach_get(a, v); return v.reshape(-1, n) if n > 1 else v
F = {b.name: lis(b.data, 'co', 3) @ A[:3, :3].T + A[:3, 3] for b in m.shape_keys.key_blocks}; h = np.array(arm.matrix_world @ arm.data.bones['Hips'].head_local)
T = lis(m.loop_triangles, 'loops', 3, np.int32); uv = lis(m.uv_layers[0].data, 'uv', 2)[T]; vi = lis(m.loops, 'vertex_index', 1, np.int32)[T]
os_ = [(b.name, b.parent.name if b.parent else '', h + (np.array(arm.matrix_world @ b.head_local) - h) * k, np.array((arm.matrix_world @ b.matrix_local).to_3x3().normalized())) for b in arm.data.bones]
np.savez_compressed(f'{ICI}/../modeles/{cle}/{cle}.npz', tri=vi, uv=uv.astype(np.float32), mat=lis(m.loop_triangles, 'material_index', 1, np.int32), mats=[x.name for x in m.materials], formes=list(F), co=np.stack(list(F.values())).astype(np.float32), os_nom=[o[0] for o in os_], os_pere=[o[1] for o in os_], os_pos=np.array([o[2] for o in os_]), os_rot=np.array([o[3] for o in os_]))
for i in bpy.data.images:
    if i.size[0] and i.filepath.lower().endswith(('png', 'jpg', 'jpeg')) and i.packed_file:
        open(f'{ICI}/../modeles/{cle}/' + {'chr_sonic_cloth_nrm_HD': 'tissu_relief.png', 'chr_sonic_shoes_dif_HD': 'chaussures.png', 'd636zef': 'gants.png', 'offical': 'yeux.jpg', 'sonic_body': 'corps.jpg'}[next(k for k in ('chr_sonic_cloth_nrm_HD', 'chr_sonic_shoes_dif_HD', 'd636zef', 'offical', 'sonic_body') if i.name.startswith(k))], 'wb').write(i.packed_file.data)
import cv2; f = f'{ICI}/../modeles/{cle}/yeux.jpg'; i = cv2.imread(f); k = i.shape[0] / 500   # reflet de l'œil : en haut, du côté de la lumière
cv2.ellipse(i, (int(235 * k), int(288 * k)), (int(13 * k), int(18 * k)), 0, 0, 360, (0, 0, 0), -1, 16); g = i[int(250 * k), :, 1]; 
m = np.zeros(i.shape[:2], np.uint8); cv2.ellipse(m, (int(250 * k), int(249 * k)), (int(25 * k), int(54 * k)), 0, 0, 360, 255, -1, 16); d = np.zeros_like(m); cv2.ellipse(d, (int(235 * k), int(288 * k)), (int(14 * k), int(19 * k)), 0, 0, 360, 255, -1); i[(d > 0) & (m < 128)] = i[:, ::-1][(d > 0) & (m < 128)]; cv2.ellipse(i, (int(263 * k), int(218 * k)), (int(12 * k), int(16 * k)), 0, 0, 360, (255, 255, 255), -1, 16); cv2.imwrite(f[:-4] + '_vifs.png', i)
