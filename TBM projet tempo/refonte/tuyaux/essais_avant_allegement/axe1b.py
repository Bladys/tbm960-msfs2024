from redresse import *
import mire
from scipy.optimize import least_squares
M = np.load("m1.npy") if __name__ == "__main__" else np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "m1.npy")); X, Y, N = M[:3, 0], M[:3, 1], M[:3, 2]
if __name__ == "__main__":
    OB = []
    for v in ("906", "874"):
        for t in (-3.5, -3.0, -2.5, -2.0, 1.6, 2.4, 3.2, 3.9): OB.append((v, t, pix(v, H2S((PA.C1 + PA.D1 * t)[None]))[0][0]))
    # tubes lus sur 873 et 865g : milieux de colliers
    def droite_(p, d, v, q): a, b = pix(v, H2S(np.array([p - d * 4, p + d * 4])))[0]; u = (b - a) / np.linalg.norm(b - a); return (u[0] * (q - a)[1] - u[1] * (q - a)[0]) / 60
    def f(x, det=False):
        p = M[:3, 3] + Y * x[0] + N * x[1]; d = norme(X + Y * x[2] + N * x[3]); r = np.array([droite_(p, d, v, q) for v, t, q in OB]); return (r, p, d) if det else np.r_[r, .02 * (x[1] - .37), .05 * x[2:]]
    for nom, g_ in (("sens fixe", lambda x: np.r_[x, 0, 0]), ("sens libre", lambda x: x)):
        n = 2 if nom == "sens fixe" else 4; s = least_squares(lambda x: f(g_(x)), np.r_[.32, .37, 0, 0][:n]); r, p, d = f(g_(s.x), True); print(nom, np.round(s.x, 3), "restes", np.round(r, 2)); print("   point", np.round(H2S(p[None])[0], 3), "sens", np.round(d, 3))
        for v in ("906", "874"):                                                      # correspondance des abscisses ancienne -> nouvelle (bord proche R)
            print("   ", v, [(t, round(float(min(np.arange(-6, 6, .01), key=lambda u: np.linalg.norm(pix(v, H2S((p + d * u)[None]))[0][0] - q))), 2)) for w, t, q in OB if w == v])
