import sys; sys.dont_write_bytecode = True
from atelier import *
for v in ("874", "877", "876", "906"):
    for p in ((20.0, -6.0, 50.0), (20.2, -6.6, 46.7), (18.9, -3.6, 51.0)):
        o = mire.oeil(v); p = np.array(p); d = norme(p - o); u = norme(np.cross(d, (0, 0, 1.0))); a, b = pix(v, np.array([p - u * .5, p + u * .5]))[0]; print(v, p, "diametre 1 in =", round(float(np.linalg.norm(a - b)), 1), "px ; distance", round(float(np.linalg.norm(p - o)), 1))
