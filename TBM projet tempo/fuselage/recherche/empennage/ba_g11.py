"""camera of the brochure photo guide960 page 11 (TBM 960 in flight, from above left), 1523x1054, principal point free"""
import numpy as np
from scipy.optimize import least_squares
W, H = 1523, 1054
def yz(z): return float(np.interp(z, [1.60, 1.80, 1.90, 1.965, 2.0, 2.116, 2.143, 2.267, 2.299], [.677, .672, .667, .661, .654, .625, .616, .572, .562]))
Q = {}
def win(t, a0, a1, pf, pr, pb, pt):
    am = (a0+a1)/2
    Q[t+" front"] = ((a0, -yz(2.116), 2.116), (.010, .015, .04), pf, 1.5); Q[t+" rear"] = ((a1, -yz(2.116), 2.116), (.010, .015, .04), pr, 1.5)
    Q[t+" bottom"] = ((am, -yz(1.965), 1.965), (.05, .012, .010), pb, 1.2); Q[t+" top"] = ((am, -yz(2.267), 2.267), (.05, .015, .010), pt, 1.2)
win("L1", 5.023, 5.287, (799.3, 465), (825.8, 465), (807.9, 485.5), (809.5, 441.9))
win("L2", 5.637, 5.898, (859.7, 465), (885.6, 465), (867.4, 486.8), (871.6, 443.5))
win("L3", 6.421, 6.683, (934.5, 465), (958.2, 465), (941.0, 487.9), (945.8, 445.1))
Q.update({
 "static port L": ((9.032, -.349, 1.855), (.010, .012, .010), (1133.2, 484.7), 1.2),
 "vfL front bottom": ((8.193, -.209, 1.10), (.010, .010, .010), (1022.1, 557.9), 1.2),
 "vfL rear bottom": ((9.397, -.210, 1.486), (.010, .010, .010), (1137.4, 517.9), 1.2),
 "rudder TE top": ((11.157, 0, 4.352), (.010, .015, .010), (1375.4, 207.6), 1.2),
 "notch": ((10.819, -.037, 4.113), (.012, .012, .012), (1338.7, 232.4), 1.5),
 "boot front bottom": ((8.933, 0, 2.877), (.012, .012, .012), (1138.9, 354.4), 1.5),
 "boot rear bottom": ((9.035, -.089, 2.765), (.015, .012, .015), (1149.2, 369.7), 1.5),
 "mid slot": ((10.105, -.084, 3.045), (.012, .012, .012), (1246.0, 345.3), 1.2),
 "grommet": ((9.700, -.099, 2.484), (.010, .010, .010), (1192.9, 404.2), 1.2),
 "rudder low corner": ((9.776, -.09, 2.421), (.012, .015, .012), (1196.0, 411.2), 1.5),
 "tab TE bottom": ((10.434, 0, 2.399), (.012, .012, .012), (1241.5, 413.9), 1.5),
 "tail end top": ((11.311, 0, 2.346), (.012, .012, .012), (1304.2, 421.0), 1.5),
 "name plate": ((10.031, -.19, 2.066), (.012, .03, .012), (1210.9, 455.2), 1.5),
 "T bar front": ((6.937, 0, 2.742), (.012, .012, .012), (957.5, 361.0), 1.5),
 "T bar rear": ((7.210, 0, 2.742), (.012, .012, .012), (982.5, 363.4), 1.5),
 "T foot front": ((6.804, 0, 2.500), (.012, .012, .012), (934.6, 391.0), 2.0),
 "whip tip": ((8.49, .20, 2.80), (.03, .03, .02), (1074.9, 348.4), 1.5)})
def rot(a):
    yaw, pit, rol = a
    f = np.array([-np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)])
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f); c, s = np.cos(rol), np.sin(rol)
    return np.array([c*r + s*u, -s*r + c*u, f])
def proj(p, X):
    d = (np.atleast_2d(X) - p[:3]) @ rot(p[3:6]).T; F = np.exp(p[6])
    return np.c_[W/2 + p[7] + F*d[:, 0]/d[:, 2], H/2 + p[8] - F*d[:, 1]/d[:, 2]]
keys = list(Q); P = np.array([Q[k][0] for k in keys], float); S = np.array([Q[k][1] for k in keys], float); U = np.array([Q[k][2] for k in keys], float); T = np.array([Q[k][3] for k in keys], float)
def res(x):
    X = x[9:].reshape(-1, 3)
    return np.r_[((X-P)/S).ravel(), ((proj(x[:9], X)-U)/T[:, None]).ravel(), x[7:9]/300.]
def rescam(c): return np.r_[((proj(c, P)-U)/3.).ravel(), c[7:9]/300.]
best = None
for D in (12, 20, 35, 60):
    for yaw in (100, 115, 130, 145):
        for pit in (-12, -25):
            y, t = np.radians(yaw), np.radians(pit)
            f = np.array([-np.cos(t)*np.cos(y), np.cos(t)*np.sin(y), np.sin(t)])
            c0 = np.array([6.5, 0, 1.7]) - D*f
            q = least_squares(rescam, np.r_[c0, y, t, 0, np.log(D*100.), 0, 0], x_scale=[1, 1, 1, .1, .1, .1, .1, 50, 50], max_nfev=800)
            if best is None or q.cost < best.cost: best = q
q = best
x0 = np.r_[q.x, P.ravel()]
best = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=4000)
x = best.x; cam = x[:9]; X = x[9:].reshape(-1, 3)
sd = np.sqrt(np.diag(np.linalg.pinv(best.jac.T@best.jac)))[:9]
def ray(uv):
    F = np.exp(cam[6]); d = np.array([(uv[0]-W/2-cam[7])/F, -(uv[1]-H/2-cam[8])/F, 1.0]); return cam[:3], d @ rot(cam[3:6])
def aty(uv, y): C, d = ray(uv); return C + (y-C[1])/d[1]*d
def atz(uv, z): C, d = ray(uv); return C + (z-C[2])/d[2]*d
if __name__ == "__main__":
    print("camera only fit cost %.1f" % q.cost)
    print("chi2 %.1f for %d dof" % (2*best.cost, len(res(x))-len(x)))
    print("camera %.1f %.1f %.1f (sd %.1f %.1f %.1f) yaw %.2f pitch %.2f roll %.2f F %.0f (sd %.0f%%) centre offset %.0f %.0f" % (*cam[:3], *sd[:3], *np.degrees(cam[3:6]), np.exp(cam[6]), 100*sd[6], cam[7], cam[8]))
    for k, q, a, b, p in zip(keys, X, proj(cam, X), U, P): print("  %-20s (%.3f %.3f %.3f) shift mm %4.0f %4.0f %4.0f  px %.1f %.1f" % (k, *q, *(1000*(q-p)), *(a-b)))
