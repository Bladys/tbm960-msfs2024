import sys, os; sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import chemin, file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K, mouv_gpu_cable as C
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0]); S_J = C.PAS * (len(C.FIXE) - 1)
def geom(o):
    me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); me.calc_loop_triangles(); t = np.zeros(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, t.reshape(-1, 3)
b, tb = geom(bpy.data.objects["CABLE_SOUPLE"]); q, tq = geom(bpy.data.objects["CABLE_SOUPLE_TIRETS"]); q0 = q.reshape(-1, 4, 3)
s = K.poids("CABLE", q0.mean(1)) @ C.S_OS; P = K.poids("CABLE", b) @ C.S_OS; r = np.unique(np.round(P, 1)); r = [x for i, x in enumerate(r) if i == 0 or x - r[i - 1] > .25]; print("S_J", round(S_J, 1), len(r), "anneaux du brin (depuis S_J) :", [float(x) for x in r])
R = {}
for v in (0., .3, .55, .8, 1.0):
    tu = BVHTree.FromPolygons(K.deforme("CABLE", v, b).tolist(), tb.tolist()); d = K.deforme("CABLE", v, q).reshape(-1, 4, 3); H = []
    for z in d:
        h = [(Vector(x) - (r_ := tu.find_nearest(Vector(x)))[0]).dot(r_[1]) for x in np.vstack([z, z.mean(0)])]; H.append((min(h), max(h)))
    R[v] = np.array(H)
for i in np.argsort(s): print("s %5.1f " % s[i], "  ".join("v%.2f %.3f/%.3f" % (v, *R[v][i]) for v in R))
