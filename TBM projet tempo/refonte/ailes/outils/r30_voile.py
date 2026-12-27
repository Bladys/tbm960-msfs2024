# -*- coding: utf-8 -*-
"""Voile noir de la nervure du bout d'aile : ses points etaient des nombres releves sur l'ancienne peau ; depuis la peau lissee (r18) il la percait en dessous (deux eclats noirs). Il se cale maintenant sur la peau elle-meme."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/pieces_aile_saumon.py", textes=[
    ('def nervure():\n', '''def y_peau(x, a, face):
    """hauteur de la peau du bout d'aile, dessus ("h") ou dessous ("b"), a l'aplomb du point (x, a)"""
    w = lin(1.0, 34, 700) * (-1 if face == "h" else 1); q = np.full(len(w), float(x))
    for _ in range(6): X = pt(q, w); q = q + (x - X[:, 0])
    i = np.argsort(X[:, 2]); return float(np.interp(a, X[i, 2], X[i, 1]))


def nervure():
'''),
    ('    r = nappe(np.array([[(x, y + (.06 if y < 11 else -.06), z) for y, z in zip(Y_, (.13, 2.0, 3.1))] for x, *Y_ in U0]), NOIR, dec=40)',
     '''    def cale(x, y, z):                                 # .09 in (2,3 mm) en dedans de la peau, quelle que soit sa forme
        s = 1 if y < 11 else -1
        for _ in range(4): P = M @ np.array([x, y, z, 1.0]); y += (y_peau(P[0], P[2], "b" if s > 0 else "h") + .09 * s - P[1]) / max(float(M[1, 1]), .5)
        return (x, y, z)
    r = nappe(np.array([[cale(x, y, z) for y, z in zip(Y_, (.13, 2.0, 3.1))] for x, *Y_ in U0]), NOIR, dec=40)'''),
], essai=essai)
