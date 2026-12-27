"""Axes separes : bulbe et venturi ; cylindre avant ; sept vues."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from axe2 import *
G2 = {k: list(v) for k, v in G.items()}
G2["854"] = [(-7.2, 1.06, -1.1), (.5, 1.09, -1.19), (1.0, 1.07, -1.19), (3.6, .49, -.63), (4.2, .48, -.62), (5.0, .52, -.65)]
G2["865g"] = [(-7.4, .81, -1.11), (-6.9, .81, -1.11), (.5, 1.21, -1.11), (1.0, 1.14, -1.05), (3.6, .51, -.57), (4.2, .51, -.575), (5.0, .52, -.59), (5.8, .54, -.6)]
G2["876"] = [(-6.7, .83, -1.08), (-6.3, .84, -1.08), (.5, 1.16, -1.14), (1.0, 1.10, -1.14), (3.6, .49, -.60), (4.2, .49, -.61), (5.0, .49, -.63), (5.8, .52, -.65)]
def ax(sel, nom, fixe=None):
    M = []; D = []
    for v, L in G2.items():
        for t, h, b in bords(v, Cn, Zn, [q for q in L if sel(q[0])]):
            if h == h and b == b: M.append((v, t, bandepix(v, Cn, Zn, t, (h + b) / 2))); D.append((h - b) / 2)
    def P_(x): return Cn + Q0[:3, 0] * x[0] + Q0[:3, 1] * x[1], norme(Zn + Q0[:3, 0] * x[2] + Q0[:3, 1] * x[3])
    def f(x):
        P, d = P_(x); r = []
        for v, t, q in M: a, b = pix(v, H2S(np.array([P - d * 9, P + d * 9])))[0]; u = (b - a) / np.linalg.norm(b - a); r.append((u[0] * (q - a)[1] - u[1] * (q - a)[0]) / 65)
        return np.r_[r, .01 * x]
    s = least_squares(f, np.zeros(4), loss="soft_l1", f_scale=.05); P, d = P_(s.x); r = f(s.x)[:-4]; print(nom, "C", np.round(H2S(P[None])[0], 3), "Z", np.round(d, 4), "reste moyen %.3f max %.3f" % (np.abs(r).mean(), np.abs(r).max())); D_ = {}
    for (v, t, q), e in zip(M, r): D_.setdefault(v, []).append(round(float(e), 3))
    print("   ", D_); return P, d
if __name__ == "__main__":
    A = ax(lambda t: t > 0, "bulbe + venturi"); B = ax(lambda t: t < 0, "cylindre avant"); C = ax(lambda t: True, "tout")
    for t in (-6, -2.38, .58, 5): print(t, "ecart bulbe - oreilles", np.round([(A[0] + A[1] * t - Cn - Zn * t) @ Q0[:3, i] for i in (0, 1)], 2), "cylindre - oreilles", np.round([(B[0] + B[1] * t - Cn - Zn * t) @ Q0[:3, i] for i in (0, 1)], 2))
