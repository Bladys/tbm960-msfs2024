import sys, os, numpy as np, bpy
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SF = os.path.join(R, "avion", "src", "fuselage"); sys.path[:0] = [SF, os.path.dirname(SF)]
bpy.ops.wm.open_mainfile(filepath=A[0], load_ui=False)
with bpy.data.libraries.load(A[1], link=False) as (x, y): y.objects = [n for n in x.objects if n.startswith("KARMAN_CARENAGE_FERMETURE")]
V0 = {}
for o in y.objects: V0[o.name.split(".")[0].replace("_MESH", "")] = (np.array([v.co for v in o.data.vertices]) / .0254, len(o.data.polygons)); o.name = "VIEUX_" + o.name; o.data.name = "VIEUX_" + o.data.name
import fermeture_karman as FK; FK.ajoute()
from mathutils.kdtree import KDTree
for c in "GD":
    o = bpy.data.objects["KARMAN_CARENAGE_FERMETURE_" + c]; P = np.array([v.co for v in o.data.vertices]) / .0254; Q, n = V0.get("KARMAN_CARENAGE_FERMETURE_" + c, (None, 0)); print(o.name, len(o.data.polygons), "avant", n)
    if Q is not None:
        t = KDTree(len(Q)); [t.insert(q, i) for i, q in enumerate(Q)]; t.balance(); d = np.array([t.find(p)[2] for p in P]) * 25.4; print("   distance aux anciens points mm : p50 %.2f p95 %.2f max %.2f" % (np.median(d), np.percentile(d, 95), d.max()))
    if Q is not None:
        k = np.nonzero(d > 2)[0]; H = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); X, Y = H(P), H(Q); np.set_printoptions(precision=2, suppress=True, linewidth=200); print("points loin :", len(k), "a", X[k, 2].min() if len(k) else "", X[k, 2].max() if len(k) else ""); print(X[k][:8])
        for a in sorted(set(np.round(X[k, 2], 3)))[:4]: m, n = np.abs(X[:, 2] - a) < .01, np.abs(Y[:, 2] - a) < .3; print("a", a, "neuf", X[m][:, :2][:22].tolist()); print("    vieux", Y[n][:, :3][:24].tolist())
