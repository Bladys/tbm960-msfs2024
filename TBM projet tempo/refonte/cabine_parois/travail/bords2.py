import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from bords_panneau import *
XB = lambda a: np.interp(a, [-262, -231, -217, -200, -184, -170], [8.0, 8.4, 9.0, 9.25, 9.42, 9.42])
L["04", 1] = [(320, 85), (334, 95), (365, 114), (381, 122)] ; L["04", -1] = [(708, 0), (606, 46), (541, 82.5), (514, 98), (498, 109)]
L["04", 1] = [(175, 0), (240, 38), (316, 75), (333, 83.5), (362, 102), (381, 111.7)]
def y_a(ph, s, A, x):
    T_ = trace(ph, s, A); i = np.argsort(s * T_[:, 0]); X, Y = s * T_[i, 0], T_[i, 1]
    if x < X[0] or x > X[-1]:                                       # prolonge d'un segment
        j = (0, 1) if x < X[0] else (-2, -1); k = (Y[j[1]] - Y[j[0]]) / (X[j[1]] - X[j[0]]); y = Y[j[0]] + k * (x - X[j[0]]); return "(%.2f)" % y
    return " %.2f " % np.interp(x, X, Y)
print("a      x     01g   01d   02g   02d   04g   04d   05g   05d")
for A in (-171, -176, -184, -192, -200, -208, -217, -224, -231, -238): x = float(XB(A)); print(A, "%.2f" % x, *[y_a(ph, s, A, x) for ph in ("01", "02", "04", "05") for s in (1, -1)])
