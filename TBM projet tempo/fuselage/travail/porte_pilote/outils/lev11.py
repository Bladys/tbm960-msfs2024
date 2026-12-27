import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *
def xs(y, a, f):
    x = np.arange(19.5, 25.5, .01); v = f(np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1)); i = np.nonzero(v <= 0)[0]; return x[i[0]] if len(i) else np.nan
print("y : x de la face claire (ou foncee) pour a = -133.3 -132.9 -132.64 -132.3 -131.9 ; paroi")
Q.TROUS_BAS.clear(); Q.TROUS_HAUT.clear()
for y in np.arange(8.6, 12.9, .2):
    print("%.1f" % y, ["%.2f/%.2f" % (xs(y, a, Q.f_haut), xs(y, a, Q.f_bas)) for a in (-133.3, -132.9, -132.64, -132.3, -131.9)])
