import sys, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
import cal_hegm as C
from cal_hegm import *
for x in (143.2, 157, 195): print(x, "bord haut a %.2f y %.2f" % (G.BOUDIN_H(x), G.y_haut(x, float(G.BOUDIN_H(x)))), "bas a %.2f y %.2f" % (G.BOUDIN_B(x), G.y_bas(x, float(G.BOUDIN_B(x)))), "BA", float(G.a_ba(x)))
print("camera de depart R0", R0, "pos", p0, "angles")
# projection avec la camera de depart
PH = vis(XH, G.BOUDIN_H, "h", .30); print(np.round(proj(np.r_[0, 0, 0, p0, np.log(16840)], PH) - np.array(UH), 0).T)
UHa, UBa, UCa = np.array(UH), np.array(UB), np.array(UC, float)
def res(q, t=False):
    dh, db, dc = q[9:12]; xb = np.r_[q[7] + 3.555 * np.arange(5), q[8] + 3.555 * np.arange(6)]; PH, PB = vis(XH, G.BOUDIN_H, "h", .30 + dh), vis(xb, G.BOUDIN_B, "b", .30 + db); P3 = CL + [0, 0, dc]; e1, e2, e3 = proj(q, PH) - UHa, proj(q, PB) - UBa, distl(UCa, proj(q, P3))
    if t: return e1, e2, e3
    return np.r_[(e1 / 4).ravel(), (e2 / 4).ravel(), (e3 / 4).ravel(), (q[6] - np.log(16840)) / .05, (q[9:12]) / .6]
for f0 in (16840,):
    for seed in range(12):
        rg = np.random.default_rng(seed); q0 = np.r_[rg.normal(0, .15, 3) * (seed > 0), p0 + rg.normal(0, 25, 3) * (seed > 0), np.log(f0), 142, 187.4, 0, 0, 0]
        s = least_squares(res, q0, x_scale=np.r_[.02, .02, .02, 10, 10, 10, .05, 1, 1, .3, .3, .3], loss="soft_l1", f_scale=2, max_nfev=3000); e = res(s.x, True); q = s.x
        print(seed, "cout %.1f" % s.cost, "f %.0f" % np.exp(q[6]), "pos", q[3:6], "xb", q[7:9], "da haut %.2f bas %.2f cloison %.2f" % tuple(q[9:12]), "rms px %.1f %.1f %.1f" % tuple(np.sqrt((z ** 2).sum(1).mean()) for z in e))
