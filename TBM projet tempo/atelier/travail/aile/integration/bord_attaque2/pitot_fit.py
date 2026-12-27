import sys, runpy, numpy as np
U = sys.argv[1]; sys.argv = [sys.argv[0], U]; Q = runpy.run_path(U + "/pitot_cal.py"); proj, yb = Q["proj"], Q["yb"]
from scipy.optimize import least_squares
NA = np.array([.1135, -1.0, 0.0]); NA /= np.linalg.norm(NA); NV = np.array([0, -1.0, 0])
def P(x0, a0, da, d, N): F = np.array([[x0, 0, a0]]); F[0, 1] = yb(F)[0]; return F + np.array([0, 0, da]) + d * N
# (nom, da, profondeur en fonction de prof, u, v, poids u, poids v)
M = dict(
 riat_g=[("nez", 4.4575, lambda p: p, 2411.6, 2072.2, 1, 1), ("coin du coude", -.80, lambda p: p + .10, 2464.3, 2063.3, .6, .6), ("bord avant du mat", .9575, lambda p: 2.0, 2449.8, 2050.0, .8, 0), ("bord arriere", -.9575, lambda p: 2.0, 2465.2, 2050.0, .8, 0)],
 fbnv_d=[("nez", 4.4575, lambda p: p, 2135.5, 1173.5, 1, 1), ("coin du coude", -.80, lambda p: p + .10, 2091.8, 1164.5, .6, .6), ("vis avant", .693, lambda p: .74, 2108.5, 1150.8, 1, 1), ("vis arriere", -.407, lambda p: .74, 2098.5, 1149.4, 1, 1), ("mat peint avant", 1.03, lambda p: .5, 2111.2, 1150.5, .8, 0), ("mat peint arriere", -1.03, lambda p: .5, 2094.2, 1149.0, .8, 0)],
 n850=[("nez", 4.4575, lambda p: p, 1206.6, 968.2, 1, 1), ("coude", 0.0, lambda p: p, 1230.0, 978.2, .5, .5), ("bord avant", .9575, lambda p: 1.8, 1227.0, 971.0, .5, 0), ("bord arriere", -.9575, lambda p: 1.8, 1238.0, 971.0, .5, 0)])
for nm, N in (("mat perpendiculaire a l'aile", NA), ("mat vertical", NV)):
    print("==", nm)
    for n, L in M.items():
        im, f = proj(n)
        def res(q, tout=False):
            r = []
            for k, da, dp, u, v, wu, wv in L: e = f(P(q[0], q[1], da, dp(q[2]), N))[0] - [u, v]; r += [e[0] * wu, e[1] * wv] if not tout else [(k, *e.round(1))]
            return r if tout else np.array(r)
        s = least_squares(res, [149.2, -166.2, 3.4]); J = s.jac; cov = np.linalg.inv(J.T @ J) * max(1.0, 2 * s.cost / max(len([1 for l in L for w in l[5:] if w]) - 3, 1)); print("%-7s pied x %.2f a %.2f  axe du tube sous la peau %.2f in = %.0f mm  (+- %.2f %.2f %.2f)" % (n, s.x[0], s.x[1], s.x[2], s.x[2] * 25.4, *np.sqrt(np.diag(cov))), res(s.x, True))
print("== profondeur imposee (norme : 1,907 in de la fin du mat peint a l'axe) ; pied x, a ajustes")
B = dict(riat_g=(-.11, -.05), fbnv_d=(1.3, 0.0), n850=(0, 0))
for prof in (2.96, 3.1, 3.54):
    for n, L in M.items():
        im, f = proj(n)
        def res(q, tout=False):
            r = []
            for k, da, dp, u, v, wu, wv in L: e = f(P(q[0], q[1], da, dp(prof), NA))[0] - [u, v]; r += [e[0] * wu, e[1] * wv] if not tout else [(k, float(e[0].round(1)), float(e[1].round(1)))]
            return r if tout else np.array(r)
        s = least_squares(res, [149.2, -166.2]); print("prof %.2f %-7s pied x %.2f a %.2f -> biais ote x %.2f a %.2f  rms %.2f px" % (prof, n, *s.x, s.x[0] - B[n][0], s.x[1] - B[n][1], np.sqrt(np.mean(s.fun ** 2))), res(s.x, True))
