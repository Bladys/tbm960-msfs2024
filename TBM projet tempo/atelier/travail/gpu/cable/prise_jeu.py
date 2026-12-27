import pickle, sys, os; sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]
import chemin, file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouv_gpu_cable as C
c, t = pickle.load(open(W + "travail/gpu/cable/prise_locale.pkl", "rb")); A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); R0 = np.linalg.inv(C.FICHE_SOL); arb = BVHTree.FromPolygons(c.tolist(), t.tolist())
for n in ("FICHE_TETE", "FICHE_CORPS", "FICHE_DOUILLES"):
    o = bpy.data.objects[n]; p = np.array([o.matrix_world @ v.co for v in o.data.vertices]); p = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1) / .0254; p = p @ R0[:3, :3].T + R0[:3, 3]; p = p[p[:, 2] < 1.55]; d = []
    for q in p:
        if n == "FICHE_DOUILLES" or abs(q[0]) > .3 or abs(q[1]) > .55: r = arb.find_nearest(Vector(q)); d.append(((Vector(q) - r[0]).dot(r[1]), tuple(np.round(q, 2))))
    d.sort(key=lambda z: z[0]); print(n, "jeu le plus petit (negatif = mord) :", [(round(a, 3), tuple(float(x) for x in b)) for a, b in d[:4]])
