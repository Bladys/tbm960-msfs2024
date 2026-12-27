import sys; sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; S = W + "/nez3/train_haut/src"; sys.path.insert(0, S)
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
bpy.ops.wm.open_mainfile(filepath=W + "/nez3/train_haut/t/tout_b.blend")
def T(n):
    o = bpy.data.objects[n]; m = np.array(o.matrix_world); v = np.array([q.co for q in o.data.vertices]) @ m[:3, :3].T + m[:3, 3]; h = np.c_[v[:, 0], v[:, 2], -v[:, 1]] / .0254; return h, BVHTree.FromPolygons(h.tolist(), [tuple(f.vertices) for f in o.data.polygons]), o.get("os")
print("RAY gaines", [o.name for o in bpy.data.objects if "GAINE" in o.name])
h, t, _ = T("PUITS_GAINE") if "PUITS_GAINE" in bpy.data.objects else T([o.name for o in bpy.data.objects if "GAINE" in o.name][0])
for a in (-74.12, -74.4, -74.9, -75.05, -75.2, -75.4):
    L = []
    for x in np.arange(3.9, 6.6, .3):
        r = t.ray_cast(Vector((x, -21, a)), Vector((0, 1, 0))); L.append((round(float(x), 1), None if r[0] is None else round(r[0][1], 2)))
    print("RAY a", a, L)
h, t, os_ = T("BAS_FOURCHE"); M = K.etat(0., None, 0, 0)[os_]; q = h @ M[:3, :3].T + M[:3, 3]; k = (q[:, 2] < -74) & (q[:, 2] > -76.5) & (q[:, 1] > -19.5) & (q[:, 1] < -15) & (q[:, 0] > 2)
print("RAY fourche rentree : x max par hauteur", [(y, round(float(q[k & (abs(q[:, 1] - y) < .4)][:, 0].max()), 2) if (k & (abs(q[:, 1] - y) < .4)).any() else None) for y in (-19, -18.5, -18, -17.5, -17, -16.5, -16)])
