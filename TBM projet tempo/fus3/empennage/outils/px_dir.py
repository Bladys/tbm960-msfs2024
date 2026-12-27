# points d'une planche sup.py -> face gauche de la derive et de la direction (y, a)
import sys, numpy as np
from plan_px import rayon
from lois import *
def face(k, c, dl, dh, L, pts, X=None):
    o, d = rayon(k, c, dl, dh, L, pts); X = X or E.x_derive; x = np.full(len(d), c[0], float)
    for _ in range(12): t = (x - o[0]) / d[:, 0]; P = o + d * t[:, None]; x = X(P[:, 1], P[:, 2])
    return P
if __name__ == "__main__":
    e = ("n14", (1, 52.6, -357.5), 2.2, 2.0, 900); c = ("n14", (1.5, 94.4, -385.8), 2.2, 2.0, 900)
    for nom, v, pts in (("encoche : haut", e, [(400, 135), (470, 185), (555, 245), (640, 305)]), ("encoche : bas", e, [(300, 270), (380, 320), (446, 372), (531, 432), (560, 452)]), ("encoche : trait clair du fond", e, [(645, 335), (580, 445)]), ("encoche : vis, bout du joint", e, [(595, 565), (690, 595)]), ("corne : dessous", c, [(0, 228), (150, 270), (265, 305), (310, 320)]), ("corne : coin", c, [(330, 340), (360, 372), (390, 405), (410, 430)]), ("corne : fond", c, [(425, 450), (400, 500), (350, 585), (310, 650), (285, 675)]), ("corne : bas", c, [(150, 595), (200, 630), (250, 668)]), ("corne : vis", c, [(388, 660)]), ("saumon : dessus", c, [(0, 330), (100, 362), (200, 395)]), ("corne : angle du saumon", c, [(205, 400), (160, 490)]), ("ferrure claire", c, [(245, 597), (300, 635), (330, 600)])):
        P = face(*v, pts); print("%-30s" % nom, " ".join("(%.2f, %.2f)" % (y, a) for _, y, a in P))
