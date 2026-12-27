# lance des rayons sur les pieces des voisins et rend la surface touchee (essai, hors livraison)
import sys, os, json
sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; K = .001; T = {}
for f in A[0].split(","):
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = [n for n in s.objects if n.startswith(("MOT_", "CAR_", "CHA_", "PUP_"))]
    for o in d.objects:
        if o and o.type == "MESH":
            c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3)[:, [0, 2, 1]] * [1, 1, -1] / K; T[o.name] = (BVHTree.FromPolygons(c.tolist(), [tuple(p.vertices) for p in o.data.polygons]), c.min(0), c.max(0))
print("pieces :", " ".join(sorted(T)))
for q in json.load(open(A[1], encoding="utf-8")):
    n, axe, sens, us, vs = q["piece"], q["axe"], q["sens"], q["u"], q["v"]
    if n not in T: print("ABSENTE", n); continue
    t, lo, hi = T[n]; print("\n%s  x %.1f..%.1f  h %.1f..%.1f  a %.1f..%.1f   %s" % (n, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], q.get("note", "")))
    autres = [k for k in range(3) if k != axe]; U, V = np.arange(*us), np.arange(*vs); print("   u=%s en colonnes, v=%s en lignes ; valeur %s" % ("xha"[autres[0]], "xha"[autres[1]], "xha"[axe])); print("        " + " ".join("%6.0f" % u for u in U))
    for v in V[::-1]:
        L = []
        for u in U:
            p = [0, 0, 0]; p[axe] = 2000.0 * sens; p[autres[0]], p[autres[1]] = u, v; d = [0, 0, 0]; d[axe] = -sens; r = t.ray_cast(Vector(p), Vector(d), 5000.0); L.append("     ." if r[0] is None else "%6.1f" % r[0][axe])
        print("%7.0f " % v + " ".join(L))
