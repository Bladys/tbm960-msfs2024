# -*- coding: utf-8 -*-
"""Tour 5 : baie des feux : la paroi derriere la levre de la fenetre s'evase (.30 a .62 po) ; la coque noire, a pans plus larges que la courbe de la fenetre, laissait un jour derriere elle."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from remplace import remplace
remplace(os.path.join(ICI, "..", "..", "atelier", "aile", "pieces_aile_saumon.py"), [
    ("((-.03, -.066), (.30, -.080), (.30, -.215))", "((-.03, -.066), (.30, -.080), (.62, -.235))"),
    ("p = nappe(A, NOIR, np.stack([V, c0 - A[1]])[:, :-1])", "k = c0 - A[1]; k = k / np.linalg.norm(k, axis=1, keepdims=True) + V; p = nappe(A, NOIR, np.stack([V, k])[:, :-1])      # paroi evasee : elle ferme le jour entre la courbe de la fenetre et les pans de la coque")])
