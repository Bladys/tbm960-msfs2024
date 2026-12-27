import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
K = T.K; LB = float(np.linalg.norm(np.array(K.COMPAS_GENOU_T) - np.array(K.COMPAS_BAS_T))); LH = float(np.linalg.norm(np.array(K.COMPAS_GENOU_T) - np.array(K.COMPAS_HAUT_T)))
for v in ("6prd11_f", "a08_f"):
    V = T.Vue(v); print(v, V.et)
    for x in (.05, .3, .585): print("  oeil haut, bout du plan de joint x", x, V.proj("COMPAS_HAUT", [(x, LH + .53, w) for w in (-.10, -.05, 0, .05, .10)], T.LOC["COMPAS_HAUT"]).round(1).tolist())
    for x in (-.64, -.4, -.12): print("  oeil bas, x", x, V.proj("COMPAS_BAS", [(x, LB + .53, w) for w in (-.10, 0, .015, .10)], T.LOC["COMPAS_BAS"]).round(1).tolist())
    print("  centre genou", V.proj("COMPAS_HAUT", [(x, LH, 0) for x in (-.64, 0, .585)], T.LOC["COMPAS_HAUT"]).round(1).tolist())
    a = np.radians(np.arange(0, 360, 15)); q = V.proj("COMPAS_HAUT", [(.3, LH + .53 * np.cos(t), .53 * np.sin(t)) for t in a], T.LOC["COMPAS_HAUT"]); print("  contour barillet haut y", q[:, 1].min().round(1), q[:, 1].max().round(1))
