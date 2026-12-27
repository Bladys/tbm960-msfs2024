import numpy as np
from scipy.optimize import least_squares
from cam import base
from rendu import *
f3 = lambda u, v: (2520 + .9231 * u, 1540 + .9231 * v); f4 = lambda u, v: (3240 + 1.01538 * u, 1560 + 1.01538 * v)
H = Scene(["HELICE"], FERME, q=64, livree=None); g = np.array(["CONE" in p["noeud"] for p in H.pieces])[H.M]; X = H.P[g].reshape(-1, 3); tip = X[np.argmax(X[:, 2])]; print("pointe du cone", tip.round(4))
N = ["pointe cadre pb", "charniere", "poignee G", "poignee D", "coin toit", "hublot 1", "hublot 2", "hublot 3", "loquet AV g", "loquet AV d", "loquet AR g", "loquet AR d", "bosse capot", "pointe cone", "derive haut AR", "derive haut AV"]
P3 = np.array([(.6575, .231, -2.695), (.661, .200, -2.885), (.663, .160, -3.345), (.663, .160, -3.545), (.512, .7165, -3.385), (.578, .530, -4.069), (.578, .510, -4.687), (.569, .489, -5.460), (.533, -.0905, -.956), (.557, -.095, -1.063), (.6435, -.104, -1.687), (.6475, -.112, -1.7925), (.646, -.005, -1.632), tip, (0, 2.6328, -10.1651), (0, 2.6357, -9.5126)])
P2 = np.array([f3(693, 516), f3(813, 562), f4(290, 513), f4(390, 513), f4(226, 104), f4(616, 254), f4(889, 278), f4(1189, 302), (1850, 2317), (1952, 2317), (2475, 2316), (2561, 2316), (2420, 2228), (247, 2259), (5426, 1016), (5270, 976)], float)
def proj(q, X):
    a, r, h = base(q); d = X - q[:3]; z = d @ a; u, v = (d @ r) / z, (d @ h) / z; k = 1 + q[7] * (u * u + v * v) + q[8] * (u * u + v * v) ** 2; return np.c_[3000 + q[6] * u * k, 2000 - q[6] * v * k], z
q0 = np.r_[np.load("cam_kt.npy")[:7], 0, 0]
def r(q): return (proj(q, P3)[0] - P2).ravel()
s = least_squares(r, q0, x_scale=[1, 1, 1, .1, .1, .05, 2000, .1, .1], loss="soft_l1", f_scale=8, max_nfev=5000); q = s.x; u, z = proj(q, P3); e = u - P2
print("oeil", q[:3].round(3), "angles", np.degrees(q[3:6]).round(2), "focale", q[6].round(0), "deformation", q[7:].round(4))
for n, a, d in zip(N, e, z): print("  %-18s ecart %6.1f %6.1f px   = %5.0f %5.0f mm" % (n, a[0], a[1], a[0] * d / q[6] * 1000, a[1] * d / q[6] * 1000))
np.save("cam_kt3.npy", q)
