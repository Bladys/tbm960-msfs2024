# -*- coding: utf-8 -*-
"""Lit le champ de la fonderie le long de segments, pour trouver les sauts : champ.py -- module.py "x,y,z>x,y,z:n" ..."""
import sys, importlib.util
sys.dont_write_bytecode = True; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0, SRC)
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; sp = importlib.util.spec_from_file_location("ce", A[0]); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C); f = C.champ_corps(perce=False)
for q in A[1:]:
    s, n = q.split(":"); a, b = (np.array([float(v) for v in t.split(",")]) for t in s.split(">")); t = np.linspace(0, 1, int(n))[:, None]; P = a + (b - a) * t; d = f(P); g = C.fd.gradient(f, P); pas = np.linalg.norm(b - a) / (int(n) - 1); saut = np.abs(np.diff(d)) / pas
    print("CHAMP", q, "pente max %.1f" % saut.max(), "en", np.round(P[saut.argmax()], 3))
    for k in range(int(n)): print("CHAMP  ", np.round(P[k], 3), "d %.4f" % d[k], "n", np.round(g[k], 2))
