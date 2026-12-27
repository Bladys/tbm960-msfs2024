# -*- coding: utf-8 -*-
"""Pourquoi autant de sommets ? Par module, niveau 0 : positions distinctes, positions + normales, positions + UV, sommets reels."""
import sys; sys.argv = sys.argv[:1]; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/budget")
from composants import *
q = lambda a, pas: np.round(a.astype(float) / pas).astype(np.int64)
U = lambda *L: len(np.unique(np.concatenate(L, 1), axis=0))
T = np.zeros(5, int)
for d in ("Fuselage", "Moteur", "Train", "Capot", "Aile_Gauche", "Train_Gauche", "Helice", "Groupe_Parc"):
    j, acc = lit(d); r = np.zeros(5, int)
    for n in j["nodes"]:
        if "mesh" not in n: continue
        for p in j["meshes"][n["mesh"]]["primitives"]:
            A = p["attributes"]; I = np.unique(acc(p["indices"]).ravel().astype(int)); P = q(acc(A["POSITION"])[I], 5e-5); N = acc(A["NORMAL"])[I]; N = q(N / (127. if N.dtype == np.int8 else 32767. if N.dtype == np.int16 else 1.), .02) if "NORMAL" in A else P * 0; V = q(acc(A["TEXCOORD_0"])[I], 1e-4) if "TEXCOORD_0" in A else P[:, :2] * 0
            r += (j["accessors"][p["indices"]]["count"] // 3, U(P), U(P, N), U(P, V), len(I))
    T += r; print("%-13s %7d tri | positions %7d | + normales %7d | + UV %7d | sommets %7d | %.2f sommet par triangle (positions seules %.2f)" % (d, *r, r[4] / r[0], r[1] / r[0]), flush=True)
print("total", T, round(T[4] / T[0], 2), round(T[1] / T[0], 2))
