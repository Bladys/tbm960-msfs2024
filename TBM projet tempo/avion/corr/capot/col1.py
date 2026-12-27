# hauteur de la peau maillee au-dessus de la tole theorique, le long des rails, pour X jusqu'a 6
import sys, math, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src")
import pieces_capot as PC
from geo import *; from formes import *
from mathutils import Vector; from mathutils.bvhtree import BVHTree
E = PC.exterieur(); T = BVHTree.FromPolygons(np.asarray(E.v, float).tolist(), [tuple(f) for f in E.f])
n1, n2 = 14, 8
def rail(x):
    s0 = float(PC.s_bord(x, -10.2)) + PC.R_BORD - .10; x = abs(float(x)); sa = PC.S0 + .047 * x * x; H = [s0 + (sa - s0) * math.sin(math.pi / 2 * i / n1) for i in range(n1)]; B = [sa - (sa - PC.S_LEVRE - .02) * (1 - math.cos(math.pi / 2 * i / n2)) for i in range(1, n2 + 1)]
    return [(PC._paroi_col(x, s, True), A_S - s) for s in H] + [(float(PC._ym(x)), A_S - sa)] + [(PC._paroi_col(x, s, False), A_S - s) for s in B]
for lo, hi in ((0, 3.6), (3.6, 5.0), (5.0, 6.0), (6.0, 6.4)):
    xs = np.arange(lo, hi + .01, .2); G = np.array([[(x, *q) for q in rail(x)] for x in xs]); X = lambda e: np.array([[(x + e, *q) for q in rail(x + e)] for x in xs]); du = X(.05) - X(-.05); dv = np.gradient(G, axis=1); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); N = N if N[len(xs) // 2, 3, 1] < 0 else -N
    h = np.full(G.shape[:2], np.nan)
    for i in range(G.shape[0]):
        for j in range(G.shape[1]):
            q = T.ray_cast(Vector(G[i, j] + N[i, j] * .5), Vector(-N[i, j]), 1.2)
            if q[0] is not None: h[i, j] = .5 - q[3]
    print("x %.1f a %.1f : hauteur de la peau sur la tole theorique : mini %.3f maxi %.3f ; par rang" % (lo, hi, np.nanmin(h), np.nanmax(h)), np.nanmax(h, 0).round(3))
