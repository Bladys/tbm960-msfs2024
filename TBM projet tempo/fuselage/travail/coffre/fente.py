# petite fente noire de la levre du cadre, pres du compas (LVYd 856-861, 208.5) : point de la levre le plus proche dans l'image
import os, math
from camera import *
A = charge("LVYd_j")
F._PAN["soute"] = (1, 95, [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], [2.4, 2.2, 2.7, 2.7]); F._MEMO.clear()
KS, CS = F.contour("soute"); C = T.serre(CS, .15, .15); W = T._dehors(C, True)
q = [math.radians(a) for a in range(0, 91, 9)]; E = [-.03 - .485 * math.sin(a) for a in q] + [-.515] * 3; D = [-.085 - .555 * (1 - math.cos(a)) for a in q] + [-.71, -.82, -.93]
P = np.stack([KS.point(C + e * W, d) for e, d in zip(E, D)], 1); ok = P[:, 0, 1] > 3; U = A.proj(P.reshape(-1, 3)).reshape(P.shape[0], P.shape[1], 2)
for p in ((856.3, 208.8), (858.5, 208.6), (861, 208.3)):
    d = np.linalg.norm(U - p, axis=2) + 1e3 * ~ok[:, None]; i, j = np.unravel_index(np.argmin(d), d.shape); print(p, "dist px %.2f" % d[i, j], "point", np.round(P[i, j], 2), "e %.2f d %.2f" % (E[j], D[j]), "a - bord avant", round(P[i, j, 2] - P[:, 0, 2].max(), 2))
import re
s = open("../../src/pieces_fus_coffre.py", encoding="utf-8").read(); m = re.search(r"BANDEAU\s*=\s*(\[.*?\])\s*(?:#|;|\n)", s); (x0, y0), (x1, y1) = eval(m.group(1))[:2]; print("BANDEAU", (x0, y0), (x1, y1))
n = np.array([y1 - y0, x0 - x1, 0.0]) * -1; n /= np.linalg.norm(n); O = np.array([x0, y0, 0.0]); _B = KS.point(T.serre(CS, .4, .4)); f = _B[:, 2] > _B[:, 2].mean(); Q = _B[f]; Q = Q[np.argsort(Q[:, 1])]; a0 = np.interp(6.2, Q[:, 1], Q[:, 2]); G = _B[~f]; G = G[np.argsort(G[:, 1])]; a1 = np.interp(6.2, G[:, 1], G[:, 2])
for p in ((856.3, 208.8), (858.5, 208.6), (861, 208.3), (858.5, 209.6)): r = A.rayon(np.array([p], float))[0]; t = ((O - A.pos) @ n) / (r @ n); X = A.pos + t * r; print(p, "sur le bandeau", np.round(X, 2), " fraction x %.3f" % ((X[0] - x0) / (x1 - x0)), " a - a0 %.2f" % (X[2] - a0), "a0 %.2f a1 %.2f" % (a0, a1))
