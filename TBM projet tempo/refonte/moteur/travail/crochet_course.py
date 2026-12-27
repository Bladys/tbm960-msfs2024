# -*- coding: utf-8 -*-
"""Le crochet en Z propose, soude a la barre gauche : passe-t-il partout, de la porte ouverte a la porte fermee ? Distance (pouces) entre son axe et les autres pieces, a plusieurs instants de l'animation."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
from scipy.spatial import cKDTree
def pts(tri, pas):
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]; l = np.sqrt(np.maximum.reduce([((a - b) ** 2).sum(1), ((b - c) ** 2).sum(1), ((c - a) ** 2).sum(1)])); k = np.clip(np.ceil(l / pas).astype(int), 1, 80); X, W = [], []
    for m in np.unique(k):
        u, v = np.meshgrid(np.arange(m + 1), np.arange(m + 1)); q = u + v <= m; u, v = u[q] / m, v[q] / m; s = k == m; X.append((a[s][:, None] * (1 - u - v)[None, :, None] + b[s][:, None] * u[None, :, None] + c[s][:, None] * v[None, :, None]).reshape(-1, 3)); W.append(np.repeat(np.flatnonzero(s), len(u)))
    return np.concatenate(X), np.concatenate(W)
def ligne(P, n=16): P = np.asarray(P, float); return np.concatenate([a + (b - a) * np.linspace(0, 1, n)[:, None] for a, b in zip(P[:-1], P[1:])])
Z = ligne([(20.60, 10.93, -3.85 - 65.11), (20.60, 10.23, -3.85 - 65.09), (20.72, 10.20, -3.85 - 66.33), (20.72, 9.28, -3.85 - 66.30)]); G = ligne([(20.72, 9.38, -3.85 - 65.75), (20.76, 9.40, -3.85 - 67.60)])
def capot(t): return [s for s in charge(["CAPOT"], dict(CAPOT={"CAPOT_PORTE_G": t})) if not s["noeud"].startswith("IMMAT")]
def tige(S): return np.concatenate([s["V"].reshape(-1, 3) for s in S if s["noeud"] == "TIGE_G_MESH"]) / IN
S1 = capot(3.33); A = tige(S1); print({s["noeud"] for s in S1})
FIX = [s for s in charge(["MOTEUR"], {}) if not s["noeud"].startswith("MOTEUR_PUITS")]
for t in (3.33, 3.25, 3.1, 2.9, 2.6, 2.2, 1.7, 1.2, .7, .35, .1, 0.0):
    S = capot(t); B = tige(S); a, b = A.mean(0), B.mean(0); u, _, w = np.linalg.svd((A - a).T @ (B - b)); d = np.sign(np.linalg.det(w.T @ u.T)); R = w.T @ np.diag([1, 1, d]) @ u.T; err = np.abs((A - a) @ R.T + b - B).max(); T_ = lambda P: (P - a) @ R.T + b
    out = []
    for nom, L in (("crochet", T_(Z)), ("epingle", T_(G))):
        lo, hi = L.min(0) - 1.5, L.max(0) + 1.5; r = []
        for s in S + FIX:
            if s["noeud"] in ("TIGE_G_MESH",): continue
            q = s["V"] / IN; m = ((q.max(1) > lo) & (q.min(1) < hi)).all(1)
            if m.any():
                X, w_ = pts(q[m], .06); d_, i_ = cKDTree(X).query(L); j = int(np.argmin(d_))
                if d_[j] < 1.0: r.append((float(d_[j]), s["noeud"] + "/" + s["mat"][7:], j))
        r.sort(); out.append(nom + " : " + " ; ".join("%s %.2f (pt %d)" % (n, e, j) for e, n, j in r[:4]))
    print("t %.2f s, pointe (%.2f, %.2f, s %.2f), ecart de rigidite %.3f | %s" % (t, *T_(Z)[-1][:2], -3.85 - T_(Z)[-1][2], err, " | ".join(out)), flush=True)
