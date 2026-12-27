"""F-HEGM : le dessus de la cloison s'explique-t-il par une cloison de hauteur constante, posee de biais (bord arriere decale vers le bout d'aile) ?"""
import sys, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/peau")
import cal_hegm as C
from cal_hegm import *
np.set_printoptions(suppress=True, precision=2, linewidth=170)
UHa, UBa = np.array(UH), np.array(UB); V = np.asarray(G.VIS_BOUDIN_H, float); i, j = 31, 45
z = lambda u, v: (700 + u / 1.5, 1300 + v / 1.5)
NEZ = np.array([z(103, 392), z(130, 335), z(165, 275), z(210, 215), z(270, 160), z(340, 122), z(400, 105)]); TOP = np.array([z(440, 98), z(650, 101), z(900, 115), z(1100, 136), z(1300, 160), z(1500, 190), z(1680, 218)])
A0 = -139.3
def pt(a, h, x0, b):   # cloison de biais : x = x0 + b (A0 - a) / 38
    x = x0 + b * (A0 - np.asarray(a, float)) / 38; return np.stack([x, G.y_haut(x, np.asarray(a, float)) + np.asarray(h, float) / 25.4, np.asarray(a, float)], 1)
AV = np.array(G.CLOISON["avant"])
def nez(q): return pt(AV[:, 0], AV[:, 1], q[13], q[12])
def dessus(q): a = np.arange(-143.0, -178, -.5); return pt(a, 50 + q[11] * (-143 - a) / 34, q[13], q[12])
def res(q, t=False, forme=False, biais=False, xl=False, fs=.02):
    q = q.copy(); q[11] = q[11] if forme else 0; q[12] = q[12] if biais else 0; q[13] = q[13] if xl else 143.2
    XX = np.r_[V[i:i + 7] + q[9], V[j:j + 6] + q[10]]; xb = np.r_[q[7] + 3.555 * np.arange(5), q[8] + 3.555 * np.arange(6)]; PH, PB = vis(XX, G.BOUDIN_H, "h", .30), vis(xb, G.BOUDIN_B, "b", .30); e1, e2 = proj(q, PH) - UHa, proj(q, PB) - UBa; e3 = distl(NEZ, proj(q, nez(q))); e4 = distl(TOP, proj(q, dessus(q)))
    if t: return e1, e2, e3, e4
    return np.r_[(e1 / 4).ravel(), (e2 / 4).ravel(), (e3 / 4).ravel(), (e4 / 4).ravel(), (q[6] - np.log(15300)) / fs, q[9:11] / .3, q[11] / 30, q[12] / 5, (q[13] - 143.2) / 1]
for nom, kw in (("droite", {}), ("biais", dict(biais=True)), ("biais + x libre", dict(biais=True, xl=True)), ("hauteur libre", dict(forme=True))):
    q0 = np.r_[0, 0, 0, p0, np.log(15300), 139.97, 185.72, 0, 0, 0, 0, 143.2]; s = least_squares(res, q0, kwargs=kw, x_scale=np.r_[.02, .02, .02, 10, 10, 10, .05, 1, 1, .5, .5, 5, 1, 1], loss="soft_l1", f_scale=2, max_nfev=3000); q = s.x; e = res(q, True, **kw)
    print("%-16s cout %.1f f %.0f pos %s dx %s biais %.2f x0 %.2f dh %.1f | rms px haut %.1f bas %.1f nez %.1f dessus %.1f" % (nom, s.cost, np.exp(q[6]), q[3:6], q[9:11], q[12], q[13], q[11], *np.sqrt([(w ** 2).sum(1).mean() for w in e]))); print("    dessus", e[3][:, 1])
