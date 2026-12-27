# camera locale N2PD : points de l'aile gauche + silhouette haute de l'extrados (horizon de l'aile)
import sys, json, math; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
B = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/"
D = json.load(open(B + "loc_n2pd.json")); W, H = D["W"]; P = np.array([p[1] for p in D["points"]], float); U = np.array([p[2] for p in D["points"]], float); S = np.array([p[3] for p in D["points"]], float); N = [p[0] for p in D["points"]]
SIL = np.array([(617, 1930), (754, 1938), (954, 1953.7), (1048, 1960.5), (1240, 1973), (1372, 1982.4), (1540, 1995.5), (1598, 1999.5), (1740, 2010)], float)
X, A = np.meshgrid(np.linspace(130, 240, 56), np.linspace(-138, -172, 35), indexing="ij"); E = np.stack([X, G.y_haut(X.ravel(), A.ravel()).reshape(X.shape), A], -1)
CAP = np.array([[202.2 + 2.35 * math.cos(t), 0, -149.1 + 2.35 * math.sin(t)] for t in np.linspace(0, 2 * np.pi, 25)[:-1]]); CAP[:, 1] = G.y_haut(CAP[:, 0], CAP[:, 2])
def proj(c, Q): R = Ro.from_rotvec(c[:3]).as_matrix(); q = (Q.reshape(-1, 3) - c[3:6]) @ R.T; f = math.exp(c[6]); return np.stack([W / 2 + f * q[:, 0] / q[:, 2], H / 2 + f * q[:, 1] / q[:, 2]], 1).reshape(*Q.shape[:-1], 2)
def sil(c):      # hauteur de l'horizon de l'aile aux colonnes mesurees
    u = proj(c, E); r = []
    for x, y in SIL: h = [np.interp(x, u[::-1, j, 0], u[::-1, j, 1]) for j in range(u.shape[1])]; r.append(min(h) - y)
    return np.array(r)
def res(c): e = proj(c, CAP); return np.r_[((proj(c, P) - U) / S[:, None]).ravel(), sil(c) / 1.5, (np.ptp(e[:, 1]) - 6.4) / 1.0, (c[6] - math.log(5460)) / .02]
c0 = json.load(open(B + "camloc_n2pd.json")); c0 = np.r_[Ro.from_matrix(np.array(c0["R"])).as_rotvec(), c0["pos"], math.log(c0["f"])]; s = least_squares(res, c0, loss="soft_l1", f_scale=2.0, x_scale="jac", max_nfev=800); c = s.x
print("focale %.0f position %s" % (math.exp(c[6]), np.round(c[3:6], 1)))
for n, d in zip(N, proj(c, P) - U): print("   %-24s %+.1f %+.1f px" % (n, *d))
print("   horizon", np.round(sil(c), 1), "| bouchon", np.round(np.ptp(proj(c, CAP), axis=0), 1), "(photo 57 x 6.4)")
json.dump(dict(R=Ro.from_rotvec(c[:3]).as_matrix().tolist(), pos=c[3:6].tolist(), f=math.exp(c[6]), w=W, h=H), open(B + "camloc_n2pd.json", "w"))
