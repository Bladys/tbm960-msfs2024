import sys; sys.path.insert(0, "refonte/avion/src"); sys.dont_write_bytecode = True
import numpy as np
from gltf_np import Modele
D = sys.argv[1]
for m in ("FUSELAGE", "PORTES", "EMPENNAGE", "CABINE"):
    for q in (1, 3, 4):
        b = Modele("%s/TBM960_%s_LOD%d.gltf" % (D, m, q)); tot = sans_n = sans_t = grand = 0; cl = set()
        for n in b.N:
            if "mesh" not in n: continue
            for p in b.j["meshes"][n["mesh"]]["primitives"]:
                A = p["attributes"]; cl |= set(A); P = b.lit(A["POSITION"]).astype(float); N = b.lit(A["NORMAL"]).astype(float); U = b.lit(A["TEXCOORD_0"]).astype(float); T = b.lit(A["TANGENT"]).astype(float) if "TANGENT" in A else None
                k = np.unique(np.c_[np.round(P * 1e6), np.round(U * 1e6)], axis=0, return_inverse=True)[1].reshape(-1); tot += len(P); sans_n += len(P) - (k.max() + 1); o = np.argsort(k, kind="stable"); e = k[o][1:] == k[o][:-1]; d = np.linalg.norm(N[o][1:] - N[o][:-1], axis=1)[e]; grand += (d > .02).sum()
        print(m, q, tot, "sommets ; meme place et meme image", sans_n, "dont normale a plus de 1 degre", grand, sorted(cl) if q == 1 else "")
