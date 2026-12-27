import time; t0 = time.time()
from outils import *
S = net(charge(["FUSELAGE", "CAPOT", "HELICE", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"], OUVERT)); print(len(S), sum(len(s["V"]) for s in S), round(time.time() - t0, 1))
im, Q, X = rend(S, regarde((9.0, .9, -4.6), (6.2, .3, -4.4), .3), 1200, 800, W + "winglet_dehors.png", soleil=(.6, .7, .3)); noms(S, Q, .003)
im, Q, X = rend(S, regarde((3.5, 1.2, -4.0), (6.4, .3, -4.4), .3), 1200, 800, W + "winglet_dedans.png", soleil=(-.6, .7, .3)); noms(S, Q, .003)
print(round(time.time() - t0, 1))
