import sys, runpy, io, contextlib, numpy as np
b = io.StringIO(); sys.argv = ["apercu.py", "haut", "textes"]
with contextlib.redirect_stdout(b): E = runpy.run_path("apercu.py", run_name="__main__")
import superieur as S_
B = S_.B; UVG = E["UVG"]; c = B.p(249.6, 0, 0) * 25.4; print("centre H", np.round(c / 25.4, 3)); X, N = [], []
for nom, ou, V, T, F in E["SCENE"]:
    if len(T) and nom not in UVG:
        Q = (np.asarray(V, float) * 25.4)[T]; m = (np.abs(Q - c).min(1) < 8).all(1); 
        if m.any(): X.append(Q[m]); N += [(nom, ou)] * int(m.sum())
Q = np.concatenate(X); e1, e2 = Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]
print(sorted(set(N)))
for v in (2.0, 1.6, 1.0, 0, -1.0, -1.8):
    L = []
    for u in np.linspace(-3.6, 3.6, 9):
        p = B.p(249.6 + u, v, 0) * 25.4; q = B.p(249.6 + u, v, 5.0) * 25.4; n = (q - p) / 5; h = np.cross(n, e2); d = (e1 * h).sum(1); ok = np.abs(d) > 1e-9; f = np.where(ok, 1 / np.where(ok, d, 1), 0); s = p - Q[:, 0]; a = f * (s * h).sum(1); g = np.cross(s, e1); w = f * (g @ n); t = f * (e2 * g).sum(1); k = np.nonzero(ok & (a >= -1e-6) & (w >= -1e-6) & (a + w <= 1 + 1e-6) & (np.abs(t) < 3))[0]; L.append(" ".join("%.3f%s" % (t[j], "h" if N[j][1] == "HAUT" else "b") for j in k[np.argsort(-t[k])][:3]))
    print("v %4.1f :" % v, " | ".join(L))
