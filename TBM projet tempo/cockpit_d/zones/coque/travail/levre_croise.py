# -*- coding: utf-8 -*-
"""levre_croise.py : la levre virtuelle (3,5 mm, a 2,5 mm de l'arete), en triangles, contre habillage, gaches, joints et cadre, a chaque angle"""
from levre_essai import *
import croise
def levre(u0, u1, ep=3.5, jeu=2.5, larg=.62):
    U = np.linspace(u0, u1, 160); q, t = arete(U); i, e, d = loc(q); e = np.convolve(np.r_[[e[0]] * 2, e, [e[-1]] * 2], np.ones(5) / 5, "valid"); R = [(jeu * IN + a, z * ep * IN) for a, z in ((larg, 1), (.03, 1), (0, .6), (0, .3), (.03, 0), (larg, 0))]
    G = np.stack([peau(*np.c_[L.c[i] + L.o[i] * (e - a)[:, None], d + z].T) for a, z in R], 1); a, b, c, d_ = G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]; return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d_], 2).reshape(-1, 3, 3)])
if __name__ == "__main__":
    B = {n: P[n + "|v"][P[n + "|t"]] for n in ("PP_HABILLAGE_CLAIR", "PP_GACHES", "PP_CADRE", "PP_CADRE_JOINT", "PP_JOINT_TUBE")}
    for nom, a in (("y 16,5 a 26,5", (.255, .93)), ("bas y 16 a 16,5, 2 mm", (.15, .255))):
        T = levre(*a, ep=2.0 if "bas" in nom else 3.5, jeu=4 if "bas" in nom else 2.5)
        for an in (0, .5, 1, 1.5, 2, 3, 4, 5, 8, 12, 30, 60, 119): M = F.matrice(A, C, an * np.sign(w)); croise.rapport({"levre": F.applique(M, T.reshape(-1, 3)).reshape(-1, 3, 3)}, B, "%s, %.1f deg" % (nom, an))
