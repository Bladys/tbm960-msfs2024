# -*- coding: utf-8 -*-
"""Calage de la camera F-HEGM dans H : vis du boudin, silhouettes haute et basse de l'aile, plaque ronde, vis et silhouette du radome. tau : rotation de la section autour du bord d'attaque (diagnostic)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trc import *
from calage import rv, axe_radar
from scipy.optimize import least_squares
np.set_printoptions(precision=2, suppress=True, linewidth=190)
IN = .0254; W, H = 5760, 3840; OUT = REF + "photos_videos/outils/"
hv = np.array([(3.469,22.5,1765),(3.564,268,1738),(3.66,518,1711),(3.746,756,1685),(3.835,1003,1659),(3.921,1252,1631.5),(4.01,1513.5,1605),(4.725,3875.5,1358.5),(4.814,4203,1323),(4.902,4540.5,1288),(4.991,4887.5,1251.3),(5.09,5286,1211.7),(5.188,5699,1167.3)])
bv = np.array([(135.7,2241.5),(382.5,2219.5),(634,2193.5),(893.7,2168.5),(1156,2143.5),(3770,1887),(4104.5,1854),(4453.5,1820),(4811.7,1785.7),(5180,1750),(5562,1712)])
vr = np.array([(2674,1291),(3073,1424),(3290,1876),(3184,2377),(2830,2608)], float)
sil = np.array([(2633,1290),(2300,1312),(2000,1383),(1717,1508),(1517,1692),(1433,1867),(1408,2058),(1442,2242),(1550,2392),(1717,2508),(1967,2603),(2233,2645),(2467,2647),(2717,2625)], float)
SU = np.array([(50,1637.9),(250,1616.),(450,1594.7),(650,1573.8),(3700,1248.2),(4600,1151.8),(5150,1094.1),(5350,1074.5),(5550,1051.9),(5700,1037.)])
SL = np.array([(4500,1976.7),(4750,1950),(5000,1923),(5250,1895.7),(5500,1873.8),(5750,1851)])
PL = np.array([(4205, 1921), (4260, 1899), (4400, 1879), (4700, 1865), (5020, 1870)], float)      # bord avant de la plaque ronde x 190
v = np.load(OUT + "hegm_cam5.npy"); yaw, pit, rol = v[3:6]; fw = np.array([np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)]); r = np.cross(fw, [0, 0, 1.]); r /= np.linalg.norm(r); u_ = np.cross(r, fw); c, s = np.cos(rol), np.sin(rol); Rm = np.array([c*r + s*u_, -s*r + c*u_, fw])
A = np.array([[0, 0, -1.0], [1, 0, 0], [0, 1, 0]]); R0 = np.diag([1, -1, 1.0]) @ Rm @ np.diag([1, -1, 1.0]) @ A; pos0 = np.array([v[1] / IN, v[2] / IN - 24.77, 43.25 - v[0] / IN]); xb0 = v[12:23] / IN
xh = hv[:, 0] / IN; uh = hv[:, 1:]; XG = np.linspace(120, 231, 38); DGR = np.r_[np.linspace(.6, 6, 10), np.linspace(7, 32, 26)]
b_ = np.pi / 2 * np.linspace(0, 1, 60); PR = np.r_[np.stack([np.linspace(0, 5.0, 12), np.full(12, 1.0)], 1), np.stack([5.0 + 11.1 * np.sin(b_), np.cos(b_)], 1)]
YB = G.y_haut(XG, G.a_ba(XG) - 1e-4)
def tourne(P, tau):
    x = P[..., 0]; ab = G.a_ba(x); yb = -3.391 + (x - 178) * .115; t = math.radians(tau); da, dy = P[..., 2] - ab, P[..., 1] - yb      # + : bord de fuite vers le bas
    return np.stack([x, yb + dy * math.cos(t) + da * math.sin(t), ab + da * math.cos(t) - dy * math.sin(t)], -1)
X_, D_ = np.meshgrid(XG, DGR, indexing="ij"); GH = G.peau(X_.ravel(), (G.a_ba(X_) - D_).ravel(), "h").reshape(X_.shape + (3,)); GB = G.peau(X_.ravel(), (G.a_ba(X_) - D_).ravel(), "b").reshape(X_.shape + (3,))
tpl = np.linspace(0, 2 * np.pi, 91)
def contour(cam, S, U, sg):
    q = proj(cam, S); r = []
    for j in range(S.shape[1]):
        o = np.argsort(q[:, j, 0]); r.append(np.interp(U, q[o, j, 0], q[o, j, 1]))
    r = np.array(r); return r.min(0) if sg < 0 else r.max(0)
NP = 16
def modele(p, tout=False):
    cam = dict(R=rv(p[:3]) @ R0, pos=p[3:6], f=16800 * math.exp(p[6]), cx=W / 2 + p[7], cy=H / 2 + p[8]); y0, phase, da, dxr, pitch, tau, lac = p[9:16]; xb = p[16:27]; Rr = p[27]; dh, db = p[28:30]
    Ph = tourne(G.peau(xh, G.BOUDIN_H(xh) - .33 + dh, "h", .02), tau); Pb = tourne(G.peau(xb, G.BOUDIN_B(xb) - .33 + db, "b", .02), tau)
    e = [(proj(cam, Ph) - uh).ravel(), (proj(cam, Pb) - bv).ravel()]
    o, u = axe_radar(pitch, y0, G.RADAR["x"] + dxr, G.RADAR["vis"] + da); u = u + np.array([math.tan(math.radians(lac)), 0, 0]); u /= np.linalg.norm(u); ex = np.cross([0, 1.0, 0], u); ex /= np.linalg.norm(ex); ey = np.cross(u, ex)
    th = np.radians(90 - (np.arange(5) * 45 + phase)); V = o + (Rr + .09) * (np.cos(th)[:, None] * ex + np.sin(th)[:, None] * ey); e.append((proj(cam, V) - vr).ravel())
    t = np.linspace(0, 2 * np.pi, 121)[:-1]; j = o - u * .5; S = j[None, None] + PR[:, None, :1] * u + Rr * PR[:, None, 1:] * (np.cos(t)[None, :, None] * ex + np.sin(t)[None, :, None] * ey); S2 = proj(cam, S.reshape(-1, 3)).reshape(len(PR), -1, 2)
    ce = proj(cam, (j + u * 6)[None])[0]; w_ = (S2 - ce).reshape(-1, 2); an = np.arctan2(w_[:, 1], w_[:, 0]); ra = np.linalg.norm(w_, axis=1); d = []
    for q in sil:
        w = q - ce; aq = math.atan2(w[1], w[0]); m = np.abs((an - aq + np.pi) % (2 * np.pi) - np.pi) < .03; d.append(np.linalg.norm(w) - ra[m].max())
    e.append(np.array(d)); e.append(contour(cam, tourne(GH, tau), SU[:, 0], -1) - SU[:, 1]); e.append(contour(cam, tourne(GB, tau), SL[:, 0], 1) - SL[:, 1])
    pc = tourne(G.peau(190.0 + 3.66 * np.cos(tpl), -139.4 + 3.66 * np.sin(tpl), "b"), tau); qc = proj(cam, pc); e.append(np.array([np.linalg.norm(qc - q, axis=1).min() for q in PL]))
    if tout: return cam, e, o, u
    P = [1, 1, 1, .6, .7, .7, .5]
    return np.concatenate([k * np.asarray(q) for k, q in zip(P, e)] + [np.array([(pitch - 2) * PP, p[6] * 900, dxr * 3, da * 6, p[7] / 25, p[8] / 25, lac * 2, tau * PT, (Rr - 5.93) * 150, dh * 12, db * 12]), (np.diff(xb)[[0, 1, 2, 3, 5, 6, 7, 8, 9]] - 3.555) * 3])
if __name__ == "__main__":
    PP = float(sys.argv[1]); PT = float(sys.argv[2])
    p0 = np.r_[0, 0, 0, pos0, v[6], v[7:9], -4.6, -7.5, 0, 0, 2.0, 0, 0, xb0, 5.93, 0, 0]; sc = np.r_[.01, .01, .01, 5, 5, 5, .02, 30, 30, .5, 5, .3, .3, 1, 1, .5, np.full(11, .5), .05, .1, .1]
    s = least_squares(modele, p0, x_scale=sc, loss="soft_l1", f_scale=4.0, max_nfev=500); x = s.x; cam, e, o, u = modele(x, True)
    for n, q in zip(("vis hautes", "vis basses", "vis radome", "silhouette", "aile haut", "aile bas", "plaque"), e):
        q = np.asarray(q); print("%-11s rms %5.1f" % (n, math.sqrt(np.mean(q ** 2))), (q.reshape(-1, 2) if len(q) in (26, 22, 10) else q).round(1).tolist())
    print("cam pos", cam["pos"], "f %.0f" % cam["f"], "pp", x[7:9], "| y axe %.2f phase %.1f da %.2f dx %.2f pique %.2f tau %.2f lacet %.2f R %.3f dh %.2f db %.2f" % (tuple(x[9:16]) + tuple(x[27:30]))); print("x vis basses", x[16:27])
    C = json.load(open(ICI + "/cams.json")); C["hegm"] = dict(R=np.asarray(cam["R"]).tolist(), pos=list(cam["pos"]), f=cam["f"], cx=cam["cx"], cy=cam["cy"], w=W, h=H, image="photos_videos/TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg", tau=x[14], radome=dict(o=o.tolist(), u=u.tolist(), R=x[27])); json.dump(C, open(ICI + "/cams.json", "w"), indent=1)
