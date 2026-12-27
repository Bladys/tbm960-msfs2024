from outils_rendu import *
S = net(charge(["FUSELAGE", "CAPOT", "HELICE", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"], FERME))
im, Q, X = rend(S, regarde((3.2, -.55, .9), (0.1, -.95, -1.3), .30), 1300, 900, MOI + "v01_avant_34.png", soleil=(.6, .7, .3)); noms(S, Q, .003)
im, Q, X = rend(S, regarde((.2, -.75, 1.6), (0., -.95, -1.3), .30), 1300, 900, MOI + "v01_avant_face.png", soleil=(.3, .6, .7)); noms(S, Q, .003)
