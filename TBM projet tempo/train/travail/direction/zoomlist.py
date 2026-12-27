import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, numpy as np
import cotes_train as K
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/corps.blend"); S = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); B = np.array(o.matrix_world); V = V.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / .0254; me.calc_loop_triangles(); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", F); T = np.c_[V, np.ones(len(V))] @ np.asarray(K.H2T, float).T; print("%-26s %6d  T %s .. %s" % (o.name, len(F) // 3, np.round(T[:, :3].min(0), 2), np.round(T[:, :3].max(0), 2))); S[o.name + "|V"] = V; S[o.name + "|F"] = F.reshape(-1, 3)
np.savez_compressed("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/corps.npz", **S)
