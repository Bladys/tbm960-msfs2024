# -*- coding: utf-8 -*-
"""Bas des goussets (F, cote gauche et cote droit) et contour bas de la grande oreille (A)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as Ry
from t71 import brut
q = "F:1.6,23.2,1.0:800:-90"
print("bas du gousset gauche sur F (modele : passe par X 1.80 Y 25.12, monte a 43 degres)")
for p in ((1000, 42), (900, 95), (800, 145), (700, 202), (660, 236), (640, 262), (620, 300), (600, 352), (570, 465), (520, 670), (440, 1000)):
    print("  ", p, *["Z%.1f %s" % (z, np.round(np.asarray(Ry.sur_z("F", *brut(q, *p), z)), 2)[:2]) for z in (0.0, .3, .6, 1.0)])
qa = "A:-1.9,20.6,.8:900:90"; e = 1000 / 643.0
def plan(k, q, p, n, d):
    a = np.asarray(Ry.sur_x(k, *brut(q, *p), -3.0)); b = np.asarray(Ry.sur_x(k, *brut(q, *p), -1.0)); n = np.asarray(n, float); t = (d - n @ a) / (n @ (b - a)); return a + t * (b - a)
n = (1, 0, .45); d = -2.65 + .45 * 1.5                       # flanc biais de la fonderie : X = -2.65 + .45 (1.5 - Z)
print("contour bas de la grande oreille, lu sur le flanc biais (fonderie) ; A lit Z .09 trop bas")
for t, x, y in (("arete avant du biais", 450, 700), ("arete avant du biais", 455, 980), ("bas", 640, 965), ("bas", 560, 973), ("bas", 460, 985), ("bas", 370, 988), ("coin", 330, 993), ("coin", 300, 1006), ("coin", 270, 1027), ("coin", 240, 1056), ("coin", 226, 1090), ("bord av longeron", 224, 1170), ("bord av longeron", 236, 1275),
              ("ar haut", 65, 700), ("ar haut", 62, 1000), ("ar", 68, 1040), ("ar", 95, 1075), ("ar", 120, 1105), ("ar", 130, 1140), ("ar bas", 132, 1270)):
    P = (x * e, (y - 643) * e); a = plan("A", qa, P, n, d); b = np.asarray(Ry.sur_x("A", *brut(qa, *P), -1.87)); print("  %-22s biais %s   longeron X-1.87 %s" % (t, np.round(a, 2), np.round(b, 2)))
