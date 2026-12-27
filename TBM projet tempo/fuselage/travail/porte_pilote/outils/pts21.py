import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts20 import *
print("ou est mon modele : bords actuels vus par les deux cameras")
for y in (-1, -3, -5, -7, -9):
    x = np.arange(17.0, 26.0, .01)
    for a in (-117.6, -118.2, -119, -121, -124, -125.5, -127):
        f = f_bas(np.stack([x, np.full(len(x), float(y)), np.full(len(x), a)], 1)); k = np.where(f < 0)[0]; print("y %5.1f a %7.1f x %s" % (y, a, "%.2f" % x[k[0]] if len(k) else "-"), end=" | ")
    print()
