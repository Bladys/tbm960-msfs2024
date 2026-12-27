# lecture d'un glTF : par noeud maillage, positions monde (pouces, repere modele), normales, uv, triangles
import json, numpy as np, sys, os
P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/"
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def quat(q):
    x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
class M:
    def __init__(s, nom, dossier=P):
        s.g = json.load(open(dossier + nom + ".gltf", encoding="utf8")); s.b = open(dossier + s.g["buffers"][0]["uri"], "rb").read(); n = s.g["nodes"]; s.par = {}
        for i, x in enumerate(n):
            for c in x.get("children", []): s.par[c] = i
        s.mw = {}
        for i in range(len(n)): s.monde(i)
    def loc(s, i):
        x = s.g["nodes"][i]; T = np.eye(4)
        if "matrix" in x: return np.array(x["matrix"]).reshape(4, 4).T
        T[:3, :3] = quat(x.get("rotation", [0, 0, 0, 1])) * np.array(x.get("scale", [1, 1, 1])); T[:3, 3] = x.get("translation", [0, 0, 0]); return T
    def monde(s, i):
        if i in s.mw: return s.mw[i]
        s.mw[i] = (s.monde(s.par[i]) if i in s.par else np.eye(4)) @ s.loc(i); return s.mw[i]
    def acc(s, k):
        a = s.g["accessors"][k]; v = s.g["bufferViews"][a["bufferView"]]; t = CT[a["componentType"]]; nc = NC[a["type"]]; st = v.get("byteStride", 0) or nc * np.dtype(t).itemsize; o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        r = np.lib.stride_tricks.as_strided(np.frombuffer(s.b, np.uint8, offset=o, count=st * (a["count"] - 1) + nc * np.dtype(t).itemsize), (a["count"], nc * np.dtype(t).itemsize), (st, 1)).copy().view(t).reshape(a["count"], nc)
        if a.get("normalized"): r = r / {np.int8: 127., np.uint8: 255., np.int16: 32767., np.uint16: 65535.}[t]
        return r
