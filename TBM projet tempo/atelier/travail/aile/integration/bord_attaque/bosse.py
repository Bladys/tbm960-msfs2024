# dissymétrie gauche / droite du fuselage de référence près du karman de l'aile ; et contour du mastic du radar dans le modèle
import bpy, sys, numpy as np
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); L = []; bpy.context.view_layer.update()
def lis(o):
    n = len(o.data.vertices); v = np.empty(3 * n); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = (v @ M[:3, :3].T + M[:3, 3]) / .0254; return np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
for o in bpy.data.objects:
    if o.type != "MESH" or not len(o.data.vertices): continue
    V = lis(o); k = (np.abs(V[:, 0]) > 24) & (np.abs(V[:, 0]) < 38) & (V[:, 2] < -128) & (V[:, 2] > -190) & (V[:, 1] < 0) & (V[:, 1] > -30)
    if k.any(): L.append((o, V, k))
print("pièces près du karman :", [(o.name, int(k.sum())) for o, V, k in L][:20])
P, F, noms = [], [], []; n = 0
for o, V, k in L:
    for q in o.data.polygons: P_ = [n + i for i in q.vertices]; F.append(P_); noms.append(o.name)
    P.append(V); n += len(V)
P = np.vstack(P); T = BVHTree.FromPolygons([Vector(p) for p in P], F); R = []
for o, V, k in L:
    if "KARMAN_CARENAGE" not in o.name: continue
    for p in V[k]:
        h = T.find_nearest(Vector((-p[0], p[1], p[2]))); d = h[3] if h[0] is not None else 9
        if d > .03: R.append((round(d, 3), o.name, tuple(np.round(p, 2))))
R.sort(reverse=True); print("sommets sans jumeau à .03 in près :", len(R)); [print("  ", r) for r in R[:14]]
