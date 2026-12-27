"""camera of the brochure photo guide960 page 6 (TBM from overhead), 1524x1052, principal point free"""
import numpy as np
from scipy.optimize import least_squares
W, H = 1524, 1052
Q = {
 "L1 centre": ((5.155, -.625, 2.116), (.010, .015, .015), (729.8, 482.3), 1.0),
 "L2 centre": ((5.768, -.625, 2.116), (.010, .015, .015), (746.7, 519.7), 1.0),
 "L3 centre": ((6.552, -.625, 2.116), (.010, .015, .015), (769.6, 567.0), 1.0),
 "tail end": ((11.311, 0, 2.30), (.015, .015, .04), (946.0, 848.5), 1.5),
 "T bar rear": ((7.210, 0, 2.742), (.012, .012, .012), (827.9, 574.9), 1.2),
 "boot front bottom": ((8.933, 0, 2.877), (.012, .012, .012), (877.0, 681.0), 1.2),
 "boot front top": ((10.242, 0, 4.186), (.02, .015, .02), (910.5, 721.5), 1.5),
 "rudder TE top": ((11.157, 0, 4.352), (.010, .015, .010), (940.0, 778.0), 1.2),
 "VOR R rear outer": ((10.270, .21, 3.570), (.012, .015, .012), (927.0, 735.6), 1.5),
 "VOR R front outer": ((9.989, .21, 3.582), (.015, .015, .015), (921.0, 720.0), 2.0),
 "elev gap L outer": ((10.652, -2.27, 2.47), (.015, .03, .05), (771.0, 859.0), 1.2),
 "elev gap R outer": ((10.652, 2.27, 2.47), (.015, .03, .05), (1080.0, 739.4), 1.2),
 "elev tip TE L": ((10.900, -2.47, 2.47), (.015, .03, .06), (767.0, 879.0), 1.5),
 "elev tip TE R": ((10.900, 2.47, 2.47), (.015, .03, .06), (1099.6, 754.4), 1.5),
 "stab tip LE L": ((10.115, -2.47, 2.49), (.015, .03, .05), (741.0, 831.0), 1.5),
 "stab tip LE R": ((10.115, 2.47, 2.49), (.015, .03, .05), (1079.0, 700.5), 1.5)}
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
for D in (20, 40):
    for yaw in np.radians(range(0, 360, 45)):
        for pit in np.radians((-60, -80)):
            for rol in np.radians(range(-180, 180, 45)):
                f = np.array([-np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)])
                c0 = np.array([6.5, 0, 1.7]) - D*f
                q = least_squares(rescam, np.r_[c0, yaw, pit, rol, np.log(D*70.), 0, 0], x_scale=[1, 1, 1, .1, .1, .1, .1, 50, 50], max_nfev=60)
                if best is None or q.cost < best.cost: best = q
q = least_squares(rescam, best.x, x_scale=[1, 1, 1, .1, .1, .1, .1, 50, 50], max_nfev=2000)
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
