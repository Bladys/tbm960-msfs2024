# -*- coding: utf-8 -*-
"""Rayons du champ de la fonderie aux memes angles et hauteurs que les mesures : sonde.py (dans Blender)."""
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, time, pieces_train_corps as C, fonte as fd
f = C.champ_corps(perce=False)
def ray(t, y, a=1.5, b=3.6):
    S = np.arange(a, b, .01); r = np.radians(t); P = np.stack([np.sin(r) * S, np.full(len(S), y), np.cos(r) * S], 1); d = f(P); k = np.argmax(d > 0); return np.nan if k == 0 else S[k - 1] - d[k - 1] / (d[k] - d[k - 1]) * .01
print("SONDE angle ; hauteur : modele / mesure fonderie")
M = {30: ((16.2, 2.14), (16.0, 2.18), (15.85, 2.25), (15.5, 2.50)), 17: ((15.7, 2.42), (15.55, 2.53), (15.45, 2.59), (15.3, 2.61)), -88: ((17.6, 1.91), (17.32, 2.0), (17.07, 2.07), (16.02, 2.08), (15.84, 2.12), (15.7, 2.18), (15.49, 2.28), (15.31, 2.39), (15.1, 2.44), (14.93, 2.49), (14.7, 2.54)), 172: ((15.1, 2.39), (14.6, 2.39)), -30: ((17.0, 2.1), (16.4, 2.1)), -45: ((17.0, 2.1), (16.4, 2.1)), -60: ((17.0, 2.1), (16.4, 2.1))}
for t, L in M.items(): print("SONDE %5d " % t, "  ".join("%.2f: %.2f/%.2f" % (y, ray(t, y), m) for y, m in L))
def px(y, z, s, a=1.2, b=3.4):
    S = np.arange(a, b, .01); P = np.stack([s * S, np.full(len(S), y), np.full(len(S), z)], 1); d = f(P); k = np.argmax(d > 0); return np.nan if k == 0 else S[k - 1] - d[k - 1] / (d[k] - d[k - 1]) * .01
print("SONDE flanc gauche X(Y) a Z .05 : 960 1.98@17.41 2.08@17.27 2.14@17.05 2.19@16.82 2.22@16.77 ->", ["%.2f" % px(y, .05, 1) for y in (18.5, 17.6, 17.41, 17.27, 17.05, 16.82, 16.77, 16.6, 16.4, 15.5)])
print("SONDE flanc droit X(Y) a Z .05 : 960 1.94@17.61 2.00@17.39 2.03@<17.13 ->", ["%.2f" % px(y, .05, -1) for y in (18.5, 17.61, 17.39, 17.13, 16.5, 16.0, 15.5, 15.2, 14.8)])
def pz(x, y, s, a=1.2, b=3.4):
    S = np.arange(a, b, .01); P = np.stack([np.full(len(S), x), np.full(len(S), y), s * S], 1); d = f(P); k = len(d) - 1 - np.argmax(d[::-1] < 0); return S[k] - d[k] / (d[k + 1] - d[k]) * .01
print("SONDE nervure Z(Y) x=0   ", ["%.2f:%.2f" % (y, pz(0, y, 1)) for y in (18.7, 18.5, 18.3, 17, 16.4, 16.2, 16.1, 16.05, 15.95, 15.85, 15.75, 15.6, 15.5, 15.3, 15.1, 14.8)])
print("SONDE embase Z(Y) x=-.30 ", ["%.2f:%.2f" % (y, pz(-.30, y, 1)) for y in (18.7, 18.5, 18.3, 17, 16.4, 16.2, 16.1, 16.05, 15.95, 15.85, 15.75, 15.6, 15.5, 15.3, 15.1, 14.8)])
print("SONDE valve Z(Y) x=0     ", ["%.2f:%.2f" % (y, pz(0, y, -1)) for y in (18.7, 18.5, 18.3, 17, 16.2, 16.1, 16.0, 15.9, 15.7, 15.5, 15.3, 15.2, 15.1, 15.0, 14.8)])
print("SONDE selle Z(X) sous l'axe Y 21.2 :", ["%.2f:%.2f" % (x, pz(x, 21.2, 1, 1.0, 4)) for x in (-1.6, -1.4, -1.2, -1.0, -.8, -.4, 0, .2, .4, .6)])
print("SONDE selle Z(X) a l'axe Y 21.95 :", ["%.2f:%.2f" % (x, pz(x, 21.95, 1, 1.0, 4)) for x in (-1.6, -1.4, -1.2, -1.0, -.8, -.4, 0, .2, .4, .6)])
