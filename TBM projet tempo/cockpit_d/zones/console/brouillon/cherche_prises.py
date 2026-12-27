import sys, time, itertools; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils")
import numpy as np, prises as Q
from heurts import *
O = Q.ORI; o1 = O["CON_001"]; t0 = time.time(); RAY = []                       # (cible, oeil, etat, Mlevier, Mvolets, o, d)
alias = {}; al = np.random.default_rng(3)
for d in (0., -12., -23.4, 8., 16., 30.9):
    for vol in ("UP", "TO", "LDG"):
        E = Q.etat(d, vol); TT, NN = [], []
        for k, (v, t, _) in Q.P.items(): w = bouge(v, E[k]) if k in E else v; TT.append(w[t]); NN += [k] * len(t)
        T = np.concatenate(TT); NN = np.array(NN)
        for c in ("CON_001", "CON_003", "CON_004", "CON_005"):
            if c != "CON_005" and vol != "UP": continue
            tc = T[NN == c]; ar = np.linalg.norm(np.cross(tc[:, 1] - tc[:, 0], tc[:, 2] - tc[:, 0]), axis=1); n = 400; j = al.choice(len(tc), n, p=ar / ar.sum()); r = al.random((n, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); X = tc[j, 0] + r[:, :1] * (tc[j, 1] - tc[j, 0]) + r[:, 1:] * (tc[j, 2] - tc[j, 0])
            for on, o in Q.yeux(X.mean(0)).items():
                dd = X - o; l = np.linalg.norm(dd, axis=1); dd /= l[:, None]; lo, hi = np.minimum(X, o).min(0) - 1, np.maximum(X, o).max(0) + 1; k = np.nonzero(((T.max(1) >= lo) & (T.min(1) <= hi)).all(1))[0]; vis = np.concatenate([Q.perce(T[k], o, dd[s:s + 100]).min(1) > l[s:s + 100] - .6 for s in range(0, n, 100)])
                if vis.sum() >= 3: RAY.append((c, on, "%g/%s" % (d, vol), E["CON_001"], E["CON_005"], o, dd[vis]))
print(len(RAY), "faisceaux, %.0f s" % (time.time() - t0)); print({c: sorted({(r[1], r[2], len(r[6])) for r in RAY if r[0] == c and c == "CON_005"}) for c in ("CON_005",)})
import pickle; pickle.dump(RAY, open(ICI_ + "brouillon/rayons.pkl", "wb"))
