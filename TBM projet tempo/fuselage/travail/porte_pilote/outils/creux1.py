"""ecart du maillage de la garniture a la paroi voulue, dans une zone : grille (s_v, d) -> ecart median et min"""
from pts25 import *
z = np.load("vitre.npz"); V, T_ = z["PP_GARNITURE_HAUT:v"], z["PP_GARNITURE_HAUT:t"]; A = V[T_]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); rng = np.random.default_rng(1); k = rng.choice(len(T_), 400000, p=ar / ar.sum()); u = rng.random((len(k), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = A[k, 0] + u[:, :1] * (A[k, 1] - A[k, 0]) + u[:, 1:] * (A[k, 2] - A[k, 0])
r = REL(P); p = Q.paroi(r); m = np.abs(p) < .14; P, r, p, k = P[m], r[:, m], p[m], k[m]; s = np.concatenate([Q.LV0[((g[:, None] - Q.CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2].T, 300)])
D_ = np.arange(-.8, -3.0, -.2); print("s_v\\d ", " ".join("%6.1f" % d for d in D_))
for a in np.r_[np.arange(20, 30, .5), np.arange(0, 4, .5), np.arange(62, 68.5, .5), np.arange(33, 41, 1)]:
    L = []
    for d in D_: i = (np.abs(s - a) < .25) & (np.abs(r[2] - d) < .1) & (r[2] < r[12] + .01); L.append("%6.3f" % p[i].min() if i.sum() > 3 else "   -  ")
    print("%5.1f " % a, " ".join(L))
