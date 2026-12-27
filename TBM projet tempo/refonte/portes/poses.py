# -*- coding: utf-8 -*-
"""Boites et centres des pieces, portes ouvertes : pour placer les cameras."""
from rendu import *
O2 = dict(FUSELAGE=dict(PORTE_CABINE=6.67, PORTE_PILOTE=5.33, PORTE_COFFRE=3.33, TRAPPE_GPU=2.0), COCKPIT=dict(POR_013=5.33), TABLETTE=dict(TAB_PORTE=5.33))
S = charge(["FUSELAGE", "COCKPIT", "TABLETTE"], O2, garde=lambda n, m, V: np.ones(len(V), bool) if n.startswith(("PORTE_", "PC_", "VERIN_CAB", "VITRE_HUBLOT_F3", "VITRE_PIL", "PP_", "POR_", "TAB_", "ESC", "RAMPE", "MP_", "SOUTE_", "GPU_", "PRISE_DE", "CABLE_CABLE")) else np.zeros(len(V), bool))
for s in S:
    V = s["V"]; n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(n, axis=1) / 2; c = (V.mean(1) * a[:, None]).sum(0) / a.sum(); P_ = V.reshape(-1, 3)
    print("%-26s %-12s %6d  c %6.3f %6.3f %6.3f   x %6.3f..%6.3f  y %6.3f..%6.3f  z %6.3f..%6.3f" % (s["noeud"][:26], s["mat"][-12:], len(V), *c, P_[:, 0].min(), P_[:, 0].max(), P_[:, 1].min(), P_[:, 1].max(), P_[:, 2].min(), P_[:, 2].max()))
