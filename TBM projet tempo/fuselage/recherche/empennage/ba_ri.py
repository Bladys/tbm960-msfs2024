"""camera of D-FBNV (TBM 940 MSN 1403) right side photo, 24 Sep 2025, 4032x2688
X arm, Y right +, Z up (drawing frame)"""
import numpy as np
from scipy.optimize import least_squares
W, H = 6720, 4480
# name: prior xyz, sigma xyz (0 = fixed), image, px sigma
Q = {
 "rudder TE top":    ((11.157, 0, 4.350), (.012, .03, .012), (5281, 1403), 3),
 "horn LE bottom":   ((10.420, -.015, 4.135), (.03, .01, .015), (4963, 1506), 3),
 "boot top front":   ((10.235, 0, 4.180), (.012, .005, .012), (4889, 1512), 3),
 "boot top rear":    ((10.285, -.045, 4.108), (.012, .015, .012), (4906, 1523), 3),
 "boot bottom front":((8.935, 0, 2.875), (.012, .005, .012), (4361, 2028), 3),
 "boot bottom rear": ((9.045, -.07, 2.774), (.012, .015, .012), (4395, 2050), 3),
 "hinge top":        ((10.782, -.040, 4.106), (.015, .01, .015), (5114, 1507), 4),
 "oblique TE end":   ((11.019, -.003, 3.944), (.015, .01, .015), (5215, 1564), 4),
 "grommet":          ((9.702, -.099, 2.485), (.012, .01, .012), (4654, 2130), 4),
 "rudder oblique end":((9.776, -.10, 2.421), (.015, .015, .015), (4695, 2156), 4),
 "fillet screw 3":   ((8.965, -.091, 2.696), (.015, .01, .015), (4363, 2080), 3),
 "fillet screw 5":   ((8.830, -.097, 2.548), (.015, .01, .015), (4306, 2138), 3),
 "static port L":    ((9.030, -.349, 1.857), (.012, .01, .012), (4339, 2338), 3),
 "stab LE outer end":((10.106, -2.41, 2.475), (.02, .02, .025), (4576, 1675), 5),
 "elev TE tip L":    ((10.898, -2.46, 2.49), (.02, .02, .05), (4899, 1659), 4),
 "elev TE tip R":    ((10.898, 2.46, 2.49), (.02, .02, .05), (5404, 2536), 5),
 "wing LE root L":   ((4.327, -.757, 1.08), (.02, .02, .05), (2425, 2735), 6),
 "wing TE root L":   ((6.075, -.80, 1.06), (.02, .04, .05), (3113, 2690), 6),
 "karman tip L":     ((7.000, -.655, 1.150), (.03, .02, .03), (3510, 2643), 5),
 "bag door TR":      ((3.438, -.60, 1.750), (.015, .05, .015), (2091, 2510), 5),
 "bag door BR":      ((3.438, -.62, 1.205), (.015, .05, .015), (2081, 2720), 5),
 "bag door TL":      ((3.062, -.58, 1.750), (.015, .05, .015), (1937, 2523), 5),
 "bag door BL":      ((3.062, -.60, 1.205), (.015, .05, .015), (1927, 2735), 5),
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
    return np.r_[(x[6]-np.log(58240.))/.03, ((X-PR)/SG).ravel(), ((proj(x[:7], X)-UV)/PS[:, None]).ravel()]
best = None
for D in (110, 150, 200):
    # camera on the left side (Y-), looking to the right: yaw = +90
    F = 58240.
    x0 = np.r_[[4.0, -D*.8, 1.7-D*.5, np.radians(88), np.radians(30), np.radians(-5), np.log(F)], PR.ravel()]
    for sgn in (1,):
        s = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=8000)
        if best is None or s.cost < best.cost: best = s
x = best.x; cam = x[:7]; X = x[7:].reshape(-1, 3)
if __name__ == "__main__":
    print("chi2 %.1f, residuals %d unknowns %d" % (2*best.cost, len(res(x)), len(x)))
    print("camera arm %.1f y %.1f z %.1f  yaw %.2f pitch %.2f roll %.2f  F %.0f px" % (*cam[:3], *np.degrees(cam[3:6]), np.exp(cam[6])))
    for k, q, a, b in zip(keys, X, proj(cam, X), UV): print("  %-20s arm %.3f y %.3f z %.3f   px resid %.1f %.1f" % (k, *q, *(a-b)))
np.save("v/cam_ri.npy", cam)
def ray(uv):
    F = np.exp(cam[6]); d = np.array([(uv[0]-W/2)/F, -(uv[1]-H/2)/F, 1.0]); return cam[:3], d @ rot(cam[3:6])
def aty(uv, y):
    C, d = ray(uv); t = (y-C[1])/d[1]; return C+t*d
