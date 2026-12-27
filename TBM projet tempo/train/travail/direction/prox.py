import sys; sys.dont_write_bytecode = True
from geo_np import *
import numpy as np, io, contextlib
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
with contextlib.redirect_stdout(io.StringIO()): import cotes_train as K
Z = np.load("tout.npz"); A, B = np.array(K.BIELLE_DIR_AV, float), np.array(K.RELAIS_B, float); u = (B - A) / np.linalg.norm(B - A); ya = np.array(K.dt(0, 1, 0), float); ya -= (ya @ u) * u; ya /= np.linalg.norm(ya); M = repere_np(A, u, ya); I = np.linalg.inv(M)
for n in ("DIR_LEVIER_V", "DIR_BIELLE"):
    V = np.unique(np.round(Z[n + "|V"], 4), axis=0); L = V @ I[:3, :3].T + I[:3, 3]            # x local = haut, z = vers le relais, y = lateral
    m = (L[:, 2] > .55) & (L[:, 2] < 1.35) & (abs(L[:, 1]) < .7) & (abs(L[:, 0]) < .8); print(n, m.sum()); q = L[m]; print(np.round(q[np.argsort(q[:, 2])], 2).tolist()[:60])
