# -*- coding: utf-8 -*-
"""Cale un modele de pale (vitesses au rayon efficace, portance, trainee, decrochage) sur les points mesures dans le jeu."""
import numpy as np, sys
from scipy.optimize import least_squares
A = np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/points.npy"); np.random.seed(1)
kt = 1.68781; R = 7.583 / 2
rho = A[:, 8] * 33.8639 * 100 / (287.05 * (A[:, 7] + 273.15)) / 515.379            # pression en inHg, temperature en C -> slug/ft3
V = A[:, 1] * kt; om = A[:, 2] * 2 * np.pi / 60; Q = A[:, 4]; T = A[:, 5]; be = A[:, 6]
ok = (A[:, 6] > 5) & (A[:, 2] > 1700); idx = np.where(ok)[0]
# equilibre les zones : au plus 40 points par case (vitesse, couple)
c = (np.clip(A[idx, 1] // 25, 0, 12) * 10 + np.clip(Q[idx] / 244, 0, 9)).astype(int); S = np.concatenate([np.random.choice(idx[c == k], min(40, (c == k).sum()), replace=False) for k in np.unique(c)])
rho, V, om, Q, T, be = (x[S] for x in (rho, V, om, Q, T, be)); print(len(S), "points,", len(np.unique(c)), "cases")
RR = np.linspace(.25, 1, 7) if "bandes" in sys.argv else None
def modele(p, rho, V, om, be, thr=1.02, S0=4 * R * R / 3.6):
    rr, kS, a, d0, cd0, K, As, n = p; r = rr * R; U = om * r; W2 = U * U + V * V; ph = np.arctan2(V, U)
    al = np.radians(be + d0) - ph; cl = a * np.sin(al) * np.cos(al); st = 1 / (1 + (np.abs(al) / As) ** n) if As > 0 else 1
    cl = cl * st; cd = cd0 + K * cl * cl + 1.2 * np.sin(al) ** 2 * (1 - st); q = .5 * rho * W2 * S0 * kS
    return q * (cl * np.cos(ph) - cd * np.sin(ph)) * thr, q * r * (cl * np.sin(ph) + cd * np.cos(ph)), al, cl
def res(p): t, q, *_ = modele(p, rho, V, om, be); return np.concatenate([(t - T) / 40, (q - Q) / 40])
best = None
for r0 in (.6, .7, .8):
    for As0 in (.3, .5):
        s = least_squares(res, [r0, 1, 3.1, 1.5, .01, .15, As0, 4], bounds=([.4, .3, 1, -8, .001, .01, .08, 1], [1, 2, 7, 10, .1, 1, 2, 12]))
        if best is None or s.cost < best.cost: best = s
p = best.x; t, q, al, cl = modele(p, rho, V, om, be)
print("rayon %.3f  surface x%.3f  pente %.2f  decalage %.2f deg  cd0 %.4f  K %.4f  decrochage %.1f deg puissance %.1f" % (*p[:6], np.degrees(p[6]), p[7])); print("ecarts : poussee %.0f lb, couple %.0f lb.pi" % ((t - T).std(), (q - Q).std()))
o = np.argsort(V + Q / 1e4)
for i in o[::max(1, len(o) // 45)]: print("V %5.0f kt  Q %5.0f / %5.0f   T %5.0f / %5.0f   pas %5.1f  al %5.1f  cl %.2f" % (V[i] / kt, Q[i], q[i], T[i], t[i], be[i], np.degrees(al[i]), cl[i]))
np.save("H:/TBM 980/TBM 960/TBM projet tempo/helice5/p.npy", p)
