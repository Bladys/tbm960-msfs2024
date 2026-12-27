# -*- coding: utf-8 -*-
"""ajustement commun releve/deplie avec le devers du seuil (tau : l'axe monte vers l'avant), la peau et les reperes horizontaux."""
import sys, numpy as np, joint as J, joint2 as K
from scipy.optimize import least_squares
YA = -10.46; TAU = [0.0]; pj0 = J.pj
def pjt(ph, x, y, a):
    """(x, y) dans le plan du marchepied, a - aM le long de son axe."""
    t = np.radians(TAU[0]); z = a - AM[0]; return pj0(ph, x, YA + (y - YA)*np.cos(t) + z*np.sin(t), AM[0] + z*np.cos(t) - (y - YA)*np.sin(t))
AM = [0.0]; J.pj = pjt
NOMS = J.NOMS + ["tau"]
def res(q, pin, g0, pt=(1.5, .5), rien=False):
    AM[0] = q[0]; TAU[0] = q[-1]; d = dict(zip(J.NOMS, q[:-1])); L = J.lignes(d); L["dP2"] = L["dP2"]
    r = np.concatenate([L[k]/.7 for k in L] + [(q[:-1] - J.X0)/SIG, [(q[-1]-pt[0])/pt[1], (J.pin_dist(d) - pin)/.02], np.minimum(K.jeux(d) - g0, 0)/.03])
    # nez poli deplie : bouts avant (1712; 1418.0) et arriere (1742; 1419.2) -> pente ; barreau du bas : pente
    Rd, od = J.cadre(d, True); b = Rd @ np.array([-.3, -10.4]) + od; p1, p2 = pjt("n960dh", *b, q[0]+1.7), pjt("n960dh", *b, q[0]-2.2); r = np.r_[r, ((p2[1]-p1[1]) - 1.2)/.4, ((p1[1]+p2[1])/2 - 1418.3)/.7]
    Rs, os_ = J.cadre(d, False); b = Rs @ np.array([-.3, -10.4]) + os_; p = pjt("fhahf651", *b, q[0]); return np.r_[r, (p[1]-1262.3)/.7]
SIG = J.SIG.copy(); SIG[J.NOMS.index("E2")] = .12; SIG[J.NOMS.index("ld")] = 6; SIG[J.NOMS.index("ls")] = 8
if __name__ == "__main__":
    for pt in ((1.5, .5), (0., .02), (1.5, 5.)):
        q0 = np.r_[np.load("joint2_0.1_0.1.npy"), pt[0]]; r = least_squares(res, q0, args=(.10, .08, pt), loss="soft_l1", max_nfev=500); d = dict(zip(NOMS, r.x)); print("== a priori tau", pt, "cout %.1f" % r.cost); print("  ".join("%s=%.3f" % kv for kv in d.items())); print("  jeu mini %.2f" % K.jeux(d).min())
        AM[0], TAU[0] = r.x[0], r.x[-1]
        for k, v in J.lignes(d).items(): print("   %-9s" % k, np.round(v, 1))
        Rs, os_ = J.cadre(d, False); Rd, od = J.cadre(d, True); M = Rd @ Rs.T; A = np.linalg.solve(np.eye(2) - M, od - M @ os_); print("  axe A", np.round(A, 3), "course %.2f" % (np.degrees(np.arctan2(M[1,0], M[0,0])) % 360 - 360), "dans RM", np.round(Rs.T @ (A - os_), 3))
        np.save("joint3_%g_%g.npy" % pt, r.x)
