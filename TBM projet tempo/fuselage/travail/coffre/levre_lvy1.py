# silhouette de la levre avant du cadre dans LVY1 et LVYd, contour commun ou corrige : biais des cameras a l'avant
import os
from camera import *
from PIL import Image
A, B = charge("LVYd_j"), charge("LVY1_j")
if os.environ.get("C") == "1": F._PAN["soute"] = (1, 95, [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], [2.4, 2.2, 2.7, 2.7]); F._MEMO.clear()
KS, CS = F.contour("soute"); C = T.serre(CS, .15, .15); W = T._dehors(C, True); import math
q = [math.radians(a) for a in (0, 18, 36, 54, 72, 90)]; E = [-.03 - .485 * math.sin(a) for a in q] + [-.515, -.515]; Dp = [-.085 - .555 * (1 - math.cos(a)) for a in q] + [-.71, -.93]
P = np.stack([KS.point(C + e * W, d) for e, d in zip(E, Dp)], 1)          # (n, m, 3)
av = P[:, :, 2].mean(1) > -83; P = P[av]; o = np.argsort(P[:, 0, 1]); P = P[o]
for nom, c, V in (("LVY1", B, (150, 200, 250, 300, 330, 360, 400, 450, 500)), ("LVYd", A, (230, 250, 270, 280, 300, 320, 340, 360))):
    U = c.proj(P.reshape(-1, 3)).reshape(P.shape[0], P.shape[1], 2); L = []
    for v in V:
        xs = [np.interp(v, U[np.argsort(U[:, j, 1]), j, 1], U[np.argsort(U[:, j, 1]), j, 0]) for j in range(U.shape[1])]; L.append((v, round(float(max(xs)), 1), round(float(min(xs)), 1)))
    print(nom, "(v, bord interieur, bord exterieur)", L)
