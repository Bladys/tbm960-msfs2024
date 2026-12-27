import numpy as np
from scipy.spatial.transform import Rotation as RR
from scipy.optimize import least_squares
def ray(p, uv, f, c=(360, 540)): uv = np.atleast_2d(np.array(uv, float)); d = np.stack([(uv[:, 0] - c[0]) / f, (uv[:, 1] - c[1]) / f, np.ones(len(uv))], 1) @ RR.from_rotvec(p[:3]).as_matrix(); return d
def plan(p, uv, f, x): d = ray(p, uv, f); t = (x - p[3]) / d[:, 0]; return p[3:6] + t[:, None] * d
FACE = [(508.3, 231.7), (528, 238), (541, 254), (547.3, 273.3), (545, 292), (528.3, 340), (480, 447), (413, 560), (340, 706.7), (296.7, 786.7), (276.7, 823), (250, 848), (223.3, 857.7), (200, 838), (187, 812), (184, 800), (186, 775), (191.7, 763), (198, 741.7), (306.7, 560), (436.7, 340), (473, 262)]
CORPS = [(471.7, 238.3), (408.3, 340), (276.7, 560), (266.7, 580), (243.3, 613), (220, 638), (186.7, 660), (156.7, 686.7), (138.3, 726.7), (136, 760), (143.3, 800), (156.7, 826.7)]
def capsule(q, a):                                                                  # q : x0, y0, angle, L, r1, r2
    x0, y0, t, L, r1, r2 = q; u = np.array([np.cos(t), np.sin(t)]); v = np.array([-u[1], u[0]]); P = a - (x0, y0); X, Y = P @ u, np.abs(P @ v); s = (r1 - r2) / L; k = np.sqrt(1 - s * s); z = X * k * 0 + (X + Y * s / k); z = np.clip(z / L, 0, 1); return np.hypot(X - z * L, Y) - (r1 + (r2 - r1) * z)
for f in (900, 1300, 1800, 2600):
    p = np.load("poi4_%d.npy" % f)
    for x in (22.3, 22.7):
        F_ = plan(p, FACE, f, x)[:, [2, 1]]; s = least_squares(lambda q: capsule(q, F_), [-132.5, 6, .6, 5.5, .6, .5]); q = s.x; print("f %d x %.1f  pivot (a %.2f y %.2f) angle %.1f L %.2f r1 %.3f r2 %.3f  total %.2f  rms %.3f" % (f, x, q[0], q[1], np.degrees(q[2]), q[3], q[4], q[5], q[3] + q[4] + q[5], np.sqrt((s.fun ** 2).mean())))
    C = plan(p, CORPS, f, 23.6)[:, [2, 1]]; print("   corps au mur :", C.round(2).tolist())
