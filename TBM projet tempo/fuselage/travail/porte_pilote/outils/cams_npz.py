from relief_test import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as RR
import cam980, cam330
from camhls import phls, _cam, PC
np.savez("c980.npz", R=cam980.R9, pos=cam980._p[3:6], f=cam980._p[6], cx=cam980._p[7], cy=cam980._p[8], w=864, h=1504)
np.savez("c330.npz", R=cam330.R3, pos=cam330.P3[3:6], f=cam330.P3[6], cx=cam330.P3[7], cy=cam330.P3[8], w=960, h=1560)
o, r, u, z, f = _cam(PC); S_ = np.array([-1, 1, -1.0]); R0 = np.array([r * S_, -u * S_, z * S_]); g = np.stack(np.meshgrid([20.5, 22.5, 24.5], np.linspace(-6, 14, 8), np.linspace(-134, -115, 9), indexing="ij"), -1).reshape(-1, 3); q = phls(g); ok = (q[:, 0] > 5) & (q[:, 0] < 640) & (q[:, 1] > 500) & (q[:, 1] < 1078); g, q = g[ok], q[ok]
def pj(p):
    X = (g - o) @ (RR.from_rotvec(p[:3]).as_matrix() @ R0).T; return np.stack([p[4] + p[3] * X[:, 0] / X[:, 2], p[5] + p[3] * X[:, 1] / X[:, 2]], 1)
s = least_squares(lambda p: (pj(p) - q).ravel(), np.r_[0, 0, 0, f, 960, 540], x_scale=[.1, .1, .1, 100, 50, 50]); print("hls : ecart quadratique px", np.sqrt((s.fun ** 2).mean()).round(2), s.x.round(3), len(g))
k = 2.5; np.savez("chls.npz", R=RR.from_rotvec(s.x[:3]).as_matrix() @ R0, pos=o, f=s.x[3] * k, cx=s.x[4] * k, cy=(s.x[5] - 520) * k, w=1550, h=1400)
