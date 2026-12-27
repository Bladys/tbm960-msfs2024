import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils")
import numpy as np, prises as Q
from heurts import *
O = Q.ORI; o1, o3, o4 = O["CON_001"], O["CON_003"], O["CON_004"]
def dep(k, lo, hi): return (k, np.array(lo) + o1 - O[k], np.array(hi) + o1 - O[k])          # pave donne depuis l'origine de la manette
lev = ("CON_001", (-46, 150, -66), (28, 184, -41))
PAV = {"CON_001": lev, "CON_002": ("CON_002", (-19, 121, -35), (19, 146, -4)), "CON_003": dep("CON_003", (17, 155, -38.5), (35, 188.5, -19.5)), "CON_004": dep("CON_004", (-29, 164, -25), (-4, 190.5, -2.5)),
       "CON_005": ("CON_005", (-11, 112, -10), (11, 156, 3)), "CON_005|2": ("fixe", (-82, 46, -3104), (-48, 60, -3044)), "CON_007": ("CON_007", (-22.5, 55, -19.5), (22.5, 72, -1)),
       "CON_008": ("CON_008", (-9, -9.7, -5.1), (9, 5.5, 7.3)), "CON_009": ("CON_009", (-11.5, -19.6, -16.4), (11.5, 1.6, 1.6)), "CON_010": ("CON_010", (-40, -41, -8), (40, 40, 13.5))}
v = Q.P["CON_006"][0] - O["CON_006"]
t = time.time()
for d in (0., -23.4, 12., 30.9):
    for vol in ("UP", "TO", "LDG"):
        R = Q.essaie(PAV, "", Q.etat(d, vol), ["CON_001", "CON_003", "CON_004", "CON_005"], n=60)
        print("manette %5.1f volets %-3s" % (d, vol), {("%s %s" % (c, o)): (n, None if p is None else round(p, 2), x) for (c, o), (n, p, x) in R.items() if p is not None and (p < .995)}, "%.0f s" % (time.time() - t), flush=True)
