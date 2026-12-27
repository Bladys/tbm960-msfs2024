# -*- coding: utf-8 -*-
"""Boites et couverture des zones de clic de la tablette, dans le repere de l'ecran."""
import json, struct, numpy as np, sys
import os; D = os.environ.get("MODELE", "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/"); g = json.load(open(D + "TBM960_TABLETTE_LOD0.gltf", encoding="utf-8")); b = open(D + g["buffers"][0]["uri"], "rb").read()
N = g["nodes"]; par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
def M(n):
    if "matrix" in n: return np.array(n["matrix"]).reshape(4, 4).T
    t, r, s = n.get("translation", [0, 0, 0]), n.get("rotation", [0, 0, 0, 1]), n.get("scale", [1, 1, 1]); x, y, z, w = r
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); m = np.eye(4); m[:3, :3] = R * np.array(s); m[:3, 3] = t; return m
def W(i): m = M(N[i]); return W(par[i]) @ m if i in par else m
T = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}; C = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def acc(i):
    a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); c = C[a["type"]]; dt = np.dtype("<" + T[a["componentType"]] if a["componentType"] not in (5120, 5121) else T[a["componentType"]].replace("b", "i1").replace("B", "u1")); s = v.get("byteStride", 0) or c * dt.itemsize
    r = np.frombuffer(b, dtype=np.uint8, count=(a["count"] - 1) * s + c * dt.itemsize, offset=o); return np.array([np.frombuffer(r[k * s:k * s + c * dt.itemsize].tobytes(), dt) for k in range(a["count"])])
for i, n in enumerate(N):
    ch = []; j = i
    while j in par: j = par[j]; ch.append(N[j]["name"])
    if "mesh" in n: print(i, n["name"], "|", " < ".join(ch[:5]), "|", len(g["meshes"][n["mesh"]]["primitives"]), "prim", [g["materials"][p["material"]]["name"] for p in g["meshes"][n["mesh"]]["primitives"]][:4])
e = next(i for i, n in enumerate(N) if n["name"] == "TBM960_ECRAN_T"); E = np.linalg.inv(W(e))
def tri(i):
    R = []
    for p in g["meshes"][N[i]["mesh"]]["primitives"]:
        a = g["accessors"][p["attributes"]["POSITION"]]; P = acc(p["attributes"]["POSITION"]).astype(float); I = acc(p["indices"]).ravel().astype(int); x = p.get("extras", {}).get("ASOBO_primitive", {}); s, k, bv = x.get("StartIndex", 0), x.get("PrimitiveCount", len(I) // 3), x.get("BaseVertexIndex", 0); I = I[s:s + 3 * k] + bv; R.append(P[I].reshape(-1, 3, 3))
    return np.vstack(R)
te = tri(e); print("ecran, repere propre : min", te.reshape(-1, 3).min(0).round(4), "max", te.reshape(-1, 3).max(0).round(4))
for nom in [n["name"] for n in N if "ZONE" in n["name"]]:
    z = next(i for i, n in enumerate(N) if n["name"] == nom); K = E @ W(z); t = tri(z); q = (t.reshape(-1, 3) @ K[:3, :3].T + K[:3, 3]); print(nom, "dans le repere de l'ecran : min", q.min(0).round(4), "max", q.max(0).round(4), len(t), "triangles")
print("---- dans le plan de la dalle")
K0 = W(e); t0 = te.reshape(-1, 3) @ K0[:3, :3].T + K0[:3, 3]; c0 = t0.mean(0); U, S, Vt = np.linalg.svd(t0 - c0); u, v, n_ = Vt; print("dalle", S.round(4), "normale", n_.round(3), "centre", c0.round(4))
q = (t0 - c0) @ Vt.T; print("dalle : u", q[:, 0].min().round(4), q[:, 0].max().round(4), "v", q[:, 1].min().round(4), q[:, 1].max().round(4))
for nom in [n["name"] for n in N if "ZONE" in n["name"] and "LOGEMENT" not in n["name"]]:
    z = next(i for i, n in enumerate(N) if n["name"] == nom); Kz = W(z); lo = tri(z).reshape(-1, 3); tz = ((lo @ Kz[:3, :3].T + Kz[:3, 3]) - c0) @ Vt.T; print(nom, "boite propre", (lo.max(0) - lo.min(0)).round(4), "plan de la dalle min", tz.min(0).round(4), "max", tz.max(0).round(4), "centre monde", Kz[:3, 3].round(3))
def perce(o, d, T):
    a = T[:, 0]; e1 = T[:, 1] - a; e2 = T[:, 2] - a; p = np.cross(d, e2); de = (e1 * p).sum(1); de[abs(de) < 1e-15] = 1e-15; s = o - a; uu = (s * p).sum(1) / de; qq = np.cross(s, e1); vv = (d * qq).sum(1) / de; tt = (e2 * qq).sum(1) / de; m = (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 1e-6); return tt[m]
