# -*- coding: utf-8 -*-
"""ajustement commun releve/deplie du marchepied, avec la peau (jeu >= .08 sous les montants deplies) et la barre polie du haut."""
import sys, numpy as np, joint as J
from scipy.optimize import least_squares
z = np.load("flanc_mp.npz"); Y_, A_, X_ = z["Y"], z["A"], z["X"]
def flanc(y, a):
    u = np.clip((np.asarray(y, float) - Y_[0])/.5, 0, len(Y_)-1.001); v = np.clip((np.asarray(a, float) - A_[0])/.5, 0, len(A_)-1.001); i, j = u.astype(int), v.astype(int); s, t = u-i, v-j
    return (1-s)*(1-t)*X_[i,j] + s*(1-t)*X_[i+1,j] + (1-s)*t*X_[i,j+1] + s*t*X_[i+1,j+1]
def jeux(d, r1=.46):
    R, o = J.cadre(d, True); P = [(d["xo"], y) for y in np.arange(-9.7, -2.5, .45)] + [(d["p"] + r1*np.cos(t), d["q"] + r1*np.sin(t)) for t in np.radians(np.arange(-60, 61, 15))]; H = np.array([R @ np.array(q) + o for q in P])
    return np.min([H[:,0] - flanc(H[:,1], d["aM"] + s) for s in (-2.34, -1.78, 1.78, 2.34)], 0)
def res(q, pin, g0):
    r = J.res(q, pin); d = dict(zip(J.NOMS, q)); g = jeux(d); return np.r_[r, np.minimum(g - g0, 0)/.03]
if __name__ == "__main__":
    for pin, g0 in ((.10, .10), (.05, .10), (.10, .05)):
        r = least_squares(res, np.load("joint_0.1.npy"), args=(pin, g0), loss="soft_l1", max_nfev=400); d = dict(zip(J.NOMS, r.x)); print("== axe", pin, "jeu", g0, "cout %.1f" % r.cost); print("  ".join("%s=%.3f" % kv for kv in d.items())); print("  jeux", np.round(jeux(d), 2))
        for k, v in J.lignes(d).items(): print("   %-9s" % k, np.round(v, 1))
        Rs, os_ = J.cadre(d, False); Rd, od = J.cadre(d, True); M = Rd @ Rs.T; A = np.linalg.solve(np.eye(2) - M, od - M @ os_); print("  axe A", np.round(A, 3), "course %.2f" % (np.degrees(np.arctan2(M[1,0], M[0,0])) % 360 - 360), "dans RM", np.round(Rs.T @ (A - os_), 3))
        # barre polie : milieu en RM
        def f(b): u = J.pj("fhahf651", *(Rs @ b + os_), d["aM"]); v = J.pj("n960dh", *(Rd @ b + od), d["aM"]); return np.array([(u[1]-1263)/1, (v[1]-1418.2)/1, (v[0]-1727)/3, (u[0]-1550.5)/3])
        b = least_squares(f, [.1, -10.1]); print("  barre polie RM", np.round(b.x, 3), "restes px", np.round(f(b.x)*[1,1,3,3], 1), "releve", np.round(Rs @ b.x + os_, 2), "deplie", np.round(Rd @ b.x + od, 2))
        np.save("joint2_%g_%g.npy" % (pin, g0), r.x)
