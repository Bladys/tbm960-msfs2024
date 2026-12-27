"""calage de poignee_porte_pilote.png : focale imposee, rotation propre des deux etiquettes libre, centre du HOLD fixe, PULL deplacable"""
import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as RR
xf = lambda a: np.interp(a, [-141.0, -136.0, -132.4, -125.0, -116.0], [24.05, 23.92, 23.74, 23.66, 23.45])
def arc(c, r, t): t = np.radians(t); a, y = c[0] + r * np.cos(t), c[1] + r * np.sin(t); return np.array([xf(a), y, a])
H, P = (-124.80, 6.13), (-128.12, 6.56)
OH = [(1.66, 178, 500, 617.7), (1.05, 178, 517, 611), (1.66, 115, 520, 494.3), (1.05, 115, 530, 526), (1.66, -5, 605.7, 575.7), (1.05, -5, 589, 583.3)]; TH = [(549.3, 471.7, 1.66)]
OB = [((23.50, 6.11, -124.83), (542.3, 596.7)), ((23.50, 6.675, -124.83), (541.7, 551.7)), ((23.50, 5.545, -124.83), (540.7, 642.3)), ((23.50, 6.11, -125.395), (526, 600)), ((23.50, 6.11, -124.265), (558.3, 596.7))]
OP = [(2.62, 24, 469.3, 503.3), (1.97, 24, 446.7, 514), (2.35, 122.5, 318, 393), (2.62, 100, 352, 351), (2.62, 85, 392, 357)]
def proj(p, X, f, c=(360, 540)):
    Y = (np.atleast_2d(X) - p[3:6]) @ RR.from_rotvec(p[:3]).as_matrix().T; return np.stack([c[0] + f * Y[:, 0] / Y[:, 2], c[1] + f * Y[:, 1] / Y[:, 2]], 1)
def res(p, f, tout=False):
    rh, rp, da, dy = p[6:10]; X = [arc(H, r, t + rh) for r, t, _, _ in OH] + [np.array(v[0]) for v in OB] + [arc((P[0] + da, P[1] + dy), r, t + rp) for r, t, _, _ in OP]; U = [v[2:] for v in OH] + [v[1] for v in OB] + [v[2:] for v in OP]
    e = proj(p, np.array(X), f) - np.array(U, float); return e if tout else np.r_[e.ravel(), rh * .1, rp * .1, da * 3, dy * 3]
def cale(f, n=60, graine=0):
    rng = np.random.default_rng(graine); best = None
    for k in range(n):
        dist = f / 80 * rng.uniform(.5, 1.6); v = np.array([-1.0, rng.uniform(-.6, .8), rng.uniform(-1.8, .3)]); v /= np.linalg.norm(v); pos = np.array([23.6, 6.5, -127.5]) + dist * v; z = -v; up = RR.from_rotvec(z * rng.uniform(-1.2, 1.2)).apply([0, 1.0, 0]); x = np.cross(z, up); x /= np.linalg.norm(x); y = np.cross(z, x); R = np.stack([x, y, z])
        if np.linalg.det(R) < 0: R[0] *= -1
        s = least_squares(res, np.r_[RR.from_matrix(R).as_rotvec(), pos, 0, 0, 0, 0], args=(f,), loss="soft_l1", f_scale=3, max_nfev=150)
        if best is None or s.cost < best.cost: best = s
    return best
if __name__ == "__main__":
    for f in (600, 900, 1300, 1800, 2600):
        s = cale(f); e = res(s.x, f, True); print("f", f, "cout %.1f rms %.1f" % (s.cost, np.sqrt((e ** 2).sum(1).mean())), "pos", s.x[3:6].round(1), "rot etiquettes", s.x[6:8].round(1), "dep PULL", s.x[8:].round(2)); np.save("poi4_%d.npy" % f, s.x)
    print(e.round(1))
