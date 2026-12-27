# -*- coding: utf-8 -*-
"""Trous de la peau pour les deux charnieres de la porte pilote : la poche ou tourne le col de cygne, juste devant la porte.
Chaque poche est d'equerre avec l'axe de la porte, penche de 6 deg (les quatre vis relevees sur photo le confirment). p = distance derriere l'axe, q = distance le long de l'axe.
Il reste .28 in de tole entre la poche et le trou de la porte (exigence de maillage du contrat) : sur l'avion l'entaille est ouverte jusqu'a la porte."""
import numpy as np
import cotes_fuselage as F
import tolerie as T
A, B, _ = F.AXES["PORTE_PILOTE"]; A, B = np.array(A), np.array(B); AXE = (B - A) / np.linalg.norm(B - A)
DEMI = .56                                         # demi-hauteur de la poche
#            y sur l'axe, bord avant p, bord arriere p, vis relevees (y, a) [M]
CHARNIERES = {"HAUTE": (7.25, -.90, 1.245, [(8.47, -112.71), (8.61, -114.11), (5.87, -113.03), (6.06, -114.43)]),
              "BASSE": (-4.20, -1.36, 1.115, [(-3.00, -113.75), (-2.89, -115.13), (-5.57, -113.91), (-5.42, -115.28)])}


def centre(n):
    """point de l'axe au milieu de la charniere."""
    return A + AXE * (CHARNIERES[n][0] - A[1]) / AXE[1]


def plan_ay(n, P):
    """(p, q) -> (a, y) sur le flanc."""
    c = centre(n); t = np.array([AXE[2], AXE[1]]); t = t / np.linalg.norm(t); d = np.array([-t[1], t[0]]); P = np.asarray(P, float); return np.array([c[2], c[1]]) + P[:, :1] * d + P[:, 1:] * t


def contour(n, jeu=0.0):
    _, p0, p1, _ = CHARNIERES[n]; h = DEMI + jeu; return T.direct(T.Carte(85).flanc(plan_ay(n, T.arrondi([(p0 - jeu, -h), (p1 + jeu, -h), (p1 + jeu, h), (p0 - jeu, h)], .20, .08))))


TROUS = [dict(nom="PP_POCHE_" + n, theta0=85, contour=[(float(u), float(a)) for u, a in contour(n)]) for n in CHARNIERES]

if __name__ == "__main__":
    k, C = F.trou("pilote"); C = T.serre(C, .1, .1)
    for t in TROUS:
        Q = np.array(t["contour"]); P = k.point(Q); print(t["nom"], len(Q), "points ; a %.2f a %.2f ; y %.2f a %.2f ; tole restante %.3f in" % (P[:, 2].min(), P[:, 2].max(), P[:, 1].min(), P[:, 1].max(), T.distance(Q, C).min()))
