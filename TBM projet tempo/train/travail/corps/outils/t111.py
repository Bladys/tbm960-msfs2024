# -*- coding: utf-8 -*-
"""Lignes de la poche droite lues sur A, R et T : coordonnees a profondeur supposee."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym")
a, r, g, t = "A:-2.6,26.4,.6:1300:90", "R:-2.9,27.0,.9:1200:90", "R:2.9,27.0,.9:1200:90", "T:-2.9,28.3,1.4:1300:0"
def l(k, q, P, ax, v): return " ".join("(%s)" % ",".join("%.2f" % w for i, w in enumerate(S.sur(k, brut(q, *p), ax, v)) if i != "XYZ".index(ax)) for p in P)
for x in (-2.0, -2.6, -3.2): print("A, X", x, "ligne haute de la poche (Y,Z)", l("A", a, [(150,80),(200,65),(300,45),(400,35),(530,40)], "X", x), "| vallee sombre", l("A", a, [(280,100),(280,300),(270,500),(260,700),(240,900)], "X", x), "| flanc clair a droite", l("A", a, [(450,100),(450,300),(440,500),(400,700),(330,850)], "X", x), "| etiquette", l("A", a, [(110,380),(130,760)], "X", x))
for z in (0., .6, 1.2): print("R droite, Z", z, "haut de la poche (X,Y)", l("R", r, [(370,690),(450,650),(520,690),(600,740)], "Z", z), "| triangle bas", l("R", r, [(380,730),(570,745),(590,790),(540,850),(430,800)], "Z", z), "| arete goussets int.", l("R", r, [(330,360),(400,300),(500,240),(600,200),(700,130)], "Z", z), "| gouttiere claire", l("R", r, [(700,430),(640,560),(600,700)], "Z", z))
for z in (0., .6, 1.2): print("R gauche, Z", z, "bas de poche", l("R", g, [(230,755),(300,765),(400,765),(500,755)], "Z", z), "| mur du col", l("R", g, [(300,180),(230,400),(185,550),(180,700)], "Z", z), "| flanc droit de la zone sombre", l("R", g, [(440,0),(440,200),(445,400),(470,600),(500,700)], "Z", z))
for y in (26., 27., 28.): print("T droite, Y", y, "zone sombre pres du col", l("T", t, [(720,60),(730,200),(690,400),(650,470)], "Y", y), "| bord clair le long de l'arete", l("T", t, [(700,40),(600,150),(500,250),(430,310)], "Y", y))
