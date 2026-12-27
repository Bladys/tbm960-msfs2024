# famille complete du flexible, amortisseur de 0 a 1 : equilibre a longueur constante, pli de la photo b garde autour de .67, courbure plafonnee
import sys, numpy as np, elast as E, elast2 as F2, cotes_aile as G, mouvement as K
from scipy.optimize import minimize
np.set_printoptions(precision=2, suppress=True, linewidth=220)
L, n, RM = 12.0, 48, 1.42; AMB = E.AMB
BF = G.BIELLE_FUT0 - E.BASE; BP = np.asarray(getattr(G, "BIELLE_PORTE0", G.BIELLE_FUT0 + [3, -3, 0]), float) - E.BASE
def obst(v, S, s, w):
    t = E.u_(BP - BF); return E.obstacles(v, S, s, w) + [(BF, t, .33 + .21, -.35, 4.5)]
def courbure(P, l, KR=6.0):
    d2 = P[2:] - 2 * P[1:-1] + P[:-2]; m = np.linalg.norm(d2, axis=1); k = m / l ** 2; e = np.maximum(k - 1 / RM, 0); g = np.zeros_like(P); w = (2 * KR * e * l / l ** 2 / np.maximum(m, 1e-9))[:, None] * d2; g[2:] += w; g[1:-1] -= 2 * w; g[:-2] += w; return KR * (e ** 2).sum() * l, g
def resous(v, P0, lam=0.0, F=None, it=4000):
    A, ta, C, tc = E.bouts(v); l = L / n
    def fun(X):
        e, g = E.energie(X, v, L, n, obst, KL=900.0, KA=120.0, KC=60.0); P = np.vstack([A, A + ta * l, X.reshape(-1, 3), C - tc * l, C]); g = g.reshape(-1, 3).copy(); a, h = courbure(P, l); e += a; g += h[2:-2]
        if lam: a, h = F2.attrait(P, lam); e += a; g += h[2:-2]
        if F is not None: e -= (F * P).sum(); g -= F[2:-2]
        return e, g.ravel()
    r = minimize(fun, P0[2:-2].ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=it, maxfun=2 * it, maxcor=40, ftol=1e-12, gtol=1e-6)); return np.vstack([A, A + ta * l, r.x.reshape(-1, 3), C - tc * l, C])
def famille(LAM=.0025, larg=.40):
    P = resous(AMB, E.depart(AMB, L, n, (.8, 0, .6))); P = resous(AMB, P, .001); P = resous(AMB, P, LAM); FB = -F2.attrait(P, LAM)[1]; print("photo b :", F2.bilan(P, AMB), flush=True); R = {}
    V = [round(.05 * i, 2) for i in range(21)]
    for suite in ([v for v in V if v > AMB], [v for v in V if v <= AMB][::-1]):
        Q, v0 = P, AMB
        for v in suite:
            t = np.linspace(0, 1, n + 1)[:, None]; A, _, C, _ = E.bouts(v); Q = resous(v, Q + t ** 1.5 * (C - Q[-1]), 0, FB * np.exp(-((v - AMB) / larg) ** 2)); R[v] = Q; O, tt, *_ = E.repere_anneau(v); z = (Q - O) @ tt; r_ = np.linalg.norm(Q - O - z[:, None] * tt, axis=1)[np.abs(z) < .3]
            print("v %.2f" % v, F2.bilan(Q, v).split(";")[0], "| dans l'anneau, hors de l'axe au plus %.2f" % (r_[r_ < 2].max() if (r_ < 2).any() else -1), flush=True)
    return P, R
if __name__ == "__main__":
    print("bielle", BF, BP); P, R = famille(); np.savez(E.ch.U + "ref/famille.npz", P=P, V=np.array(sorted(R)), Q=np.stack([R[v] for v in sorted(R)]))
    x = E.ecart(E.PE, E.phe.pix(R[.85])[0]); print("photo e (autre pose du collier) : ecart", x.round(1))
