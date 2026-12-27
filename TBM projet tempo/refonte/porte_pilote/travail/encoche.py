import sys, os
sys.dont_write_bytecode = True
SF, src = sys.argv[sys.argv.index("--") + 1:][:2]; os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF, os.path.dirname(os.path.abspath(__file__))): sys.path.insert(0, p)
import bpy, numpy as np
import fonte as C, pieces_fus_porte_pilote as M
M.trous_()
for nu in (0, 2, 3, 5, 6):
    L = []
    for a in np.arange(-127.0, -115.9, .5):
        m = 9
        for x in (20.4, 20.8, 21.2, 21.6, 22.0, 22.6, 23.4, 24.2):
            y = np.arange(-12.2, -7.0, .01); f = M.f_bas(np.c_[np.full(len(y), x), y, np.full(len(y), a)], nu); i = np.nonzero(f <= 0)[0]; m = min(m, y[i[0]]) if len(i) else m
        L.append("%.2f" % m)
    print("nu", nu, "bas de la garniture, a -127 a -116 :", " ".join(L))
