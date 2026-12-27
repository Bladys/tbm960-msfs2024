# parite.py <blend> : liste les traversees des rayons de controle issus du graisseur de l'axe inferieur, dans le compas inferieur, a deux compressions
import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas"); import bpy
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import cotes_train as K, t31 as T
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; P = {}
for n in ("BAS_BOULON_BAS", "BAS_COMPAS_BAS"):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); P[n] = (c, t.reshape(-1, 3), o["os"])
c, t, g = P["BAS_COMPAS_BAS"]; b = BVHTree.FromPolygons(c.tolist(), t.tolist()); L = np.linalg.inv(K.T2H @ T.LOC["COMPAS_BAS"]); d = Vector((.3713, .7319, .5714)).normalized()
for comp in (0, 1.6, 2.3):
    M = K.etat(1, comp, 0, 0); v, _, h = P["BAS_BOULON_BAS"]; R = np.linalg.inv(M[g]) @ M[h]; w = v @ R[:3, :3].T + R[:3, 3]; q = w @ L[:3, :3].T + L[:3, 3]; k = np.nonzero((q[:, 0] > 1.35) & (q[:, 0] < 1.75) & (np.hypot(q[:, 1], q[:, 2]) < .2))[0]; bad = []
    for i in k:
        o = Vector(w[i]); H = []
        while len(H) < 40:
            r = b.ray_cast(o, d)
            if r[0] is None: break
            H.append((round((r[0] - Vector(w[i])).length, 5), r[2], round(r[1].dot(d), 2), np.round(L[:3, :3] @ np.array(r[0]) + L[:3, 3], 3).tolist())); o = r[0] + d * 1e-4
        if len(H) % 2: bad.append((i, np.round(q[i], 3).tolist(), H))
    print("COMP", comp, "points", len(k), "impairs", len(bad)); [print("  ", x) for x in bad[:4]]
