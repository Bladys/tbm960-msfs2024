# -*- coding: utf-8 -*-
from commun import *
A, B, ang = F.AXES["PORTE_PILOTE"]; A = np.array(A); B = np.array(B)
k, C = F.panneau("pilote"); C = T.serre(C, .6, .6); Pe = k.point(C, 0.0); Pi = k.point(C, -.05); P2 = k.point(C, -2.0)
P26 = k.point(C, -2.6)
kt, Ct = F.trou("pilote"); 
u = (B - A) / np.linalg.norm(B - A); print("axe unite", u.round(4), "longueur", np.linalg.norm(B - A).round(2))
def dist_peau(P):
    """distance signee approx a la peau : d le long de la normale au point de meme theta"""
    th = np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2])); X = S.point(th, P[:, 2]); N = S.normale(th, P[:, 2]); return ((P - X) * N).sum(1), th
def dans_baie(P):
    th = np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2])); q = kt.de_theta(np.stack([th, P[:, 2]], 1)); return T.dedans(q, Ct), q
for e in (0, .02, .05, .1, .15, .2, .3, .4, .5, .6, .7, .8, .9, 1):
    M = F.matrice(A, B, ang * e); r = []
    for nom, P in (("lev", Pe), ("dos", Pi), ("d-2", P2), ("d-2.6", P26)):
        Q = F.applique(M, P); d, th = dist_peau(Q); ins, q = dans_baie(Q); m = ~ins & (Q[:, 2] < S.A_CAPOT if hasattr(S, 'A_CAPOT') else True); i = np.where(m, d, 9).argmin(); r.append("%s min hors baie %+.2f (y %.1f a %.1f)" % (nom, d[i] if m.any() else 9, Q[i, 1], Q[i, 2]))
    print("%.2f" % e, " | ".join(r))
M = F.matrice(A, B, ang)
for n, p in (("avant milieu", (26.0, 9.0, -114.6)), ("arriere", (24.0, 14.0, -146.4)), ("bas", (25.4, -11, -127)), ("haut arr", (15, 28.4, -146.4))): print(n, F.applique(M, [p]).round(2))
