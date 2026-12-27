# sommets et triangles des objets EQ_ et des etiquettes, en pouces dans H, vers eq_mesh.npz
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); D = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(("EQ_", "ETIQUETTE_")): continue
    m = o.data; m.calc_loop_triangles(); V = np.empty(3 * len(m.vertices)); m.vertices.foreach_get("co", V); V = V.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / .0254; T = np.empty(3 * len(m.loop_triangles), int); m.loop_triangles.foreach_get("vertices", T)
    D[o.name + "|V"] = V.astype(np.float32); D[o.name + "|T"] = T.reshape(-1, 3)
np.savez_compressed(a[1], **D); print("ecrit", len(D) // 2, "objets")
