# cale une camera (photo non recadree) sur des points du modele : moindres carres robustes ; ecrit cam_<nom>.json
import sys, json, math, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(precision=2, suppress=True, linewidth=180)
D = json.load(open(sys.argv[1], encoding="utf-8")); W, H = D["W"]; P = np.array([p[1] for p in D["points"]], float); U = np.array([p[2] for p in D["points"]], float); N = [p[0] for p in D["points"]]; S = np.array([p[3] if len(p) > 3 else 1.0 for p in D["points"]], float)      # nom, point H, pixel, incertitude (px)
def proj(c, X): R = Ro.from_rotvec(c[:3]).as_matrix(); q = (X - c[3:6]) @ R.T; f = math.exp(c[6]); return np.stack([W / 2 + f * q[:, 0] / q[:, 2], H / 2 + f * q[:, 1] / q[:, 2]], 1), q[:, 2]
def regarde(C, cible): z = np.asarray(cible, float) - C; z /= np.linalg.norm(z); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(z, x); return Ro.from_matrix(np.stack([x, y, z])).as_rotvec()
def res(c):
    u, z = proj(c, P); r = (u - U) / S[:, None]; r[z < 1] = 1e4; r = r.ravel()
    if "f0" in D: r = np.r_[r, (c[6] - math.log(D["f0"])) / D.get("sf", .1)]
    if "roulis0" in D: R = Ro.from_rotvec(c[:3]).as_matrix(); r = np.r_[r, R[0, 1] / D["roulis0"]]
    return r
best = None
for C0 in D["departs"]:
    for f in D.get("focales", [6000]):
        c0 = np.r_[regarde(np.array(C0, float), D["cible"]), C0, math.log(f)]
        try: s = least_squares(res, c0, loss="soft_l1", f_scale=2.0, max_nfev=400)
        except Exception as e: continue
        if best is None or s.cost < best.cost: best = s
c = best.x; u, z = proj(c, P); e = np.hypot(*(u - U).T); R = Ro.from_rotvec(c[:3]).as_matrix(); f = math.exp(c[6]); mm = 25.4 * z / f
print("focale %.0f px, position" % f, c[3:6], "| ecart median %.1f px, max %.1f px" % (np.median(e), e.max()))
for n, d, v, k, m in zip(N, u - U, e, U, mm): print("   %-26s ecart (%6.1f %6.1f) px = %5.1f mm   echelle %.2f mm/px" % (n, *d, v * m, m))
json.dump(dict(R=R.tolist(), pos=c[3:6].tolist(), f=f, w=W, h=H), open(sys.argv[2], "w")); print("->", sys.argv[2])
