from pts25 import *
s = np.arange(0, 120.2, 4.0); print("d_bride", " ".join("%.0f:%.2f" % (a, b) for a, b in zip(s, np.asarray(Q.d_bride(s)))))
import numpy as np
# profondeur du dos sur une grille (y, a) au milieu de la garniture
for y in (8, 5, 2, -1, -4, -7):
    L = []
    for a in np.arange(-142, -114, 2.0):
        x = np.arange(19, 26.3, .02); P = np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1); r = REL(P); ch, fa, dos = Q.tronc(r, False); f = Q.f_bas(P); i = np.nonzero(f < 0)[0]; j = np.nonzero(dos < 0)[0]
        L.append("%s" % ("%5.2f/%5.2f" % (x[i[-1]], np.interp(x[i[-1]], x, r[11])) if len(i) else "    -      "))
    print("y %3d " % y, " ".join(L))
