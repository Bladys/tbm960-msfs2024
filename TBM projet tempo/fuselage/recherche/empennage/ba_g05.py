"""camera of the brochure photo guide960 page 5 (TBM 960 in flight, from behind left and below), 1463x1048, principal point free"""
import numpy as np
from scipy.optimize import least_squares
W, H = 1463, 1048
Q = {
 "L1 front mid": ((5.023, -.625, 2.116), (.010, .015, .03), (815.0, 507.8), 2.0),
 "L2 front mid": ((5.637, -.625, 2.116), (.010, .015, .03), (856.7, 505.3), 2.0),
 "L3 front mid": ((6.421, -.625, 2.116), (.010, .015, .03), (915.0, 495.5), 2.0),
 "L3 bottom": ((6.552, -.661, 1.965), (.03, .012, .010), (921.5, 514.0), 1.5),
 "door knob": ((7.530, -.55, 1.688), (.012, .02, .012), (995.6, 539.0), 2.5),
 "T bar front": ((6.937, 0, 2.742), (.012, .012, .012), (1023.7, 418.0), 1.5),
 "T bar rear": ((7.210, 0, 2.742), (.012, .012, .012), (1045.8, 415.6), 1.5),
 "static port L": ((9.032, -.349, 1.855), (.010, .012, .010), (1141.9, 503.4), 1.2),
 "vfR front bottom": ((8.193, .209, 1.10), (.010, .010, .010), (1134.3, 622.7), 1.2),
 "vfR rear bottom": ((9.397, .210, 1.486), (.010, .010, .010), (1235.0, 559.9), 1.2),
 "vfR rear top": ((9.495, .176, 1.695), (.012, .010, .012), (1241.7, 527.3), 1.5),
 "vfL front bottom": ((8.193, -.209, 1.10), (.010, .010, .010), (1088.7, 615.3), 1.5),
 "vfL rear bottom": ((9.397, -.210, 1.486), (.010, .010, .010), (1189.3, 551.3), 1.5),
 "vfL rear top": ((9.495, -.176, 1.695), (.012, .010, .012), (1200.5, 527.5), 2.0),
 "horn gap low front": ((10.405, -.018, 4.134), (.012, .012, .012), (1315.7, 176.0), 1.5),
 "tip top rear": ((10.535, 0, 4.363), (.012, .015, .012), (1328.3, 144.7), 1.5),
 "notch": ((10.819, -.037, 4.113), (.012, .012, .012), (1352.0, 168.0), 1.5),
 "VOR root nose": ((9.919, -.05, 3.573), (.012, .015, .012), (1268.4, 262.4), 1.5),
 "VOR outer front": ((9.989, -.21, 3.582), (.012, .015, .012), (1258.0, 258.0), 1.5),
 "VOR outer rear": ((10.262, -.21, 3.573), (.012, .015, .012), (1279.4, 253.0), 1.5),
 "tail end top": ((11.311, 0, 2.346), (.012, .012, .012), (1386.7, 414.6), 1.5),
 "elev tip TE": ((10.898, -2.49, 2.49), (.02, .03, .05), (1063.9, 347.0), 2.0),
 "stab tip front": ((10.13, -2.49, 2.48), (.03, .03, .03), (996.8, 359.0), 2.0)}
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
for D in (15, 25, 45):
    for yaw in (25, 45, 65):
        for pit in (0, 12):
            for rol in (-15, 0, 15):
                y, t = np.radians(yaw), np.radians(pit)
                f = np.array([-np.cos(t)*np.cos(y), np.cos(t)*np.sin(y), np.sin(t)])
                q = least_squares(rescam, np.r_[np.array([7.5, 0, 1.7]) - D*f, y, t, np.radians(rol), np.log(D*90.), 0, 0], x_scale=[1, 1, 1, .1, .1, .1, .1, 50, 50], max_nfev=300)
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
    for k, q, a, b, p in zip(keys, X, proj(cam, X), U, P): print("  %-24s (%.3f %.3f %.3f) shift mm %4.0f %4.0f %4.0f  px %.1f %.1f" % (k, *q, *(1000*(q-p)), *(a-b)))
