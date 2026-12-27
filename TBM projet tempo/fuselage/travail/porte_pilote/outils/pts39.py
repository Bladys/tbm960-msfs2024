import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
from scipy.optimize import least_squares
def cercle(P): P = np.array(P); f = lambda v: np.hypot(P[:, 0] - v[0], P[:, 1] - v[1]) - v[2]; r = least_squares(f, [P[:, 0].mean(), P[:, 1].min(), 1.5]); return r.x, np.abs(f(r.x)).max()
pl = lambda L, x=23.52: [tuple(plan(p, x)[[2, 1]]) for p in L]
pe, pi_ = pl([(40, 654), (60, 656), (80, 665), (100, 682), (120, 705)]), pl([(35, 684), (60, 692), (80, 707), (97, 722)])
he, hi = pl([(97, 770), (105, 740), (120, 716), (135, 703), (172, 691), (200, 697), (225, 718), (240, 745), (247, 765)]), pl([(124, 770), (133, 750), (148, 733), (172, 725), (195, 733), (210, 750), (217, 768)])
for n, P in (("PULL ext", pe), ("PULL int", pi_), ("HOLD ext", he), ("HOLD int", hi)): c, e = cercle(P); print(n, "centre (%.2f, %.2f) r %.2f ecart max %.2f" % (*c, e), [tuple(round(v, 2) for v in p) for p in P])
c = (-124.80, 6.2); print("HOLD limite", [(round(math.hypot(p[0] - c[0], p[1] - c[1]), 2), round(math.degrees(math.atan2(p[1] - c[1], p[0] - c[0])))) for p in pl([(133, 706), (147, 732), (97, 772), (124, 776), (217, 770), (246, 768)])])
c = (-127.6, 7.0); print("PULL limite et bout", pl([(38, 656), (35, 684), (120, 705), (97, 722)]))
