import sys
from f4 import *
import f4 as H
def seul(im, f, y1=None, wS=1.0, use=("ar", "soute", "bas"), kmax=.0, verbose=0):
    best = None
    for cx in (55, 80):
        for ca in (-90, -110):
            q0 = np.r_[regarde(np.array([cx, 2.0, ca]), np.array([23, 0, -66.0]), f)[:6], 0.0]; p0 = np.r_[q0, 69.85, -5.7, -6.73 if y1 is None else y1]
            def fun(p):
                q = np.r_[p[:6], np.log(f), p[6], 0, 0]; a = []
                if "ar" in use: a.append(ecart(AR[im], proj3(q, an_ar(p[7]), im)).ravel())
                if "soute" in use: a.append(wS * ecart(SOU[im], proj3(q, SOUR, im)).ravel())
                if "bas" in use: a.append(ecart(BAS[im], proj3(q, ar_bas(p[8], p[9], p[7]), im)).ravel())
                return np.r_[np.concatenate(a), p[6] / .03, (p[7] - 69.85) / .1, (p[8] + 5.7) / .15, 0 if y1 is None else (p[9] - y1) / .05]
            try: s = least_squares(fun, p0, loss="soft_l1", f_scale=1.5, max_nfev=120, x_scale=np.r_[.03, .03, .03, 3, 3, 3, .03, .1, .1, .1])
            except Exception: continue
            if best is None or s.cost < best[0].cost: best = (s, fun(s.x))
    s, r = best; n1, n2, n3 = len(AR[im]) if "ar" in use else 0, len(SOU[im]) if "soute" in use else 0, len(BAS[im]) if "bas" in use else 0; e = r[:2 * (n1 + n2 + n3)].reshape(-1, 2); rm = lambda v: np.sqrt((v ** 2).sum(1).mean()) if len(v) else 0
    print(im, "f %4.0f" % f, "cout %7.1f" % s.cost, "ar %.1f soute %.1f bas %.1f" % (rm(e[:n1]), rm(e[n1:n1 + n2]) / wS, rm(e[n1 + n2:])), "camera", s.x[3:6], "sar %.2f y0 %.2f y1 %.2f k1 %.3f" % (s.x[7], s.x[8], s.x[9], s.x[6]), flush=True); return s
if __name__ == "__main__":
    for im in ("846", "934"):
        for y1 in (None, -6.73):
            for f in (800, 1100, 1400, 1800, 2400): seul(im, f, y1)
