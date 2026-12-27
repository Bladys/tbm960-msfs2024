"""camera of D-FBNV (TBM 940 MSN 1403) right side photo, 24 Sep 2025, 4032x2688
X arm, Y right +, Z up (drawing frame)"""
import numpy as np
from scipy.optimize import least_squares
W, H = 5184, 3888
# name: prior xyz, sigma xyz (0 = fixed), image, px sigma
Q = {
 "rudder TE top":    ((11.157, 0, 4.350), (.012, .03, .012), (3489, 776), 2),
 "horn LE bottom":   ((10.390, 0, 4.121), (.03, .01, .012), (3055, 821), 3),
 "boot top front":   ((10.235, 0, 4.180), (.012, .005, .012), (2909, 782), 3),
 "boot top rear":    ((10.285, -.045, 4.108), (.012, .015, .012), (2950, 818), 3),
 "boot bottom front":((8.933, 0, 2.873), (.012, .005, .012), (1927, 1619), 3),
 "boot bottom rear": ((9.042, -.07, 2.776), (.012, .015, .012), (2034, 1711), 3),
 "fillet joint foot":((8.754, -.09, 2.447), (.03, .02, .02), (1768, 1970), 4),
 "hinge top":        ((10.780, -.042, 4.112), (.012, .01, .012), (3276, 896), 5),
 "hinge bottom":     ((9.706, -.085, 2.445), (.015, .02, .015), (2553, 2011), 3),
 "VF L front top":   ((8.080, -.163, 1.241), (.02, .012, .02), (1055, 3107), 4),
 "VF L front bottom":((8.190, -.209, 1.097), (.012, .008, .01), (1173, 3259), 3),
 "VF L rear bottom": ((9.402, -.210, 1.485), (.012, .008, .01), (2320, 2854), 3),
 "VF L rear top":    ((9.500, -.176, 1.700), (.015, .01, .015), (2401, 2657), 4),
}
def rot(a):
    yaw, pit, rol = a
    f = np.array([-np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)])
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f); c, s = np.cos(rol), np.sin(rol)
    return np.array([c*r + s*u, -s*r + c*u, f])
def proj(p, X):
    d = (np.atleast_2d(X) - p[:3]) @ rot(p[3:6]).T
    F = np.exp(p[6])
    return np.c_[W/2 + F*d[:, 0]/d[:, 2], H/2 - F*d[:, 1]/d[:, 2]]
keys = list(Q)
PR = np.array([Q[k][0] for k in keys]); SG = np.array([Q[k][1] for k in keys]); UV = np.array([Q[k][2] for k in keys]); PS = np.array([Q[k][3] for k in keys])
def res(x):
    X = x[7:].reshape(-1, 3)
    return np.r_[((X-PR)/SG).ravel(), ((proj(x[:7], X)-UV)/PS[:, None]).ravel()]
best = None
for D in (4, 6, 8, 11):
    # camera on the left side (Y-), looking to the right: yaw = +90
    F = D*700.
    x0 = np.r_[[9.0, -D, 1.7, np.radians(90), np.radians(8), 0.0, np.log(F)], PR.ravel()]
    for sgn in (1,):
        s = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=8000)
        if best is None or s.cost < best.cost: best = s
x = best.x; cam = x[:7]; X = x[7:].reshape(-1, 3)
if __name__ == "__main__":
    print("chi2 %.1f, residuals %d unknowns %d" % (2*best.cost, len(res(x)), len(x)))
    print("camera arm %.1f y %.1f z %.1f  yaw %.2f pitch %.2f roll %.2f  F %.0f px" % (*cam[:3], *np.degrees(cam[3:6]), np.exp(cam[6])))
    for k, q, a, b in zip(keys, X, proj(cam, X), UV): print("  %-20s arm %.3f y %.3f z %.3f   px resid %.1f %.1f" % (k, *q, *(a-b)))
np.save("v/cam_nx.npy", cam)
def ray(uv):
    F = np.exp(cam[6]); d = np.array([(uv[0]-W/2)/F, -(uv[1]-H/2)/F, 1.0]); return cam[:3], d @ rot(cam[3:6])
def aty(uv, y):
    C, d = ray(uv); t = (y-C[1])/d[1]; return C+t*d
