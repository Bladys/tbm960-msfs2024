"""camera of the brochure photo guide960 page 42 (TBM 960 in flight, left side), 1520x1105, principal point free"""
import numpy as np
from scipy.optimize import least_squares
W, H = 1520, 1105
def yz(z): return float(np.interp(z, [1.60, 1.80, 1.90, 1.965, 2.0, 2.116, 2.143, 2.267, 2.299], [.677, .672, .667, .661, .654, .625, .616, .572, .562]))
Q = {}
def win(t, a0, a1, pf, pr, pb, pt):
    am = (a0+a1)/2
    Q[t+" front"] = ((a0, -yz(2.116), 2.116), (.010, .015, .04), pf, 1.5); Q[t+" rear"] = ((a1, -yz(2.116), 2.116), (.010, .015, .04), pr, 1.5)
    Q[t+" bottom"] = ((am, -yz(1.965), 1.965), (.05, .012, .010), pb, 1.2); Q[t+" top"] = ((am, -yz(2.267), 2.267), (.05, .015, .010), pt, 1.2)
win("L1", 5.023, 5.287, (715.3, 586), (741.6, 586), (724.2, 606), (734.6, 564.3))
win("L2", 5.637, 5.898, (771.9, 588.6), (798, 588.6), (781.5, 610.3), (790.2, 567.4))
win("L3", 6.421, 6.683, (850.1, 593.8), (877.9, 593.8), (860.5, 615.9), (869.2, 571.3))
Q.update({
 "cockpit win front vertex": ((4.034, -.655, 1.912), (.015, .02, .02), (629.2, 610.3), 1.5),
 "windshield notch": ((3.768, -.668, 1.827), (.015, .015, .015), (603.6, 619.5), 1.5),
 "door knob": ((7.530, -.55, 1.688), (.012, .02, .012), (960.6, 659.6), 1),
 "static port L": ((9.032, -.349, 1.855), (.010, .012, .010), (1152, 647.7), 1),
 "vfL front bottom": ((8.193, -.209, 1.10), (.010, .010, .010), (1068, 751.8), 1.2),
 "vfL rear bottom": ((9.397, -.210, 1.486), (.010, .010, .010), (1211.7, 707.3), 1.2),
 "vfL rear top": ((9.495, -.176, 1.695), (.012, .010, .012), (1229.4, 677), 1.5),
 "vfR front bottom": ((8.193, .209, 1.10), (.010, .010, .010), (1108.9, 751.8), 1.2),
 "vfR rear bottom": ((9.397, .210, 1.486), (.010, .010, .010), (1251.5, 708.4), 1.2),
 "rudder TE top": ((11.157, 0, 4.352), (.010, .015, .010), (1486.3, 265.9), 1.2),
 "horn LE bottom": ((10.430, -.018, 4.142), (.012, .012, .012), (1379.9, 308), 1.5),
 "notch": ((10.819, -.037, 4.113), (.012, .012, .012), (1426.4, 308.5), 1.5),
 "tip top rear": ((10.535, 0, 4.363), (.012, .015, .012), (1392.2, 272.7), 1.5),
 "boot front bottom": ((8.933, 0, 2.877), (.012, .012, .012), (1184.3, 499.3), 1.5),
 "boot rear bottom": ((9.035, -.089, 2.765), (.015, .012, .015), (1189.7, 511.9), 1.5),
 "mid slot": ((10.105, -.084, 3.045), (.012, .012, .012), (1324.7, 473.2), 1.2),
 "grommet": ((9.700, -.099, 2.484), (.010, .010, .010), (1266.6, 556), 1.2),
 "tab hinge top": ((10.535, -.034, 3.116), (.012, .012, .012), (1387.1, 462), 1.5),
 "tab TE top": ((10.703, 0, 3.12), (.012, .012, .012), (1410.2, 460.2), 1.2),
 "rudder front bottom": ((9.705, -.10, 2.463), (.012, .012, .012), (1268.9, 560), 1.5),
 "tab TE bottom": ((10.434, 0, 2.399), (.012, .012, .012), (1367, 572.2), 1.5)})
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
best = None
for D in (12, 20, 35, 60):
    for yaw in (75, 105):
        x0 = np.r_[[7+D*np.cos(np.radians(yaw)), -D, 0.5, np.radians(yaw), np.radians(3), np.radians(8), np.log(D*92.), 0, 0], P.ravel()]
        q = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=4000)
        if best is None or q.cost < best.cost: best = q
x = best.x; cam = x[:9]; X = x[9:].reshape(-1, 3)
sd = np.sqrt(np.diag(np.linalg.pinv(best.jac.T@best.jac)))[:9]
def ray(uv):
    F = np.exp(cam[6]); d = np.array([(uv[0]-W/2-cam[7])/F, -(uv[1]-H/2-cam[8])/F, 1.0]); return cam[:3], d @ rot(cam[3:6])
def aty(uv, y): C, d = ray(uv); return C + (y-C[1])/d[1]*d
if __name__ == "__main__":
    print("chi2 %.1f for %d dof" % (2*best.cost, len(res(x))-len(x)))
    print("camera %.1f %.1f %.1f (sd %.1f %.1f %.1f) yaw %.2f pitch %.2f roll %.2f F %.0f (sd %.0f%%) centre offset %.0f %.0f" % (*cam[:3], *sd[:3], *np.degrees(cam[3:6]), np.exp(cam[6]), 100*sd[6], cam[7], cam[8]))
    for k, q, a, b, p in zip(keys, X, proj(cam, X), U, P): print("  %-26s (%.3f %.3f %.3f) shift mm %4.0f %4.0f %4.0f  px %.1f %.1f" % (k, *q, *(1000*(q-p)), *(a-b)))
