# -*- coding: utf-8 -*-
"""Ecriture de glTF : reprise d'un fichier existant (tableaux remplaces, noeuds retires) ou fichier neuf. Un bufferView par accesseur, contigu, sans entrelacement ni accesseur creux."""
import copy, json, os
import numpy as np

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; TC = {np.dtype(v): k for k, v in CT.items()}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}; CN = {v: k for k, v in NC.items()}


class Doc:
    def __init__(self, f=None):
        self.D = {}                                   # accesseur -> tableau
        if f:
            self.j = json.load(open(f, encoding="utf-8")); b = open(os.path.join(os.path.dirname(f), self.j["buffers"][0]["uri"]), "rb").read()
            for i, A in enumerate(self.j["accessors"]):
                v = self.j["bufferViews"][A["bufferView"]]; assert "sparse" not in A and "byteStride" not in v; k = NC[A["type"]]; x = np.frombuffer(b, CT[A["componentType"]], A["count"] * k, v.get("byteOffset", 0) + A.get("byteOffset", 0)); self.D[i] = x.reshape(-1, k) if k > 1 else x
        else:
            self.j = {"asset": {"version": "2.0", "generator": "Raystudio TBM 960, poste", "extensions": {"ASOBO_normal_map_convention": {"tangent_space_convention": "DirectX"}}}, "extensionsUsed": ["ASOBO_normal_map_convention"], "scene": 0, "scenes": [{"name": "Scene", "nodes": []}], "nodes": [], "meshes": [], "materials": [], "textures": [], "images": [], "samplers": [], "animations": [], "accessors": [], "bufferViews": [], "buffers": [{"byteLength": 0, "uri": ""}]}

    # --- tableaux
    def ajoute(self, x, bornes=False, cible=None):
        x = np.ascontiguousarray(x); k = 1 if x.ndim == 1 else x.shape[1]; A = {"bufferView": -1, "componentType": TC[x.dtype], "count": len(x), "type": CN[k]}
        i = len(self.j["accessors"]); self.j["accessors"].append(A); self.D[i] = x
        if bornes: self.bornes(i)
        self.cibles = getattr(self, "cibles", {}); self.cibles[i] = cible; return i

    def bornes(self, i):
        x = self.D[i]; y = x.reshape(len(x), -1); self.j["accessors"][i]["min"] = [v.item() for v in y.min(0)]; self.j["accessors"][i]["max"] = [v.item() for v in y.max(0)]

    def remplace(self, i, x):
        A = self.j["accessors"][i]; x = np.ascontiguousarray(x.astype(CT[A["componentType"]])); A["count"] = len(x); self.D[i] = x
        if "min" in A: self.bornes(i)

    # --- retraits
    def retire_noeuds(self, noms):
        N = self.j["nodes"]; r = {i for i, n in enumerate(N) if n["name"] in noms}; assert len(r) == len(set(noms)), noms; assert all(not N[i].get("children") for i in r); nv = {}
        for i in range(len(N)):
            if i not in r: nv[i] = len(nv)
        for s in self.j["scenes"]: s["nodes"] = [nv[i] for i in s["nodes"] if i in nv]
        for a in self.j.get("animations", []):
            for c in a["channels"]: c["target"]["node"] = nv[c["target"]["node"]]
        for s in self.j.get("skins", []):
            s["joints"] = [nv[i] for i in s["joints"]]
            if "skeleton" in s: s["skeleton"] = nv[s["skeleton"]]
        L = [n for i, n in enumerate(N) if i not in r]
        for n in L:
            if "children" in n:
                n["children"] = [nv[i] for i in n["children"] if i in nv]
                if not n["children"]: del n["children"]
        self.j["nodes"] = L; self.purge()

    def purge(self):
        """Mailles puis accesseurs qui ne servent plus."""
        j = self.j; u = sorted({n["mesh"] for n in j["nodes"] if "mesh" in n}); nv = {a: b for b, a in enumerate(u)}; j["meshes"] = [j["meshes"][a] for a in u]
        for n in j["nodes"]:
            if "mesh" in n: n["mesh"] = nv[n["mesh"]]
        us = set()
        for m in j["meshes"]:
            for p in m["primitives"]: us |= set(p["attributes"].values()) | {p["indices"]}
        for a in j.get("animations", []):
            for s in a["samplers"]: us |= {s["input"], s["output"]}
        for s in j.get("skins", []): us.add(s["inverseBindMatrices"])
        u = sorted(us); nv = {a: b for b, a in enumerate(u)}; j["accessors"] = [j["accessors"][a] for a in u]; self.D = {nv[a]: self.D[a] for a in u}; vieux = getattr(self, "cibles", None)
        if vieux is not None: self.cibles = {nv[a]: vieux[a] for a in u if a in vieux}
        for m in j["meshes"]:
            for p in m["primitives"]: p["attributes"] = {k: nv[v] for k, v in p["attributes"].items()}; p["indices"] = nv[p["indices"]]
        for a in j.get("animations", []):
            for s in a["samplers"]: s["input"], s["output"] = nv[s["input"]], nv[s["output"]]
        for s in j.get("skins", []): s["inverseBindMatrices"] = nv[s["inverseBindMatrices"]]

    # --- ecriture
    def ecrit(self, f):
        j = self.j; vb = j["bufferViews"]; B = []; o = 0; V = []; ci = getattr(self, "cibles", {})
        for i, A in enumerate(j["accessors"]):
            x = self.D[i].tobytes(); v = {"buffer": 0, "byteLength": len(x), "byteOffset": o}; t = ci.get(i)
            if t is None and 0 <= A["bufferView"] < len(vb) and i not in ci: t = vb[A["bufferView"]].get("target")
            if t: v["target"] = t
            A["bufferView"] = i; A.pop("byteOffset", None); V.append(v); B.append(x); p = -len(x) % 4; B.append(b"\0" * p); o += len(x) + p
        j["bufferViews"] = V; nom = os.path.basename(f)[:-5]; j["buffers"] = [{"byteLength": o, "uri": nom + ".bin"}]
        for k in ("animations", "skins", "textures", "images", "samplers", "materials"):
            if k in j and not j[k]: del j[k]
        os.makedirs(os.path.dirname(f), exist_ok=True); open(f[:-5] + ".bin", "wb").write(b"".join(B)); json.dump(j, open(f, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, separators=(",", ":"))


def garde(doc, prim, choix):
    """Ne garde dans une primitive que les triangles choisis ; les sommets inutiles disparaissent. Rend les triangles retires : positions, normales, UV par sommet, indices."""
    I = doc.D[prim["indices"]].reshape(-1, 3).astype(np.int64); at = prim["attributes"]; X = {k: doc.D[v] for k, v in at.items()}
    J = I[~choix]; u, inv = np.unique(J, return_inverse=True); sortie = {k: x[u].copy() for k, x in X.items()}, inv.reshape(-1, 3)
    K = I[choix]; u, inv = np.unique(K, return_inverse=True)
    for k, v in at.items(): doc.remplace(v, X[k][u])
    doc.remplace(prim["indices"], inv.reshape(-1)); return sortie
