# -*- coding: utf-8 -*-
"""Resout de nouveau le calage de la fonderie avec la hauteur des tourillons et de l'axe chrome libres : la piece confirme-t-elle les cotes K ?"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cale_fonderie as C
from scipy.optimize import least_squares
def resout(libre):
    P0 = dict(C.P)
    for n, s in libre.items(): C.P[n] = (P0[n][0], s)
    r = least_squares(C.res, C.depart(), loss="soft_l1", x_scale="jac", max_nfev=300); f, cams, pts, ray = C.lit(r.x); C.P.update(P0); return r.cost, f, cams, pts, ray
for nom, L in (("de base", {}), ("tourillons Y Z libres", {"LE": (.4, 9, 9), "RE": (.4, 9, 9)}), ("axe chrome Y Z libre", {"OD": (.1, 9, 9), "OG": (.1, 9, 9)}), ("trous nervure et patte libres", {n: (.15, 9, 9) for n in ("N1D", "N2D", "N1G", "N2G", "P1D", "P2D", "P1G", "P2G")})):
    c, f, cams, pts, ray = resout(L); print("%-32s cout %.1f f %.0f" % (nom, c, f), "tourillon", np.round((pts["LE"] + pts["RE"])[1:] / 2, 2), "axe chrome", np.round((pts["OD"] + pts["OG"])[1:] / 2, 2), "nervure", np.round(pts["N1D"][1:], 2), np.round(pts["N2D"][1:], 2), "patte", np.round(pts["P1D"][1:], 2), np.round(pts["P2D"][1:], 2), "cornes", np.round(pts["CLO"], 2), np.round(pts["CRO"], 2))
