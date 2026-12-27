# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rayons as R
def cercle(P):
    P = np.array(P); A = np.c_[2 * P, np.ones(len(P))]; s = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]; return s[0], s[1], np.sqrt(s[2] + s[0] ** 2 + s[1] ** 2)
ext = [(440, 775), (470, 784), (500, 792), (550, 803), (600, 810), (630, 812), (680, 809), (720, 803), (760, 791), (800, 777), (830, 762), (860, 745)]
bord = [(420, 726), (450, 748), (480, 765), (520, 780), (560, 790), (600, 797), (640, 799), (690, 796), (740, 785), (790, 767), (830, 745), (870, 715)]
levre = [(430, 712), (460, 730), (500, 751), (550, 767), (600, 776), (640, 776), (700, 768), (750, 752), (800, 727), (850, 690)]
print("angle vu, profondeur : une levre a Y donne")
for y in (14.4, 14.5):
    for n, L in (("exterieur", ext), ("bouche", bord), ("levre noire", levre)):
        P = [R.sur_y("D", *p, y)[[0, 2]] for p in L]; print("Y", y, n, "cercle centre (%.2f, %.2f) r %.3f" % cercle(P), " ".join("(%.2f,%.2f r%.2f)" % (*q, np.hypot(*q)) for q in P))
# contour complet de la bouche : tour entier
