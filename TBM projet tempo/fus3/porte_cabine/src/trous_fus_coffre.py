# -*- coding: utf-8 -*-
"""Trous du module coffre dans la peau : la petite porte polie du panneau du filtre a carburant (ventre gauche) ; l'encoche ou se loge la charniere a piano, juste au-dessus de la porte (la ligne sombre visible au-dessus du joint sur F-HAHF et N330KT)."""
import numpy as np
import tolerie as T
import mouv_fus_coffre as K
import surface_fuselage as S

E0, E1, F0, F1 = .070, .352, .165, .848                                          # bords de l'encoche (pouces au-dessus du contour de la porte) ; etendue en fraction de la largeur haute de la porte, depuis l'avant [M]


def ligne(n=14, f0=F0, f1=F1):
    """points (u, a) du bord haut de la porte, de l'avant vers l'arriere, et directions sortantes."""
    C = T.serre(K.CS, .4, .4); W = T._dehors(C, True); m = W[:, 0] > .93; C, W = C[m], W[m]; o = np.argsort(-C[:, 1]); C, W = C[o], W[o]; a0, a1 = K.bord(6.2), K.bord(6.2, False); a = np.linspace(a0 + f0 * (a1 - a0), a0 + f1 * (a1 - a0), n)
    return np.stack([np.interp(-a, -C[:, 1], C[:, 0]), a], 1), np.stack([np.interp(-a, -C[:, 1], W[:, i]) for i in (0, 1)], 1)


def encoche():
    L, W = ligne(); return T.direct(np.r_[L + E0 * W, (L + E1 * W)[::-1]])


# ------------------------------------------------------------------ petite porte de purge du filtre, en forme de maison (x, a) [M] LVYd : contour projete sur le ventre, recale en x sur l'anneau de purge
KV = T.Carte(150.0); MAISON = [(12.40, -87.46), (14.62, -87.44), (15.72, -87.97), (15.95, -88.12), (15.95, -88.40), (15.72, -88.66), (14.66, -89.38), (12.40, -89.40)]; R_MAISON = [.12, .22, .10, .12, .12, .10, .22, .12]


def ventre(Q):
    """points de la peau du ventre gauche aux (x, a) donnes -> (x, y, a)"""
    Q = np.asarray(Q, float).reshape(-1, 2); t = np.radians(np.linspace(112, 180, 341)); R = []
    for x, a in Q: P = S.point(t, np.full(len(t), a)); R.append((x, float(np.interp(x, P[::-1, 0], P[::-1, 1])), a))
    return np.array(R)


def maison(jeu=0.0):
    """contour (u, a) de la petite porte dans KV, agrandi de jeu."""
    C = T.direct(KV.de_points(ventre(T.arrondi(MAISON, R_MAISON, 3)))); return T.decale(C, jeu) if jeu else C


TROUS = [dict(nom="charniere_soute", theta0=95.0, contour=encoche().tolist()), dict(nom="porte_filtre", theta0=150.0, contour=maison(.035).tolist())]
