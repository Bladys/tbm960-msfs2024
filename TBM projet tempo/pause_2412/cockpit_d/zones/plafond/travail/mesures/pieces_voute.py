# -*- coding: utf-8 -*-
"""Places des pieces du plafond, rayons coupes par une voute y = Y0 - K x^2 (fleche mesuree sur les deux aerateurs)."""
import numpy as np
from calage_plafond import cale, rayon, plein, P, pan, tole
from pieces_plafond import B, L
v = cale(False).x
def coupe(o, d, Y0, K):
    A, Bq, C = K * d[0] ** 2, d[1] + 2 * K * o[0] * d[0], o[1] - Y0 + K * o[0] ** 2
    t = (-Bq + np.sqrt(Bq * Bq - 4 * A * C)) / (2 * A) if abs(A) > 1e-12 else -C / Bq
    return o + d * t
def H(b, q, Y0=32.3, K=.0077):
    o, k, at = B[b]; z = np.array([[o[0] + (q[0] - at[0]) / k, o[1] + (q[1] - at[1]) / k]]); c, d = rayon(v, plein(z)[0]); return coupe(c, d, Y0, K)
if __name__ == "__main__":
    for Y0 in (32.0, 32.3, 32.6):
        print("--- Y0", Y0)
        for n, b, Q in L:
            pts = np.array([H(b, q, Y0) for q in Q]); print("%-28s" % n, "  ".join("(%6.2f %5.2f %7.2f)" % tuple(p) for p in pts), " milieu (%.2f %.2f) cordes mm %.0f %.0f" % (pts[:, 0].mean(), pts[:, 2].mean(), 25.4 * np.linalg.norm(pts[0] - pts[1]), 25.4 * np.linalg.norm(pts[-1] - pts[-2])))
