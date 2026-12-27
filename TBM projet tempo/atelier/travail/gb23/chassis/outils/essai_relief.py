# aperçu du relief des pneus : maillage finement divisé et déplacé par la même fonction (rien n'est écrit dans le modèle)
import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); src, dst, ici = sys.argv[i + 1:i + 4]; sys.path.insert(0, ici); import bpy, bmesh, numpy as np; from relief_pneus import relief_pneus
bpy.ops.wm.open_mainfile(filepath=src); IN = .0254
for n in ("ROUE_AR_D_PNEU", "ROUE_AR_G_PNEU", "ROUE_AV_PNEU"):
    o = bpy.data.objects[n]; b = bmesh.new(); b.from_mesh(o.data)
    for k in range(5): L = [e for e in b.edges if e.calc_length() > .0016]; (L and bmesh.ops.subdivide_edges(b, edges=L, cuts=1, use_grid_fill=True))
    bmesh.ops.triangulate(b, faces=b.faces); b.normal_update(); b.verts.ensure_lookup_table(); M = np.array(o.matrix_world); V = np.array([v.co for v in b.verts]); W = (np.c_[V, np.ones(len(V))] @ M.T)[:, :3]; H = np.stack([W[:, 0], W[:, 2], -W[:, 1]], 1) / IN; h = relief_pneus(H, np.ones(len(H), bool)); print(n, len(V), "sommets ; relief", h.min() / .03937, h.max() / .03937, "mm")
    for v, d in zip(b.verts, h): v.co += v.normal * float(d) * IN
    me = bpy.data.meshes.new(n + "_relief"); b.to_mesh(me); b.free()
    for mt in o.data.materials: me.materials.append(mt)
    me.shade_smooth(); me.set_sharp_from_angle(angle=.6); o.data = me
bpy.ops.wm.save_as_mainfile(filepath=dst)
