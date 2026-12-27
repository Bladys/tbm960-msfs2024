# -*- coding: utf-8 -*-
"""dos.py -- ens.blend vue x0:y0:x1:y1:W PIECE : detail des rayons qui voient PIECE de dos"""
import sys
exec(compile(open(r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits/perce.py", encoding="utf-8").read().split("for t in [t for t in Q.get")[0].replace("Q = dict(a.split(\"=\", 1) for a in A[1:]);", "Q = {};"), "perce", "exec"))
v = A[1]; x0, y0, x1, y1, W = map(float, A[2].split(":")); P = A[3]; C, x, y, z, f = camera(v); n = 0
for py in np.arange(y0, y1, 3.0):
    for px in np.arange(x0, x1, 3.0):
        d = (x * ((px + .5) / W - .5) * 36 / f - y * ((py + .5) / W - .4) * 36 / f - z).normalized(); L = suit(C, d)
        if L and any(a == P and not c for a, b, c, h in L):
            n += 1
            if n % 6 == 1: print((round(float(px)), round(float(py))), [(a, b, "av" if c else "DOS", tuple(round(float(q), 2) for q in h)) for a, b, c, h in L])
print("total", n)
