# -*- coding: utf-8 -*-
"""triangles et sommets par materiau et par niveau dans les fichiers exportes. tri_planches.py <model avant> <model apres>"""
import json, sys, os, collections
def lit(d, f):
    j = json.load(open(os.path.join(d, f), encoding="utf-8")); T = collections.Counter(); S = collections.Counter(); vus = set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            n = j["materials"][p["material"]]["name"]; ac = j["accessors"]; e = p.get("extras", {}).get("ASOBO_primitive", {}); T[n] += e.get("PrimitiveCount", ac[p["indices"]]["count"] // 3); k = (n, p["attributes"]["POSITION"], e.get("BaseVertexIndex", 0), e.get("StartIndex", 0)); S[n] += e.get("VertexCount", ac[p["attributes"]["POSITION"]]["count"]) if k not in vus else 0; vus.add(k)
    return T, S
for m in ("TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE"):
    for q in (0, 1):
        a, b = (lit(d, "%s_LOD%d.gltf" % (m, q)) for d in sys.argv[1:3]); print(m, "niveau", q)
        for n in sorted(set(a[0]) | set(b[0])): print("   %-32s triangles %6d -> %6d" % (n, a[0][n], b[0][n]))
        print("   %-32s triangles %6d -> %6d" % ("TOTAL", sum(a[0].values()), sum(b[0].values())))
