# -*- coding: utf-8 -*-
"""Contour des faces de bout des bras (B a gauche, A a droite), ramene au centre de l'alesage."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from scipy.optimize import least_squares
from t71 import brut
np.set_printoptions(precision=3, suppress=True); b = "B:5.95,27.7,1.95:900:-90"; a = "A:-5.95,27.7,1.95:1000:90"
def cercle(P):
    r = least_squares(lambda q: np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) - q[2], [P[:, 0].mean(), P[:, 1].mean(), .5]); return r.x, np.abs(r.fun).max()
CB = [(590,125),(620,128),(650,150),(690,180),(740,210),(790,245),(830,290),(860,350),(880,420),(893,500),(893,580),(880,640),(855,700),(820,755),(785,805),(755,865),(745,910),(730,945),(700,970),(660,980),(620,975),(590,960),(560,945),(520,935),(470,930),(430,915),(390,890),(350,865),(305,815),(270,750),(245,680),(235,600),(237,520),(255,440),(285,360),(330,300),(390,245),(440,210),(470,185),(500,150),(540,132),(565,126)]
AB = [(362,570),(375,480),(410,420),(470,378),(640,385),(700,430),(735,490),(752,560),(745,630),(720,690),(690,735),(640,770),(570,787),(500,782),(440,745),(395,690),(370,625)]
CA = [(460,125),(530,128),(600,140),(680,178),(750,235),(810,305),(850,380),(878,470),(886,560),(882,640),(865,720),(835,790),(790,860),(740,920),(350,128),(280,152),(210,190),(150,240),(100,305),(65,380),(45,460),(42,560),(50,650),(75,740),(110,810),(155,880),(215,950)]
AA = [(268,570),(280,500),(310,440),(360,395),(420,372),(500,372),(560,395),(610,440),(645,500),(662,570),(655,640),(630,700),(590,745),(540,780),(480,793),(420,780),(360,745),(310,690),(280,640)]
S.CAMS = S.charge("sym")
for k, q, C, A, X in (("B", b, CB, AB, 5.95), ("A", a, CA, AA, -5.95)):
    P = np.array([S.sur(k, brut(q, *p), "X", X)[1:] for p in A]); c, e = cercle(P); print(k, "alesage centre (Y, Z) %.3f %.3f rayon %.3f ecart %.3f" % (*c, e))
    D = np.array([S.sur(k, brut(q, *p), "X", X)[1:] for p in C]) - c[:2]; th = np.degrees(np.arctan2(D[:, 1], D[:, 0])); r = np.hypot(*D.T)
    if k == "A": cc, ee = cercle(D); print("   disque centre %.3f %.3f rayon %.3f ecart %.3f" % (*cc, ee))
    print("   contour (dY, dZ) autour de l'alesage :", " ".join("(%.2f,%.2f)" % tuple(v) for v in D)); print("   angle depuis le haut vers l'avant : rayon", " ".join("%.0f:%.2f" % v for v in zip(th, r)))
