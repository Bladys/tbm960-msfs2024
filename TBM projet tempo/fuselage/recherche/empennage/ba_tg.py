"""camera of photo usine/tgl1 (bare fuselage TBM 910/930, The Good Life, 6 Mar 2018), left side, 1600x1026. X arm, Y right +, Z up, drawing frame"""
import numpy as np
from scipy.optimize import least_squares
W, H = 1600, 1026
def yz(z): return float(np.interp(z, [1.0, 1.067, 1.132, 1.197, 1.262, 1.327, 1.45, 1.60, 1.80, 1.90, 1.965, 2.0, 2.116, 2.143, 2.267, 2.299, 2.376], [.440, .538, .590, .622, .648, .661, .672, .677, .672, .667, .661, .654, .625, .616, .572, .562, .48]))
Q = {}
def win(tag, a0, a1, uf, ur, vt, vb, side, dy=0.0, s=1.0):
    zm = 2.116; am = (a0+a1)/2; um = (uf+ur)/2; vm = (vt+vb)/2
    Q[tag+" centre x"] = ((am, side*(yz(zm)-dy), zm), (.008, .02, .02), (um, vm), .7*s)
    Q[tag+" top"] = ((am, side*(yz(2.27)-dy), 2.270), (.04, .02, .012), (um, vt), .8*s); Q[tag+" bottom"] = ((am, side*(yz(1.962)-dy), 1.962), (.04, .02, .012), (um, vb), .8*s)
win("W1L", 5.023, 5.287, 639.9, 675.2, 512, 554.4, -1); win("W2L", 5.637, 5.898, 718.0, 755.9, 511.7, 554.8, -1)
win("W3R", 6.250, 6.509, 799.6, 834.0, 513.6, 554.6, 1, .02, 1.3); win("W4R", 6.833, 7.092, 873.0, 907.3, 513.3, 554.0, 1, .035, 1.2)
Q["bag front"] = ((3.062, -.62, 1.50), (.015, .03, .05), (387.6, 620), 1.2); Q["bag rear"] = ((3.438, -.64, 1.50), (.015, .03, .05), (435.2, 620), 1.2)
Q["bag top"] = ((3.25, -.62, 1.750), (.04, .03, .015), (411, 585), 1.3); Q["bag bottom"] = ((3.25, -.62, 1.205), (.04, .03, .015), (411, 654.3), 1.3)
R = [(5.368, 1.314, 685, 639.5), (5.202, 1.310, 664, 639.8), (5.032, 1.309, 643, 640.2), (4.875, 1.306, 620.5, 641)]
for i, (a, z, u, v) in enumerate(R): Q["tab %d" % i] = ((a, -.664, z), (.010, .010, .012), (u, v), 1.0)
Q["joint strip"] = ((5.549, -.666, 1.313), (.012, .012, .02), (708.2, 640), 1.2)
Q["belly 3.8"] = ((3.80, -.25, .893), (.1, .1, .012), (481, 686.5), 1.2); Q["belly 5.1"] = ((5.10, -.25, .893), (.1, .1, .012), (650, 686.8), 1.2)
Q["roof 4.9"] = ((4.90, 0, 2.518), (.05, .02, .012), (627, 485.3), 1.0); Q["roof 5.6"] = ((5.60, 0, 2.512), (.05, .02, .012), (715, 485.4), 1.0)
Q["lap 9.4"] = ((9.426, -.30, 1.861), (.03, .04, .012), (1199.5, 561), 1.3); Q["lap 8.3"] = ((8.30, -.47, 1.641), (.05, .04, .012), (1062, 591.5), 1.3); Q["lap 8.9"] = ((8.90, -.38, 1.758), (.05, .04, .012), (1133, 576), 1.3)
Q["keel 9.8"] = ((9.80, 0, 1.778), (.05, .05, .012), (1246, 571), 1.2); Q["keel 10.2"] = ((10.20, 0, 1.898), (.05, .05, .012), (1296, 555.5), 1.2)
def rot(a):
    yaw, pit, rol = a
    f = np.array([-np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)])
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f); c, s = np.cos(rol), np.sin(rol)
    return np.array([c*r + s*u, -s*r + c*u, f])
def proj(p, X):
    d = (np.atleast_2d(X) - p[:3]) @ rot(p[3:6]).T; F = np.exp(p[6])
    return np.c_[W/2 + p[7] + F*d[:, 0]/d[:, 2], H/2 + p[8] - F*d[:, 1]/d[:, 2]]
N = 9
keys = list(Q); P = np.array([Q[k][0] for k in keys], float); Sg = np.array([Q[k][1] for k in keys], float); U = np.array([Q[k][2] for k in keys], float); T = np.array([Q[k][3] for k in keys], float)
def res(x):
    X = x[N:].reshape(-1, 3); return np.concatenate([((X-P)/Sg).ravel(), ((proj(x[:N], X)-U)/T[:, None]).ravel(), [x[7]/40., x[8]/60.]])
best = None
for D in (12., 25.):
    x0 = np.r_[[6.3, -D, 1.2, np.radians(90), 0., 0., np.log(129.6*D), 0., 0.], P.ravel()]
    r = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=200)
    if best is None or r.cost < best.cost: best = r
cam = best.x[:N]; X = best.x[N:].reshape(-1, 3)
J = best.jac; C = np.linalg.pinv(J.T@J); sd = np.sqrt(np.diag(C))[:N]
def ray(uv):
    F = np.exp(cam[6]); return cam[:3], np.array([(uv[0]-W/2-cam[7])/F, -(uv[1]-H/2-cam[8])/F, 1.0]) @ rot(cam[3:6])
def aty(uv, y): C, d = ray(uv); return C + (y-C[1])/d[1]*d
if __name__ == "__main__":
    print("chi2 %.1f dof %d" % (2*best.cost, len(res(best.x))-len(best.x)))
    print("camera %.2f %.2f %.2f (sd %.2f %.2f %.2f) yaw %.2f pitch %.2f roll %.2f F %.0f (sd %.1f%%) pp %.0f %.0f" % (*cam[:3], *sd[:3], *np.degrees(cam[3:6]), np.exp(cam[6]), 100*sd[6], cam[7], cam[8]))
    for k, a, p, u, v in zip(keys, X, P, proj(cam, X), U): print("  %-14s (%.3f %.3f %.3f) shift mm %5.0f %5.0f %5.0f  px %.1f %.1f" % (k, *a, *(1000*(a-p)), *(u-v)))
