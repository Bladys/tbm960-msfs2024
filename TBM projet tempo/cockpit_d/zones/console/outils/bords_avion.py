# -*- coding: utf-8 -*-
"""bords_avion.py : la console dans l'avion complet (dernier export d'integration, lecture seule) : croisements avec les zones voisines, et jours visibles autour d'elle depuis les deux yeux."""
import json, numpy as np
from heurts import croise, ICI_
M = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/jeu/model/"; J = json.load(open(M + "TBM960_COCKPIT_LOD0.gltf", encoding="utf-8")); B = np.fromfile(M + J["buffers"][0]["uri"], np.uint8); T_ = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
def lit(i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = np.dtype(T_[a["componentType"]]); o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride", n * t.itemsize); k = o + np.arange(a["count"])[:, None] * s + np.arange(n * t.itemsize)[None]; return B[k].copy().view(t).reshape(-1, n)
N = J["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; P = {}
for i, n in enumerate(N):
    if "mesh" not in n or n["name"].endswith("GRAVURES") or "OCCULTEUR" in n["name"]: continue
    t = np.zeros(3); k = i
    while k is not None: t += np.array(N[k].get("translation", (0, 0, 0)), float); k = par.get(k)
    V, F, o = [], [], 0
    for p in J["meshes"][n["mesh"]]["primitives"]:
        v = lit(p["attributes"]["POSITION"]).astype(float); q = lit(p["indices"]).ravel().astype(int).reshape(-1, 3)
        x = p.get("extras", {}).get("ASOBO_primitive", {})
        if x: s = x.get("StartIndex", 0) // 3; q = q[s:s + x.get("PrimitiveCount", len(q))] + x.get("BaseVertexIndex", 0)
        V.append(v); F.append(q + o); o += len(v)
    P[n["name"]] = ((np.vstack(V) + t) * 1000, np.vstack(F))
C = P["COCKPIT_CONSOLE"]; L = [k for k in P if k.startswith(("CON_", "SOL_"))]
lo, hi = np.array([-7, -20, -130.]) * 25.4, np.array([7, 8, -105.]) * 25.4          # seulement ce qui entoure le pylone
TOUT = np.concatenate([v[f] for v, f in P.values()]); P = {k: (v, f[((v[f].max(1) >= lo) & (v[f].min(1) <= hi)).all(1)]) for k, (v, f) in P.items()}; P = {k: x for k, x in P.items() if len(x[1])}
print("noeuds", len(P))
for q in P:
    if q.startswith(("CON_", "SOL_", "COCKPIT_CONSOLE")): continue
    for a in ["COCKPIT_CONSOLE"] + L:
        if (P[a][0].min(0) > P[q][0].max(0)).any() or (P[a][0].max(0) < P[q][0].min(0)).any(): continue
        X = croise(P[a][0], P[a][1], P[q][0], P[q][1])
        if len(X): print("croisement", a, "/", q, len(X), "de", (X.min(0) / 25.4).round(2).tolist(), "a", (X.max(0) / 25.4).round(2).tolist(), flush=True)
# jours : rayons autour du pylone ; un rayon qui ne touche rien passe par un trou
T = np.concatenate([v[f] for v, f in P.values()]); print(len(T), "triangles autour du pylone", flush=True)
from prises import perce
for nom, o in (("pilote", (320., 566., -3620.)), ("droite", (-320., 566., -3620.)), ("pilote penche", (150., 450., -3400.))):
    o = np.array(o); x, a = np.meshgrid(np.linspace(-6.5, 6.5, 40), np.linspace(-127, -108.5, 56)); X = np.stack([x, np.full(x.shape, -15.7), a], -1).reshape(-1, 3) * 25.4; y, xx = np.meshgrid(np.linspace(-15, 4, 56), np.linspace(-6, 6, 36)); X = np.vstack([X, np.stack([xx, y, np.full(y.shape, -112.)], -1).reshape(-1, 3) * 25.4]); d = X - o; d /= np.linalg.norm(d, axis=1)[:, None]; r = np.concatenate([perce(T, o, d[s:s + 40]).min(1) for s in range(0, len(d), 40)]); m = ~np.isfinite(r) | (r > 3500); r2 = np.concatenate([perce(TOUT, o, d[m][q:q + 10]).min(1) for q in range(0, int(m.sum()), 10)]) if m.any() else np.zeros(0); m[np.nonzero(m)[0][np.isfinite(r2)]] = False          # les quelques rayons qui passent a cote : contre tout le poste
    print(nom, len(d), "regards,", int(m.sum()), "sans rien derriere", (X[m][:6] / 25.4).round(1).tolist())
