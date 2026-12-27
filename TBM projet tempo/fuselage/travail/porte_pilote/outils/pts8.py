import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
def vp(s, e=-1.0): q = au([s % TOUR], e)[0]; return K.point(q, float(Q.d_bride(s % TOUR)))[0]
for y, n in ((3.5, "d4"), (-1.0, "d5"), (-6.1, "d6"), (-10.0, "d7")): s = Q.s_avant(y); print(n, "s %.2f" % s, p330(vp(s)[None])[0].round(0))
for s in (116, 117, 118, 119, 120, .5, 1, 1.5, 2, 2.5, 3, 4): print("s", s, "H", vp(s).round(2), p330(vp(s)[None])[0].round(0))
