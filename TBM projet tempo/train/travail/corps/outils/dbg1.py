import sys, importlib.util
sys.dont_write_bytecode = True; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0, SRC)
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; sp = importlib.util.spec_from_file_location("ce", A[0]); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C); rec = []; o = C._conge
def w(a, b, r, c): rec.append((a, b, r, c, o(a, b, r, c))); return rec[-1][-1]
C._conge = w; f = C.champ_corps(perce=False)
for y in np.arange(20.40, 20.26, -.01):
    rec.clear(); d = f(np.array([[-1.2, y, 1.58]])); print("DBG y %.2f d %.4f" % (y, d[0]), [tuple(round(float(np.ravel(v)[0]), 4) for v in q) for q in rec])
