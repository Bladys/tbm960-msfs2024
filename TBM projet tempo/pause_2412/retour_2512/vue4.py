import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512")
from scene import *
S = charge(["CAPOT", "MOTEUR", "FUSELAGE"], dict(CAPOT=dict(CAPOT_PORTE_G=3.33)))
S = [s for s in S if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
T = [s for s in S if "TIGE_G" in s["noeud"] or "TIRANT_G" in s["noeud"]]
for s in T: V = s["V"].reshape(-1, 3); print(s["noeud"], V.min(0).round(3), V.max(0).round(3)); 
V = T[0]["V"].reshape(-1, 3); bas = V[V[:, 1] < V[:, 1].min() + .012].mean(0); haut = V[V[:, 1] > V[:, 1].max() - .012].mean(0); print("pied", bas.round(3), "tete", haut.round(3))
im, Q, X = rend(S, regarde(tuple(bas + np.array([.42, .16, .10])), tuple(bas + np.array([-.02, .05, -.02])), .55), 1100, 800, ICI + "n6_pied_de_barre.png", soleil=(.6, .7, .3)); noms(S, Q, .01)
