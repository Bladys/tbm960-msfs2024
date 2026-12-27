"""F-HEGM : calage avec le dessus de la cloison ; teste une cloison a hauteur constante ou qui diminue vers l'arriere, et l'horizon de la peau"""
import sys, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
import cal_hegm as C
from cal_hegm import *
UHa, UBa = np.array(UH), np.array(UB); V = np.asarray(G.VIS_BOUDIN_H, float); i, j = 31, 45
z = lambda u, v: (700 + u / 1.5, 1300 + v / 1.5)
NEZ = np.array([z(103, 392), z(130, 335), z(165, 275), z(210, 215), z(270, 160), z(340, 122), z(400, 105)]); TOP = np.array([z(440, 98), z(650, 101), z(900, 115), z(1100, 136), z(1300, 160), z(1500, 190), z(1680, 218)])
HOR = np.array([z(900, 330), z(1100, 303), z(1300, 280), z(1500, 254), z(1640, 238)])
def topline(h1, h2):   # hauteur (mm) h1 a a = -144, h2 a a = -177
    a = np.arange(-143.0, -178, -.5); h = h1 + (h2 - h1) * (-143 - a) / 34; return np.array([hy(q, w) for q, w in zip(a, h)])
def res(q, t=False, forme=False, fs=.06):
    XX = np.r_[V[i:i + 7] + q[9], V[j:j + 6] + q[10]]; xb = np.r_[q[7] + 3.555 * np.arange(5), q[8] + 3.555 * np.arange(6)]; PH, PB = vis(XX, G.BOUDIN_H, "h", .30), vis(xb, G.BOUDIN_B, "b", .30); e1, e2 = proj(q, PH) - UHa, proj(q, PB) - UBa; e3 = distl(NEZ, proj(q, CL)); e4 = distl(TOP, proj(q, topline(50, 50 + (q[11] if forme else 0))))
    if t: return e1, e2, e3, e4
    return np.r_[(e1 / 4).ravel(), (e2 / 4).ravel(), (e3 / 4).ravel(), (e4 / 4).ravel(), (q[6] - np.log(16800)) / fs, q[9:11] / .5, q[11] / 30]
for forme in (False, True):
    for fs in (.02, .1):
        q0 = np.r_[0, 0, 0, p0, np.log(16800), V[i], V[j], 0, 0, 0]; s = least_squares(res, q0, kwargs=dict(forme=forme, fs=fs), x_scale=np.r_[.02, .02, .02, 10, 10, 10, .05, 1, 1, .5, .5, 5], loss="soft_l1", f_scale=2, max_nfev=3000); q = s.x; e = res(q, True, forme)
        print("forme libre" if forme else "hauteur constante", "cout %.1f" % s.cost, "f %.0f" % np.exp(q[6]), "pos", q[3:6], "dx", q[9:11], "xb", q[7:9], "dh arriere %.1f mm" % q[11], "rms px haut %.1f bas %.1f nez %.1f dessus %.1f" % tuple(np.sqrt((w ** 2).sum(1).mean()) for w in e)); print("   dessus (px)", np.round(e[3][:, 1], 0))
    # horizon de la peau devant la cloison : pour chaque colonne, silhouette des points d'extrados x 143,3 -> 172
    X, A = np.meshgrid(np.linspace(143.3, 172, 60), np.linspace(-136, -178, 85)); P = np.stack([X.ravel(), G.y_haut(X.ravel(), A.ravel()), A.ravel()], 1); u = proj(q, P)
    for h in HOR: g = np.abs(u[:, 0] - h[0]) < 12; m = P[g][u[g, 1].argmin()]; print("   horizon colonne %.0f : photo %.0f, modele %.0f (px, vers le bas) ; point x %.1f a %.1f" % (h[0], h[1], u[g, 1].min(), m[0], m[2]))
np.savez(TR + "peau/cam_hegm3.npz", R=Ro.from_rotvec(q[:3]).as_matrix() @ R0, pos=q[3:6], f=np.exp(q[6]))
