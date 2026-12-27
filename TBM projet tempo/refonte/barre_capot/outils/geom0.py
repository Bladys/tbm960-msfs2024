# -*- coding: utf-8 -*-
"""Geometrie de depart de la barre : pivot, pied, directions, porte ouverte et porte fermee."""
import sys, os
sys.dont_write_bytecode = True
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion", "src"); sys.path.insert(0, os.path.abspath(S))
import numpy as np, pieces_capot as P, math
np.set_printoptions(precision=3, suppress=True)
st = lambda p: np.array([p[0], p[1], -3.85 - p[2]])
for c in (1, -1):
    T = P._tirant(c); q = T["q"]; o = P.tourne_porte(q, c, P.OUVERTURE_PORTE)
    print("cote", c, "| pivot ferme", st(q), "| pivot ouvert", st(o), "| pied", st(T["F"]), "| L", round(T["L"], 3), "| u", T["u"], "(z vers le nez) | d0", T["d0"], "| angle", round(T["ang"], 2))
    n0 = T["n"]; print("   normale peau au pivot (fermee, vers dehors)", n0, "| ax", T["ax"], "| axe charniere", P.charniere(c))
    w = P.tourne_porte(np.array([q, q + n0]), c, P.OUVERTURE_PORTE); print("   normale ouverte", w[1] - w[0])
    M = [q + T["d0"] * k for k in (0, 5, 10, 15, 17.7, 20, 21.3)]
    for m in M:
        s = -3.85 - m[2]; l = P.abscisse(s, y=float(m[1])); sk = P.pt(s, l, c, 0); nn = P.normale(s, l, c); print("   barre rangee a %.1f in : s %.2f y %.2f x %.2f ; profondeur sous la peau %.3f" % (float((m - q) @ T["d0"]), s, m[1], m[0], -float((m - sk) @ nn)))
    # bas de la porte
    for s in (34, 40, 46.8, 52, 58, 64.5, 68): print("   bord bas s", s, "yd", round(float(P.yd(s)), 2), "x peau", round(float(P.pt(s, P.abscisse(s, y=float(P.yd(s)))  , c, 0)[0]), 2))
print("EP", P.EP, "OUVERTURE", P.OUVERTURE_PORTE)
