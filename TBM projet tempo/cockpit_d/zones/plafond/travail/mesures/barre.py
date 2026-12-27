# -*- coding: utf-8 -*-
"""Place de la barre de coupure et forme de la garde : camera calee sur la tole (images 2643 relevee, 2376 baissee), puis points ramenes dans des plans connus."""
import sys, time, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle")
import repere as R
from scipy.optimize import least_squares
B = R.PLANS["superieur"]; H = lambda arc, s, n=0.0: B.p(-arc, s, n); t0 = time.time()
def rodr(w):
    t = np.linalg.norm(w) + 1e-12; k = w / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def proj(c, P, pp):
    Q = (np.atleast_2d(P) - c[:3]) @ rodr(c[3:6]).T; z = np.where(np.abs(Q[:, 2]) < 1e-3, 1e-3, Q[:, 2]); return np.stack([pp[0] + c[6] * 1000 * Q[:, 0] / z, pp[1] + c[6] * 1000 * Q[:, 1] / z], 1)
def rayon(c, z, pp):
    d = np.array([(z[0] - pp[0]) / (c[6] * 1000), (z[1] - pp[1]) / (c[6] * 1000), 1.0]); return c[:3], rodr(c[3:6]).T @ d
V = {
 "2643": dict(pp=((573 - 414) / .3575, (322 - 130) / .3575), pts=[((18.5, 32.6, 1.0), (203, 341)), ((-13.7, 32.6, 1.0), (438, 397)), ((-86.8, 34.5, 1.0), (909, 473))],
   lig=[(-53.0, None, (712, 340)), (-53.0, None, (683, 450)), (-53.0, None, (640, 620)), (None, 59.4, (100, 48)), (None, 59.4, (300, 111)), (None, 59.4, (600, 205)), (None, 0.0, (345, 604)), (None, 0.0, (470, 629)), (None, 0.0, (10, 541))]),
 "2376": dict(pp=((573 - 618) / .44, (322 - 32) / .44), pts=[((67.7, 51.1, 1.0), (138, 169)), ((53.1, 51.1, 1.0), (231, 177)), ((-86.8, 34.5, 1.0), (1053, 312))],
   lig=[(80.8, None, (77, 150)), (80.8, None, (62, 330)), (80.8, None, (51, 460)), (-53.0, None, (857, 200)), (-53.0, None, (850, 330)), (-53.0, None, (841, 480)), (None, 59.4, (200, 107)), (None, 59.4, (500, 129)), (None, 59.4, (800, 150)), (None, 0.0, (120, 496)), (None, 0.0, (300, 504)), (None, 0.0, (650, 510)), (None, 0.0, (1000, 511))])}
AR = np.linspace(-140, 140, 57); HAUT = np.array([H(x, 59.4) for x in AR]); BAS = np.array([H(x, 0.0) for x in AR])
for d in V.values():
    d["P"] = np.array([H(*q) for q, _ in d["pts"]]); d["Z"] = np.array([z for _, z in d["pts"]], float); d["K"] = [(np.array([H(a, 8.0), H(a, 52.0)]) if a is not None else (HAUT if s else BAS), np.array(z, float)) for a, s, z in d["lig"]]
def residus(c, d):
    r = list((proj(c, d["P"], d["pp"]) - d["Z"]).ravel())
    for K, z in d["K"]:
        L = proj(c, K, d["pp"])
        if len(L) == 2: p, q = L
        else: i = int(np.argmin(((L - z) ** 2).sum(1))); i = min(max(i, 1), len(L) - 2); p, q = L[i - 1], L[i + 1]
        t = (q - p) / (np.linalg.norm(q - p) + 1e-9); w = z - p; r.append(w[0] * t[1] - w[1] * t[0])
    return np.array(r)
if __name__ == "__main__":
    sol = []
    for nom, d in V.items():
        best = None
        for dx in (-6, 2, 10):
            for dist in (14, 22):
                for f in (2.2, 3.2):
                    n = B.n; P0 = H(0, 30.0) + n * dist * .8 + np.array([dx, -3, -4.0]); z = H(-15, 30.0) - P0; z = z / np.linalg.norm(z); x = np.array([-1.0, 0, 0]); x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); M = np.stack([x, y, z]); th = np.arccos(np.clip((np.trace(M) - 1) / 2, -1, 1)); ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * np.sin(th) + 1e-12)
                    s = least_squares(residus, np.r_[P0, ax * th, f], args=(d,), loss="soft_l1", f_scale=3.0, x_scale=np.r_[1, 1, 1, .1, .1, .1, .3], max_nfev=250)
                    if best is None or s.cost < best.cost: best = s
        r = residus(best.x, d); print(nom, "cout %.2f" % best.cost, "camera", np.round(best.x, 3), "ecarts max %.1f moy %.1f px" % (abs(r).max(), abs(r).mean()), "%.0f s" % (time.time() - t0), flush=True); sol.append(best.x)
    np.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/barre_cam.npy", np.stack(sol))
