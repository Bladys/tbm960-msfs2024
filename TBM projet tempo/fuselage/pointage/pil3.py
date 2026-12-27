import sys, numpy as np
sys.path[:0] = [".", "../src"]
import surface_fuselage as S
from scipy.optimize import least_squares
from calque import proj, calque
from cab import rot
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import pil2
from pil2 import X, G, F, N, i, dist
av = X[X[:, 2] > -117.2]                                   # bord avant de la porte, ferme
def essai(ap, xp, libre=True):
    def res(p, tout=False):
        A = np.array([xp, 7.8, ap]); B = np.array([xp + p[0], -4.1, ap + p[1]]); r = []
        for ph, tr, psi, dx in (("fhahf651", F, p[2], p[4]), ("n960dh", N, p[3], p[5])): r.append(dist(tr, proj(ph, rot(X[i], A, B, psi)) - (dx, 0)))
        if tout: return r
        return np.concatenate(r + [np.array([p[4] / 1.5, p[5] / 1.5, (p[2] - p[3]) / 3, p[0] / .6])])
    s = least_squares(res, [-.4, -1.2, 119., 119., 0, 0], loss="soft_l1", f_scale=2.0); p = s.x; r = res(p, True); A = np.array([xp, 7.8, ap]); B = np.array([xp + p[0], -4.1, ap + p[1]])
    Q = rot(av, A, B, (p[2] + p[3]) / 2); jeu = Q[:, 0] - S.flanc(Q[:, 1], Q[:, 2], 1, 0)[:, 0]
    print("axe a %.1f x %.1f : bas dx %.2f da %.2f  psi F %.1f N %.1f  decalage px %.1f %.1f  rms %.1f %.1f  jeu bord avant ouvert %.2f..%.2f" % (ap, xp, *p[:2], p[2], p[3], p[4], p[5], np.sqrt((r[0] ** 2).mean()), np.sqrt((r[1] ** 2).mean()), jeu.min(), jeu.max())); return A, B, p
if __name__ == "__main__":
    for ap in (-112.6, -113.4, -114.2, -115.): 
        for xp in (24.6, 25.4): essai(ap, xp)
