# -*- coding: utf-8 -*-
"""Contour reel du dessous de la jupe : pose de la camera D tiree de l'ellipse de la bouche et de la focale, puis contour ramene dans le plan de la bouche, en unites de son rayon."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
from tracef import VueF
D = os.path.dirname(H); F0 = 1046.8 if len(sys.argv) < 2 else float(sys.argv[1])
V = VueF("D", 1.0); P = V.im.rotate(180); W, Hh = P.size; A = np.asarray(P).astype(float); L = A.mean(2)
c0, r0 = np.array([658, 498.]), np.array([347, 321.])
def px(th, y): r = 1.45 - y / 620 * .75; t = np.radians(th); return np.array([c0[0] + r * r0[0] * np.sin(t), c0[1] - r * r0[1] * np.cos(t)])
# lus sur la planche polaire : bord de la bouche (blanc ou bronze contre noir) et contour exterieur
BOUCHE = {0: 352, 15: 352, 45: 372, 60: 376, 75: 384, 90: 392, 105: 398, 120: 396, 135: 392, 150: 386, 165: 380, 180: 376, 195: 372, 210: 372, 225: 374, 240: 376, 255: 374, 270: 366, 285: 358, 300: 350, 315: 350, 330: 350, 345: 352}
CONT = {0: 297, 10: 298, 20: 299, 26: 293, 29: 270, 30: 230, 31: 95, 36: 70, 40: 105, 45: 165, 50: 215, 55: 262, 60: 288, 66: 302, 72: 303, 80: 306, 86: 312, 92: 322, 100: 316, 118: 343, 125: 342, 135: 338, 145: 332, 155: 325, 192: 302, 200: 308, 210: 314, 222: 318, 232: 319, 260: 312, 264: 280, 270: 286, 280: 288, 287: 284, 294: 266, 300: 232, 305: 170, 310: 95, 314: 66, 318: 85, 319: 200, 321: 262, 325: 288, 332: 298, 345: 298}
b = np.array([px(t, y) for t, y in BOUCHE.items()]); q = np.array([px(t, y) for t, y in CONT.items()])
# cercle unite, centre C (camera), normale n ; residu : distance a 1 des points ramenes dans le plan
def plan(x): n = np.array([x[3], x[4], -1.0]); return np.array(x[:3]), n / np.linalg.norm(n)
def ramene(x, p):
    C, n = plan(x); d = np.stack([(p[:, 0] - W / 2) / F0, (p[:, 1] - Hh / 2) / F0, np.ones(len(p))], 1); s = (C @ n) / (d @ n); X = d * s[:, None] - C; u = np.array([1., 0, 0]) - n[0] * n; u /= np.linalg.norm(u); v = np.cross(n, u); return np.stack([X @ u, X @ v], 1)
s = least_squares(lambda x: np.hypot(*ramene(x, b).T) - 1, [0, 0, 3.1, 0, 0], loss="soft_l1", f_scale=.02); x = s.x; print("centre", np.round(x[:3], 3), "normale", np.round(plan(x)[1], 3), "ecarts max", np.round(np.abs(np.hypot(*ramene(x, b).T) - 1).max(), 3))
for signe in (1, -1):
    s = least_squares(lambda x: np.hypot(*ramene(x, b).T) - 1, [0, 0, 3.1, .25 * signe, .25 * signe], loss="soft_l1", f_scale=.02); print("  autre depart", np.round(s.x, 3), round(s.cost, 6))
R = ramene(x, q); th = np.degrees(np.arctan2(R[:, 0], -R[:, 1])) % 360; r = np.hypot(*R.T)
print("theta image -> theta plan, r / R bouche"); print("  ".join("%d:%.0f/%.3f" % (t, a, v) for t, a, v in zip(CONT, th, r)))
np.save(D + "/ref/contour_dessous.npy", np.stack([th, r], 1))
im = P.copy(); d = ImageDraw.Draw(im); d.line([tuple(p) for p in q] + [tuple(q[0])], fill=(0, 255, 60), width=2); d.line([tuple(p) for p in b] + [tuple(b[0])], fill=(255, 0, 0), width=2); im.save(D + "/ref/w40.jpg", quality=90)
