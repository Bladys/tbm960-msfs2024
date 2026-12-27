# -*- coding: utf-8 -*-
"""Trous de la peau pour les deux charnieres de la porte pilote : la poche ou tourne le col de cygne, juste devant la porte.
Chaque poche est d'equerre avec l'axe de la porte, penche de 6 deg (les quatre vis relevees sur photo le confirment). p = distance derriere l'axe, q = distance le long de l'axe.
L'entaille est ouverte jusqu'a la porte [M] n330kt (kt_pilote), fhahf554, n330kt_XF : son bord arriere mord de .01 in dans le trou de la porte. fusionne() reunit les deux contours, pour que la tole n'ait plus de chant en travers de l'entaille."""
import numpy as np
import cotes_fuselage as F
import tolerie as T
A, B, _ = F.AXES["PORTE_PILOTE"]; A, B = np.array(A), np.array(B); AXE = (B - A) / np.linalg.norm(B - A)
DEMI = .56                                         # demi-hauteur de la poche
#            y sur l'axe, bord avant p, bord arriere p, vis relevees (y, a) [M]
CHARNIERES = {"HAUTE": (7.25, -.90, 1.526, [(8.47, -112.71), (8.61, -114.11), (5.87, -113.03), (6.06, -114.43)]),
              "BASSE": (-4.20, -1.36, 1.417, [(-3.00, -113.75), (-2.89, -115.13), (-5.57, -113.91), (-5.42, -115.28)])}


def centre(n):
    """point de l'axe au milieu de la charniere."""
    return A + AXE * (CHARNIERES[n][0] - A[1]) / AXE[1]


def plan_ay(n, P):
    """(p, q) -> (a, y) sur le flanc."""
    c = centre(n); t = np.array([AXE[2], AXE[1]]); t = t / np.linalg.norm(t); d = np.array([-t[1], t[0]]); P = np.asarray(P, float); return np.array([c[2], c[1]]) + P[:, :1] * d + P[:, 1:] * t


def contour(n, jeu=0.0):
    """entaille : coins avant presque vifs [M] n330kt (kt_pilote), coins arriere dans le trou de la porte"""
    _, p0, p1, _ = CHARNIERES[n]; h, r, a = DEMI + jeu, .06, p0 - jeu; k = r * (1 - .7071); return T.direct(T.Carte(85).flanc(plan_ay(n, [(a, -h + r), (a + k, -h + k), (a + r, -h), (p1 + jeu, -h), (p1 + jeu, h), (a + r, h), (a + k, h - k), (a, h - r)])))


def reunion(P, Q):
    """contour (sens direct) de la reunion de deux contours qui se coupent en deux points."""
    P, Q = T.direct(np.asarray(P, float)), T.direct(np.asarray(Q, float)); X = []
    for i in range(len(P)):
        a, u = P[i], P[(i + 1) % len(P)] - P[i]
        for j in range(len(Q)):
            b, v = Q[j], Q[(j + 1) % len(Q)] - Q[j]; k = u[0] * v[1] - u[1] * v[0]
            if abs(k) < 1e-12: continue
            s, t = ((b - a)[0] * v[1] - (b - a)[1] * v[0]) / k, ((b - a)[0] * u[1] - (b - a)[1] * u[0]) / k
            if 0 <= s < 1 and 0 <= t < 1: X.append((i + s, j + t, a + s * u, k < 0))
    if len(X) != 2 or X[0][3] == X[1][3]: return None                                  # pas de recouvrement simple : chacun garde son contour
    e, o = (X[0], X[1]) if X[0][3] else (X[1], X[0]); suite = lambda C, a, b: [C[k % len(C)] for k in range(int(a) + 1, int(b) + 1 + (len(C) if b < a else 0))]          # e : P entre dans Q ; o : il en sort
    return T.propre(np.array([o[2]] + suite(P, o[0], e[0]) + [e[2]] + suite(Q, e[1], o[1])))


def fusionne(H):
    """trous d'un panneau de peau, (u, a) dans une meme carte : ceux qui se recouvrent n'en font plus qu'un. A appeler par le module peau avant T.tole."""
    H = [np.asarray(h, float) for h in H]; i = 0
    while i < len(H):
        for j in range(i + 1, len(H)):
            r = reunion(H[i], H[j]) if (H[i].min(0) < H[j].max(0)).all() and (H[j].min(0) < H[i].max(0)).all() else None
            if r is not None: H[i] = r; del H[j]; i -= 1; break
        i += 1
    return H


TROUS = [dict(nom="PP_POCHE_" + n, theta0=85, contour=[(float(u), float(a)) for u, a in contour(n)]) for n in CHARNIERES]

if __name__ == "__main__":
    k, C = F.trou("pilote"); C = T.serre(C, .1, .1)
    for t in TROUS:
        Q = np.array(t["contour"]); P = k.point(Q); print(t["nom"], len(Q), "points ; a %.2f a %.2f ; y %.2f a %.2f ; tole restante %.3f in" % (P[:, 2].min(), P[:, 2].max(), P[:, 1].min(), P[:, 1].max(), T.distance(Q, C).min()))
