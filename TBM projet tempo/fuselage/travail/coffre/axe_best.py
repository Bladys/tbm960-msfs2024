# axe de compromis : porte ouverte de LVYd, ligne de charniere relevee, aucun passage sous la peau
from camera import *
from scipy.optimize import least_squares
cam = charge("LVYd_j"); G_ = np.array([(849, 0), (849, 20), (847.2, 60), (845, 100), (843.3, 130), (842, 160)], float); D_ = np.array([(1051, 0), (1048, 20), (1041, 55), (1034, 100), (1028, 130), (1023, 155)], float)
def jeu(V):
    F._PAN["soute"] = (1, 95, V, [2.4, 2.2, 2.7, 2.7]); F._MEMO.clear(); k, C = F.contour("soute"); C = T.serre(C, .3, .3); P = k.point(C); a0, a1 = P[:, 2].max(), P[:, 2].min()
    av = (P[:, 2] > a0 - 2.4) & (P[:, 1] > -10.5) & (P[:, 1] < 5.4); ar = (P[:, 2] < a1 + 2.6) & (P[:, 1] > -10.5) & (P[:, 1] < 5.4)
    W = T._dehors(C, True); m = W[:, 0] > .97; Q = k.point(C[m] + .205 * W[m], -.10); c = Q.mean(0); u = np.linalg.svd(Q - c)[2][0]; u = u if u[2] < 0 else -u; I = [c + u * ((a - c[2]) / u[2]) for a in (-79.0, -90.6)]
    kp, Cp = F.panneau("soute"); Cp = T.serre(Cp, .5, .5); kp, H = F.trou("soute"); X = np.concatenate([k.point(Cp[Cp[:, 0] > 2], d) for d in (0, -.05)]); return k, P, av, ar, I, X, H
def sous(k, X, H, A, B, w):
    s = 0
    for t in (.8, .9, 1.0):
        Q = F.rot(X, A, B, w * t); U = k.de_points(Q); d = ((Q - k.point(U)) * k.normale(U)).sum(1); m = (~T.dedans(U, H)) & (d < .02) & (d > -3); s = max(s, float((.02 - d[m]).max()) if m.any() else 0)
    return s
def photo(P, av, ar, A, B, w):
    r = []
    for m, L in ((av, G_), (ar, D_)): uv = cam.proj(F.rot(P[m], A, B, w)); uv = uv[np.argsort(uv[:, 1])]; r.append(np.interp(L[:, 1], uv[:, 1], uv[:, 0]) - L[:, 0])
    return np.concatenate(r)
for nom, V in (("corrige", [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)]), ("F", [(-77.09, 8.03), (-92.52, 7.76), (-91.20, -14.06), (-75.61, -13.63)])):
    k, P, av, ar, I, X, H = jeu(V); f = lambda q: (np.array([q[0], q[1], -79.0]), np.array([q[2], q[3], -90.6]), q[4])
    def res(q): A, B, w = f(q); return np.r_[photo(P, av, ar, A, B, w) / 3 * (1 if nom == "corrige" else 0), (A - I[0])[:2] / .10, (B - I[1])[:2] / .10, sous(k, X, H, A, B, w) / .02, (w + 112) / (4 if nom == "corrige" else 2)]
    s = least_squares(res, np.r_[I[0][:2], I[1][:2], -110], diff_step=1e-3); A, B, w = f(s.x); print(nom, "A", np.round(A, 3), "B", np.round(B, 3), "angle %.1f" % w, "| ecart a la ligne ideale", np.round(A - I[0], 2)[:2], np.round(B - I[1], 2)[:2], "| sous la peau %.2f" % (sous(k, X, H, A, B, w) - .02), "| photo", np.round(photo(P, av, ar, A, B, w), 1))
    for a in (-105, -108, -110, -112): print("   axe F, angle", a, "sous la peau %.2f" % (sous(k, X, H, *[np.array(v) for v in F.AXES["PORTE_SOUTE"][:2]], a) - .02), "photo", np.round(np.abs(photo(P, av, ar, *[np.array(v) for v in F.AXES["PORTE_SOUTE"][:2]], a)).max(), 1))
