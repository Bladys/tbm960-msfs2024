"""cameras of two TBM 960 photos over the whole fuselage length. X arm, Y right +, Z up (drawing frame)
radial distortion k (at half diagonal) free with prior; tail picks taken from ba_hf / ba_pg"""
import numpy as np, re, sys
from scipy.optimize import least_squares
W, H = 6000, 4000; R0 = np.hypot(W, H)/2
def tail(f):
    s = open(f, encoding="utf8").read(); i = s.index("Q = {"); j = s.index("}\ndef rot")
    d = {}; exec(s[i:j+1], {}, d); return dict(d["Q"])
def yz(z): return float(np.interp(z, [1.60, 1.80, 1.90, 1.965, 2.0, 2.116, 2.143, 2.267, 2.299], [.677, .672, .667, .661, .654, .625, .616, .572, .562]))
def win(tag, a0, a1, pr, pf, pb, pt, dy=0.0):
    zb, zt, zm = 1.965, 2.267, 2.116; am = (a0+a1)/2
    return {tag+" rear": ((a1, yz(zm)-dy, zm), (.010, .015, .04), pr, 3), tag+" front": ((a0, yz(zm)-dy, zm), (.010, .015, .04), pf, 3),
            tag+" bottom": ((am, yz(zb)-dy, zb), (.05, .012, .010), pb, 3), tag+" top": ((am, yz(zt)-dy, zt), (.05, .015, .010), pt, 3)}
PG = tail("ba_pg.py"); HF = tail("ba_hf.py")
PG.update(win("W4", 6.833, 7.092, (2323.2,1824), (2422,1824), (2370.2,1892.8), (2387,1747.5), .035))
PG.update(win("W3", 6.250, 6.509, (2557.6,1809.5), (2665.6,1809.5), (2605,1880.7), (2624.4,1730), .005))
PG.update(win("W2", 5.637, 5.898, (2808.4,1790), (2924.6,1790), (2859.3,1867.6), (2878.6,1712.6)))
PG.update(win("W1", 5.023, 5.287, (3076.2,1773), (3201.6,1773), (3130.4,1850.6), (3152.2,1692.3)))
HF.update(win("W4", 6.833, 7.092, (2670.8,1840.1), (2750.8,1840.1), (2701.6,1900), (2730.3,1776.5), .035))
HF.update(win("W3", 6.250, 6.509, (2855.5,1831.9), (2944.6,1831.9), (2890.4,1891.4), (2913,1763.3), .005))
HF.update(win("W2", 5.637, 5.898, (3056.7,1815.5), (3151.9,1815.5), (3097.7,1882), (3118.3,1749.8)))
HF.update(win("W1", 5.023, 5.287, (3271,1803.2), (3372.8,1803.2), (3313.3,1868.8), (3342,1732.1)))
for Q, er, ef, cr, cv in ((PG, (2768.7,1843.4), (2974.5,1843.4), (3316.4,1765.9), (3675.9,1838.8)), (HF, (3025,1860.6), (3186.8,1860.6), (3459.6,1801.5), (3754.7,1862.1))):
    Q["exit rear"] = ((5.982, .670, 1.90), (.012, .015, .05), er, 3); Q["exit front"] = ((5.503, .670, 1.90), (.012, .015, .05), ef, 3)
    Q["cockpit win rear"] = ((4.766, .625, 2.10), (.015, .02, .06), cr, 4); Q["cockpit win front vertex"] = ((4.034, .655, 1.912), (.015, .02, .02), cv, 4)
def rot(a):
    yaw, pit, rol = a
    f = np.array([-np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)])
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f); c, s = np.cos(rol), np.sin(rol)
    return np.array([c*r + s*u, -s*r + c*u, f])
def proj(p, X):
    d = (np.atleast_2d(X) - p[:3]) @ rot(p[3:6]).T; F = np.exp(p[6])
    a = np.c_[d[:, 0]/d[:, 2], d[:, 1]/d[:, 2]]*F; r2 = (a**2).sum(1)/R0**2; a = a*(1+p[7]*r2)[:, None]
    return np.c_[W/2 + a[:, 0], H/2 - a[:, 1]]
class Cam:
    def __init__(s, Q, F0=None, sF=.03, skip=()):
        s.Q = {k: v for k, v in Q.items() if k not in skip}; s.keys = list(s.Q)
        P = np.array([s.Q[k][0] for k in s.keys], float); S = np.array([s.Q[k][1] for k in s.keys], float); U = np.array([s.Q[k][2] for k in s.keys], float); T = np.array([s.Q[k][3] for k in s.keys], float)
        def res(x):
            X = x[8:].reshape(-1, 3); e = [((X-P)/S).ravel(), ((proj(x[:8], X)-U)/T[:, None]).ravel(), [x[7]/.03]]
            if F0: e.append([(x[6]-np.log(F0))/sF])
            return np.concatenate(e)
        best = None
        for D in (7, 10, 14):
            x0 = np.r_[[3.0, D, 1.7, np.radians(-120), np.radians(3), 0.0, np.log(D*450.), 0.0], P.ravel()]
            q = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=6000)
            if best is None or q.cost < best.cost: best = q
        s.cam = best.x[:8]; s.X = best.x[8:].reshape(-1, 3); s.U = U; s.P = P; s.chi = 2*best.cost; s.n = len(res(best.x)) - len(best.x)
        J = best.jac; C = np.linalg.pinv(J.T@J); s.sd = np.sqrt(np.diag(C))[:8]
    def show(s, only=None):
        c = s.cam; print("chi2 %.1f for %d dof" % (s.chi, s.n)); print("  camera %.2f %.2f %.2f (sd %.2f %.2f %.2f) yaw %.2f pitch %.2f roll %.2f F %.0f px (sd %.1f%%) k %.4f" % (*c[:3], *s.sd[:3], *np.degrees(c[3:6]), np.exp(c[6]), 100*s.sd[6], c[7]))
        for k, X, a, b, p in zip(s.keys, s.X, proj(c, s.X), s.U, s.P):
            if only is None or any(o in k for o in only): print("  %-26s (%.3f %.3f %.3f) shift mm %5.0f %5.0f %5.0f  px %.1f %.1f" % (k, *X, *(1000*(X-p)), *(a-b)))
    def ray(s, uv):
        F = np.exp(s.cam[6]); a = np.array([uv[0]-W/2, -(uv[1]-H/2)], float); q = a.copy()
        for _ in range(20): q = a/(1+s.cam[7]*(q@q)/R0**2)
        return s.cam[:3], np.array([q[0]/F, q[1]/F, 1.0]) @ rot(s.cam[3:6])
    def aty(s, uv, y): C, d = s.ray(uv); return C + (y-C[1])/d[1]*d
    def proj(s, X): return proj(s.cam, X)
if __name__ == "__main__":
    f = ["W", "exit", "cockpit", "static", "rudder TE", "notch", "boot top"]
    print("=== N961PG"); g = Cam(PG); g.show(f)
    print("=== F-HAHF, no EXIF prior"); h = Cam(HF); h.show(["zzz"]); print("  EXIF focal: 18 mm on 22.3 mm sensor -> %.0f px" % (18/22.3*6000))
    print("=== F-HAHF, EXIF prior 3%"); h = Cam(HF, 18/22.3*6000); h.show(f)
