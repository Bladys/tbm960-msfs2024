# -*- coding: utf-8 -*-
"""Trou du module coffre dans la peau : l'encoche ou se loge la charniere a piano, juste au-dessus de la porte (la ligne sombre visible au-dessus du joint sur F-HAHF et N330KT)."""
import numpy as np
import tolerie as T
import mouv_fus_coffre as K

E0, E1, F0, F1 = .070, .352, .165, .848                                          # bords de l'encoche (pouces au-dessus du contour de la porte) ; etendue en fraction de la largeur haute de la porte, depuis l'avant [M]


def ligne(n=14, f0=F0, f1=F1):
    """points (u, a) du bord haut de la porte, de l'avant vers l'arriere, et directions sortantes."""
    C = T.serre(K.CS, .4, .4); W = T._dehors(C, True); m = W[:, 0] > .93; C, W = C[m], W[m]; o = np.argsort(-C[:, 1]); C, W = C[o], W[o]; a0, a1 = K.bord(6.2), K.bord(6.2, False); a = np.linspace(a0 + f0 * (a1 - a0), a0 + f1 * (a1 - a0), n)
    return np.stack([np.interp(-a, -C[:, 1], C[:, 0]), a], 1), np.stack([np.interp(-a, -C[:, 1], W[:, i]) for i in (0, 1)], 1)


def encoche():
    L, W = ligne(); return T.direct(np.r_[L + E0 * W, (L + E1 * W)[::-1]])


TROUS = [dict(nom="charniere_soute", theta0=95.0, contour=encoche().tolist())]
