# -*- coding: utf-8 -*-
"""Recale la camera de la photo de face sur les cotes de cotes_train.py, elles-memes confirmees par les deux vues de cote (hauteurs, profondeurs)."""
from trace import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
np.set_printoptions(precision=3, suppress=True)
C0 = np.array(m.CAMS["aopa"]["c"])
def ph(v, L): q = m.VUES[v]; return np.array(L, float) * q["w"] / 1172 + [q["x0"], q["y0"]]
JUPE = ph("6prd11", [(411, 268), (380, 275), (340, 285), (300, 299), (260, 318), (230, 335), (210, 360), (198, 385), (197, 400), (203, 415)])
JUPE_D = ph("6prd11", [(712, 280), (760, 291), (800, 303), (850, 325), (890, 347), (920, 372), (935, 395), (930, 420)])
COL = ph("a08", [(377, 75), (382, 90), (395, 101), (410, 109), (416, 111), (380, 55), (392, 44), (410, 36), (801, 75), (798, 88), (780, 107), (760, 113), (798, 60), (790, 52), (780, 45)])
TETE = ph("ia07gt", [(283, 35), (300, 48), (330, 58), (380, 67), (430, 71), (480, 71), (530, 66), (580, 57), (620, 47), (285, 28)])
MAST = ph("ia07gt", [(342, 38), (350, 28), (370, 20), (420, 13), (470, 13), (520, 20), (555, 30), (570, 42), (560, 53), (520, 60), (460, 64), (400, 62), (355, 52)])
def droites(P, a, b): return np.abs(np.cross(b - a, P - a)) / np.linalg.norm(b - a)
def dist(E, pts):
    E2 = np.roll(E, -1, 0); D = E2 - E; w = pts[:, None] - E[None]; k = np.clip((w * D).sum(2) / np.maximum((D * D).sum(1), 1e-9), 0, 1); return np.linalg.norm(w - k[..., None] * D, axis=2).min(1)
def deplie(p): return dict(rv=p[:3], t=p[3:6], f=p[6] * 1000, comp=p[7], braq=p[8] * 10, rj=p[9], rc=p[10], rt=p[11], rm=p[12], xg=p[13], x0=p[14], yj=p[15])
def proj(p, P, g, G): q = deplie(p); M = G[g] @ K.T2H; H = np.atleast_2d(P) @ M[:3, :3].T + M[:3, 3]; X = Rot.from_rotvec(q["rv"]).apply(H) + q["t"]; return X[:, :2] / X[:, 2:] * q["f"] + C0
def res(p, detail=False):
    q = deplie(p); G = K.etat(1.0, q["comp"], q["braq"], 0); G["COMPAS_H"] = G["COMPAS_HAUT"]; D = {}; pr = lambda P, g: proj(p, P, g, G); x0 = q["x0"]
    D["jupe"] = dist(pr(cercle(q["yj"], q["rj"], x0), "JAMBE"), np.vstack([JUPE, JUPE_D])) / 4; D["col"] = dist(pr(cercle(K.Y_COLLIER[0], q["rc"], x0), "TOURNANT"), COL) / 3; D["tete"] = dist(pr(cercle(7.8, q["rt"], x0), "COULISSANT"), TETE) / 3; D["mastic"] = dist(pr(cercle(7.85, q["rm"], x0), "COULISSANT"), MAST) / 5
    D["chrome"] = [(pr([[x0 + .925, 11.3, 0]], "COULISSANT")[0, 0] - ph("a08", [(727, 200)])[0, 0]) / 3]
    a = K.AXE; T = pr(cerclex(x0, a[1], a[2], 6.94, 361), "COULISSANT"); D["pneu haut"] = [(T[:, 1].min() - ph("ia07gt", [(447, 111)])[0, 1]) / 6]
    for s in (-1, 1):
        for y in (200, 500, 850):                      # rainures : branche avant
            t = np.radians(np.linspace(0, 85, 100)); c = np.stack([np.full(100, x0 + s * q["xg"]), a[1] + 6.8 * np.sin(t), a[2] + 6.8 * np.cos(t)], 1); E = pr(c, "COULISSANT"); xm = {(-1, 200): 340, (-1, 500): 329, (-1, 850): 321, (1, 200): 540, (1, 500): 545, (1, 850): 548}[(s, y)]; P = ph("ia07gt", [(xm, y)])[0]; o = np.argsort(E[:, 1]); D["rain%d%d" % (s, y)] = [(np.interp(P[1], E[o, 1], E[o, 0]) - P[0]) / 4]
        t = np.radians(np.linspace(0, 80, 100)); E = pr(np.stack([np.full(100, x0 + s * 2.46), a[1] + 5.3 * np.sin(t), a[2] + 5.3 * np.cos(t)], 1), "COULISSANT"); P = ph("ia07gt", [((120, 760)[s > 0], 850)])[0]; o = np.argsort(E[:, 1]); D["flanc%d" % s] = [(np.interp(P[1], E[o, 1], E[o, 0]) - P[0]) / 8]
    H, L, N = (np.array(z) for z in (K.COMPAS_HAUT_T, K.COMPAS_BAS_T, K.COMPAS_GENOU_T))
    D["pivot bas"] = ((pr([L + [-1.88, 0, 0], L + [1.88, 0, 0]], "COULISSANT") - ph("a08", [(274, 652), (887, 650)])) / 5).ravel()
    D["pivot haut"] = ((pr([H + [-1.88, 0, 0], H + [1.88, 0, 0]], "TOURNANT") - ph("6prd11", [(219, 465), (899, 463)])) / 6).ravel()
    D["genou y"] = [(pr([N + [.2, 0, 0]], "COMPAS_H")[0, 1] - ph("6prd11", [(600, 597)])[0, 1]) / 6]
    D["index"] = ((pr([[-.315 , 15.2, 3.1], [.315, 15.2, 3.1]], "TOURNANT") - ph("6prd11", [(502, 119), (614, 119)])) / 40).ravel()
    pri = np.array([(q["rj"] - 2.05) / .12, (q["rc"] - 1.43) / .04, (q["rt"] - 1.45) / .1, (q["rm"] - 1.0) / .1, (q["xg"] - .83) / .06, q["x0"] / .03, (q["braq"] - 2) / 3, (q["comp"] + .7) / .6, (q["yj"] - 14.25) / .12])
    if detail: return D, pri
    return np.concatenate([np.atleast_1d(v) for v in D.values()] + [pri])
if __name__ == "__main__":
    c = m.CAMS["aopa"]; best = None
    for f in (4.35, 7, 10, 14):
        R = Rot.from_matrix(c["R"]); t = np.array(c["t"]); z = R.apply([[0, -38, -46]])[0] + t; t = t + [0, 0, z[2] * (f / 4.352 - 1)]
        p0 = np.r_[R.as_rotvec(), t, f, -.7, .2, 2.05, 1.43, 1.45, 1.0, .83, 0., 14.2]
        s = least_squares(res, p0, loss="soft_l1", x_scale=[.02, .02, .02, 1, 1, 5, 1, .3, .2, .1, .05, .1, .1, .05, .03, .1], max_nfev=400); print("depart f", f, "cout %.2f" % s.cost, "f %.0f" % (s.x[6] * 1000), {k: (np.round(v, 3).tolist() if np.ndim(v) else round(float(v), 3)) for k, v in deplie(s.x).items() if k not in ("rv", "t")})
        if best is None or s.cost < best.cost: best = s
    D, pri = res(best.x, True)
    for k, v in D.items(): print("  %-12s" % k, np.round(np.atleast_1d(v), 1))
    print("  a priori", pri); q = deplie(best.x); R = Rot.from_rotvec(q["rv"]).as_matrix(); print("camera T", K.h(*(-R.T @ q["t"])))
    json.dump(dict(f=q["f"], c=C0.tolist(), R=R.tolist(), t=q["t"].tolist(), braquage=q["braq"], compression=q["comp"], x0=q["x0"]), open(m.TR + "/travail/bas/cam_face.json", "w"))
