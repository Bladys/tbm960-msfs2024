# -*- coding: utf-8 -*-
"""Inventaire des noeuds du fuselage, par niveau : triangles, matieres, encombrement en pouces (x gauche, y haut, a nez)."""
import sys, os, json
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/allege")
import numpy as np
from gltf_np import Modele
D = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"
for q in range(5):
    m = Modele("%s/TBM960_FUSELAGE_LOD%d.gltf" % (D, q)); tot = 0
    print("==== LOD", q, "noeuds", len(m.N), "maillages", len(m.j["meshes"]), "accesseurs", len(m.j["accessors"]), "vues", len(m.j["bufferViews"]), "octets", len(m.b), "ext", m.j.get("extensionsUsed"))
    for n, cle, mat, X, I in m.morceaux():
        tot += len(I); lo, hi = X.min(0) / .0254, X.max(0) / .0254
        if "CABINE" in n or "ETIQ" in mat.get("name", "") or q == 0: print("%-34s %-10s %-30s %7d tri %7d som  x %7.2f..%7.2f y %7.2f..%7.2f a %8.2f..%8.2f" % (n, cle, mat.get("name"), len(I), len(X), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    print("total", tot)
