"""camera of D-FBNV (TBM 940 MSN 1403) right side photo, 24 Sep 2025, 4032x2688
X arm, Y right +, Z up (drawing frame)"""
import numpy as np
from scipy.optimize import least_squares
W, H = 4032, 2688
# name: prior xyz, sigma xyz (0 = fixed), image, px sigma
Q = {
 "rudder TE top":    ((11.157, 0, 4.350), (.012, .02, .012), (419.5, 391), 1.5),
 "horn LE bottom":   ((10.371, 0, 4.121), (.012, .01, .012), (658.5, 486), 1.5),
 "boot top front":   ((10.242, 0, 4.186), (.012, .005, .012), (727, 490), 2),
 "boot bottom front":((8.933, 0, 2.877), (.012, .005, .012), (1092, 931), 2),
 "boot bottom rear": ((9.047, .07, 2.776), (.012, .02, .012), (1054, 947), 2),
 "boot top rear":    ((10.292, .045, 4.110), (.012, .015, .012), (710, 498), 2),
 "hinge top":        ((10.782, .042, 4.116), (.012, .01, .012), (540, 481), 2),
 "hinge bottom":     ((9.698, .085, 2.436), (.015, .02, .02), (815, 1023), 2),
 "tail apex":        ((11.311, 0, 2.346), (.012, .005, .012), (284, 1022), 1.5),
 "VHF base front":   ((6.790, 0, 2.505), (.03, .01, .01), (1768, 1096), 3),
 "VHF base rear":    ((6.920, 0, 2.505), (.03, .01, .01), (1737, 1094), 3),
 "VHF top rear tip": ((7.200, 0, 2.750), (.03, .01, .02), (1655, 1024), 2),
 "nose tip":         ((0.567, 0, 1.493), (.015, .005, .012), (3769, 1618), 1.5),
 "VF R rear top":    ((9.495, .176, 1.700), (.015, .01, .02), (848, 1256), 2),
 "VF R rear bottom": ((9.404, .210, 1.485), (.012, .008, .01), (876, 1328), 2),
 "VF R front bottom":((8.194, .209, 1.097), (.012, .008, .01), (1258, 1486), 2),
 "VF R front top":   ((8.082, .163, 1.241), (.02, .01, .02), (1300, 1450), 2.5),
 "VF L rear bottom": ((9.404, -.210, 1.485), (.012, .008, .01), (891, 1369), 2),
 "VF L front bottom":((8.194, -.209, 1.097), (.012, .008, .01), (1277, 1521), 2),
 "VF L front top":   ((8.082, -.163, 1.241), (.02, .01, .02), (1312, 1480), 2.5),
 "stab tip LE":      ((10.108, 2.45, 2.480), (.02, .04, .03), (602, 760), 2.5),
 "static port R":    ((9.030, .350, 1.861), (.010, .012, .010), (1009, 1206), 1.5),
 "grommet":          ((9.701, .099, 2.485), (.010, .010, .010), (820, 1015), 1.5),
 "mid slot":         ((10.108, .084, 3.045), (.012, .012, .012), (713, 824), 2),
 "rud screw A":      ((10.126, .084, 3.009), (.012, .012, .012), (701, 839), 2),
 "W4 rear":          ((7.100, .592, 2.110), (.012, .015, .05), (1633.6, 1168.8), 1.5),
 "W4 front":         ((6.842, .592, 2.100), (.012, .015, .05), (1722.8, 1168.8), 1.5),
 "W4 bottom":        ((6.970, .626, 1.962), (.05, .015, .010), (1671.4, 1215.6), 1.5),
 "W4 top":           ((6.970, .537, 2.268), (.05, .015, .010), (1682.9, 1125.8), 1.5),
 "W3 rear":          ((6.508, .620, 2.110), (.012, .015, .05), (1835.3, 1186.2), 1.5),
 "W3 bottom":        ((6.380, .656, 1.962), (.05, .015, .010), (1870.5, 1232.5), 1.5),
 "W3 top":           ((6.380, .567, 2.268), (.05, .015, .010), (1879.8, 1142.7), 1.5),
 "cockpit vertex":   ((4.036, .655, 1.912), (.015, .02, .02), (2641.6, 1309.7), 2),
 "windshield notch": ((3.769, .667, 1.824), (.015, .015, .015), (2705.7, 1359.4), 2),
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
for D in (60, 120, 200):
    # camera on the right side (Y+), looking to the left (-Y): yaw = -90 deg
    F = D*320.
    x0 = np.r_[[5.5, D, 1.7-0.3*D, np.radians(-90), np.radians(15), np.radians(8), np.log(F)], PR.ravel()]
    for sgn in (1,):
        s = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=8000)
        if best is None or s.cost < best.cost: best = s
x = best.x; cam = x[:7]; X = x[7:].reshape(-1, 3)
if __name__ == "__main__":
    print("chi2 %.1f, residuals %d unknowns %d" % (2*best.cost, len(res(x)), len(x)))
    print("camera arm %.1f y %.1f z %.1f  yaw %.2f pitch %.2f roll %.2f  F %.0f px" % (*cam[:3], *np.degrees(cam[3:6]), np.exp(cam[6])))
    for k, q, a, b in zip(keys, X, proj(cam, X), UV): print("  %-20s arm %.3f y %.3f z %.3f   px resid %.1f %.1f" % (k, *q, *(a-b)))
np.save("v/cam_dt.npy", cam)
def ray(uv):
    F = np.exp(cam[6]); d = np.array([(uv[0]-W/2)/F, -(uv[1]-H/2)/F, 1.0]); return cam[:3], d @ rot(cam[3:6])
def aty(uv, y):
    C, d = ray(uv); t = (y-C[1])/d[1]; return C+t*d
