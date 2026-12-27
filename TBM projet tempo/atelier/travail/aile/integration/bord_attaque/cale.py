# -*- coding: utf-8 -*-
"""F-HEGM : calage commun de la caméra sur les vis du boudin (axe .30 in DEVANT le bord) et sur le radome (cinq vis, silhouette) ; la place du radar par rapport à l'aile est libre."""
import sys, json, math, numpy as np; sys.dont_write_bytecode = True
FD = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"; sys.path.insert(0, FD)
import cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(suppress=True, precision=2, linewidth=190)
U_ = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/bord_attaque/"; TR = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/"
z0 = np.load(TR + "peau/cam_hegm3.npz"); R0, p0, f0 = z0["R"], z0["pos"], float(z0["f"])
hv = np.array([(3.469,22.5,1765),(3.564,268,1738),(3.66,518,1711),(3.746,756,1685),(3.835,1003,1659),(3.921,1252,1631.5),(4.01,1513.5,1605),(4.725,3875.5,1358.5),(4.814,4203,1323),(4.902,4540.5,1288),(4.991,4887.5,1251.3),(5.09,5286,1211.7),(5.188,5699,1167.3)])
bv = np.array([(135.7,2241.5),(382.5,2219.5),(634,2193.5),(893.7,2168.5),(1156,2143.5),(3770,1887),(4104.5,1854),(4453.5,1820),(4811.7,1785.7),(5180,1750),(5562,1712)])
vr = np.array([(2674,1291),(3073,1424),(3290,1876),(3184,2377),(2830,2608)], float)
sil = np.array([(2633,1290),(2300,1312),(2000,1383),(1717,1508),(1517,1692),(1433,1867),(1408,2058),(1442,2242),(1550,2392),(1717,2508),(1967,2603),(2233,2645),(2467,2647),(2717,2625)], float)
XH = hv[:, 0] / .0254
def P_vis(x, f, face, e, h=.03): return G.PEAU.point(G.uv(x, f(np.asarray(x)) + e, face), h)
def cam(q): return Ro.from_rotvec(q[:3]).as_matrix() @ R0, q[3:6], math.exp(q[6]), q[7], q[8]
def proj(q, X): R, o, f, dx, dy = cam(q); d = (np.atleast_2d(X) - o) @ R.T; return np.stack([2880 + dx + f * d[:, 0] / d[:, 2], 1920 + dy + f * d[:, 1] / d[:, 2]], 1)
b_ = np.pi / 2 * np.linspace(0, 1, 60)
def axes(cab, rou):
    u = np.array([0, math.sin(cab), math.cos(cab)]); e = np.array([-math.sin(rou), math.cos(rou), 0]); ey = e - (e @ u) * u; ey /= np.linalg.norm(ey); return u, np.cross(ey, u), ey
def anneau(q, f, z, r): u, ex, ey = axes(q[14], q[15]); f = np.radians(f); return q[11:14] + z * u + r * (np.sin(f)[:, None] * ex + np.cos(f)[:, None] * ey)
def res(q, t=False, dv=.30, sig=(3., 3., 3., 3.)):
    xb = np.r_[q[9] + 3.555 * np.arange(5), q[10] + 3.555 * np.arange(6)]; e1 = proj(q, P_vis(XH, G.BOUDIN_H, "h", dv)) - hv[:, 1:]; e2 = proj(q, P_vis(xb, G.BOUDIN_B, "b", dv)) - bv; r = q[16]
    e3 = proj(q, anneau(q, np.array([0, 45, 90, 135, 180.]), 0, r + .09)) - vr; u, ex, ey = axes(q[14], q[15]); pr = np.r_[np.stack([np.linspace(-.5, 5.0, 12), np.full(12, r)], 1), np.stack([5.0 + 11.1 * np.sin(b_), r * np.cos(b_)], 1)]; T = np.linspace(0, 2 * np.pi, 121)[:-1]
    S = q[11:14] + pr[:, None, :1] * u + pr[:, None, 1:] * (np.cos(T)[None, :, None] * ex + np.sin(T)[None, :, None] * ey); w = proj(q, S.reshape(-1, 3)); ce = proj(q, (q[11:14] + 5.5 * u)[None])[0]; w = w - ce; an = np.arctan2(w[:, 1], w[:, 0]); ra = np.linalg.norm(w, axis=1); d = []
    for s in sil: v = s - ce; m = np.abs((an - math.atan2(v[1], v[0]) + np.pi) % (2 * np.pi) - np.pi) < .03; d.append(np.linalg.norm(v) - ra[m].max())
    e4 = np.array(d)
    if t: return e1, e2, e3, e4
    return np.r_[(e1 / sig[0]).ravel(), (e2 / sig[1]).ravel(), (e3 / sig[2]).ravel(), e4 / sig[3] * .6, q[7:9] / 25, (q[16] - 5.86) / .06, (q[14] - math.radians(2.3)) / math.radians(1.0), (q[15] - math.radians(7.5)) / math.radians(2.0), (q[11] - 178.0) / 1.0]
if __name__ == "__main__":
    q0 = np.r_[0, 0, 0, p0, math.log(f0), 0, 0, 139.97, 185.72, 178.0, -4.26, -129.35, math.radians(2.3), math.radians(7.5), 5.86]; B = None
    for f1 in (13500, 15004, 16840):
        d = p0 - np.array([185, -4, -132.]); q1 = q0.copy(); q1[3:6] = np.array([185, -4, -132.]) + d * f1 / f0; q1[6] = math.log(f1)
        s = least_squares(res, q1, x_scale=np.r_[.02, .02, .02, 10, 10, 10, .05, 20, 20, 1, 1, .5, .3, .3, .02, .05, .05], loss="soft_l1", f_scale=2, max_nfev=2000); q = s.x; e = res(q, True)
        print("f0", f1, "coût %.2f f %.0f pos" % (s.cost, math.exp(q[6])), q[3:6], "pp", q[7:9], "xb", q[9:11], "| anneau x %.2f y %.2f a %.2f cabré %.2f roulis %.2f r %.3f" % (*q[11:14], *np.degrees(q[14:16]), q[16]), "| rms px : vis h %.1f vis b %.1f radome %.1f silhouette %.1f" % tuple(math.sqrt(np.mean(np.asarray(z) ** 2)) for z in e))
        if B is None or s.cost < B[0]: B = (s.cost, q, e)
    c, q, e = B; D = np.linalg.norm(np.array([185, -4, -132.]) - q[3:6]); k = math.exp(q[6]) / D; print("px par pouce", k)
    for n, z in zip(("vis hautes", "vis basses", "vis radome"), e): print(n, "écarts (in)\n", (z / k).T)
    print("silhouette (in)", e[3] / k); np.save(U_ + "cale.npy", q)
