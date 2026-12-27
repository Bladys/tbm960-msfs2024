# -*- coding: utf-8 -*-
"""Mesure le calage reel de la pale du haut a 30 in (0,762 m) dans le modele, pour plusieurs instants de PROPELLER_PITCH : coupe des triangles par le plan y = 0,762."""
from outils_rendu import *
def coupe_y(V, h):
    d = V[:, :, 1] - h; P = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        g = (d[:, i] * d[:, j]) < 0; k = d[g, i] / (d[g, i] - d[g, j]); P.append(V[g, i] + k[:, None] * (V[g, j] - V[g, i]))
    return np.concatenate(P)
if __name__ == "__main__":
    S = charge(["HELICE"], {"HELICE": {"PROPELLER_PITCH": .13}}); print([(s["noeud"], len(s["V"]), s["V"].reshape(-1, 3).min(0).round(2).tolist(), s["V"].reshape(-1, 3).max(0).round(2).tolist()) for s in S])
    print("instant  image  calage attendu   corde: angle/au plan de rotation, longueur, epaisseur (m)")
    for beta in (86.1, 60, 40, 19.5, 11, 0, -9.3):
        im = 90 - beta; t = im * 12 / 360
        S = charge(["HELICE"], {"HELICE": {"PROPELLER_PITCH": t}}); V = np.concatenate([s["V"] for s in S if s["noeud"] == "PROP_DETAIL_MESH"]); P = coupe_y(V, .762); P = P[(np.abs(P[:, 0]) < .3)][:, [0, 2]]
        c = P - P.mean(0); w, U = np.linalg.eigh(c.T @ c); d = U[:, 1] * (1 if U[0, 1] > 0 else -1); print("%.3f s  %5.1f  %6.1f   angle %.1f, corde %.3f, epaisseur %.3f, %d points, x %.3f a %.3f, z %.3f a %.3f" % (t, im, beta, np.degrees(np.arctan2(d[1], d[0])), np.ptp(c @ d), np.ptp(c @ U[:, 0]), len(P), P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()))
