import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
for a in np.arange(-119.6, -116.4, .15):
    o = []
    for y in (3.3, 1.5, -2, -6):
        try: p, n = pose_sur(f_bas, (17.0, y, a), (1.0, 0, 0)); o.append("x %.2f n %s" % (p[0], n.round(2)))
        except SystemExit: o.append("-")
    print("%.2f" % a, o)
