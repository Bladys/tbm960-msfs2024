from camera import *
from scipy.optimize import least_squares
A9, B9 = charge("LVYd_j"), charge("LVY1_j")
def essai(V, nom):
    F._PAN["soute"] = (1, 95, V, F._PAN["soute"][3]); F._MEMO.clear(); k, C = F.contour("soute"); C = T.serre(C, .4, .4); P = k.point(C)
    def bord(y, av): m = (np.abs(P[:, 1] - y) < .35) & ((P[:, 2] > -83) if av else (P[:, 2] < -83)); return np.interp(y, *np.array(sorted(zip(P[m][:, 1], P[m][:, 2]))).T)
    # axe ideal : milieu de la bande de charniere, e = +.205, d = -.10
    W = T._dehors(C, True); m = W[:, 0] > .97; L = C[m] + .205 * W[m]; Q = k.point(L, -.10); o = np.argsort(-Q[:, 2]); Q = Q[o]; c = Q.mean(0); u = np.linalg.svd(Q - c)[2][0]; u = u if u[2] < 0 else -u; A = c + u * ((-79.0 - c[2]) / u[2]); B = c + u * ((-90.6 - c[2]) / u[2]); e = np.linalg.norm(np.cross(Q - c, u), axis=1).max()
    print(nom, "axe ideal A", np.round(A, 3), "B", np.round(B, 3), "ecart a la courbe %.3f" % e, " bords y=5.9:", np.round([bord(5.9, 1), bord(5.9, 0)], 2), " y=-4:", np.round([bord(-4, 1), bord(-4, 0)], 2), " y=-9.3:", np.round([bord(-9.3, 1), bord(-9.3, 0)], 2)); ab = bord(5.9, 1); Pc = np.array([23.55, -4.0, bord(-4, 1) - .75])
    for dehors in (3.0, 3.2):
        for Lf, Lo in ((9.06, 12.6), (9.5, 12.6), (9.3, 12.9)):
            def r(q): Pd = np.array([q[0], q[1], ab - dehors]); return [np.linalg.norm(Pd - Pc) - Lf, np.linalg.norm(F.rot(Pd, A, B, -115) - Pc) - Lo]
            s = least_squares(r, [22.8, 5.9]); Pd = np.array([*s.x, ab - dehors]); O = F.rot(Pd, A, B, -115); print("   ferme %.2f ouvert %.2f -> rotule porte %s ouverte %s  LVYd %s / bas %s  LVY1 %s / bas %s" % (Lf, Lo, np.round(Pd, 2), np.round(O, 2), np.round(A9.proj(O)[0]), np.round(A9.proj(Pc)[0]), np.round(B9.proj(O)[0]), np.round(B9.proj(Pc)[0])))
    return A, B
essai(F._PAN["soute"][2], "F actuel"); essai([(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], "corrige")
