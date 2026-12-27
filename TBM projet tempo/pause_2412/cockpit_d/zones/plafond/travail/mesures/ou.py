import sys, io, contextlib
sys.argv = ["verif.py"]; import runpy, numpy as np
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py")
S, M, bouge, croise = Q["S"], Q["M"], Q["bouge"], Q["croise"]; import superieur as U, plafonnier as F
def montre(titre, Mx, V, T, W, K, n=8):
    I = np.linalg.inv(Mx); f = lambda P: (np.c_[P / 25.4, np.ones(len(P))] @ I.T)[:, :3]; A, B = f(V), f(W); c = croise(V, T, W, K); print(titre, len(c))
    for i, j in c[:n]: print("   ", A[T[i]].min(0).round(1).tolist(), A[T[i]].max(0).round(1).tolist(), "|", B[K[j]].min(0).round(1).tolist(), B[K[j]].max(0).round(1).tolist())
P0 = F.pose("SUP_033")
montre("noeuds", P0, *S["SUP_034_NOEUDS"], *S["SUP_033_FIXE"]); montre("axe", P0, *S["SUP_034_FIXE"], *S["SUP_033_FIXE"])
for x in (0.0, 17.3):
    V = bouge(S["SUP_011"][0], M["SUP_011"], x); montre("bras %s" % x, U.m_(*U.FENTES[0]), V, S["SUP_011"][1], *S["SUP_011_FIXE"])
