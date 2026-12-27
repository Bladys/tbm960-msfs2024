"""conduit creme coupe en sifflet : ajuste axe, rayon et plan de coupe sur les deux images, puis le dessine"""
from bouche2 import *
from scipy.optimize import least_squares
import bouche as BO
E906 = np.array([(804, 1148), (827, 1158), (850, 1168)], float); E877 = np.array([(358, 1208), (385, 1226), (410, 1243), (432, 1258)], float)
def bord(vue, E, c, d, R):
    t = np.linspace(-1, 9, 80); A = c + d * t[:, None]; a = np.array(png(vue, A)); o = np.array(rayon(vue, *E[0])[0], float); out = []
    for e in E:
        k = int(np.argmin(np.linalg.norm(a - e, axis=1))); k = min(max(k, 1), 78); tg = a[k + 1] - a[k - 1]; tg = tg / np.linalg.norm(tg); w = e - a[k]; h = w - (w @ tg) * tg
        p = np.cross(d, A[k] - o); p = p / np.linalg.norm(p); q = np.array(png(vue, [A[k] + p * R, A[k] - p * R])); out.append(np.linalg.norm(h) - np.linalg.norm(q[0] - q[1]) / 2)
    return np.array(out)
def sifflet(c, d, R, m, k=60):
    u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); a = np.linspace(0, 2 * np.pi, k + 1); P = c + R * (np.outer(np.cos(a), u) + np.outer(np.sin(a), v)); return P - np.outer(((P - c) @ m) / (d @ m), d)
def lis(x):
    c = V(x[0], x[1], x[2]); d = np.array([x[3], x[4], -1.0]); d /= np.linalg.norm(d); m = np.array([x[5], x[6], x[7]]); return c, d, x[8], m / np.linalg.norm(m)
def g(x, detail=False):
    c, d, R, m = lis(x); Q = sifflet(c, d, R, m)[:-1]; r = [BO.dist(BO.R906, np.array(png("906", Q))), BO.dist(BO.R877, np.array(png("877", Q))), bord("906", E906, c, d, R), bord("877", E877, c, d, R)]
    return r if detail else np.r_[r[0], r[1], r[2], r[3], 20 * (x[8] - .5), 1.0 * (np.linalg.norm(x[5:8]) - 1), .4 * max(0, 1.2 - 3 * abs(d @ m))]
B = None
for ini in ((13.4, -5.0, 41.0, .1, -.5, -.2, .8, .3, .5), (13.4, -5.0, 41.0, .1, -.5, -.2, .8, -.3, .5), (13.4, -5.0, 41.0, .2, -.7, .2, .9, .3, .5)):
    r = least_squares(g, ini, x_scale=.1); c, d, R, m = lis(r.x); print("centre", S(c), "sens", d.round(2), "R %.2f" % R, "plan", m.round(2), [np.abs(q).mean().round(1) for q in g(r.x, True)], "cout %.1f" % r.cost); B = r if B is None or r.cost < B.cost else B
c, d, R, m = lis(B.x); print("axe a 3, 6 in :", S(c + d * 3), S(c + d * 6)); Q = sifflet(c, d, R, m); print("levre : ", [S(q) for q in Q[::10]])
planche(sys.argv[1], [(Q, (0, 255, 0)), (np.array([c - d, c + d * 6]), (0, 255, 255))] + [(c + d * t + 0 * Q + (sifflet(c, d, R, d) - c), (255, 0, 255)) for t in (2, 4, 6)])
