import sys, time
import vue as V, numpy as np
D = V.Poste(); D.ajoute("TBM960_FUSELAGE", 0)
t = time.time()
o = V.OEIL
V.rend(D, o, V.direction(o, 0, -8), .62, 1600, 1000, "b", fichier="base_pilote.jpg"); print(time.time() - t)
V.rend(D, o, V.direction(o, 25, -30), .5, 1600, 1000, "b", fichier="base_pupitre.jpg"); print(time.time() - t)
V.rend(D, (4, 22, -138), (0, 30.5, -131.5), .5, 1600, 800, "b", fichier="base_plafond.jpg"); print(time.time() - t)
