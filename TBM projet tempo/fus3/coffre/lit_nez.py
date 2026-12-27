# Lit, dans le fichier du moteur, les boites des objets proches de la baie de parc et du passage de cloison (repere H, pouces), et enregistre leurs maillages.
import sys
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/coffre/src")
import file_attente
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=A[0], load_ui=False)
D = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); W = np.array(o.matrix_world); c = c.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    if not len(c): continue
    c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; lo, hi = c.min(0), c.max(0)
    tag = ""
    if hi[0] > 8 and lo[0] < 24 and lo[1] < -14 and hi[1] > -26 and lo[2] < -64: tag += " GPU"
    if lo[2] < -73.0: tag += " COFFRE"
    if tag:
        print("OBJ %-28s x %7.2f %7.2f  y %7.2f %7.2f  a %7.2f %7.2f  v %d%s" % (o.name, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], len(c), tag))
        me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); D[o.name + "|v"] = c.astype(np.float32); D[o.name + "|t"] = t.reshape(-1, 3).astype(np.int32)
np.savez_compressed(A[1], **D)
