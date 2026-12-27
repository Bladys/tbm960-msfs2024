"""camera + symmetric points with priors, rear view BL7C0508 (TBM 930 N2PD)
X arm (m), Y right +, Z up from ground (drawing frame, LHF level)"""
import numpy as np
from scipy.optimize import least_squares
W, H = 3840, 2560
# name: prior (X,Y,Z), prior sigma, image L, image R (or C for centreline), px sigma
C = {  # centreline points : Y fixed 0
 "tail apex":      ((11.311, 2.346), (.012, .012), (2627.5, 1034.5), 1.0),
 "light centre":   ((11.311, 2.240), (.012, .05), (2624.0, 1080.5), 1.0),
 "fin tip rear top": ((10.500, 4.350), (.02, .01), (2494.5, 144.5), 1.5),
 "nose tyre top":  ((2.290, 0.350), (.02, .20), (1957.0, 1520.0), 2.0),
}
P = {  # pairs, Y half value : L = -Y, R = +Y
 "main tyre top":  ((5.190, 1.937, 0.425), (.02, .012, .20), (1560.0, 1562.0), (2557.0, 1536.0), 2.0),
 "fin rear top":   ((10.782, 0.040, 4.120), (.012, .015, .012), (2518.0, 219.5), None, 1.5),
 "fin rear bottom":((9.698, 0.085, 2.436), (.03, .02, .02), (2369.0, 1000.0), None, 2.0),
 "stab rear outer low": ((10.642, 2.280, 2.420), (.012, .012, .04), (1477.0, 1021.5), None, 1.5),
 "VOR blade rear tip":  ((10.560, 0.200, 3.700), (.30, .03, .50), (2376.0, 515.5), (2551.5, 516.5), 2.0),
 "VOR blade front tip": ((10.350, 0.200, 3.700), (.30, .03, .50), (2344.0, 539.5), None, 2.0),
 "VF front base":  ((8.083, 0.17, 1.248), (.02, .5, .02), (2196.5, 1448.0), (2304.0, 1447.0), 2.5),
 "VF front bottom":((8.193, 0.25, 1.103), (.012, .5, .012), (2190.0, 1500.0), (2329.5, 1499.0), 1.5),
 "VF rear bottom": ((9.393, 0.25, 1.494), (.012, .5, .012), (2293.0, 1396.0), (2451.0, 1392.5), 1.5),
 "VF rear top":    ((9.490, 0.17, 1.672), (.015, .5, .015), (2314.0, 1311.0), (2448.0, 1312.0), 2.0),
}
def rot(a):
    yaw, pit, rol = a
    f = np.array([-np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)])
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f); c, s = np.cos(rol), np.sin(rol)
    return np.array([c*r + s*u, -s*r + c*u, f])
def proj(p, X):
    d = (np.atleast_2d(X) - p[:3]) @ rot(p[3:6]).T
    return np.c_[W/2 + p[6]*d[:, 0]/d[:, 2], H/2 - p[6]*d[:, 1]/d[:, 2]]
ck, pk = list(C), list(P)
x0 = [18.2, -2.5, 2.27, np.radians(8.46), np.radians(-3.27), np.radians(-1.0), 3488.]
for k in ck: x0 += list(C[k][0])
for k in pk: x0 += list(P[k][0])
x0 = np.array(x0)
def unpack(x):
    i = 7; c = {}; q = {}
    for k in ck: c[k] = x[i:i+2]; i += 2
    for k in pk: q[k] = x[i:i+3]; i += 3
    return x[:7], c, q
def res(x, full=False):
    cam, c, q = unpack(x); r = []; info = []
    for k in ck:
        pr, sg, uv, s = C[k]
        r += list((c[k]-np.array(pr))/np.array(sg))
        d = proj(cam, [c[k][0], 0, c[k][1]])[0] - uv
        r += list(d/s); info.append((k, d))
    for k in pk:
        pr, sg, L, R_, s = P[k]
        r += list((q[k]-np.array(pr))/np.array(sg))
        for sd, uv in ((-1, L), (1, R_)):
            if uv is None: continue
            d = proj(cam, [q[k][0], sd*q[k][1], q[k][2]])[0] - uv
            r += list(d/s); info.append((k + (" L" if sd < 0 else " R"), d))
    return (np.array(r), info) if full else np.array(r)
sol = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=20000)
r, info = res(sol.x, True)
cam, c, q = unpack(sol.x)
J = sol.jac; cov = np.linalg.pinv(J.T @ J); sd = np.sqrt(np.diag(cov))
print("chi2 %.1f for %d residuals %d unknowns" % ((r**2).sum(), len(r), len(sol.x)))
print("camera arm %.2f y %.2f z %.2f yaw %.2f pitch %.2f roll %.2f F %.0f px (%.1f mm FF)" % (*cam[:3], *np.degrees(cam[3:6]), cam[6], cam[6]/W*36))
for k, d in info: print("  %-24s residual px %.1f %.1f" % (k, *d))
i = 7
for k in ck: print("  %-22s arm %.3f z %.3f  (sd %.3f %.3f)" % (k, *c[k], *sd[i:i+2])); i += 2
for k in pk: print("  %-22s arm %.3f y %.3f z %.3f  (sd %.3f %.3f %.3f)" % (k, *q[k], *sd[i:i+3])); i += 3
np.save("v/cam_bl.npy", cam)
fb, fl, rb, rt = [q[k] for k in ("VF front base", "VF front bottom", "VF rear bottom", "VF rear top")]
print("front edge y,z", fb[1:], fl[1:], "cant from vertical front %.1f  rear %.1f deg" % (
    np.degrees(np.arctan2(fl[1]-fb[1], fb[2]-fl[2])), np.degrees(np.arctan2(rb[1]-rt[1], rt[2]-rb[2]))))
