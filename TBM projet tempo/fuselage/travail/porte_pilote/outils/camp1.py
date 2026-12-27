"""camera de la photo de presse poignee_porte_pilote (TBM 960) calee sur les arcs rouges, le bouton et la fente d'air ; puis section de l'appui sous le placard"""
import numpy as np, math
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
RAD = math.pi / 180; XF = 23.66
arc = lambda c, r, t: (XF, c[1] + r * math.sin(t * RAD), c[0] + r * math.cos(t * RAD)); H_, P_ = (-124.80, 6.13), (-128.12, 6.56)
PTS = [("hold ext ar", arc(H_, 1.66, 178), (499.5, 618), 2), ("hold int ar", arc(H_, 1.05, 178), (517, 610.5), 2), ("hold ext av", arc(H_, 1.66, -16), (605.5, 576.3), 2), ("hold int av", arc(H_, 1.05, -16), (588.8, 584.5), 2), ("hold lim ext", arc(H_, 1.66, 115), (520, 493.8), 2), ("hold lim int", arc(H_, 1.05, 115), (530, 526.3), 2),
       ("pull ext av", arc(P_, 2.62, 24), (470, 502.5), 4), ("pull int av", arc(P_, 1.97, 24), (447, 515), 4), ("pull pointe", arc(P_, 2.295, 122.5), (315.5, 394.5), 6), ("bouton", (23.5, 6.11, -124.83), (543, 597), 4), ("fente haut", (23.62, 13.13, -118.22), (637, 106), 8), ("fente bas", (24.17, 10.50, -119.62), (604, 263), 8), ("placard av", (22.80, 9.92, -120.42), (640, 322), 12), ("placard ar", (22.93, 11.62, -129.75), (384, 242), 12)]
X = np.array([p[1] for p in PTS]); U = np.array([p[2] for p in PTS], float); S = np.array([p[3] for p in PTS], float)
def proj(v, X): Y = (np.atleast_2d(X) - v[:3]) @ Ro.from_rotvec(v[3:6]).as_matrix().T; return np.stack([360 + v[6] * Y[:, 0] / Y[:, 2], 540 + v[6] * Y[:, 1] / Y[:, 2]], 1)
def ray(v, px): d = np.array([(px[0] - 360) / v[6], (px[1] - 540) / v[6], 1.0]) @ Ro.from_rotvec(v[3:6]).as_matrix(); return v[:3], d / np.linalg.norm(d)
def cale(poids=None):
    best = None
    for pos in ((10, 6, -142), (14, 4, -138), (5, 5, -150), (16, 6, -136), (0, 8, -155)):
        for roul in (-20, 0, 20):
            z = np.array([23.5, 7.5, -125.5]) - pos; z = z / np.linalg.norm(z); h = np.array([0, 1.0, 0]); x = np.cross(h, z) * -1; x /= np.linalg.norm(x); x = np.cross(z, h); x /= np.linalg.norm(x); 
            if x[2] < 0: x = -x
            y = np.cross(z, x); R = np.stack([x, y, z]); 
            if np.linalg.det(R) < 0: R[1] *= -1
            R = Ro.from_euler("z", roul, degrees=True).as_matrix() @ R; v0 = np.r_[pos, Ro.from_matrix(R).as_rotvec(), 1400.0]
            o = least_squares(lambda v: np.r_[((proj(v, X) - U) / S[:, None] * (1 if poids is None else poids[:, None])).ravel(), (v[6] - 1400) / 1500], v0, loss="soft_l1", x_scale=[1, 1, 1, .05, .05, .05, 100], max_nfev=400)
            if best is None or o.cost < best.cost: best = o
    return best
if __name__ == "__main__":
    for nom, w in (("avec placard", None), ("sans placard", np.array([1.0] * 12 + [0, 0]))):
        o = cale(w); v = o.x; print(nom, "cout %.2f" % o.cost, "pos", v[:3].round(2), "f %.0f" % v[6]); q = proj(v, X)
        for p, a, b in zip(PTS, q, U): print("   %-14s ecart %5.1f %5.1f" % (p[0], *(a - b)))
        np.save("camp_%s.npy" % nom.split()[0], v)
