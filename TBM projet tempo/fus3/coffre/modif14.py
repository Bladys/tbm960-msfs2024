# -*- coding: utf-8 -*-
from modif1 import rempl
rempl("pieces_fus_coffre.py",[
("P = np.array(souple([H_CAL(X_E + .4, Y_FX + .06, 1.36), H_CAL(X_E - 1.9, Y_FX, 1.38), H_CAL(X_E - 3.3, Y_FX - .22, 1.50),",
 "P = np.array(souple([H_CAL(X_E - 1.65, Y_FX + .07, 1.38), H_CAL(X_E - 2.5, Y_FX - .03, 1.42), H_CAL(X_E - 3.3, Y_FX - .22, 1.50),"),
("Q = np.array(souple([H_CAL(X_E + 1.2, Y_FX + .06, 1.36), H_CAL(X_E + 3.4, Y_FX, 1.34), H_CAL(5.0, Y_FX, 1.30),",
 "Q = np.array(souple([H_CAL(X_E + 3.25, Y_FX + .07, 1.38), H_CAL(X_E + 4.4, Y_FX, 1.34), H_CAL(5.0, Y_FX, 1.30),"),
("    for x, r, s in F3: p += cable([H_CAL(x, Y_E - 6.02, 1.45), H_CAL(x, Y_E - 6.45, 1.45), H_CAL(x + s * .30, Y_FX + .40, 1.42), H_CAL(x + s * .95, Y_FX + .08, 1.38), H_CAL(x + s * 1.7, Y_FX - .02, 1.36)], r * .60, 8, ga, 1.2)\n",
 "    sur = lambda y: np.array([np.interp(-y, -P[:, 1], P[:, k]) for k in range(3)]); fin = [[sur(-5.85), sur(-6.5)], [P[0], sur(P[0, 1] - .12)], [Q[0], .5 * (Q[0] + Q[1])]]                 # chaque cable finit dans l'axe de son tronc\n"
 "    for (x, r, s), f in zip(F3, fin): p += cable([H_CAL(x, Y_E - 6.02, 1.45), H_CAL(x, Y_E - 6.45, 1.45), H_CAL(x + s * .28, Y_FX + .38, 1.42)] + f, r * .56, 8, ga, 1.2)\n"),
])
