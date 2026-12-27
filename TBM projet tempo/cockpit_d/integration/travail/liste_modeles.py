"""liste_modeles.py <dossier model> <MODELE,...> [niveau] : noeuds a maillage, matieres, triangles, boites (pouces H)"""
import sys, os, json
import numpy as np
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle", "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/outils"]
import gltf_ecrit, morceaux as MO
d0, L = sys.argv[1], sys.argv[2].split(","); q = int(sys.argv[3]) if len(sys.argv) > 3 else 0
for m in L:
    d = gltf_ecrit.Doc("%s/%s_LOD%d.gltf" % (d0, m, q)); j = d.j; t = MO.positions(d); print("== %s : %d noeuds, %d matieres, %d animations" % (m, len(j["nodes"]), len(j["materials"]), len(j.get("animations", []))))
    for n in j["nodes"]:
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            A = j["accessors"][p["attributes"]["POSITION"]]; lo, hi = np.array(A["min"]) / .0254 + t[n["name"]], np.array(A["max"]) / .0254 + t[n["name"]]
            if hi[2] < -175 or lo[2] > -90: continue
            print("  %-26s %-28s %7d tri  x %6.1f %6.1f  y %6.1f %6.1f  a %7.1f %7.1f" % (n["name"], j["materials"][p["material"]]["name"], j["accessors"][p["indices"]]["count"] // 3, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
