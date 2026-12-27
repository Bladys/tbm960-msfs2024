import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/avion/src")
import cotes_train as K, numpy as np
from peau_ventre import y_peau
p, d = K._charniere(1); print("axe", p, d)
for a in (-45.05, -47.5, -50, -55, -60, -65, -68, -70, -75, -80, -82.3, -83.8, -85.35, -86, -88, -90, -92, -92.88):
    q = p + (a - p[2]) / d[2] * d; print("a %7.2f  axe x %.3f y %.3f   xch %.3f  peau a xch %.3f  a .3 vers le milieu %.3f   axe - peau %+.3f" % (a, q[0], q[1], K.x_charniere(a), y_peau(K.x_charniere(a), a), y_peau(K.x_charniere(a) - .3, a), q[1] - y_peau(K.x_charniere(a), a)))
