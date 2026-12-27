"""Calage d'une photo supplementaire (N90KJ vraie vue de droite, N14NX) sur les ouvertures connues de la peau."""
import sys, json, numpy as np
from mesure import *
import cotes_fuselage as F
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
def cale(pts, w, h, f0, pos0, vise0, disto=True, poids=None, f_fixe=False):
    X = np.array([p[0] for p in pts], float); U = np.array([p[1] for p in pts], float); W = np.ones(len(X)) if poids is None else np.array(poids, float)
    z = np.array(vise0, float) - pos0; z /= np.linalg.norm(z); haut = np.array([0, 1.0, 0]); x = np.cross(z, haut); x /= np.linalg.norm(x); y = np.cross(z, x); R0 = np.stack([x, y, z])      # x a droite, y en bas, z devant (H est direct : x gauche, y haut, a nez)
    if np.linalg.det(R0) < 0: R0[0] *= -1
    q0 = np.concatenate([[np.log(f0 / 1000)], Rot.from_matrix(R0).as_rotvec(), np.array(pos0, float) / 100, [0.0]])
    def pj(q, X):
        R = Rot.from_rotvec(q[1:4]).as_matrix(); Y = (X - q[4:7] * 100) @ R.T; u, v = Y[:, 0] / Y[:, 2], Y[:, 1] / Y[:, 2]; k = 1 + (q[7] if disto else 0) * (u * u + v * v); f = np.exp(q[0]) * 1000; return np.stack([w / 2 + f * u * k, h / 2 + f * v * k], 1)
    def res(q): return ((pj(q, X) - U) * W[:, None]).ravel()
    r = least_squares(lambda q: np.concatenate([res(q), [(q[7]) * 30, ((q[0] - q0[0]) * (1e4 if f_fixe else 3))]]), q0, x_scale=np.array([.05, .02, .02, .02, .3, .3, .3, .05]), loss="soft_l1", f_scale=6, max_nfev=4000); q = r.x; e = pj(q, X) - U
    return dict(f=float(np.exp(q[0]) * 1000), R=Rot.from_rotvec(q[1:4]).as_matrix().tolist(), pos=(q[4:7] * 100).tolist(), k1=float(q[7]) if disto else 0.0, w=w, h=h), e
def flanc(a, y, c=-1): return S.flanc(y, a, c)
if __name__ == "__main__":
    P = []; nom = []
    def p(X, u, n): P.append((np.asarray(X, float).reshape(3), u)); nom.append(n)
    for n, L, r_, H, B in (("R4", 2680, 2846, 2071, 2263), ("R3", 3051, 3217, 2060, 2254), ("R2", 3421, 3590, 2049, 2244)):
        a, y = F._HD[n]; p(flanc(a - 5.35, y), (L, (H + B) / 2), n + " ar"); p(flanc(a + 5.35, y), (r_, (H + B) / 2), n + " av"); p(flanc(a, y + 6.25), ((L + r_) / 2, H), n + " haut"); p(flanc(a, y - 6.35), ((L + r_) / 2, B), n + " bas")
    a, y = F._HD["R1"]; p(flanc(a - 5.35, y), (3788, 2131), "R1 ar"); p(flanc(a + 5.35, y), (3957, 2131), "R1 av"); p(flanc(a, y + 6.25), (3872, 2034), "R1 haut")
    for (a, y), u in zip(F._PAN["issue"][2], ((3652, 1968), (3366, 1975), (3379, 2346), (3665, 2340))): p(flanc(a, y), u, "issue %.0f %.0f" % (a, y))
    for (a, y), u in zip(F._PAN["panneau_droit"][2], ((5158, 2329), (4908, 2333), (4914, 2633), (5165, 2627))): p(flanc(a, y), u, "panneau %.0f %.0f" % (a, y))
    p((-14.81, 7.39, -312.10), (1557, 2358), "statique"); p((-25.61, 3.63, -74.34), (5183, 2379), "jaune av"); p(flanc(-303.1, 18.7), (1689, 2189.4), "tri av"); p(flanc(-305.9, 18.7), (1653.6, 2186.4), "tri ar"); p(flanc(-304.6, 16.8), (1668.6, 2210.6), "tri bas")
    c, e = cale(P, 6800, 4535, 12000, (-900, 10, -170), (-20, 0, -170))
    print("f %.0f pos %s k1 %.4f eqm %.2f px" % (c["f"], np.round(c["pos"], 1), c["k1"], np.sqrt((e ** 2).sum(1).mean())))
    for n, d in zip(nom, e): print("%-14s %6.1f %6.1f" % (n, *d))
    json.dump(c, open("cam_kj.json", "w"))
