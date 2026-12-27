# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo
B = Photo("lksn93")
def f(n, x, L): print("%-34s X %.2f :" % (n, x), " ".join("(Y %.2f, Z %.2f)" % tuple(B.sur(u, v, "X", x)[1:]) for u, v in L))
f("bord bas (haut de la ligne sombre)", -2.45, [(350, 431), (400, 416), (450, 404)]); f("bord bas (bas de la ligne)", -2.45, [(350, 442), (400, 428), (450, 414)])
f("bord bas arriere", -2.0, [(320, 440), (330, 440)])
f("vis de corne", -2.28, [(440, 396), (448, 395), (458, 395)])
f("ligne au-dessus du bord", -2.45, [(340, 416), (380, 406), (400, 402)]); f("bas de la zone claire", -2.45, [(350, 392), (400, 380), (440, 372)])
f("butee : tache", -1.9, [(468, 390), (476, 390)]); f("face avant de l'index", 0, [(500, 375), (512, 400)])
f("boulon de nervure", -.21, [(462, 318)])
f("boulons du bras", -.72, [(256, 312), (272, 372)])
f("silhouette arriere", 0.0, [(300, 420), (293, 390), (288, 350)])
f("silhouette avant", 0.0, [(484, 320), (474, 350)])
