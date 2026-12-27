# -*- coding: utf-8 -*-
"""sommets par triangle de mes modules au niveau 0, piece par piece : combien de sommets sont en trop, et pourquoi (aretes dures, coupures de texture)"""
import sys, os, json, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "avion/src"); from gltf_np import Modele
P = T + "cockpit_d/integration/projet/model/TBM960_%s_LOD0.gltf"; G = np.random.default_rng(1).integers(1, 2 ** 62, 8, dtype=np.int64) | 1
def nb(*C):
    k = np.zeros(len(C[0]), np.int64); i = 0
    for c in C:
        for j in range(c.shape[1]): k = k * G[i % 8] + c[:, j]; k ^= k >> 31; i += 1
    return len(np.unique(k))
for m in sys.argv[1:] or ("TRAIN", "TRAIN_GAUCHE", "HELICE", "CALES_AVANT", "TABLETTE"):
    d = Modele(P % m); R = {}
    for i, n in enumerate(d.N):
        if "mesh" not in n: continue
        for p in d.j["meshes"][n["mesh"]]["primitives"]:
            A = p["attributes"]; u = np.unique(np.asarray(d.lit(p["indices"])).ravel()); X = np.round(np.asarray(d.lit(A["POSITION"]))[u].astype(float) * 1e5).astype(np.int64); q = R.setdefault(n["name"], [0] * 5)
            N = np.round(np.asarray(d.lit(A["NORMAL"]))[u][:, :3].astype(float) * 50).astype(np.int64) if "NORMAL" in A else X * 0; U = np.round(np.asarray(d.lit(A["TEXCOORD_0"]))[u].astype(float) * 1e4).astype(np.int64) if "TEXCOORD_0" in A else X[:, :2] * 0
            q[0] += d.j["accessors"][p["indices"]]["count"] // 3; q[1] += len(u); q[2] += nb(X); q[3] += nb(X, N); q[4] += nb(X, U)
    S = np.sum(list(R.values()), axis=0); print("== %-13s triangles %6d sommets %6d = %.2f par triangle ; lieux uniques %.2f ; avec les seules aretes dures %.2f ; avec les seules coupures de texture %.2f" % (m, S[0], S[1], S[1] / S[0], S[2] / S[0], S[3] / S[0], S[4] / S[0]), flush=True)
    for k, q in sorted(R.items(), key=lambda e: -e[1][1])[:7]: print("     %-28s %6d tri %6d som = %.2f (unique %.2f, dures %.2f, texture %.2f)" % (k, q[0], q[1], q[1] / max(q[0], 1), q[2] / max(q[0], 1), q[3] / max(q[0], 1), q[4] / max(q[0], 1)), flush=True)
