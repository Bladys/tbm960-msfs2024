from relief_test import *
import cam330 as c3, cam980 as c9
np.set_printoptions(precision=1, suppress=True)
for s in (76, 78.2, 80, 84, 88, 90, 91, 92, 93, 94, 95, 96, 97, 98):
    P = np.array([K.point(au(s, e)[0], d)[0] for e, d in ((-.03, 0), (-.8, -.75), (-1.2, -.75), (-1.4, -2.8))]); print("s %5.1f H(e -.8) %s | ml_pil %s | t980 %s" % (s, P[1].round(2), c3.p330(P).round(0).tolist(), c9.p980(P).round(0).tolist()))
import numpy as np
for z in ("ho", "dh"):
    print(z, [(-119.0 + 0)])
