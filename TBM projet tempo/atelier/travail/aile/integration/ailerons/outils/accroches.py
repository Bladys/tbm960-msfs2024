# points de lignes que le mailleur de tole ramene dans le contour (tolerie._accroche) : une entaille s'ouvre quand le bout de la ligne est a l'interieur du panneau
import sys; CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"; sys.path[:0] = [CO, FD]
import numpy as np, importlib, tolerie as T
A0, T0 = T._accroche, T.tole; nom = ["?"]
def acc(C, L, tol=.12):
    C = np.asarray(C, float); R = A0(C, L, tol)
    if len(R) > len(C):
        for q in R:
            if np.min(np.linalg.norm(C - q, axis=1)) > 1e-9:
                B = np.roll(C, -1, 0); d = B - C; t = np.clip(((q - C) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); e = np.linalg.norm(C + t[:, None] * d - q, axis=1).min()
                if e > .025: print("ENTAILLE", nom[0], q.round(2).tolist(), "%.3f in, %s" % (e, "vers l'interieur" if T.dedans(q[None], C)[0] else "vers l'exterieur"))
    return R
def tole(n, *a, **k): nom[0] = n; return T0(n, *a, **k)
T._accroche, T.tole = acc, tole
for m in sys.argv[sys.argv.index("--") + 1:]: M = importlib.import_module("pieces_aile_" + m); M.pieces(); print("vu", m)
