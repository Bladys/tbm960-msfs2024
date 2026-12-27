# -*- coding: utf-8 -*-
"""surf3.py : amplitude des defauts de S : marche a theta = 125 deg (bout de la grille de la verriere), marche a a = -156, bruit du raccord."""
import sys, os, numpy as np
sys.dont_write_bytecode = True
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import surface_fuselage as S
T, A, R, sth, sa = S._verriere(); t1 = T[-1]
a = np.arange(-104., -157., -4.); d = (S.rayon(np.full(len(a), t1 - 1e-4), a) - S.rayon(np.full(len(a), t1 + 1e-4), a)) * 25.4; print("marche a theta 125 deg, mm :", dict(zip(a.astype(int).tolist(), d.round(2).tolist())))
th = np.radians(np.arange(0, 126, 10)); d = (S.rayon(th, np.full(len(th), A[0] + 1e-3)) - S.rayon(th, np.full(len(th), A[0] - 1e-3))) * 25.4; print("marche a a = -156, mm :", dict(zip(np.degrees(th).round().astype(int).tolist(), d.round(2).tolist())))
z = np.load(os.path.join(SF, "raccord.npz")); D = z["D"] * 25.4; print("raccord (mm) aux angles 0..180 pas 20, a =", z["a"][[-1, -9, -20, -30, -49, 30]].round(1)); print(D[::20][:, [-1, -9, -20, -30, -49, 30]].round(2))
d2 = np.abs(np.diff(D, 2, axis=0)); print("bruit : derivee seconde du raccord par degre, mm : max", d2.max().round(2), "median pres du capot", np.median(d2[:, -10:]).round(3))
r = np.linalg.norm(np.diff(D, 1, axis=0), axis=1)
