"""calage de poignee_porte_pilote.png (720 x 1080) sur les etiquettes du mur : camera libre"""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as RR
xf = lambda a: np.interp(a, [-141.0, -136.0, -132.4, -125.0, -116.0], [24.05, 23.92, 23.74, 23.66, 23.45])
def arc(c, r, t): t = np.radians(t); a, y = c[0] + r * np.cos(t), c[1] + r * np.sin(t); return np.array([xf(a), y, a])
H, P = (-124.80, 6.13), (-128.12, 6.56)
PTS = [(arc(H, 1.66, 178), (500, 617.7)), (arc(H, 1.05, 178), (517, 611)), (arc(H, 1.66, 115), (520, 494.3)), (arc(H, 1.05, 115), (530, 526)), (arc(H, 1.66, -16), (605.7, 575.7)), (arc(H, 1.05, -16), (589, 583.3)),
       (np.array([23.50, 6.11, -124.83]), (542.3, 596.7)), (np.array([23.50, 6.11 + .565, -124.83]), (541.7, 551.7)), (np.array([23.50, 6.11 - .565, -124.83]), (540.7, 642.3)), (np.array([23.50, 6.11, -124.83 - .565]), (526, 600)), (np.array([23.50, 6.11, -124.83 + .565]), (558.3, 596.7)),
       (arc(P, 2.62, 24), (469.3, 503.3)), (arc(P, 1.97, 24), (446.7, 514)), (arc(P, 2.35, 122.5), (318, 393)), (arc(P, 2.62, 100), (352, 351))]
X = np.array([p[0] for p in PTS]); U = np.array([p[1] for p in PTS], float)
def proj(p, X, c=(360, 540)):
    Y = (X - p[3:6]) @ RR.from_rotvec(p[:3]).as_matrix().T; return np.stack([c[0] + p[6] * 1000 * Y[:, 0] / Y[:, 2], c[1] + p[6] * 1000 * Y[:, 1] / Y[:, 2]], 1)
def rayon(p, uv, c=(360, 540)): d = np.stack([(uv[:, 0] - c[0]) / p[6] / 1000, (uv[:, 1] - c[1]) / p[6] / 1000, np.ones(len(uv))], 1) @ RR.from_rotvec(p[:3]).as_matrix(); return d
best = None; rng = np.random.default_rng(0)
for k in range(400):
    pos = np.array([23.6 - rng.uniform(5, 30), 6 + rng.uniform(-8, 14), -128 + rng.uniform(-25, 10)]); z = np.array([23.6, 6.5, -127.5]) - pos; z /= np.linalg.norm(z); up = RR.from_rotvec(z * rng.uniform(-1.2, 1.2)).apply([0, 1.0, 0]); x = np.cross(z, up); x /= np.linalg.norm(x); x = x * (1 if True else -1); y = np.cross(z, x); R = np.stack([x, y, z]); 
    if np.linalg.det(R) < 0: x = -x; R = np.stack([x, y, z])
    p0 = np.r_[RR.from_matrix(R).as_rotvec(), pos, rng.uniform(.8, 3)]
    try: s = least_squares(lambda p: (proj(p, X) - U).ravel(), p0, loss="soft_l1", f_scale=3, max_nfev=200)
    except Exception: continue
    if (((s.x[3:6] - X) @ [1, 0, 0]) > 0).any() or s.x[6] < 0: continue
    if best is None or s.cost < best.cost: best = s; print(k, round(s.cost, 1), s.x.round(2))
np.save("poi3.npy", best.x); print("rms", np.sqrt(((proj(best.x, X) - U) ** 2).sum(1).mean()).round(2)); print((proj(best.x, X) - U).round(1))
