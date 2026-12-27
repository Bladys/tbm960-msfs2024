"""l'encadrement interieur de la glace (module vitrage) perce-t-il ma garniture ? : points de ses faces du cote visible de ma paroi, par abscisse sur le contour de la glace"""
from pts25 import *
z = np.load("vitre.npz"); V, T_ = z["VITRE_PILOTE_CADRE_INT:v"], z["VITRE_PILOTE_CADRE_INT:t"]; rng = np.random.default_rng(1); A = V[T_]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); ar = np.linalg.norm(n, axis=1) / 2; k = rng.choice(len(T_), 60000, p=ar / ar.sum()); u = rng.random((60000, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = A[k, 0] + u[:, :1] * (A[k, 1] - A[k, 0]) + u[:, 1:] * (A[k, 2] - A[k, 0])
r = REL(P); q = Q.paroi(r); f = Q.f_haut(P); s = Q.LV0[((r[:2].T[:, None] - Q.CV0) ** 2).sum(2).argmin(1)] if False else np.concatenate([Q.LV0[((g[:, None] - Q.CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2].T, 60)])
m = (r[2] < -1.45) & (r[2] > -3.2) & (f > -.02)
print("points a moins de .02 de l'exterieur de ma garniture, d < -1,45 :", int(m.sum()))
for a in np.arange(0, 69, 1.5):
    i = m & (s >= a) & (s < a + 1.5)
    if i.any(): print("s_v %5.1f  n %4d  f max %.3f  q max %.3f  d %.2f..%.2f w %.2f..%.2f" % (a, i.sum(), f[i].max(), q[i].max(), r[2, i].min(), r[2, i].max(), r[4, i].min(), r[4, i].max()))
