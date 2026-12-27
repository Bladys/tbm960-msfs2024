# -*- coding: utf-8 -*-
"""Lecture d'un modele glTF source (un .gltf, un .bin) : triangles dans le repere de l'avion, animations et peaux comprises."""
import json, os
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def quat(q):
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def trs(t=(0, 0, 0), r=(0, 0, 0, 1), s=(1, 1, 1)):
    M = np.eye(4); M[:3, :3] = quat(r) * np.asarray(s, float); M[:3, 3] = t; return M


class Modele:
    def __init__(self, f):
        self.f = f; self.j = json.load(open(f, encoding="utf-8")); self.b = open(os.path.join(os.path.dirname(f), self.j["buffers"][0]["uri"]), "rb").read(); self.N = self.j["nodes"]; self.nom = os.path.basename(f)[:-5]
        self.parent = {c: i for i, n in enumerate(self.N) for c in n.get("children", [])}

    def lit(self, a):
        A = self.j["accessors"][a]; v = self.j["bufferViews"][A["bufferView"]]; k = NC[A["type"]]; d = CT[A["componentType"]]; o = v.get("byteOffset", 0) + A.get("byteOffset", 0); st = v.get("byteStride")
        assert not st or st == k * d().itemsize, "pas entrelace"
        x = np.frombuffer(self.b, d, A["count"] * k, o); return x.reshape(-1, k) if k > 1 else x

    def mondes(self, temps=None):
        """temps : {nom d'animation: instant en secondes}. Rend la matrice de chaque noeud."""
        L = [dict(t=n.get("translation", (0, 0, 0)), r=n.get("rotation", (0, 0, 0, 1)), s=n.get("scale", (1, 1, 1))) for n in self.N]
        for nom, t in (temps or {}).items():
            an = [a for a in self.j.get("animations", []) if a["name"] == nom]; assert an, (self.nom, nom)
            for c in an[0]["channels"]:
                S = an[0]["samplers"][c["sampler"]]; T, V = self.lit(S["input"]).astype(float), self.lit(S["output"]).astype(float); p = c["target"]["path"]
                k = int(np.clip(np.searchsorted(T, t, "right") - 1, 0, len(T) - 1))
                if k == len(T) - 1 or S.get("interpolation") == "STEP":
                    v = V[k]
                else:
                    h = np.clip((t - T[k]) / (T[k + 1] - T[k]), 0, 1); a, b = V[k], V[k + 1]
                    if p == "rotation" and a @ b < 0: b = -b
                    v = a + (b - a) * h
                L[c["target"]["node"]][{"translation": "t", "rotation": "r", "scale": "s"}[p]] = v
        W = [None] * len(self.N)

        def va(i, M):
            W[i] = M @ trs(L[i]["t"], L[i]["r"], L[i]["s"])
            for c in self.N[i].get("children", []): va(c, W[i])
        for r in self.j["scenes"][0]["nodes"]: va(r, np.eye(4))
        return W

    def morceaux(self, temps=None, base=None):
        """Suite de (noeud, primitive, matiere, sommets monde, indices par triangle)."""
        W = self.mondes(temps); base = np.eye(4) if base is None else base
        for i, n in enumerate(self.N):
            if "mesh" not in n: continue
            for k, p in enumerate(self.j["meshes"][n["mesh"]]["primitives"]):
                P = self.lit(p["attributes"]["POSITION"]).astype(float); I = self.lit(p["indices"]).astype(np.int64).reshape(-1, 3)
                if "skin" in n:
                    s = self.j["skins"][n["skin"]]; B = self.lit(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); J = np.stack([W[q] @ b for q, b in zip(s["joints"], B)])
                    jo, w = self.lit(p["attributes"]["JOINTS_0"]), self.lit(p["attributes"]["WEIGHTS_0"]).astype(float); H = np.c_[P, np.ones(len(P))]; X = np.einsum("vj,vjab,vb->va", w, J[jo], H)[:, :3]
                else:
                    X = P @ W[i][:3, :3].T + W[i][:3, 3]
                X = X @ base[:3, :3].T + base[:3, 3]
                yield n["name"], (i, k), self.j["materials"][p["material"]] if "material" in p else {}, X, I

    def ancetres(self, i):
        L = [self.N[i]["name"]]
        while i in self.parent: i = self.parent[i]; L.append(self.N[i]["name"])
        return L
