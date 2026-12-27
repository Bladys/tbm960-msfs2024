"""Points du fond du cadre a l'avant du panneau de disjoncteurs, et triangles de la joue."""
import runpy, sys, numpy as np, io, contextlib
sys.argv = ["verif.py"]; b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
V, K = Q["S"]["DIS_COFFRET"]; V = V / 25.4; T = V[K]
g = (T[:, :, 2].max(1) > -115.45) & (T[:, :, 1].max(1) > -4)
for t in T[g]:
    n = np.cross(t[1] - t[0], t[2] - t[0]); n /= max(np.linalg.norm(n), 1e-12); print([tuple(np.round(p, 3).tolist()) for p in t], "n", np.round(n, 2).tolist())
