# -*- coding: utf-8 -*-
"""H -> (u, a, d, e) dans la carte de la porte (projection orthogonale iteree)"""
from commun import *
K0, C0 = F.contour("pilote"); CF = T.serre(C0, .2, .2); LS = T.longueur(CF)
def ua(P, n=6):
    P = np.atleast_2d(np.asarray(P, float)); Q = P.copy(); d = np.zeros(len(P))
    for _ in range(n):
        q = K0.de_points(Q); X = K0.point(q); N = K0.normale(q); d = ((P - X) * N).sum(1); r = P - (X + d[:, None] * N); Q = X + r
    return np.c_[q, d]
def ec(q):
    q = np.atleast_2d(q)[:, :2]; return T.distance(q, CF) * np.where(T.dedans(q, CF), -1, 1)
def absc(q):
    q = np.atleast_2d(q)[:, :2]; i = ((q[:, None] - CF) ** 2).sum(2).argmin(1); return LS[i]
if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True)
    L = dict(recept_haut=(22.1, 25.8, -129.3), recept_bas=(24.0, 18.1, -118.6), fente_ar=(21.3, 23.1, -146.6), ferrure_cadre=(24.4, 11.9, -146.1), anneau_cadre=(22.3, -2.6, -139.5), anneau_porte=(22.52, -2.85, -140.21), teton=(25.28, 7.57, -143.83), vis_doree=(25.61, 2.76, -141.95), gache_basse=(24.94, -5.39, -136.22), vis_basse=(24.76, -7.44, -132.77),
             vis_haute=(21.71, 26.28, -144.56), fp1=(21.41, 24.14, -145.42), fp2=(20.5, 23.88, -145.37), fp3=(21.27, 21.90, -145.49), fp4=(22.08, 22.16, -145.58), vis_mi=(24.99, 14.61, -145.24), fe1=(25.40, 12.64, -145.), fe2=(24.29, 12.67, -145.12), fe3=(24.41, 11.31, -144.69), voy_ar=(20.39, 23.52, -144.91), voy_ob=(22.04, 26., -130.26), voy_av=(23.37, 16.63, -116.68), voy_bas=(24.27, 4.93, -135.7), axe_poignee=(23.21, 5.41, -132.31), bouton=(23.41, 6.48, -124.53),
             lim1=(22.74, 10.23, -143.73), lim2=(23.43, 10.5, -135.26), lim3=(21.36, 7.68, -116.17), avant13=(23.23, 13.16, -115.74), avant11=(22.62, 11.76, -115.81), avant10=(22.19, 10.34, -115.94), avant8=(21.41, 8.04, -116.11), avant6=(21.14, 5.79, -116.37), phare=(26.0, -5.4, -128.43), coin_haut=(17.5, 27.4, -134.1), ancre=(25.36, 1.81, -117.29))
    P = np.array(list(L.values())); q = ua(P); e = ec(q); s = absc(q)
    for n, p, a, b, c in zip(L, P, q, e, s): print("%-14s H %s  u %6.2f a %7.2f d %5.2f  e %5.2f  s %6.1f" % (n, p, *a, b, c))
    print("tour", LS[-1], "s=0 en", K0.point(CF[:1]))
    for y, a in ((7.25, -113.26), (-4.2, -114.41), (5.9, -132.64), (5.9, -138.56)): X = S.flanc(np.array([y]), np.array([a]), 1); print("peau", y, a, X)
