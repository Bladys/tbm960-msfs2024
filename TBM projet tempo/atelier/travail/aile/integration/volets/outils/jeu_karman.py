# -*- coding: utf-8 -*-
"""x de la paroi du karman vue du volet (rayon venant de x=45 vers le fuselage) pour des (a, y) de la peau du volet"""
import sys; sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import numpy as np, cotes_aile as G
D = np.load(W + "/travail/aile/integration/volets/karman.npz"); N = list(D.files); T = np.concatenate([D[n] for n in N]); K = np.concatenate([[i] * len(D[n]) for i, n in enumerate(N)])
def rayon(y, a, x0=45.0):
    p, q, r = T[:, 0, 1:], T[:, 1, 1:], T[:, 2, 1:]; P = np.array([y, a]); d = (q[:, 0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r[:, 0] - p[:, 0]); d = np.where(abs(d) < 1e-12, 1e-12, d)
    u = ((P[0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (P[1] - p[:, 1]) * (r[:, 0] - p[:, 0])) / d; v = ((q[:, 0] - p[:, 0]) * (P[1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (P[0] - p[:, 0])) / d; m = (u >= 0) & (v >= 0) & (u + v <= 1); x = T[:, 0, 0] + u * (T[:, 1, 0] - T[:, 0, 0]) + v * (T[:, 2, 0] - T[:, 0, 0]); m &= x < x0
    if not m.any(): return None, None
    i = np.nonzero(m)[0][np.argmax(x[m])]; return x[i], N[K[i]]
if __name__ == "__main__":
    n = G.U_VOLET; p0 = G.RAIL_I.pt(0, 0, G.PLANS["volet_i"][1])
    for a in np.arange(-176, -198.1, -1.0):
        L = []
        for f in ("h", "m", "b"):
            x = 30.5
            for _ in range(8):
                yh, yb = float(G.y_haut(x, a)), float(G.y_bas(x, a)); y = {"h": yh - .05, "b": yb + .05, "m": .5 * (yh + yb)}[f]; x = p0[0] - ((y - p0[1]) * n[1] + (a - p0[2]) * n[2]) / n[0]
            k, nm = rayon(y, a); L.append("%s y %.2f volet x %.2f karman %s %s" % (f, y, x, "%.2f" % k if k is not None else "rien", (nm or "").replace("CTX_KARMAN_", "")))
        print("%.1f | " % a + " | ".join(L))
