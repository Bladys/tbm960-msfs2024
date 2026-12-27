"""crete chant/face ajustee a la fois sur t980, ho et dh : e(s), d(s) aux noeuds, distance signee aux courbes relevees"""
from croise3 import *
from scipy.optimize import least_squares
L9 = np.array([(187,158),(191,140),(195,122),(200,105),(205,94),(212,80),(220,68),(228,60),(239,52.4),(250,47)] + T_C, float)
LH = np.array(H_R + H_C[3:], float); LD = np.array([(288,314)] + D_R[::-1][1:] + D_C[1:], float)
S0_ = np.r_[np.arange(58, 60, 1.0), np.arange(60, 66, .5), np.arange(66, 100, 1.0)]; q, w, _ = Q.au(S0_)
def dist(P, L):
    a, b = L[:-1], L[1:]; D = b - a; u = ((P[:, None] - a) * D).sum(2) / (D ** 2).sum(1); uc = np.clip(u, 0, 1); v = P[:, None] - (a + uc[..., None] * D); n = np.linalg.norm(v, axis=2); i = n.argmin(1); k = np.arange(len(P)); hors = ((i == 0) & (u[k, 0] < 0)) | ((i == len(D) - 1) & (u[k, -1] > 1)); return np.where(hors, 0.0, n[k, i]), hors
def pts(p): e, d = p[:len(S0_)], p[len(S0_):]; return K.point(q + e[:, None] * w, d)
def res(p, W_=(1 / 6., 1 / 5., 1 / 5.), reg=6.0):
    P = pts(p); r = [dist(pcam(c, P), L)[0] * k for c, L, k in zip(("980", "ho", "dh"), (L9, LH, LD), W_)]; e, d = p[:len(S0_)], p[len(S0_):]; h = np.diff(S0_); f = lambda v: np.diff(np.diff(v) / h) * reg / 6; return np.concatenate(r + [f(e), f(d)])
fs = np.array(sorted(Q.FACE_S)); p0 = np.r_[np.interp(S0_, fs[:, 0], fs[:, 1]), np.interp(S0_, fs[:, 0], fs[:, 2]) + .3]
if __name__ == "__main__":
    s = least_squares(res, p0, loss="soft_l1"); e, d = s.x[:len(S0_)], s.x[len(S0_):]; P = pts(s.x); R = [dist(pcam(c, P), L) for c, L in zip(("980", "ho", "dh"), (L9, LH, LD))]; P1 = pts(np.r_[np.interp(S0_, fs[:, 0], fs[:, 1]), np.interp(S0_, fs[:, 0], fs[:, 2])]); R1 = [dist(pcam(c, P1), L) for c, L in zip(("980", "ho", "dh"), (L9, LH, LD))]
    for i, a in enumerate(S0_): print("s %5.1f  e %5.2f d %5.2f | ecarts px %s | actuelle e %5.2f d %5.2f ecarts %s" % (a, e[i], d[i], " ".join("%5.1f%s" % (r[0][i], "h" if r[1][i] else " ") for r in R), np.interp(a, fs[:, 0], fs[:, 1]), np.interp(a, fs[:, 0], fs[:, 2]), " ".join("%5.1f%s" % (r[0][i], "h" if r[1][i] else " ") for r in R1)))
