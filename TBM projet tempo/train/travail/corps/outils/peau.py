# -*- coding: utf-8 -*-
"""Peau arriere (premier contact en avancant suivant +Z) : peau.py -- module.py "y1,y2,..." "x0,x1,pas" """
import sys, importlib.util; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
A = sys.argv[sys.argv.index("--") + 1:]; sp = importlib.util.spec_from_file_location("ce", A[0]); C = importlib.util.module_from_spec(sp); sp.loader.exec_module(C); np = C.np
f = C.champ_corps(); Y = [float(v) for v in A[1].split(",")]; a, b, p = (float(v) for v in A[2].split(",")); X = np.arange(a, b + p / 2 * np.sign(p), p); T = np.arange(-2.6, 2.2, .01)
print("PEAU   x " + " ".join("%6.2f" % x for x in X))
for y in Y:
    G = np.stack(np.meshgrid(X, [y], T, indexing="ij"), -1).reshape(-1, 3); D = f(G).reshape(len(X), len(T)); Z = []
    for d in D:
        i = np.argmax(d < 0); Z.append(np.nan if d.min() > 0 or i == 0 else T[i - 1] + .01 * d[i - 1] / (d[i - 1] - d[i]))
    print("PEAU %5.2f " % y + " ".join("%6.3f" % z for z in Z))
