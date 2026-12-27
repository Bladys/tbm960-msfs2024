from camp1 import *
def homog(idx):
    A = []
    for i in idx:
        a, y = X[i][2], X[i][1]; u, v = U[i]; a0, y0 = a + 125, y - 7; A += [[a0, y0, 1, 0, 0, 0, -u * a0 / 500, -u * y0 / 500, -u / 500], [0, 0, 0, a0, y0, 1, -v * a0 / 500, -v * y0 / 500, -v / 500]]
    _, s, Vt = np.linalg.svd(np.array(A)); h = Vt[-1].reshape(3, 3); h[2] /= 500; return h
def app(h, a, y): q = h @ [a + 125, y - 7, 1]; return q[:2] / q[2]
for nom, idx in (("arcs", range(9)), ("hold", range(6)), ("hold + bout pull", range(8))):
    h = homog(list(idx)); print(nom, [(PTS[i][0], (app(h, X[i][2], X[i][1]) - U[i]).round(1).tolist()) for i in range(9)])
h = homog(list(range(6)))
# camera depuis l'homographie : essai de plusieurs focales
best = None
for f in range(500, 4001, 100):
    K_ = np.array([[f, 0, 360], [0, f, 540], [0, 0, 1.0]]); B = np.linalg.inv(K_) @ h; l = (np.linalg.norm(B[:, 0]) + np.linalg.norm(B[:, 1])) / 2; B = B / l; B = B if B[2, 2] > 0 else -B; ra, ry, t = B[:, 0], B[:, 1], B[:, 2]; o = ra @ ry; dn = np.linalg.norm(ra) - np.linalg.norm(ry); rx = np.cross(ry, ra); R = np.stack([rx, ry, ra], 1); u, _, vt = np.linalg.svd(R); R = u @ vt; C = np.array([XF, 7, -125]) - R.T @ t; c = abs(o) + abs(dn)
    if best is None or c < best[0]: best = (c, f, R, C)
    if f % 500 == 0: print("f", f, "ortho %.3f norme %.3f" % (o, dn), "det %.2f" % np.linalg.det(R), "C", C.round(1))
c, f, R, C = best; print("depart", f, C.round(2), c)
for w, nom in ((np.array([1.0] * 12 + [0, 0]), "sans"), (np.array([1.0] * 6 + [1, 1, 0, 1, 1, 1, 0, 0]), "sanspointe")):
    v0 = np.r_[C, Ro.from_matrix(R).as_rotvec(), f]; o = least_squares(lambda v: np.r_[((proj(v, X) - U) / S[:, None] * w[:, None]).ravel()], v0, loss="soft_l1", x_scale=[1, 1, 1, .05, .05, .05, 100], max_nfev=1000); v = o.x; print(nom, "cout %.2f" % o.cost, "pos", v[:3].round(2), "f %.0f" % v[6]); q = proj(v, X)
    for p, a, b in zip(PTS, q, U): print("   %-14s ecart %5.1f %5.1f" % (p[0], *(a - b)))
    np.save("camp_%s.npy" % nom, v)
