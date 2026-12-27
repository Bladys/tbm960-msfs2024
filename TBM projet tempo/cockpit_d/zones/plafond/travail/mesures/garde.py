# -*- coding: utf-8 -*-
import sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures")
from barre3 import *
c = np.load("barre_cam.npy")[0]; pp = V["2643"]["pp"]; z = lambda x, y: (690 + x / 3, 270 + y / 3)
print("platine (n 1) :", {k: np.round(sur_tole(c, z(*p), pp, 1.0), 1).tolist() for k, p in dict(coin_haut_g=(290, 265), taille_haut_g=(210, 420), taille_bas_g=(145, 690), bas_g=(180, 865), bas_d=(345, 900), taille_bas_d=(455, 755), droite=(535, 460), axe_canon=(395, 575), APEM=(310, 720), bosse=(330, 840)).items()})
P = dict(A=(470, 75), B=(530, 180), C=(515, 280), D=(430, 300), E=(430, 350), F=(600, 330), G=(740, 345), H=(780, 530), I=(860, 510), J=(950, 290), K=(960, 210), pin=(478, 228))
L = {k: np.round(dans_plan(c, z(*p), pp, -63.4), 1) for k, p in P.items()}
for k, v in L.items(): print("  ", k, v)
print("bout du levier OFF", np.round(dans_plan(c, z(565, 755), pp, -70.3), 1), " bout AUX BP", np.round(dans_plan(c, z(1335, 890), pp, -111.9), 1))
