from relief_test import *
from scipy.optimize import least_squares
np.set_printoptions(precision=2, suppress=True, linewidth=220)
MES = np.array([(48, -2.05), (52, -2.15), (54.8, -2.23), (56, -2.01), (57.4, -1.78), (59.2, -1.56), (60.3, -1.21), (61, -.69), (61.3, -.06), (61.8, .74), (62.4, 1.18), (62.8, 1.44), (64.1, 1.43), (66.1, 1.54), (68, 1.65), (69.6, 1.62), (70.9, 1.26), (71.7, .84), (73, .18), (74.9, -.13), (78, -.09), (81, -.11), (83.7, -.07), (87.5, -.29), (90.2, -.33), (93.5, -.98)])
S_ = np.arange(44, 100, .25); B = np.interp(S_, *np.array(BASE_C).T); q, w, t = au(S_, 0); P0 = K.point(q + B[:, None] * w, -1.05); R = REL(P0[:1]); RR = _REL[0] if "_REL" in globals() else None
import relief_test as RT
def balaye_(g, d1=-3.4):
    g = np.array([-1, g[0], g[1]]); P = P0.copy(); tt = np.full(len(P), 2.4)
    for _ in range(5): r = REL(P0 + tt[:, None] * g); tt += (r[2] - d1)
    P = P0 + tt[:, None] * g; r = REL(P); return abscisse(P), r[3]
def res(g):
    s, e = balaye_(g); o = np.argsort(s); return np.interp(MES[:, 0], s[o], e[o]) - MES[:, 1]
b = None
for g0 in ((0, .3), (0, 0), (.1, .3), (-.1, .3)):
    r = least_squares(res, g0, loss="soft_l1", f_scale=.2); print(g0, r.x, "cout", r.cost, "rms", np.sqrt((res(r.x) ** 2).mean())); b = r if b is None or r.cost < b.cost else b
print(np.c_[MES, res(b.x)])
