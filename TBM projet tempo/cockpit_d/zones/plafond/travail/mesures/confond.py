"""Faces paralleles et superposees (moins de 0,03 mm) dans un objet ou entre deux objets, sans Blender ; coordonnees locales de l'objet."""
import runpy, numpy as np, io, contextlib, sys
b = io.StringIO(); ARGS = sys.argv[1:]
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
S = Q["S"]; E = Q["E"]; L_ = {}
def dedans(p, t):                                       # points p (n,2) dans triangle t (3,2)
    a, b_, c = t; d = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
    if abs(d) < 1e-9: return np.zeros(len(p), bool)
    u = ((p[:, 0] - a[0]) * (c[1] - a[1]) - (p[:, 1] - a[1]) * (c[0] - a[0])) / d; v = ((b_[0] - a[0]) * (p[:, 1] - a[1]) - (b_[1] - a[1]) * (p[:, 0] - a[0])) / d; return (u > .02) & (v > .02) & (u + v < .98)
def paires(A, B, meme, dist=.03):
    V1, T1 = A; V2, T2 = B; P1, P2 = V1[T1], V2[T2]; n1 = np.cross(P1[:, 1] - P1[:, 0], P1[:, 2] - P1[:, 0]); n2 = np.cross(P2[:, 1] - P2[:, 0], P2[:, 2] - P2[:, 0]); s1, s2 = np.linalg.norm(n1, axis=1), np.linalg.norm(n2, axis=1); n1 /= np.maximum(s1, 1e-12)[:, None]; n2 /= np.maximum(s2, 1e-12)[:, None]; R = []; W = np.random.default_rng(0).dirichlet((1, 1, 1), 60)
    for i in np.nonzero(s1 > 1e-3)[0]:
        k = (np.abs(n2 @ n1[i]) > .995) & (np.abs((P2[:, 0] - P1[i, 0]) @ n1[i]) < dist) & (s2 > 1e-3) & (P2.min(1) <= P1[i].max(0) + .01).all(1) & (P2.max(1) >= P1[i].min(0) - .01).all(1)
        for j in np.nonzero(k)[0]:
            if meme and j <= i: continue
            e = P1[i, 1] - P1[i, 0]; e /= np.linalg.norm(e); f = np.cross(n1[i], e); pr = lambda X: np.c_[(X - P1[i, 0]) @ e, (X - P1[i, 0]) @ f]; m = dedans(pr(W @ P1[i]), pr(P2[j])).sum() + dedans(pr(W @ P2[j]), pr(P1[i])).sum()
            if m > 1: R.append((i, j, m, P1[i].mean(0), n1[i]))
    return R
REG = E["REG"]
for a, c in [x.split("/") if "/" in x else (x, x) for x in ARGS]:
    A = S[a]; B = S[c]; R = paires(A, B, a == c); print("==", a, c, len(R), "paires"); M = REG[a][2]; Mi = np.linalg.inv(np.asarray(M, float)) if M is not None else np.eye(4); lo = lambda X: (np.c_[X / 25.4, np.ones(len(X))] @ Mi.T)[:, :3]
    for i, j, m, p, n in R[:12]:
        print("   ", m, i, np.round(lo(A[0][A[1][i]]), 2).tolist(), "|", j, np.round(lo(B[0][B[1][j]]), 2).tolist())
