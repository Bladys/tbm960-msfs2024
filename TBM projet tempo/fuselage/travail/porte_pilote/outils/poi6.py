from fen2 import *
def H_(q, v, d):
    a, y = -129.2 + .809 * q + .588 * v, 22.2 - .588 * q + .809 * v; x = np.arange(17.0, 26.0, .01); r = REL(np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1)); i = np.abs(r[2] - d).argmin(); return np.array([x[i], y, a]), r[:, i]
for q in (-.3, 0, 1, 2, 3, 4, 4.6):
    pass
print("paroi : px -> point sur la peau d'embrasure sans la poignee")
Q._LEV = lambda z: np.full(len(z), 9.0); Q._FPO = lambda z: np.full(len(z), 9.0)
for px in ((401, 301), (404, 308), (412, 325), (420, 342), (428, 361), (404, 297), (441, 382), (441, 381)):
    P = tape(px); r = REL(P[None])[:, 0]; a, y = P[2], P[1]; print(px, np.round(P, 2), "w %.2f d %.2f q %.2f v %.2f" % (r[4], r[2], (a + 129.2) * .809 - (y - 22.2) * .588, (a + 129.2) * .588 + (y - 22.2) * .809))
