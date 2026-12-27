# pieces declarees ouvertes (ouvert=1) et longueur de leurs bords libres ; bl ouvertes.py <commun>
import sys; sys.dont_write_bytecode = True
i = sys.argv.index("--"); CO = sys.argv[i + 1]; sys.path.insert(0, CO)
import chemin, famille as FA, numpy as np, importlib, bpy, collections
P = importlib.import_module("pieces_gb23_chassis"); L = P.pieces(); print(len(L), "objets")
for d in L:
    p = d["p"]
    if hasattr(p, "data"): V = np.array([v.co for v in p.data.vertices]) / .0254; F = [tuple(f.vertices) for f in p.data.polygons]
    else: V, F = np.asarray(p.v), [tuple(f) for f in p.f]
    K = np.unique((V * 2000).round().astype(int), axis=0, return_inverse=True)[1].reshape(-1); c = collections.Counter(tuple(sorted((int(K[f[j]]), int(K[f[(j + 1) % len(f)]])))) for f in F for j in range(len(f))); n = sum(1 for (a, b), k in c.items() if k == 1 and a != b)
    if d.get("ouvert") or d.get("creux") or n: print("%-30s ouvert=%s creux=%s  bords libres %d / %d aretes" % (d["nom"], d.get("ouvert", 0), d.get("creux", 0), n, len(c)))
