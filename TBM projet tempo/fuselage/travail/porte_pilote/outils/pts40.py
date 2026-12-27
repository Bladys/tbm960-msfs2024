import io, contextlib, sys, math
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
from scipy.optimize import least_squares
montre("PULL limite ext", _980=(448.8, 642.5), _330=(39, 656)); montre("PULL limite int", _980=(448, 654.5), _330=(35, 684)); montre("PULL bout ext", _980=(466.8, 672), _330=(120, 706)); montre("PULL bout int", _980=(459.5, 679), _330=(97, 722))
CB = [(0, 652), (40, 654), (60, 656), (80, 665), (100, 682), (120, 705)]
for p in ((455, 646), (459, 652), (463, 658), (466, 666)): courbe("PULL ext t980 %s" % (p,), p, CB)
CI = [(35, 684), (60, 692), (80, 707), (97, 722)]
for p in ((450, 657), (454, 662), (457.5, 669), (459, 676)): courbe("PULL int t980 %s" % (p,), p, CI)
E = [(-127.21,9.18),(-126.79,9.05),(-126.39,8.77),(-126.02,8.31),(-125.68,7.72)]; I_ = [(-127.43,8.54),(-126.92,8.26),(-126.54,7.84),(-126.23,7.44)]
def fit(E, I_):
    E, I_ = np.array(E), np.array(I_); f = lambda v: np.r_[np.hypot(E[:, 0] - v[0], E[:, 1] - v[1]) - v[2], np.hypot(I_[:, 0] - v[0], I_[:, 1] - v[1]) - v[3]]; r = least_squares(f, [-127.6, 7.0, 2.0, 1.4]); return r.x.round(2), np.abs(f(r.x)).max().round(3)
print("concentriques", fit(E, I_))
