# calage d'une camera sur des points et des lignes connus de l'avion (repere H)
import sys, json, os
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import surface_fuselage as S, tolerie as T, cotes_fuselage as F
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/coffre/"
_c = np.load(D + "capot.npz")


def capot(s, y, cote=1):
    """point de la peau du capot a la station s, hauteur y (flanc)."""
    A = _c["s"]; i = int(np.clip(np.searchsorted(A, s) - 1, 0, len(A) - 2)); t = (s - A[i]) / (A[i + 1] - A[i]); d = _c["D"][i] * (1 - t) + _c["D"][i + 1] * t; k = np.maximum.accumulate(-d[:, 1]); return np.array([cote * np.interp(-y, k, d[:, 0]), y, -3.85 - s])


class Cam:
    def __init__(s, p, w, h): s.p = np.asarray(p, float); s.w, s.h = w, h
    @property
    def f(s): return s.p[0]
    @property
    def R(s): return Ro.from_rotvec(s.p[2:5]).as_matrix()          # H -> camera (x droite, y bas, z devant)
    @property
    def pos(s): return s.p[5:8]
    def proj(s, P):
        q = (np.asarray(P, float).reshape(-1, 3) - s.pos) @ s.R.T; x, y = q[:, 0] / q[:, 2], q[:, 1] / q[:, 2]; k = 1 + s.p[1] * (x * x + y * y); return np.stack([s.w / 2 + s.f * k * x, s.h / 2 + s.f * k * y], 1)
    def rayon(s, uv):
        uv = np.asarray(uv, float).reshape(-1, 2); x, y = (uv[:, 0] - s.w / 2) / s.f, (uv[:, 1] - s.h / 2) / s.f; X, Y = x.copy(), y.copy()
        for _ in range(20): k = 1 + s.p[1] * (X * X + Y * Y); X, Y = x / k, y / k
        d = np.stack([X, Y, np.ones(len(X))], 1) @ s.R; return d / np.linalg.norm(d, axis=1, keepdims=True)
    def sur_plan(s, uv, axe, val):
        """intersection avec le plan coordonnee[axe] = val (0 x, 1 y, 2 a)"""
        d = s.rayon(uv); t = (val - s.pos[axe]) / d[:, axe]; return s.pos + t[:, None] * d
    def sur(s, uv, p, n):
        d = s.rayon(uv); n = np.asarray(n, float); t = ((np.asarray(p) - s.pos) @ n) / (d @ n); return s.pos + t[:, None] * d
    def sauve(s, nom): json.dump(dict(p=s.p.tolist(), w=s.w, h=s.h), open(D + "cal/" + nom + ".json", "w"))


def charge(nom): z = json.load(open(D + "cal/" + nom + ".json")); return Cam(z["p"], z["w"], z["h"])


def cale(points, lignes, w, h, p0, k1=False, poids=1.0, fixe_f=None):
    """points : [((u, v), P3)] ; lignes : [((u0, v0), (u1, v1), P3 (n, 3))] : les P3 doivent se projeter sur la droite uv"""
    uv = np.array([q[0] for q in points], float).reshape(-1, 2); X = np.array([q[1] for q in points], float).reshape(-1, 3)

    def res(q):
        p = np.r_[q[0], q[1] if k1 else 0.0, q[2:]]
        if fixe_f: p[0] = fixe_f
        c = Cam(p, w, h); r = []
        if len(uv): r.append((c.proj(X) - uv).ravel())
        for a, b, P in lignes:
            a, b = np.array(a, float), np.array(b, float); n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a); r.append((c.proj(P) - a) @ n * poids)
        r.append([q[1] * (1 if not k1 else .5)]); return np.concatenate(r)
    s = least_squares(res, p0, loss="soft_l1", f_scale=1.5, x_scale=np.r_[1000, .1, .1, .1, .1, 50, 50, 50], max_nfev=4000); p = np.r_[s.x[0], s.x[1] if k1 else 0.0, s.x[2:]]
    if fixe_f: p[0] = fixe_f
    r = res(s.x); return Cam(p, w, h), r


def regard(pos, cible, haut=(0, 1, 0)):
    """vecteur rotation H -> camera pour une camera en pos qui regarde cible"""
    z = np.asarray(cible, float) - pos; z /= np.linalg.norm(z); y = -np.asarray(haut, float); y = y - (y @ z) * z; y /= np.linalg.norm(y); x = np.cross(y, z); return Ro.from_matrix(np.stack([x, y, z])).as_rotvec()
