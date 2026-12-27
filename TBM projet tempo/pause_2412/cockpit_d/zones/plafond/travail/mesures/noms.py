import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures"); sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); sys.argv = ["x"]
from forme07 import *
import gravures as G
za = lambda x, y: qa(x, y); L = {"IGNITION": [(1157, 465), (1340, 515)], "SHAKER": [(952, 705), (1120, 750)], "STORM": [(403, 550), (543, 590)], "XPDR 2": [(420, 265), (553, 303)], "AHRS 2": [(585, 603), (730, 645)], "HOME": [(1172, 730), (1297, 755)], "BLEED": [(1197, 185), (1335, 220)], "PITOT L": [(45, 447), (187, 490)]}
for t, (a, b) in L.items(): A_, B_ = sur(ca, za(*a), PL), sur(ca, za(*b), PL); print("%-9s largeur %.1f  police 3,1 : %.1f  rapport %.2f" % (t, B_[0] - A_[0], G.largeur(t, 3.1), (B_[0] - A_[0]) / G.largeur(t, 3.1)))
# hauteur des lettres : haut et bas d'une meme lettre
for t, h_, b_ in (("I de IGNITION", (1162, 447), (1157, 487)), ("S de SHAKER", (957, 688), (952, 730)), ("H de HOME", (1178, 713), (1172, 750)), ("1 de AHRS 1", (757, 47), (750, 87))): A_, B_ = sur(ca, za(*h_), PL), sur(ca, za(*b_), PL); print("%-14s hauteur %.1f" % (t, A_[1] - B_[1]))
for t in ("RUD TRIM", "LDG GEAR", "MASTER", "ESS BUS TIE"): print(t, "a 3,7 : %.1f" % G.largeur(t, 3.7))
