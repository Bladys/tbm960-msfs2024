# -*- coding: utf-8 -*-
import sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
from gltf_np import Modele
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; d = Modele(T + "cockpit_d/integration/projet/model/TBM960_COCKPIT_LOD0.gltf"); W = d.mondes()
for cible in ("SIE_005_01_ASSISE", "SIE_005_01_DOSSIER", "SIE_005_01", "SIE_023_01"):
    for i, n in enumerate(d.N):
        if n["name"] != cible: continue
        for p in d.j["meshes"][n["mesh"]]["primitives"]:
            if d.j["materials"][p["material"]]["name"] != "CKP_SIEGES": continue
            P = d.lit(p["attributes"]["POSITION"]).astype(float) @ W[i][:3, :3].T + W[i][:3, 3]; UV = d.lit(p["attributes"]["TEXCOORD_0"]).astype(float) * 4096; I = d.lit(p["indices"]).astype(int).reshape(-1, 3)
            q, inv = np.unique((np.round(P, 5) * 1e5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel()
            def comp(J, m):
                a = np.r_[J[:, 0], J[:, 1]]; b = np.r_[J[:, 1], J[:, 2]]; return connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(m, m)), directed=False)[1]
            cg = comp(inv[I], len(q))[inv[I][:, 0]]; cu = comp(I, len(P))[I[:, 0]]
            X, U = P[I], UV[I]; ar = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2 * 1e6; e1, e2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; de = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; au = abs(de) / 2; dn = np.sqrt(au / np.maximum(ar, 1e-3))
            print("==", cible, len(I), "t, %.3f m2" % (ar.sum() / 1e6)); h, b = np.histogram(dn, [0, 1, 1.5, 2, 2.5, 3, 3.5, 3.9, 4.2, 5, 8, 99], weights=ar); print("   aire (dm2) par densite px/mm :", " ".join("%g-%g:%.1f" % (b[k], b[k + 1], h[k] / 1e4) for k in range(len(h)) if h[k] > 200))
            for c in np.argsort([-ar[cg == k].sum() for k in range(cg.max() + 1)])[:14]:
                g = cg == c; x = X[g].reshape(-1, 3); m = np.median(np.repeat(dn[g], np.maximum(1, (ar[g] / 20).astype(int)))); print("   morceau %5d t %6.1f dm2 %.2f px/mm  x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f  uv %s-%s  ilots %d" % (g.sum(), ar[g].sum() / 1e4, m, x[:, 0].min(), x[:, 0].max(), x[:, 1].min(), x[:, 1].max(), x[:, 2].min(), x[:, 2].max(), U[g].min((0, 1)).round().astype(int), U[g].max((0, 1)).round().astype(int), len(np.unique(cu[g]))))
