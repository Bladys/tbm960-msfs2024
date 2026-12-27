"""camera of D-FBNV (TBM 940 MSN 1403) right side photo, 24 Sep 2025, 4032x2688
X arm, Y right +, Z up (drawing frame)"""
import numpy as np
from scipy.optimize import least_squares
W, H = 6000, 4000
# name: prior xyz, sigma xyz (0 = fixed), image, px sigma
Q = {
 "boot screw 1": ((10.246,0.046,4.100),(.012,.010,.012),(1983, 1240),3),
 "boot screw 2": ((10.150,0.049,3.995),(.012,.010,.012),(2007, 1270),3),
 "boot screw 3": ((10.054,0.052,3.891),(.012,.010,.012),(2028, 1300),3),
 "boot screw 4": ((9.823,0.064,3.637),(.012,.010,.012),(2078, 1375),3),
 "boot screw 5": ((9.708,0.070,3.511),(.012,.010,.012),(2105, 1413),3),
 "boot screw 6": ((9.593,0.076,3.386),(.012,.010,.012),(2132, 1451),3),
 "boot screw 7": ((9.502,0.080,3.284),(.012,.010,.012),(2154, 1482),3),
 "boot screw 8": ((9.408,0.082,3.183),(.012,.010,.012),(2176, 1513.5),3),
 "boot screw 9": ((9.316,0.084,3.082),(.012,.010,.012),(2198, 1545.5),3),
 "boot screw 10": ((9.226,0.086,2.982),(.012,.010,.012),(2220.5, 1577.5),3),
 "boot screw 11": ((9.135,0.086,2.883),(.012,.010,.012),(2242, 1609),3),
 "boot screw 12": ((9.044,0.087,2.780),(.012,.010,.012),(2265, 1641),3),
 "fillet screw 1": ((8.965,0.069,2.825),(.012,.010,.012),(2290, 1625),3),
 "fillet screw 2": ((9.031,0.089,2.767),(.012,.010,.012),(2269, 1645),3),
 "fillet screw 3": ((8.965,0.091,2.696),(.012,.010,.012),(2285, 1669.6),3),
 "fillet screw 4": ((8.898,0.094,2.622),(.012,.010,.012),(2302.4, 1694.4),3),
 "fillet screw 5": ((8.830,0.097,2.548),(.012,.010,.012),(2319.6, 1718.8),3),
 "fillet screw 6": ((8.762,0.099,2.472),(.012,.010,.012),(2336.8, 1743.6),3),
 "fillet screw 7": ((8.664,0.100,2.453),(.012,.010,.012),(2362.4, 1748.4),3),
 "fillet screw 8": ((8.353,0.090,2.468),(.012,.010,.012),(2447, 1737),3),
 "fillet screw 9": ((8.038,0.075,2.482),(.012,.010,.012),(2535, 1727),3),
 "static port R": ((9.028, 0.349, 1.86),(.012,.012,.012),(2204.8, 1960),4),
 "grommet": ((9.702, 0.099, 2.485),(.012,.012,.012),(2102, 1755),4),
 "slot": ((10.11, 0.084, 3.045),(.012,.012,.012),(2010, 1577),4),
 "rud screw A": ((10.128, 0.084, 3.008),(.012,.012,.012),(2006, 1589),4),
 "rud screw B": ((10.09, 0.084, 2.947),(.012,.012,.012),(2015, 1608),4),
 "rud screw C": ((10.052, 0.085, 2.888),(.012,.012,.012),(2024, 1627),4),
 "rudder TE top": ((11.157, 0, 4.35),(.012,.012,.012),(1790, 1194),4),
 "notch": ((10.819, 0.037, 4.113),(.012,.012,.012),(1863, 1254),5),
 "horn LE bottom": ((10.43, 0.018, 4.142),(.012,.012,.012),(1948, 1236),4),
 "horn front top": ((10.548, 0.013, 4.357),(.012,.012,.012),(1922, 1172),5),
 "boot top front": ((10.232, 0, 4.175),(.012,.012,.012),(1998, 1223),4),
 "tab top TE": ((10.703, 0.002, 3.122),(.012,.012,.012),(1888, 1569),4),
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
for D in (8, 12, 18, 25):
    # camera on the left side (Y-), looking to the right: yaw = +90
    F = D*420.
    x0 = np.r_[[3.0, D, 1.7, np.radians(-120), np.radians(3), 0.0, np.log(F)], PR.ravel()]
    for sgn in (1,):
        s = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=8000)
        if best is None or s.cost < best.cost: best = s
x = best.x; cam = x[:7]; X = x[7:].reshape(-1, 3)
if __name__ == "__main__":
    print("chi2 %.1f, residuals %d unknowns %d" % (2*best.cost, len(res(x)), len(x)))
    print("camera arm %.1f y %.1f z %.1f  yaw %.2f pitch %.2f roll %.2f  F %.0f px" % (*cam[:3], *np.degrees(cam[3:6]), np.exp(cam[6])))
    for k, q, a, b in zip(keys, X, proj(cam, X), UV): print("  %-20s arm %.3f y %.3f z %.3f   px resid %.1f %.1f" % (k, *q, *(a-b)))
np.save("v/cam_hf.npy", cam)
def ray(uv):
    F = np.exp(cam[6]); d = np.array([(uv[0]-W/2)/F, -(uv[1]-H/2)/F, 1.0]); return cam[:3], d @ rot(cam[3:6])
def aty(uv, y):
    C, d = ray(uv); t = (y-C[1])/d[1]; return C+t*d
