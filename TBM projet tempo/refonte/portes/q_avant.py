# -*- coding: utf-8 -*-
"""Porte pilote et son cadre : triangles avant l'integration (avion/projet) et aujourd'hui."""
import rendu
from cale_portes import *
P0 = rendu.P
for nom, p in (("AVANT", T + "avion/projet/"), ("AUJOURD'HUI", P0)):
    rendu.P = p; S = charge(["FUSELAGE"], {}); print("==", nom, "total sans vitres cachees", sum(len(s["V"]) for s in S))
    for s in S:
        if s["noeud"].startswith(("PORTE_PILOTE", "PP_BOUT", "PP_LEV", "PP_PENE", "MP_")): print("   %-22s %-20s %6d t" % (s["noeud"], s["mat"], len(s["V"])))
    for s in S:
        if s["noeud"] in ("FUSELAGE_MESH", "CABINE_MESH"):
            c = s["V"].mean(1); k = (c[:, 0] > .40) & (c[:, 0] < .75) & (c[:, 1] > -.36) & (c[:, 1] < .80) & (c[:, 2] > -3.80) & (c[:, 2] < -2.78); print("   cadre pilote : %-14s %-20s %6d t" % (s["noeud"], s["mat"], k.sum()))
rendu.P = P0; S = charge(["COCKPIT"], {})
for s in S:
    if s["noeud"] == "COCKPIT_COQUE": c = s["V"].mean(1); k = (c[:, 0] > .40) & (c[:, 0] < .75) & (c[:, 1] > -.36) & (c[:, 1] < .80) & (c[:, 2] > -3.80) & (c[:, 2] < -2.78); print("   cadre pilote : COCKPIT_COQUE %s %d t" % (s["mat"], k.sum()))
