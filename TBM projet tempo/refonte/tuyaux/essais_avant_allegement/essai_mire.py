import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais")
from mire import *
V = lambda *a: np.array(a, float); norme = lambda v: v / np.linalg.norm(v)
C1 = V(15.67, 5.41, 35.31); D1 = norme(V(.58, -.81, .07)); N1 = norme(V(.67, .02, -.74)); C2 = V(18.94, 2.46, 49.98); Z2 = norme(V(.23, .24, -.94))
O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais/ref/"
z = -Z2                                                      # z du repere Q (vers l'arriere) ?
for n in ("906", "874", "877", "854"):
    T = []
    for s in (-1, 1):
        for d in range(-10, 11): T.append((cercle(C2 + Z2 * d, Z2, 1.07 if abs(d) < 7 else .8), "lime" if d else "red", 1))
        break
    X = [(C1, "C1", "yellow"), (C2, "C2", "yellow"), (C2 + Z2 * 5, "+5", "yellow"), (C2 - Z2 * 5, "-5", "yellow"), (V(16.75, 5.62, 63.92), "coupelle", "cyan"), (V(22.68, -.35, 58.52), "event", "cyan"), (V(18.25, -4.45, 55.9), "bouche2", "cyan"), (V(19.95, -3.95, 55.9), "bouche1", "cyan")]
    print(n, mire(n, O + "m_%s.png" % n, T, None, .8, 1, X))
