import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
L3 = [(5, 650), (50, 652), (100, 650), (200, 648), (300, 646)]                                   # limite clair / fonce, n330
for x in (22.0, 22.5, 22.9): print("n330 x", x, " ".join("(%.2f, %.2f)" % tuple(plan(p, x)[[2, 1]]) for p in L3))
L9 = [(415, 637), (435, 639), (455, 641), (480, 643), (510, 645), (540, 646), (570, 645), (597, 643)]          # t980
CB = [(0, 650), (50, 652), (100, 650), (200, 648), (300, 646), (400, 642)]
for p in L9: courbe("limite t980 %s" % (p,), p, CB)
x = np.arange(17, 26, .01)
for a in (-129, -128, -127, -126, -124, -122, -120): 
    y = float(Q.lim_face(a)) - .1; g = f_bas(np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1)); print("modele a", a, "lim", round(float(Q.lim_face(a)), 2), "x face sous la limite %.2f" % x[(g <= 0).argmax()], end=" | ")
