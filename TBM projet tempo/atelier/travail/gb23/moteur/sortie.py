import sys
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects["MOT_ECHAPPEMENT"]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000
b = c[c[:, 1] < 122]; print("SORTIE", len(b), b.min(0).round(1), b.max(0).round(1), b.mean(0).round(1))
