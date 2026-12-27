# -*- coding: utf-8 -*-
"""Camera affine de l'image a 1086,5 s du film (collier gauche et bras a galet), ajustee sur des points connus du modele ; puis contour reel du bras ramene dans le plan X = .66 de la jambe."""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/avion/src")
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
import numpy as np
from PIL import Image, ImageDraw
P = [("chapeau du galet", (2.415, 14.32, -4.93), (883, 573)), ("dome du boulon bas", (.90, 16.45, -2.55), (645, 257)), ("vis de butee", (2.10, 14.83, 2.10), (102, 408)), ("raccord", (-.03, 15.60, -2.89), (675, 325)),
     ("boite haut avant", (2.56, 16.47, 1.04), (262, 240)), ("boite haut arriere", (2.60, 16.42, -.66), (460, 262)), ("boite bas avant", (2.56, 14.76, 1.04), (232, 442)), ("boite bas arriere", (2.60, 14.80, -.66), (435, 462))]
W = np.array([[*q, 1] for _, q, _ in P]); U = np.array([u for *_, u in P], float); C, *_ = np.linalg.lstsq(W, U, rcond=None)
for (n, q, u), e in zip(P, W @ C - U): print("%-20s %s ecart %5.1f %5.1f px" % (n, u, *e))
print("echelle : X %.0f  Y %.0f  Z %.0f px/in" % tuple(np.linalg.norm(C[i]) for i in range(3))); print(C.round(2))
def plan(uv, X=.66): A = C[1:3].T; return np.linalg.solve(A, (np.asarray(uv, float) - C[3] - X * C[0]).T if np.ndim(uv) == 1 else (np.asarray(uv, float) - C[3] - X * C[0]).T).T
av = [(690, 303), (700, 305), (715, 310), (730, 320), (742, 335), (752, 355), (765, 390), (780, 430), (792, 465), (803, 500), (815, 548)]; ar = [(810, 128), (828, 180), (852, 240), (872, 290), (885, 330), (897, 365), (905, 400), (910, 430), (913, 455), (922, 500), (935, 540)]
for n, L in (("bord avant", av), ("bord arriere", ar)):
    for X in (.66, -.66): print(n, "X", X, [tuple(q) for q in plan(L, X).round(2)])
M = [(18.16, -2.21), (17.93, -2.14), (16.43, -2.16), (15.88, -2.44), (16.03, -2.94), (15.97, -3.27), (15.80, -3.53), (15.09, -3.98), (14.49, -4.25), (13.93, -4.58), (13.84, -4.81), (14.13, -5.29), (14.33, -5.35), (15.18, -5.01), (15.52, -4.94), (18.17, -3.51), (18.30, -3.13), (18.30, -2.50)]
a = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/refs/train/video/g1086.5_1850_960_440.jpg").convert("RGB"); d = ImageDraw.Draw(a)
for X, c in ((.66, (255, 0, 0)), (-.66, (0, 90, 255))):
    q = [tuple(np.array([X, y, z, 1]) @ C) for y, z in M]; d.line(q + q[:1], fill=c, width=2)
a.save("H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_avant/images/bras_1086.png")
