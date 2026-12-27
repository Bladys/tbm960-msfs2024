# -*- coding: utf-8 -*-
"""Triangles de la cabine et des sieges a chaque niveau de detail (LOD0 a LOD4), modules FUSELAGE et COCKPIT."""
import json
d = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/model/"
for m in ("FUSELAGE", "COCKPIT"):
    for l in range(5):
        j = json.load(open(d + "TBM960_%s_LOD%d.gltf" % (m, l), encoding="utf-8")); A = j["accessors"]; R = {}
        for n in j["nodes"]:
            if "mesh" not in n: continue
            for p in j["meshes"][n["mesh"]]["primitives"]:
                t = A[p["indices"]]["count"] // 3; N = n["name"]; k = N if N in ("CABINE_MESH", "PORTE_CABINE_MESH", "ISSUE_MESH") else "SIE_*" if N.startswith("SIE_") else "autre"; R[k] = R.get(k, 0) + t
        print(m, "niveau", l, sum(R.values()), R)
