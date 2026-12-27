import sys, numpy as np
sys.path.insert(0, sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv[-1])
import pieces_fus_porte_cabine as P
np.set_printoptions(precision=3, suppress=True, linewidth=200)
q = lambda y, a: (float(P._bil(np.array([y]), np.array([a]), P._ET)[0]), float(P._bil(np.array([y]), np.array([a]), P._ST)[0]))
print("bout de bande : a, x, y, pied y a, d, e, s, D_MUR, E_MUR")
for a in (-238.1, -237.5, -237, -236.5, -236, -235, -234, -233, -232):
    x, y = P.le_bas(a, [(2.95, 0)])[0][:2] if hasattr(P.le_bas(a, [(2.95, 0)])[0], "__len__") else (0, 0)
    yf, af, d = P._pied(np.array([x]), np.array([y]), np.array([a])); e, s = q(yf[0], af[0]); print(a, round(x, 3), round(y, 3), yf.round(3), af.round(3), d.round(3), round(e, 3), round(s, 2), round(float(P._sur(P.D_MUR, s)), 3), round(float(P._sur(P.E_MUR, s)), 3), round(float(P._sur(P.E_DOS, s)), 3))
print("flanc : y, a_ar, a_bord, a_mur(E_DOS), d mur, x face, d face au bout")
for y in (-16.5, -16, -15.5, -15, -14.4, -14, -13, -12, -10, -8, -6, -4, -2, 0, 2, 4, 6, 8, 8.6):
    aa = float(P._a_ar(max(y, -13.5))); yy = max(y, -14.4); xf = float(P.x_bosse(yy, aa)) - .26 * (yy - y); px, py, bx = float(P._JX(aa)), float(np.interp(aa, P._b0a, P._JYP)), float(P._JB(aa)); tx, ty = bx - px, P.Y_BAS - py; xj = px + (y - py) * tx / ty
    s = P.lieu(y, "ar"); ab = P.pts(s, 0, 0)[0, 2]; am = P.pts(s, float(P._sur(P.E_DOS, s)), 0)[0, 2]; k = float(P.n_x(y, aa)); xs = float(P.x_peau(y, aa)); print(y, round(aa, 3), round(ab, 3), round(am, 3), round(float(P._sur(P.D_MUR, s)), 3), round(xf, 3), round(xj, 3), "d", round((max(xf, xj) - xs) * k, 3), "xs", round(xs, 2))
print("Y_BAS", P.Y_BAS, "Y_PLI", P.Y_PLI, "RECUL", P.RECUL(np.array([-14., -6, 0, 6])))
