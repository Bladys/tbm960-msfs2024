# -*- coding: utf-8 -*-
"""degage_hab.py : hauteur (mm) de la garniture au-dessus de l'habillage qu'elle couvre, par rang et place ; negatif = l'habillage perce"""
import numpy as np, haut, bas, porte, conges, noyau
from scipy.spatial import cKDTree
def fait(affiche=True):
    E, P = conges.nap("COQ_PAROI_G", "entourage_porte"), conges.nap("COQ_PLAFOND", "pb_M"); from zebre import grille
    X, N, T = grille(E.f, np.linspace(.1, 1.99, 600), np.linspace(2, 7, 60)); Y, M, _ = grille(P.f, np.linspace(.1, 1.99, 600), np.linspace(5, 7, 30)); X, N = np.r_[X, Y], np.r_[N, M]; K = cKDTree(X); L = porte.Levre(); U = np.arange(.2, 1.95, .05); Q = porte.peau(*porte.B_PP(U, 0).T, 0); R = []
    for r in (6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10): H = noyau.peau(*L.coque(Q, r, 0)[0].T); e, i = K.query(H); h = ((X[i] - H) * N[i]).sum(1) * 25.4; h[e > .6] = np.nan; R.append(h)
    R = np.array(R).T
    if affiche: print("   U    y  | rang 6.5 7 7.5 8 8.5 9 9.5 10"); [print("%.2f %5.1f |" % (u, q[1]), " ".join("%6.2f" % x for x in l)) for u, q, l in zip(U, Q, R)]
    return U, R
if __name__ == "__main__": haut.tout(); porte.tout(); fait()
