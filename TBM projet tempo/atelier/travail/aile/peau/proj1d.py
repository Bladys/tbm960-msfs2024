import sys, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
from cal_hegm import *
from scipy.optimize import least_squares
V = np.asarray(G.VIS_BOUDIN_H, float); U = np.array(UH); u1, u2 = U[:7], U[7:]
d = (U[-1] - U[0]) / np.linalg.norm(U[-1] - U[0]); s = (U - U[0]) @ d; print("ecart a la droite (px)", np.round((U - U[0]) @ [-d[1], d[0]], 1))
def fit(x, s):
    f = lambda q: (q[0] * (x - 170) + q[1]) / (q[2] * (x - 170) + 1) - s
    r = least_squares(f, [80, 2000, 0.0], x_scale=[10, 1000, .001]); return np.sqrt((r.fun ** 2).mean()), r.x, r.fun
R = []
for i in range(25, 50):
    for j in range(i + 7, 52):
        if j + 6 > len(V): continue
        x = np.r_[V[i:i + 7], V[j:j + 6]]; e, q, z = fit(x, s); R.append((e, i, j, x[0] * .0254, x[7] * .0254, q))
R.sort(key=lambda r: r[0])
for r in R[:12]: print("rms %.1f px  groupe interieur a partir de la vis %d (%.3f m), exterieur %d (%.3f m)" % r[:5], np.round(r[5], 5))
print("espacements px interieur", np.round(np.diff(s[:7]), 0), "exterieur", np.round(np.diff(s[7:]), 0))
