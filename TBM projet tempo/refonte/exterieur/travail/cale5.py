from cam import *
from scipy.optimize import least_squares
def pts(m, motif="", temps=None, mat=None): return np.concatenate([X for n, k, ma, X, I in Modele(PROJET + "model/TBM960_%s_LOD0.gltf" % m).morceaux(temps) if motif in n and "COL" not in n and (mat is None or mat in ma.get("name", ""))])
c = lambda n: (lambda X: (X.min(0) + X.max(0)) / 2)(pts("FUSELAGE", n))
C = [((0, 0, .574), (88, 463), 1), (c("VITRE_HUBLOT_F1"), (780, 409), 1), ((0, 2.633, -10.165), (1617, 165), 1), ((.206, -.558, -7.067), (1203, 581), 1), ((1.633, 1.57, -5.156), (963, 246), .7), ((1.119, -.923, -5.511), (996, 643), .7), ((1.143, -.954, -5.183), (943, 647), .7), ((2.429, .797, -10.054), (1757, 402), .7),
     ((6.399, .595, -4.473), (859, 364), 1), ((6.403, .583, -4.695), (922, 367), 1), ((5.913, .068, -3.383), (533, 492), .7), ((4.521, -.097, -2.877), (469, 527), .7)]
X = np.array([a[0] for a in C], float); U = np.array([a[1] for a in C], float); w = np.array([a[2] for a in C], float)
m = None
for x0 in (9, 12, 16, 24):
    for f0 in (1200, 2000, 3500):
        s = least_squares(lambda p: ((proj(p, X) - U) * w[:, None]).ravel(), [x0, .8, -5, -np.pi / 2, -.03, 0, f0, 1000, 440], x_scale=[1, 1, 1, .1, .1, .1, 200, 100, 100], loss="soft_l1", f_scale=4, max_nfev=600)
        if m is None or s.cost < m.cost: m = s
p = m.x; print("cout", round(m.cost, 1), "place", p[:3].round(3), "cap tangage roulis", np.degrees(p[3:6]).round(2), "focale", p[6].round(1), "centre", p[7:].round(1))
for a, e in zip(C, proj(p, X) - U): print(np.round(a[0], 2), a[1], "ecart", e.round(1))
np.save(W + "cam1b.npy", p)
