import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from ajuste3 import *
import neuf1 as N, pieces_alentour as PA
from scipy.optimize import least_squares
obs = {"874": [(256.5, 972), (290, 968.5), (324, 965.5), (383, 960.5), (450, 957.6), (500, 955.5), (600, 951.5), (680, 947.5), (715, 946)], "906": [(362, 1041), (400, 1037.5), (448, 1033), (517, 1028), (620, 1017), (700, 1008.5), (800, 999.5), (860, 996), (900, 991.5), (960, 985.5), (1000, 977), (1020, 969), (1036, 959)]}
sg = np.array([36.0, 38.0, 40.0, 42.5, 45.0, 47.0, 48.5, 49.3, 49.9])
from scipy.interpolate import CubicSpline
def cour(y, x): t = np.linspace(sg[0], sg[-1], 400); return np.c_[CubicSpline(sg, x)(t), CubicSpline(sg, y)(t), -3.85 - t]
def essai(x, dit=False):
    def f(y, det=False):
        C = cour(y, x); R = []; D = {}
        for v, pts in obs.items():
            q = pix(v, H2S(C))[0]; r = [t[1] - np.interp(t[0], q[:, 0], q[:, 1]) for t in np.array(pts, float)]; R += r; D[v] = np.round(r, 1)
        return D if det else np.r_[np.array(R) / 5, .3 * np.diff(y, 2)]
    s = least_squares(f, np.linspace(-3.6, -1.2, len(sg))); return s, f(s.x, True)
for a, b in ((18.6, 18.6), (18.2, 18.2), (17.8, 17.8), (17.4, 17.4), (18.6, 17.8), (18.0, 18.6), (17.0, 17.0), (16, 16), (14, 14)):
    s, D = essai(np.interp(sg, [36, 49.9], [a, b])); print("x %.1f -> %.1f  cout %.1f" % (a, b, s.cost), "y", np.round(s.x, 2), D)
