# -*- coding: utf-8 -*-
"""Trou a l'emplanture gauche (x 34.9, y -14.7, a -133.1) : aretes libres (une seule face) autour du point, sur le modele ACTUEL de l'aile, tous triangles, trois niveaux."""
import os, sys
import numpy as np, avion as A
from gltf_np import Modele
SRC = os.path.join(A.T, "avion", "projet", "model"); c = np.array([34.9, -14.7, -133.1])
for mod, sx in (("TBM960_AILE_GAUCHE", 1), ("TBM960_AILE_DROITE", -1)):
    for n in (0, 1, 2):
        M = Modele(os.path.join(SRC, "%s_LOD%d.gltf" % (mod, n))); T = []
        W = M.mondes(0)
        for i, nd in enumerate(M.j["nodes"]):
            if "mesh" not in nd: continue
            for p in M.j["meshes"][nd["mesh"]]["primitives"]:
                P = np.asarray(M.lit(p["attributes"]["POSITION"]), float); I = np.asarray(M.lit(p["indices"])).reshape(-1, 3); m = np.asarray(W[i], float); m = m if abs(m[3, 3] - 1) < 1e-6 and np.allclose(m[3, :3], 0) else m.T; P = (P @ m[:3, :3].T + m[:3, 3]) / .0254; q = P[I]; k = (np.abs(q - c * np.array([sx, 1, 1])) < np.array([6, 3, 4])).all((1, 2)) if False else ((np.abs(q - c * np.array([sx, 1, 1])) < np.array([9, 3, 6])).any((1, 2)) & (np.abs(q.mean(1) - c * np.array([sx, 1, 1])) < np.array([12, 4, 8])).all(1)); T.append((q[k], nd.get("name"), M.j["materials"][p["material"]]["name"]))
        q = np.concatenate([t[0] for t in T]); s = np.round(q / .01).astype(np.int64); E = {}
        for tr in s:
            a = [tuple(v) for v in tr]
            for u, v in ((0, 1), (1, 2), (2, 0)):
                if a[u] != a[v]: e = tuple(sorted((a[u], a[v]))); E[e] = E.get(e, 0) + 1
        L = [e for e, k in E.items() if k == 1]; r = np.array([[np.array(e[0]) * .01, np.array(e[1]) * .01] for e in L]) if L else np.zeros((0, 2, 3)); d = np.abs(r.mean(1) - c * np.array([sx, 1, 1])); pr = (d[:, 0] < 3) & (d[:, 1] < .8) & (d[:, 2] < 1.5); print(mod, "niveau", n, "triangles voisins", len(q), "aretes libres pres du point", pr.sum())
        for e in r[pr][:14]: print("      ", e[0].round(2), e[1].round(2), "long %.2f" % np.linalg.norm(e[0] - e[1]))
