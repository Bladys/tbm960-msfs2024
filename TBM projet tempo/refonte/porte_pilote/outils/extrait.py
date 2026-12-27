# sort les sommets, faces et normales par coin de la garniture haute.  bl extrait.py <blend> <sortie.npz>
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); o = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("PP_GARNITURE_HAUT")][0]; me = o.data
V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); N = np.array([l.vector[:] for l in me.corner_normals]); print(o.name, len(me.polygons), {len(p.vertices) for p in me.polygons}, o.matrix_world)
np.savez(a[1], V=V.reshape(-1, 3), F=F.reshape(-1, 3), N=N)
