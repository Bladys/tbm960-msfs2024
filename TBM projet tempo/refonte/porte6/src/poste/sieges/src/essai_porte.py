# -*- coding: utf-8 -*-
"""essai_porte.py (sans Blender, lecture seule dans refonte/) : le siege pilote contre la garniture basse de la nouvelle porte pilote (refonte/porte_pilote), dont la surface est un champ exact f_bas(point H) ; negatif = dans la garniture.
python -B essai_porte.py [basses.npz]"""
import sys, os; sys.dont_write_bytecode = True
SF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage"; MOI = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src"
sys.path[:0] = [MOI]; import numpy as np, murs, sans_blender
f = sys.argv[1] if len(sys.argv) > 1 else murs.T + "basses.npz"; S = murs.siege(f); sys.path[:0] = [SF, os.path.dirname(SF)]
import pieces_fus_porte_pilote as M
for n, p in S.items():
    for av in (-125, -60, 0, 35, 70):
        for ha in (-15, 0, 25):
            q = p + np.array([0, ha / 25.4, av / 25.4]); ok = (q[:, 2] > -148.8) & (q[:, 2] < -113) & (q[:, 0] > 14.2) & (q[:, 0] < 27) & (q[:, 1] > -14) & (q[:, 1] < 30); q = q[ok]
            if not len(q): continue
            r = [np.concatenate([f_(q[i:i + 40000], 1) for i in range(0, len(q), 40000)]) for f_ in (M.f_bas, M.f_haut)]; k = [int(np.argmin(x)) for x in r]; print("%-8s avance %4d hauteur %3d : bas %6.1f mm a %s ; haut %6.1f mm a %s" % (n, av, ha, r[0][k[0]] * 25.4, np.round(q[k[0]], 2), r[1][k[1]] * 25.4, np.round(q[k[1]], 2)))
