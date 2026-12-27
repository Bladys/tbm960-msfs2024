# -*- coding: utf-8 -*-
"""Compensation par faisceaux : trois vues du plafond (V0XP 1604 s vue de l'arriere, 2SUY 421 s et 300 s vues de l'avant). Inconnues : cameras, hauteur et fleche de la voute, places des pieces."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
from calage_plafond import C3, C2, plein, tole
from pieces_plafond import B
def z(b, q): o, k, at = B[b]; return plein(np.array([[o[0] + (q[0] - at[0]) / k, o[1] + (q[1] - at[1]) / k]]))[0]
SU, CU = np.sin(np.radians(36.8)), np.cos(np.radians(36.8))
def bout(arc, s, L, ang):                              # bout d'un levier de longueur L (mm), incline de ang (deg, + = vers le haut)
    P = tole(arc, s); x = P[0]; n = np.array([0, -CU, -SU]); t = np.array([0, SU, -CU]); d = np.array([1, -2 * .00883 * x, -2 * .01798 * x]); d /= np.linalg.norm(d); n = np.cross(t, d); n *= np.sign(-n[1]); return P + (n * np.cos(np.radians(ang)) + t * np.sin(np.radians(ang))) * L / 25.4
# pieces inconnues : (x, a) sur la voute
noms = ["noir1", "noir2", "ox_rd", "ox_rg", "ox_vd", "ox_vg", "pa_rd", "pa_rg", "pa_vd", "pa_vg", "airD", "airG", "mol", "plaD", "plaG", "projDr", "projGr"]
k1 = lambda x, y: (585 + x / 6, 95 + y / 6); k3 = lambda x, y: (585 + x / 6, 70 + (y - 970) / 6)
OBS = {
 "V0XP": {"noir1": z("s", (337, 238)), "noir2": z("s", (225, 120)), "ox_rg": z("s", (1035, 160)), "ox_rd": z("s", (1265, 148)), "ox_vg": z("s", (1075, 250)), "ox_vd": z("s", (1285, 237)), "pa_rg": z("s", (985, 85)), "pa_rd": z("s", (1230, 72)),
          "airG": z("ag", (352, 1078)), "airD": z("ad", (1131, 1040)), "mol": z("m", (292, 785)), "plaG": z("lg", (357, 1380)), "plaD": z("ld", (1129, 1368)), "projGr": z("pg", (325, 443)), "projDr": z("pd", (1137, 425))},
 "421": {"noir1": k1(1168, 633), "noir2": k1(580, 890), "ox_rd": k1(440, 265), "ox_rg": k1(620, 345), "ox_vg": k1(860, 255), "pa_rd": k1(45, 495), "pa_rg": k1(225, 560), "pa_vg": k1(480, 435), "pa_vd": k1(300, 350), "airD": (508.4, 128.4), "mol": (497.5, 290)},
 "300": {"noir1": k3(841, 1331), "noir2": k3(459, 1479), "ox_rd": k3(385, 1080), "ox_rg": k3(495, 1130), "ox_vg": k3(650, 1075), "pa_rd": k3(125, 1215), "pa_rg": k3(235, 1270), "pa_vg": k3(405, 1190), "pa_vd": k3(300, 1120), "airD": (550.5, 75.5), "airG": (740.8, 177.0)}}
CONNU = {"421": {k1(190, 50): bout(-204.4, 35.7, 20, 0), k1(535, 150): bout(-168.6, 36.5, 18, -8), k1(915, 290): bout(-111.9, 35.6, 18, 5), k1(1525, 620): bout(-13.7, 32.6, 25, -10)},
         "300": {k3(452, 1008): bout(-168.6, 36.5, 18, -8), k3(695, 1108): bout(-111.9, 35.6, 18, 5), k3(1070, 1335): bout(-13.7, 32.6, 25, -10)}}
BASE = {"V0XP": np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.]]), "421": np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.]]), "300": np.array([[1, 0, 0], [0, -1, 0], [0, 0, -1.]])}
CEN = {"V0XP": (573, 322), "421": (575.5, 323.5), "300": (575.5, 323.5)}
def proj(vue, v, X):
    Y = (Ro.from_rotvec(v[1:4]) * Ro.from_matrix(BASE[vue])).apply(np.asarray(X) - v[4:7]); r2 = (Y[:, 0] ** 2 + Y[:, 1] ** 2) / Y[:, 2] ** 2; r = np.sqrt(r2); k = (1 + v[7] * r2) if vue == "V0XP" else np.where(r > 1e-6, ((1 - v[7]) * r + v[7] * np.arctan(r)) / np.maximum(r, 1e-6), 1); return np.stack([CEN[vue][0] + v[0] * k * Y[:, 0] / Y[:, 2], CEN[vue][1] + v[0] * k * Y[:, 1] / Y[:, 2]], 1)
def voute(x, a, Y0, K): return Y0 - K * x * x - np.where(a > -136.5, .81 * ((a + 136.5) / 3.67) ** 2, 0)
VUES = ["V0XP", "421", "300"]
def depaq(p):
    c = {v: p[8 * i:8 * i + 8] for i, v in enumerate(VUES)}; Y0, K = p[24], p[25]; Q = p[26:].reshape(-1, 2); X = {n: np.array([x, voute(x, a, Y0, K), a]) for n, (x, a) in zip(noms, Q)}; return c, Y0, K, X
def res(p, detail=False):
    c, Y0, K, X = depaq(p); r = []; D = {}
    e = (proj("V0XP", c["V0XP"], C3) - C2) / .8; r.append(e.ravel())
    for v in VUES:
        n = list(OBS[v]); e = proj(v, c[v], np.array([X[i] for i in n])) - np.array([OBS[v][i] for i in n]); s = {"V0XP": .8, "421": 1.6, "300": 1.6}[v]; r.append((e / s).ravel()); D[v] = dict(zip(n, e.round(1).tolist()))
        if v in CONNU: q = np.array(list(CONNU[v])); e = proj(v, c[v], np.array(list(CONNU[v].values()))) - q; r.append((e / 3).ravel()); D[v]["leviers"] = e.round(1).tolist()
    Qx = X; r.append([(Y0 - 32.45) / .15, (K - .0077) / .002, c["V0XP"][7] / .05, (c["421"][7] - .5) / .3, (c["300"][7] - .5) / .3, (c["421"][0] - c["300"][0]) / 60])
    r.append([(X["airG"][0] + X["airD"][0]) / .15, (X["airG"][2] - X["airD"][2]) / .3, (X["plaG"][0] + X["plaD"][0]) / .15, (X["plaG"][2] - X["plaD"][2]) / .3, (X["projGr"][0] + X["projDr"][0]) / .2, (X["projGr"][2] - X["projDr"][2]) / .3,
              (X["ox_rd"][0] - X["ox_vd"][0]) / .1, (X["ox_rg"][0] - X["ox_vg"][0]) / .1, (X["pa_rd"][0] - X["pa_vd"][0]) / .1, (X["pa_rg"][0] - X["pa_vg"][0]) / .1, (X["ox_rd"][2] - X["ox_rg"][2]) / .1, (X["ox_vd"][2] - X["ox_vg"][2]) / .1, (X["pa_rd"][2] - X["pa_rg"][2]) / .1, (X["pa_vd"][2] - X["pa_vg"][2]) / .1, (X["pa_rg"][0] - X["ox_rg"][0]) / .15, (X["noir1"][0] - X["noir2"][0]) / .15])
    r = np.concatenate([np.ravel(q) for q in r]); return (r, D) if detail else r
Q0 = {"noir1": (2.1, -137.5), "noir2": (2.1, -141.5), "ox_rd": (-3.3, -137.9), "ox_rg": (-2.0, -137.9), "ox_vd": (-3.3, -134.9), "ox_vg": (-2, -134.9), "pa_rd": (-3.3, -140.4), "pa_rg": (-2, -140.4), "pa_vd": (-3.3, -138), "pa_vg": (-2, -138), "airD": (-6.8, -139.6), "airG": (6.8, -139.6), "mol": (-.2, -148), "plaD": (-6.7, -164.4), "plaG": (6.7, -164.4), "projDr": (-7.7, -154.9), "projGr": (7.7, -154.9)}
if __name__ == "__main__":
    best = None
    for f in (450, 650):
        for px, py, pa in ((-2, 24, -118), (4, 24, -118), (8, 25, -120), (0, 27, -116)):
            p0 = np.concatenate([[815, 0, 0, 0, -10, 18.7, -212.1, 0], [f, .3, 0, 0, px, py, pa, .5], [f, .2, 0, 0, px, py, pa + 2, .5], [32.45, .0077], np.array([Q0[n] for n in noms]).ravel()])
            xs = np.concatenate([[100, .1, .1, .1, 3, 3, 10, .1]] * 3 + [[.2, .002], np.ones(2 * len(noms))])
            try: r = least_squares(res, p0, x_scale=xs, loss="soft_l1", max_nfev=300)
            except Exception as ex: print(ex); continue
            print("f0", f, (px, py, pa), "cout %.1f" % r.cost)
            if best is None or r.cost < best.cost: best = r
    c, Y0, K, X = depaq(best.x); R, D = res(best.x, True); print("cout", round(best.cost, 1), "Y0 %.2f K %.4f" % (Y0, K))
    for v in VUES: print(v, "f %.0f pos %s k %.2f" % (c[v][0], c[v][4:7].round(1), c[v][7]), D[v])
    for n in noms: print("%-7s x %6.2f  a %8.2f" % (n, X[n][0], X[n][2]))
    np.save("faisceau.npy", best.x)
