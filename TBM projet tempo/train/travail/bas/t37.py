import sys; sys.argv = ["x"]; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
from t31 import *
V = Vue("ndnrym"); k = 1172 / 800
F = lambda x, y: ((x - 20) * k, (y - 130) * k)
hd = lambda x, y: F(425 + x * 1.0685 / 6, 290 + y * 1.0685 / 6)
bd = lambda x, y: F(370 + (x * 1.0685 - 910) / 8.18, 610 + y * 1.0685 / 8.18)
def cercle(Q):
    Q = np.array(Q); A = np.c_[2 * Q, np.ones(len(Q))]; c = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]; return "centre (%.3f, %.3f) r %.3f" % (c[0], c[1], math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2))
import math
L = [("haut : cercle noir du croissant", "COMPAS_HAUT", MH, hd, [(430, 0), (640, 60), (770, 180), (795, 300), (780, 420), (745, 500)], (1.05, 1.13, 1.21)), ("haut : bord du pied", "COMPAS_HAUT", MH, hd, [(380, 40), (470, 65), (600, 110), (690, 180), (760, 260), (775, 330)], (1.21, 1.56, 1.9)), ("haut : chambrage", "COMPAS_HAUT", MH, hd, [(180, 430), (250, 270), (420, 200), (600, 270), (685, 440), (620, 590), (440, 660), (270, 590)], (1.85, 1.9)), ("haut : anneau clair dehors", "COMPAS_HAUT", MH, hd, [(240, 430), (440, 262), (640, 430), (440, 630)], (1.90, 1.98)), ("haut : anneau clair dedans", "COMPAS_HAUT", MH, hd, [(290, 430), (450, 300), (610, 430), (440, 590)], (1.9, 1.98)), ("haut : trou", "COMPAS_HAUT", MH, hd, [(345, 430), (450, 330), (550, 430), (445, 535)], (1.75, 1.85)),
     ("bas : arc noir, dehors", "COMPAS_BAS", MB, bd, [(1290, 250), (1450, 285), (1600, 390), (1700, 540), (1725, 660), (1720, 800)], (1.10, 1.21)), ("bas : arc noir, dedans", "COMPAS_BAS", MB, bd, [(1290, 265), (1420, 300), (1560, 385), (1650, 510), (1690, 640), (1690, 800)], (1.21, 1.9)), ("bas : chambrage", "COMPAS_BAS", MB, bd, [(975, 800), (1050, 660), (1200, 580), (1380, 630), (1490, 740), (1525, 830)], (1.85, 1.9)), ("bas : trou", "COMPAS_BAS", MB, bd, [(1130, 800), (1180, 745), (1270, 725), (1370, 760), (1400, 820)], (1.75, 1.85)), ("bas : point", "COMPAS_BAS", MB, bd, [(985, 585)] * 3, (1.9, 1.94))]
for n, g, M, h, P, X in L:
    for x in X:
        Q = [V.rayon(g, *h(*p), x, M)[1:] for p in P]; print("%-34s X %.2f" % (n, x), cercle(Q) if n[-5:] != "point" else "", " ".join("(%.2f,%.2f)" % tuple(q) for q in Q))
