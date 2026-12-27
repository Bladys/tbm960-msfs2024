"""hub_cale.py : les hublots tombent-ils a leur place quand la camera est calee SANS eux ? N330KT (gauche) et N961PG (droite). Aucun rendu."""
import numpy as np
from scipy.optimize import least_squares
def base(p):
    cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr), h * np.cos(cr) - r * np.sin(cr)
def proj(q, X):
    a, r, h = base(q); d = X - q[:3]; z = d @ a; u, v = (d @ r) / z, (d @ h) / z; k = 1 + q[7] * (u * u + v * v) + q[8] * (u * u + v * v) ** 2; return np.c_[3000 + q[6] * u * k, 2000 - q[6] * v * k], z
def cale(P3, P2, idx, q0, sk=.004):
    r = lambda q: np.r_[(proj(q, P3[idx])[0] - P2[idx]).ravel(), q[7] / sk, q[8] / sk]
    return least_squares(r, q0, x_scale=[1, 1, 1, .1, .1, .05, 2000, .1, .1], loss="soft_l1", f_scale=8, max_nfev=3000).x
def dit(t, N, P3, P2, q, idx):
    u, z = proj(q, P3); e = u - P2; print("\n%s   oeil %s focale %.0f def %s" % (t, q[:3].round(2), q[6], q[7:].round(4)))
    for i, (n, a, w) in enumerate(zip(N, e, z)): print("  %s %-16s %6.1f %6.1f px = %5.0f %5.0f mm" % (" " if i in idx else "*", n, a[0], a[1], a[0] * w / q[6] * 1000, a[1] * w / q[6] * 1000))
f3 = lambda u, v: (2520 + .9231 * u, 1540 + .9231 * v); f4 = lambda u, v: (3240 + 1.01538 * u, 1560 + 1.01538 * v); tip = (0, 0, .574)
N = ["pointe cadre pb", "charniere", "poignee G", "poignee D", "coin toit", "hublot 1", "hublot 2", "hublot 3", "loquet AV g", "loquet AV d", "loquet AR g", "loquet AR d", "bosse capot", "pointe cone", "derive haut AR", "derive haut AV"]
P3 = np.array([(.6575, .231, -2.695), (.661, .200, -2.885), (.663, .160, -3.345), (.663, .160, -3.545), (.512, .7165, -3.385), (.578, .530, -4.069), (.578, .510, -4.687), (.569, .489, -5.460), (.533, -.0905, -.956), (.557, -.095, -1.063), (.6435, -.104, -1.687), (.6475, -.112, -1.7925), (.646, -.005, -1.632), tip, (0, 2.6328, -10.1651), (0, 2.6357, -9.5126)])
P2 = np.array([f3(693, 516), f3(813, 562), f4(290, 513), f4(390, 513), f4(226, 104), f4(616, 254), f4(889, 278), f4(1189, 302), (1850, 2317), (1952, 2317), (2475, 2316), (2561, 2316), (2420, 2228), (247, 2259), (5426, 1016), (5270, 976)], float)
q0 = np.load("cam_kt3.npy"); a = list(range(16)); s = [i for i in a if i not in (5, 6, 7)]
dit("N330KT tout", N, P3, P2, cale(P3, P2, a, q0), a); dit("N330KT sans les hublots (*)", N, P3, P2, cale(P3, P2, s, q0), s)
c = lambda u, v: (2250 + u, 1660 + v); n = lambda u, v: (4500 + u / .923077, 1650 + v / .923077); d = lambda u, v: (1150 + u / 1.5, 980 + v / 1.5); s_ = lambda u, v: (200 + u / .8, 1550 + v / .8)
z = lambda a, dz=-.011: 1.0986 - (43.25 - a) * .0254 + dz
M = ["pointe cone", "derive haut AR", "loquet AV g", "loquet AV d", "winglet haut AR", "winglet haut AV", "hublot R1", "hublot R2", "hublot R3", "hublot R4", "issue bas AV", "issue bas AR"]
Q3 = np.array([tip, (0, 2.6328, -10.1651), (-.533, -.0905, -.956), (-.557, -.095, -1.063), (-6.40, .588, -4.695), (-6.40, .588, -4.455), (-.578, .527, z(-158.95)), (-.578, .509, z(-182.95)), (-.573, .500, z(-207.8)), (-.560, .484, z(-232.1)), (-.655, .186, z(-172.83, 0)), (-.655, .177, z(-191.63, 0))])
Q2 = np.array([n(1105, 335), d(64, 125), n(197, 398), n(136, 398), s_(52, 75), s_(150, 62), c(888.5, 110.7), c(617.2, 129.7), c(361.5, 144.2), c(124.2, 159.0), (0, 0), (0, 0)], float)
q0 = np.load("cam_n961_tout.npy"); a = list(range(10)); s = list(range(6)); dit("N961PG tout", M[:10], Q3[:10], Q2[:10], cale(Q3, Q2, a, q0), a); dit("N961PG sans les hublots (*)", M[:10], Q3[:10], Q2[:10], cale(Q3, Q2, s, q0), s)
f = s[:4] + a[6:]; dit("N961PG sans l'aile (*)", M[:10], Q3[:10], Q2[:10], cale(Q3, Q2, f, q0), f)
