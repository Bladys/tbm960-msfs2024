# -*- coding: utf-8 -*-
"""Outil : cale une camera sur une photo avec des contours de vitres et quelques points, rend la meme vue."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from cote_a_cote_outil import cote
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
from scipy.spatial import ConvexHull
_d = None
def contour(noeud):
    global _d
    if _d is None: _d = {}; [_d.setdefault(n, []).append(X) for n, _, _, X, I in Modele(P + "model/TBM960_FUSELAGE_LOD0.gltf").morceaux() if n.startswith("VITRE")]
    V = np.concatenate(_d[noeud]); h = ConvexHull(V[:, [2, 1]]).vertices; b = V[h]; return np.concatenate([b[i] + (b[(i + 1) % len(b)] - b[i]) * np.linspace(0, 1, 5, endpoint=False)[:, None] for i in range(len(b))])
def proj(p, X, c0): R = Rot.from_rotvec(p[3:6]).as_matrix(); c = (np.atleast_2d(X) - p[:3]) @ R.T; z = np.maximum(c[:, 2], .05); return np.c_[p[6] * c[:, 0] / z + c0[0], p[6] * c[:, 1] / z + c0[1]], c[:, 2]
def cale(taille, contours, points, departs, vise, f0, sp=40, sc=20):
    """contours : {noeud: [(x, y)...]} ; points : [((x, y, z), (u, v))] ; rend (K, p)"""
    c0 = (taille[0] / 2, taille[1] / 2); C = [(contour(n), np.array(q, float)) for n, q in contours.items()]; A3 = np.array([a for a, _ in points]) if points else np.zeros((0, 3)); A2 = np.array([b for _, b in points], float) if points else np.zeros((0, 2))
    def err(p):
        e = [((proj(p, A3, c0)[0] - A2) / sp).ravel()] if len(A3) else []
        for c3, q in C: e.append(np.linalg.norm(q[:, None] - proj(p, c3, c0)[0][None], axis=2).min(1) / sc)
        return np.r_[np.concatenate(e), (p[6] - f0) / (.12 * f0)]
    best = None
    for D in departs:
        a = np.array(vise, float) - D; a /= np.linalg.norm(a); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); o = least_squares(err, np.r_[D, Rot.from_matrix(np.stack([r, np.cross(a, r), a])).as_rotvec(), f0], loss="soft_l1", max_nfev=300)
        if best is None or o.cost < best.cost: best = o
    p = best.x; print("camera", p[:3].round(3), "focale %.0f px, cout %.2f" % (p[6], best.cost)); print("ecarts points", np.linalg.norm(proj(p, A3, c0)[0] - A2, axis=1).round(0) if len(A3) else ""); [print("ecarts contour", n, np.linalg.norm(q[:, None] - proj(p, c3, c0)[0][None], axis=2).min(1).round(0)) for (n, _), (c3, q) in zip(contours.items(), C)]
    R = Rot.from_rotvec(p[3:6]).as_matrix(); return np.r_[p[:3], R[2], R[0], c0[1] / p[6]].astype(np.float32), p
