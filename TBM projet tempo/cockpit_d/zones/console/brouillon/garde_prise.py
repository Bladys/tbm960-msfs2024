import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils")
import numpy as np, itertools, prises as Q
from heurts import *
O = Q.ORI; al = np.random.default_rng(5); RAY = []; alias = {"CON_009": ["CON_009", "CON_009_VERRE"], "CON_008": ["CON_008"]}
for d in (0., -23.4, 30.9):
    for a in (0., 95.):
        E = Q.etat(d, garde=a); TT, NN = [], []
        for k, (v, t, _) in Q.P.items(): w = bouge(v, E[k]) if k in E else v; TT.append(w[t]); NN += [k] * len(t)
        T = np.concatenate(TT); NN = np.array(NN)
        for c in ("CON_008", "CON_009"):
            if c == "CON_008" and a == 0.: continue
            tc = T[np.isin(NN, alias[c])]; ar = np.linalg.norm(np.cross(tc[:, 1] - tc[:, 0], tc[:, 2] - tc[:, 0]), axis=1); n = 300; j = al.choice(len(tc), n, p=ar / ar.sum()); r = al.random((n, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); X = tc[j, 0] + r[:, :1] * (tc[j, 1] - tc[j, 0]) + r[:, 1:] * (tc[j, 2] - tc[j, 0])
            for on, o in Q.yeux(X.mean(0)).items():
                dd = X - o; l = np.linalg.norm(dd, axis=1); dd /= l[:, None]; lo, hi = np.minimum(X, o).min(0) - 1, np.maximum(X, o).max(0) + 1; k = np.nonzero(((T.max(1) >= lo) & (T.min(1) <= hi)).all(1))[0]; vis = np.concatenate([Q.perce(T[k], o, dd[s:s + 100]).min(1) > l[s:s + 100] - .6 for s in range(0, n, 100)])
                if vis.sum() >= 6: RAY.append((c, on, d, a, E, o, dd[vis]))
print(len(RAY), "faisceaux")
FIXES = {k: v for k, v in Q.PAVES.items() if not k.startswith(("CON_008", "CON_009"))}
def note(g, b, detail=False):
    R = []
    for c, on, d, a, E, o, dd in RAY:
        D = {}
        for k, (par, lo, hi) in {**FIXES, "CON_008": ("CON_008",) + b, "CON_009": ("CON_009",) + g}.items():
            M = E.get(par, np.eye(4)); og = O.get(par, np.zeros(3)); D[k] = Q.entre(M, og + np.array(lo, float), og + np.array(hi, float), o, dd)
        ks = list(D); A = np.stack([D[q] for q in ks]); i = A.argmin(0); f = np.isfinite(A.min(0)); nom = np.where(f, np.array([q.split("|")[0] for q in ks])[i], "rien"); R.append((c, on, d, a, len(dd), float((nom == c).mean()), {str(x): round(float((nom == x).mean()), 2) for x in np.unique(nom) if x != c}))
    return R
b0 = ((-9, -9.7, -5.1), (9, 5.5, 7.3)); best = None
for ylo, yhi, zlo, zhi, bt in itertools.product((-19.6, -14, -9, -6, -4), (1.6, 3.), (-16.4, -13, -10), (1.6, -1., -4.), (5.5, 4., 7.)):
    g = ((-11.5, ylo, zlo), (11.5, yhi, zhi)); b = ((-9, -9.7, -5.1), (9, bt, 7.3)); R = note(g, b); s = min(r[5] for r in R if r[1] != "droite"); m = np.mean([r[5] for r in R])
    if best is None or (round(s, 2), m) > best[0]: best = ((round(s, 2), m), g, b)
print(best); [print(r) for r in note(best[1], best[2]) if r[5] < .97]
