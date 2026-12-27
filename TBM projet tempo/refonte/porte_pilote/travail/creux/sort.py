# sort toutes les pieces de la porte et du cadre en npz (reperes H).  bl sort.py <blend> <npz>
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); D = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); M = np.array(o.matrix_world); V = (V @ M[:3, :3].T + M[:3, 3]) / .0254; T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T)
    D[o.name + "|V"] = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; D[o.name + "|T"] = T.reshape(-1, 3); print(o.name, len(T) // 3)
np.savez(a[1], **D)
