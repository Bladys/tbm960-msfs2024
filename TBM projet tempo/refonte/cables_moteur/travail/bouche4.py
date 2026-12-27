from bouche2 import *
c = V(13.51, -4.76, 40.71)
J = {}
for v in ("906", "877"):
    o = np.array(rayon(v, 0, 0)[0], float); a = np.array(png(v, [c]))[0]; B = np.array([np.array(png(v, [c + e]))[0] - a for e in np.eye(3)]); vue = c - o; dist_ = np.linalg.norm(vue); J[v] = (B, vue / dist_)
    u = np.cross(vue, (0, 1, 0)); u /= np.linalg.norm(u); print(v, "camera", S(o), "distance %.1f" % dist_, "echelle %.1f px/in" % np.linalg.norm(u @ B), "x", B[0].round(1), "y", B[1].round(1), "z(nez)", B[2].round(1), "regard", (vue / dist_).round(2))
# cherche le cercle (centre, normale, R) qui passe au mieux par les points du bord, normale libre, centre a moins de 0,5 in du point triangule, R entre .45 et .85
import bouche as BO; from scipy.optimize import least_squares
def f(x, det=False):
    n = np.array([math.sin(x[3]) * math.cos(x[4]), math.sin(x[4]), math.cos(x[3]) * math.cos(x[4])]); Q = cercle(x[:3], n, x[5])[:-1]; r = [BO.dist(BO.R906, np.array(png("906", Q))), BO.dist(BO.R877, np.array(png("877", Q)))]
    return r if det else np.r_[r[0], r[1], 2.0 * (x[:3] - c), 2 * (x[5] - .6)]
sol = []
for a in np.arange(-3, 3.1, 1.0):
    for b in (-1.2, -.6, 0, .6, 1.2):
        r = least_squares(f, [*c, a, b, .6], x_scale=[.1, .1, .1, .1, .1, .05]); x = r.x; n = np.array([math.sin(x[3]) * math.cos(x[4]), math.sin(x[4]), math.cos(x[3]) * math.cos(x[4])]); n = n if n[1] > 0 else -n; sol.append((r.cost, S(x[:3]), n.round(2).tolist(), round(x[5], 2)))
vu = set()
for q in sorted(sol, key=lambda q: q[0]):
    k = (q[1], tuple(np.round(q[2], 1)))
    if k in vu: continue
    vu.add(k); print("cout %.1f" % q[0], *q[1:])
    if len(vu) > 6: break
