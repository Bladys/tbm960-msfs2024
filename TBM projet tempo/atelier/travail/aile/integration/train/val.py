import sys, numpy as np
sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train"); from boucle import *
print("PORTE_BASSE", G.PORTE_BASSE); print("D_AXES", G.D_AXES, "JEU", G.JEU_PORTE)
loc = lambda P: np.asarray(P, float) - MV.BASE
print("H0", loc(G.COMPAS_H0), "B0", loc(G.COMPAS_B0), "S0", loc(G.COMPAS_S0), "BF", loc(G.BIELLE_FUT0), "BP", loc(G.BIELLE_PORTE0), "RACCORD", loc(G.RACCORD_FREIN))
T0 = MV.TABLE.copy()
F = {"actuel": T0[0], "5.1": [2.761, 2.836, 5.217, -2.776, 4.298, 3.752, -7.173, 5.56], "5.0": [2.651, 2.713, 5.425, -2.665, 4.073, 3.981, -7.128, 5.702]}
for n, q in F.items():
    MV.TABLE[0] = q
    for t in (.75, .8, .85, .88, .92, 1.0):
        Q, h, av = jeu(0, t); i = h.argmin(); print("%-7s train %.2f  hauteur mini au-dessus de la peau %.2f  en x %.2f a %.2f" % (n, t, h.min(), Q[i, 0], Q[i, 2]))
