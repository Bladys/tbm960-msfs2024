# trajet du bouchon, demi-image par demi-image, porte gauche ouverte : croisements et plus petite distance
import bpy, sys, numpy as np
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[0]); IN = .0254
from mathutils import Vector; from mathutils.bvhtree import BVHTree
import articulations as AR
d = np.load(A[1]); print("TRAJET", {k: d[k].shape for k in d.files}, AR.CHEMIN_BOUCHON[-1]); Q, tq = d["Q"], [tuple(int(i) for i in t) for t in d["T"]]; V, F = d["V"], d["F"]; P = np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0.)))
B = BVHTree.FromPolygons(V.tolist(), [tuple(int(i) for i in t) for t in F]); e = np.array([(a, b) for t in tq for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))])
def mat(M): M = np.array(M); return P @ M[:3, :3] @ P.T, P @ M[:3, 3] / IN
R0, t0 = mat(AR.pose_bouchon(0)); m = []
for i in np.arange(30, 100.5, .5):
    R1, t1 = mat(AR.pose_bouchon(float(i))); q = (Q - t0) @ R0 @ R1.T + t1; T = BVHTree.FromPolygons(q.tolist(), tq); n = len(T.overlap(B)); s = np.concatenate([q, q[e].mean(1)]); h = min((B.find_nearest(Vector(p), 3.0)[3] or 9) for p in s.tolist()); m.append((float(i), n, round(h, 3)))
print("TRAJET croisements de 46 a 100 :", [x for x in m if x[1] and x[0] >= 46]); print("TRAJET croisements avant 46 :", [x for x in m if x[1] and x[0] < 46][:12]); print("TRAJET distances 60 a 100 :", [(x[0], x[2]) for x in m if x[0] >= 60 and x[0] % 2 == 0]); print("TRAJET pres de la fin :", [(x[0], x[2]) for x in m if x[0] >= 86])
