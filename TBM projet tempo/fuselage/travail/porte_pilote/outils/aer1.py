from pts25 import *
z = np.load("vitre.npz")
def ech(n, N=60000):
    V, T_ = z[n + ":v"], z[n + ":t"]; rng = np.random.default_rng(1); A = V[T_]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); k = rng.choice(len(T_), N, p=ar / ar.sum()); u = rng.random((N, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); return np.r_[V, A[k, 0] + u[:, :1] * (A[k, 1] - A[k, 0]) + u[:, 1:] * (A[k, 2] - A[k, 0])]
V5 = Q.K.flanc(np.array(F._PAN["vitre_pilote"][2], float)); print("sommets (u, a) de la glace brute", V5.round(3).tolist(), F._PAN["vitre_pilote"][3:]); 
for n in ("VITRE_PILOTE_AERATEUR", "VITRE_PILOTE_JOINT", "VITRE_PILOTE"):
    P = ech(n); r = REL(P); s = np.concatenate([Q.LV0[((g[:, None] - Q.CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2].T, 60)]); print(n, "u %.2f..%.2f a %.2f..%.2f d %.2f..%.2f" % (r[0].min(), r[0].max(), r[1].min(), r[1].max(), r[2].min(), r[2].max()))
    if n.endswith("TEUR"):
        for a in np.r_[np.arange(60, 68.3, 1), np.arange(0, 5, 1)]:
            m = np.abs(s - a) < .4
            if m.any(): print("  s %4.1f w %.2f..%.2f  d %.2f..%.2f ; w min pour d<-1: %s" % (a, r[4][m].min(), r[4][m].max(), r[2][m].min(), r[2][m].max(), r[4][m & (r[2] < -1)].min().round(2) if (m & (r[2] < -1)).any() else "-"))
        print("  u,a a d<-1.1 :", r[:2, r[2] < -1.1].min(1).round(2), r[:2, r[2] < -1.1].max(1).round(2))
