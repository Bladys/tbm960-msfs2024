"""camera of photo p3_0 (TBM 850 MSN 647, right side). X arm, Y right +, Z up, drawing frame"""
import numpy as np
from scipy.optimize import least_squares
W, H = 1379, 776; R0 = np.hypot(W, H)/2
def yz(z): return float(np.interp(z, [1.60, 1.80, 1.90, 1.965, 2.0, 2.116, 2.143, 2.267, 2.299], [.677, .672, .667, .661, .654, .625, .616, .572, .562]))
def win(tag, a0, a1, pr, pf, pb, pt, dy=0.0):
    zb, zt, zm = 1.965, 2.267, 2.116; am = (a0+a1)/2
    return {tag+" rear": ((a1, yz(zm)-dy, zm), (.010, .015, .04), pr, .8), tag+" front": ((a0, yz(zm)-dy, zm), (.010, .015, .04), pf, .8),
            tag+" bottom": ((am, yz(zb)-dy, zb), (.05, .012, .010), pb, .7), tag+" top": ((am, yz(zt)-dy, zt), (.05, .015, .010), pt, .7)}
Q = {}
Q.update(win("W4", 6.833, 7.092, (773, 230), (812.3, 230), (790, 254), (797, 200.2), .035))
Q.update(win("W3", 6.250, 6.509, (867, 228), (912.7, 228), (885, 253.7), (895, 196.8), .005))
Q.update(win("W2", 5.637, 5.898, (973, 225), (1023.5, 225), (993, 252.5), (1002, 193)))
Q.update(win("W1", 5.023, 5.287, (1089, 220), (1145.3, 220), (1112, 249.3), (1122, 186.7)))
Q["exit rear"] = ((5.982, .642, 2.055), (.012, .015, .05), (956.6, 235), .8); Q["exit front"] = ((5.503, .642, 2.055), (.012, .015, .05), (1044.9, 235), .8)
Q["cockpit rear"] = ((4.766, .625, 2.10), (.015, .02, .06), (1198.3, 220), 1); Q["cockpit vertex"] = ((4.034, .655, 1.912), (.015, .02, .02), (1372, 251.5), 1)
S = [(9.135, 2.883, 553, 127.5), (9.226, 2.982, 542.6, 114.5), (9.316, 3.082, 531.8, 101.4), (9.408, 3.183, 522.4, 88.5), (9.502, 3.284, 512.4, 75.4), (9.593, 3.386, 502.3, 62.2), (9.708, 3.511, 490.5, 46.5), (9.823, 3.637, 478.5, 31.5)]
for i, (a, z, u, v) in enumerate(S): Q["boot %d" % (i+2)] = ((a, float(np.interp(z, [2.7, 3.1, 3.5, 3.85], [.084, .084, .071, .052]))-.012, z), (.010, .015, .010), (u, v), .6)
Q["slot"] = ((10.108, .078, 3.045), (.012, .012, .015), (449.7, 113), 1); 
for i, (a, z, u, v) in enumerate([(10.124, 3.005, 449.5, 117.5), (10.088, 2.944, 453.5, 125), (10.049, 2.884, 457.6, 133)]): Q["rud screw %d" % i] = ((a, .08, z), (.012, .012, .012), (u, v), .7)
Q["tab hinge top"] = ((10.548, .035, 3.120), (.015, .015, .012), (407.6, 107), 1)
Q["rud low corner"] = ((9.705, .095, 2.463), (.012, .012, .012), (490.5, 189), 1)
Q["grommet"] = ((9.698, .10, 2.483), (.012, .012, .012), (492, 186), 1)
Q["VOR rear tip"] = ((10.268, .21, 3.570), (.02, .012, .012), (419.6, 43), 1)
Q["static R"] = ((9.028, .350, 1.861), (.010, .012, .010), (544.7, 270), 1)
Q["louvre top rear"] = ((8.49, .45, 1.637), (.02, .02, .02), (602.3, 303.5), 1.2); Q["louvre top front"] = ((8.205, .47, 1.586), (.02, .02, .02), (632.5, 311), 1.2)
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
keys = list(Q); P = np.array([Q[k][0] for k in keys], float); Sg = np.array([Q[k][1] for k in keys], float); U = np.array([Q[k][2] for k in keys], float); T = np.array([Q[k][3] for k in keys], float)
def res(x):
    X = x[8:].reshape(-1, 3); return np.concatenate([((X-P)/Sg).ravel(), ((proj(x[:8], X)-U)/T[:, None]).ravel(), [x[7]/.05]])
import os
x0 = np.r_[[4.12, 6.64, 1.97, np.radians(-120.67), np.radians(-6.90), np.radians(-0.64), np.log(1115.), -.0018], P.ravel()]
best = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=60)
cam = best.x[:8]; X = best.x[8:].reshape(-1, 3)
J = best.jac; C = np.linalg.pinv(J.T@J); sd = np.sqrt(np.diag(C))[:8]
def ray(uv):
    F = np.exp(cam[6]); a = np.array([uv[0]-W/2, -(uv[1]-H/2)], float); q = a.copy()
    for _ in range(20): q = a/(1+cam[7]*(q@q)/R0**2)
    return cam[:3], np.array([q[0]/F, q[1]/F, 1.0]) @ rot(cam[3:6])
def aty(uv, y): C, d = ray(uv); return C + (y-C[1])/d[1]*d
if __name__ == "__main__":
    print("chi2 %.1f dof %d" % (2*best.cost, len(res(best.x))-len(best.x)))
    print("camera %.2f %.2f %.2f (sd %.2f %.2f %.2f) yaw %.2f pitch %.2f roll %.2f F %.0f (sd %.1f%%) k %.4f" % (*cam[:3], *sd[:3], *np.degrees(cam[3:6]), np.exp(cam[6]), 100*sd[6], cam[7]))
    for k, a, p, u, v in zip(keys, X, P, proj(cam, X), U): print("  %-18s (%.3f %.3f %.3f) shift mm %5.0f %5.0f %5.0f  px %.1f %.1f" % (k, *a, *(1000*(a-p)), *(u-v)))
