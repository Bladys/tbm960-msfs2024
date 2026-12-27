# -*- coding: utf-8 -*-
"""Contour du bras a galet dans le repere de l'oeil, et plans du retour lateral."""
import sys, os, math; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.dont_write_bytecode = True
import numpy as np, cotes_train as K
YG, ZG = K.GALET_T[1:]; e = np.array([-.522, .853]); h = np.array([.853, .522])           # z et y de l'oeil, dans le plan (Y, Z)
C = [(18.16, -2.21), (17.93, -2.14), (16.43, -2.16), (15.88, -2.44), (16.03, -2.94), (15.97, -3.27), (15.80, -3.53), (15.09, -3.98), (14.49, -4.25), (13.93, -4.58), (13.84, -4.81), (14.13, -5.29), (14.33, -5.35), (15.18, -5.01), (15.52, -4.94), (18.17, -3.51), (18.30, -3.13), (18.30, -2.50)]
print("oeil", YG, ZG)
for y, z in C: d = np.array([y - YG, z - ZG]); print("(%.2f, %.2f) -> haut %.3f  avant %.3f" % (y, z, d @ h, d @ e))
for n, p, k in (("avant", (.498, .49), (.125, 1)), ("arriere", (-.21, -.362), (-.17, -1)), ("bas av", (-.25, .425), (-.707, .707)), ("bas ar", (-.29, -.28), (-.707, -.707))): print("plan", n, p, k)
