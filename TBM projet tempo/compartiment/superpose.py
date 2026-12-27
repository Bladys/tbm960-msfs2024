import sys, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); sys.path.insert(0, os.path.join(D, "..", "fuselage", "pointage"))
import numpy as np, lignes as LI, calque as CQ
from PIL import Image
C = dict(porte_av="#ff2020", porte_ar="#ff2020", porte_bas="#ffe000", charniere="#00e0ff", joint_ar="#40ff40", joint_av="#40ff40", cone="#ff40ff", decoupe="#ff8000")
for ph, c, cadre, g in (("n330kt", 1, (800, 1780, 1900, 1150), 1.3), ("fhahf554", 1, (430, 960, 660, 400), 1.2), ("n961pg", -1, (4150, 1740, 1230, 720), 1.2), ("n960dh", 1, (620, 1120, 760, 460), 1.3), ("fhahf651", 1, (500, 1010, 700, 420), 1.2)):
    L = LI.courbes(c); CQ.calque(ph, [(X, C[n]) for n, X in L.items()], cadre, os.path.join(D, "s_%s.jpg" % ph), taille=1900, gamma=g, ep=1); CQ.calque(ph, [], cadre, os.path.join(D, "n_%s.jpg" % ph), taille=1900, gamma=g)
