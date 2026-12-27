# -*- coding: utf-8 -*-
"""Cinq vues : V0XP 1604 s, 2SUY 421 s et 300 s, N960JB 12a (regard en l'air) et 12b (place pilote). La voute descend vers le panneau a partir de a = As (inconnu)."""
import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import faisceau as F
from calage_plafond import C3, C2, tole
noms = F.noms + ["noir1_c", "hp1", "hp2"]
k12a = lambda ox, oy, k, ax, ay: (lambda x, y: (ox + (x - ax) / k, oy + (y - ay) / k))
qa, qb, qm = k12a(120, 490, 5, 780, 0), k12a(500, 0, 5, 780, 770), k12a(420, 20, 6, 0, 770)
OBS = {k: dict(v) for k, v in F.OBS.items()}
for v in ("421", "300"):
    for n in ("ox_vg", "ox_vd", "pa_vg", "pa_vd"): OBS[v].pop(n, None)
OBS["12b"] = {"ox_vg": qb(880, 1250), "ox_vd": qb(1130, 1385), "ox_rd": qb(1490, 900), "airD": (829.0, 58.0)}
OBS["12a"] = {"pa_vg": qa(900, 605), "pa_vd": qa(1215, 655), "pa_rd": qa(1550, 180), "pa_rg": qa(1320, 95), "airD": (373.0, 592.0), "mol": qm(320, 1130), "projDr": (706.0, 133.0)}
PAN = {(67.7, 51.1): (188, 118), (53.1, 51.1): (237, 135), (18.5, 32.6): (322, 213), (-13.7, 32.6): (398, 234), (-129.1, 34.8): (598, 273), (-144.7, 34.9): (620, 277), (80.8, 59.4): (160, 82), (80.8, 0): (122, 246), (-53.0, 59.4): (478, 200), (-53.0, 0): (466, 312)}
VUES = ["V0XP", "421", "300", "12b", "12a"]
F.BASE.update({"12b": np.array([[-1, 0, 0], [0, -1, 0], [0, 0, 1.]]), "12a": np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0.]])}); F.CEN.update({"12a": (575.5, 323.5), "12b": (575.5, 323.5)})
def voute(x, a, Y0, K, As):
    h = Y0 - 31.64; return Y0 - K * x * x - np.where(a > As, h * ((a - As) / (-132.83 - As)) ** 2, 0)
NC = 8 * len(VUES)
def depaq(p):
    c = {v: p[8 * i:8 * i + 8] for i, v in enumerate(VUES)}; Y0, K, As = p[NC:NC + 3]; Q = p[NC + 3:].reshape(-1, 2); return c, Y0, K, As, {n: np.array([x, voute(x, a, Y0, K, As), a]) for n, (x, a) in zip(noms, Q)}
SIG = {"V0XP": .8, "421": 1.6, "300": 1.6, "12b": 2.0, "12a": 2.0}
def res(p, detail=False):
    c, Y0, K, As, X = depaq(p); r = [((F.proj("V0XP", c["V0XP"], C3) - C2) / .8).ravel()]; D = {}
    for v in VUES:
        n = list(OBS[v]); e = F.proj(v, c[v], np.array([X[i] for i in n])) - np.array([OBS[v][i] for i in n]); r.append((e / SIG[v]).ravel()); D[v] = dict(zip(n, e.round(1).tolist()))
        if v in F.CONNU: q = np.array(list(F.CONNU[v])); e = F.proj(v, c[v], np.array(list(F.CONNU[v].values()))) - q; r.append((e / 3).ravel()); D[v]["leviers"] = e.round(1).tolist()
    e = F.proj("12b", c["12b"], np.array([tole(*k) for k in PAN])) - np.array(list(PAN.values()), float); r.append((e / 2.0).ravel()); D["12b"]["panneau"] = e.round(1).tolist()
    r.append([(Y0 - 32.5) / .2, (K - .0077) / .002, (As + 136.5) / 1.5, c["V0XP"][7] / .05, (c["421"][7] - .5) / .3, (c["300"][7] - .5) / .3, (c["12a"][7] - .3) / .3, (c["12b"][7] - .3) / .3, (c["421"][0] - c["300"][0]) / 60, (c["12a"][0] - c["12b"][0]) / 60])
    P = lambda a, b, i, s, sg=-1: (X[a][i] + sg * X[b][i]) / s
    r.append([P("airG", "airD", 0, .15, 1), P("airG", "airD", 2, .3), P("plaG", "plaD", 0, .15, 1), P("plaG", "plaD", 2, .3), P("projGr", "projDr", 0, .2, 1), P("projGr", "projDr", 2, .3)] + [P(a, b, 0, .08) for a, b in (("ox_rd", "ox_vd"), ("ox_rg", "ox_vg"), ("pa_rd", "pa_vd"), ("pa_rg", "pa_vg"), ("pa_rg", "ox_rg"), ("pa_rd", "ox_rd"), ("noir1", "noir2"))] + [P(a, b, 2, .08) for a, b in (("ox_rd", "ox_rg"), ("ox_vd", "ox_vg"), ("pa_rd", "pa_rg"), ("pa_vd", "pa_vg"))] + [(X[n][0]) / 9 for n in ("noir1_c", "hp1", "hp2")] + [(X[n][2] + 145) / 9 for n in ("noir1_c", "hp1", "hp2")])
    r = np.concatenate([np.ravel(q) for q in r]); return (r, D) if detail else r
if __name__ == "__main__":
    p3 = np.load("faisceau.npy"); Q = list(p3[26:].reshape(-1, 2)) + [np.array([1.5, -137.]), np.array([0, -150.]), np.array([0, -152.])]; best = None
    for f in (600, 800):
        for cam in ((9, 24, -140), (5, 22, -137), (2, 18, -142)):
            for rz in (0, .6, 1.2):
                p0 = np.concatenate([p3[:24], [f, .7, .4, .2, 5, 22, -136, .3], [f, 0, 0, rz, *cam, .3], [32.6, .0077, -136.5], np.ravel(Q)]); xs = np.concatenate([[100, .1, .1, .1, 3, 3, 10, .1]] * 5 + [[.2, .002, 1], np.ones(2 * len(noms))])
                r = least_squares(res, p0, x_scale=xs, loss="soft_l1", max_nfev=150); print("f0", f, cam, rz, "cout %.1f" % r.cost, flush=True)
                if best is None or r.cost < best.cost: best = r
    c, Y0, K, As, X = depaq(best.x); R, D = res(best.x, True); print("cout", round(best.cost, 1), "Y0 %.2f K %.4f As %.1f" % (Y0, K, As))
    for v in VUES: print(v, "f %.0f pos %s k %.2f" % (c[v][0], c[v][4:7].round(1), c[v][7]), D[v])
    for n in F.noms: print("%-7s x %6.2f  y %6.2f  a %8.2f" % (n, *X[n]))
    np.save("faisceau5.npy", best.x)
