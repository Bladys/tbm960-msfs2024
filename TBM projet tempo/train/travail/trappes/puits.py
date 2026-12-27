# -*- coding: utf-8 -*-
"""Camera de la video du puits (t = 410,0 s, photo z1ljcq) calee par l'auteur du module soute (lecture seule de cale2.npz) : projection, rayons, mesures sur la porte droite."""
import sys, math, numpy as np
sys.dont_write_bytecode = True
SP = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
sys.path.insert(0, SP + "/train/src"); sys.path.insert(0, SP + "/train/travail/trappes")
import cotes_train as K
from mes import ferme, ouvre
Z = np.load(SP + "/train/travail/soute/outils/cale2.npz", allow_pickle=True)
Bb = np.array([[-1., 0, 0], [0, -1, 0], [0, 0, 1]])


def rots(v):
    v = np.asarray(v, float); th = np.linalg.norm(v) + 1e-15; k = v / th; M = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(th) * M + (1 - math.cos(th)) * M @ M


class Cam:
    """w = (x, y, a, rotvec) ; I = (f, k1, k2) pour une image de 1920 de large ; pixels rendus pour z1ljcq (1280 de large)."""
    def __init__(s, w, I): s.c = np.array(w[:3], float); s.R = rots(w[3:6]) @ Bb; s.I = np.array(I, float)

    def px(s, X):
        P = (np.atleast_2d(np.asarray(X, float)) - s.c) @ s.R.T; z = np.where(P[:, 2] > .05, P[:, 2], np.nan); x = P[:, :2] / z[:, None]; r2 = (x * x).sum(1); return (np.array([960, 540]) + s.I[0] * x * (1 + s.I[1] * r2 + s.I[2] * r2 * r2)[:, None]) / 1.5

    def und(s, u, v):
        d = (np.array([u, v], float) * 1.5 - [960, 540]) / s.I[0]; x = d.copy()
        for _ in range(200): r2 = x @ x; x = d / (1 + s.I[1] * r2 + s.I[2] * r2 * r2)
        return x

    def ray(s, u, v): d = s.R.T @ np.r_[s.und(u, v), 1]; return s.c, d / np.linalg.norm(d)

    def sur_porte(s, p, c=-1, v=0.0, deg=None):
        """(u, a) du point de la nappe v de la porte ouverte vu au pixel p."""
        O, D = s.ray(*p); M = np.linalg.inv(K.m_porte(c, K.ouverture(c) if deg is None else deg)); o, d = K._pt(M, O), M[:3, :3] @ D
        f = lambda t: (o + t * d)[1] - K.y_ventre(float(np.clip((o + t * d)[2], -98, -28))) - v
        T = np.linspace(.5, 200, 4000); F = np.array([f(t) for t in T]); k = np.where(np.sign(F[:-1]) * np.sign(F[1:]) < 0)[0]
        if not len(k): return None
        a, b = T[k[0]], T[k[0] + 1]
        for _ in range(40):
            m = (a + b) / 2; a, b = (m, b) if (f(m) > 0) == (f(a) > 0) else (a, m)
        P = o + a * d; return np.array([K.x_charniere(P[2]) - c * P[0], P[2]])

    def plan(s, p, n, q):
        """Intersection du rayon du pixel p avec le plan (point q, normale n)."""
        O, D = s.ray(*p); n = np.asarray(n, float); return O + D * ((np.asarray(q, float) - O) @ n / (D @ n))


if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True)
    print(Z.files); [print(k, Z[k].shape) for k in Z.files]
