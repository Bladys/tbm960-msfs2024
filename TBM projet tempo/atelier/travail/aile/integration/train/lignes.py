import sys, numpy as np
sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train"); from boucle import *
T0 = MV.TABLE.copy(); R0 = np.array([2.692, 2.342, 5.143, -3.080, 2.002, 3.881, -6.788, 7.083])
def forme(P): d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); t = d / l[:, None]; return np.linalg.norm(np.diff(t, axis=0), axis=1) / (.5 * (l[1:] + l[:-1])), l
for a1, a2, a3 in ((.5, .15, 0), (.6, .25, .06), (.45, .12, 0)):
    MV.TABLE[:4] = [R0, a1 * R0 + (1 - a1) * T0[1], a2 * R0 + (1 - a2) * T0[2], a3 * R0 + (1 - a3) * T0[3]]; print(a1, a2, a3); r = []; Pa = None
    for v in (0, .02, .05, .08, .1, .13, .16, .2, .25, .3, .4):
        P = MV.courbe(v); k, l = forme(P); r.append("%.2f: L %.2f r %.2f d %.2f u %.2f" % (v, MV._lg(P), 1 / k.max(), P[:, 2].max(), P[:, 0].max()))
    print("  " + "\n  ".join(r))
