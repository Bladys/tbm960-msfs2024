# -*- coding: utf-8 -*-
"""Peau d'une joue : pour chaque Z, X de la surface trouve en venant de X0 vers X1, et normale : coupe_x.py -- module.py y x0 x1 z0 z1 n"""
import sys, importlib.util
sys.dont_write_bytecode = True; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0, SRC)
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; sp = importlib.util.spec_from_file_location("ce", A[0]); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C); f = C.champ_corps(perce=False); y, x0, x1, z0, z1 = (float(v) for v in A[1:6]); n = int(A[6])
for z in np.linspace(z0, z1, n):
    X = np.linspace(x0, x1, 241); d = f(np.stack([X, 0 * X + y, 0 * X + z], 1)); k = np.nonzero(d < 0)[0]
    if not len(k): print("PEAU z %.3f : rien" % z); continue
    a, b = X[max(k[0] - 1, 0)], X[k[0]]
    for _ in range(30): m = (a + b) / 2; a, b = (a, m) if f(np.array([[m, y, z]]))[0] < 0 else (m, b)
    g = C.fd.gradient(f, np.array([[a, y, z]]), .002)[0]; print("PEAU z %.3f x %.4f n" % (z, a), np.round(g, 3), "angle %.1f" % np.degrees(np.arctan2(g[2], abs(g[0]))))
