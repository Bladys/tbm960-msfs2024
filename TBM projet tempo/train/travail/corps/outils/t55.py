# -*- coding: utf-8 -*-
"""Recale la vue de face F avec la bonne face avant de la nervure, et regarde ce que cela change."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
import rayons as Ry, cale_fonderie as CF
from scipy.optimize import least_squares
q = np.array(Ry.proj("F", (.1, 17.5, 2.6))) * 5; x0, y0 = int(q[0] - 575), int(q[1] - 575); s = 900 / 1150
def brut(x, y): return (x0 + y / s) / 5, (y0 + 1150 - x / s) / 5
P = {n: brut(*p) for n, p in dict(vif_h=(400, 120), vif_b=(240, 770), un_h=(500, 145), un_b=(350, 770), deux_h=(555, 190), deux_b=(420, 800)).items()}
for n, p in P.items(): print(n, np.round(p, 1))
CF.OBS[:] = [o for o in CF.OBS if not (o[0] == "F" and o[1] in ("RHG", "RHD", "RBG", "RBD"))] + [("F", "RHD", *P["vif_h"], 2.5), ("F", "RBD", *P["vif_b"], 2.5), ("F", "RHG", *P["un_h"], 2.5), ("F", "RBG", *P["un_b"], 2.5)]
x = CF.depart(); r = least_squares(CF.res, x, loss="soft_l1", x_scale="jac", max_nfev=400); x = r.x; f, cams, pts, ray = CF.lit(x); print("cout", round(r.cost, 1), "f", round(f, 1), {k: round(float(v), 3) for k, v in ray.items()})
for d in CF.res(x, True):
    if d[0] == "F" or max(abs(v) for v in d[2:]) > 4: print("  %s %-10s" % d[:2], " ".join("%6.1f" % v for v in d[2:]))
J = json.load(open(H + "/../ref/cams_fonderie.json"))
for k in CF.PH: print(k, "C", np.round(cams[k][1], 2), "avant", np.round(J["cams"][k]["C"], 2))
for n in ("RHG", "RHD", "RBG", "RBD", "N1D", "N2D", "OD", "OG", "BLF", "BRF", "CLO", "CRO", "LE", "RE"): print("  %-4s" % n, np.round(pts[n], 3), "avant", np.round(J["pts"][n], 3))
json.dump(dict(f=f, cams={k: dict(R=cams[k][0].tolist(), C=cams[k][1].tolist()) for k in CF.PH}, pts={n: pts[n].tolist() for n in CF.PN}, ray={k: float(v) for k, v in ray.items()}), open(H + "/../ref/cams_fonderie2.json", "w"), indent=1)
