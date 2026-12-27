# -*- coding: utf-8 -*-
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]
def lit(f):
    bpy.ops.wm.open_mainfile(filepath=f); D = {}
    for o in bpy.data.objects:
        if o.type == "MESH": c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); D[o.name] = (c.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3], len(o.data.polygons))
    return D
a, b = lit(A[0]), lit(A[1]); print("objets", len(a), len(b), "seulement dans l'un", sorted(set(a) ^ set(b)))
for n in sorted(set(a) & set(b)):
    p, q = a[n], b[n]
    if p[0].shape != q[0].shape: print("DIFF", n, "sommets", len(p[0]), len(q[0]), "faces", p[1], q[1])
    else:
        e = np.abs(p[0] - q[0]).max() * 1000
        if e > 1e-3: print("DIFF", n, "ecart max %.4f mm" % e)
print("compare")
