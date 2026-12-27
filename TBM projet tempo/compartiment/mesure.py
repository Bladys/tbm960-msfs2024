"""mesures 3D dans le compartiment reel : points et courbes lus sur plusieurs images de la video, cameras de f9.npy."""
import sys, os, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]
import numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as Rot
import video_pts as V
from f9 import pj, IMS, NC
from f4 import ecart
P9 = np.load(os.path.join(D, "f9.npy")); Q = {im: P9[4 + NC * i:4 + NC * (i + 1)] for i, im in enumerate(IMS)}
ZZ = {"874": (310, 330, 2.249), "876": (310, 230, 2.249), "877": (0, 0, 1.645), "873": (0, 380, 1.649), "865g": (0, 250, 1.649), "865d": (V.R5, 250, 1.649), "906": (450, 370, 2.707)}
def ecran(im, P):
    x, y, k = ZZ[im]; P = np.atleast_2d(np.array(P, float)); return np.c_[x + P[:, 0] / k, y + P[:, 1] / k]
nom = lambda im: im[:3]
SM = lambda s: 31.6 + .967 * (s - 31.53)                                                     # station de la video -> station de mon modele
def rayon(im, u):
    q = Q[nom(im)]; k = V.EV[nom(im)] / V.E2; f = np.exp(q[6]) * k; x, y = (u[0] - V.CX[nom(im)] - q[8]) / f, (u[1] - V.CY[nom(im)] - q[9]) / f; r = x * x + y * y; c = 1 - q[7] * r; d = Rot.from_rotvec(q[:3]).as_matrix().T @ np.array([x * c, y * c, 1.0]); return q[3:6], d / np.linalg.norm(d)
def point(L):
    """L : {image: (x, y) en pixels de l'agrandissement} -> point 3D (x, y, s modele), ecarts en pixels d'ecran."""
    A, b = np.zeros((3, 3)), np.zeros(3); U = {im: ecran(im, p)[0] for im, p in L.items()}
    for im, u in U.items():
        o, d = rayon(im, u); M = np.eye(3) - np.outer(d, d); A += M; b += M @ o
    X = np.linalg.solve(A, b); f = lambda X: np.concatenate([(pj(Q[nom(im)], X[None], nom(im))[0] - u) for im, u in U.items()]); s = least_squares(f, X, loss="soft_l1", f_scale=2.5); X = s.x; e = {im: float(np.linalg.norm(pj(Q[nom(im)], X[None], nom(im))[0] - u)) for im, u in U.items()}
    return np.array([X[0], X[1], SM(-3.85 - X[2])]), e
def vraie(P): P = np.atleast_2d(np.array(P, float)); return np.c_[P[:, 0], P[:, 1], -3.85 - ((P[:, 2] - 31.6) / .967 + 31.53)]          # (x, y, s modele) -> repere des cameras
def spline(K, n=80):
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; return CubicSpline(t, K, bc_type="natural")(np.linspace(0, t[-1], n))
def courbe(C, K0, bouts=1.0, lisse=.06, prior=.02, n=80):
    """C : {image: liste de points lus sur l'axe} ; K0 : noeuds de depart (x, y, s modele). Rend les noeuds ajustes et l'ecart moyen par image."""
    U = {im: ecran(im, P) for im, P in C.items()}; K0 = np.array(K0, float)
    def f(p, detail=False):
        K = p.reshape(-1, 3); S = vraie(spline(K, n)); r = []; E = {}
        for im, u in U.items(): e = ecart(u, pj(Q[nom(im)], S, nom(im))); e = np.linalg.norm(e.reshape(-1, 2), axis=1) if np.asarray(e).size == 2 * len(u) else np.asarray(e); E[im] = float(np.sqrt((e ** 2).mean())); r.append(e)
        if detail: return E
        d2 = np.diff(K, 2, axis=0) - np.diff(K0, 2, axis=0); return np.concatenate(r + [(d2 * lisse / .06).ravel(), ((K - K0) * prior / .02 * .15).ravel()])
    s = least_squares(f, K0.ravel(), loss="soft_l1", f_scale=3.0, max_nfev=60); K = s.x.reshape(-1, 3); return K, f(s.x, True)
def diametre(im, a, b, X):
    """diametre d'un tube : a et b bords opposes lus sur l'agrandissement, X point 3D de l'axe (x, y, s modele)."""
    u = ecran(im, [a, b]); q = Q[nom(im)]; Xc = Rot.from_rotvec(q[:3]).as_matrix() @ (vraie(X)[0] - q[3:6]); return float(np.linalg.norm(u[0] - u[1]) * Xc[2] / (np.exp(q[6]) * V.EV[nom(im)] / V.E2))
