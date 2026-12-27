# -*- coding: utf-8 -*-
"""verifie_ilots.py : cherche les ilots differents qui partagent des pixels (2048)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, json
from noyau import raster
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"; TX = 2048
A = np.load(T + "noeuds.npz"); J = json.load(open(T + "noeuds.json")); own = np.full(TX * TX, -1, np.int32); noms = {}; paires = {}
for j in J:
    n = j["nom"]; fi, fn, uv, il = (A[n + "|" + k] for k in ("fi", "fn", "uv", "il")); st = np.r_[0, np.cumsum(fn)]; tri, ti = [], []
    for k, (a, b) in enumerate(zip(st[:-1], st[1:])):
        for q in range(a + 1, b - 1): tri.append((a, q, q + 1)); ti.append(noms.setdefault(j["ilots"][il[k]], len(noms)))
    p = np.stack([uv[:, 0] * TX, (1 - uv[:, 1]) * TX], 1); ti = np.array(ti); pix, t, _, _ = raster(p, np.array(tri), TX, TX)
    for i in np.unique(ti[t]):
        q = np.unique(pix[ti[t] == i]); o = own[q]; b = (o >= 0) & (o != i)
        for x, c in zip(*np.unique(o[b], return_counts=True)): paires[(int(x), int(i))] = paires.get((int(x), int(i)), 0) + int(c)
        own[q[~b]] = i
R = {v: k for k, v in noms.items()}; print(len(noms), "ilots ;", len(paires), "paires superposees")
for (a, b), c in sorted(paires.items(), key=lambda x: -x[1])[:30]: print("  %-26s %-26s %6d px" % (R[a], R[b], c))
