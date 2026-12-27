# -*- coding: utf-8 -*-
"""Vue de droite lksn93 : arete haute du talon et silhouette arriere lues sur la planche w42 (case 5), ramenees dans T."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, Vue
P = Photo("lksn93"); V = Vue("lksn93", 1.0); a, b = V.px(np.array([(0, 15.6, 0), (0, 16.6, 0)])); u = np.hypot(*(a - b)); r = 3.4 * u; q0 = (int(a[0] - r), int(a[1] - r)); k = (2 * r) / (640 / 1.615)
def vue(X, Y): return q0[0] + (X - 4 * 400) * k, q0[1] + Y * k
print("arete haute du talon, plan X = -2.45")
for X, Y in ((1722, 236), (1740, 232), (1760, 225), (1790, 215), (1820, 212), (1850, 206), (1880, 200), (1900, 198)): print("  ", np.round(P.sur(*vue(X, Y), "X", -2.45), 2)[1:])
print("bas de jupe, plan X = -2.45")
for X, Y in ((1735, 292), (1780, 282), (1840, 265), (1900, 250)): print("  ", np.round(P.sur(*vue(X, Y), "X", -2.45), 2)[1:])
print("silhouette arriere, plan X = 0")
for X, Y in ((1664, 100), (1675, 150), (1688, 200), (1700, 250), (1712, 290)): print("  ", np.round(P.sur(*vue(X, Y), "X", 0), 2)[1:])
