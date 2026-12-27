import sys, io, contextlib
sys.argv = ["verif.py"]; import runpy, numpy as np
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py")
S, M, bouge, croise = Q["S"], Q["M"], Q["bouge"], Q["croise"]; import superieur as U
for x in (0.0, 17.3):
    V = bouge(S["SUP_011"][0], M["SUP_011"], x); T = S["SUP_011"][1]; W, K = S["SUP_011_FIXE"]; c = croise(V, T, W, K)
    for a, s in U.FENTES:
        I = np.linalg.inv(U.m_(a, s)); f = lambda P: (np.c_[P / 25.4, np.ones(len(P))] @ I.T)[:, :3]; A, B = f(V), f(W)
        L = [(A[T[i]].min(0).round(1).tolist(), A[T[i]].max(0).round(1).tolist(), B[K[j]].min(0).round(1).tolist(), B[K[j]].max(0).round(1).tolist()) for i, j in c if abs(A[T[i]].mean(0)[0]) < 12]
        print(x, a, len(L)); [print("   ", l) for l in L[:6]]
        n = (abs(A[:, 0]) < 8) & (A[:, 2] < 6) & (A[:, 2] > -14); print("   bras x", A[n, 0].min().round(2), A[n, 0].max().round(2), "y", A[n, 1].min().round(2), A[n, 1].max().round(2), "z", A[n, 2].min().round(1), A[n, 2].max().round(1))
