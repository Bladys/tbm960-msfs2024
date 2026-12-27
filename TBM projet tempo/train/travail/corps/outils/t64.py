# -*- coding: utf-8 -*-
"""Contour du dessous : photo (bonne des deux poses possibles : l'axe fuit vers l'arriere) contre coupes du champ du modele, vus de dessous (avant en haut, +X a droite)."""
import sys, os, types; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
src = open(H + "/t63.py", encoding="utf-8").read().split("s = least_squares")[0]; exec(src)
def pose(F):
    global F0
    F0 = F; s = least_squares(lambda x: np.hypot(*ramene(x, b).T) - 1, [0, 0, 3.1, 0, -.35], loss="soft_l1", f_scale=.02); return s.x
out = {}
for F in (961., 1005., 1047.):
    x = pose(F); R = ramene(x, q); C, n = plan(x); print("F", F, "centre", np.round(C, 3), "n", np.round(n, 3)); X, Z = R[:, 0], -R[:, 1]
    # avant = haut de l'image : le vecteur v du plan suit l'image vers le bas, a l'angle de vue pres
    if (ramene(x, px(0, 372)[None]))[0, 1] > 0: Z = -Z
    if (ramene(x, px(90, 372)[None]))[0, 0] < 0: X = -X
    out[F] = np.stack([X, Z], 1); th = np.degrees(np.arctan2(X, Z)) % 360; print("  " + "  ".join("%.0f/%.3f" % (a, v) for a, v in zip(th, np.hypot(X, Z))))
np.save(D + "/ref/contour_b.npy", np.concatenate([out[1005.], b * 0 if 0 else out[1047.]]))
import importlib.util; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
