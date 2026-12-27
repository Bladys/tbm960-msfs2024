from relief_test import *
from cam980 import p980, r980
from crete2 import ray
np.set_printoptions(precision=2, suppress=True, linewidth=220)
def pt(q, v, d):
    a, y = -129.2 + .809 * q + .588 * v, 22.2 - .588 * q + .809 * v; x = np.arange(15, 26.5, .01); P = np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1); r = REL(P); return P[np.abs(r[2] - d).argmin()]
for v in (-.74, 0, .5, 1.0):
    for d in (-1.0, -1.5, -2.7, -3.5):
        P = np.array([pt(q, v, d) for q in (.6, 2.7, 4.8)]); r = REL(P); print("v %.2f d %.1f" % (v, d), "w", r[4], "e", r[3], "y", P[:, 1], "px t980", p980(P).round(0).tolist())
print("fente", [ray(r980, p, (-1.0, -1.5, -2, -2.7)) for p in ((402, 302), (427, 360))])
