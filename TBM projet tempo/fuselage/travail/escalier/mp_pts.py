# -*- coding: utf-8 -*-
"""points du marchepied : place choisie, projections, sensibilites."""
import numpy as np, joint as J, joint2 as K
from scipy.optimize import least_squares, minimize
aM = -121.25; E1, E2 = 4.12, 5.27; P2s, ls = np.array([22.45, .02]), -11.5; P2d, ld = np.array([23.71, -20.97]), 13.9; P1 = np.array([.60, -1.517]); R_ = 44.7
Rs, Rd = J.rot(np.radians(ls)), J.rot(np.radians(180 - ld)); Rb = J.rot(np.radians(R_))
M = Rd @ Rs.T; A = np.linalg.solve(np.eye(2) - M, P2d - M @ P2s)
s = lambda X, Y: Rs @ np.array([X, Y]) + P2s
d = lambda X, Y: Rd @ np.array([X, Y]) + P2d
ps = lambda X, Y, a=0.: J.pj("fhahf651", *s(X, Y), aM + a)
pd = lambda X, Y, a=0.: J.pj("n960dh", *d(X, Y), aM + a)
if __name__ == "__main__":
    print("pivot", np.round(A, 3), "en RM", np.round(Rs.T @ (A - P2s), 3))
    for nom, ys, yd in (("barreau noir haut (milieu)", 1195.4, 1485.2), ("nez poli (milieu)", 1262.3, 1418.2)):
        f = lambda q: [ps(*q)[1] - ys, pd(*q)[1] - yd]; r = least_squares(f, [0, -2]); print(nom, "RM", np.round(r.x, 2), "restes", np.round(r.fun, 2))
    for X, Y in ((0, 0), (0, -2), (1, -2), (0, -10)): print((X, Y), "fhahf", np.round(ps(X, Y), 1), "n960dh", np.round(pd(X, Y), 1))
    # pieds de la platine : a pour px donnes, x=23.4 y=-10.7
    for px in (1537, 1543, 1561, 1566): r = least_squares(lambda q: [J.pj("fhahf651", A[0], -10.6, q[0])[0] - px], [aM]); print("px", px, "a - aM = %.2f" % (r.x[0] - aM), J.pj("fhahf651", A[0], -10.6, r.x[0]))
    print("levre du seuil (25.45,-10.9) :", np.round(J.pj("fhahf651", 25.45, -10.9, aM), 1), " dessus du seuil a l'axe", np.round(J.pj("fhahf651", A[0], -11.4, aM), 1), " axe", np.round(J.pj("fhahf651", *A, aM), 1))
    for a in (-1, 0, 1): print("nez poli deplie, y pour x=25.9,26.3 a", a, [np.round(J.pj("n960dh", x, y, aM + 2.3 * a), 1).tolist() for x, y in ((25.6, -10.4), (26.0, -10.5), (26.3, -10.9), (26.1, -11.2))])
    print("n960dh camera", J.C["n960dh"]["pos"], "fhahf651", J.C["fhahf651"]["pos"])
