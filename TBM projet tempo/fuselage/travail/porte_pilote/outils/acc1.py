from pts25 import *
import sys
z = np.load("acc.npz"); V, T_ = z["PP_ACCOUDOIR:v"], z["PP_ACCOUDOIR:t"]; f3 = Q.f_acc(V, 3); g = np.interp(V[:, 2], Q._AF, Q._YB) - V[:, 1]; cl = Q._G["creux"](V[:, [2, 1]]) + .28 * np.minimum(V[:, 0] - 21.0, 1.6) - .45; f = Q.f_acc(V)
k = np.nonzero((V[:, 2] > -140.9) & (V[:, 2] < -136.0) & (np.abs(g) < .15) & (np.abs(f3) < .15))[0]; k = k[np.argsort(V[k, 2])]
for i in k: print("H %.3f %.3f %.3f  f3 %6.3f  yb-y %6.3f  clip %6.3f  f %6.3f" % (*V[i], f3[i], g[i], cl[i], f[i]))
