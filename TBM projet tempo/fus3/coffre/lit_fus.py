# Enregistre dans un .npz les maillages (repere H, pouces) des objets dont le nom commence par un des prefixes donnes.
import sys
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/coffre/src")
import file_attente
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0], load_ui=False)
D = {}; P = A[2].split(","); n = 0
for o in bpy.data.objects:
    if o.type != "MESH" or not any(o.name.startswith(p) for p in P): continue
    me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); W = np.array(o.matrix_world); c = c.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    if not len(c): continue
    c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); D[o.name + "|v"] = c.astype(np.float32); D[o.name + "|t"] = t.reshape(-1, 3).astype(np.int32); n += 1
np.savez_compressed(A[1], **D); print("objets", n)
