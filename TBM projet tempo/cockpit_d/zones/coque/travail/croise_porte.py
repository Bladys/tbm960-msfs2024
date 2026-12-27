# -*- coding: utf-8 -*-
"""croise_porte.py [h] [voisins] : ma coque (et, avec voisins, les autres zones) contre les pieces de la porte refaite et de son cadre (porte_refonte.npz)."""
import sys, numpy as np; sys.dont_write_bytecode = True
from croise import *
z = np.load("porte_refonte.npz"); B = {k[:-2]: z[k][z[k[:-2] + "|t"]] for k in z.files if k.endswith("|v")}
if "voisins" in sys.argv:
    v = np.load("voisins.npz")
    for zo in [k[:-2] for k in v.files if k.endswith("|v")]:
        A = {(n, zo): t for n, t in par_noeud(v[zo + "|v"], v[zo + "|t"], v[zo + "|n"]).items()}; rapport(A, B, zo + " x porte refaite")
else: rapport(coque("h" if "h" in sys.argv else "b"), B, "coque x porte refaite")
