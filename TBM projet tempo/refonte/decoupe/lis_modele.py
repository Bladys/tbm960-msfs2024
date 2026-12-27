# -*- coding: utf-8 -*-
"""Resume un modele : par niveau, noeuds, triangles et sommets par noeud et par matiere. python lis_modele.py <dossier> MODELE [niveau]"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "avion", "src"))
from gltf_np import Modele
D, NOM = sys.argv[1:3]; NIV = [int(sys.argv[3])] if len(sys.argv) > 3 else range(8)
for q in NIV:
    f = os.path.join(D, "%s_LOD%d.gltf" % (NOM, q))
    if not os.path.exists(f): continue
    m = Modele(f); j = m.j; print("== %s : %d noeuds, %d matieres, %d animations, extensions %s" % (os.path.basename(f), len(m.N), len(j["materials"]), len(j.get("animations", [])), j.get("extensionsUsed")))
    T = S = P = 0
    for n in m.N:
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            t = j["accessors"][p["indices"]]["count"] // 3; s = j["accessors"][p["attributes"]["POSITION"]]["count"]; T += t; S += s; P += 1
            if len(sys.argv) > 3: print("  %-32s %-28s %7d tri %7d som  %s%s" % (n["name"], j["materials"][p["material"]]["name"], t, s, ",".join(sorted(p["attributes"])), " peau" if "skin" in n else ""))
    print("   total %d triangles, %d sommets, %d primitives" % (T, S, P))
