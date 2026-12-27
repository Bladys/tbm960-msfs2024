import io, contextlib, sys, time
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
z = lambda x, y: (x / 3 - 71.09, y / 3 + 39.69)
for n, px in (("pied 87", z(644, 262)), ("pied 89", z(870, 347)), ("pied 90.5", z(1075, 427)), ("pied 91.7", z(1240, 495)), ("fente g", z(855, 460)), ("fente milieu", z(1010, 522)), ("fente d", z(1160, 585)), ("voyant", z(858, 727))):
    print(n, np.round(px, 1), end="  "); o, r = ray2("330", np.array(px, float))
    t = np.arange(100, 200, .01); P = o + t[:, None] * r; R = REL(P)
    for d in (-.73, -1.5, -2.0, -2.3, -2.8, -3.3): i = np.abs(R[2] - d).argmin(); print("d %.2f: s %.2f e %.2f |" % (d, s_ex(P[i]), R[3][i]), end=" ")
    print()
