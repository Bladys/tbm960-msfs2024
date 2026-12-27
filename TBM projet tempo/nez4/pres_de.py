# pieces du moteur et du train pres d'un point : python (Blender) ; liste des objets dont un sommet est a moins de r pouces de (x, y, s)
import sys, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); r = float(A[2]); P = [np.array([float(v) for v in q.split(",")]) for q in A[1].split(";")]
for p in P:
    c = np.array([p[0], p[1], -3.85 - p[2]]); L = []
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        v = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; h = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / .0254
        d = np.sqrt(((h - c) ** 2).sum(1)); k = d < r
        if k.any(): q = h[k]; L.append((d.min(), o.name, q.min(0).round(2).tolist(), q.max(0).round(2).tolist()))
    print("PRES", p.tolist())
    for d, n, a, b in sorted(L): print("PRES  %.2f %-24s x %.2f..%.2f y %.2f..%.2f s %.2f..%.2f" % (d, n, a[0], b[0], a[1], b[1], -3.85 - b[2], -3.85 - a[2]))
