"""Calage de la photo officielle b (1500 x 1001) sur notre jambe gauche : pivots des compas, cercle du bord de jante, pneu, chrome. La porte basse n'entre PAS dans le calcul : on la controle ensuite."""
from outils_rendu import *
from gltf_np import Modele
from scipy.optimize import least_squares
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/model/"
d = Modele(P + "TBM960_TRAIN_GAUCHE_LOD0.gltf"); nom = {n["name"]: i for i, n in enumerate(d.N)}
def etat(t):
    W = d.mondes(dict(AMORTISSEUR_PRINCIPAL_G=t)); o = lambda n: W[nom[n]][:3, 3].copy(); return o, W
def pts(n, t):
    R = [X for m, (i, k), ma, X, I in d.morceaux(dict(AMORTISSEUR_PRINCIPAL_G=t)) if m == n]; return np.concatenate(R)
o0, _ = etat(0.); o1, _ = etat(1.667)
for n in ("COMPAS_H_G", "COMPAS_B_G", "COULISSE_G", "ROUE_G", "JAMBE_G", "PORTE_JAMBE_G"): print(n, o0(n).round(4), o1(n).round(4))
axe = (o1("ROUE_G") - o0("ROUE_G")); L = np.linalg.norm(axe); axe /= L; print("course", 1e3 * L, "axe", axe.round(4))
# points de la porte de jambe et de la porte basse
for n in ("PORTE_JAMBE_G_MESH", "COULISSE_G_MESH"):
    V = pts(n, 0.); k = V[V[:, 1] < V[:, 1].min() + .06]; print(n, "bas", V[:, 1].min().round(4), "coins (z min, z max) :", k[np.argmin(k[:, 2])].round(4), k[np.argmax(k[:, 2])].round(4), "point le plus bas", V[np.argmin(V[:, 1])].round(4))
