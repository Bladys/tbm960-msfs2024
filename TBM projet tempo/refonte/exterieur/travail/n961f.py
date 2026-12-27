"""n961f.py : meme calage, avec des points de l'aile et presque sans deformation d'objectif ; donne l'ecart de l'aile quand la camera est calee sur le fuselage et la derive seuls"""
import numpy as np, itertools
from scipy.optimize import least_squares
from cam import base
from rendu import *
c = lambda u, v: (2250 + u / .6, 1500 + v / .6); n = lambda u, v: (4500 + u / .923077, 1650 + v / .923077); d = lambda u, v: (1150 + u / 1.5, 980 + v / 1.5); s_ = lambda u, v: (200 + u / .8, 1550 + v / .8)
F = Scene(["FUSELAGE", "AILE_DROITE", "CAPOT"], FERME, q=64, livree=None); no = np.array([p["noeud"] for p in F.pieces])
def pts(k): return F.P[(no == k)[F.M]].reshape(-1, 3)
def centre(k): X = pts(k); return (X.min(0) + X.max(0)) / 2
H = [centre("VITRE_HUBLOT_R%d" % k) for k in (1, 2, 3, 4)]; G = pts("AILES_D_VITRES"); gi, ge = G[np.argmax(G[:, 0])], G[np.argmin(G[:, 0])]; print("verre du bout : interieur", gi.round(3), "exterieur", ge.round(3))
V = pts("VITRE_DROITE"); print("vitre pilote droite", V.min(0).round(3), V.max(0).round(3)); va, vr = V[np.argmax(V[:, 2])], V[np.argmin(V[:, 2])]
N = ["pointe cone", "derive haut AR", "hublot R1", "hublot R2", "hublot R3", "hublot R4", "loquet AV g", "loquet AV d", "winglet haut AR", "winglet haut AV", "verre interieur", "verre exterieur"]
P3 = np.array([(0, .0, .574), (0, 2.6328, -10.1651), *H, (-.533, -.0905, -.956), (-.557, -.095, -1.063), (-6.40, .588, -4.695), (-6.40, .588, -4.455), gi, ge])
P2 = np.array([n(1105, 335), d(64, 125), c(534, 163), c(371, 173), c(217, 182), c(74, 192), n(197, 398), n(136, 398), s_(52, 75), s_(150, 62), s_(978, 455), s_(706, 425)], float)
def proj(q, X):
    a, r, h = base(q); e = X - q[:3]; z = e @ a; u, v = (e @ r) / z, (e @ h) / z; k = 1 + q[7] * (u * u + v * v) + q[8] * (u * u + v * v) ** 2; return np.c_[3000 + q[6] * u * k, 2000 - q[6] * v * k], z
def cale(idx, sk):
    best = None
    for ex in (-8, -11, -14):
        for ez in (0, 3, 7):
            v0 = np.array([0, .4, -5.]) - (ex, .0, ez); q0 = np.r_[ex, .0, ez, np.arctan2(v0[0], v0[2]), 0, 0, 5500, 0, 0]
            r = lambda q: np.r_[(proj(q, P3[idx])[0] - P2[idx]).ravel(), q[7] / sk, q[8] / sk]
            try: s = least_squares(r, q0, x_scale=[1, 1, 1, .1, .1, .05, 2000, .1, .1], loss="soft_l1", f_scale=8, max_nfev=3000)
            except Exception: continue
            if best is None or s.cost < best.cost: best = s
    return best
for nom, idx in (("tout", list(range(12))), ("fuselage et derive seuls", list(range(8)))):
    s = cale(idx, .004); q = s.x; u, z = proj(q, P3); e = u - P2; print("\n%s : cout %.1f oeil %s focale %.0f def %s" % (nom, s.cost, q[:3].round(3), q[6], q[7:].round(4)))
    for a, b, w in zip(N, e, z): print("  %-18s %7.1f %7.1f px = %5.0f %5.0f mm" % (a, b[0], b[1], b[0] * w / q[6] * 1000, b[1] * w / q[6] * 1000))
    np.save("cam_n961_%s.npy" % nom.split()[0], q)
