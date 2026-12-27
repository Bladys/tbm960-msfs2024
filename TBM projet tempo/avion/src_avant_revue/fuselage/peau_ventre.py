# -*- coding: utf-8 -*-
"""Peau exterieure du ventre autour du puits du train avant (repere H, pouces) : celle du capot inferieur jusqu'a a = -77,25, prolongee derriere par la silhouette relevee.
y_peau(x, a) : hauteur de la peau ; normale_peau(x, a) : normale vers l'exterieur (vers le bas) ; point_peau(x, a, d) : point a la distance d hors de la peau (d < 0 : dedans)."""
import numpy as np
import cotes_train as K
import pieces_capot as C
from bombe_ventre import delta

_S = {}


def _coupe(s):
    s = round(float(np.clip(s, 24.0, 73.4)) * 10) / 10
    if s not in _S:
        Q = np.array(C.section(s, 240)); Q = Q[Q[:, 1] < -6]; Q[:, 1] += delta(Q[:, 0], s); _S[s] = Q[np.argsort(Q[:, 0])]
    return _S[s]


def y_peau(x, a):
    Q = _coupe(-3.85 - a); y = float(np.interp(x, Q[:, 0], Q[:, 1])); return y if a >= -77.25 else y + K.y_ventre(a) - K.y_ventre(-77.25)


def normale_peau(x, a, e=.12):
    n = np.array([y_peau(x + e, a) - y_peau(x - e, a), -2 * e, y_peau(x, a + e) - y_peau(x, a - e)]); return n / np.linalg.norm(n)


def point_peau(x, a, d=0.0):
    return np.array([x, y_peau(x, a), a]) + d * normale_peau(x, a)
