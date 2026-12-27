"""camera of photo p9_13 (TBM 850 MSN 647, right side from the rear). X arm, Y right +, Z up, drawing frame"""
import numpy as np
from scipy.optimize import least_squares
W, H = 1379, 776; R0 = np.hypot(W, H)/2
def yz(z): return float(np.interp(z, [1.60, 1.80, 1.90, 1.965, 2.0, 2.116, 2.143, 2.267, 2.299], [.677, .672, .667, .661, .654, .625, .616, .572, .562]))
def win(tag, a0, a1, pr, pf, pb, pt, dy=0.0):
    zb, zt, zm = 1.965, 2.267, 2.116; am = (a0+a1)/2
    return {tag+" rear": ((a1, yz(zm)-dy, zm), (.010, .015, .04), pr, .8), tag+" front": ((a0, yz(zm)-dy, zm), (.010, .015, .04), pf, .8),
            tag+" bottom": ((am, yz(zb)-dy, zb), (.05, .012, .010), pb, .7), tag+" top": ((am, yz(zt)-dy, zt), (.05, .015, .010), pt, .7)}
Q = {}
Q.update(win("W4", 6.833, 7.092, (564.2, 325), (614.3, 325), (585, 360), (588, 290), .035))
Q.update(win("W3", 6.250, 6.509, (669.5, 318), (711.4, 318), (690, 350), (685, 285.6), .005))
Q.update(win("W2", 5.637, 5.898, (758, 313), (793.3, 313), (776, 342), (765, 282.5)))
Q.update(win("W1", 5.023, 5.287, (835.2, 305), (865, 305), (849, 333.2), (842, 276.6)))
Q["exit front"] = ((5.503, .637, 2.077), (.012, .015, .05), (811.5, 320), .8)
Q["cockpit rear"] = ((4.766, .625, 2.10), (.015, .02, .06), (890.3, 302), 1.2); Q["cockpit vertex"] = ((4.034, .655, 1.912), (.015, .02, .03), (968.7, 329), 1.2)
Q["static R"] = ((9.028, .350, 1.861), (.010, .012, .010), (110.5, 428.5), .8)
Q["louvre top rear"] = ((8.485, .45, 1.637), (.015, .02, .015), (270, 467.6), 1.2); Q["louvre top front"] = ((8.207, .47, 1.590), (.015, .02, .015), (342, 474), 1.2)
Q["louvre bot front"] = ((8.180, .42, 1.435), (.02, .03, .03), (338, 516.6), 1.5); Q["louvre bot rear"] = ((8.435, .40, 1.490), (.02, .03, .03), (264.6, 511.8), 1.5)
Q["VF R front bottom"] = ((8.192, .209, 1.098), (.012, .012, .015), (326.5, 586.8), 1.2); Q["VF R front top"] = ((8.075, .163, 1.242), (.015, .02, .02), (340, 551.5), 1.5)
Q["VF joint bottom"] = ((9.131, .209, 1.398), (.02, .015, .02), (76.6, 558.2), 1.5)
Q["ELT rear"] = ((8.925, .385, 2.12), (.02, .03, .05), (134.6, 350), 1); Q["ELT front"] = ((8.775, .405, 2.12), (.02, .03, .05), (179.8, 350), 1)
Q["ELT bottom"] = ((8.85, .40, 2.060), (.05, .03, .015), (157, 368.5), 1); Q["ELT top"] = ((8.85, .385, 2.187), (.05, .03, .015), (157, 335), 1)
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
best0 = None
import sys
for D in (6., 9.):
    for back in (12., 16.):
        x1 = np.r_[[back, D, 1.8, np.arctan2(-(D-.6), -(back-7.0)*-1) , 0., 0., np.log(1100.), 0.], P.ravel()]
        # yaw convention: f=(-cos yaw, sin yaw): looking forward (-X) and to the left (-Y)
        x1[3] = np.arctan2(-(D-.6), (back-7.0))
        r = least_squares(res, x1, x_scale=np.maximum(np.abs(x1), .05), max_nfev=80)
        if best0 is None or r.cost < best0.cost: best0 = r
x0 = best0.x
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
