import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import cotes_train as K
A, B = np.array(K.RELAIS_A, float), np.array(K.PEDALES_LOIN, float); print("trou K", K.RESSORT)
for b in (-28, -24, -20, -16, -12, -8, -4, 0, 4, 8, 12, 16, 20, 24, 28):
    M = np.asarray(K.etat(1, 0, b, 0)["BIELLE_RESSORT"], float); a, c = (M @ np.r_[A, 1])[:3], (M @ np.r_[B, 1])[:3]; u = (c - a) / np.linalg.norm(c - a); f = lambda z: a + u * (z - a[2]) / u[2]
    print("%+3d  bout avant %s   a -92 : %s   a -88 : %s" % (b, np.round(a, 2), np.round(f(-92.0), 2), np.round(f(-88.0), 2)))
