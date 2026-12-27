# -*- coding: utf-8 -*-
"""jeu_bord.py <dossier model> <piece A> <piece B> : jeu (mm) entre les bords de deux peaux au niveau 0, le long du bord de A."""
import sys, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import Modele
from collections import Counter
from scipy.spatial import cKDTree
d = Modele(sys.argv[1] + "/TBM960_AILE_GAUCHE_LOD0.gltf"); T = {}
for n, k, ma, X, I in d.morceaux(None): T.setdefault(n, []).append(np.asarray(X)[I])
def bord(nom):
    X = np.concatenate([np.concatenate(v) for n, v in T.items() if nom in n and "JOINT" not in n]); u, i = np.unique(np.round(X.reshape(-1, 3), 5), axis=0, return_inverse=True); f = i.reshape(-1, 3); c = Counter(tuple(sorted(e)) for t in f for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])))
    E = np.array([e for e, k in c.items() if k == 1]); return u[E]
if len(sys.argv) < 4: print(sorted(T)); sys.exit()
A, B = bord(sys.argv[2]), bord(sys.argv[3]); t = np.linspace(0, 1, 30)[:, None, None]
Q = (B[:, 0][None] * (1 - t) + B[:, 1][None] * t).reshape(-1, 3); m = A.mean(1); dd, j = cKDTree(Q).query(m); o = np.argsort(m[:, 0]); g = dd[o] < .012
for i in o[g]: print("x %7.2f a %8.2f y %6.2f  jeu %.2f mm  marche %s" % (m[i, 0] / .0254, m[i, 2] / .0254, m[i, 1] / .0254, dd[i] * 1000, np.round((Q[j[i]] - m[i]) * 1000, 2)))
