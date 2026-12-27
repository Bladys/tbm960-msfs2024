"""points de l'encadrement interieur de la glace (vitrage) visibles devant ma paroi : (s_v, w, d, q) la ou il depasse ou affleure"""
from pts25 import *
z = np.load("vitre.npz"); V, T_ = z["VITRE_PILOTE_CADRE_INT:v"], z["VITRE_PILOTE_CADRE_INT:t"]; rng = np.random.default_rng(2); A = V[T_]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; N = 300000; k = rng.choice(len(T_), N, p=ar / ar.sum()); u = rng.random((N, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = A[k, 0] + u[:, :1] * (A[k, 1] - A[k, 0]) + u[:, 1:] * (A[k, 2] - A[k, 0])
r = REL(P); q = Q.paroi(r); s = np.concatenate([Q.LV0[((g[:, None] - Q.CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2].T, 300)])
m = (r[2] < r[12] - .01) & (r[2] > -3.2) & (q > -.03) & (r[4] < 1.3)
print("points devant ma paroi a moins de .03 pres, plus profonds que mon bord libre :", int(m.sum()))
for a in np.arange(0, 69, 1.0):
    i = np.nonzero(m & (s >= a) & (s < a + 1.0))[0]
    if len(i):
        j = i[q[i].argsort()[::-1][:1]]; g = i[q[i] > 0]
        print("s_v %5.1f  n %4d  q max %+.3f en w %.2f d %.2f (dl %.2f)" % (a, len(i), q[j][0], r[4, j][0], r[2, j][0], r[12, j][0]), " q>0 : n %d d %.2f..%.2f w %.2f..%.2f" % (len(g), r[2, g].min(), r[2, g].max(), r[4, g].min(), r[4, g].max()) if len(g) else "")
