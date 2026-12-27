"""n961.py : cale la photo du vrai 960 N961PG (cote droit, 6000 x 4000)"""
import numpy as np
from scipy.optimize import least_squares
from cam import base
from rendu import *
c = lambda u, v: (2250 + u / .6, 1500 + v / .6); n = lambda u, v: (4500 + u / .923077, 1650 + v / .923077); d = lambda u, v: (1150 + u / 1.5, 980 + v / 1.5); s_ = lambda u, v: (200 + u / .8, 1550 + v / .8)
F = Scene(["FUSELAGE", "AILE_DROITE"], FERME, q=64, livree=None); no = np.array([p["noeud"] for p in F.pieces])
def centre(k): X = F.P[(no == k)[F.M]].reshape(-1, 3); return (X.min(0) + X.max(0)) / 2
H = [centre("VITRE_HUBLOT_R%d" % k) for k in (1, 2, 3, 4)]; print(np.round(H, 3))
W_ = F.P[np.array([p["module"] == "AILE_DROITE" for p in F.pieces])[F.M]].reshape(-1, 3); k = W_[:, 1] > W_[:, 1].max() - .02; print("sommet winglet", W_[k].min(0).round(3), W_[k].max(0).round(3)); S0 = W_[k]
G = F.P[np.array(["PROFONDEUR_D" in p["noeud"] for p in F.pieces])[F.M]].reshape(-1, 3); print("profondeur D", G.min(0).round(3), G.max(0).round(3))
N = ["pointe cone", "derive haut AR", "derive haut AV", "hublot R1", "hublot R2", "hublot R3", "hublot R4", "loquet AV g", "loquet AV d", "winglet haut AR", "winglet haut AV"]
P3 = np.array([(0, .0, .574), (0, 2.6328, -10.1651), (0, 2.6357, -9.5126), *H, (-.533, -.0905, -.956), (-.557, -.095, -1.063), S0[np.argmin(S0[:, 2])], S0[np.argmax(S0[:, 2])]])
P2 = np.array([n(1105, 335), d(64, 125), d(365, 82), c(534, 163), c(371, 173), c(217, 182), c(74, 192), n(197, 398), n(136, 398), s_(52, 75), s_(150, 62)], float)
def proj(q, X):
    a, r, h = base(q); e = X - q[:3]; z = e @ a; u, v = (e @ r) / z, (e @ h) / z; k = 1 + q[7] * (u * u + v * v) + q[8] * (u * u + v * v) ** 2; return np.c_[3000 + q[6] * u * k, 2000 - q[6] * v * k], z
best = None
for ex in (-8, -11, -14):
    for ez in (2, 5, 8):
        v0 = np.array([0, .4, -5.]) - (ex, .0, ez); q0 = np.r_[ex, .0, ez, np.arctan2(v0[0], v0[2]), 0, 0, 5000, 0, 0]
        def r(q): return np.r_[(proj(q, P3)[0] - P2).ravel(), q[7] * 20, q[8] * 20]
        try: s = least_squares(r, q0, x_scale=[1, 1, 1, .1, .1, .05, 2000, .1, .1], loss="soft_l1", f_scale=8, max_nfev=3000)
        except Exception as x: continue
        if best is None or s.cost < best.cost: best = s
q = best.x; u, z = proj(q, P3); e = u - P2; print("cout", best.cost, "oeil", q[:3].round(3), "angles", np.degrees(q[3:6]).round(2), "focale", q[6].round(0), q[7:].round(4))
for a, b, w in zip(N, e, z): print("  %-18s %6.1f %6.1f px = %5.0f %5.0f mm" % (a, b[0], b[1], b[0] * w / q[6] * 1000, b[1] * w / q[6] * 1000))
np.save("cam_n961.npy", q)
