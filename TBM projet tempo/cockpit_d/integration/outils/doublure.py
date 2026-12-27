# -*- coding: utf-8 -*-
"""Doublure noire derriere la tole, vue du dedans seulement : le jeu n'affiche pas l'envers des faces, donc le moindre interstice de la garniture montrait le ciel a travers la tole.
Copie des triangles exterieurs de la peau (niveau 1) et des bandes noires des vitres, retournes et rentres de 3 mm (1 mm pour les bandes). La peau elle-meme n'est pas touchee ; ses ouvertures (vitres, portes) restent ouvertes.
ajoute(f, peau) : ecrit le noeud CABINE_FOND_TOLE dans le modele de cabine f, rend le nombre de triangles."""
import numpy as np
NOM, MAT = "CABINE_FOND_TOLE", "TBM960_FOND_TOLE"
Z0, Z1, Y0 = -6.75, -2.15, -.50                                         # de la cloison arriere au tablier ; au-dessus du plancher
RENTRE = {"TBM960_FUSELAGE_AV": .003, "TBM960_FUSELAGE_MI": .003, "TBM960_FUSELAGE_AR": .003, "TBM960_BANDES": .001}


def forme(peau):
    import gltf_ecrit
    d = gltf_ecrit.Doc(peau); j = d.j; P, N, T, b = [], [], [], 0
    for n in j["nodes"]:
        if n["name"] != "FUSELAGE_MESH": continue
        assert not any(k in n for k in ("translation", "rotation", "scale", "matrix"))
        for p in j["meshes"][n["mesh"]]["primitives"]:
            e = RENTRE.get(j["materials"][p["material"]]["name"])
            if e is None: continue
            v = d.D[p["attributes"]["POSITION"]].astype(float); m = d.D[p["attributes"]["NORMAL"]].astype(float); m = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); t = d.D[p["indices"]].reshape(-1, 3).astype(np.int64)
            c = v[t].mean(1); g = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12); r = c * [1, 1, 0] - [0, .2, 0]; r /= np.linalg.norm(r, axis=1, keepdims=True)
            t = t[(c[:, 2] > Z0) & (c[:, 2] < Z1) & (c[:, 1] > Y0) & ((g * r).sum(1) > .35)]; u, i = np.unique(t, return_inverse=True)
            if not len(u): continue
            P.append(v[u] - m[u] * e); N.append(-m[u]); T.append(i.reshape(-1, 3)[:, ::-1] + b); b += len(u)
    return np.vstack(P).astype(np.float32), np.vstack(N).astype(np.float32), np.vstack(T).astype(np.uint32)


def ajoute(f, peau):
    import gltf_ecrit
    P, N, T = forme(peau); d = gltf_ecrit.Doc(f); j = d.j; assert not any(n["name"] == NOM for n in j["nodes"]); T = T.reshape(-1); T = T.astype(np.uint16) if len(P) < 65000 else T
    j["materials"].append({"name": MAT, "pbrMetallicRoughness": {"baseColorFactor": [.006, .006, .006, 1.0], "metallicFactor": 0.0, "roughnessFactor": 1.0}})
    at = {"POSITION": d.ajoute(P, True, 34962), "NORMAL": d.ajoute(N, False, 34962), "TEXCOORD_0": d.ajoute(np.zeros((len(P), 2), np.float32), False, 34962)}; j["meshes"].append({"name": NOM, "primitives": [{"attributes": at, "indices": d.ajoute(T, False, 34963), "material": len(j["materials"]) - 1}]})
    i = len(j["nodes"]); j["nodes"].append({"name": NOM, "extensions": {"ASOBO_unique_id": {"id": NOM}}, "mesh": len(j["meshes"]) - 1}); frere = next(k for k, n in enumerate(j["nodes"]) if n["name"] == "CABINE_MESH"); pere = next((n for n in j["nodes"] if frere in n.get("children", [])), None)
    (pere["children"] if pere else j["scenes"][0]["nodes"]).append(i); d.ecrit(f); return len(T) // 3
