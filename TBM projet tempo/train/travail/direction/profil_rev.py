"""Profil d'une piece de revolution d'apres son contour apparent : enveloppe des rayons tangents (pose deja calee)."""
from trace import *
def rayons(q, P, f=F):
    q = np.asarray(q, float); R = Ro.from_rotvec(q[:3]).as_matrix(); C = -R.T @ q[3:6]; P = np.atleast_2d(np.asarray(P, float))
    d = np.c_[(P[:, 0] - CX) / f, (P[:, 1] - CY) / f, np.ones(len(P))] @ R; return C, d / np.linalg.norm(d, axis=1)[:, None]
def profil(q, P, O, u, z, f=F):
    """Distance a l'axe (O, u) de chaque rayon au niveau z ; l'enveloppe inferieure donne le rayon."""
    C, d = rayons(q, P, f); O, u = np.asarray(O, float), np.asarray(u, float) / np.linalg.norm(u); T = []
    for v in d:
        s = v @ u; t = (np.asarray(z) - (C - O) @ u) / s; X = C + np.outer(t, v) - O; T.append(np.linalg.norm(X - np.outer(X @ u, u), axis=1))
    return np.array(T)
