# -*- coding: utf-8 -*-
"""Les faces noires qui percent le joint pilote viennent-elles des sommets pousses par integration/outils/cabine.py ? Compare avant (avion/projet) et apres (cockpit_d/integration/projet)."""
import json, sys
import numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/portes")
from cale_portes import E
from scipy.spatial import cKDTree
def lit(d, noeud, mat):
    j = json.load(open(d + "TBM960_FUSELAGE_LOD0.gltf", encoding="utf-8")); b = np.fromfile(d + "TBM960_FUSELAGE_LOD0.bin", np.uint8); par = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); s = v.get("byteStride", 0) or np.dtype(t).itemsize * k; n = a["count"]; r = np.lib.stride_tricks.as_strided(b[o:], (n, s)) if s != np.dtype(t).itemsize * k else b[o:o + n * s].reshape(n, s); return np.frombuffer(np.ascontiguousarray(r[:, :np.dtype(t).itemsize * k]).tobytes(), t).reshape(n, k)
    i = next(k for k, n in enumerate(j["nodes"]) if n["name"] == noeud); p = np.zeros(3); k = i
    while k is not None: p += np.array(j["nodes"][k].get("translation", (0, 0, 0))); k = par.get(k)
    for r in j["meshes"][j["nodes"][i]["mesh"]]["primitives"]:
        if j["materials"][r["material"]]["name"] == mat: V = acc(r["attributes"]["POSITION"]).astype(float) + p; F = acc(r["indices"]).reshape(-1, 3).astype(int); return V, F
A, Fa = lit(T + "avion/projet/model/", "PORTE_PILOTE_MESH", "TBM960_OUVRANTS"); B, Fb = lit(T + "cockpit_d/integration/projet/model/", "PORTE_PILOTE_MESH", "TBM960_OUVRANTS")
print("avant %d sommets %d t ; apres %d sommets %d t" % (len(A), len(Fa), len(B), len(Fb))); M = np.linalg.inv(np.vstack([np.array(E, float)[:3], [0, 0, 0, 1]]))
kd = cKDTree(A); e, _ = kd.query(B); print("sommets deplaces de plus de 0,5 mm : %d (max %.1f mm)" % ((e > 5e-4).sum(), e.max() * 1000))
for nom, q in (("montant oblique", (1.126, .576, -2.712)), ("milieu arriere", (1.376, .154, -2.478))):
    c = M[:3, :3] @ np.array(q) + M[:3, 3]; print(nom, "ferme", c.round(3)); d = np.linalg.norm(B[Fb].mean(1) - c, axis=1); t = np.argsort(d)[:10]
    for k in t: v = Fb[k]; print("   triangle a %.0f mm, sommets %s, deplacements mm %s" % (d[k] * 1000, B[v].round(3).tolist(), (e[v] * 1000).round(1).tolist()))
    if len(A) == len(B): g = np.linalg.norm(A - B, axis=1); print("   memes indices : deplacements", (g[Fb[t]] * 1000).round(1).tolist())
np.save(T + "refonte/portes/pousse.npy", np.c_[B, e])
print("---- faces qui contiennent le point pointe")
def contient(V, F, q, tol=.0015):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; e1, e2 = b - a, c - a; n = np.cross(e1, e2); l = np.linalg.norm(n, axis=1) + 1e-20; n /= l[:, None]; h = ((q - a) * n).sum(1); w = q - a - h[:, None] * n; d11, d12, d22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); p1, p2 = (w * e1).sum(1), (w * e2).sum(1); D_ = d11 * d22 - d12 ** 2 + 1e-24; u, v = (d22 * p1 - d12 * p2) / D_, (d11 * p2 - d12 * p1) / D_
    return np.flatnonzero((np.abs(h) < tol) & (u > -.01) & (v > -.01) & (u + v < 1.01)), l / 2
for nom, L in (("montant oblique", ((1.126, .576, -2.712), (1.119, .573, -2.714))), ("milieu arriere", ((1.376, .157, -2.477), (1.376, .154, -2.478)))):
    for q in L:
        c = M[:3, :3] @ np.array(q) + M[:3, 3]; k, S_ = contient(B, Fb, c)
        for t in k: v = Fb[t]; print(nom, "aire %.1f mm2" % (S_[t] * 1e6), "sommets", B[v].round(3).tolist(), "deplacements mm", (e[v] * 1000).round(1).tolist())
        k, S_ = contient(A, Fa, c, .004); print("   avant l'integration, faces a moins de 4 mm :", [(round(S_[t] * 1e6, 1)) for t in k])
