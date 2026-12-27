# plus petite distance (pouces) entre deux pieces dans un etat : ecart.py -- <blend> pieceA pieceB cle=val ...   (surfaces echantillonnees, sommets contre faces dans les deux sens)
import bpy, sys, os, numpy as np
sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu"]
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); et = {a.split("=")[0]: float(a.split("=")[1]) for a in A[3:]}; M = K.etat(**et)
def pr(n):
    o = bpy.data.objects[n]; me = o.data; B = np.array(o.matrix_world); c = np.array([v.co[:] for v in me.vertices]) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; me.calc_loop_triangles(); t = np.array([x.vertices[:] for x in me.loop_triangles])
    R = np.eye(4) if o["os"] in K.CHAINES else M[o["os"]]; c = c @ R[:3, :3].T + R[:3, 3]; T = c[t]; w = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 5) for b in np.linspace(0, 1, 5) if a + b <= 1]); return BVHTree.FromPolygons(c.tolist(), t.tolist()), np.einsum("wk,tkj->twj", w, T).reshape(-1, 3)
a, b = pr(A[1]), pr(A[2]); r = []
for (x, _), (_, p) in ((a, b), (b, a)):
    for v in p:
        h = x.find_nearest(Vector(v)); r.append((h[3], *v))
r.sort(); print("ECART %s / %s : %.3f in (%.1f mm) en (%.1f, %.1f, %.1f)" % (A[1], A[2], r[0][0], r[0][0] * 25.4, *r[0][1:]))
