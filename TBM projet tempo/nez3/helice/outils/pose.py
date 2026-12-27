# -*- coding: utf-8 -*-
"""Pose de l'helice (axe, position, rotation, pas) d'apres les bords des pales releves sur une photo calee."""
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/final/src")
import cotes as K
from silh import *
from scipy.optimize import least_squares
RR = np.concatenate([np.arange(8.5, 44.6, .5), np.linspace(44.7, K.R_POINTE, 6)])
def courbes(tord=lambda r: 0 * r, ech_c=lambda r: 1 + 0 * r, dx=lambda r: 0 * r):
    LE, TE = [], []
    for r in RR:
        ex, inn = K.section(r, 16); a = np.radians(tord(r)); c, s = np.cos(a), np.sin(a)
        for L, p in ((LE, ex[0]), (TE, (ex[-1] + inn[-1]) / 2)):
            q = p * ech_c(r) + [dx(r), 0]; L.append((q[0] * c - q[1] * s, q[0] * s + q[1] * c, r))
    return np.array(LE), np.array(TE)
LE0, TE0 = courbes()
def rotv(rx, ry):
    """axe de l'helice bascule : rx = nez vers le haut (deg), ry = nez vers la gauche de l'avion (deg)"""
    return Rot.from_euler("xy", [-rx, ry], degrees=True).as_matrix()
def pose_pts(X, p):
    """p = theta, b, rx, ry, tx, ty, ta ; X deja dans le repere H (pale calee)"""
    return X @ rotv(p[2], p[3]).T + [p[4], p[5], p[6]]
def dist(P2, Q):
    """distance signee (normale) des points P2 a la ligne brisee Q"""
    a, b = Q[:-1], Q[1:]; d = b - a; L2 = (d ** 2).sum(1); t = np.clip(((P2[:, None] - a) * d).sum(2) / L2, 0, 1); pr = a + t[..., None] * d; v = P2[:, None] - pr; D2 = (v ** 2).sum(2); i = D2.argmin(1); n = np.arange(len(P2)); s = np.sign(d[i, 0] * v[n, i, 1] - d[i, 1] * v[n, i, 0]); return s * np.sqrt(D2[n, i]), i, t[n, i]
def residus(p, V, OBS, LE=LE0, TE=TE0):
    E = []
    for k, c, pts in OBS:
        L = LE if c == "A" else TE if c == "F" else np.vstack([LE[-1:], TE[-1:]]); Q = vproj(V, pose_pts(pale(p[0] + 72 * k, p[1], L), p)); E.append(dist(np.asarray(pts, float), Q)[0])
    return E
def ajuste_pose(V, OBS, p0, libre, sig=None, LE=LE0, TE=TE0, f_scale=3):
    f = np.array(libre, bool); p0 = np.array(p0, float); sig = np.array(sig if sig is not None else [1e3, 1e3, 5, 5, 1.0, 1.0, 1.0], float)
    def fun(v):
        p = p0.copy(); p[f] = v; return np.r_[np.concatenate(residus(p, V, OBS, LE, TE)), ((p - p0) / sig)[f] * 2]
    r = least_squares(fun, p0[f], loss="soft_l1", f_scale=f_scale, x_scale=np.array([1, 2, 1, 1, .3, .3, .3])[f]); p = p0.copy(); p[f] = r.x; J = r.jac; 
    try: cov = np.sqrt(np.diag(np.linalg.inv(J.T @ J)) * max(1, 2 * r.cost / max(1, len(r.fun) - len(r.x))))
    except Exception: cov = None
    return p, cov, residus(p, V, OBS, LE, TE)
