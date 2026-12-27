# boîtes englobantes en mm, repère (x gauche, h, a avant)
import sys
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0])
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or "os" not in o: continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000
    print("BOITE %-24s %-8s x %6.0f %6.0f  h %6.0f %6.0f  a %6.0f %6.0f" % (o.name, o["os"], c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), c[:, 2].min(), c[:, 2].max()))
