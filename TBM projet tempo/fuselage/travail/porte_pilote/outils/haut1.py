from relief_test import *
np.set_printoptions(precision=2, suppress=True, linewidth=220)
for s in (61.5, 62.5, 64, 66, 68, 70, 71, 72, 73):
    q, w, t = au([s], 0); f = lambda e, d: K.point(q + e * w, d)[0]
    H = habit(np.array([s]))[0]; y = [f(e, d)[1] for e, d in H]
    print("s %.1f contour y %.2f x %.2f | habillage y min %.2f" % (s, f(0, 0)[1], f(0, 0)[0], min(y[:8])), "| crete e 1.5 d -3.5 : y %.2f x %.2f" % tuple(f(1.5, -3.5)[[1, 0]]), "| e 1.24 : y %.2f" % f(1.24, -3.5)[1], "| base e -1.05 d -1.05 y %.2f" % f(-1.05, -1.05)[1], "| HA y", np.array(y).round(2))
