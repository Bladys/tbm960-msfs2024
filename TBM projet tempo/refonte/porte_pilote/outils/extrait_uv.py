import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
o = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("PP_GARNITURE_HAUT")][0]; me = o.data
V = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); F = np.array([l.vertex_index for l in me.loops]); d = {}
for u in me.uv_layers: q = np.empty(len(me.loops) * 2); u.data.foreach_get("uv", q); d["uv_" + u.name] = q.reshape(-1, 2); print("uv", u.name)
for m in me.materials: print("mat", m.name, [(n.name, n.image.filepath if n.type == "TEX_IMAGE" and n.image else "") for n in m.node_tree.nodes])
np.savez(a[1], V=V, F=F, **d)
