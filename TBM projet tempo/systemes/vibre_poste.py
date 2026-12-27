# -*- coding: utf-8 -*-
"""Ajoute au modele du poste deux petits mouvements d'ensemble (POSTE_VIB_X lateral, POSTE_VIB_Y vertical), pour faire vibrer la planche selon L:1:TBM960_VIB_X et _Y (en mm).
La racine TBM960_POSTE porte le mouvement vertical, un noeud ajoute juste dessous (TBM960_POSTE_VIBRE) le lateral ; tous les anciens enfants passent sous ce noeud. Une seule fois ; s'arrete si c'est deja fait."""
import json, os, struct, shutil
M = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/"; A = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/avant/"
COURSE = .005          # 5 mm de part et d'autre ; image 0 = -5 mm, 50 = repos, 100 = +5 mm
for i in range(4):
    p = M + "TBM960_POSTE_LOD%d.gltf" % i; b = p[:-4] + "bin"; g = json.load(open(p, encoding="utf-8")); D = bytearray(open(b, "rb").read())
    assert not any(a["name"].startswith("POSTE_VIB") for a in g.get("animations", [])), "deja fait"
    if i == 3: print("LOD3 : vu de tres loin, laisse tel quel"); continue
    for q in (p, b):
        if not os.path.exists(A + os.path.basename(q)): shutil.copy2(q, A)
    r = g["scenes"][g.get("scene", 0)]["nodes"][0]; R = g["nodes"][r]; assert R["name"] == "TBM960_POSTE" and "translation" not in R and "matrix" not in R and "rotation" not in R
    g["nodes"].append({"name": "TBM960_POSTE_VIBRE", "extensions": {"ASOBO_unique_id": {"id": "TBM960_POSTE_VIBRE"}}, "children": R["children"]}); n = len(g["nodes"]) - 1; R["children"] = [n]
    def acces(vals, typ, mini=None):
        while len(D) % 4: D.append(0)
        o = len(D); D.extend(struct.pack("<%df" % len(vals), *vals)); g["bufferViews"].append({"buffer": 0, "byteOffset": o, "byteLength": 4 * len(vals)}); k = {"SCALAR": 1, "VEC3": 3}[typ]
        a = {"bufferView": len(g["bufferViews"]) - 1, "componentType": 5126, "count": len(vals) // k, "type": typ}
        if mini is not None: a["min"], a["max"] = [min(vals)], [max(vals)]
        g["accessors"].append(a); return len(g["accessors"]) - 1
    for nom, noeud, axe in (("POSTE_VIB_X", n, 0), ("POSTE_VIB_Y", r, 1)):
        t = acces([0., 100 / 30.], "SCALAR", 1); v = [0.] * 6; v[axe], v[3 + axe] = -COURSE, COURSE
        g.setdefault("animations", []).append({"name": nom, "channels": [{"sampler": 0, "target": {"node": noeud, "path": "translation"}}], "samplers": [{"input": t, "interpolation": "LINEAR", "output": acces(v, "VEC3")}]})
    g["buffers"][0]["byteLength"] = len(D)
    open(b + ".neuf", "wb").write(D); os.replace(b + ".neuf", b); json.dump(g, open(p + ".neuf", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); os.replace(p + ".neuf", p); print("LOD%d : %d noeuds, %d animations" % (i, len(g["nodes"]), len(g["animations"])))
