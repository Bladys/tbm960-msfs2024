# -*- coding: utf-8 -*-
"""retouches.py : retouches de matiere demandees apres l'essai en jeu de la copie 4, faites sur le modele exporte (travail/jeu), a tous les niveaux. Relancable : ce qui est deja fait est laisse.
  pare_soleil  la feuille des deux pare-soleil prend sa propre matiere, gris fume et transparente ; CKP_VERRE, partagee par cinq autres vitres, ne change pas
  tapis        le dessus de la trappe SOL_001 prend la matiere du plancher (CKP_COQUE__MOQUETTE), a la meme echelle : il lit un morceau du plancher pris juste derriere elle, sans rainure ni ombre marquee
A supprimer le jour ou coque et console les livrent ainsi."""
import glob, json, os
import numpy as np
FUME = ("CKP_VERRE_PARE_SOLEIL", [.045, .048, .05, .62], .08)      # couleur lineaire et opacite : laisse passer 38 % (estimation, films fumes de pare-soleil)
MOQUETTE, TRAPPE, RECUL = "CKP_COQUE__MOQUETTE", "SOL_001", -.28   # metres : morceau de plancher lu, 28 cm derriere la trappe
DT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


class Fichier:
    def __init__(s, f): s.f = f; s.j = json.load(open(f, encoding="utf-8")); s.b = f[:-5] + ".bin"; s.B = bytearray(open(s.b, "rb").read()); s.I = {n["name"]: i for i, n in enumerate(s.j["nodes"])}; s.par = {c: i for i, n in enumerate(s.j["nodes"]) for c in n.get("children", [])}; s.change = False
    def lit(s, k):
        a = s.j["accessors"][k]; v = s.j["bufferViews"][a["bufferView"]]; d = np.dtype(DT[a["componentType"]]); c = NC[a["type"]]; assert not a.get("normalized") and "sparse" not in a
        return np.ndarray((a["count"], c), d, bytes(s.B), v.get("byteOffset", 0) + a.get("byteOffset", 0), (v.get("byteStride", d.itemsize * c), d.itemsize)).copy()
    def pose(s, x, ty, comp, cible):
        while len(s.B) % 4: s.B.append(0)
        x = np.ascontiguousarray(x, DT[comp]); s.j["bufferViews"].append({"buffer": 0, "byteOffset": len(s.B), "byteLength": x.nbytes, "target": cible}); s.B += x.tobytes(); a = {"bufferView": len(s.j["bufferViews"]) - 1, "componentType": comp, "count": len(x), "type": ty}
        if ty == "VEC3": a.update(min=x.min(0).tolist(), max=x.max(0).tolist())
        s.j["accessors"].append(a); s.change = True; return len(s.j["accessors"]) - 1
    def place(s, n):
        i = s.I[n]; p = np.zeros(3)
        while i is not None: p += s.j["nodes"][i].get("translation", [0, 0, 0]); i = s.par.get(i)
        return p
    def matiere(s, nom): return next((i for i, m in enumerate(s.j["materials"]) if m["name"] == nom), None)
    def prims(s, n): return s.j["meshes"][s.j["nodes"][s.I[n]]["mesh"]]["primitives"] if n in s.I and "mesh" in s.j["nodes"][s.I[n]] else []
    def ecrit(s):
        if not s.change: return
        s.j["buffers"][0]["byteLength"] = len(s.B); open(s.b + ".neuf", "wb").write(s.B); os.replace(s.b + ".neuf", s.b); open(s.f + ".neuf", "w", encoding="utf-8", newline="\n").write(json.dumps(s.j, ensure_ascii=False, separators=(",", ":"))); os.replace(s.f + ".neuf", s.f)


def pare_soleil(g):
    v = g.matiere("CKP_VERRE"); L = [p for n in g.I if n.startswith("SUP_032_") for p in g.prims(n) if p["material"] == v] if v is not None else []
    if L:
        k = g.matiere(FUME[0])
        if k is None: m = json.loads(json.dumps(g.j["materials"][v])); m["name"] = FUME[0]; m["pbrMetallicRoughness"].update(baseColorFactor=FUME[1], roughnessFactor=FUME[2]); g.j["materials"].append(m); k = len(g.j["materials"]) - 1
        for p in L: p["material"] = k
        g.change = True
    return len(L)


def tapis(g):
    k = g.matiere(MOQUETTE); L = g.prims(TRAPPE)
    if k is None or not L or any(p["material"] == k for p in L): return 0
    # loi position -> image du plancher, lue sur ses propres faces a l'endroit vise
    q = next(p for p in g.prims("COCKPIT_COQUE") if p["material"] == k); P = g.lit(q["attributes"]["POSITION"]) + g.place("COCKPIT_COQUE"); U = g.lit(q["attributes"]["TEXCOORD_0"]).astype(float); F = g.lit(q["indices"]).astype(int).reshape(-1, 3); o = g.place(TRAPPE); fait = 0
    for p in list(L):
        A = {n: g.lit(a) for n, a in p["attributes"].items()}; T = g.lit(p["indices"]).astype(int).reshape(-1, 3); V = A["POSITION"] + o; n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); h = n[:, 1] / (np.linalg.norm(n, axis=1) + 1e-20) > .95
        if not h.any(): continue
        vus = np.unique(T[h]); W = V[vus][:, [0, 2]] + [0, RECUL]; c = (W.min(0) + W.max(0)) / 2; M = None
        for t in F:
            X = np.c_[P[t][:, [0, 2]], np.ones(3)]; m = np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])
            if m[1] > .95 * np.linalg.norm(m) > 0 and (np.r_[c, 1] @ np.linalg.inv(X) >= -1e-6).all(): M = np.linalg.solve(X, U[t]); break
        assert M is not None, "pas de plancher a l'endroit vise"; uv = np.c_[W, np.ones(len(W))] @ M; r = np.zeros(len(V), int); r[vus] = np.arange(len(vus)); at = {}
        for nom, x in A.items(): at[nom] = g.pose(uv if nom == "TEXCOORD_0" else x[vus], "VEC2" if nom.startswith("TEXCOORD") else "VEC3" if x.shape[1] == 3 else "VEC4", 5126, 34962)
        L.append({"attributes": at, "indices": g.pose(r[T[h]].reshape(-1, 1), "SCALAR", 5123, 34963), "material": k}); fait += int(h.sum())
        if (~h).any(): p["indices"] = g.pose(T[~h].reshape(-1, 1), "SCALAR", 5123, 34963)
        else: L.remove(p)
    return fait


def tout(dossier):
    R = {}
    for f in sorted(glob.glob(dossier + "/*_LOD*.gltf")): g = Fichier(f); R[f[-6]] = (pare_soleil(g), tapis(g)); g.ecrit()
    return R
