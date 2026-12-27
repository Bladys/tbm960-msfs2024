"""F-HEGM : camera calee sur les vis du boudin (rangee haute : abscisses connues ; rangee basse : decalage libre par groupe) et le nez de la cloison"""
import sys, json, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
import cal_hegm as C
from cal_hegm import *
UHa, UBa, UCa = np.array(UH), np.array(UB), np.array(UC, float)
def res(q, t=False, cloison=True, dv=.30):
    xb = np.r_[q[7] + 3.555 * np.arange(5), q[8] + 3.555 * np.arange(6)]; PH, PB = vis(XH, G.BOUDIN_H, "h", dv), vis(xb, G.BOUDIN_B, "b", dv); e1, e2, e3 = proj(q, PH) - UHa, proj(q, PB) - UBa, distl(UCa, proj(q, CL))
    if t: return e1, e2, e3
    r = np.r_[(e1 / 8).ravel(), (e2 / 8).ravel(), (q[6] - np.log(16840)) / .8, (q[7:9] - [139.5, 186.8]) / 6]; return np.r_[r, (e3 / 8).ravel()] if cloison else r
best = None
for cl_ in (False, True):
    for f0 in (12000, 16840, 24000, 32000):
        d = p0 - np.array([185, -4, -132.]); p1 = np.array([185, -4, -132.]) + d * f0 / 16840
        s = least_squares(res, np.r_[0, 0, 0, p1, np.log(f0), 139.5, 186.8], x_scale=np.r_[.02, .02, .02, 10, 10, 10, .05, 1, 1], loss="soft_l1", f_scale=2, max_nfev=3000, kwargs=dict(cloison=cl_)); e = res(s.x, True); q = s.x; D = np.linalg.norm(np.array([185, -4, -132.]) - q[3:6]); k = np.exp(q[6]) / D
        print("cloison dans le calage" if cl_ else "vis seules", "f0", f0, "cout %.2f" % s.cost, "f %.0f" % np.exp(q[6]), "pos", q[3:6], "xb", q[7:9], "rms px : haut %.1f bas %.1f cloison %.1f" % tuple(np.sqrt((z ** 2).sum(1).mean()) for z in e), "px/in %.0f" % k)
        if cl_ and (best is None or s.cost < best[0].cost): best = (s, e, k)
s, e, k = best; q = s.x
for n, z in zip(("vis extrados", "vis intrados", "cloison"), e): print(n, "\n", (z / k).T, "in")
np.savez(TR + "peau/cam_hegm.npz", R=Ro.from_rotvec(q[:3]).as_matrix() @ R0, pos=q[3:6], f=np.exp(q[6]), xb=q[7:9])
