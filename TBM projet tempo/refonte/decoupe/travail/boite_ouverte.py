# boite des portes sur toute leur course (fermees et ouvertes) et distance d'affichage du niveau 0 selon la taille retenue
import sys, os, json; sys.path.insert(0, "refonte/decoupe"); from rapide import SC; import numpy as np, decoupe as DC
D = sys.argv[1]; from gltf_np import Modele
for m in DC.MODELES:
    M = Modele(D + "/%s_LOD0.gltf" % m); n = sum(M.j["accessors"][p["attributes"]["POSITION"]]["count"] for N in M.N if "mesh" in N for p in M.j["meshes"][N["mesh"]]["primitives"]); L = {a["name"]: max(float(M.lit(s["input"])[-1]) for s in a["samplers"]) for a in M.j.get("animations", [])}; B = []
    for t in (0, .25, .5, .75, 1): X = np.concatenate([s["V"] for s in SC.charge([m[7:]], {m[7:]: {k: v * t for k, v in L.items()}}, niveau=0, dossier=D) if not s["noeud"].startswith(("GPU_CABLE", "CABLE_"))]); B.append((X.min((0, 1)), X.max((0, 1))))
    f = B[0]; lo, hi = np.min([b[0] for b in B], 0), np.max([b[1] for b in B], 0); r0, r1 = [np.linalg.norm(np.array(b) - np.array(a)) / 2 for a, b in ((f[0], f[1]), (lo, hi))]
    print(m, n, "sommets ; fermee %s %s rayon %.3f ; toute la course %s %s rayon %.3f" % (f[0].round(2), f[1].round(2), r0, lo.round(2), hi.round(2), r1))
    for r in (r0, r1): print("     rayon %.3f : niveau 0 jusqu'a" % r, ", ".join("%s %.1f m (plancher %.1f %%)" % (g, r / np.sin(np.arctan(DC.plancher(n, g) / 254.7)), DC.plancher(n, g)) for g in ("ultra", "haut", "moyen")))
    t13 = lambda r: 254.7 * np.tan(np.arcsin(r / 13.0))
    for r in (r0, r1):
        for g in ("ultra", "haut", "moyen"): N = np.arange(20000, 400000, 500); ok = N[[DC.plancher(int(x), g) <= t13(r) for x in N]]; print("     pour 13 m en %s avec un rayon de %.2f m : %d sommets au plus" % (g, r, ok.max() if len(ok) else 0))
