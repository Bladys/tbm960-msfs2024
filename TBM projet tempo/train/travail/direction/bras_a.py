"""Bras exterieur du levier en V : hauteurs du dessus et des rebords, contour en plan, tires des quatre aretes et des deux bandes de flanc visibles."""
from sup import *
for nom in ("leviers_bas5", "leviers_bas6"):
    v = np.load(D + nom + ".npz")["v"]; Q = [(Ro.from_rotvec(v[i:i + 3]).as_matrix(), v[i + 3:i + 6]) for i in (0, 6, 12, 18)]; H, rb, rr, t, c, cA, lA, aA, w, s_ = v[24:]; an = np.radians(90 + aA); d = np.array([np.cos(an), np.sin(an)]); n = np.array([-d[1], d[0]])         # n : cote arriere (+) ou avant (-) du bras
    if n[1] > 0: n = -n
    def pj(P, k): C = np.asarray(P, float) @ Q[k][0].T + Q[k][1]; return np.stack([CX + F * C[..., 0] / C[..., 2], CY + F * C[..., 1] / C[..., 2]], -1)
    # aretes : (vue, bord, face, deux points px)
    def L(a, b, q0, q1): a, b = np.array(a, float), np.array(b, float); e = (b - a) / np.linalg.norm(b - a); m = np.array([-e[1], e[0]]); return a + q0 * m, b + q1 * m
    E = [(3, 1, "h", *L((390, 243), (218, 393), 0, 0)), (3, -1, "h", *L((487, 338), (308, 495), 2.3, .2)), (3, -1, "b", *L((487, 338), (308, 495), -5, -6.4)), (2, 1, "b", *L((545, 226), (757, 393), -2.3, -1.)), (2, 1, "h", *L((545, 226), (722, 365), -10.4, -7.3)), (2, -1, "b", *L((470, 331), (688, 496), 1, 1))]
    S = np.linspace(.9, 3.5, 14)
    def res(p):
        a1, b1, a0, b0, h0, h1, r0, r1 = p; o = []
        for k, c_, f, A_, B_ in E:
            y = (h0 + (h1 - h0) * (S - .9) / 2.6) if f == "h" else (r0 + (r1 - r0) * (S - .9) / 2.6); l = a1 + b1 * (S - 2.2) if c_ > 0 else a0 + b0 * (S - 2.2); xz = S[:, None] * d + l[:, None] * n; P = pj(np.stack([xz[:, 0], y, xz[:, 1]], 1), k); e = (B_ - A_) / np.linalg.norm(B_ - A_); m = np.array([-e[1], e[0]]); o.append(((P - A_) @ m)[[0, 6, 13]])
        return np.concatenate(o)
    s = least_squares(lambda p: np.r_[res(p), (p[4] - H) / .5, p[6] / .5], [.73, 0, -.73, 0, H, H + .8, 0, .8]); C = np.sqrt(np.diag(np.linalg.pinv(s.jac.T @ s.jac)))
    print(nom, "H %.2f cA %.2f" % (H, cA)); print("  bord arriere q = %.3f %+.3f (s - 2,2) ; bord avant q = %.3f %+.3f (s - 2,2)" % tuple(s.x[:4])); print("  dessus : %.2f en s 0,9 -> %.2f en s 3,5 ; rebords : %.2f -> %.2f" % tuple(s.x[4:])); print("  ecarts types", C.round(2)); print("  residus px", res(s.x).round(1).tolist())
    # profil du dessus le long de l'arete avant (vue 3) : hauteur telle que l'arete en plan tombe sur les points releves
    a1, b1, a0, b0 = s.x[:4]
    def haut(k, bord, px):
        def f(z): S_, y = z; l = (a1 + b1 * (S_ - 2.2)) if bord > 0 else (a0 + b0 * (S_ - 2.2)); xz = S_ * d + l * n; return pj([xz[0], y, xz[1]], k) - px
        r = least_squares(f, [2.5, 1.5]); return r.x.round(2)
    print("  arete avant du dessus (s, y) :", [haut(3, -1, np.array(q)).tolist() for q in ((487, 338), (427, 390), (368, 443), (330, 476.5), (300, 499.8), (283, 516), (264, 535), (246, 552.5))])
    print("  arete avant du dessous vue du dessus (s, y) :", [haut(3, -1, np.array(q)).tolist() for q in ((495, 340), (430, 395), (372, 448), (312, 499.5), (290, 517), (262, 542))])
    print("  arete arriere du dessus vue du dessous (s, y) :", [haut(2, 1, np.array(q)).tolist() for q in ((551, 218), (591, 246), (628, 276), (662, 303), (698, 332), (727, 356), (745, 372))])
    print("  arete arriere du dessous (s, y) :", [haut(2, 1, np.array(q)).tolist() for q in ((543, 224), (587, 257), (650, 307), (700, 347), (757, 393))])
    print("  coins du bout : dessus", [(np.array([np.dot(q, d), np.dot(q, n)]).round(3).tolist()) for q in [np.array(z) for z in ((-4.18, -.455), (-4.73, -1.652))]])
