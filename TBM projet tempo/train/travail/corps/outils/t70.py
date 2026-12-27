# -*- coding: utf-8 -*-
"""Points du ventre droit triangules entre les vues A et F."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from t69 import brut
P = [("petit eclat", (260, 155), (472, 45)), ("pointe haute", (240, 218), (449, 85)), ("angle haut droit", (472, 248), (604, 295)), ("angle bas gauche", (430, 322), (566, 340)), ("etranglement", (478, 325), (594, 355)), ("milieu", (520, 430), (608, 470)), ("goutte haut", (575, 510), (612, 570)), ("goutte bas droite", (618, 562), (639, 700)), ("goutte bas gauche", (580, 573), (566, 668)), ("point bas de la rayure", (502, 592), (481, 605)), ("rayure milieu", (420, 465), (481, 420)), ("rayure haut", (240, 280), (469, 240)), ("trait bas", (725, 742), (522, 880))]
print("%-24s %-24s ecart   r     theta(deg, 0 devant, + a droite)" % ("point", "T (X, Y, Z)"))
for n, a, f in P:
    p, e = Ry.proche("A", brut("A", *a), "F", brut("F", *f)); print("%-24s %-24s %.2f   %.2f  %.0f" % (n, np.round(p, 2), e, np.hypot(p[0], p[2]), np.degrees(np.arctan2(-p[0], p[2]))))
