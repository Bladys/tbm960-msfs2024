# -*- coding: utf-8 -*-
"""Quel decrochage de pale donne H3 (stall_aoa_scaler 0.9) face a H1 (1.69) ? Memes autres parametres."""
import numpy as np, sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5"); sys.argv = [""]
from points import lis, D
from scipy.optimize import least_squares
kt = 1.68781; R = 7.583 / 2; p0 = np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/p.npy"); S0 = 4 * R * R / 3.6
def mod(rho, V, om, be, As, n, f=0, p=p0, thr=1.02):
    rr, kS, a, d0, cd0, K, *_ = p; r = rr * R; U = om * r; W2 = U * U + V * V; ph = np.arctan2(V, U); al = np.radians(be + d0) - ph
    st = 1 / (1 + (np.abs(al) / As) ** n); cl = a * np.sin(al) * np.cos(al) * st; cd = cd0 + K * cl * cl + 1.2 * np.sin(al) ** 2 * (1 - st); q = .5 * rho * W2 * S0 * kS
    return q * (cl * np.cos(ph) - cd * np.sin(ph)) * thr, q * r * (cl * np.sin(ph) + cd * np.cos(ph))
import glob
for nom in ("H1", "H3"):
    A = lis(sorted(glob.glob(D + "tenue_Rays_Essai_%s_*.csv" % nom))[-1]); t = A[:, 0]; g = np.gradient(A[:, 2], t); m = (A[:, 2] > 1800) & (np.abs(g) < 25) & (A[:, 6] > 4); B = A[m][::25]
    rho = B[:, 8] * 3386.39 / (287.05 * (B[:, 7] + 273.15)) / 515.379; V = B[:, 1] * kt; om = B[:, 2] * np.pi / 30
    f = lambda x: np.concatenate([(mod(rho, V, om, B[:, 6], *x)[0] - B[:, 5]) / 40, (mod(rho, V, om, B[:, 6], *x)[1] - B[:, 4]) / 40]); s = min((least_squares(f, [a0, n0], bounds=([.1, 1], [3, 12])) for a0 in (.4, .8) for n0 in (2, 4)), key=lambda s: s.cost)
    T, Q = mod(rho, V, om, B[:, 6], *s.x); print(nom, len(B), "points ; decrochage %.1f deg, puissance %.2f ; ecarts poussee %.0f, couple %.0f" % (np.degrees(s.x[0]), s.x[1], (T - B[:, 5]).std(), (Q - B[:, 4]).std()))
    for i in range(0, len(B), max(1, len(B) // 12)): print("   V %4.0f  pas %5.1f  Q %5.0f / %5.0f  T %5.0f / %5.0f" % (B[i, 1], B[i, 6], B[i, 4], Q[i], B[i, 5], T[i]))
