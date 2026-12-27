import sys, time, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots")
import chemin as C, mouv_fus_vitrage as M, cotes_fuselage as F
t = time.time(); E = C.champ(C.FIXES, "champ_tout.npy"); print("champ", E.shape, round(time.time() - t, 1))
G = C.mobiles(.7); print({g: len(v) for g, v in G.items()})
R0 = M.pose(None, dict(issue=1.0))
for s in np.r_[0, .02, .05, .1, .2, .3, .4, .5, .55, .58, .6, .62, .64, .66, .68, .7, .72, .75, .8, .85, .9, .95, 1]:
    R = M.pose(None, dict(issue=s)); d = []; w = None
    for g, P in G.items():
        Q = P @ R[g][:3, :3].T + R[g][:3, 3]; e = C.dist(E, Q); i = int(e.argmin()); d.append(e[i]); w = (g, np.round(Q[i], 1), round(float(e[i]), 2)) if w is None or e[i] < w[2] else w
    print("%.2f  min %.2f  %s %s" % (s, w[2], w[0], w[1]))
