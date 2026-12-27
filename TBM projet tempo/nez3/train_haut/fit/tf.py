import sys, os
sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0, W + "/relecture_nez/train"); sys.argv = ["x"]
import numpy as np
from tube_fit2 import *
def res(P0, P1, rr):
    out = []
    a, b, _, _ = dist(lignes("z1p"), P0, P1, rr, ZH, ZB); out.append(("z1p", np.r_[a, b]))
    for m in ("1872", "1899"):
        H, B = edges(CC[m], P0, P1, rr); r = []
        for L, E in ((OBS[m]["haut"], H), (OBS[m]["bas"], B)):
            o = np.argsort(E[:, 0]); r += [np.interp(x, E[o, 0], E[o, 1]) - y for x, y in L]
        out.append((m, np.array(r)))
    return out
F = np.array([-2.96, -23.2, -73.0])
def essai(nom, T, rr, F=F):
    T = np.array(T, float); d = (T - F) / (T[2] - F[2]); P0 = F + d * (-82 - F[2]); P1 = F + d * (-92 - F[2]); r = res(P0, P1, rr); print("%-34s y(-82) %.2f x(-82) %.2f y(-92) %.2f |" % (nom, P0[1], P0[0], P1[1]), " ".join("%s rms %.0f moy %.0f" % (n, np.sqrt((v ** 2).mean()), v.mean()) for n, v in r))
essai("base", (-4.40, -23.0, -92), .675); essai("relecteur", (-4.40, -24.2, -92), .58, np.array([-2.96, -22.49, -73.0]))
for y in (-23.6, -23.8, -24.0, -24.2):
    for r in (.58, .62): essai("avant -23.2, trou %.1f r %.2f" % (y, r), (-4.40, y, -92), r)
for f in (-23.1, -23.0): essai("avant %.1f, trou -24.0 r .58" % f, (-4.40, -24.0, -92), .58, np.array([-2.96, f, -73.0]))
