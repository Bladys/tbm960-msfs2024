"""ajuste D (face), R (arrondi) et de (avancee du chant a la crete) de chaque section pour que la silhouette tombe sur les trois photos"""
from nappe8 import *
S1 = np.r_[np.arange(60.5, 66, .5), np.arange(66, 100, 1.0)]; fs = np.array(sorted(Q.FACE_S)); n = len(S1)
LHR = np.array(H_R, float); LDR = np.array([(288,314)] + D_R[::-1][1:], float); LHA = np.array(H_C[2:], float); LDA = np.array(D_C[1:], float)
def mesure(s, D, R, de):
    q, w, _ = Q.au([s]); db = float(Q.d_bride(np.array([s]))[0]) - .02; p = tab(Q.PENTE_C, s) - de / max(db - D, 1.0); Z = coupe(s, D, R, p=p); P = K.point(q + Z[:, :1] * w, Z[:, 1]); o = []
    if s < 71:                                                                         # arete : point le plus loin suivant la bissectrice
        i = ((Z[:, 0] * .85) - Z[:, 1] * .53 * (1 if s > 0 else 1)).argmax()
        for c, L in (("980", np.r_[L9R[2:], L9[:5]]), ("ho", LHR), ("dh", LDR)): g, h = signe(pcam(c, P[i:i + 1]), L); o.append(np.nan if h[0] else g[0])
    else:
        for c, L in (("980", L9), ("ho", LHA), ("dh", LDA)): g, h = signe(pcam(c, P), L); i = g.argmax(); o.append(np.nan if h[i] else g[i])
    return np.array(o)
x = np.stack([np.interp(S1, fs[:, 0], fs[:, 2]), np.where(S1 < 71, .7, .4), np.zeros(n)], 1); x0 = x.copy(); W = np.array([1 / 6., 1 / 5., 1 / 5.]); PR = np.array([.35, .25, .5]); LI = np.array([.16, .12, .22])
for it in range(9):
    r = np.array([mesure(s, *v) for s, v in zip(S1, x)]); ok = ~np.isnan(r); J = np.zeros((n, 3, 3))
    for k, h in enumerate((.06, .06, .06)):
        y = x.copy(); y[:, k] += h; q = np.array([mesure(s, *v) for s, v in zip(S1, y)]); J[:, :, k] = (q - r) / h
    J = np.nan_to_num(J); r_ = np.nan_to_num(r); A = np.zeros((3 * n, 3 * n)); b = np.zeros(3 * n)
    for i in range(n):
        w = W / (1 + np.abs(r_[i] * W)) ; Ji = J[i] * w[:, None]; A[3 * i:3 * i + 3, 3 * i:3 * i + 3] += Ji.T @ Ji + np.diag(.15 / PR ** 2); b[3 * i:3 * i + 3] -= Ji.T @ (r_[i] * w) + .15 * (x[i] - x0[i]) / PR ** 2
    for i in range(n - 1):
        h = S1[i + 1] - S1[i]; g = 1 / (LI * np.sqrt(h)) ** 2 * .5
        for k in range(3): a, c = 3 * i + k, 3 * i + 3 + k; v = x[i + 1, k] - x[i, k]; A[a, a] += g[k]; A[c, c] += g[k]; A[a, c] -= g[k]; A[c, a] -= g[k]; b[a] += g[k] * v; b[c] -= g[k] * v
    x = x + np.clip(np.linalg.solve(A, b).reshape(n, 3), -.25, .25); x[:, 1] = np.clip(x[:, 1], .25, 1.3)
r = np.array([mesure(s, *v) for s, v in zip(S1, x)]); r0 = np.array([mesure(s, *v) for s, v in zip(S1, x0)])
for i, s in enumerate(S1): print("s %5.1f  D %5.2f (%5.2f) R %.2f de %5.2f | px %s | avant %s" % (s, x[i, 0], x0[i, 0], x[i, 1], x[i, 2], " ".join("%6.1f" % v for v in r[i]), " ".join("%6.1f" % v for v in r0[i])))
np.save("ajuste8.npy", np.c_[S1, x])
