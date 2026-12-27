# -*- coding: utf-8 -*-
"""bl porte_ouverte_bl.py <angle> <sortie.npz> : lignes de la porte gauche ouverte (contour, nervures, charniere, etiquettes) en (x, y, s), pour les poser sur les vraies images."""
import sys, os
R_ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(R_, "avion", "src")]
import numpy as np, json
import pieces_capot as P
a = sys.argv[sys.argv.index("--") + 1:]; ang = float(a[0]); L = {}
o = lambda X: (lambda Y: np.c_[Y[:, 0], Y[:, 1], P.A_S - Y[:, 2]])(np.atleast_2d(P.tourne_porte(np.array(X), 1, ang))); e = P.EP
lt = lambda s: P.abscisse(s, x=P.X_BANDE); lb = lambda s: P.abscisse(s, y=P.yd(s))
av = [float(P.sl(l, 1)) for l in np.linspace(3.4, 26, 40)]; ll = np.linspace(3.4, lb(31.7), 40); L["bord avant"] = o([P.pt(float(P.sl(l, 1)), l, 1, 0) for l in ll]); L["bord libre"] = o([P.ny(s, P.yd(s), 1, 0) for s in np.linspace(31.6, 69.4, 30)]); la = np.linspace(3.4, lb(69.4), 40); L["bord arriere"] = o([P.pt(float(P.sarl(l)), l, 1, 0) for l in la]); L["bord charniere"] = o([P.pt(s, lt(s), 1, e) for s in np.linspace(32.6, 69, 20)])
for j, (f, w, l0, w0, w1) in enumerate(P.NERVURES):
    for nom, u in (("pied avant", 0), ("pied arriere", w)): L["nervure %d %s" % (j + 1, nom)] = o([P.pt(float(f(l, 1)) + u, l, 1, e) for l in np.linspace(l0, lb(50) - 3, 40)])
L["crete du raidisseur"] = o([P.ny(s, P.yd(s) + 2.7, 1, e + .5) for s in np.linspace(33, 68, 20)])
np.savez(a[1], **{k: v for k, v in L.items()}); print("ecrit", a[1], list(L))
