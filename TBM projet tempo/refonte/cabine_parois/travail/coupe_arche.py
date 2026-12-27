import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/cabine_parois/outils"); import sans_blender
import pieces_fus_cabine_parois as M; S, CA = M.S, M.CA
un = lambda q: np.asarray(q, float).reshape(-1)
for a in (-239.75, -240.35, -240.85, -241.3):
    for d in (-3.33, -3.44):
        x = np.linspace(12.0, 17.0, 26); th = np.array([un(S.theta_x(np.array([v]), np.array([a])))[0] for v in x]); P = np.asarray(S.point(th, np.full(len(x), a), d)).reshape(-1, 3); i = np.argmin(np.abs(P[:, 1] - 26.5))
        y = 26.5; o = np.argsort(P[:, 1]); xp = np.interp(y, P[o, 1], P[o, 0]); xs = np.interp(y, P[o, 1], x[o]); print("a %.2f d %.2f : a y 26,5 la surface est a x %.3f (peau x %.2f)" % (a, d, xp, xs))
for a in (-243.2, -245.8):
    d = float(CA.d_soute(25.45, a)); x = np.linspace(12.0, 18.0, 31); th = np.array([un(S.theta_x(np.array([v]), np.array([a])))[0] for v in x]); P = np.asarray(S.point(th, np.full(len(x), a), d)).reshape(-1, 3); o = np.argsort(P[:, 1]); print("soute a", a, "d %.2f" % d, "x a y 25,45 : %.3f" % np.interp(25.45, P[o, 1], P[o, 0]))
