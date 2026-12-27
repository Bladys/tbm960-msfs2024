# -*- coding: utf-8 -*-
"""Pale et cone du modele livre (gltf LOD0) dans le repere H, en pouces."""
import json, numpy as np
M = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/final/projet/model/"
g = json.load(open(M + "TBM960_HELICE_LOD0.gltf", encoding="utf8")); B = open(M + "TBM960_HELICE_LOD0.bin", "rb").read()
T = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def acc(i):
    a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); n = NC[a["type"]]; t = T[a["componentType"]]; s = v.get("byteStride", 0)
    if s and s != n * np.dtype(t).itemsize:
        return np.stack([np.frombuffer(B, t, n, o + k * s) for k in range(a["count"])])
    return np.frombuffer(B, t, a["count"] * n, o).reshape(a["count"], n)
def maille(i):
    p = g["meshes"][i]["primitives"][0]; A = p["attributes"]; return acc(A["POSITION"]).astype(float) / .0254, acc(A["NORMAL"]).astype(float), acc(A["TEXCOORD_0"]).astype(float), acc(p["indices"]).ravel().astype(int).reshape(-1, 3), (acc(A["JOINTS_0"]), acc(A["WEIGHTS_0"])) if "JOINTS_0" in A else None
P, N, UV, F, SK = maille(1); CP, CN, CUV, CF, _ = maille(0)
IB = acc(g["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)      # lignes, colonnes
J = [g["nodes"][k]["name"] for k in g["skins"][0]["joints"]]
OS = SK[0][np.arange(len(P)), SK[1].argmax(1)]
iL = J.index("HEL_PALE_1"); _s = OS == iL; PALE = P[_s]; _b = np.radians(38.4)
_X = np.array([-np.cos(_b), 0, np.sin(_b)]); _Y = np.array([np.sin(_b), 0, np.cos(_b)]); _Z = np.array([0, 1.0, 0])
LOC = np.stack([PALE @ _X, PALE @ _Y, PALE @ _Z], 1)                              # x vers le bord d'attaque, y vers l'extrados, z = rayon
_r = -np.ones(len(P), int); _r[_s] = np.arange(_s.sum()); PF = _r[F]; PF = PF[(PF >= 0).all(1)]; PUV = UV[_s]; PN = N[_s]
def pale(theta, b, L=None):
    t, b = np.radians([theta, b]); c, s, cb, sb = np.cos(t), np.sin(t), np.cos(b), np.sin(b); L = LOC if L is None else L
    return L[:, :1] * [-s * cb, c * cb, sb] + L[:, 1:2] * [s * sb, -c * sb, cb] + L[:, 2:] * [c, s, 0]
def tourne(X, g):
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g)); return np.stack([X[:, 0] * c - X[:, 1] * s, X[:, 0] * s + X[:, 1] * c, X[:, 2]], 1)
