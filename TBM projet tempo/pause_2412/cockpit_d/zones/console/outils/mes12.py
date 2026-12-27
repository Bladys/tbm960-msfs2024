import sys; sys.path.insert(0, ".")
import numpy as np, photos as PH, math
from cotes import *
def arc(px, im="B", R=RA):
    """point de l'arc du dos vu en un pixel : (x mm a droite, theta degres)"""
    o, d = PH.rayon(im, [px]); o, d = np.asarray(o, float), d[0]; p, q = (o - PIV)[1:], d[1:]; r = R / MM; A, B_, C_ = q @ q, 2 * p @ q, p @ p - r * r; t = (-B_ - math.sqrt(B_ * B_ - 4 * A * C_)) / 2 / A; X = o + t * d - PIV; return np.array([-X[0] * MM, math.degrees(math.atan2(-X[2], X[1]))])
def P(x, y, o): return arc((o[0] + (x - o[2]) / 3, o[1] + (y - o[3]) / 3))
O = {1: (2520, 1820, 0, 0), 2: (2470, 2160, 0, 280), 3: (2410, 2700, 0, 680), 4: (3060, 1835, 480, 0), 5: (3020, 2180, 480, 280), 6: (2990, 2730, 480, 680)}
def T(nom, k, bl, br, tl, tr):
    a, b, c, d = [P(*q, O[k]) for q in (bl, br, tl, tr)]; f = lambda t: math.radians(t) * RA; print("%-8s g : x %.1f..%.1f  milieu x %.2f  theta milieu %.2f  hauteur %.2f mm  largeur %.1f" % (nom, a[0], b[0], (a + b + c + d)[0] / 4, (a + b + c + d)[1] / 4, (f(a[1] - c[1]) + f(b[1] - d[1])) / 2, (b[0] - a[0] + d[0] - c[0]) / 2))
def Ba(nom, k, a, b): p, q = P(*a, O[k]), P(*b, O[k]); print("%-8s barre x %.1f..%.1f theta %.2f / %.2f" % (nom, p[0], q[0], p[1], q[1]))
Ba("MAX g h", 1, (103, 61), (374, 68)); T("MAX g", 1, (105, 150), (352, 154), (118, 108), (357, 113)); Ba("MAX g b", 1, (63, 199), (339, 206))
Ba("MAX d h", 4, (568, 65), (838, 72)); T("MAX d", 4, (558, 148), (800, 155), (572, 110), (805, 115)); Ba("MAX d b", 4, (539, 202), (813, 209))
Ba("IDLE g h", 2, (54, 396), (343, 404)); T("IDLE g", 2, (67, 528), (322, 536), (83, 443), (332, 450)); Ba("IDLE g b", 2, (33, 576), (322, 583))
Ba("IDLE d h", 5, (565, 387), (856, 395)); T("IDLE d", 5, (564, 519), (822, 526), (572, 434), (828, 441)); Ba("IDLE d b", 5, (553, 568), (845, 576))
T("REV g", 3, (136, 895), (350, 902), (149, 783), (380, 789)); Ba("REV g b", 3, (71, 965), (371, 973)); T("REV d", 6, (562, 858), (772, 865), (568, 745), (802, 753)); Ba("REV d b", 6, (553, 933), (855, 941))
# epaisseur des barres (pixels du montage -> mm)
for n, k, a, b in (("MAX", 1, (220, 57), (220, 72)), ("MAX b", 1, (200, 193), (200, 212)), ("IDLE h", 2, (200, 383), (200, 417)), ("IDLE b", 2, (180, 562), (180, 597)), ("REV", 3, (220, 944), (220, 994))): p, q = P(*a, O[k]), P(*b, O[k]); print("epaisseur", n, round(math.radians(q[1] - p[1]) * RA, 2))
# GND FEATHER sur D (pan avant)
def av(px, im="D"): X = PH.sur_plan(im, [px], M_AVANT[:3, 3], M_AVANT[:3, 2] * MM)[0]; return app(np.linalg.inv(M_AVANT), X[None])[0][:2]
q = lambda x, y: av((2370 + (x - 960) / 6, 2360 + y / 6)); print("GND FEATHER texte", [q(*c).round(1).tolist() for c in ((1030, 183), (1455, 188), (1027, 122), (1460, 127))]); print("crochet gauche", [q(*c).round(1).tolist() for c in ((1050, 230), (1043, 590), (1060, 622), (1115, 632))], "crochet droit", [q(*c).round(1).tolist() for c in ((1438, 230), (1438, 278))]); print("garde", [q(*c).round(1).tolist() for c in ((1092, 222), (1400, 222), (1092, 590))])
