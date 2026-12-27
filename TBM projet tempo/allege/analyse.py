# Tableau par noeud : combien de triangles sous chaque seuil de pixels. python analyse.py <module> <niveau> <lots>
import sys, os, numpy as np, scene as S
from gltf_np import Modele
MOD, Q, LOTS = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(","); m = Modele(os.path.join(S.MODELES, "%s_LOD%d.gltf" % (MOD, Q))); z = {}
for l in LOTS:
    f = np.load(os.path.join(S.TRAVAIL, "px_%s_L%d_%s_g1.npz" % (MOD[7:], Q, l)))
    for k in f.files: z[k] = z.get(k, 0) + f[k]
s = np.zeros(7, np.int64); print("%-26s %-22s" % (MOD, "lots " + "+".join(LOTS)) + "".join("%9s" % x for x in ("total", "0 px", "1", "2-4", "5-19", "20-99", "pixels")))
for i, n in enumerate(m.N):
    if "mesh" not in n: continue
    for k, p in enumerate(m.j["meshes"][n["mesh"]]["primitives"]):
        c = "%d_%d" % (i, k)
        if c not in z: continue
        x = z[c]; r = np.array([len(x), (x == 0).sum(), (x == 1).sum(), ((x > 1) & (x < 5)).sum(), ((x > 4) & (x < 20)).sum(), ((x > 19) & (x < 100)).sum(), x.sum()]); s += r; print("%-26s %-22s" % (n["name"], m.j["materials"][p["material"]]["name"]) + "".join("%9d" % y for y in r))
print("%-49s" % "TOTAL" + "".join("%9d" % y for y in s))
