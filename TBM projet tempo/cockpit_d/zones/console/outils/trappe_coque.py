# -*- coding: utf-8 -*-
"""trappe_coque.py : la trappe du plancher et sa sangle sur leur vrai trajet (lever 12 degres, glisser 272 mm, poser), contre le plancher de coque et les sieges du dernier export (lecture seule)."""
import json, numpy as np
from heurts import croise, ICI_
M = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/jeu/model/"; J = json.load(open(M + "TBM960_COCKPIT_LOD0.gltf", encoding="utf-8")); B = np.fromfile(M + J["buffers"][0]["uri"], np.uint8); T_ = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
def lit_g(i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = np.dtype(T_[a["componentType"]]); o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride", n * t.itemsize); k = o + np.arange(a["count"])[:, None] * s + np.arange(n * t.itemsize)[None]; return B[k].copy().view(t).reshape(-1, n)
N = J["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; P = {}
for i, n in enumerate(N):
    if "mesh" not in n or n["name"].endswith("GRAVURES") or "OCCULTEUR" in n["name"]: continue
    t = np.zeros(3); k = i
    while k is not None: t += np.array(N[k].get("translation", (0, 0, 0)), float); k = par.get(k)
    V, F, o = [], [], 0
    for p in J["meshes"][n["mesh"]]["primitives"]:
        v = lit_g(p["attributes"]["POSITION"]).astype(float); q = lit_g(p["indices"]).ravel().astype(int).reshape(-1, 3)
        x = p.get("extras", {}).get("ASOBO_primitive", {})
        if x: s = x.get("StartIndex", 0) // 3; q = q[s:s + x.get("PrimitiveCount", len(q))] + x.get("BaseVertexIndex", 0)
        V.append(v); F.append(q + o); o += len(v)
    P[n["name"]] = ((np.vstack(V) + t) * 1000, np.vstack(F))
from heurts import *
import json as _j
import heurts
C_ = heurts.lit(0); L = _j.load(open(ICI_ + "sortie/mouvements.json", encoding="utf-8")); g = lambda n, ge: next(m for m in L if m["noeud"] == n and m["genre"] == ge); h1, h2 = g("SOL_001", "rotation"), g("SOL_001", "translation")
E = [("leve %d" % a, [mvt(h1, a)]) for a in (0, 1, 2, 4, 8, 12)] + [("glisse %d" % x, [mvt(h1, 12.), mvt(h2, x)]) for x in np.linspace(5, 272, 16)] + [("pose %d" % a, [mvt(h1, a), mvt(h2, 272.)]) for a in (8, 4, 2, 1, 0)] + [("sans lever, %d" % x, [mvt(h2, x)]) for x in (91, 181)]
print("repere : trappe seule", (C_["SOL_001"][0].min(0) / 25.4).round(2), "export", (P["SOL_001"][0].min(0) / 25.4).round(2))
for q in P:
    if q.startswith(("CON", "SOL_", "PANEL_COLL")): continue
    v, f = P[q]
    for t, W in E:
        w = bouge(C_["SOL_001"][0], *W)
        if (w.min(0) > v.max(0)).any() or (w.max(0) < v.min(0)).any(): continue
        X = croise(w, C_["SOL_001"][1], v, f)
        if len(X): print(t, "/", q, len(X), (X.min(0) / 25.4).round(2).tolist(), (X.max(0) / 25.4).round(2).tolist(), flush=True)
for q in P:                                      # formes fixes du dernier calcul, au repos, contre les voisins
    if q.startswith(("CON", "SOL_", "PANEL_COLL", "COCKPIT_CONSOLE")): continue
    v, f = P[q]
    for k in ("CONSOLE_CAISSE", "CONSOLE_DESSUS", "CONSOLE_DOS", "CONSOLE_PUITS"):
        w, tr = C_[k][:2]
        if (w.min(0) > v.max(0)).any() or (w.max(0) < v.min(0)).any(): continue
        X = croise(w, tr, v, f)
        if len(X): print("au repos", k, "/", q, len(X), (X.min(0) / 25.4).round(2).tolist(), (X.max(0) / 25.4).round(2).tolist(), flush=True)
print("fini")
