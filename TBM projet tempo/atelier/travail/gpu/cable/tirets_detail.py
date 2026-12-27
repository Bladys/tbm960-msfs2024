import sys, os; sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import chemin, file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K, mouv_gpu_cable as C
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0])
def geom(o):
    me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, t.reshape(-1, 3)
b, tb = geom(bpy.data.objects["CABLE_SOUPLE"]); q, tq = geom(bpy.data.objects["CABLE_SOUPLE_TIRETS"]); q0 = q.reshape(-1, 4, 3); X = np.array([m[:3, 3] for m in C.OS_SOL])
w = K.poids("CABLE", q0.mean(1)); s = w @ C.S_OS
P = K.poids("CABLE", b) @ C.S_OS; print("anneaux du brin :", sorted({round(float(x), 1) for x in P}))
for v in (.3, .5, .7, 1.0):
    tu = BVHTree.FromPolygons(K.deforme("CABLE", v, b).tolist(), tb.tolist()); d = K.deforme("CABLE", v, q).reshape(-1, 4, 3); H = []
    for z in d:
        e = np.vstack([z, z.mean(0), (z + np.roll(z, -1, 0)) / 2]); h = []
        for x in e: r = tu.find_nearest(Vector(x)); h.append((Vector(x) - r[0]).dot(r[1]))
        H.append((min(h), max(h)))
    H = np.array(H); k = np.argsort(H[:, 0])[:10]; print("v", v, "| les plus enfonces (abscisse, bas, haut) :", [(round(float(s[i]), 1), round(H[i, 0], 3), round(H[i, 1], 3)) for i in k])
