# Croisements entre deux familles de maillages (npz de lit_nez.py et lit_fus.py) : couples de triangles qui se coupent, et boite des triangles concernes.
import sys
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/coffre/src")
import file_attente
import numpy as np
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/coffre/"


def charge(f, pre):
    z = np.load(W + f); D = {}
    for k in z.files:
        n = k[:-2]
        if k.endswith("|v") and (not pre or any(n.startswith(p) for p in pre)): D[n] = (z[k].astype(float), z[n + "|t"])
    return D


a = charge(A[0], A[1].split(",") if A[1] != "-" else []); b = charge(A[2], A[3].split(",") if A[3] != "-" else []); sauf = set(A[4].split(",")) if len(A) > 4 else set()
B = {n: BVHTree.FromPolygons(v.tolist(), t.tolist()) for n, (v, t) in b.items()}
for n, (v, t) in sorted(a.items()):
    if n in sauf: continue
    T = BVHTree.FromPolygons(v.tolist(), t.tolist())
    for m, (w, s) in sorted(b.items()):
        if m in sauf or (A[0] == A[2] and m <= n): continue
        if (v.min(0) > w.max(0)).any() or (w.min(0) > v.max(0)).any(): continue
        o = T.overlap(B[m])
        if o:
            i = np.array(o); p = v[t[i[:, 0]]].reshape(-1, 3); q = w[s[i[:, 1]]].reshape(-1, 3); lo = np.maximum(p.min(0), q.min(0)); hi = np.minimum(p.max(0), q.max(0)); print("CROISE %-26s %-24s %4d couples  x %.2f..%.2f  y %.2f..%.2f  a %.2f..%.2f" % (n, m, len(o), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
print("fini", len(a), len(b))
