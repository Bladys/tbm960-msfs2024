"""camera resection of the BL7C0508 rear view (TBM 930 N2PD)
frame: X = arm (m, aft +), Y = to the RIGHT of the aircraft, Z = up from ground"""
import numpy as np
from scipy.optimize import least_squares
W, H = 3840, 2560
pts = {
 "tail apex": ((11.311, 0.0, 2.346), (2627.5, 1034.5), 1),
 "fin tip rear top": ((10.50, 0.0, 4.350), (2494.5, 144.5), 1),
 "fin rear top L": ((10.782, -0.035, 4.120), (2518.0, 219.5), 1),
 "fin rear bottom L": ((9.698, -0.085, 2.436), (2369.0, 1000.0), 1.5),
 "main tyre L top": ((5.19, -1.937, 0.4250), (1560.0, 1562.0), 2),
 "main tyre R top": ((5.19, 1.937, 0.425), (2557.0, 1536.0), 2),
 "nose tyre top": ((2.29, 0.0, 0.350), (1957.0, 1520.0), 2),
}
def rot(a):
    yaw, pit, rol = a
    # camera looks towards -X (forward) ; build axes
    f = np.array([-np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)])  # yaw>0 : towards +Y (right)
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f)
    c, s = np.cos(rol), np.sin(rol)
    return np.array([c*r + s*u, -s*r + c*u, f])
def proj(p, X):
    C = p[:3]; R = rot(p[3:6]); F = p[6]
    d = (np.atleast_2d(X) - C) @ R.T
    return np.c_[W/2 + F*d[:, 0]/d[:, 2], H/2 - F*d[:, 1]/d[:, 2]]
A = np.array([v[0] for v in pts.values()]); B = np.array([v[1] for v in pts.values()]); S = np.array([v[2] for v in pts.values()])
def res(p):
    return ((proj(p, A) - B)/S[:, None]).ravel()
best = None
for dist in (6, 9, 12, 16):
    for yaw in (-0.5, -0.2, 0.0, 0.2):
        for F in (2500, 4000, 6000):
            p0 = [11.3 + dist, -3.0, 1.7, yaw, 0.05, 0, F]
            try:
                r = least_squares(res, p0, method="lm", max_nfev=4000)
            except Exception:
                continue
            if best is None or r.cost < best.cost:
                best = r
p = best.x
print("cost", best.cost)
print("camera arm %.2f  y(right) %.2f  z %.2f  yaw %.2f pitch %.2f roll %.2f deg  F %.0f px (%.1f mm FF)" % (p[0], p[1], p[2], *np.degrees(p[3:6]), p[6], p[6]/W*36))
for k, q, b in zip(pts, proj(p, A), B):
    print("%-20s proj %.1f %.1f  meas %.1f %.1f  d %.1f %.1f" % (k, *q, *b, *(q-b)))
np.save("v/cam_bl.npy", p)
def ray(uv):
    R = rot(p[3:6]); d = np.array([(uv[0]-W/2)/p[6], -(uv[1]-H/2)/p[6], 1.0])
    return p[:3], d @ R
def at(uv, axis, val):
    C, d = ray(uv); t = (val - C[axis])/d[axis]; return C + t*d
if __name__ == "__main__":
    print()
    # ventral fins : arm from side view, solve y and z on the plane arm = const
    for name, uv, arm, z in (
        ("L front base", (2196.5, 1448), 8.083, 1.248), ("L front bottom", (2190.0, 1500), 8.193, 1.101),
        ("L rear bottom", (2293.0, 1396), 9.393, 1.494), ("L rear top", (2315, 1310), 9.490, 1.672),
        ("R front base", (2304.0, 1447), 8.083, 1.248), ("R front bottom", (2329.5, 1499), 8.193, 1.101),
        ("R rear bottom", (2451.0, 1392.5), 9.393, 1.494), ("R rear top", (2448.0, 1312), 9.490, 1.672)):
        q = at(uv, 0, arm)
        q2 = at(uv, 2, z)
        print("%-16s on arm %.3f -> y %.3f z %.3f (side view z %.3f)   | on z %.3f -> arm %.3f y %.3f" % (name, arm, q[1], q[2], z, z, q2[0], q2[1]))
