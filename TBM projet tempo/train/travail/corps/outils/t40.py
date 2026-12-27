# -*- coding: utf-8 -*-
"""Hauteurs relatives index / butees / bord de jupe / patte du collier, sur les vues de cote et sur la photo de face avec les deux cameras."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo, K
from t39 import face, J
B = Photo("lksn93"); A = Photo("ydy4d3")
def f(V, n, x, L): print("  %-34s X %.2f :" % (n, x), " ".join("(Y %.2f, Z %.2f)" % tuple(V.sur(u, v, "X", x)[1:]) for u, v in L))
print("961 (droite)"); f(B, "index : dessus", 0, [(482, 362), (495, 361), (505, 365)]); f(B, "index : face avant", 0, [(508, 375), (510, 390)]); f(B, "axe haut du compas", -1.86, [(487, 443)]); f(B, "vis de corne", -2.28, [(448, 395)]); f(B, "bord de jupe", -2.4, [(400, 416)]); f(B, "bas de la fente", -1.44, [(400, 428)])
print("F-HAHF (gauche)"); f(A, "index : dessus", 0, [(508, 187)]); f(A, "index : face", 0, [(498, 200)]); f(A, "axe haut du compas", 1.86, [(512, 268)]); f(A, "vis de corne", 2.28, [(532, 212)]); f(A, "bord de jupe", 2.62, [(600, 246)]); f(A, "bas de la fente", 1.44, [(600, 258)])
for n, j in (("aopa", None), ("face", J)):
    P, Q = face("6prd11", j), face("7b222a", j); print(n)
    print("   index dessus (Z 2.95)", P.sur(557, 62, "Z", 2.95)[:2].round(2), Q.sur(588, 662, "Z", 2.95)[:2].round(2))
    print("   butees : dessus (Z 2.60)", P.sur(236, 154, "Z", 2.60)[:2].round(2), P.sur(848, 143, "Z", 2.60)[:2].round(2), " dessous", P.sur(236, 250, "Z", 2.6)[:2].round(2), P.sur(848, 240, "Z", 2.6)[:2].round(2))
    print("   vis (Z 2.07)", P.sur(928, 224, "Z", 2.07)[:2].round(2), " dessous de corne (Z 2.35)", P.sur(200, 264, "Z", 2.35)[:2].round(2), P.sur(890, 257, "Z", 2.35)[:2].round(2))
    print("   axe haut du compas (Z 2.15)", P.sur(219, 465, "Z", 2.15)[:2].round(2), P.sur(899, 463, "Z", 2.15)[:2].round(2))
    print("   nervure : bas (Z 2.92)", Q.sur(588, 545, "Z", 2.92)[:2].round(2), "boulon bas (Z 2.6)", Q.sur(500, 512, "Z", 2.6)[:2].round(2), "boulon haut", Q.sur(500, 308, "Z", 2.6)[:2].round(2))
print("K : axe haut du compas", K.COMPAS_HAUT_T, " nervure", K.NERVURE_PHARE)
