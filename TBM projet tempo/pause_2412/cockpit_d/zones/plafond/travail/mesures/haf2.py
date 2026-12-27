"""F-HAHF : photo entiere EB237656 (6720 x 4480, 23 mm), centre et focale connus ; disj_haf = recadrage 1:1 a (4100, 2700)."""
import runpy, sys, io, contextlib, math, numpy as np
from scipy.optimize import least_squares
b = io.StringIO()
with contextlib.redirect_stdout(b): H = runpy.run_path("../travail/mesures/haf.py", run_name="haf")
rod, bp, PT = H["rod"], H["bp"], H["PT"]; C0 = np.array([-740.0, -460.0])
def cam2(q, X):
    Q = (np.atleast_2d(X) - q[:3]) @ rod(q[3:6]).T; x = Q[:, :2] / Q[:, 2:]; r2 = (x ** 2).sum(1)[:, None]; return C0 + q[6] * x * (1 + q[7] * r2)
X = np.array([p[1] for p in PT]); Z = np.array([p[2] for p in PT], float)
def cale(PT, sans=(), n=60):
    X = np.array([p[1] for p in PT if p[0] not in sans]); Z = np.array([p[2] for p in PT if p[0] not in sans], float); rng = np.random.default_rng(1); best = None
    for k in range(n):
        r0 = np.array([math.pi, 0, 0]) + rng.normal(0, .5, 3); p0 = np.r_[rng.normal(0, 300, 2), 1400, r0, 4293, -.05]
        def g(q): return np.r_[(cam2(q, X) - Z).ravel(), (q[6] - 4340) / 60, (q[7] + .06) / .05]
        try: s = least_squares(g, p0, x_scale=[100, 100, 100, .3, .3, .3, 100, .1], max_nfev=400, loss="soft_l1", f_scale=1.5)
        except Exception: continue
        if s.x[2] > 0 and ((X - s.x[:3]) @ rod(s.x[3:6]).T)[:, 2].min() > 0 and (best is None or s.cost < best.cost): best = s
    return best.x, best.cost
if __name__ == "__main__":
    q, c = cale(PT); e = cam2(q, X) - Z; print("cout %.1f ecart type %.2f px" % (c, math.sqrt((e ** 2).mean())), q.round(3).tolist())
    for (n, _, z), d in zip(PT, e): print("   %-10s %s" % (n, d.round(1)))
    np.save("../travail/mesures/haf2.npy", q)
