"""Axe de la ligne basse : anneaux (bord proche) et milieux de silhouette sur cinq vues."""
from inverse2 import *
from bords import bords
b0, b1 = PA._bas(47.2), PA._bas(37.4); B = norme(b1 - b0)
E1 = norme(np.array((1.0, 0, 0)) - B * B[0]); E2 = np.cross(B, E1)
E2 = E2 if E2[1] > 0 else -E2
RI = {"manchon av": (.60, {"906": .43, "874": .55, "876": .42, "877": .58, "846": .58}), "manchon ar": (.60, {"906": 1.52, "874": 1.60, "876": 1.46, "877": 1.68, "846": 1.62}), "gorge": (.87, {"906": 4.47, "874": 4.62, "876": 4.50, "877": 4.62, "846": 4.60}), "gorge 2": (.87, {"906": 5.52, "874": 5.68, "876": 5.47, "846": 5.62})}
G = {"906": [(1.0, .47, -.62), (4.9, .82, -1.0)], "874": [(1.0, .74, -.42), (5.0, 1.04, -.79)], "876": [(1.0, .77, -.40), (4.9, 1.04, -.79)], "877": [(1.0, .74, -.48)]}
M = []
for v, L in G.items():
    for t, h, b in bords(v, b0, B, L, .08): print(v, t, "haut %.3f bas %.3f milieu %.3f demi %.3f" % (h, b, (h + b) / 2, (h - b) / 2)); M.append((v, bandepix(v, b0, B, t, (h + b) / 2)))
K = list(RI); OB = [(i, v, bandepix(v, b0, B, t, 0)) for i, k in enumerate(K) for v, t in RI[k][1].items()]
def ax(x): return b0 + E1 * x[0] + E2 * x[1], norme(B + E1 * x[2] + E2 * x[3])
def f(x, det=False):
    P, d = ax(x); r1, r2 = [], []
    for v, q in M: a, b = pix(v, H2S(np.array([P - d * 1, P + d * 7])))[0]; u = (b - a) / np.linalg.norm(b - a); r1.append((u[0] * (q - a)[1] - u[1] * (q - a)[0]) / 60)
    for i, v, q in OB: c = ring(v, P, d, x[4 + i], RI[K[i]][0], 61); a, b = pix(v, H2S(np.array([P + d * (x[4 + i] - 1), P + d * (x[4 + i] + 1)])))[0]; u = (b - a) / np.linalg.norm(b - a); D = c - q; lat = np.abs(u[0] * D[:, 1] - u[1] * D[:, 0]); j = int(np.argmin(lat)); r2.append(float(D[j] @ u) / 60)
    return (r1, r2) if det else np.r_[r1, r2, .01 * x[:2], .05 * x[2:4]]
for libre in (True, False):
    x0 = np.r_[0, 0, 0, 0, .1, 1.2, 4.0, 5.0]
    s = least_squares(f, x0, loss="soft_l1", f_scale=.05, diff_step=1e-3) if libre else least_squares(lambda t: f(np.r_[0, 0, 0, 0, t]), x0[4:], loss="soft_l1", f_scale=.05, diff_step=1e-3)
    x = s.x if libre else np.r_[0, 0, 0, 0, s.x]; r1, r2 = f(x, True); P, d = ax(x); print("libre" if libre else "axe actuel", "E1 %.2f E2 %.2f pentes %.4f %.4f" % tuple(x[:4]), "anneaux", dict(zip(K, np.round(x[4:], 2)))); print("  milieux", [(v, round(float(e), 3)) for (v, _), e in zip(M, r1)]); print("  anneaux", [(K[i], v, round(float(e), 3)) for (i, v, _), e in zip(OB, r2)])
    print("  depart", np.round(H2S(P[None])[0], 3), "a t=10.3", np.round(H2S((P + d * 10.3)[None])[0], 3), "sens", np.round(d, 4))
