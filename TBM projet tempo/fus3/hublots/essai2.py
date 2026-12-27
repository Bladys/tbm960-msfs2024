import sys, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D); sys.argv = ["x", "x"]
import plan2 as Q, mouv_fus_vitrage as M, chemin as C
# noms des pieces fixes proches : points echantillonnes par piece
from scipy.spatial import cKDTree
lo, hi = np.array([-28, -9, -204.0]), np.array([17, 34, -166.0]); N, I = [], []
for i, n in enumerate(C.FIXES):
    p = C.seme_boite(C.Z[n + "|V"], C.Z[n + "|T"], lo, hi, .35); N.append(p); I += [i] * len(p)
T = cKDTree(np.concatenate(N)); I = np.array(I); nom = lambda q: C.FIXES[I[T.query(q)[1]]].split("|")[1]
for b in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15):
    k = (0, np.interp(b, *M.LEVEE), 0, 0, b, 0); d, q = Q.jeu(k); g = d < max(d.min() + .02, .06); R = {}
    for w, e in zip(q[g], d[g]): R.setdefault(nom(w), []).append((round(float(e), 2),) + tuple(np.round(w, 1)))
    print("%4.1f y %.2f jeu %.2f" % (b, k[1], d.min()), {n: (len(v), tuple(float(x) for x in min(v))) for n, v in R.items()})
print("--- cles actuelles, tablette relevee")
K = np.load(D + "cles1.npy")
for s in (0, .05, .1, .15, .2, .25, .28, .3):
    d, q = Q.jeu(M.cles(K, s)); g = d < .06; R = {}
    for w, e in zip(q[g], d[g]): R.setdefault(nom(w), []).append((round(float(e), 2),) + tuple(np.round(w, 1)))
    print("%.2f jeu %.2f" % (s, d.min()), {n: (len(v), tuple(float(x) for x in min(v))) for n, v in R.items()})
