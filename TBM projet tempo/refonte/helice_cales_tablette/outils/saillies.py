# -*- coding: utf-8 -*-
"""Petites pieces fondues dans le relief : de combien depassent-elles de la maille legere, et sont-elles trop enfoncees pour les rayons de la cuisson ?"""
import pickle, sys
import numpy as np
from scipy.spatial import cKDTree
sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tablette/src")
import pieces_tab as Q
Z = pickle.load(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/tablette/travail/a_cuire.pkl", "rb")); rng = np.random.default_rng(1); GR = {"T": "TAB_CORPS", "G": "TAB_GRIFFES"}; S = {}
for n, (V, N, U, o) in Z["basse"].items():
    c = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(c, axis=1) / 2; k = np.maximum(1, np.ceil(a / (.6e-3) ** 2)).astype(int); i = np.repeat(np.arange(len(V)), k); r = rng.random((len(i), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]
    P = V[i, 0] + r[:, :1] * (V[i, 1] - V[i, 0]) + r[:, 1:] * (V[i, 2] - V[i, 0]); S[n] = (cKDTree(P), P, (c / np.maximum(2 * a[:, None], 1e-20))[i], np.array(Z["noms"])[o][i])
R = []
for k, g, X, F, M in Z["haute"]:
    if not Q.en_relief(k): continue
    X = np.asarray(X); t, P, N, nm = S[GR.get(g, "TAB_SUPPORT")]; d, i = t.query(X); h = ((X - P[i]) * N[i]).sum(1); R.append((h.max() * 1e3, h.min() * 1e3, d.max() * 1e3, k, nm[i][np.argmax(h)], len(F), np.ptp(X, axis=0).max() * 1e3))
R.sort(reverse=True); print("pieces en relief :", len(R)); print("depassent de plus de 1,1 mm :", sum(r[0] > 1.1 for r in R))
for r in R[:45]: print("%6.2f %6.2f  loin %5.2f  %-44s sur %-34s %5d faces, %5.1f mm" % r)
