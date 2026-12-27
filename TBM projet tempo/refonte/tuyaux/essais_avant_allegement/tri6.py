from tri5 import *
P6 = dict(P5)
P6["874"] = dict(A=(310, 387.1), B=(238.3, 507.9), E=(485, 590), anneau=(344, 492.1), v1=(289.2, 460.8), v2=(342.5, 556.7), v3=(399.6, 461.7), cap=(339.2, 500.4), conn=(439.6, 551.3))
P6["876"] = dict(A=(291.7, 524.6), B=(219.2, 637.1), C=(420.8, 773.3), E=(455.4, 718.3), anneau=(320.2, 627.1), v1=(265.8, 594.6), v2=(317.9, 687.1), v3=(374.2, 596.7), cap=(313.8, 628.8), conn=(419, 687.5))
P6["846"] = dict(B=(454.2, 966.3), C=(612.5, 1049.6), E=(639.6, 1009.2), anneau=(529.4, 951.3), v3=(568.8, 928.8), v2=(530.4, 993.3), conn=(602, 989.2), cap=(531.7, 951.7))
P6["865g"] = dict(A=(144.2, 357.5), B=(12.9, 520), anneau=(174.6, 500), v1=(94.2, 455.4), v3=(262.9, 465.8), cap=(140, 549.2))
if __name__ == "__main__":
    R_ = {}
    for n in ("A", "B", "C", "E", "anneau", "cap", "v1", "v2", "v3", "conn"): p = tri_(n, P6, True, PA.C1); R_[n] = p; print("        repere vanne carree : %.2f %.2f %.2f" % tuple((M1 @ [*p, 1])[:3]))
    # transformation rigide du repere de la vanne qui porte le modele (plan de face z = 1,67) sur les points mesures, par reprojection directe
    ref = {"A": (-2.265, -1.39, 1.67), "B": (.895, -1.39, 1.67), "C": (.895, 3.77, 1.67), "E": (-2.265, 3.77, 1.67), "anneau": (-.61, .25, 1.67)}
    from scipy.spatial.transform import Rotation as Ro
    def f(x, det=False):
        M = PA._q1().copy(); D = np.eye(4); D[:3, :3] = Ro.from_rotvec(x[3:6]).as_matrix(); D[:3, 3] = x[:3]; M = M @ D; r = []
        c = {"A": (x[6], x[8], 1.67), "B": (x[7], x[8], 1.67), "C": (x[7], x[9], 1.67), "anneau": (x[10], x[11], 1.67)}
        for v, d in P6.items():
            for n, q in d.items():
                if n in c: r.append((pix(v, H2S(PA._l(M, *c[n])[None]))[0][0] - q) / 65)
        r = np.concatenate(r); return (r, M) if det else np.r_[r, .02 * x[:3], .05 * x[3:6], .02 * (x[6:] - np.array((-2.265, .895, -1.39, 3.77, -.61, .25)))]
    s = least_squares(f, np.r_[np.zeros(6), -2.265, .895, -1.39, 3.77, -.61, .25], loss="soft_l1", f_scale=.05); r, M = f(s.x, True); print("rigide : translation", np.round(s.x[:3], 2), "rotation deg", np.round(np.degrees(s.x[3:6]), 1), "plaque", np.round(s.x[6:], 2), "restes moyen %.3f max %.3f" % (np.abs(r).mean(), np.abs(r).max()))
    print("C1", np.round(H2S(M[:3, 3][None])[0], 2), "x", np.round(M[:3, 0], 3), "y", np.round(M[:3, 1], 3), "z", np.round(M[:3, 2], 3))
