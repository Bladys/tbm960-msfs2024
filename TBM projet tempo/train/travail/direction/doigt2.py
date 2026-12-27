"""Forme du doigt de l'amortisseur : camera de shimmy_00 + position, hauteur et rayon du doigt, ajustes ensemble (niveau 0 = dessus de la plaque)."""
from trace import *
from sup5 import cercle3
H0, H1 = np.array([-1.751, 0, .689]), np.array([-1.351, 0, 1.090]); U = np.array([0, 1.0, 0])
def boite_(c, r, q): p = proj(cercle3(c, U, r), q); return np.array([p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()])
def dist_ligne(P, a, b): a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); return (P[0] - a[0]) * t[1] - (P[1] - a[1]) * t[0]
def bords(c, r, q):
    C = centre(q); v = np.array(c, float) - C; n = np.cross(U, v); n /= np.linalg.norm(n); L2 = v - (v @ U) * U; di = np.linalg.norm(L2); w = L2 / di; s = r / di; return proj(np.array([c - w * r * s + e * n * r * np.sqrt(1 - s * s) for e in (1, -1)]), q)
OBS0, OBS1, OBSE = np.array([413.3, 502.2, 213, 287]), np.array([325.8, 411, 303, 375]), np.array([555.6, 639, 541, 588.7]); G, Dr = ((531, 405.6), (552, 556.7)), ((611, 396.7), (637.8, 543)); PAD = np.array([499, 635.5])       # largeur de l'embase du conge
def res(p, detail=False):
    q = p[:6]; R, mx, mz, he, re, rc = p[6:12]; m = np.array([mx, 0, mz]); T = [boite_(H0, R, q) - OBS0, boite_(H1, R, q) - OBS1, boite_(m + he * U, re, q) - OBSE]
    for h in (.35, .75):
        b = bords(m + h * U, rc, q); b = b[np.argsort(b[:, 0])]; T += [np.array([dist_ligne(b[0], *G), dist_ligne(b[1], *Dr)])]
    T.append(np.array([(R - .19) * 100, (rc - .17) * 60])); return np.concatenate(T)
best = []
for vue in ((0, 1, 0), (.5, 1, .3), (-.5, 1, .3), (.5, 1, -.5), (-.5, 1, -.5)):
    for r in range(0, 360, 30):
        q = np.array(depart(vue, 5, r), float); q[3:6] -= Ro.from_rotvec(q[:3]).apply((H0 + H1) / 2)
        for mz in (.23,):
            try: s = least_squares(res, np.r_[q, .19, -1.28, mz, 1.1, .155, .17], loss="soft_l1", f_scale=2, max_nfev=400)
            except Exception: continue
            z = Ro.from_rotvec(s.x[:3]).apply(H0)[2] + s.x[5]
            if z > .5: best.append((s.cost, s.x))
best.sort(key=lambda a: a[0]); vus = []
for c, x in best:
    if all(np.linalg.norm(x[7:10] - y) > .05 for y in vus):
        vus.append(x[7:10]); print("cout %.1f" % c, "camera", np.round(centre(x[:6]), 2), "R %.3f doigt (%.3f ; %.3f) haut %.3f r bout %.3f r corps %.3f" % tuple(x[6:12])); print("   ", np.round(res(x), 1).tolist())
    if len(vus) > 4: break
np.savez(D + "pose_doigt2.npz", q=best[0][1][:6], p=best[0][1])
# niveaux le long du doigt : debut du poli, embase
q = best[0][1][:6]; mx, mz = best[0][1][7:9]
for h in (0, .05, .1, .15, .2, .25, .3, .35, .4): print(h, "axe", np.round(proj(np.array([[mx, h, mz]]), q)[0], 1), "bords r=.33", np.round(bords(np.array([mx, h, mz]), .33, q), 1).tolist(), "r=.17", np.round(bords(np.array([mx, h, mz]), .17, q), 1).tolist(), "boite r .17", np.round(boite_(np.array([mx, h, mz]), .17, q), 1).tolist(), "boite r .33", np.round(boite_(np.array([mx, h, mz]), .33, q), 1).tolist())
