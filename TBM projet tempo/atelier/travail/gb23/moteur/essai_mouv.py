# vérifie les poses du moteur et du ventilateur : repos, extrêmes, axe, sens
import sys, os
sys.path.insert(0, sys.argv[1]); import chemin, famille as FA, numpy as np, mouvement as K, cotes_gb23 as G
I = np.eye(4); p = np.array([150, 480, 405, 25.4]) / 25.4
for v in (0, .125, .25, .5, .75, .875, 1.0):
    M = K.etat(**{**FA.CLES, "vibre": v}); d = (M["MOTEUR"] @ p - p)[:3] * 25.4; print("vibre %.3f  coin du réservoir : dx %.3f dy %.3f da %.3f mm" % (v, *d))
q = np.array([98, G.MOTEUR["h_axe"], 320, 25.4]) / 25.4
for v in (0, .25, .5, 1.0):
    M = K.etat(**{**FA.CLES, "ventilo": v}); d = (M["VENTILO"] @ q)[:3] * 25.4; print("ventilo %.2f  bout d'aube : x %.1f h %.1f a %.1f" % (v, *d))
