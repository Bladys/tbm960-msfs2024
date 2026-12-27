# -*- coding: utf-8 -*-
"""Ou passe le chant de la porte (retrait e, profondeur d) pendant l'ouverture : ecart au contour (e') en fonction de la profondeur d'."""
from commun import *
A, B, ang = F.AXES["PORTE_PILOTE"]; k, C0 = F.contour("pilote"); C0 = T.serre(C0, .8, .8); n = len(C0); L = T.longueur(C0)
def repere_local(P):
    """points H -> (e signe au contour (+ dehors), d)"""
    th = np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2])); X = S.point(th, P[:, 2]); N = S.normale(th, P[:, 2]); d = ((P - X) * N).sum(1); q = X
    for _ in range(2):                              # pied de la normale
        X2 = P - d[:, None] * N; th = np.arctan2(X2[:, 0], X2[:, 1] - S.YC(X2[:, 2])); X = S.point(th, X2[:, 2]); N = S.normale(th, X2[:, 2]); d = ((P - X) * N).sum(1)
    Q = k.de_theta(np.stack([th, X[:, 2]], 1)); s = np.where(T.dedans(Q, C0), -1., 1.); return s * T.distance(Q, C0), d
ES = [float(x) for x in sys.argv[1].split(",")]; DS = [float(x) for x in sys.argv[2].split(",")]
ANG = np.r_[np.arange(0, 12, .5), np.arange(12, 30, 2)]
for e in ES:
    W_ = T._dehors(C0)
    for d in DS:
        P = k.point(C0 + e * W_, d); R = []
        for g in ANG:
            Q = F.applique(F.matrice(A, B, -g), P); R.append(repere_local(Q))
        E = np.array([r[0] for r in R]); D = np.array([r[1] for r in R]); m = D < .02     # encore sous la peau
        worst = np.where(m, E, -9).max(0)
        # par cote : indices de zones le long du contour
        z = {}
        for i in range(n):
            u, a = C0[i]; y = k.point(C0[i:i+1])[0][1] if False else None
        PP = k.point(C0); y, a = PP[:, 1], PP[:, 2]
        zones = dict(avant=(a > -117.2) & (y < 14.5) & (y > -8.5), oblique=(y > 15.8) & (a > -131), haut=(a < -133) & (a > -143.5) & (y > 26), coin_ar_haut=(a < -143.5) & (y > 24), arriere=(a < -145.9) & (y <= 24) & (y > 12.5), ar_bas=(a < -141) & (y < 11) & (y > -3), coin_ar_bas=(a < -138) & (a > -142) & (y < -2.5), bas_obl=(a < -128) & (a > -138) & (y < -4), bas=(a > -126) & (y < -10.5))
        print("retrait %.2f prof %.2f :" % (e, d), "  ".join("%s %+.2f" % (nn, worst[mm].max()) for nn, mm in zones.items()))
