# -*- coding: utf-8 -*-
"""Le modele allege est-il exactement l'ancien, moins des triangles ? python verifie_ecrit.py <dossier avant> <dossier apres>"""
import glob, json, os, sys
import numpy as np
from gltf_np import Modele

A, B = sys.argv[1:3]; faute = 0; tot = np.zeros(2, int)
for f in sorted(glob.glob(os.path.join(B, "*.gltf"))):
    b = os.path.basename(f); a = Modele(os.path.join(A, b)); n = Modele(f); err = []; sm = lambda N: {k: v for k, v in N.items() if k not in ("mesh", "skin")}; t = [0, 0]; vides = []
    if [sm(x) for x in a.N] != [sm(x) for x in n.N]: err.append("noeuds differents")
    for k in ("materials", "textures", "images", "samplers", "scenes", "extensionsUsed", "extensionsRequired", "asset"):
        if a.j.get(k) != n.j.get(k): err.append(k + " differents")
    for x, y in zip(a.j.get("animations", []), n.j.get("animations", [])):
        if x["name"] != y["name"] or x["channels"] != y["channels"]: err.append("animation " + x["name"])
        for s, u in zip(x["samplers"], y["samplers"]):
            if not (np.array_equal(a.lit(s["input"]), n.lit(u["input"])) and np.array_equal(a.lit(s["output"]), n.lit(u["output"])) and s.get("interpolation") == u.get("interpolation")): err.append("cles de " + x["name"])
            for q, r in ((s["input"], u["input"]), (s["output"], u["output"])):
                if any(a.j["accessors"][q].get(c) != n.j["accessors"][r].get(c) for c in ("min", "max", "type", "componentType")): err.append("bornes de " + x["name"])
    if len(a.j.get("animations", [])) != len(n.j.get("animations", [])): err.append("nombre d'animations")
    for x, y in zip(a.j.get("skins", []), n.j.get("skins", [])):
        if x["joints"] != y["joints"] or not np.array_equal(a.lit(x["inverseBindMatrices"]), n.lit(y["inverseBindMatrices"])): err.append("peau")
    for i, (x, y) in enumerate(zip(a.N, n.N)):
        if "mesh" not in x: continue
        P = a.j["meshes"][x["mesh"]]["primitives"]; Q = n.j["meshes"][y["mesh"]]["primitives"] if "mesh" in y else []; t[0] += sum(a.j["accessors"][p["indices"]]["count"] for p in P) // 3; t[1] += sum(n.j["accessors"][p["indices"]]["count"] for p in Q) // 3
        if not Q: vides.append(x["name"]); continue
        if x.get("skin") != y.get("skin"): err.append("peau de " + x["name"])
        parm = {p["material"]: p for p in P}; assert len(parm) == len(P)
        for q in Q:
            p = parm[q["material"]]; AT = sorted(p["attributes"]); assert AT == sorted(q["attributes"])
            C = lambda m, r: np.concatenate([np.ascontiguousarray(m.lit(r["attributes"][k])).view(np.uint8).reshape(m.j["accessors"][r["attributes"][k]]["count"], -1) for k in AT], 1); va, vb = C(a, p), C(n, q); ia, ib = a.lit(p["indices"]).astype(int).reshape(-1, 3), n.lit(q["indices"]).astype(int).reshape(-1, 3)
            if ib.max() != len(vb) - 1 or len(np.unique(ib)) != len(vb): err.append("sommets inutiles ou manquants dans " + x["name"])
            ta, tb = np.ascontiguousarray(va[ia].reshape(len(ia), -1)), np.ascontiguousarray(vb[ib].reshape(len(ib), -1)); d = np.dtype((np.void, ta.shape[1])); ta, tb = ta.view(d).ravel(), tb.view(d).ravel(); c = {}
            for z in ta.tolist(): c[z] = c.get(z, 0) + 1
            for z in tb.tolist():
                c[z] = c.get(z, 0) - 1
                if c[z] < 0: err.append("triangle inconnu dans " + x["name"]); break
            acc = n.j["accessors"][q["attributes"]["POSITION"]]; pos = n.lit(q["attributes"]["POSITION"])
            if not (np.array_equal(np.float32(acc["min"]), pos.min(0)) and np.array_equal(np.float32(acc["max"]), pos.max(0))): err.append("bornes de " + x["name"])
    for v in n.j["bufferViews"]:
        if v["byteOffset"] % 4 or v["byteOffset"] + v["byteLength"] > len(n.b): err.append("tampon"); break
    if n.j["buffers"][0]["byteLength"] != len(n.b): err.append("taille du .bin")
    tot += t; faute += bool(err); print("%-26s %7d -> %7d triangles  %s%s" % (b, *t, "CONFORME" if not err else "FAUTE : " + ", ".join(sorted(set(err))), "   (noeuds vides : %s)" % ", ".join(vides) if vides else ""))
print("total %d -> %d ; %s" % (*tot, "tout est conforme" if not faute else "%d FAUTES" % faute)); sys.exit(bool(faute))
