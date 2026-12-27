"""camera of D-FBNV (TBM 940 MSN 1403) right side photo, 24 Sep 2025, 4032x2688
X arm, Y right +, Z up (drawing frame)"""
import numpy as np
from scipy.optimize import least_squares
W, H = 3840, 5120
# name: prior xyz, sigma xyz (0 = fixed), image, px sigma
Q = {
 "boot screw 1": ((9.044,.086,2.780),(.012,.008,.012),(671, 1516),3),
 "boot screw 2": ((9.135,.086,2.883),(.012,.008,.012),(574, 1400),3),
 "boot screw 3": ((9.226,.086,2.982),(.012,.008,.012),(476, 1285),3),
 "boot screw 4": ((9.316,.086,3.082),(.012,.008,.012),(378, 1170),3),
 "boot screw 5": ((9.408,.086,3.183),(.012,.008,.012),(281, 1057),3),
 "boot screw 6": ((9.502,.086,3.284),(.012,.008,.012),(185, 944),3),
 "boot screw 7": ((9.593,.086,3.386),(.012,.008,.012),(90, 832),3),
 "fillet screw 1": ((8.965,0.069,2.825),(.012,.008,.012),(770, 1451),3),
 "fillet screw 2": ((9.031,0.089,2.767),(.012,.008,.012),(687, 1532),3),
 "fillet screw 3": ((8.965,0.091,2.696),(.012,.008,.012),(762, 1618),3),
 "fillet screw 4": ((8.898,0.094,2.622),(.012,.008,.012),(837, 1707),3),
 "fillet screw 5": ((8.830,0.097,2.548),(.012,.008,.012),(914, 1796),3),
 "fillet screw 6": ((8.762,0.099,2.472),(.012,.008,.012),(991, 1888),3),
 "fillet screw 7": ((8.664,0.100,2.453),(.012,.008,.012),(1100, 1901),3),
 "static port R": ((9.028,.349,1.857),(.012,.01,.012),(531,2710),3),
 "VHF base LE": ((6.804,0,2.503),(.02,.01,.015),(3488,1598),4),
 "VHF base TE": ((6.924,0,2.501),(.02,.01,.015),(3325,1615),4),
 "VHF top LE": ((6.937,0,2.742),(.02,.01,.015),(3287,1262),4),
 "VHF top rear": ((7.210,0,2.742),(.02,.01,.02),(2915,1315),4),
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
    F = D*1000.
    x0 = np.r_[[6.5, D, 2.0, np.radians(-90+10), 0.0, 0.0, np.log(F)], PR.ravel()]
    for sgn in (1,):
        s = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=8000)
        if best is None or s.cost < best.cost: best = s
x = best.x; cam = x[:7]; X = x[7:].reshape(-1, 3)
if __name__ == "__main__":
    print("chi2 %.1f, residuals %d unknowns %d" % (2*best.cost, len(res(x)), len(x)))
    print("camera arm %.1f y %.1f z %.1f  yaw %.2f pitch %.2f roll %.2f  F %.0f px" % (*cam[:3], *np.degrees(cam[3:6]), np.exp(cam[6])))
    for k, q, a, b in zip(keys, X, proj(cam, X), UV): print("  %-20s arm %.3f y %.3f z %.3f   px resid %.1f %.1f" % (k, *q, *(a-b)))
np.save("v/cam_nr.npy", cam)
def ray(uv):
    F = np.exp(cam[6]); d = np.array([(uv[0]-W/2)/F, -(uv[1]-H/2)/F, 1.0]); return cam[:3], d @ rot(cam[3:6])
def aty(uv, y):
    C, d = ray(uv); t = (y-C[1])/d[1]; return C+t*d
