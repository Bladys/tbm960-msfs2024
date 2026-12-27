# entraxe du compas pendant l'ouverture, contour commun (0) ou corrige (1)
import os
from camera import *
if os.environ.get("C") == "1": F._PAN["soute"] = (1, 95, [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], [2.4, 2.2, 2.7, 2.7]); F._MEMO.clear(); F.AXES["PORTE_SOUTE"] = ((24.763, 8.283, -79.0), (25.326, 7.805, -90.6), -112.0)
import mouv_fus_coffre as K
L = [(float(np.linalg.norm(F.applique(F.etat(soute=float(t))["PORTE_SOUTE"], K.VERIN_PORTE) - K.VERIN_CADRE)), round(float(t), 3)) for t in np.linspace(0, 1, 101)]; d = {t: l for l, t in L}
print("contour", os.environ.get("C"), "cadre", np.round(K.VERIN_CADRE, 2), "porte", np.round(K.VERIN_PORTE, 2), {t: round(d[t], 2) for t in (0.0, .18, .4, .7, 1.0)}, "min %.2f a %.2f" % min(L))
