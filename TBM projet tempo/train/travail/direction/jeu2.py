import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import cotes_train as K
T2H = np.asarray(K.T2H, float); H2T = np.linalg.inv(T2H)
for b in (-28, -24, -20, -10, 0, 10, 20, 24, 28):
    M = K.etat(1, 0, b, 0); r = []
    for s, g in ((1, "LEVIER_GALET_G"), (-1, "LEVIER_GALET_D")):
        p = T2H @ np.array([s * K.DIR_GALET["x"], 30.17, K.DIR_GALET["z"], 1]); q = H2T @ np.linalg.inv(np.asarray(M["TOURNANT"], float)) @ np.asarray(M[g], float) @ p; r.append(np.round(q[:3], 3).tolist())
    print(b, "angle leviers %.1f" % K.angle_leviers(b) if not isinstance(K.angle_leviers(b), (tuple, list, np.ndarray)) else K.angle_leviers(b), "galet G dans la came", r[0], " galet D", r[1])
