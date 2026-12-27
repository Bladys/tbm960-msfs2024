# -*- coding: utf-8 -*-
"""Recale la photo de face du 960 (aopa) : points du bas pris au calage d'origine, points du haut pris sur la fonderie ; focale libre. Ecrit ref/cam_aopa_corps.json (fichier a moi)."""
import sys, os, json, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
import trace as Tr
from t91 import vers_photo
K = Tr.K; TR = Tr.TR
# --- points du bas : ceux du faisceau d'origine, ramenes au repere T
os.chdir(TR); av = sys.argv; sys.argv = ["x"]; src = open("faisceau2.py", encoding="utf-8").read(); src = src[:src.index("if __name__==")]; G = {"__name__": "lu"}; exec(src, G); sys.argv = av; os.chdir(H)
J = json.load(open(TR + "/faisceau2.json")); v = np.array(J["v"]); NB = J["NB"]; P = G["deplie"](v[:NB])[4]; w = v[NB:NB + 10]; q = G["pts2"](P, w[7], w[8]); BAS = {}
for n, (m, s) in G["NV"]["aopa"]["pts"].items(): BAS[n] = (.985 * (np.array(q[n], float) + np.array([0, 10.03, -.29])), np.array(m, float), s)
# --- points du haut
z28, z28b, z7 = "28kemb:-1.7,22.2,2.5:1.9", "28kemb:0,25.2,1.9:2.2", "7b222a:-.3,17.2,2.6:1.4"
AXE = [vers_photo(z28, *p) for p in ((650, 538), (860, 540))]; DIA = [(vers_photo(z28, 650, 347), vers_photo(z28, 650, 729)), (vers_photo(z28, 850, 364), vers_photo(z28, 850, 715))]
BOU = {"N1": vers_photo(z7, 1520 - 1000, 735), "N2": vers_photo(z7, 1522 - 1000, 157)}; RON = [(vers_photo(z7, 520, 607), vers_photo(z7, 520, 862)), (vers_photo(z7, 522, 30), vers_photo(z7, 522, 283))]
F3 = dict(axe=(21.87, 2.40), N1=(-.24, 16.39, 2.71), N2=(-.24, 18.05, 2.69))
def proj(x, Q): Y = (np.atleast_2d(Q) - x[3:6]) @ Rot.from_rotvec(x[:3]).as_matrix().T; return np.stack([x[6] * Y[:, 0] / Y[:, 2] + 4043 / 2, x[6] * Y[:, 1] / Y[:, 2] + 6061 / 2], 1)
def depart():
    c = json.load(open(TR + "/cameras.json"))["aopa"]; R = np.array(c["R"]) @ K.T2H[:3, :3]; t = np.array(c["R"]) @ K.T2H[:3, 3] + np.array(c["t"]); return np.r_[Rot.from_matrix(R).as_rotvec(), -R.T @ t, c["f"]]
def bord_axe(x, X):
    """v haut et bas de la silhouette de l'axe chrome a l'abscisse X."""
    t = np.linspace(0, 2 * np.pi, 121); p = proj(x, np.stack([np.full(121, X), F3["axe"][0] + .49 * np.cos(t), F3["axe"][1] + .49 * np.sin(t)], 1)); return p[:, 0].mean(), p[:, 1].min(), p[:, 1].max()
def axe_v(x, u):
    a, b = proj(x, [(-1.4, *F3["axe"]), (.4, *F3["axe"])]); return a[1] + (u - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
def res(x, haut=True, det=False, sb=1.0):
    r, D = [], {}
    for n, (p, m, s) in BAS.items():
        if n in ("PHc", "VSd", "VSg"): continue
        e = proj(x, p)[0] - m; r += list(e / (s * 2 * sb)); D[n] = e
    if haut:
        for n in ("N1", "N2"): e = proj(x, F3[n])[0] - np.array(BOU[n]); r += list(e / 6); D[n] = e
        for u, vv in AXE: e = axe_v(x, u) - vv; r.append(e / 6); D["axe %.0f" % u] = e
        for (h, b), X in zip(DIA, (-1.35, -.55)): _, a, c = bord_axe(x, X); e = (c - a) - (b[1] - h[1]); r.append(e / 12); D["diametre %.2f" % X] = e
    r.append((x[6] - 4352) / 6000); return D if det else np.array(r)
if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True); x0 = depart(); print("points du bas (T)"); [print("  %-4s" % n, p, m) for n, (p, m, s) in BAS.items()]
    print("pose fournie : camera", x0[3:6], "f %.0f" % x0[6]); [print("   %-14s" % n, np.round(e, 1)) for n, e in res(x0, True, True).items()]
    best = None
    for f in (3500, 4352, 6000, 8000, 12000):
        x = x0.copy(); d = np.array([0, 17., 2.]) - x0[3:6]; x[3:6] = np.array([0, 17., 2.]) - d * f / 4352; x[6] = f
        for sb in (1.0,): s = least_squares(res, x, loss="soft_l1", x_scale=[.01, .01, .01, 1, 1, 1, 100], max_nfev=2000); print("depart f %5.0f -> cout %.1f camera %s f %.0f" % (f, s.cost, np.round(s.x[3:6], 2), s.x[6])); best = s if best is None or s.cost < best.cost else best
    x = best.x; print("pose recalee : camera", x[3:6], "f %.0f" % x[6]); [print("   %-14s" % n, np.round(e, 1)) for n, e in res(x, True, True).items()]
    json.dump(dict(x=x.tolist()), open(Tr.TR + "/travail/corps/ref/cam_aopa_corps.json", "w"))
