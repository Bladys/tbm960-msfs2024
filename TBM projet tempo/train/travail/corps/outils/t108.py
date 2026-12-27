# -*- coding: utf-8 -*-
"""Poche derriere les goussets : croisement du rebord lu sur R (de dos) et sur T (de dessus)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sept as S
from t71 import brut
np.set_printoptions(precision=2, suppress=True); S.CAMS = S.charge("sym")
rd, rg, td, tg = "R:-2.9,27.3,.9:1000:90", "R:2.9,27.3,.9:1000:90", "T:-2.9,28.3,1.7:1300:0", "T:2.7,28.4,1.3:1500:0"
for k in "FRTAB":
    C, d = S.rayon(k, (640, 480)) if k in S.CAMS else (None, None); print(k, "camera", C, "axe", d)
def l(k, q, P, ax, v): return " ".join("(%s)" % ",".join("%.2f" % w for i, w in enumerate(S.sur(k, brut(q, *p), ax, v)) if i != "XYZ".index(ax)) for p in P)
P = [(130,700),(250,735),(400,745),(500,745),(600,730)]; Q = [(150,800),(300,798),(400,803),(500,820),(700,880)]
for z in (.6, 1.0, 1.5, 2.1): print("R gauche, bord bas de la poche, Z", z, l("R", rg, P, "Z", z), "| silhouette", l("R", rg, Q, "Z", z))
P = [(370,690),(430,700),(520,690),(620,705),(650,760)]; Q = [(200,755),(300,795),(400,850),(480,900),(530,960)]
for z in (.6, 1.0, 1.5, 2.1): print("R droite, bord bas de la poche, Z", z, l("R", rd, P, "Z", z), "| silhouette", l("R", rd, Q, "Z", z))
C = [(365,205),(380,330),(420,400),(470,470),(510,520),(640,545)]
for y in (28.75, 28.3, 28.0): print("T gauche, arriere de la bride, Y", y, l("T", tg, C, "Y", y))
print("T gauche, bord de la poche (blanc) Y 28.3", l("T", tg, [(395,100),(400,250),(440,350),(500,440),(560,490),(650,520),(740,520)], "Y", 28.3), " fond Y 27.5", l("T", tg, [(410,100),(420,250),(470,360),(520,440),(600,500),(700,510)], "Y", 27.5))
