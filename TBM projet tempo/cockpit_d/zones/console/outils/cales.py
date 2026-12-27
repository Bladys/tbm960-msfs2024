# -*- coding: utf-8 -*-
"""Resection des images de video et de la photo du guide sur les points connus de la console. Ecrit cales.json ; proj2(nom, X), rayon2, plan2."""
import json, os, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
MM = 25.4; YC, AC, RC = -1.24, -120.03, 4.717; S0 = np.diag([-1., -1., 1.]); ICI = os.path.dirname(os.path.abspath(__file__)) + "/"
def arc(x, ang, r=RC): t = np.radians(ang); return [x / MM, YC + r * np.cos(t), AC - r * np.sin(t)]
def dessus(x, a): return [x, 2.24 + .1642 * (a + 120), a]
def avant(x, a): return [x, 3.84 + 1.2898 * (a + 116), a]
c, s_ = np.cos(np.radians(52.2)), np.sin(np.radians(52.2)); GF = np.array([1.48, 3.48, -116.28]); gf = lambda i, j: (GF + [i * 11.5 / MM, j * 11 / MM * s_, j * 11 / MM * c]).tolist()
t2 = np.radians(24.4); gtc = lambda i, j: [.70 + i * 187.5 / 2 / MM, 6.83 + j * 113.5 / 2 / MM * np.cos(t2), -114.58 + j * 113.5 / 2 / MM * np.sin(t2)]
SEL = [0, -2.74, -123.89]
PTS = {
 "G": ("images/01d_planche_guide2025_beige.png", 1523, 1105, [(gtc(1, 1), (691.9, 619.4)), (gtc(1, -1), (691.6, 692.8)), (gtc(-1, 1), (811, 619.7)), (gtc(-1, -1), (811, 692.5)), (SEL, (765, 892)), ([3.98, 4.2, -115.75], (698.4, 703)), ([-3.98, 4.2, -115.75], (828.4, 703)), ([4, 2.8, -116.8], (695, 732.8)), ([-4, 2.8, -116.8], (831.3, 732.8)), (arc(24, 14.7), (747.2, 761.6)), (arc(-24.5, 14.7), (781.3, 761.6)), (arc(23.5, 38.6), (747.2, 792.8)), (arc(-24.5, 38.6), (782.5, 792.8))]),
 "V": ("images/06a_console_entiere.png", 1146, 644, [([3.98, 4.2, -115.75], (139.2, 80)), ([-3.98, 4.2, -115.75], (522.5, 10.5)), (gf(1, 1), (260, 82)), (gf(-1, 1), (305, 73.8)), (gf(-1, -1), (316.3, 122.9)), (gf(1, -1), (272.5, 131.3)), ([3.77, 3.55, -116.23], (166.3, 122.1)), ([3.21, 3.55, -116.23], (195.4, 115.8)), ([3.77, 2.10, -120.85], (247.9, 334.6)), ([3.21, 2.10, -120.85], (280, 325.8)), (arc(22.1, 14.7), (412.5, 247.9)), (arc(22.2, 11.4), (405.8, 237.5)), (arc(22, 38.6), (456.3, 350)), (arc(-25, 38.6), (552.9, 316.7)), (arc(23.4, -12.6), (366.3, 176.3)), (arc(24.2, -19.7), (358.3, 167.9)), (SEL, (519.6, 536.7)), (dessus(-2.29, -120.94), (563.3, 244.2)), (dessus(-2.30, -121.65), (580.8, 270.8))]),
 "Z": ("images/06d_console_volets_place_droite.png", 1151, 647, [([3.98, 4.2, -115.75], (502.6, 171.7)), ([-3.98, 4.2, -115.75], (898.3, 253)), ([-4, 2.8, -116.8], (867.8, 361.7)), (gf(1, 1), (580, 207.8)), (gf(-1, 1), (620.4, 216.1)), (gf(-1, -1), (609.1, 263.9)), (gf(1, -1), (569.1, 257.8)), (arc(-25, 38.6), (484.3, 588.3)), (arc(22, 38.6), (380, 526.5)), (arc(-20.8, -18.9), (650.9, 345.2)), (arc(-21.2, -12.2), (636.5, 356.1)), (arc(-25, 14.7), (561.3, 453.9)), (dessus(-2.28, -120.25), (676.5, 496.5)), (dessus(-2.30, -121.65), (627, 579.6))]),
 "J": ("images/06c_console_face_arriere_selecteur.png", 1151, 647, [([3.77, 3.55, -116.23], (301.7, 8.7)), ([3.21, 3.55, -116.23], (325.7, 6.5)), ([3.77, 2.10, -120.85], (347.4, 165.2)), ([3.21, 2.10, -120.85], (376.5, 160.9)), (arc(22.1, 14.7), (507, 78.7)), (arc(22.2, 11.4), (501.7, 68.7)), (arc(-25, 14.7), (604.8, 63.5)), (arc(-25, 11.5), (598.7, 54.8)), (arc(22, 38.6), (547.8, 170.9)), (arc(-25, 38.6), (650.4, 147.8)), (dessus(-2.30, -121.65), (677.4, 130.4)), (SEL, (606, 397.8))])}
BASE = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/"
def pj(v, X):
    X = np.atleast_2d(np.asarray(X, float)); M = R.from_rotvec(v[3:6]).as_matrix() @ S0; Q = (X - v[:3]) @ M.T; x, y = Q[:, 0] / Q[:, 2], Q[:, 1] / Q[:, 2]; r2 = x * x + y * y; g = 1 + v[9] * r2; return np.stack([v[7] + v[6] * x * g, v[8] + v[6] * y * g], 1)
def regarde(C, cible, roulis=0.):
    z = np.asarray(cible, float) - C; z /= np.linalg.norm(z); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); x = x if x[0] < 0 else x; y = np.cross(z, x); M = np.stack([x, y, z]); M = R.from_euler("z", roulis, degrees=True).as_matrix() @ M; return R.from_matrix(M @ S0).as_rotvec()
def cale(nom):
    f, W, H, L = PTS[nom]; X = np.array([p for p, _ in L]); q = np.array([u for _, u in L]); b = None
    for C in ([0, 20, -150], [10, 22, -138], [-11, 22, -136], [6, 24, -140], [12, 14, -132]):
        for rr in (0, -20, 20):
            for f0 in (900., 1400.):
                v0 = np.r_[C, regarde(np.array(C, float), [0, 1, -120], rr), f0, W / 2, H / 2, 0.]
                def res(v): return np.r_[np.arctan((pj(v, X) - q).ravel() / 4) * 4, (v[7] - W / 2) / 25, (v[8] - H / 2) / 25, v[9] / .08]
                try: s = least_squares(res, v0, x_scale=[1, 1, 1, .02, .02, .02, 50, 20, 20, .05], max_nfev=300)
                except Exception: continue
                z = (X - s.x[:3]) @ (R.from_rotvec(s.x[3:6]).as_matrix() @ S0).T
                if (z[:, 2] > 1).all() and (b is None or s.cost < b.cost): b = s
    e = pj(b.x, X) - q; print("%s cout %.1f rms %.2f px  oeil %s f %.0f c %s k %.3f" % (nom, b.cost, np.sqrt((e ** 2).sum(1).mean()), b.x[:3].round(2), b.x[6], b.x[7:9].round(0), b.x[9])); print("   ecarts", e.round(1).tolist()); return b.x
if __name__ == "__main__":
    J = {k: cale(k).tolist() for k in PTS}; json.dump(J, open(ICI + "cales.json", "w"))
CAL = {k: np.array(v) for k, v in json.load(open(ICI + "cales.json")).items()} if os.path.exists(ICI + "cales.json") else {}
def proj2(n, X): return pj(CAL[n], X)
def rayon2(n, uv):
    v = CAL[n]; uv = np.atleast_2d(np.asarray(uv, float)); X, Y = (uv[:, 0] - v[7]) / v[6], (uv[:, 1] - v[8]) / v[6]; x, y = X.copy(), Y.copy()
    for _ in range(25): g = 1 + v[9] * (x * x + y * y); x, y = X / g, Y / g
    M = R.from_rotvec(v[3:6]).as_matrix() @ S0; return v[:3], np.stack([x, y, np.ones(len(x))], 1) @ M
def plan2(n, uv, p0, nn): o, d = rayon2(n, uv); p0 = np.asarray(p0, float); nn = np.asarray(nn, float); return o + d * (((p0 - o) @ nn) / (d @ nn))[:, None]
