# -*- coding: utf-8 -*-
"""Barre rangee sur la porte fermee : place libre pour le crochet propose selon l'angle dont on tourne la barre sur elle-meme (0 = angle de la porte ouverte). Comparaison avec le crochet actuel."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
import runpy, io, contextlib
src = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/crochet_course.py", encoding="utf-8").read().split("for t in (3.33")[0]; exec(src)
import pickle
S = capot(0.0); B = tige(S); a, b = A.mean(0), B.mean(0); u, _, w = np.linalg.svd((A - a).T @ (B - b)); d = np.sign(np.linalg.det(w.T @ u.T)); R = w.T @ np.diag([1, 1, d]) @ u.T; T_ = lambda P: (P - a) @ R.T + b
g = pickle.load(open(TR + "sources.pkl", "rb"))["TIGE_G"]; N = {t["no"]: t for t in g["tubes"]}; ACT = N[226]["P"]
q = A - A.mean(0); ax = np.linalg.svd(q, full_matrices=False)[2][0]; ax = ax if ax[1] > 0 else -ax; print("axe de la barre", ax.round(3), "longueur", np.ptp(q @ ax).round(1), "in")
def tourne(P, c, deg): t = np.radians(deg); P = P - c; return c + P * np.cos(t) + np.cross(ax, P) * np.sin(t) + np.outer(P @ ax, ax) * (1 - np.cos(t))
base_ = np.array([20.60, 10.93, -3.85 - 65.11]); V_ = [s for s in S + FIX if s["noeud"] != "TIGE_G_MESH"]; c0 = T_(base_[None])[0]; lo, hi = c0 - 3.5, c0 + 3.5; X, Q = [], []
for s in V_:
    p = s["V"] / IN; m = ((p.max(1) > lo) & (p.min(1) < hi)).all(1)
    if m.any(): x, _ = pts(p[m], .05); X.append(x); Q += [s["noeud"] + "/" + s["mat"][7:]] * len(x)
X = np.concatenate(X); Q = np.array(Q); K = cKDTree(X); print("pieces voisines", sorted(set(Q)))
dehors = T_(base_[None])[0]; print("depart du crochet range (%.2f, %.2f, s %.2f)" % (dehors[0], dehors[1], -3.85 - dehors[2]))
e, i = K.query(T_(ACT)); j = int(np.argmin(e)); print("crochet ACTUEL range : au plus pres %.2f in de %s ; rayon .125" % (e[j], Q[i[j]]))
for ang in range(0, 360, 15):
    P = T_(tourne(Z, base_, ang)); e, i = K.query(P); j = int(np.argmin(e)); E = T_(tourne(G, base_, ang)); e2, i2 = K.query(E); j2 = int(np.argmin(e2)); print("angle %3d : crochet %.2f in de %-28s (pt %2d) ; epingle %.2f in de %-28s ; pointe (%.2f, %.2f, s %.2f)" % (ang, e[j], Q[i[j]], j, e2[j2], Q[i2[j2]], P[-1][0], P[-1][1], -3.85 - P[-1][2]))
