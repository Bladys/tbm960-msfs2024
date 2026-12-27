# k100.py : face du bout d'emplanture droit : points de la photo arrière N2PD -> (a, y) dans le plan x = xh(a) de la gouverne au neutre
import numpy as np
from scipy.optimize import least_squares
from k39 import cam, SRC
import sys; sys.path.insert(0, "../../src")
from sansblender import E
from k99 import droite, M
from PIL import Image
P, c = cam("bl"); k = Image.open("../../recherche/empennage/photos/" + SRC["bl"]).size[0] / c["w"]
XH = lambda a: np.interp(-a, [383, 386, 388, 390, 392, 394, 396, 398, 400.06], [3.25, 2.87, 2.74, 2.57, 2.38, 2.23, 2.08, 2.01, 1.95])
def lire(pts, x0, y0, s, deg=-9.3):
    for u, v in pts:
        t = np.array([x0 + u / s, y0 + v / s]); f = lambda q: (P(droite([[float(XH(q[0])), q[1], q[0]]], -1, deg)) * k - t)[0]
        r = least_squares(f, [-394, 20.5]); a, y = r.x; h, b = float(M.y_plan(XH(a), a, 1)), float(M.y_plan(XH(a), a, -1)); print("pixel %4d %4d : a %.2f y %.2f ; dessus %.2f dessous %.2f ; hauteur relative %.2f (reste %.2g)" % (u, v, a, y, h, b, (y - b) / (h - b), np.abs(r.fun).max()))
print("arête (pli)"); lire([(400, 745), (560, 775), (700, 800), (800, 820)], 3890, 1610, 1600 / 120)
print("limite basse"); lire([(250, 915), (400, 893), (560, 867), (740, 842), (850, 840)], 3890, 1610, 1600 / 120)
print("limite haute"); lire([(580, 560), (700, 648), (835, 745), (860, 765)], 3890, 1610, 1600 / 120)
