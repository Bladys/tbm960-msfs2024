# -*- coding: utf-8 -*-
"""camera de t980_pilote_z.jpg (repere FERME de la porte) : projette (P H ferme -> px) et rayon(px)"""
from triang import *
from scipy.spatial.transform import Rotation as RR
_p = np.load(T0 + "outils/faisceau.npy")[:9]; R9 = RR.from_rotvec(_p[:3]).as_matrix()
def p980(P):
    X = (np.atleast_2d(np.asarray(P, float)) - _p[3:6]) @ R9.T; return np.stack([_p[7] + _p[6] * X[:, 0] / X[:, 2], _p[8] + _p[6] * X[:, 1] / X[:, 2]], 1)
def r980(uv):
    uv = np.atleast_2d(np.asarray(uv, float)); d = np.stack([(uv[:, 0] - _p[7]) / _p[6], (uv[:, 1] - _p[8]) / _p[6], np.ones(len(uv))], 1) @ R9; return _p[3:6].copy(), d / np.linalg.norm(d, axis=1, keepdims=True)
K9, C9 = F.contour("pilote"); C9 = T.serre(C9, .3, .3)
def sur_chant(uv, e=-1.35, D=np.arange(-7.5, .3, .1), pj=p980):
    """pixels d'une arete du chant -> (indice contour, d) au retrait e"""
    Q = T.decale(C9, e); G = np.stack([pj(K9.point(Q, d)) for d in D]); out = []
    for q in np.atleast_2d(uv):
        m = np.linalg.norm(G - q, axis=2); i, j = np.unravel_index(m.argmin(), m.shape); P = K9.point(Q[j:j + 1], D[i])[0]; out.append((D[i], *P, m[i, j]))
    return np.array(out)
if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True)
    A9 = [(215, 700), (240, 760), (275, 850), (310, 940), (345, 1000), (390, 1040), (605, 1110)]
    for e in (-1.1, -1.5, -2.0): print("e", e); print(sur_chant(A9, e))
    # direction de la camera dans le repere ferme, au centre de la bouche d'air
    B0 = np.array([22.0, 5.6, -119.3])
    for z in ("ho", "dh"):
        an = aj(z)[1]; M = np.linalg.inv(F.matrice(A, B, an)); ph = ZOOM[z][0]; o = F.applique(M, np.array(PH["cameras"][ph]["pos"], float)[None])[0]; v = o - B0; print(z, "vers camera", v / np.linalg.norm(v))
    v = _p[3:6] - B0; print("t980 vers camera", v / np.linalg.norm(v))
