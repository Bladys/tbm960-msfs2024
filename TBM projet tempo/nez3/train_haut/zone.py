"""zone.py -- fichier.blend x0 x1 y0 y1 a0 a1 : objets qui ont des sommets ou des faces dans la boite (repere H, pouces)"""
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; b = [float(v) for v in A[1:7]]; bpy.ops.wm.open_mainfile(filepath=A[0]); R = []
for o in bpy.context.scene.objects:
    if o.type != "MESH" or not len(o.data.vertices): continue
    n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); m = np.array(o.matrix_world); v = (v @ m[:3, :3].T + m[:3, 3]) / .0254; h = np.c_[v[:, 0], v[:, 2], -v[:, 1]]
    k = np.all((h >= [b[0], b[2], b[4]]) & (h <= [b[1], b[3], b[5]]), axis=1)
    if k.any(): q = h[k]; R.append((int(k.sum()), o.name, o.get("os", ""), q.min(0).round(2).tolist(), q.max(0).round(2).tolist()))
for r in sorted(R, reverse=True): print("ZONE", *r)
