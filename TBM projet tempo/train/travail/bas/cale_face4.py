# -*- coding: utf-8 -*-
"""Essai : base de tete libre (hauteur, rayon, conge), contours avant et arriere du dessous ; focale libre ou imposee ; ecrit cam_face4.json seulement."""
import sys, json, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); from cale_face2 import *
VB = json.load(open(m.TR + "/travail/bas/vues_bas.json"))["a08_f"]; F = lambda L: np.array(L, float) * VB["w"] / 1172 + [VB["x0"], VB["y0"]]
BORD = F([(400, 843.5), (420, 838), (440, 835), (480, 830.5), (520, 828), (560, 827), (600, 827.5), (640, 829), (680, 832), (700, 835), (720, 838.5), (740, 842), (760, 847), (780, 852.5)])
ARR = F([(360, 888), (380, 898), (400, 904.5), (420, 909.5), (440, 913), (460, 916), (480, 918.5), (500, 920)])
ANN = F([(425, 872), (430, 867), (440, 860), (480, 853), (520, 848), (560, 846), (600, 846), (660, 850), (700, 857), (430, 884), (440, 893), (460, 900), (480, 907), (500, 911), (540, 914), (560, 914)]); SIL = F([(343, 760), (342, 800), (342, 840)])
NOMS = ("rv", "t")
def res4(p, f, w=1.0, detail=False):
    ff = f if f else p[18]; q0 = np.r_[p[:6], ff, p[6:15]]; q = deplie(q0); yb, re, dz, G = p[15], p[16], p[17], K.etat(1.0, q["comp"], q["braq"], 0); pr = lambda P, g: proj(q0, P, g, G); x0 = q["x0"]; D, _ = res(q0, True); D.pop("tete"); D.pop("mastic")
    dec = lambda E: E + [0, 0, dz]                                            # dz : tete decalee le long de Z (excentrement)
    D["bord"] = w * dist(pr(dec(cercle(yb + re * .9, q["rt"], x0)), "COULISSANT"), BORD) / 2; D["arriere"] = w * dist(pr(dec(cercle(yb + .015 * re / .1, q["rt"] - .83 * re, x0)), "COULISSANT"), ARR) / 2; D["anneau"] = w * dist(pr(dec(cercle(yb, q["rm"], x0)), "COULISSANT"), ANN) / 4
    g = np.radians(np.linspace(150, 210, 61)); s = []
    for i, y in enumerate((8.6, 8.35, 8.1)):
        E = pr(np.stack([x0 + q["rt"] * np.cos(g), np.full(61, y), q["rt"] * np.sin(g) + dz], 1), "COULISSANT"); s.append(w * (E[:, 0].min() - SIL[i, 0]) / 2)
    D["silhouette"] = np.array(s); pri = np.array([(q["rj"] - 2.05) / .12, (q["rc"] - 1.46) / .02, (q["rt"] - 1.5) / .2, (q["rm"] - 1.03) / .1, (q["xg"] - .83) / .06, q["x0"] / .03, (q["braq"] - 2) / 3, (q["comp"] + .7) / .6, (q["yj"] - 14.25) / .12, (yb - 7.85) / .2, (re - .08) / .08, dz / .05])
    if detail: return D, pri, q, q0
    return np.concatenate([np.atleast_1d(v) for v in D.values()] + [pri])
c = json.load(open(m.TR + "/travail/bas/cam_face.json")); R = Rot.from_matrix(c["R"]); z = R.apply([[0, -38, -46]])[0] + np.array(c["t"]); best = None
for f, w in ((7.617, 1), (9.5, 1), (12.0, 1), (0, 1), (0, 2)):
    f1 = f or 9.0; t = np.array(c["t"]) + [0, 0, z[2] * (f1 * 1000 / c["f"] - 1)]; p0 = np.r_[R.as_rotvec(), t, c["compression"], c["braquage"] / 10, 2.05, 1.46, 1.5, 1.03, .83, c["x0"], 14.2, 7.85, .08, 0., f1]
    s = least_squares(res4, p0, args=(f, w), loss="soft_l1", x_scale=[.02, .02, .02, 1, 1, 5, .3, .2, .1, .05, .1, .1, .05, .03, .1, .1, .05, .05, 1], max_nfev=500); D, pri, q, q0 = res4(s.x, f, w, True); Rm = Rot.from_rotvec(q["rv"]).as_matrix(); cam = np.linalg.inv(K.T2H) @ np.r_[-Rm.T @ q["t"], 1]
    print("f %5.0f w%g cout %.2f rt %.3f yb %.3f re %.3f dz %+.3f rm %.3f comp %.2f braq %.2f cam T %s | " % (q["f"], w, s.cost, q["rt"], s.x[15], s.x[16], s.x[17], q["rm"], q["comp"], q["braq"], np.round(cam[:3], 1)) + " ".join("%s %s" % (k, np.round(np.sqrt((np.atleast_1d(v) ** 2).mean()), 2)) for k, v in D.items() if k in ("jupe", "col", "chrome", "bord", "arriere", "anneau", "silhouette", "pivot bas", "pivot haut", "genou y", "pneu haut")))
json.dump(dict(f=q["f"], c=C0.tolist(), R=Rm.tolist(), t=q["t"].tolist(), braquage=q["braq"], compression=q["comp"], x0=q["x0"]), open(m.TR + "/travail/bas/cam_face4.json", "w"))
