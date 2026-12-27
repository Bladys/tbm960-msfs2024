# -*- coding: utf-8 -*-
"""essai_porte2.py : carte x (pouces) de la face interieure de la nouvelle porte pilote (garniture basse, haute, accoudoir) sur la grille (y, a) ; ecrit travail/porte_x.npz, que murs.py ajoute a ses parois."""
import sys, os; sys.dont_write_bytecode = True
SF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage"; MOI = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src"
sys.path[:0] = [MOI]; import numpy as np, sans_blender; sys.path[:0] = [SF, os.path.dirname(SF)]
import pieces_fus_porte_pilote as M
y = np.arange(-13.6, 3.01, .2); a = np.arange(-148.6, -113.2, .2); x = np.arange(19.0, 25.0, .05); Y, A_, X = np.meshgrid(y, a, x, indexing="ij"); P = np.stack([X.ravel(), Y.ravel(), A_.ravel()], 1); R = np.full(Y.shape[:2], 99.0)
for f in (M.f_bas, M.f_haut, M.f_acc):
    v = np.concatenate([f(P[i:i + 60000], 1) for i in range(0, len(P), 60000)]).reshape(X.shape); d = v <= 0; i = d.argmax(2); ok = d.any(2); R = np.where(ok, np.minimum(R, x[i]), R)
np.savez("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/porte_x.npz", y=y, a=a, x=R)
print("a :", *["%6.0f" % v for v in a[::10]])
for i in range(len(y) - 1, -1, -4): print("y %5.1f" % y[i], *["%6.2f" % v if v < 90 else "   -  " for v in R[i, ::10]])
