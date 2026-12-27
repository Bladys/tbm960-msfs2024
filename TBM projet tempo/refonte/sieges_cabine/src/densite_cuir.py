# -*- coding: utf-8 -*-
"""Densite du cuir des coussins du poste : repartition par surface (px de planche 4096 par mm), par piece et par ilot."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
S = charge(["COCKPIT"], scene.FERME, lambda n, m: m == "CKP_SIEGES" and n in ("SIE_005_01_ASSISE", "SIE_005_01_DOSSIER"))
for s in S:
    u, V = s["UV"], s["V"]; a, b = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; au = abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2; ar = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; d = 4096 * np.sqrt(au / np.maximum(ar, 1e-12)) / 1000
    k = np.round(u.reshape(-1, 2) * 65536).astype(np.int64); _, inv = np.unique(k[:, 0] * 200000 + k[:, 1], return_inverse=True); inv = inv.reshape(-1, 3); n = inv.max() + 1; g = coo_matrix((np.ones(len(inv) * 2), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), (n, n)); _, c = connected_components(g, False); il = c[inv[:, 0]]
    print("==", s["noeud"], "t", len(u), "surface %.2f m2" % ar.sum()); q = np.argsort(d); w = np.cumsum(ar[q]) / ar.sum(); print("   densite ponderee : 10 %% %.2f  50 %% %.2f  90 %% %.2f px/mm" % tuple(d[q][np.searchsorted(w, p)] for p in (.1, .5, .9)))
    for i in sorted(np.unique(il), key=lambda i: -ar[il == i].sum())[:9]: m = il == i; ce = V[m].reshape(-1, 3); print("   ilot %3d : %5d t %.3f m2  %.2f px/mm  x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (i, m.sum(), ar[m].sum(), 4096 * np.sqrt(au[m].sum() / ar[m].sum()) / 1000, *np.c_[ce.min(0), ce.max(0)].ravel()))
