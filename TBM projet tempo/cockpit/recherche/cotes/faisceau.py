# -*- coding: utf-8 -*-
"""Calage commun de trois photos : D (F-WWRJ de face), E (F-HAHF oblique), A (F-HAHF en vol, Canon R5 20 mm).
Etalons du commerce : trous MD302 5.22 x 2.09 ; GMC 711 10.64 x 1.70 ; GTC 585 7.38 x 4.47. Jauge : axe de l'ecran du milieu x=0, milieu de son cadre y=13.50, face du cadre a=-113.26."""
import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
from duo import proj, rayon, sur_plan, tri, S0
from duo2 import modele, T
NB = dict(D=11, E=11, A=11); STRUCT = [("g", 9), ("t", 12), ("m", 4), ("b", 5), ("gm", 5), ("gt", 6), ("th", 8)]
def dep(v):
    w, i = {}, 0
    for k in "DEA": w[k] = v[i:i + 11]; i += 11
    for k, n in STRUCT: w[k] = v[i:i + n].reshape(-1, 2) if k in ("t", "th") else v[i:i + n]; i += n
    return w
def charge():
    P = json.load(open("pts1.json")); C = json.load(open("contours.json")); G = json.load(open("trous_gtc.json")); Q = json.load(open("pts2.json"))
    P["mdhg"] = dict(D=[1815.2, 1417.3], E=[2329.6, 431.3]); P["mdhd"] = dict(D=[2118.4, 1418.2], E=[2809.6, 703.75]); P["mdbg"] = dict(D=[1814.3, 1538.6], E=[2325.0, 722.5]); P["mdbd"] = dict(D=[2118.6, 1539.1], E=[2807.1, 957.9])
    for k in ("L_thg", "L_tbg", "L_vhg", "M_t10", "R_tbg"): P[k].pop("E", 0)
    for d in (G, {k: {"A": x["A"]} for k, x in Q.items() if "A" in x}):
        for k, x in d.items(): P.setdefault(k, {}).update(x)
    SIG = dict(D=1., E=1.5, A=1.2); O = [(n, im, np.array(q), SIG[im]) for n, d in P.items() if n[:2] in ("L_", "M_", "R_", "md", "G1", "G2") for im, q in d.items()]
    for n, d in C.items():
        if n == "MD": continue
        for im, L in d.items():
            for i, q in enumerate(L):
                if im == "A" and n.startswith("GDU") and i < 2: continue
                O.append(("%s%d" % (n, i), im, np.array(q), SIG[im] * 1.5))
    return O
if __name__ == "__main__":
    O = charge(); w0 = json.load(open("duo2.json")); nom = np.array([o[0] for o in O]); im = np.array([o[1] for o in O]); q = np.array([o[2] for o in O]); sg = np.array([o[3] for o in O])
    from types import SimpleNamespace
    # camera A : resection initiale sur le modele connu
    wN = {k: np.array(v) for k, v in w0.items() if k != "sd"}; sA = im == "A"; X = np.array([modele(n, wN) for n in nom[sA]])
    bst = None
    for Ca in (-160, -170, -150):
        for pit in (.1, .25):
            v0 = np.r_[[1., 23., Ca], R.from_euler("x", pit).as_rotvec(), 4551., 3000., 1300., 0, 0]
            s = least_squares(lambda c: np.r_[np.arctan((proj(c, X) - q[sA]).ravel() / 5) * 5, (c[6] - 4551) / 200, (c[7] - 3000) / 400, (c[8] - 1687) / 500, c[9] / .05, c[10] / .03], v0, x_scale=[1, 1, 1, .01, .01, .01, 50, 50, 50, .02, .02], max_nfev=300)
            if bst is None or s.cost < bst.cost: bst = s
    print("resection A cout %.1f" % bst.cost, bst.x.round(4))
    v0 = np.concatenate([wN["D"], wN["E"], bst.x] + [wN[k].ravel() for k, n in STRUCT])
    def res(v, brut=False):
        w = dep(v); r = np.zeros((len(O), 2)); X = np.array([modele(n, w) for n in nom])
        for k in "DEA": s = im == k; r[s] = proj(w[k], X[s]) - q[s]
        if brut: return r
        r = r / sg[:, None]; g, m, b, gm, gt, cD, cE, cA = (w[k] for k in ("g", "m", "b", "gm", "gt", "D", "E", "A"))
        pri = [g[2] / .03, g[3] / .03, g[4] / .05, g[5] / .05, g[8] / .1, (cD[7] - 2500) / 60, (cD[8] - 1666) / 60, cD[9] / .1, cD[10] / .05, (cE[6] - 4293) / 60, (cE[7] - 3360) / 25, (cE[8] - 2240) / 25, cE[9] / .03, cE[10] / .02, (cA[6] - 4551) / 150, cA[9] / .04, cA[10] / .03, m[3] / .01, b[2] / .05, (gm[4] - .015) / .015, (gt[5] - .015) / .015, gm[3] / .01, b[3], b[4]]
        return np.r_[np.arctan(r.ravel() / 3) * 3, pri]
    xs = np.r_[[1, 1, 1, .01, .01, .01, 30, 30, 30, .02, .02] * 3, [.1] * 9, [.1] * 12, [.1, .1, .1, .01], [.1] * 5, [.1, .1, .1, .01, .02], [.1, .1, .1, .1, .05, .02], [.1] * 8]
    s = least_squares(res, v0, x_scale=xs, max_nfev=800); v = s.x; w = dep(v); r = res(v, True); e = np.linalg.norm(r, axis=1)
    J = s.jac; cov = np.linalg.pinv(J.T @ J) * max(1, 2 * s.cost / max(1, len(s.fun) - len(v))); W = dep(np.sqrt(np.diag(cov)))
    print("cout %.1f ;" % s.cost, " ".join("%s rms %.2f px sur %d ;" % (k, np.sqrt((e[im == k] ** 2).mean()), (im == k).sum()) for k in "DEA"))
    for k in w: print(k, np.round(w[k], 4).tolist(), "\n    +/-", np.round(W[k], 4).tolist())
    for i in np.argsort(-e / sg)[:14]: print("  ecart", im[i], nom[i], r[i].round(2))
    json.dump({k: np.asarray(a).tolist() for k, a in w.items()} | {"sd": {k: np.asarray(a).tolist() for k, a in W.items()}}, open("faisceau.json", "w"), indent=0)
