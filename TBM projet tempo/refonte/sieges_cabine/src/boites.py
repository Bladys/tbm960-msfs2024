# -*- coding: utf-8 -*-
"""Liste noeud, matiere, triangles, boite (niveau 0) d'un module, dans mon dossier ; animations completes aussi."""
import sys, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
from gltf_np import Modele
T = "H:/TBM 980/TBM 960/TBM projet tempo/"
for m in ("COCKPIT", "FUSELAGE", "POSTE"):
    d = Modele(T + "cockpit_d/integration/projet/model/TBM960_%s_LOD0.gltf" % m); f = open(T + "refonte/sieges_cabine/src/noeuds_%s.txt" % m, "w", encoding="utf-8")
    for n, (i, k), ma, X, I in d.morceaux():
        V = X[np.unique(I)]; f.write("%-34s %-28s %6d t  x %.3f..%.3f  y %.3f..%.3f  z %.3f..%.3f\n" % (n, ma.get("name"), len(I), *np.c_[V.min(0), V.max(0)].ravel()))
    f.write("\n== animations (nom : noeuds bouges, duree s)\n")
    for a in d.j.get("animations", []): f.write("%s : %s, %.2f\n" % (a["name"], sorted({d.N[c["target"]["node"]]["name"] for c in a["channels"]}), max(float(d.lit(s["input"]).max()) for s in a["samplers"])))
    f.close(); print(m, len(d.N), len(d.j.get("animations", [])))
