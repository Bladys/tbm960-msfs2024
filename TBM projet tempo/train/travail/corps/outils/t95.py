# -*- coding: utf-8 -*-
"""Residus par photo du faisceau a sept photos."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cale_fonderie as C, sept as S
J = json.load(open(S.REF + "sept_tourillons_a_K.json")); P = {n: np.array(p) for n, p in J["pts"].items()}
for k in "FRABTD": print(k, "C", np.round(S.CAMS[k][1], 2), {n: tuple(np.round(S.proj(k, P[n])[0] - (u, v), 1).tolist()) for kk, n, u, v, s in C.OBS if kk == k})
print({n: np.round(p, 2).tolist() for n, p in P.items()})
