from outils_rendu import *
P = dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=1.07), AILE_GAUCHE={}, FUSELAGE={})
S = net(charge(["FUSELAGE", "AILE_GAUCHE", "TRAIN_GAUCHE"], P)); sol = (.3, .6, .8)
im, Q, X = rend(S, regarde((2.02, -.62, -2.95), (1.98, -.92, -4.05), .32), 1200, 1100, MOI + "travail/v13_face.png", soleil=sol); noms(S, Q, .02)
im, Q, X = rend(S, regarde((2.06, -1.05, -3.45), (2.03, -1.16, -4.05), .30), 1200, 900, MOI + "v13_frein_face.png", soleil=sol)
im, Q, X = rend(S, regarde((1.45, -1.08, -4.05), (1.95, -1.18, -4.09), .42), 1100, 1000, MOI + "travail/v13_roue_cote_fuselage.png", soleil=(-.8, .5, .5))
