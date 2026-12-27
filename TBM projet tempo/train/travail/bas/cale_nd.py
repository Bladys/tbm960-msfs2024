# -*- coding: utf-8 -*-
"""Cale la camera de ndnrym (cote gauche, TBM de la famille, jambe chargee) sur les cotes ; ajoute la vue ndnrym a mes cameras."""
import sys, json, math, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
np.set_printoptions(precision=2, suppress=True); B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"
def cer(y, r, n=181): t = np.radians(np.linspace(0, 360, n)); return np.stack([r * np.sin(t), np.full(n, y), r * np.cos(t)], 1)
H, L, N = (np.array(z) for z in (K.COMPAS_HAUT_T, K.COMPAS_BAS_T, K.COMPAS_GENOU_T))
s = (N - H) / np.linalg.norm(N - H); w = np.array([0, -s[2], s[1]]); w = -np.array([0, s[2], -s[1]]); oreille = H + [1.9, 0, 0] + .34 * s + .89 * np.array([0, -s[2], s[1]])
def pose(p): return Rot.from_rotvec(p[:3]), p[3:6], p[6] * 1000, p[7], p[8] * 10
def proj(p, P, g, G): R, t, f, c, b = pose(p); M = G[g] @ K.T2H; h = np.atleast_2d(np.asarray(P, float)) @ M[:3, :3].T + M[:3, 3]; X = R.apply(h) + t; return X[:, :2] / X[:, 2:] * f + [640, 360]
def res(p, detail=False):
    G = K.etat(1.0, p[7], p[8] * 10, 0); pr = lambda P, g: proj(p, P, g, G); D = {}
    D["pivot haut"] = (pr(H + [1.96, 0, 0], "TOURNANT")[0] - (501, 367)) / 2
    D["pivot bas"] = (pr(L + [1.93, 0, 0], "COULISSANT")[0] - (422, 723)) / 2.5
    D["genou"] = (pr(N + [1.05, 0, 0], "COMPAS_HAUT")[0] - (85, 421)) / 3
    D["oreille"] = (pr(oreille, "COMPAS_HAUT")[0] - (482, 436)) / 3
    D["galet"] = (pr(np.array(K.GALET_T) + [.6, 0, 0], "JAMBE")[0] - (1130, 400)) / 8
    for nom, y0, g, r, Y in (("chrome", 0, "COULISSANT", K.R_TIGE, np.linspace(9.95, 13, 9)),):
        E = [pr(cer(y, r), g) for y in Y]; g_ = np.array([e[e[:, 0].argmin()] for e in E]); d_ = np.array([e[e[:, 0].argmax()] for e in E])
        for q, A, L_ in (("g", g_, ((588, 480), (571, 560))), ("d", d_, ((750, 480), (737, 560)))):
            o = np.argsort(A[:, 1]); D[nom + q] = [(np.interp(y, A[o, 1], A[o, 0]) - x) / 2.5 for x, y in L_]
    E = pr(cer(12.30, 1.46), "TOURNANT"); k = E[:, 1].argmax(); D["collier bas"] = [(E[k, 1] - 461.5) / 2, (E[:, 0].max() - 813) / 4]
    E = pr(cer(9.95, 1.03), "COULISSANT"); k = E[:, 1].argmax(); D["cordon"] = [(E[k, 1] - 649) / 3, (E[k, 0] - 690) / 12]
    E = pr(cer(9.4, 1.50), "COULISSANT"); D["tete droite"] = [(E[:, 0].max() - 772) / 4]
    pri = [(p[7] - 0) / .4, p[8] * 10 / 4]
    if detail: return D, pri
    return np.concatenate([np.atleast_1d(v) for v in D.values()] + [pri])
best = None
for f in (1.0, 1.6, 2.4, 3.5):
    # depart : camera a gauche, un peu au-dessus ; axes camera : x image = -avant, y image = bas, z = vers la jambe
    z = -np.array(K.dt(1, .35, .1)); z = z / np.linalg.norm(z); x = -np.array(K.dt(0, 0, 1)); x = x - z * (x @ z); x /= np.linalg.norm(x); y = np.cross(z, x); R0 = np.stack([x, y, z]); 
    if (R0 @ np.array(K.dt(0, 1, 0)))[1] > 0: print("signe")
    d = f * 1000 / 80; C = np.array(K.t(0, 11, 2)) - z * d; p0 = np.r_[Rot.from_matrix(R0).as_rotvec(), -R0 @ C, f, 0, 0]
    q = least_squares(res, p0, loss="soft_l1", x_scale=[.02, .02, .02, 1, 1, 3, .3, .2, .2], max_nfev=600); print("f0", f, "cout %.2f" % q.cost, "f %.0f comp %.2f braq %.1f" % (q.x[6] * 1000, q.x[7], q.x[8] * 10))
    if best is None or q.cost < best.cost: best = q
D, pri = res(best.x, True)
for k, v in D.items(): print("  %-12s" % k, np.round(np.atleast_1d(v), 2))
R, t, f, c, b = pose(best.x); print("camera T", K.h(*(-R.as_matrix().T @ t)))
J = json.load(open(B + "cameras_bas.json")); J["nd"] = dict(f=f, c=[640., 360.], R=R.as_matrix().tolist(), t=t.tolist(), braquage=b, compression=c); json.dump(J, open(B + "cameras_bas.json", "w"))
V = json.load(open(B + "vues_bas.json")); V["ndnrym"] = dict(photo="nd", x0=20, y0=130, w=800, fichier="travail/bas/vues/ph_ndnrym.jpg"); json.dump(V, open(B + "vues_bas.json", "w"))
from PIL import Image
p = Image.open(B + "../../photos/ndnrym.jpg").convert("RGB"); h = 800 * 938 / 1172; p.crop((20, 130, 820, int(130 + h))).resize((1172, 938), Image.LANCZOS).save(B + "vues/ph_ndnrym.jpg", quality=94)
