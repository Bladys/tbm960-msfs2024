# -*- coding: utf-8 -*-
"""Chariot monte, descendu ou penche, fiche branchee : ou va chaque os pour que la fin du cable reste a la prise ? Resout l'equilibre (cable = 1) dans le repere du chariot, ou c'est l'avion qui bouge.
Donne la part de correction de chaque os (0 au trou, 1 a la fiche), l'erreur de cette loi simple, la garde au sol. Range poids_sol dans mouv_gb23_cable.npz avec ecrit=1"""
import sys, os
from etats import *
CENTRE = np.array([0.0, 0.0, (G.ROUE_AR["a"] + G.ROUE_AV["a"]) / 2 / G.IN]); L = float(C.LONGUEUR[-1] - C.GUIDE); P0, T0, P1, T1 = bouts(1.0); X0, h, e = solve(P0, T0, P1, T1, L); print("L souple %.2f in ; ecart %.4f ; point bas %.0f mm" % (L, e, X0[:, 1].min() * 25.4 - 15)); S = np.arange(len(X0)) * h
def inv(H, R, T):
    """mouvement inverse du chariot : hauteur H (in), roulis R (deg, autour de a), tangage T (deg, autour de x, avant vers le haut)"""
    A = G.rot((0, 0, 1.0), R)[:3, :3] @ G.rot((1.0, 0, 0), -T)[:3, :3]; return A.T, A.T @ (-CENTRE - np.array([0, H, 0])) + CENTRE
s = np.asarray(C.S_OS, float); sur = lambda X: np.stack([np.interp(np.minimum(s, L), S, X[:, k]) for k in range(3)], 1); B = sur(X0); CAS = [(2, 0, 0), (-2, 0, 0), (5, 0, 0), (-5, 0, 0), (0, 2, 0), (0, -2, 0), (0, 5.8, 0), (0, -5.8, 0), (0, 0, 2), (0, 0, -2), (0, 0, 4.9), (0, 0, -4.9)]; W_, D_ = [], []
for c in CAS:
    A, t = inv(*c); p, u = A @ P0 + t, A @ T0; X, _, e = solve(p, u, P1, T1, L, X0.copy()); d = p - P0; Q = sur(X); w = ((Q - B) @ d) / (d @ d); W_.append(w); D_.append((X, Q, d, A)); r = rayon(X, h); print("H %+.0f in, roulis %+.1f, tangage %+.1f : la prise bouge de %5.2f in dans le repere du chariot %s ; point bas %.0f mm au-dessus du plan des roues ; rayon min %.0f mm ; ecart %.4f" % (*c, np.linalg.norm(d), np.round(d, 1).tolist(), X[:, 1].min() * 25.4 - 15, r.min() * 25.4, e))
W_ = np.array(W_); w = np.median(W_, 0); w = np.clip(w, 0, 1); w[-1] = 1; w[0] = 0; w = np.maximum.accumulate(w); print("part moyenne par os :", np.round(w, 3).tolist()); print("ecart type entre cas :", np.round(W_.std(0), 3).tolist())
for c, (X, Q, d, A) in zip(CAS, D_):
    N = B + w[:, None] * d; lo, l1 = np.linalg.norm(np.diff(B, axis=0), axis=1), np.linalg.norm(np.diff(N, axis=0), axis=1); print("loi simple, cas %-14s ecart a l'equilibre %.2f in au plus ; longueur entre os %.3f a %.3f ; point bas %.0f mm" % (c, np.linalg.norm(N - Q, axis=1).max(), (l1 / lo).min(), (l1 / lo).max(), N[:, 1].min() * 25.4 - 15))
if "ecrit=1" in sys.argv: f = A_ = os.path.join(os.path.dirname(C.__file__), "mouv_gb23_cable.npz"); Z_ = dict(np.load(f)); Z_["poids_sol"] = w; np.savez_compressed(f, **Z_); print("range poids_sol dans", f)
