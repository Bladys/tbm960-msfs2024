# saillie d'une piece au-dessus d'une autre, sommet par sommet : <blend> <piece> <support> ...
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
np.set_printoptions(precision=4, suppress=True, linewidth=220)
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0], load_ui=False); IN = .0254
def lire(nom):
    R = [o for o in bpy.data.objects if o.type == "MESH" and (o.name == nom or o.name.startswith(nom + ".")) or o.get("nom") == nom]; o = R[0]; M = np.array(o.matrix_world); V = np.array([v.co for v in o.data.vertices]); V = V @ M[:3, :3].T + M[:3, 3]; X = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / IN; return o, X
for k in range(1, len(a), 2):
    o, X = lire(a[k]); s, Y = lire(a[k + 1]); B = BVHTree.FromPolygons(Y.tolist(), [tuple(p.vertices) for p in s.data.polygons]); H = []
    for x in X:
        q, n, i, d = B.find_nearest(x.tolist()); v = x - np.array(q); H.append(float(v @ np.array(n)))
    H = np.array(H); print(a[k], "sur", a[k + 1], "sommets", len(X), "saillie min %.4f max %.4f" % (H.min(), H.max()))
    if len(a) == 3:
        o_ = np.argsort(X[:, 0])
        for j in o_: print("  x %.2f a %.2f  h %.4f" % (X[j, 0], X[j, 2], H[j]))
sys.stdout.flush(); import os; os._exit(0)
