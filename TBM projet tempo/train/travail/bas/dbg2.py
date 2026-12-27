import sys, bpy, numpy as np
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; sys.path[:0] = [B + "src", B + "travail/bas"]
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import cotes_train as K, pieces_train_bas as P
IN = .0254; o = bpy.data.objects["BAS_FOURCHE"]; W = np.array(o.matrix_world); I = np.linalg.inv(np.array(K.T2H)); me = o.data; V = np.array([v.co for v in me.vertices]) @ W[:3, :3].T + W[:3, 3]; V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / IN; V = V @ I[:3, :3].T + I[:3, 3]; me.calc_loop_triangles(); A = BVHTree.FromPolygons(V.tolist(), [list(t.vertices) for t in me.loop_triangles])
print("PIVOT", P.YB, P.ZB)
def d(p):
    r = A.find_nearest(Vector(p)); return (Vector(p) - r[0]).dot(r[1]), r[0], r[1]
for nom, L, R in (("goutte", [(1.08, 8.55, 3.00), (1.09, 8.38, 2.87), (1.08, 8.255, 2.69)], [.022, .028, .048]), ("fil", [(-1.085, 8.56, 3.00), (-1.095, 8.42, 2.905), (-1.092, 8.31, 2.79)], [.030, .028, .024])):
    L = np.array(L)
    for i in range(2):
        for t in np.linspace(0, 1, 6):
            p = L[i] * (1 - t) + L[i + 1] * t; r = R[i] * (1 - t) + R[i + 1] * t; e, q, n = d(p); print(nom, i, "%.1f" % t, p.round(3), "distance axe-surface %.3f rayon %.3f depasse %.3f" % (e, r, e + r), "normale %.2f %.2f %.2f" % tuple(n))
