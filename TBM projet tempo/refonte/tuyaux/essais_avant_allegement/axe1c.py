"""Vanne carree : ajustement commun plaque + coiffe (dans l'axe de l'anneau)."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from axe1 import *
ZC = 4.83
def g(x, det=False, sans=(), pc=1.0, pt=1.0):
    r, K, M, c = f(x[:20], True, sans); r = list(r); K = list(K)
    for v, d in P6b.items():
        if v in sans or "cap" not in d: continue
        r.append(pc * (pix(v, H2S(PA._l(M, *x[10:12], x[20])[None]))[0][0] - d["cap"]) / 65); K.append((v, "cap"))
    r = np.array(r); return (r, K, M, c) if det else np.r_[r.ravel(), .01 * x[:3], .03 * x[3:6], .01 * (x[6:20] - X0[6:]), .05 * (x[20] - ZC)]
def bilan(t, x, sans=()):
    r, K, M, c = g(x, True, sans); e = np.linalg.norm(r, axis=1); par = {}
    for q, (v, n) in zip(e, K): par.setdefault(n, []).append(q)
    print(t, "tourne", np.round(np.degrees(x[3:6]), 1), "plaque", np.round(x[6:10], 2), "anneau", np.round(x[10:12], 2), "coiffe %.2f" % x[20], "restes %.3f max %.3f" % (e.mean(), e.max()), "x", np.round(M[:3, 0], 3), "z", np.round(M[:3, 2], 3), "O", np.round(H2S(M[:3, 3][None])[0], 2)); print("     ", {n: round(float(np.mean(q)), 3) for n, q in par.items()}); pv = {}
    for q, (v, n) in zip(e, K): pv.setdefault(v, []).append(q)
    print("     ", {n: round(float(np.mean(q)), 3) for n, q in pv.items()}); return M
if __name__ == "__main__":
    x0 = np.r_[X0, ZC]; bilan("ancien repere", x0)
    # ancien repere, seules la position et les cotes de la plaque sont libres
    s = least_squares(lambda u: g(np.r_[u[:3], 0, 0, 0, u[3:]]), np.r_[x0[:3], x0[6:]], loss="soft_l1", f_scale=.04); bilan("ancien sens, position libre", np.r_[s.x[:3], 0, 0, 0, s.x[3:]])
    for pc in (0, 1.0, 2.0):
        s = least_squares(lambda x: g(x, False, (), pc), x0, loss="soft_l1", f_scale=.04); M = bilan("poids coiffe %.0f" % pc, s.x); print(P6b.keys()) if pc == 0 else np.save("m1_%d.npy" % pc, M)
    s = least_squares(lambda x: g(x, False, ("873",), 1.0), x0, loss="soft_l1", f_scale=.04); M = bilan("sans 873", s.x)
