# -*- coding: utf-8 -*-
"""côté gauche du moteur (repère du chariot) : x maximal par case de 20 mm dans le plan (a, h)"""
import numpy as np
D = np.load("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gb23/carrosserie/voisins.npz"); P, N = [], []
for n in D.files:
    if not n.startswith("MOT_"): continue
    T = D[n]; l = np.max([np.linalg.norm(T[:, i] - T[:, i - 1], axis=1) for i in range(3)], axis=0); k = np.clip(np.ceil(l / 5), 1, 40).astype(int)
    for m in np.unique(k):
        U = T[k == m]
        for i in range(m + 1):
            for j in range(m + 1 - i): q = (U[:, 0] * i + U[:, 1] * j + U[:, 2] * (m - i - j)) / m; P.append(q); N += [n] * len(q)
P = np.concatenate(P); N = np.array(N)
print("x max du moteur, lignes h de 600 à 140 par 20, colonnes a de 60 par 20 jusqu'à 420")
print("       " + " ".join("%4d" % a for a in range(60, 420, 20)))
for h in range(600, 130, -20):
    L = []
    for a in range(60, 420, 20):
        q = (P[:, 0] > 0) & (P[:, 1] >= h) & (P[:, 1] < h + 20) & (P[:, 2] >= a) & (P[:, 2] < a + 20); L.append("%4.0f" % P[q, 0].max() if q.any() else "   .")
    print("h %4d " % h + " ".join(L))
q = P[:, 0] > 178; print({n: (np.round(P[q & (N == n)].min(0), 1).tolist(), np.round(P[q & (N == n)].max(0), 1).tolist()) for n in np.unique(N[q])})
