"""la moulure du bord contre la paroi : ecart de ses points et du milieu de ses faces, dans chaque coin"""
from pts25 import *
z = np.load("vitre.npz"); V, T_ = z["PP_BORDS_EMBRASURE:v"], z["PP_BORDS_EMBRASURE:t"]; A = V[T_]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); rng = np.random.default_rng(1); k = rng.choice(len(T_), 200000, p=ar / ar.sum()); u = rng.random((len(k), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = A[k, 0] + u[:, :1] * (A[k, 1] - A[k, 0]) + u[:, 1:] * (A[k, 2] - A[k, 0])
r = REL(P); p = Q.paroi(r); m = (r[2] < r[12] + .02) & (r[2] > r[12] - .6) & (p > -.09); P, r, p = P[m], r[:, m], p[m]; s = np.concatenate([Q.LV0[((g[:, None] - Q.CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2].T, 300)]); u = r[2] - r[12]
D_ = np.arange(0, -.6, -.05); print("s_v\\u ", " ".join("%6.2f" % d for d in D_))
for a in np.r_[np.arange(20, 30, .5), np.arange(32, 41, 1), np.arange(60, 68.5, .5), np.arange(0, 6, .5)]:
    L = []
    for d in D_: i = (np.abs(s - a) < .25) & (np.abs(u - d) < .025); L.append("%6.3f" % p[i].max() if i.sum() > 2 else "   -  ")
    print("%5.1f " % a, " ".join(L))
