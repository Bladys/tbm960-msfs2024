# Calage commun : 653 deja calee par l'equipe du poste (planche), 652 et 654 par points communs + contours des hublots.
import json, sys, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from liens import L, PH
CF = np.array([-0.7034244994677683, 20.109560957298257, -217.98974350298514, 0.11797996907175333, 0.04708282922828157, -0.011791545627176828, 3304.356877887821, 2195.298649399118, 3326.95660556017, 0.03476825528097854, 0.007308321652668334])
NOMS = list(L); FO = {"EB237652": 2240., "EB237654": 4480.}; CTR = {"EB237652": (3360., 2240.), "EB237654": (2240., 3360.)}
SG = {"EB237652": 9., "EB237653": 9., "EB237654": 14.}
def dep(p):
    cam = {"EB237653": CF.copy()}; cam["EB237653"][:6] += p[0:6] * np.r_[1, 1, 1, .01, .01, .01]
    for i, n in enumerate(("EB237652", "EB237654")): q = p[6 + 8 * i:14 + 8 * i]; cam[n] = np.r_[q[:7], CTR[n], q[7], 0.]
    return cam, p[22], p[23], p[24:].reshape(-1, 3)
def res(p, det=False, hub=True):
    cam, d, t, X = dep(p); r = []; D = {}
    for i, n in enumerate(NOMS):
        for k, q in L[n].items():
            uv, z = K.proj(cam[PH[k]], X[i]); e = uv[0] - np.array(q); r.append(np.arctan(e / SG[PH[k]] / 3) * 3); D.setdefault(n, {})[k] = e.round(0)
    if hub:
        for n in K.OBS:
            W_, H_ = K.TAILLE[n]
            for w, k in K.OBS[n].items():
                h = np.array(K.B[n][k]["hull"]); uv, z = K.proj(cam[n], K.deforme(w, d, t)); e = K.dist(uv, h); b = (uv[:, 0] < 30) | (uv[:, 0] > W_ - 30)
                if n == "EB237654" and w == "R1": b |= uv[:, 1] > 1800
                if n == "EB237652" and w == "R2": b |= uv[:, 0] < 2600
                e = np.where(b, 0, e); r.append(np.arctan(e / 25. / 3) * 3 * .5); D["H " + n[-3:] + " " + w] = round(float(np.sqrt((e[~b] ** 2).mean())), 1) if (~b).any() else None
    r.append(p[0:6] / np.r_[.4, .4, .6, .4, .4, .4]); r.append([(d - .2) / .4, (t - .6) / .6])
    for i, n in enumerate(("EB237652", "EB237654")): q = p[6 + 8 * i:14 + 8 * i]; r.append([(q[6] / FO[n] - 1) / .012, q[7] / .015])
    return D if det else np.concatenate([np.ravel(x) for x in r])
if __name__ == "__main__":
    c0 = json.load(open(K.W + "cameras.json")); a0 = np.array([28.5, 14.3, -227.4, .086, -1.13, -.103, 2240, .003]); c00 = np.array([10.6, 8., -213., .06, -.644, -.097, 4480, 0.])
    # depart des points : sur le rayon de 653 (ou 652) a distance plausible
    cam0 = {"EB237653": CF, "EB237652": np.r_[a0[:7], CTR["EB237652"], a0[7], 0], "EB237654": np.r_[c00[:7], CTR["EB237654"], c00[7], 0]}
    X0 = []
    for n in NOMS:
        k = "b" if "b" in L[n] else "a"; c = cam0[PH[k]]; d = K.rayon(c, [L[n][k]])[0]; X0.append(c[:3] + d * (40 if n.startswith("s") else 45))
    p = np.r_[np.zeros(6), a0, c00, .2, .6, np.ravel(X0)]; xs = np.r_[np.ones(6) * .3, [2, 2, 2, .02, .02, .02, 20, .01] * 2, .2, .5, np.ones(3 * len(NOMS)) * 5]
    s = least_squares(res, p, x_scale=xs, max_nfev=300, args=(False, True)); s = least_squares(res, s.x, x_scale=xs, max_nfev=600); p = s.x; cam, d, t, X = dep(p)
    J = s.jac; cov = np.linalg.pinv(J.T @ J); sd = np.sqrt(np.maximum(np.diag(cov), 0)); print("cout %.1f  d %.2f t %.2f" % (s.cost, d, t), "F bouge", p[:6].round(2))
    for i, n in enumerate(("EB237652", "EB237654")): print(n, "C", cam[n][:3].round(2), "f %.0f k1 %.4f" % (cam[n][6], cam[n][9]), "+/-", sd[6 + 8 * i:9 + 8 * i].round(2))
    D = res(p, True)
    for i, n in enumerate(NOMS): print("%-17s %s +/- %s | %s" % (n, X[i].round(2), sd[24 + 3 * i:27 + 3 * i].round(2), {k: v.tolist() for k, v in D[n].items()}))
    print({k: v for k, v in D.items() if k.startswith("H ")}); json.dump({n: c.tolist() for n, c in cam.items()} | {"d": d, "t": t, "X": {n: X[i].tolist() for i, n in enumerate(NOMS)}, "sd": {n: sd[24 + 3 * i:27 + 3 * i].tolist() for i, n in enumerate(NOMS)}}, open(K.W + "cabine_cam.json", "w"), indent=0)
