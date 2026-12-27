# -*- coding: utf-8 -*-
"""centre.py : la nappe d'origine de la casquette (cockpit_d/zones/coque/travail/casquette.py, 25/12), recalculee sans rien exporter. f(u, v) : u de 0 (milieu) a 23, v de 0 (dos, cache) a 13 (bord contre le verre)."""
import sys, re, numpy as np; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode = True; sys.path.insert(0, T + "cockpit_d/zones/coque/travail")
import noyau; from noyau import unit, Grille
_s = open(T + "cockpit_d/zones/coque/travail/casquette.py", encoding="utf-8").read(); _g = dict(np=np, unit=unit)
exec(_s[_s.index("LEV = "):_s.index("def casquette()")], _g); LEV, CON, BOR, R_BOU, _COL = (_g[k] for k in ("LEV", "CON", "BOR", "R_BOU", "_COL")); VER = eval(re.search(r"VER = (np\.array\(\[.*?\]\))", _s).group(1))
def _net():
    n = len(LEV); t = unit(np.gradient(LEV, axis=0)); w = CON - LEV; av = np.array([0, 0, 1.0]); f = np.interp(np.arange(n), [18, 23], [0, 1])[:, None]; inn = w * [1, 1, 0]; tp = t * [1, 1, 0]; tp = tp / np.maximum(np.linalg.norm(tp, axis=1), 1e-6)[:, None]; inn = unit(inn - (inn * tp).sum(1)[:, None] * tp); inn[19:] = unit(np.array([(-1, .12, 0), (-1, .15, 0), (-.97, .24, 0), (-.93, .36, 0), (-.9, .42, 0)]))
    o = unit(w * [.35, .35, 1]); o = unit(o - (o * inn).sum(1)[:, None] * inn); o = unit(o * (1 - f) + np.array([0, 1.0, .25]) * f); r = R_BOU * np.interp(np.arange(n), [0, 20, 23], [1, 1, .55])[:, None]; con = CON.copy(); F_ = LEV + inn * 2 * r + o * .16; cav = -inn * .055 * np.minimum(np.linalg.norm(con - F_, axis=1), 2.2)[:, None]; col = np.arange(n) >= 12; dos = np.where(col[:, None], con - inn * .16 * [1, 1, 0] - np.outer(inn[:, 1], [0, 0, .1078]) * .16, con + av * .55 - inn * .02)
    for k in (10, 11): dos[k, 2] = -113.12 + .1078 * (dos[k, 1] - 13.52) - (-.03 if k == 10 else -.035)
    L = [dos, con, con * .66 + F_ * .34 + cav * .8, con * .30 + F_ * .70 + cav * .8, F_, LEV + inn * 1.62 * r - o * .78 * r, LEV + inn * .92 * r - o * 1.0 * r, LEV + inn * .26 * r - o * .62 * r, LEV.copy(), LEV + o * .42 - inn * .012]
    B = [p for p in BOR] + [np.array(p) for p in ((21.72, 16.74, -105.2), (22.80, 16.88, -108.6), (23.00, 16.98, -111.6), (21.48, 16.34, -113.6))]
    for k in range(len(B), n): B.append(LEV[k] + o[k] * .75 - inn[k] * .05)
    B = np.array(B); d = B - LEV; fl = np.interp(np.arange(n), [0, 8, 11, 14, 15, 23], [.62, .60, .36, .10, 0, 0]); up = np.array([0, 1.0, 0])
    for q in (.14, .34, .62, 1.0): L.append(LEV + d * q + up * (fl * 4 * q * (1 - q))[:, None] * .9)
    return np.stack(L, 1)
f = Grille(_net()).grille
if __name__ == "__main__":
    P = f(np.arange(0, 10.), np.arange(0, 14.)); z = np.load("casq_avant.npz"); from scipy.spatial import cKDTree; V = z["T"].reshape(-1, 3); print("ecart aux sommets de la maille en place (pouces) : ", cKDTree(V).query(P.reshape(-1, 3))[0].reshape(10, 14).max(0).round(3))
