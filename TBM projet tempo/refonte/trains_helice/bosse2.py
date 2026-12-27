"""carte des hauteurs (mm) de la porte basse et de la porte de jambe fermees, par rapport au plan moyen de la peau d'aile voisine : colonnes = x (envergure), lignes = z (corde)"""
from composantes import *
import numpy as np
from scipy.interpolate import LinearNDInterpolator
t = dict(TRAIN_PRINCIPAL_G=6.6667); K = composantes("TRAIN_GAUCHE", t); W = composantes("AILE_GAUCHE")
def points(c, n=6):
    T = c["V"][c["T"]]; R = [];
    for a in range(n):
        for b in range(n - a): k = n - 1; u, v = a / k, b / k; R.append(T[:, 0] * (1 - u - v) + T[:, 1] * u + T[:, 2] * v)
    return np.concatenate(R)
def dehors(c):
    T = c["V"][c["T"]]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return dict(c, T=c["T"][N[:, 1] < 0])
A = np.concatenate([points(dehors(c)) for c in W if c["mat"].endswith("AILE")]); X0, X1, Z0, Z1 = .9, 2.25, -4.42, -3.62; A = A[(A[:, 0] > X0) & (A[:, 0] < X1) & (A[:, 2] > Z0) & (A[:, 2] < Z1) & (A[:, 1] < -.35)]
gx, gz = np.arange(X0 + .025, X1, .05), np.arange(Z1 - .02, Z0, -.04); print("x      " + " ".join("%5.2f" % x for x in gx))
def carte(P):
    M = np.full((len(gz), len(gx)), np.nan); i = np.clip(((Z1 - P[:, 2]) / .04).astype(int), 0, len(gz) - 1); j = np.clip(((P[:, 0] - X0) / .05).astype(int), 0, len(gx) - 1)
    for a in range(len(gz)):
        for b in range(len(gx)):
            g = (i == a) & (j == b)
            if g.sum() > 5: M[a, b] = np.percentile(P[g, 1], 5)
    return M
Ma = carte(A); Mp = carte(np.concatenate([points(dehors(c)) for c in K if c["mat"].endswith("VOILURE") and len(c["T"]) > 100]))
print("peau d'aile (mm)"); [print("%6.2f " % z + " ".join("%5.0f" % (1e3 * v) if v == v else "    ." for v in r)) for z, r in zip(gz, Ma)]
print("portes (mm)"); [print("%6.2f " % z + " ".join("%5.0f" % (1e3 * v) if v == v else "    ." for v in r)) for z, r in zip(gz, Mp)]
