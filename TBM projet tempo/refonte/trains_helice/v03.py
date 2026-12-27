from outils_rendu import *
S = net(charge(["FUSELAGE", "AILE_GAUCHE", "TRAIN_GAUCHE"], FERME))
soleil = (-.5, .5, .7)
im, Q, X = rend(S, regarde((.35, -.80, -2.45), (1.98, -.93, -3.98), .28), 1500, 1000, MOI + "v03_princ_g_dedans.png", soleil=soleil); noms(S, Q, .003)
im, Q, X = rend(S, regarde((.35, -.80, -2.45), (1.95, -.86, -3.98), .13), 1300, 1000, MOI + "v03_princ_g_dedans_pres.png", soleil=soleil); noms(S, Q, .003)
im, Q, X = rend(S, regarde((.55, -1.15, -3.0), (1.95, -1.26, -4.05), .16), 1300, 1000, MOI + "v03_princ_g_roue.png", soleil=soleil); noms(S, Q, .003)
