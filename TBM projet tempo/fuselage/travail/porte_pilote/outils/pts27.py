import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
for px in ((272, 1487), (350, 1477), (470, 1460), (520, 1445), (545, 1435)):
    for x in (22.6, 23.0): P = plan(px, x); print("bas panneau", px, P.round(2), info(P))
for px in ((272, 1487), (350, 1477), (470, 1460), (520, 1445)): pr("  bas du chant (ligne noire)", (px[0], px[1] + 8), lambda s: float(Q.d_bride(s)))
print("modele : d_tube, d_bride, ch :", [(s, round(float(Q.d_tube(s)), 2), round(float(Q.d_bride(s)), 2)) for s in (1, 3, 5, 7, 9, 11, 13, 15, 101, 103, 104, 105, 107, 110, 115, 117, 118, 119, 120)])
