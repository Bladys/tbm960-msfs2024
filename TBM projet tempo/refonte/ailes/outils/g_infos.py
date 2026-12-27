import sys, os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); sys.path[:0] = [A + "/aile", A + "/commun"]
import numpy as np
import cotes_aile as G
print("TRAPPES"); [print("  ", i, t) for i, t in enumerate(G.TRAPPES_RONDES)]
for n in ("PURGES", "AMARRAGE", "BOUCHON", "PITOT", "MISE_A_L_AIR", "OAT", "TERRE", "MARCHE", "RADAR", "BANDE_D", "PALETTE_D", "NERVURES", "X_JOINT_PEAU", "OUVERTURE_TRAIN", "VIS_SAUMON", "MECHES"):
    v = getattr(G, n, None); print(n, v if not hasattr(v, "shape") else np.round(v, 2).tolist())
for x in (29.7, 50, 80, 110, 140, 170, 200, 230): print(x, "BA %.2f BOUDIN_H %.2f B %.2f LEVRE %.2f LEVRE_B %.2f LONG_AR %.2f BF %.2f" % tuple(float(f(x)) for f in (G.a_ba, G.BOUDIN_H, G.BOUDIN_B, G.LEVRE, G.LEVRE_B, G.LONGERON_AR, G.a_bf)))
