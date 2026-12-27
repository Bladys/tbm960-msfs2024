# cale la caméra de la photo EBACE 651 (F-HAHF, TBM 960) sur le radome, les vis et le bout du boudin, puis mesure ferrure, mise à l'air libre et sonde
import sys, json, os; sys.dont_write_bytecode = True
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rt
RD = G.RADAR; RR = 5.90; RAD = np.pi / 180; CAB, ROU = 2.3 * RAD, 7.5 * RAD; UR = np.array([0, np.sin(CAB), np.cos(CAB)]); O = np.array([178.0, -4.26, -129.35]); e = np.array([-np.sin(ROU), np.cos(ROU), 0]); EY = e - (e @ UR) * UR; EY /= np.linalg.norm(EY); EX = np.cross(EY, UR)
vis = lambda k: O + (EX * np.sin(k * np.pi / 4) + EY * np.cos(k * np.pi / 4)) * 5.88
f1 = lambda f, x, a: float(np.ravel(f(np.array([x]), np.array([a])))[0]); yb = lambda x, a: f1(G.y_bas, x, a); yh = lambda x, a: f1(G.y_haut, x, a)
PT = [(vis(0), (1991.7, 1227.3)), (vis(1), (2008.3, 1244.3)), (vis(2), (2016.7, 1297.3)), (vis(3), (2011.0, 1353.3))]
def proj(p, P): R = Rt.from_rotvec(p[:3]).as_matrix(); q = (np.atleast_2d(P) - p[3:6]) @ R.T; return np.stack([1920 + p[6] * q[:, 0] / q[:, 2], 1280 + p[6] * q[:, 1] / q[:, 2]], 1), q[:, 2]
# silhouette du radome : points du contour (profil elliptique) -> extremes a gauche, en haut, en bas
b = np.linspace(0, np.pi / 2, 40); ph = np.linspace(0, 2 * np.pi, 73); SUR = np.array([O + UR * (5.0 + 11.1 * np.sin(q)) + RR * np.cos(q) * (EX * np.sin(f) + EY * np.cos(f)) for q in b for f in ph])
CYL = np.array([O + UR * z + RR * (EX * np.sin(f) + EY * np.cos(f)) for z in np.linspace(-.5, 5, 12) for f in ph]); SUR = np.vstack([SUR, CYL])
a_ba = float(G.a_ba(230.65)); LE = np.array([[230.65, .5 * (yb(230.65, a_ba - .02) + yh(230.65, a_ba - .02)), a_ba]])
LEs = lambda x: np.array([x, .5 * (yb(x, float(G.a_ba(x)) - .02) + yh(x, float(G.a_ba(x)) - .02)), float(G.a_ba(x))])
def res(p):
    r = [];
    for P, q in PT: r += list((proj(p, P)[0][0] - q))
    s = proj(p, SUR)[0]; r += [s[:, 0].min() - 1789.7, s[:, 1].max() - 1377.5, s[:, 1].min() - 1227.8]
    # bout exterieur du boudin : point le plus a gauche de la section x = 230.65
    v = np.linspace(-6, 4, 80); S = G.PEAU.point(np.stack([np.full(80, -230.65), v], 1), .03); s = proj(p, S)[0]; i = s[:, 0].argmin(); r += [s[i, 0] - 2289.7, .5 * (s[i, 1] - 1251)]
    return np.array(r)
C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cams.json"))); best = None
for px, py, pz in ((480, 0, 40), (560, -5, 60), (430, 5, 20), (650, -10, 120), (520, -20, 80)):
    pos = np.array([px, py, pz], float); d = np.array([200, -3, -140.0]) - pos; d /= np.linalg.norm(d); r = np.cross(d, [0, 1, 0]); r /= np.linalg.norm(r); R = np.array([r, -np.cross(r, d), d]); p0 = np.r_[Rt.from_matrix(R).as_rotvec(), pos, 4500.0]
    s = least_squares(res, p0, x_scale=np.r_[.01, .01, .01, 5, 5, 5, 100], max_nfev=400)
    if best is None or s.cost < best.cost: best = s
p = best.x; print("cout", best.cost, "residus", np.round(best.fun, 1)); print("pos", p[3:6].round(1), "f", p[6].round(0))
np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cale651.npy"), p)
def inter(px, d=0.0):      # rayon -> peau d'intrados : (x, a) pour une suite de x imposes
    R = Rt.from_rotvec(p[:3]).as_matrix(); v = R.T @ np.array([(px[0] - 1920) / p[6], (px[1] - 1280) / p[6], 1.0]); out = []
    t = np.linspace(100, 700, 60001); P = p[3:6] + t[:, None] * v; ok = (P[:, 0] > 60) & (P[:, 0] < 236) & (P[:, 2] < -140) & (P[:, 2] > -185); P = P[ok]
    if len(P) == 0: return None
    g = P[:, 1] - np.ravel(G.y_bas(P[:, 0], P[:, 2])); i = np.nonzero(np.diff(np.sign(g)))[0]; return P[i], g[[0, -1]]
for n, q in (("ferrure milieu", (2360, 1330.8)), ("event pointe", (2379.5, 1307)), ("event arriere", (2431, 1307)), ("sonde pied", (2549.3, 1287.3)), ("queue du radar", (2284, 1325))): print(n, inter(q))
for n, P in (("ferrure 171.5,-165", (171.5, yb(171.5, -165.0), -165.0)), ("event pointe 206.15,-151.05", (206.15, yb(206.15, -151.05), -151.05)), ("event pointe 207.1 -150.5", (207.1, yb(207.1, -150.5), -150.5)), ("event ar 206.15,-154.55", (206.15, yb(206.15, -154.55), -154.55)), ("sonde 229.5,-152.8", (229.5, yb(229.5, -152.8), -152.8))):
    P = np.array(P); q, z = proj(p, P); ex, ez, ey = proj(p, P + [1, .1135, 0])[0][0] - q[0], proj(p, P + [0, 0, 1])[0][0] - q[0], proj(p, P + [.1135, -1, 0])[0][0] - q[0]; print(n, "px", q[0].round(1), "1 in d'envergure", ex.round(2), "1 in de corde", ez.round(2), "1 in vers le bas", ey.round(2))
