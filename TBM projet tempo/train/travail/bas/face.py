# -*- coding: utf-8 -*-
"""Mesures avec la camera de face recalee (cam_face.json) : P(vue, px, axe, val, groupe) -> point T"""
from trace import *
J = json.load(open(m.TR + "/travail/bas/cam_face.json")); m.CAMS["face"] = dict(f=J["f"], c=J["c"], R=J["R"], t=J["t"], braquage=J["braquage"], compression=J["compression"])
for v, q in list(m.VUES.items()):
    if q["photo"] == "aopa": m.VUES[v + "_f"] = dict(q, photo="face")
def P(v, px, axe, val, g="COULISSANT"): return m.plan(v + "_f", px, axe, val, g)
np.set_printoptions(precision=3, suppress=True)
if __name__ == "__main__":
    print("bras, vue ia07gt, plan Z = .1")
    for n, px in (("int y150", (778, 150)), ("int y250", (788, 250)), ("int y400", (791, 400)), ("int y600", (797, 600)), ("int y700", (800, 700)), ("int bas y760", (802, 760)), ("conge int y800", (795, 800)), ("moyeu int haut y817", (762, 817)), ("ext y0", (955, 0)), ("ext y50", (977, 50)), ("ext y100", (991, 100)), ("ext y200", (999, 200)), ("ext y300", (1001, 300)), ("ext y400", (1003, 400)), ("ext y550", (1005, 550)), ("ext y600", (1010, 600)), ("ext y700", (1022, 700)), ("ext y800", (1033, 800)), ("ext y880", (1040, 880))):
        print("  %-22s" % n, P("ia07gt", px, 2, .1)[:2])
    print("coude, vue q49cpv")
    for n, px in (("haut depart", (650, 580)), ("", (690, 587)), ("", (740, 605)), ("", (790, 632)), ("", (840, 670)), ("", (890, 725)), ("", (930, 785)), ("", (960, 850)), ("", (978, 910)), ("int dep", (625, 815)), ("", (650, 812)), ("", (680, 825)), ("", (710, 850)), ("", (735, 885)), ("", (750, 920))):
        print("  %-22s" % n, P("q49cpv", px, 2, .0)[:2])
    print("tete"); 
    for n, px, z in (("bas gauche", (223, 750), 0), ("bas gauche coin", (225, 820), 0), ("haut barillet g", (272, 578), 2.0), ("haut barillet d", (536, 575), 2.0), ("fenetre g", (340, 610), 3.05), ("fenetre d", (473, 610), 3.05), ("fenetre haut", (405, 574), 3.05), ("fenetre bas", (405, 640), 3.05), ("dome centre", (408, 608), 3.3), ("dessous barillet g", (275, 718), 2.6), ("dessous barillet d", (535, 718), 2.6), ("collerette g", (275, 742), 1.5), ("bord bas milieu", (405, 782), 1.45)):
        print("  %-22s" % n, P("q49cpv", px, 2, z))
