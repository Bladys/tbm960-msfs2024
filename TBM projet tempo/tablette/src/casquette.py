# -*- coding: utf-8 -*-
"""Hauteur de la casquette au-dessus du logement, et de tout ce qui se trouve dans le volume du fourreau."""
import numpy as np, geo as G
np.set_printoptions(precision=1, suppress=True, linewidth=220)
L = [(nom, mat, T) for nom, mat, T in G.morceaux("TBM960_FUSELAGE", 0)] + [("P:" + nom, mat, T) for nom, mat, T in G.morceaux("TBM960_POSTE", 0, sans=("PANEL_COLLISION",))]
A = np.concatenate([t for *_, t in L]); I = np.concatenate([np.full(len(t), i) for i, (_, _, t) in enumerate(L)]); b0, b1 = np.array([-.43, .40, -2.92]), np.array([-.13, .66, -2.55]); q = ((A.max(1) > b0) & (A.min(1) < b1)).all(1); A, I = A[q], I[q]; print(len(A), "triangles dans le volume", sorted({(L[i][0], L[i][1], int((I == i).sum())) for i in set(I)}, key=lambda x: -x[2]))


def colonne(x, z):
    """hauteurs y (mm) de toutes les surfaces a la verticale de (x, z)"""
    P = A[:, :, [0, 2]]; a, b, c = P[:, 0], P[:, 1], P[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); ok = np.abs(d) > 1e-12; d = np.where(ok, d, 1); p = np.array([x, z]); u = ((p[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[0] - a[:, 0])) / d; ok &= (u >= 0) & (v >= 0) & (u + v <= 1); y = A[ok, 0, 1] + u[ok] * (A[ok, 1, 1] - A[ok, 0, 1]) + v[ok] * (A[ok, 2, 1] - A[ok, 0, 1]); o = np.argsort(y); return (y[o] * 1000).round(1), I[ok][o]


for z in (-2.905, -2.89, -2.875, -2.862, -2.85, -2.82, -2.78, -2.74, -2.70, -2.66, -2.63, -2.60):
    print("z %.3f" % z, " | ".join("x%.0f:" % (x * 1000) + ",".join("%.0f%s" % (y, {"TBM960_CABINE": "", "TBM960_OUVRANTS": "o", "TBM960_PARE_BRISE": "v"}.get(L[i][1], L[i][1][7:9])) for y, i in zip(*colonne(x + .0007, z + .0003))) for x in (-.175, -.20, -.2776, -.32, -.35, -.38)))
# contour de l'ouverture : premiere surface rencontree vers l'avant depuis z = -3.0
def avant(x, y):
    P = A[:, :, :2]; a, b, c = P[:, 0], P[:, 1], P[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); ok = np.abs(d) > 1e-12; d = np.where(ok, d, 1); u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / d; ok &= (u >= 0) & (v >= 0) & (u + v <= 1); z = A[ok, 0, 2] + u[ok] * (A[ok, 1, 2] - A[ok, 0, 2]) + v[ok] * (A[ok, 2, 2] - A[ok, 0, 2]); z = np.sort(z[z > -2.97]); return z
print("premiere surface devant (mm de z depuis la face -2894.3) : lignes = hauteur, colonnes = x")
X = np.arange(-.165, -.401, -.015); print("        " + " ".join("%6.0f" % (x * 1000) for x in X))
for y in np.arange(.532, .455, -.006): print("y %.0f" % (y * 1000), " ".join(("%6.1f" % ((avant(x + .0004, y + .0003)[0] + 2.8943) * 1000)) if len(avant(x + .0004, y + .0003)) else "     -" for x in X))
