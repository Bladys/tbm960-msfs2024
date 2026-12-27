from relief_test import *
from cam980 import r980, p980
np.set_printoptions(precision=2, suppress=True)
o = None
for nom, px in [("clair", (190, 440)), ("clair", (190, 560)), ("clair", (205, 650)), ("cd crete", (215, 697)), ("sombre", (228, 700)), ("sombre", (250, 765)), ("sombre", (275, 830)), ("sombre", (300, 885)), ("sombre", (330, 950)), ("sombre", (365, 1010)), ("sombre", (395, 1045)), ("bas", (440, 1070)), ("bas", (500, 1100)), ("bas", (585, 1130)), ("cd joint", (115, 707)), ("anneau", (346, 1056)), ("teton", (147, 765)), ("vis", (200, 905))]:
    o, d = r980(px); d = d[0]; t = np.arange(60, 260, .05); P = o + t[:, None] * d; ok = (P[:, 0] > 15) & (P[:, 0] < 27) & (P[:, 1] > -14.5) & (P[:, 1] < 30) & (P[:, 2] > -148.5) & (P[:, 2] < -112.5); P = P[ok]; r = REL(P); s = "%-9s %-12s" % (nom, px)
    for dd in (-.75, -1.5, -2.5, -3.0, -3.5, -4.0, -4.5, -5.2):
        i = np.nonzero((r[2][:-1] - dd) * (r[2][1:] - dd) <= 0)[0]
        s += "  %4.1f rate       " % dd if not len(i) else "  %4.1f e%5.2f y%5.1f" % (dd, r[3][i[0]], P[i[0], 1])
    print(s)
