import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/outils"); os.environ["TBM960_COPIE"] = "final"
import numpy as np, cabine as C, porte, gltf_ecrit, morceaux as MO
from collections import Counter
for q in (0, 1, 2):
    for src in (C.SRC + "model", "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/x"):
        f = "%s/TBM960_PORTES_LOD%d.gltf" % (src, q)
        if not os.path.exists(f): continue
        d = gltf_ecrit.Doc(f); t = C.MO.positions(d)["PORTE_PILOTE_MESH"]; me = [d.j["meshes"][n["mesh"]] for n in d.j["nodes"] if n["name"] == "PORTE_PILOTE_MESH"][0]
        for p in me["primitives"]:
            X, T, K = C.prend(d, p, t); g = porte.buse(X, T); m = d.j["materials"][p["material"]]["name"]
            if g.any(): V = X[T[g]][:, :, :3]; gr = MO.groupes(X[:, :3], T); ng = np.unique(gr[g]); print(q, m, "touche", int(g.sum()), "sur", len(T), "boite", V.min((0, 1)).round(2), V.max((0, 1)).round(2), "morceaux", [(int(k), int((gr == k).sum()), int((g & (gr == k)).sum())) for k in ng[:8]])
