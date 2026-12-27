# -*- coding: utf-8 -*-
"""pose_masque.py : pose le masque et ses coupes sur la garniture (surface de `coque` : peau exterieure - 2,30 pouces). Rend des points dans S (mm) pour la paroi GAUCHE ; le miroir donne la paroi droite, celle ou le masque est a l'endroit."""
import os, sys
import numpy as np
from geo import Piece
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"; F = T + "garniture.npz"
Y0, A0, DG = 27.4, -150.9, -2.30                        # centre de la grande coupe : hauteur et abscisse sur la garniture


def table():
    """Echantillonne la garniture une fois : lignes a (pouces), colonnes v (mm d'arc vers le haut depuis Y0)."""
    if not os.path.exists(F):
        sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail"); import noyau as N
        a = np.linspace(-164, -140, 25); s = np.linspace(12, 40, 141); S, A = np.meshgrid(s, a, indexing="ij"); P = N.peau(S.ravel(), A.ravel(), np.full(S.size, DG)).reshape(S.shape + (3,)); n = N.norm_peau(S.ravel(), A.ravel()).reshape(S.shape + (3,)); np.savez(F, a=a, s=s, P=P, n=n); sys.path.pop(0)
        for k in [m for m in sys.modules if getattr(sys.modules[m], "__file__", None) and "zones/coque" in str(sys.modules[m].__file__).replace("\\", "/")]: sys.modules.pop(k)
    return np.load(F)


class Garniture:
    def __init__(s):
        d = table(); s.a, s.s, s.P, s.n = d["a"], d["s"], d["P"], d["n"]; from scipy.interpolate import RectBivariateSpline as B; L = np.zeros(s.P.shape[:2]); L[1:] = np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=2), 0) * 25.4
        for j in range(len(s.a)): L[:, j] -= np.interp(-Y0, -s.P[:, j, 1] if s.P[0, j, 1] > s.P[-1, j, 1] else s.P[:, j, 1] * -1, L[:, j]) if s.P[0, j, 1] < s.P[-1, j, 1] else np.interp(Y0, s.P[::-1, j, 1], L[::-1, j])
        s.sg = 1 if s.P[-1, 0, 1] > s.P[0, 0, 1] else -1; s.fs = B(s.s, s.a, s.sg * L); s.fP = [B(s.s, s.a, s.P[..., k]) for k in range(3)]; s.fn = [B(s.s, s.a, s.n[..., k]) for k in range(3)]

    def __call__(s, u, v, w):
        """u mm vers la queue, v mm vers le haut le long de la garniture, w mm vers la cabine -> H (pouces, paroi gauche)."""
        u, v, w = np.broadcast_arrays(*[np.asarray(x, float) for x in (u, v, w)]); sh = u.shape; u, v, w = u.ravel(), v.ravel(), w.ravel(); a = A0 - u / 25.4; g = np.zeros(len(a)); lo, hi = np.full(len(a), s.s[0]), np.full(len(a), s.s[-1])
        for _ in range(40): g = (lo + hi) / 2; c = (s.fs.ev(g, a) - v) * s.sg > 0; hi = np.where(c, g, hi); lo = np.where(c, lo, g)
        P = np.stack([f.ev(g, a) for f in s.fP], 1); n = np.stack([f.ev(g, a) for f in s.fn], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); return (P - n * (w / 25.4)[:, None]).reshape(sh + (3,)), n.reshape(sh + (3,))


def vers_S(H): return (np.asarray(H, float) - np.array([12.3, 0, -140.0])) * 25.4


G_ = None


def garniture():
    global G_
    if G_ is None: G_ = Garniture()
    return G_


def cadre():
    """Repere rigide (u, v, w) mm -> S au centre de la grande coupe (determinant -1 : paroi gauche)."""
    g = garniture(); o, n = g(0.0, 0.0, 0.0); h, _ = g(0.0, .5, 0.0); b, _ = g(0.0, -.5, 0.0); V = (h - b); V /= np.linalg.norm(V); W = -n; U = np.array([0, 0, -1.0]); V = V - (V @ U) * U; V /= np.linalg.norm(V); W = np.cross(V, U); W *= np.sign(W @ -n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = U, V, W, vers_S(o); return M


def epouse(p):
    """Piece souple : chaque point suit la courbure de la garniture ; les faces changent de sens (paroi gauche en miroir)."""
    H, _ = garniture()(p.v[:, 0], p.v[:, 1], p.v[:, 2]); q = Piece(); q.v = vers_S(H); q.f = [tuple(f[::-1]) for f in p.f]; q.uv = [list(u)[::-1] for u in p.uv]; q.m = list(p.m); return q


if __name__ == "__main__":
    g = garniture(); print("sens", g.sg)
    for u, v in ((0, 0), (0, 70), (0, -70), (92, 0), (-92, 0), (206, 0), (206, 40)): P, n = g(float(u), float(v), 0.0); print(u, v, P.round(2), n.round(3))
    M = cadre(); print(M.round(3), "det", round(float(np.linalg.det(M[:3, :3])), 3))
