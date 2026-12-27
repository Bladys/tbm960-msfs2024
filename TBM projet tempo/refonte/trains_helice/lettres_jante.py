# -*- coding: utf-8 -*-
"""petits morceaux de la jante avant : lettres ou vraies pieces ? (epaisseur du morceau, mesuree par sa plus petite dimension propre)"""
import sys, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "avion/src"); from gltf_np import Modele
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
for mod, noeud in (("TRAIN", "ROUE_DETAIL"), ("TRAIN_GAUCHE", "ROUE_G_MESH"), ("TRAIN_GAUCHE", "COULISSE_G_MESH"), ("TRAIN", "TRAIN_JAMBE_MESH"), ("TRAIN", "TRAIN_PUITS_MESH"), ("TRAIN", "TRAIN_LEVIER_GALET_D_MESH"), ("HELICE", "PROP_DETAIL_MESH")):
    d = Modele(T + "cockpit_d/integration/projet/model/TBM960_%s_LOD0.gltf" % mod); tot = [0, 0, 0, 0, 0]; n0 = 0
    for no in d.N:
        if no.get("name") != noeud or "mesh" not in no: continue
        for p in d.j["meshes"][no["mesh"]]["primitives"]:
            I = np.asarray(d.lit(p["indices"])).astype(int).reshape(-1, 3); X = np.asarray(d.lit(p["attributes"]["POSITION"])).astype(float); _, w = np.unique(np.round(X * 1e5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); J = w[I]; n = w.max() + 1
            e = np.r_[J[:, :2], J[:, 1:]]; k, c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False); q = c[J[:, 0]]; n0 += len(I)
            for m in range(k):
                g = I[q == m]; x = X[np.unique(g)]; x = x - x.mean(0); s = 2 * np.sqrt(3) * np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(x.T) if len(x) > 3 else np.zeros((3, 3))), 0)); L_, e_ = s[2], s[0]
                if L_ < .035 and e_ < .0011: tot[0] += 1; tot[1] += len(g)                     # plat et petit : lettre, chiffre, trait
                elif L_ < .03: tot[2] += 1; tot[3] += len(g)                                      # petite piece : vis, ecrou
                else: tot[4] += len(g)
    print("%-13s %-26s %6d triangles : %4d lettres ou traits en relief = %5d (%.0f %%) ; %4d vis et petites pieces = %5d (%.0f %%) ; le reste %6d" % (mod, noeud, n0, tot[0], tot[1], 100 * tot[1] / n0, tot[2], tot[3], 100 * tot[3] / n0, tot[4]))
