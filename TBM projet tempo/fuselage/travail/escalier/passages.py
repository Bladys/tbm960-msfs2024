# -*- coding: utf-8 -*-
"""Points caracteristiques de l'escalier, du tube et du marchepied a chaque etape du mouvement."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np, cotes_fuselage as F, mouv_fus_escalier as K
np.set_printoptions(precision=2, suppress=True, linewidth=200)
AV = np.array([(-1.6, .72), (3.9, .15), (5.5, -3.4), (12.4, -10.45), (16.0, -14.71), (14.02, -17.48), (12.5, -17.41), (12.06, -15.12), (6.1, -8.35), (4.18, -4.84), (3.36, -3.54), (1.25, -.9), (1.0, .12), (-1.2, .30)])
AR = np.array([(-1.6, .72), (4.17, .35), (5.33, -2.83), (6.83, -5.17), (9.0, -8.42), (13.83, -13.33), (15.42, -15.33), (14.4, -16.25), (14, -16.5), (12.67, -14.83), (8.0, -9.58), (6.67, -8.67), (4.0, -3.5), (2.75, -1.42), (1.0, .12), (-1.2, .30)])
MI = np.array([(5.91, -8.9), (13.28, -8.92), (13.28, -9.79), (7.1, -7.93), (6.6, -9.6)])
BA = np.array([(13.81, -18.8), (22.64, -18.81), (22.84, -19.51), (22.6, -20.9), (13.43, -16.93), (14.0, -19.6)])
def h(P, f): P = np.asarray(P, float); return np.c_[P, np.full(len(P), f)]
def x_lim(P): return F.x_escalier(P[:, 1], P[:, 2])
if __name__ == "__main__":
    for nom, P, f, g in (("limon av", AV, 8.05, "ESCALIER"), ("limon ar", AR, -8.05, "ESCALIER"), ("marche mi av", MI, 6.5, "ESC_MARCHE_MI"), ("marche mi ar", MI, -6.5, "ESC_MARCHE_MI"), ("marche ba av", BA, 6.6, "ESC_MARCHE_BAS"), ("marche ba ar", BA, -6.6, "ESC_MARCHE_BAS")):
        q = F.applique(K.place(g, 0, 0), h(P, f)); print(nom, "releve\n", np.c_[P, q, x_lim(q) - q[:, 0]])
