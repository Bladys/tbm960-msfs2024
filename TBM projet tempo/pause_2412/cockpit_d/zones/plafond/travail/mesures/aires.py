import sys, io, contextlib
sys.argv = ["apercu.py", "bas"]; import runpy, numpy as np
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("apercu.py", run_name="__main__")
A = {}; vus = set()
for n, ou, V, T, F in Q["SCENE"]:
    if ou != "BAS" or not len(T) or "_LUM" in n or "GRAV" in n: continue
    W = np.array(V, float) * 25.4; a = float(np.linalg.norm(np.cross(W[T[:, 1]] - W[T[:, 0]], W[T[:, 2]] - W[T[:, 0]]), axis=1).sum() / 2); k = (len(T), round(a / 5))
    if k in vus: continue
    vus.add(k); A[n] = a
t = sum(A.values()); print("total %.0f mm2 ; a 8 px/mm : %.0f %% de 4096" % (t, t * 64 / 4096 ** 2 * 100))
for n, a in sorted(A.items(), key=lambda e: -e[1])[:34]: print("%-22s %7.0f  %4.1f %%" % (n, a, a / t * 100))
