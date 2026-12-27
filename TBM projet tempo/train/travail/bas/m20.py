import sys; sys.argv = ["x"]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/")
import numpy as np, t31 as T
V = T.Vue("ndnrym"); LB, LH = 5.3992, 5.2906
for n, g, s, x, r in (("pivot bas, face de l'axe", "COMPAS_BAS", 0, 1.90, .44), ("pivot haut", "COMPAS_HAUT", 0, 1.90, .50), ("genou", "COMPAS_HAUT", LH, .66, .54)):
    a = np.radians(np.arange(0, 360, 10)); p = V.proj(g, [[x, s + r * np.cos(t), r * np.sin(t)] for t in a], T.LOC[g]); print(n, "centre", p.mean(0).round(1), "u %.1f..%.1f v %.1f..%.1f" % (p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()))
