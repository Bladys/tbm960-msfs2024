import sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils")
import json, os
def sommets(f):
    d = json.load(open(f, encoding="utf-8")); b = open(os.path.join(os.path.dirname(f), d["buffers"][0]["uri"]), "rb").read(); N = d["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; R = []
    def monde(i):
        M = np.eye(4); n = N[i]
        if "matrix" in n: M = np.array(n["matrix"], float).reshape(4, 4).T
        else:
            if "scale" in n: M[:3, :3] = np.diag(n["scale"])
            if "rotation" in n:
                x, y, z, w = n["rotation"]; Q = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); M[:3, :3] = Q @ M[:3, :3]
            M[:3, 3] = n.get("translation", [0, 0, 0])
        return monde(par[i]) @ M if i in par else M
    for i, n in enumerate(N):
        if "mesh" not in n: continue
        M = monde(i)
        for p in d["meshes"][n["mesh"]]["primitives"]:
            a = d["accessors"][p["attributes"]["POSITION"]]; lo, hi = np.array(a["min"]), np.array(a["max"])
            for k in range(8): R.append(M[:3, :3] @ np.where([(k >> j) & 1 for j in range(3)], hi, lo) + M[:3, 3])
    return np.array(R)
A = "H:/TBM 980/TBM 960/TBM projet tempo/"
for nom, d, n in (("FUSELAGE", A + "avion/projet/model/", 5), ("POSTE", A + "poste/sortie/model/", 4)):
    for q in range(n):
        P = sommets(d + "TBM960_%s_LOD%d.gltf" % (nom, q)); lo, hi = P.min(0), P.max(0); print(nom, q, "boite", np.round(lo, 3), np.round(hi, 3), "demi-diagonale", round(float(np.linalg.norm(hi - lo)) / 2, 3))
