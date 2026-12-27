# -*- coding: utf-8 -*-
"""Essai : meme calage que cale_face2, base de tete libre en hauteur et en rayon, focale imposee ; n'ecrit pas cam_face.json."""
import sys, json, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); from cale_face2 import *
VB = json.load(open(m.TR + "/travail/bas/vues_bas.json"))["a08_f"]; F = lambda L: np.array(L, float) * VB["w"] / 1172 + [VB["x0"], VB["y0"]]
BORD = F([(400, 843.5), (420, 838), (440, 835), (480, 830.5), (520, 828), (560, 827), (600, 827.5), (640, 829), (680, 832), (700, 835), (720, 838.5), (740, 842), (760, 847), (780, 852.5)])
ANN = F([(480, 853), (520, 848), (560, 846), (600, 846), (660, 850), (700, 857), (730, 866)]); SIL = F([(343, 760), (342, 800), (342, 840)])
def res3(p, f, detail=False):
    q0 = np.r_[p[:6], f, p[6:]]; q = deplie(q0[:16]); yb, G = p[15], K.etat(1.0, q["comp"], q["braq"], 0); pr = lambda P, g: proj(q0[:16], P, g, G); x0 = q["x0"]; D, _ = res(q0[:16], True); D.pop("tete"); D.pop("mastic")
    D["bord"] = dist(pr(cercle(yb, q["rt"], x0), "COULISSANT"), BORD) / 2; D["anneau"] = dist(pr(cercle(yb, q["rm"], x0), "COULISSANT"), ANN) / 4
    g = np.radians(np.linspace(150, 210, 61)); s = []
    for i, y in enumerate((8.6, 8.35, 8.1)):
        E = pr(np.stack([x0 + q["rt"] * np.cos(g), np.full(61, y), q["rt"] * np.sin(g)], 1), "COULISSANT"); s.append((E[:, 0].min() - SIL[i, 0]) / 2)
    D["silhouette"] = np.array(s); pri = np.array([(q["rj"] - 2.05) / .12, (q["rc"] - 1.46) / .02, (q["rt"] - 1.5) / .2, (q["rm"] - 1.03) / .1, (q["xg"] - .83) / .06, q["x0"] / .03, (q["braq"] - 2) / 3, (q["comp"] + .7) / .6, (q["yj"] - 14.25) / .12, (yb - 7.85) / .2])
    if detail: return D, pri, q
    return np.concatenate([np.atleast_1d(v) for v in D.values()] + [pri])
c = json.load(open(m.TR + "/travail/bas/cam_face.json")); R = Rot.from_matrix(c["R"]); z = R.apply([[0, -38, -46]])[0] + np.array(c["t"])
for f in (6.0, 7.0, 7.617, 8.5, 9.5, 11.0, 14.0):
    t = np.array(c["t"]) + [0, 0, z[2] * (f * 1000 / c["f"] - 1)]; p0 = np.r_[R.as_rotvec(), t, c["compression"], c["braquage"] / 10, 2.05, 1.46, 1.5, 1.03, .83, c["x0"], 14.2, 7.85]
    s = least_squares(res3, p0, args=(f,), loss="soft_l1", x_scale=[.02, .02, .02, 1, 1, 5, .3, .2, .1, .05, .1, .1, .05, .03, .1, .1], max_nfev=300); D, pri, q = res3(s.x, f, True)
    print("f %5.0f cout %.2f  rt %.3f yb %.3f rm %.3f comp %.2f braq %.2f x0 %.3f | " % (f * 1000, s.cost, q["rt"], s.x[15], q["rm"], q["comp"], q["braq"], q["x0"]) + " ".join("%s %s" % (k, np.round(np.sqrt((np.atleast_1d(v) ** 2).mean()), 2)) for k, v in D.items() if k in ("jupe", "col", "chrome", "bord", "anneau", "silhouette", "pivot bas", "pivot haut", "genou y", "pneu haut")))
