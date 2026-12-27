# -*- coding: utf-8 -*-
"""Calage commun D + E, version complete : trois GDU 1250W, MD302 (trous 5.22 x 2.09), GMC 711 (10.64 x 1.70), GTC 585 (7.38 x 4.47, plan incline).
Jauge : axe de l'ecran du milieu x=0 ; milieu de son cadre y=13.50 ; face du cadre a=-113.26 (valeurs deja prises par le modele)."""
import json, numpy as np
from scipy.optimize import least_squares
from duo import proj, rayon, sur_plan, tri
P = json.load(open("pts1.json")); C = json.load(open("contours.json")); G = json.load(open("trous_gtc.json"))
P["mdhg"] = dict(D=[1815.2, 1417.3], E=[2329.6, 431.3]); P["mdhd"] = dict(D=[2118.4, 1418.2], E=[2809.6, 703.75]); P["mdbg"] = dict(D=[1814.3, 1538.6], E=[2325.0, 722.5]); P["mdbd"] = dict(D=[2118.6, 1539.1], E=[2807.1, 957.9])
for k in ("L_thg", "L_tbg", "L_vhg", "M_t10", "R_tbg"): P[k].pop("E", 0)
v0d = json.load(open("duo.json")); T = ["thg", "thd", "tbg", "tbd", "vhg", "vbd"]
def dep(v): return dict(D=v[:11], E=v[11:22], g=v[22:31], t=v[31:43].reshape(6, 2), m=v[43:47], b=v[47:52], gm=v[52:57], gt=v[57:63], th=v[63:71].reshape(4, 2))
# g : xL xR dyL dyR daL daR pas ytouches retrait ; m : MD xc yc ac rot ; b : demi-largeur, demi-hauteur du cadre, epaisseur rainure..., ; gm : xc yc ac rot rainure ; gt : x1 x2 yc ac tilt rainure ; th : 4 trous (u,v) dans le plan GTC
def gtc(p, u, v, x):
    c, s = np.cos(p[4]), np.sin(p[4]); return [x + u, p[2] + v * c, p[3] + v * s]
def modele(nom, w):
    g, t, m, b, gm, gt = w["g"], w["t"], w["m"], w["b"], w["gm"], w["gt"]
    if nom.startswith("md"):
        sx = 2.61 if nom[3] == "g" else -2.61; sy = 1.045 if nom[2] == "h" else -1.045; c, s = np.cos(m[3]), np.sin(m[3]); return [m[0] + sx * c - sy * s, m[1] + sx * s + sy * c, m[2]]
    if nom[0] == "G" and nom[2] == "_":
        i = ["thg", "thd", "tbd", "tbg"].index(nom[3:]); return gtc(gt, *w["th"][i], gt[0] if nom[1] == "1" else gt[1])
    if nom.startswith("GMC"):
        i = int(nom[3]); sx = (1, -1, -1, 1)[i] * (5.32 + gm[4]); sy = (1, 1, -1, -1)[i] * (.85 + gm[4]); return [gm[0] + sx, gm[1] + sy + gm[3] * sx, gm[2]]
    if nom.startswith("GTC1"):
        i = int(nom[4]); return gtc(gt, (1, -1, -1, 1)[i] * (3.69 + gt[5]), (1, 1, -1, -1)[i] * (2.235 + gt[5]), gt[0])
    if nom.startswith("GDU_"):
        i = int(nom[5]); u = nom[4]; x, dy, da = dict(L=(g[0], g[2], g[4]), M=(0, 0, 0), R=(g[1], g[3], g[5]))[u]; return [x + (1, -1, -1, 1)[i] * b[0], 13.5 + dy + (1, 1, -1, -1)[i] * b[1], -113.26 + da]
    u, r = nom.split("_"); x, dy, da = dict(L=(g[0], g[2], g[4]), M=(0, 0, 0), R=(g[1], g[3], g[5]))[u]
    if r[0] == "t" and r[1:].isdigit(): k = int(r[1:]); return [x + (6.5 - k) * g[6] + b[2], 13.5 + dy + g[7], -113.26 + da]
    i = T.index(r); return [x + t[i, 0], 13.5 + dy + t[i, 1], -113.26 + da + (g[8] if r[0] == "t" else 0)]
OBS = [(n, im, np.array(q), 1.) for n, d in P.items() if n[:2] in ("L_", "M_", "R_", "md") for im, q in d.items()] + [(n, im, np.array(q), 1.) for n, d in G.items() for im, q in d.items()]
for n, d in C.items():
    if n == "MD": continue
    for i, q in enumerate(d["D"]): OBS.append(("%s%d" % (n, i), "D", np.array(q), 1.5))
def res(v, brut=False):
    w = dep(v); out = []
    for im in "DE":
        sel = [o for o in OBS if o[1] == im]; pr = proj(w[im], [modele(o[0], w) for o in sel]); s = np.array([o[3] * (1. if im == "D" else 1.5) for o in sel])[:, None]; out.append((pr - np.array([o[2] for o in sel])) / s)
    r = np.concatenate(out)
    if brut: return r, [o for im in "DE" for o in OBS if o[1] == im]
    g, m, b, gm, gt, cD, cE = w["g"], w["m"], w["b"], w["gm"], w["gt"], w["D"], w["E"]
    pri = [g[2] / .03, g[3] / .03, g[4] / .05, g[5] / .05, g[8] / .1, (cD[7] - 2500) / 60, (cD[8] - 1666) / 60, cD[9] / .1, cD[10] / .05, (cE[6] - 4293) / 60, (cE[7] - 3360) / 25, (cE[8] - 2240) / 25, cE[9] / .03, cE[10] / .02, m[3] / .01, b[2] / .05, (gm[4] - .015) / .015, (gt[5] - .015) / .015, gm[3] / .01, b[3], b[4]]
    return np.r_[np.arctan(r.ravel() / 3) * 3, pri]
if __name__ == "__main__":
    y0 = 9.75; t0 = np.array([v0d["trous"][k] for k in T]); t0[:, 1] -= y0; g0 = np.array(v0d["g"]); g0[7] -= y0; m0 = np.array(v0d["md"]); m0[1] -= y0; cD0 = np.array(v0d["D"]); cE0 = np.array(v0d["E"]); cD0[1] -= y0; cE0[1] -= y0
    v0 = np.r_[cD0, cE0, g0, t0.ravel(), m0, 6.32, 4.33, 0, 0, 0, -.7, 19.05, -114.6, 0, .015, .65, -6.9, 6.6, -114.2, .3, .015, 3.3, 1.95, -3.3, 1.95, -3.3, -1.95, 3.35, -1.95]
    xs = np.r_[[1, 1, 1, .01, .01, .01, 30, 30, 30, .02, .02] * 2, [.1] * 9, [.1] * 12, [.1, .1, .1, .01], [.1] * 5, [.1, .1, .1, .01, .02], [.1, .1, .1, .1, .05, .02], [.1] * 8]
    s = least_squares(res, v0, x_scale=xs, max_nfev=600); v = s.x; w = dep(v); r, obs = res(v, True); e = np.linalg.norm(r, axis=1) * np.array([o[3] * (1. if o[1] == "D" else 1.5) for o in obs]); im = np.array([o[1] for o in obs])
    J = s.jac; cov = np.linalg.pinv(J.T @ J) * max(1, 2 * s.cost / max(1, len(s.fun) - len(v))); sd = np.sqrt(np.diag(cov)); W = dep(sd)
    print("cout %.1f ; rms D %.2f px sur %d, E %.2f px sur %d" % (s.cost, np.sqrt((e[im == "D"] ** 2).mean()), (im == "D").sum(), np.sqrt((e[im == "E"] ** 2).mean()), (im == "E").sum()))
    for k in w: print(k, np.round(w[k], 4).tolist(), "\n    +/-", np.round(W[k], 4).tolist())
    for o, x, q in zip(obs, r, e):
        if q > 1.8: print("  gros ecart", o[1], o[0], (x * o[3] * (1. if o[1] == "D" else 1.5)).round(2))
    json.dump({k: np.asarray(a).tolist() for k, a in w.items()} | {"sd": {k: np.asarray(a).tolist() for k, a in W.items()}}, open("duo2.json", "w"), indent=0)
