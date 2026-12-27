# bord du panneau de plafond : recoupe des photos 01 et 02 (F-HAHF), 04 et 05 (N960MR)
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from superpose import *
from scipy.optimize import least_squares
def rayon(c, uv):
    c = np.asarray(c, float); R = Rot.from_rotvec(c[3:6]).as_matrix() @ S0; X = (np.atleast_2d(uv) - c[7:9]) / c[6]; Y = X.copy()
    for _ in range(40): r2 = (Y * Y).sum(1); Y = X / (1 + c[9] * r2 + c[10] * r2 * r2)[:, None]
    return c[:3], np.concatenate([Y, np.ones((len(Y), 1))], 1) @ R
ech = lambda ph: PHO[ph][2] / Image.open(P0 + "images/" + PHO[ph][0]).width
L = {("01", 1): [(66, 208), (132, 279), (198, 350), (264, 419), (330, 488), (396, 558), (462, 629), (528, 698), (575, 752)],
     ("01", -1): [(1600, 37.5), (1583, 62.5), (1518, 146), (1452, 228), (1386, 310), (1320, 396), (1254, 481), (1188, 571), (1122, 656), (1058, 740)],
     ("02", 1): [(355, 300), (370, 286.7), (400, 272.5), (440, 253.3), (480, 236.7), (520, 221.7), (560, 204.2), (580, 195.8), (620, 178), (660.2, 161.3), (700.4, 142.8), (740.7, 124.8), (780.2, 107.8), (820, 91.7), (860, 75.9), (900, 59.6), (939.6, 42.2)],
     ("02", -1): [(724, 450), (905.5, 410.7), (1050, 378), (1198, 348.5), (1402, 305.5), (1598, 268.5), (1798, 227.8), (1983, 190.7)],
     ("05", 1): [(680.5, 129), (650, 144), (625, 158), (600, 172), (575, 186), (550, 200)], ("05", -1): [(308, 128), (350, 150), (375, 163), (400, 175.5), (425, 188), (450, 201)]}
def trace(ph, s, A):
    """points (x, y) de la ligne vue, dans le plan a = A"""
    o, D = rayon(PHO[ph][1], np.array(L[ph, s]) * ech(ph)); t = (A - o[2]) / D[:, 2]; P = o + t[:, None] * D; return P[:, :2][(t > 0)]
def coupe(p, q):
    r = []
    for i in range(len(p) - 1):
        for j in range(len(q) - 1):
            a, b, c, d = p[i], p[i + 1], q[j], q[j + 1]; M = np.array([b - a, c - d]).T
            if abs(np.linalg.det(M)) < 1e-9: continue
            u = np.linalg.solve(M, c - a)
            if (-.6 if i == 0 else 0) <= u[0] <= (1.6 if i == len(p) - 2 else 1) and (-.6 if j == 0 else 0) <= u[1] <= (1.6 if j == len(q) - 2 else 1): r.append(a + u[0] * (b - a))
    return r
for s in (1, -1):
    for A in (-171, -176, -184, -192, -200, -208, -217, -224, -231, -238):
        print(s, A, "01x02", [tuple(np.round(p, 2)) for p in coupe(trace("01", s, A), trace("02", s, A))])
# coins avant
for ph, s in L:
    o, D = rayon(PHO[ph][1], np.array(L[ph, s][:1] if ph != "01" else L[ph, s][-1:]) * ech(ph)); t = (-170.9 - o[2]) / D[:, 2]; print("coin", ph, s, np.round((o + t[:, None] * D)[0], 2), "camera", np.round(o, 1))
