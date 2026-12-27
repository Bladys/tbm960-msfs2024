import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from ajuste3 import *
import neuf1 as N
QN_ = PA._q2(); Ln = lambda *p: PA._l(QN_, *p)
def H(p): return np.array([p[0], p[1], -3.85 - p[2]])
obs = {"874": [(256.5, 972), (290, 969), (324, 966), (383, 961), (500, 955.8), (600, 951.5), (715, 946.7)], "906": [(380, 1040), (448, 1033), (517, 1027), (640, 1019.5), (760, 1012.5), (860, 1006)]}
for x0 in (18.3, 18.6, 18.9, 19.2):
    P = [H((x0, -3.3, 36.6)), H((18.5, -3.2, 38.5)), H((18.4, -2.6, 42)), H((18.4, -1.9, 46)), Ln(-.45, -3.6, 0)]
    Q_ = np.array([H2S(p[None])[0] for p in P]) if False else np.array(P)
    from recale import H2S as h2s
    P2 = np.array([[p[0], p[1], p[2]] for p in P])
    r = tend("n138 x0 %.1f" % x0, [(p[0], p[1], -3.85 - p[2]) for p in P2], obs, (0, -1), .05) if False else None
    # droite : A(x0, y, s) -> B, on ajuste y et s de A seulement
    from scipy.optimize import least_squares
    B = Ln(-.45, -3.6, 0)
    def f(u, det=False):
        A = np.array([x0, u[0], -3.85 - 36.4]); D = {}
        C = np.array([A + (B - A) * t + np.array([0, u[1], 0]) * 4 * t * (1 - t) for t in np.linspace(0, 1, 60)]); R = []
        for v, pts in obs.items():
            q = pix(v, H2S(C))[0]; r = []
            for t in pts: k = np.argmin(((q - t) ** 2).sum(1)); r.append((t - q[k])[1])
            R += r; D[v] = np.round(r, 1)
        return D if det else np.array(R)
    s = least_squares(f, [-3.4, 0]); print("x0 %.1f y %.2f fleche %.2f" % (x0, s.x[0], s.x[1]), f(s.x, True))
