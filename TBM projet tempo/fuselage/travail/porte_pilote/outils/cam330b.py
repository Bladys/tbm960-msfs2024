"""recalage de n330 sur le joint tubulaire (axe) et sur le bord de tole, avec distorsion radiale"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as RR
import cam330 as C3
def P_(s, e, d): q, w, _ = Q.au(np.atleast_1d(s), e); return K.point(q, np.atleast_1d(d))
S = np.r_[np.arange(74, 120.2, .4), np.arange(120.4, 120.2 + 16, .4)]; TU = np.concatenate([P_(s % Q.TOUR, -.36, float(Q.d_tube(s % Q.TOUR))) for s in S]); TO = np.concatenate([P_(s % Q.TOUR, -.07, -.02) for s in S])
# photo : axe du joint = milieu des deux bords
G = [(565, 601.5, 357.7), (584, 616, 400), (593, 626.5, 453.8), (597.7, 628.5, 500), (595.8, 628.5, 550), (592, 625.8, 600), (595.8, 627, 646), (600.8, 632, 684.6), (606, 638, 723), (611, 643.8, 761.5), (615.8, 650.8, 800), (620, 655, 838.5), (623.5, 659, 877), (626.5, 662, 915), (628.5, 664, 954),
     (628, 667.5, 1055), (633, 670, 1138), (640, 678, 1201), (653, 690, 1255), (661, 693, 1282), (662, 694.6, 1303), (655, 692.5, 1345), (630, 674, 1387), (611, 657, 1407), (576, 626, 1437)]
AX = np.array([((a + b) / 2, y) for a, b, y in G] + [(526, 1467.5), (463, 1480), (422, 1487), (380, 1496), (350, 1504), (287, 1511)], float)
BT_ = np.array([(634, 500), (642, 550), (649.6, 600), (656, 646), (660, 684.6), (669, 761.5), (676.5, 838.5), (682, 915), (686, 954)], float)
IN_ = np.array([(0, 47), (50, 70), (100, 90), (150, 113), (200, 136), (250, 160), (300, 183), (350, 205)], float)          # bord interieur du joint sur le pan oblique
TI = np.concatenate([P_(s % Q.TOUR, -.62, float(Q.d_tube(s % Q.TOUR)) - .10) for s in S])
BO = [((23.58, 6.05, -124.45), (177, 772), 1.), ((21.95, 5.6, -119.3), (405, 748), 2.0), ((20.24, -10.27, -125.74), (180, 1512), 1.5)]
def pj(p, P):
    X = (np.atleast_2d(P) - p[3:6]) @ RR.from_rotvec(p[:3]).as_matrix().T; u, v = X[:, 0] / X[:, 2], X[:, 1] / X[:, 2]; r2 = u * u + v * v; k = 1 + p[9] * r2; return np.stack([p[7] + p[6] * u * k, p[8] + p[6] * v * k], 1)
def dl(L, q):
    a, b = L[:-1], L[1:]; D = b - a; t = np.clip(((q[:, None] - a) * D).sum(2) / ((D ** 2).sum(1) + 1e-9), 0, 1); return np.linalg.norm(q[:, None] - (a + t[..., None] * D), axis=2).min(1)
def res(p, det=False):
    r = [dl(pj(p, TU), AX), dl(pj(p, TO), BT_), dl(pj(p, TI), IN_)]
    if det: return r + [np.round(pj(p, np.array(P))[0] - q, 1) for P, q, _ in BO]
    return np.r_[r[0] / 3, r[1] / 3, r[2] / 5, np.concatenate([(pj(p, np.array(P))[0] - q) / (5 * s) for P, q, s in BO]), (p[6] - 2400) / 3000, (p[7] - 480) / 900, (p[8] - 780) / 900, p[9] / .5]
if __name__ == "__main__":
    p0 = np.r_[C3.P3, 0.0]; print("avant :", *[np.round(v, 0).tolist() for v in res(p0, True)])
    best = None
    for f0 in (1.0, .7, 1.5):
        for k in (0, .2, -.2):
            p = p0.copy(); c = TU.mean(0); p[6] *= f0; p[3:6] = c + (p[3:6] - c) * f0; p[9] = k
            s = least_squares(res, p, loss="soft_l1", x_scale=np.r_[.1, .1, .1, 10, 10, 10, 500, 200, 200, .2], max_nfev=600)
            if best is None or s.cost < best.cost: best = s
            print("f0", f0, "k", k, "cout %.2f" % s.cost, s.x.round(2))
    p = best.x; np.save("cam330b.npy", p); print("apres :", *[np.round(v, 1).tolist() for v in res(p, True)], sep="\n   "); print("position", p[3:6].round(2), "avant", C3.P3[3:6].round(2))
