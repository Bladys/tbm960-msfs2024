# -*- coding: utf-8 -*-
"""Calage de la camera F-HEGM dans H, par moindres carres (vis du boudin, vis du radome, silhouette du radome)."""
import sys, os, json, math
FD = os.environ["FDW"]; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, FD)
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
np.set_printoptions(precision=3, suppress=True, linewidth=180)
IN = .0254
def rv(r):
    t = np.linalg.norm(r)
    if t < 1e-12: return np.eye(3)
    k = np.asarray(r) / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
def proj(cam, X):
    """cam : dict(R (H -> camera : x droite, y bas, z avant), pos, f, cx, cy)"""
    q = (np.asarray(X, float) - cam["pos"]) @ np.asarray(cam["R"]).T; return np.stack([cam["cx"] + cam["f"] * q[..., 0] / q[..., 2], cam["cy"] + cam["f"] * q[..., 1] / q[..., 2]], -1)
def regard(pos, vers, haut=(0, 1, 0)):
    z = np.asarray(vers, float) - pos; z /= np.linalg.norm(z); x = np.cross(z, haut); x /= np.linalg.norm(x); y = np.cross(z, x); return np.array([x, y, z])
def axe_radar(pitch=2.0, y0=None, x=None, a_vis=None):
    R = G.RADAR; x = R["x"] if x is None else x; a = R["vis"] if a_vis is None else a_vis; t = math.radians(pitch); u = np.array([0, -math.sin(t), math.cos(t)])      # vers le nez, pique
    return np.array([x, y0, a]), u
if __name__ == "__main__":
    PP = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
    W, H = 5760, 3840; OUT = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/"
    hv = [(3.469,22.5,1765),(3.564,268,1738),(3.66,518,1711),(3.746,756,1685),(3.835,1003,1659),(3.921,1252,1631.5),(4.01,1513.5,1605),(4.725,3875.5,1358.5),(4.814,4203,1323),(4.902,4540.5,1288),(4.991,4887.5,1251.3),(5.09,5286,1211.7),(5.188,5699,1167.3)]
    bv = np.array([(135.7,2241.5),(382.5,2219.5),(634,2193.5),(893.7,2168.5),(1156,2143.5),(3770,1887),(4104.5,1854),(4453.5,1820),(4811.7,1785.7),(5180,1750),(5562,1712)])
    vr = [(2674,1291),(3073,1424),(3290,1876),(3184,2377),(2830,2608)]
    sil = np.array([(2633,1290),(2300,1312),(2000,1383),(1717,1508),(1517,1692),(1433,1867),(1408,2058),(1442,2242),(1550,2392),(1717,2508),(1967,2603),(2233,2645),(2467,2647),(2717,2625)], float)
    v = np.load(OUT + "hegm_cam5.npy"); yaw, pit, rol = v[3:6]; fw = np.array([np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)]); r = np.cross(fw, [0, 0, 1.]); r /= np.linalg.norm(r); u_ = np.cross(r, fw); c, s = np.cos(rol), np.sin(rol); Rm = np.array([c*r + s*u_, -s*r + c*u_, fw])
    # X (bras, Y, z) = (43.25 - a, x, y + 24.77) * .0254 ; q = (X - p) @ diag(1,-1,1) @ Rm.T ; image : u = W/2 + F q0/q2, v = H/2 - F q1/q2
    A = np.array([[0, 0, -1.0], [1, 0, 0], [0, 1, 0]]); R0 = np.diag([1, -1, 1.0]) @ Rm @ np.diag([1, -1, 1.0]) @ A; pos0 = np.array([v[1] / IN, v[2] / IN - 24.77, 43.25 - v[0] / IN]); lf0 = v[6]; pp = v[7:9]; xb0 = v[12:23] / IN
    print("det", np.linalg.det(R0), "pos0", pos0, "xb0", xb0)
    xh = np.array([q[0] / IN for q in hv]); uh = np.array([q[1:] for q in hv], float)
    def profil():
        b = np.pi / 2 * np.linspace(0, 1, 60); return np.r_[np.stack([np.linspace(0, 5.0, 12), np.full(12, G.RADAR["r"])], 1), np.stack([5.0 + 11.1 * np.sin(b), G.RADAR["r"] * np.cos(b)], 1)]
    PR = profil()
    def modele(p, tout=False):
        cam = dict(R=rv(p[:3]) @ R0, pos=p[3:6], f=16800 * math.exp(p[6]), cx=W / 2 + p[7], cy=H / 2 + p[8])
        y0, phase, da, dxr, pitch, dh, db = p[9:16]; xb = p[16:27]; tz, dz = p[27:29]
        Ph = G.peau(xh, G.BOUDIN_H(xh) - .33 + dh, "h", .02) + np.array([0, 1.0, 0]) * (dz + tz / 2); Pb = G.peau(xb, G.BOUDIN_B(xb) - .33 + db, "b", .02) + np.array([0, 1.0, 0]) * (dz - tz / 2)
        e = [(proj(cam, Ph) - uh).ravel(), (proj(cam, Pb) - bv).ravel()]
        o, u = axe_radar(pitch, y0, G.RADAR["x"] + dxr, G.RADAR["vis"] + da); ex = np.array([1.0, 0, 0]); ey = np.cross(u, ex)
        th = np.radians(90 - (np.arange(5) * 45 + phase)); V = o + 6.02 * (np.cos(th)[:, None] * ex + np.sin(th)[:, None] * ey); e.append((proj(cam, V) - vr).ravel())
        t = np.linspace(0, 2 * np.pi, 121)[:-1]; j = o - u * .5; S = j[None, None] + PR[:, None, :1] * u + PR[:, None, 1:] * (np.cos(t)[None, :, None] * ex + np.sin(t)[None, :, None] * ey); S2 = proj(cam, S.reshape(-1, 3)).reshape(len(PR), -1, 2)
        ce = proj(cam, (j + u * 6)[None])[0]; w_ = (S2 - ce).reshape(-1, 2); an = np.arctan2(w_[:, 1], w_[:, 0]); ra = np.linalg.norm(w_, axis=1); d = []
        for q in sil:
            w = q - ce; aq = math.atan2(w[1], w[0]); m = np.abs((an - aq + np.pi) % (2 * np.pi) - np.pi) < .03; d.append(np.linalg.norm(w) - ra[m].max())
        e.append(.6 * np.array(d))
        if tout: return cam, e, o, u
        return np.concatenate(e + [np.array([(pitch - 2) * PP, p[6] * 60, dxr * 4, da * 12, p[7] / 20, p[8] / 20, dh * 12, db * 12, tz * 12, dz * 12]), (np.diff(xb)[[0, 1, 2, 3, 5, 6, 7, 8, 9]] - 3.555) * 3])
    p0 = np.r_[0, 0, 0, pos0, lf0, pp, -4.6, 7.5, 0, 0, 2.0, 0, 0, xb0, 0, 0]
    sc = np.r_[.01, .01, .01, 5, 5, 5, .02, 30, 30, .5, 5, .3, .3, .5, .1, .1, np.full(11, .5), .1, .1]
    s = least_squares(modele, p0, x_scale=sc, loss="soft_l1", f_scale=4.0, max_nfev=600); x = s.x; cam, e, o, u = modele(x, True)
    for n, q in zip(("vis hautes", "vis basses", "vis radome", "silhouette"), e): print(n, "rms %.1f" % math.sqrt(np.mean(np.asarray(q) ** 2)), np.asarray(q).reshape(-1, 2 if n != "silhouette" else 1).round(1).tolist())
    print("cam pos", cam["pos"], "f", cam["f"], "pp", x[7:9], "| y axe au plan des vis %.2f, phase %.1f, da %.2f, dx %.2f, pique %.2f, dh %.2f db %.2f" % tuple(x[9:16])); print("x vis basses", x[16:27], "tz dz", x[27:])
    print("bord d'attaque a x=178 : y", G.y_haut(np.array([178.]), np.array([G.a_ba(178.) - 1e-4])), "echelle px/in au radar", cam["f"] / ((o - cam["pos"]) @ np.asarray(cam["R"])[2]))
    C = json.load(open(ICI + "/cams.json")) if os.path.exists(ICI + "/cams.json") else {}
    C["hegm"] = dict(R=np.asarray(cam["R"]).tolist(), pos=list(cam["pos"]), f=cam["f"], cx=cam["cx"], cy=cam["cy"], w=W, h=H, image="photos_videos/TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg"); json.dump(C, open(ICI + "/cams.json", "w"), indent=1)
