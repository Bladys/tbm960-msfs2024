import sys, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D); sys.argv = ["x", "x"]
import plan2 as Q, mouv_fus_vitrage as M
assert np.allclose(M.panneau(1, 2, 3, 4, 5, 6), Q.L.panneau(1, 2, 3, 4, 5, 6))
print(" ".join("%.2f:%.2f" % (s, Q.jeu(M.cles(M.SORTIE, s))[0].min()) for s in np.linspace(0, 1, 51)))
