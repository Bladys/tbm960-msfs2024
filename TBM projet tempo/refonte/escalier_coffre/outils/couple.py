"""ou se coupent deux pieces, etat ferme.  bl couple.py -- <blend> A B"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def lit(n):
    o = bpy.data.objects[n]; m = o.data; m.calc_loop_triangles(); V = np.array([o.matrix_world @ v.co for v in m.vertices]); T = np.array([t.vertices[:] for t in m.loop_triangles]); M = [m.materials[t.material_index].name if m.materials else "" for t in m.loop_triangles]; return V, T, M
a, b = lit(A[1]), lit(A[2]); X = BVHTree.FromPolygons(a[0].tolist(), a[1].tolist()).overlap(BVHTree.FromPolygons(b[0].tolist(), b[1].tolist()))
c = lambda q, i: (q[0][q[1][i]].mean(0) / IN)[[0, 2, 1]] * [1, 1, -1]
print("COUPLE", A[1], A[2], len(X), "paires")
for n, q, k in ((A[1], a, 0), (A[2], b, 1)):
    I = sorted({x[k] for x in X}); P = np.array([c(q, i) for i in I])
    print("COUPLE", n, len(I), "triangles ; min", P.min(0).round(2), "max", P.max(0).round(2)); print("COUPLE", "\n".join(str(p.round(2)) + " " + q[2][i] for p, i in list(zip(P, I))[:30]))
