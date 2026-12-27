"""levre de l'encadrement interieur de la glace (module vitrage) : (w, d) de sa pointe et de son entonnoir, par abscisse de la glace"""
from pts25 import *
z = np.load("vitre.npz"); V, T_ = z["VITRE_PILOTE_CADRE_INT:v"], z["VITRE_PILOTE_CADRE_INT:t"]; rng = np.random.default_rng(1); A = V[T_]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); k = rng.choice(len(T_), 200000, p=ar / ar.sum()); u = rng.random((len(k), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); P = np.r_[V, A[k, 0] + u[:, :1] * (A[k, 1] - A[k, 0]) + u[:, 1:] * (A[k, 2] - A[k, 0])]
r = REL(P); s = np.concatenate([Q.LV0[((g[:, None] - Q.CV0) ** 2).sum(2).argmin(1)] for g in np.array_split(r[:2].T, 200)]); wi, pv, pw = Q.paroi_v(np.arange(0, Q.TV0, 1.0))
print("s_v | pointe (w, d) | entonnoir w a d -.8 -1.0 -1.2 -1.38 -1.7 -2.0 -2.3 -2.6 | ma paroi a -1.38, -2.0, -2.6")
for i, a in enumerate(np.arange(0, Q.TV0, 1.0)):
    m = (np.abs(s - a) < .3) & (r[2] < -.36) & (r[2] > -3); w, d = r[4][m], r[2][m]
    if not m.any(): continue
    j = w.argmin(); L = []
    for dd in (-.8, -1.0, -1.2, -1.38, -1.7, -2.0, -2.3, -2.6): q = np.abs(d - dd) < .06; L.append("%5.2f" % w[q].min() if q.any() else "  -  ")
    print("%5.1f | %5.2f %5.2f | %s | %5.2f %5.2f %5.2f" % (a, w[j], d[j], " ".join(L), wi[i] - 1.22 * pv[i], wi[i] - .6 * pv[i], wi[i]))
