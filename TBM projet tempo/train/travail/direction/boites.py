import sys; sys.dont_write_bytecode = True
import bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for o in bpy.data.objects:
    if o.type == "MESH" and any(k in o.name for k in a[1:]):
        c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; print("BOITE %-26s %-14s" % (o.name, o.get("os")), np.round(c.min(0), 2).tolist(), np.round(c.max(0), 2).tolist())
