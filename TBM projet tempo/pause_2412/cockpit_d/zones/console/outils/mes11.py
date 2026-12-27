import sys; sys.path.insert(0, ".")
import numpy as np, photos as PH
from cotes import *
def uv(px, plan=M_PONT, im="B"):
    n = plan[:3, 2] * MM; X = PH.sur_plan(im, [px], plan[:3, 3], n)[0]; return app(np.linalg.inv(plan), X[None])[0][:2]
o1, o3, o2 = (1900, 1780, 1.6, 0), (3400, 2280, 1.6, 576), (1800, 2560, 1.3, 1152)
def P(x, y, o): return uv((o[0] + (x - o[3]) / o[2], o[1] + y / o[2]))
def T(nom, bl, br, tl, tr, o):
    a, b, c, d = [P(*q, o) for q in (bl, br, tl, tr)]; m = (a + b + c + d) / 4; print("%-14s centre (%.1f, %.1f) largeur %.1f hauteur %.2f" % (nom, *m, (np.linalg.norm(b - a) + np.linalg.norm(d - c)) / 2, ((c - a)[1] + (d - b)[1]) / 2))
T("NOSE", (217, 90), (417, 94), (222, 52), (417, 57), o1); T("DOWN", (190, 146), (415, 151), (196, 108), (418, 113), o1); T("NOSE2", (84, 818), (291, 824), (92, 777), (294, 782), o1); T("UP2", (126, 880), (228, 884), (131, 842), (231, 845), o1)
for n, L in (("triangle haut", ((235, 262), (332, 263), (294, 191))), ("triangle bas", ((162, 658), (262, 661), (200, 733)))): print(n, [P(*q, o1).round(1).tolist() for q in L])
T("UP", (650, 146), (752, 145), (653, 106), (752, 106), o3); T("TO", (640, 377), (743, 378), (638, 338), (743, 338), o3); T("LDG", (630, 622), (790, 625), (632, 581), (790, 583), o3); T("FLAPS", (749, 840), (1015, 848), (751, 784), (1013, 789), o3)
for n, L in (("barre UP", ((644, 186), (830, 190))), ("barre TO", ((634, 418), (823, 424))), ("barre LDG", ((624, 665), (816, 671)))): print(n, [P(*q, o3).round(1).tolist() for q in L])
T("AILERON TRIM", (1315, 91), (1797, 104), (1330, 45), (1800, 58), o2); T("L", (1363, 152), (1396, 153), (1368, 118), (1396, 119), o2); T("R", (1700, 163), (1742, 165), (1703, 128), (1740, 130), o2)
print("cadre", {n: P(*q, o2).round(1).tolist() for n, q in dict(hg=(1332, 135), g1=(1238, 200), g2=(1212, 345), bg=(1250, 398), bd=(1760, 413), d2=(1822, 370), d1=(1842, 205), hd=(1768, 150), m0=(1424, 140), m1=(1676, 148)).items()})
print("fenetre", [P(*q, o2).round(1).tolist() for q in ((1283, 180), (1803, 193), (1268, 372), (1778, 390))])
# verification sur D : fenetre du basculeur, barres
print("D fenetre", [uv((2130 + x, 2280 + y), im="D").round(1).tolist() for x, y in ((165, 425), (262, 425), (163, 468), (262, 468))]); print("D barres UP TO LDG", [[uv((2130 + x, 2280 + y), im="D").round(1).tolist() for x, y in q] for q in (((511, 349), (538, 349)), ((511, 383), (542, 383)), ((514, 418), (543, 418)))]); print("D cadre", [uv((2130 + x, 2280 + y), im="D").round(1).tolist() for x, y in ((156, 422), (268, 422), (156, 468), (268, 468))])
