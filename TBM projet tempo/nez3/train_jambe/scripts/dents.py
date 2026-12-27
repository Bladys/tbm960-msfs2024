import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_jambe/src")
import bpy, numpy as np, cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects["BAS_COLLIER"]; me = o.data; n = len(me.vertices); c = np.zeros(n * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]
c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; T = np.linalg.inv(K.T2H); c = c @ T[:3, :3].T + T[:3, 3]; m = [x.name for x in me.materials]; print(m); L = []
for p in me.polygons:
    q = c[list(p.vertices)]; g = q.mean(0); r = np.hypot(q[:, 0], q[:, 2]); rg = np.hypot(g[0], g[2])
    if 1.70 < rg < 1.95 and 14.34 < g[1] < 14.62: L.append((m[p.material_index], len(p.vertices), round(float(rg), 3), round(float(g[1]), 4), tuple(np.sort(r).round(3)), tuple(np.sort(q[:, 1]).round(4))))
import collections
print(len(L)); [print(k, v) for k, v in collections.Counter((a[0], a[1], a[2], a[3], a[4], a[5]) for a in L).most_common(24)]
