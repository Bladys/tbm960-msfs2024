from pts25 import *
print("coin", Q.X_COIN.round(2), "pans", [(np.round(c[0], 2).tolist(), np.round(c[1], 3).tolist(), [round(v, 3) for v in c[2:]]) for c in Q.COIN], "t", np.round(Q.T_COIN, 3).tolist(), "angle", round(math.degrees(math.acos(Q.T_COIN[0] @ Q.T_COIN[1])), 1))
z = np.load("vitre.npz"); V, T_ = z["VITRE_PILOTE_CADRE_INT:v"], z["VITRE_PILOTE_CADRE_INT:t"]; rng = np.random.default_rng(1); A = V[T_]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; k = rng.choice(len(T_), 60000, p=ar / ar.sum()); u = rng.random((60000, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = A[k, 0] + u[:, :1] * (A[k, 1] - A[k, 0]) + u[:, 1:] * (A[k, 2] - A[k, 0])
r = REL(P); s = np.concatenate([Q.LV0[((g[:, None] - Q.CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2].T, 60)])
for R_ in (1.0, 1.4, 1.7, 2.0, 2.3, 2.6):
    Q.R_COIN = R_; q = Q.paroi(r); m = (r[2] < -1.45) & (r[2] > -3.2); print("R_COIN %.1f" % R_, " ".join("%.1f:%.3f" % (a, q[m & (s >= a) & (s < a + 1)].max()) for a in range(18, 32)))
