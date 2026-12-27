# -*- coding: utf-8 -*-
"""compare_export.py <model avant> <model apres> : noms de noeuds et d'os, animations (durees, noeuds animes), matieres ; triangles et sommets par modele et par niveau. Sans Blender."""
import json, sys, glob, os
A, B = sys.argv[1:3]
def lit(d, m, q):
    f = "%s/%s_LOD%d.gltf" % (d, m, q); return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else None
def compte(j):
    t = s = 0; vus = set()
    for me in j["meshes"]:
        for p in me["primitives"]:
            e = p.get("extras", {}).get("ASOBO_primitive", {}); n = e.get("PrimitiveCount") or j["accessors"][p["indices"]]["count"] // 3; t += n; a = p["attributes"]["POSITION"]
            s += (e.get("VertexCount") or 0) if e else (j["accessors"][a]["count"] if a not in vus else 0); vus.add(a)
    return t, s
def anims(j):
    r = {}
    for a in j.get("animations", []): r[a.get("name")] = (round(max(j["accessors"][x["input"]]["max"][0] for x in a["samplers"]), 2), tuple(sorted({j["nodes"][c["target"]["node"]]["name"] + "/" + c["target"]["path"] for c in a["channels"]})))
    return r
for m in ("TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE"):
    print("==", m)
    for q in range(5):
        a, b = lit(A, m, q), lit(B, m, q)
        if not b: continue
        ta, tb = compte(a) if a else (0, 0), compte(b); print(" niveau %d : triangles %d -> %d, sommets %d -> %d (%.2f par triangle)" % (q, ta[0], tb[0], ta[1], tb[1], tb[1] / max(tb[0], 1)))
        if a and q == 0:
            na, nb = {n.get("name") for n in a["nodes"]}, {n.get("name") for n in b["nodes"]}; print("  noeuds disparus", sorted(map(str, na - nb))); print("  noeuds nouveaux", sorted(map(str, nb - na)))
            xa, xb = anims(a), anims(b)
            for k in sorted(set(xa) | set(xb)):
                u, v = xa.get(k), xb.get(k)
                if u is None or v is None: print("  ANIMATION", k, "absente", "avant" if u is None else "APRES"); continue
                print("  animation %s %.2f s -> %.2f s, noeuds %s" % (k, u[0], v[0], "identiques" if u[1] == v[1] else "DIFFERENTS -%s +%s" % (sorted(set(u[1]) - set(v[1])), sorted(set(v[1]) - set(u[1])))))
            ma, mb = {x.get("name") for x in a["materials"]}, {x.get("name") for x in b["materials"]}; print("  matieres disparues", sorted(ma - mb), "nouvelles", sorted(mb - ma))
