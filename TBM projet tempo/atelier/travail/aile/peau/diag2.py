"""F-HEGM : focale EXIF (105 mm, 16 800 px), decalage libre des deux groupes de vis en haut comme en bas ; ce qui ancre l'abscisse : le nez de la cloison"""
import sys, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
import cal_hegm as C
from cal_hegm import *
UHa, UBa, UCa = np.array(UH), np.array(UB), np.array(UC, float); V = np.asarray(G.VIS_BOUDIN_H, float)
def modele(q, i, j):
    XX = np.r_[V[i:i + 7] + q[9], V[j:j + 6] + q[10]]; xb = np.r_[q[7] + 3.555 * np.arange(5), q[8] + 3.555 * np.arange(6)]
    return vis(XX, G.BOUDIN_H, "h", .30), vis(xb, G.BOUDIN_B, "b", .30)
def res(q, i, j, t=False):
    PH, PB = modele(q, i, j); e1, e2, e3 = proj(q, PH) - UHa, proj(q, PB) - UBa, distl(UCa, proj(q, CL))
    if t: return e1, e2, e3
    return np.r_[(e1 / 4).ravel(), (e2 / 4).ravel(), (e3 / 4).ravel(), (q[6] - np.log(16800)) / .02, q[9:11] / .5]
R = []
for i in range(28, 35):
    for j in range(43, 48):
        q0 = np.r_[0, 0, 0, p0, np.log(16800), V[i], V[j], 0, 0]; s = least_squares(res, q0, args=(i, j), x_scale=np.r_[.02, .02, .02, 10, 10, 10, .05, 1, 1, .5, .5], loss="soft_l1", f_scale=2, max_nfev=2000); e = res(s.x, i, j, True); R.append((s.cost, i, j, s.x, [np.sqrt((z ** 2).sum(1).mean()) for z in e]))
R.sort(key=lambda r: r[0])
for c, i, j, q, r in R[:8]: print("cout %.1f" % c, "i", i, "j", j, "x %.1f %.1f" % (V[i], V[j]), "f %.0f" % np.exp(q[6]), "pos", q[3:6], "xb", q[7:9], "dx", q[9:11], "rms px haut %.1f bas %.1f cloison %.1f" % tuple(r))
c, i, j, q, r = R[0]; e = res(q, i, j, True)
for x in (150., 195.): d = np.linalg.norm(np.array([x, 0, -134.]) - q[3:6]); print("x", x, "distance %.0f in, %.1f px/in" % (d, np.exp(q[6]) / d))
for n, z in zip(("vis extrados", "vis intrados", "cloison"), e): print(n, "\n", (z / 95).T, "in")
np.savez(TR + "peau/cam_hegm.npz", R=Ro.from_rotvec(q[:3]).as_matrix() @ R0, pos=q[3:6], f=np.exp(q[6]), xb=q[7:9])
