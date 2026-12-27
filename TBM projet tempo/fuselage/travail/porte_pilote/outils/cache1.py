"""part des triangles de la garniture du haut sur ses faces cachees (dos contre le caisson, dessous de la peau d'embrasure, collerette)"""
from pts25 import *
z = np.load("vitre.npz"); V, T_ = z["PP_GARNITURE_HAUT:v"], z["PP_GARNITURE_HAUT:t"]; A = V[T_]; n = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); ar = np.linalg.norm(n, axis=1); n = n / ar[:, None]; ar = ar / 2; C_ = A.mean(1); r = REL(C_); q = Q.paroi(r); d, e, w = r[2], r[3], r[4]
dos = np.abs(d - r[11]) < .05; peau = (np.abs(q + .20) < .06) & (w < 1.3); coll = (np.abs(-r[2] - 1.44) < .04) & (w < 1.3); col2 = ((np.abs(1.22 - w) < .06) & (d > -3.0)) | (np.abs(2.39 - 4 * np.maximum(0, .35 - r[9]) - .573 * w + .819 * d) < .06) & (w < 1.6) & (w > .3)
lim = np.abs(Q.vers_clair(C_, r) - .0175) < .03
for nom, m in (("dos", dos), ("dessous peau embrasure", peau & ~dos), ("collerette", col2 & ~dos & ~peau), ("bord d -1,44", coll & ~dos & ~peau & ~col2), ("contre la partie foncee", lim & ~dos)): print("%-26s %5d triangles, aire %.0f in2" % (nom, m.sum(), ar[m].sum()))
m = dos | peau | col2 | lim; print("reste (visible) %d triangles, aire %.0f in2" % ((~m).sum(), ar[~m].sum()))
