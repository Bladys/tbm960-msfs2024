# -*- coding: utf-8 -*-
import os, sys
os.environ["FAMILLE"] = "aile"; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "commun")); import chemin
import numpy as np, math, cotes_aile as G
C = np.asarray(G.OUVERTURE_TRAIN, float); n = len(C); print(n)
D = np.roll(C, -1, 0) - C; e = np.roll(D, 1, 0); an = np.degrees(np.arctan2(e[:, 0] * D[:, 1] - e[:, 1] * D[:, 0], (e * D).sum(1))); l = np.linalg.norm(D, axis=1)
print(" ".join("%d(%.2f,%.2f a%.0f l%.2f)" % (i, C[i, 0], C[i, 1], an[i], l[i]) for i in range(n)))
