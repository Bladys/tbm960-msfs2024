import sys, numpy as np
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import pieces_aile_equipement as E, cotes_aile as G
r = E.cordon(); C = np.asarray(r[1]); print("cordon", C.shape)
P = G.PEAU.point(C) if C.shape[1] == 2 else C; i = np.argsort(-P[:, 2])[:0]
for s, n in ((1, "extérieur"), (-1, "intérieur")):
    k = np.nonzero((P[:, 0] - 177.4) * s > 0)[0]; k = k[np.argsort(-P[k, 2])][:4]; print(n, "près du nez :", [tuple(np.round(P[j], 2)) for j in k])
print("bornes x", np.round(P[:, 0].min(), 2), np.round(P[:, 0].max(), 2)); print("RADAR", {k: G.RADAR[k] for k in ("collier", "vis") if k in G.RADAR}, "E.X0", E.X0)
