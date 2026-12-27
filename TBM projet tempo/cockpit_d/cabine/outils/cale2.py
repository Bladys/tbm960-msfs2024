# Calage en deux temps : boites des hublots (depart multiple), puis contours. Voir cale.py pour le modele de camera.
import json, sys, itertools, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
W = K.W
def boite(uv): return np.r_[uv.min(0), uv.max(0)]
def seul(n, C, yaw, pit, f, d=.2, t=.8):
    W_, H_ = K.TAILLE[n]
    obs = {w: np.array(K.B[n][k]["hull"]) for w, k in K.OBS[n].items()}
    def r(c):
        c = np.r_[c[:6], c[6], W_ / 2, H_ / 2, c[7], 0.]; o = []
        for w, h in obs.items():
            uv, z = K.proj(c, K.deforme(w, d, t)); b, bo = boite(uv), boite(h); e = (b - bo) / (20 * f / 2240)
            for i in range(4):
                lim = (bo[0] < 30, False, bo[2] > W_ - 30, False)[i]
                if lim: e[i] = 0
            if n == "EB237654" and w == "R1": e[3] = 0; e[0] = 0
            if n == "EB237652" and w == "R2": e[0] = 0
            if (z < 2).any(): e += 50
            o.append(e)
        o.append([(c[6] / f - 1) / .01, c[9] / .015]); return np.concatenate(o)
    from scipy.spatial.transform import Rotation as R
    w0 = (R.from_euler("x", pit) * R.from_euler("y", yaw)).as_rotvec()
    s = least_squares(r, np.r_[C, w0, f, 0.], x_scale=[2, 2, 2, .02, .02, .02, 30, .01], loss="soft_l1", max_nfev=300); return s
if __name__ == "__main__":
    dep = {"EB237652": [(np.array([x, 14., a]), y, p) for x in (14, 20) for a in (-240, -228) for y in (-1.2, -.9, .9, 1.2) for p in (0., .1)],
           "EB237653": [(np.array([-1.5, 9., -218.]), y, p) for y in (0., .05) for p in (-.1, 0., .1)],
           "EB237654": [(np.array([x, 14., a]), y, p) for x in (2, 10) for a in (-225, -212) for y in (-.7, -.4, .4, .7) for p in (-.15, 0., .15)]}
    cam = {}
    for n in K.IM:
        best = None
        for C, y, p in dep[n]:
            s = seul(n, C, y, p, K.FOC[n])
            if best is None or s.cost < best.cost: best = s; b0 = (y, p)
        c = best.x; cam[n] = np.r_[c[:7], K.TAILLE[n][0] / 2, K.TAILLE[n][1] / 2, c[7], 0.]; print(n, "cout %.2f" % best.cost, b0, "C", c[:3].round(2), "w", c[3:6].round(3), "f %.0f k1 %.4f" % (c[6], c[7]))
    p0 = np.r_[.2, .8, np.concatenate([np.r_[cam[n][:7], cam[n][9]] for n in K.IM])]
    xs = np.r_[.2, .5, np.tile([2, 2, 2, .02, .02, .02, 30, .01], 3)]
    s = least_squares(K.res, p0, x_scale=xs, max_nfev=600); p = s.x; J = s.jac; cov = np.linalg.pinv(J.T @ J); sd = np.sqrt(np.maximum(np.diag(cov), 0)); cam = K.depaq(p)
    print("contours : cout %.1f retrait %.2f in enfoncement %.2f in" % (s.cost, p[0], p[1]))
    for i, n in enumerate(K.IM): print(n, "C", cam[n][:3].round(2), "w", cam[n][3:6].round(3), "f %.0f k1 %.4f" % (cam[n][6], cam[n][9]), "+/- C", sd[2 + 8 * i:5 + 8 * i].round(2))
    print(K.res(p, True)); json.dump({n: cam[n].tolist() for n in K.IM} | {"d": p[0], "t": p[1]}, open(W + "cameras.json", "w"), indent=0)
