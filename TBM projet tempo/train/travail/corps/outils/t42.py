# -*- coding: utf-8 -*-
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from trace import Photo
A, B = Photo("ydy4d3"), Photo("lksn93")
f = lambda V, n, x, L: print("%-28s" % n, " ".join("(Y %.2f, Z %.2f)" % tuple(V.sur(u, v, "X", x)[1:]) for u, v in L))
f(A, "valve F-HAHF, axe", -.1, [(712, 226), (722, 228), (733, 233), (739, 242), (741, 250)]); f(A, "  bord haut", -.1, [(720, 222), (735, 227), (745, 240)]); f(A, "  bord bas", -.1, [(720, 235), (731, 240), (735, 250)])
f(B, "valve 961", -.1, [(285, 398), (270, 400), (266, 408), (275, 418), (280, 412)])
f(A, "boulon bas du bras", .7, [(732, 197)]); f(A, "boulon haut", .7, [(750, 143)])
