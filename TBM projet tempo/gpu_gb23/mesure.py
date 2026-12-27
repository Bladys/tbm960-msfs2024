# -*- coding: utf-8 -*-
"""Lit les GLB du nouveau groupe : dimensions, morceaux, triangles, densite de texture."""
import sys, json, struct, numpy as np, os
D = "H:/TBM 980/TBM 960/TBM projet tempo/gpu_gb23/archive/GLB/"
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def lis(f):
    b = open(f, "rb").read(); assert b[:4] == b"glTF"; o = 12; j = None; B = b""
    while o < len(b): n, t = struct.unpack("<I4s", b[o:o + 8]); c = b[o + 8:o + 8 + n]; o += 8 + n; j = json.loads(c) if t == b"JSON" else j; B = c if t == b"BIN\0" else B
    def acc(k): a = j["accessors"][k]; v = j["bufferViews"][a["bufferView"]]; n = NC[a["type"]]; return np.frombuffer(B, CT[a["componentType"]], a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)
    return j, acc, B
if __name__ == "__main__":
    for f in ("Guinault_LOD0", "Cable_LOD0", "CableHaut_LOD0", "Guinault_LOD1"):
        j, acc, B = lis(D + f + ".glb"); print("==", f, [(n.get("name"), {k: n[k] for k in n if k not in ("name", "mesh")}) for n in j["nodes"]], [m["name"] for m in j["materials"]], [(i.get("name"), i.get("mimeType")) for i in j.get("images", [])])
        for m in j["meshes"]:
            for p in m["primitives"]:
                X = acc(p["attributes"]["POSITION"]); I = acc(p["indices"]).reshape(-1, 3).astype(int); U = acc(p["attributes"]["TEXCOORD_0"]).astype(float); T = X[I]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; q = U[I]; u = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])) / 2
                d = np.sqrt(u / np.maximum(a, 1e-12)) * 2048 / 1000; o = np.argsort(d); c = np.cumsum(a[o]) / a.sum(); print("  %d triangles, %d sommets, boite %s a %s, aire %.2f m2, attributs %s" % (len(I), len(X), X.min(0).round(3), X.max(0).round(3), a.sum(), list(p["attributes"]))); print("  densite px/mm : 10%% %.2f, moitie %.2f, 90%% %.2f" % tuple(d[o][np.searchsorted(c, z)] for z in (.1, .5, .9)))
                from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
                _, inv = np.unique(np.round(X, 5), axis=0, return_inverse=True); W = inv.ravel()[I]; e = np.vstack([W[:, :2], W[:, 1:]]); n, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(W.max() + 1,) * 2), directed=False); g = l[W[:, 0]]; print("  morceaux d'un seul tenant :", n); u, k = np.unique(g, return_counts=True)
                for z in np.argsort(-k)[:14]: V = T[g == u[z]].reshape(-1, 3); print("     %5d t  %s  %s" % (k[z], V.min(0).round(3), V.max(0).round(3)))
