# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo
A = Photo("ydy4d3"); print("oeil", A.rayon(600, 200)[0].round(1))
def f(n, x, L): print("%-34s X %.2f :" % (n, x), " ".join("(Y %.2f, Z %.2f)" % tuple(A.sur(u, v, "X", x)[1:]) for u, v in L))
f("bord bas (haut de la ligne sombre)", 2.62, [(560, 236), (600, 246), (640, 256)]); f("bord bas (bas de la ligne)", 2.62, [(560, 246), (600, 258), (640, 268)])
f("bord bas arriere", 2.0, [(660, 262), (680, 262), (698, 262)])
f("dessus de boite (haut ombre)", 2.62, [(605, 158), (640, 166)]); f("dessus de boite (bas ombre)", 2.62, [(605, 170), (640, 176)])
f("bord arriere de boite", 2.62, [(657, 182), (650, 210), (643, 240)])
f("bord avant de boite", 2.62, [(585, 170), (584, 200)]); f("bas de la zone sombre", 2.3, [(550, 207), (580, 209)])
f("tache sur la corne", 2.28, [(532, 205), (532, 212), (532, 220)])
f("silhouette avant de jupe", 0.0, [(540, 160), (541, 180)]); f("silhouette arriere", 0.0, [(702, 262), (710, 235), (718, 200)])
f("bout blanc de bas de nervure", 0.0, [(540, 140)])
B = Photo("lksn93"); print("oeil", B.rayon(600, 200)[0].round(1))
