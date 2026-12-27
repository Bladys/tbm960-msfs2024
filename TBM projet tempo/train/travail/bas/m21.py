import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import numpy as np, t31 as T
K = T.K; T2H = np.array(K.T2H); p = np.r_[(-.66, 12.84, 3.47), 1]
for c in (2.3, 2.1, 1.9):
    M = K.etat(1, c, 0, 0); h = T2H @ p
    for g in ("COMPAS_HAUT", "COMPAS_BAS"): q = np.linalg.inv(M[g] @ T2H @ T.LOC[g]) @ h; print(c, g, "x %.3f s %.3f w %.3f" % tuple(q[:3]))
# profondeur du dessous du compas superieur au droit de la boucle : points du haut de la boucle ramenes dans le repere du compas superieur a +2,3
M = K.etat(1, 2.3, 0, 0); A = np.linalg.inv(M["COMPAS_HAUT"] @ T2H @ T.LOC["COMPAS_HAUT"]) @ M["COMPAS_BAS"] @ T2H @ T.LOC["COMPAS_BAS"]
for q in ((-.76, 1.72, -1.04), (-.62, 1.55, -1.19), (-.49, 1.40, -1.27), (-.55, 1.47, -1.235), (-.41, 1.31, -1.285), (-.30, 1.15, -1.25), (-.21, .97, -1.18), (-.13, .80, -1.11)): print(q, "-> haut", (A @ np.r_[q, 1])[:3].round(3))
