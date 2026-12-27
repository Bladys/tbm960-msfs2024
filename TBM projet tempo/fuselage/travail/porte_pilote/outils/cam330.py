# -*- coding: utf-8 -*-
"""camera de n330kt_ml_pil.jpg dans le repere FERME de la porte (la porte y est ouverte) : calee sur le bord de tole avant et des points connus"""
from triang import *
from scipy.spatial.transform import Rotation as RR
from scipy.optimize import least_squares
KC, CC = F.panneau("pilote"); CC = T.serre(CC, .5, .5); PC = KC.point(CC, -.05); av = (PC[:, 2] > -118.5) & (PC[:, 1] < 13); PA = PC[av]; PA = PA[np.argsort(-PA[:, 1])]
PT = [((26.0, 7.25, -114.85), (640, 625), 1.), ((25.95, -4.2, -115.85), (692, 1140), 1.), ((22.0, 5.6, -119.3), (405, 748), 2.), ((23.4, 6.2, -124.5), (172, 772), 1.5), ((20.24, -10.27, -125.74), (205, 1505), 2.)]
LB = np.array([(640, 560), (655, 700), (668, 850), (680, 1000), (690, 1140), (697, 1250), (692, 1330)], float)
def pj(p, P):
    X = (np.atleast_2d(P) - p[3:6]) @ RR.from_rotvec(p[:3]).as_matrix().T; return np.stack([p[7] + p[6] * X[:, 0] / X[:, 2], p[8] + p[6] * X[:, 1] / X[:, 2]], 1)
def res(p):
    r = [];
    for P, q, s in PT: r += list((pj(p, np.array(P))[0] - q) / (12 * s))
    L = pj(p, PA); a, b = L[:-1], L[1:]; D = b - a; t = np.clip(((LB[:, None] - a) * D).sum(2) / ((D ** 2).sum(1) + 1e-9), 0, 1); r += list(np.linalg.norm(LB[:, None] - (a + t[..., None] * D), axis=2).min(1) / 10); r += [(p[6] - 2400) / 1500, (p[7] - 480) / 400, (p[8] - 780) / 400]; return np.array(r)
def cale():
    best = None
    # la camera est derriere et du cote interieur (x < 20, a < -125) dans le repere ferme ; image : u vers la droite = vers l'avant (+a)
    for x in (-25, -5, 5):
        for a in (-190, -165, -145):
            for y in (5, 20):
                pos = np.array([x, y, a], float); z = np.array([24, 1, -119.]) - pos; dist = np.linalg.norm(z); z /= dist; dn = np.array([0, -1, 0.]); dn -= (dn @ z) * z; dn /= np.linalg.norm(dn); xx = np.cross(dn, z); R = np.array([xx, dn, z]); f = 42.0 * dist
                p0 = np.r_[RR.from_matrix(R).as_rotvec(), pos, f, 480, 780]
                try: s = least_squares(res, p0, loss="soft_l1", x_scale=np.r_[.1, .1, .1, 10, 10, 10, 500, 200, 200], max_nfev=400)
                except Exception as e: continue
                if best is None or s.cost < best.cost: best = s
    return best.x, best.cost
f_ = T0 + "outils/cam330.npy"
if __name__ == "__main__" or not os.path.exists(f_):
    p, c = cale(); np.save(f_, p)
P3 = np.load(f_); R3 = RR.from_rotvec(P3[:3]).as_matrix()
def p330(P): return pj(P3, P)
def r330(uv):
    uv = np.atleast_2d(np.asarray(uv, float)); d = np.stack([(uv[:, 0] - P3[7]) / P3[6], (uv[:, 1] - P3[8]) / P3[6], np.ones(len(uv))], 1) @ R3; return P3[3:6].copy(), d / np.linalg.norm(d, axis=1, keepdims=True)
if __name__ == "__main__":
    np.set_printoptions(precision=2, suppress=True); print("cout", c, "pos", P3[3:6], "f", P3[6:])
    for P, q, s in PT: print(P, q, p330(np.array(P))[0].round(0))
    print("lisiere", p330(PA)[::4].round(0).tolist())
