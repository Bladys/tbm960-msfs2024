import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from lev3 import *
for y in (6.0, 8.0, 9.5, 10.2, 10.65, 11.0, 11.4, 11.6, 11.9, 12.1):
    x = np.arange(21, 26.5, .01); o = []
    for a in (-133.0, -132.4, -131.8):
        P = np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1); r = REL(P); g = lambda v: x[np.abs(r[2] - v).argmin()]; i = np.abs(r[2] - r[10]).argmin(); o.append("a %.1f: D %.2f x %.2f w %.2f | d-2.76 x %.2f | d-2.6 x %.2f" % (a, r[10][i], x[i], r[4][i], g(-2.76), g(-2.6)))
    print(y, " || ".join(o))
