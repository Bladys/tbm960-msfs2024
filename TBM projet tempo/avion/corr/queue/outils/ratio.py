import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/queue/src/fuselage")
import numpy as np, inspect, pieces_fus_empennage as E
src = inspect.getsource(E.arete_dorsale).replace("X = np.sqrt(np.maximum(A[:, None]", "print('k     yp     ap      yq     aq      xq    l     2Rsil/xq2  A/xq2'); [print('%5.2f %6.2f %8.2f %6.2f %8.2f %5.2f %5.2f %7.2f %7.2f' % (k[i], yp[i], ap[i], yq[i], aq[i], xq[i], l[i], 2 * _R_DOR(ap[i]) * si[i] * l[i] / max(xq[i] ** 2, 1e-6), A[i] / max(xq[i] ** 2, 1e-6))) for i in range(14, n)]; X = np.sqrt(np.maximum(A[:, None]", 1)
exec(src, E.__dict__); E.__dict__["arete_dorsale"]()
y = np.array([47.2, 48, 50, 55]); 
for q in y:
    a = float(E.ba_derive(q)); d = np.array([.02, .1, .3, .8]); x = E.x_derive(np.full(4, q), a - d); print("derive y %.1f : x2/(2 d) = rayon de nez apparent" % q, np.round(x ** 2 / (2 * d), 3))
