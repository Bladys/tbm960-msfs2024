# forme d'equilibre tiree vers le releve de la photo b : quelle longueur, quelle profondeur ?
import sys, numpy as np, elast as E
from scipy.optimize import minimize
np.set_printoptions(precision=2, suppress=True, linewidth=220)
def attrait(P, lam):
    """ressort entre chaque point releve et la ligne projetee : energie et gradient sur les noeuds"""
    c = E.CAMB; X = P + E.BASE; q = (X - c["C"]) @ c["M"].T; f = c["f"]; px = np.stack([c["pp"][0] + f * q[:, 0] / q[:, 2], c["pp"][1] - f * q[:, 1] / q[:, 2]], 1); a, b = px[:-1], px[1:]; e = b - a; Y = E.PB[1:-1]
    t = np.clip(((Y[:, None] - a) * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-9), 0, 1); D = a + t[..., None] * e - Y[:, None]; n = np.linalg.norm(D, axis=2); j = n.argmin(1); r = np.arange(len(Y)); d, t = D[r, j], t[r, j]
    g = np.zeros((len(P), 2)); np.add.at(g, j, 2 * lam * d * (1 - t)[:, None]); np.add.at(g, j + 1, 2 * lam * d * t[:, None])
    J0 = f * (c["M"][0] / q[:, 2:3] - q[:, 0:1] * c["M"][2] / q[:, 2:3] ** 2); J1 = -f * (c["M"][1] / q[:, 2:3] - q[:, 1:2] * c["M"][2] / q[:, 2:3] ** 2); return lam * (d ** 2).sum(), g[:, :1] * J0 + g[:, 1:] * J1
def resous(v, L, n, P0, lam=0.0, F=None, it=5000):
    A, ta, C, tc = E.bouts(v); l = L / n
    def fun(X):
        e, g = E.energie(X, v, L, n, E.obstacles); P = np.vstack([A, A + ta * l, X.reshape(-1, 3), C - tc * l, C]); g = g.reshape(-1, 3).copy()
        if lam: a, h = attrait(P, lam); e += a; g += h[2:-2]
        if F is not None: e -= (F * P).sum(); g -= F[2:-2]
        return e, g.ravel()
    r = minimize(fun, P0[2:-2].ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=it, maxfun=2 * it, maxcor=40, ftol=1e-12, gtol=1e-6)); return np.vstack([A, A + ta * l, r.x.reshape(-1, 3), C - tc * l, C])
def bilan(P, v):
    L = E.MV._lg(P); l = L / (len(P) - 1); d2 = P[2:] - 2 * P[1:-1] + P[:-2]; x = E.ecart(E.PB, E.pix_b(P)[0]); return "flexion %.2f rayon %.2f u max %.2f d max %.2f h %.2f ; photo b moyen %.1f max %.1f" % ((d2 ** 2).sum() / l ** 3, E.rayon_min(P), P[:, 0].max(), P[:, 2].max(), P[:, 1].min(), x.mean(), x.max())
if __name__ == "__main__":
    n = 44
    for L in (12.0, 12.4, 12.8, 13.2):
        P = resous(E.AMB, L, n, E.depart(E.AMB, L, n, (.8, 0, .6))); print("L", L, "libre :", bilan(P, E.AMB), flush=True)
        for lam in (.002, .02): P = resous(E.AMB, L, n, P, lam); print("   attrait", lam, bilan(P, E.AMB), flush=True)
        np.save(E.ch.U + "ref/fl_%.1f.npy" % L, P)
