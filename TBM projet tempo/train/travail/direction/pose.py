"""Calage d'une camera (f = 1035 px, centre 475;356) sur des reperes d'une piece, avec inconnues de forme communes a plusieurs photos."""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
F, CX, CY = 1035.0, 475.0, 356.0
def proj(P, q, f=F):
    """P (n,3) -> pixels ; q = (rotvec, t) : point camera = R P + t, z vers l'avant, y vers le bas."""
    C = Ro.from_rotvec(q[:3]).apply(np.atleast_2d(P)) + q[3:6]; return np.stack([CX + f * C[:, 0] / C[:, 2], CY + f * C[:, 1] / C[:, 2]], 1)
def centre(q): return Ro.from_rotvec(q[:3]).inv().apply(-np.asarray(q[3:6]))
def silhouette(c, r, y, q, cote):
    """Point de contour apparent d'un cylindre d'axe Y (centre c = (x, z)), au niveau y ; cote = +1 / -1 a droite / a gauche de l'image."""
    C = centre(q); d = np.array([c[0] - C[0], c[1] - C[2]]); L = np.hypot(*d); a = np.arccos(np.clip(r / L, -1, 1)); b = np.arctan2(-d[1], -d[0]); P = [np.array([c[0] + r * np.cos(b + s * a), y, c[1] + r * np.sin(b + s * a)]) for s in (1, -1)]
    u = [proj(p, q)[0] for p in P]; k = int(np.argmax([cote * v[0] for v in u])); return P[k], u[k]
def depart(vue, dist=8.0, roulis=0.0):
    """Pose de depart : camera placee du cote `vue` (vecteur), haut de l'image = +Y, puis roulis en degres."""
    d = -np.asarray(vue, float); d /= np.linalg.norm(d); h = np.array([0, 1.0, 0]) if abs(d[1]) < .9 else np.array([0, 0, 1.0]); x = np.cross(d, h); x /= np.linalg.norm(x); y = np.cross(d, x); R = Ro.from_euler("z", roulis, degrees=True).as_matrix() @ np.stack([x, y, d]); return np.r_[Ro.from_matrix(R).as_rotvec(), 0, 0, dist]
