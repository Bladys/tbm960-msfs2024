# axe et angle d'ouverture de la porte ouverte de LVYd, ajustes sur ses deux bords
from camera import *
from scipy.optimize import least_squares
F._PAN["soute"] = (1, 95, [(-75.85, 8.03), (-91.10, 7.70), (-90.65, -14.06), (-75.50, -13.63)], [2.4, 2.2, 2.7, 2.7]); k, C = F.contour("soute"); C = T.serre(C, .3, .3); P = k.point(C); cam = charge("LVYd_j")
av = (P[:, 2] > -78.2) & (P[:, 1] > -10.5) & (P[:, 1] < 5.4); ar = (P[:, 2] < -88) & (P[:, 1] > -10.5) & (P[:, 1] < 5.4)
G_ = np.array([(849, 0), (849, 20), (847.2, 60), (845, 100), (843.3, 130), (842, 160)], float); D_ = np.array([(1051, 0), (1048, 20), (1041, 55), (1034, 100), (1028, 130), (1023, 155)], float)
A0 = np.array([24.656, 8.108, -79.0]); B0 = np.array([25.359, 7.895, -90.6])
def etat(q): A = A0 + [q[2] * .5, q[1] * .5, 0]; B = B0 + [q[2] * .5 + q[0], q[1] * .5 + q[3], 0]; return A, B, q[4]
def res(q):
    A, B, w = etat(q); r = []
    for m, L in ((av, G_), (ar, D_)):
        uv = cam.proj(F.rot(P[m], A, B, w)); uv = uv[np.argsort(uv[:, 1])]; r.append(np.interp(L[:, 1], uv[:, 1], uv[:, 0]) - L[:, 0])
    return np.concatenate(r)
for nom, fixe in (("axe ideal, angle libre", [0, 0, 0, 0]), ("axe commun F.AXES, angle libre", None)):
    if fixe is None: A0 = np.array([24.79, 8.33, -79.0]); B0 = np.array([24.86, 8.12, -90.6])
    s = least_squares(lambda w: res([0, 0, 0, 0, w[0]]), [-112]); print(nom, "angle %.1f" % s.x[0], np.round(res([0, 0, 0, 0, s.x[0]]), 1))
A0 = np.array([24.656, 8.108, -79.0]); B0 = np.array([25.359, 7.895, -90.6])
s = least_squares(lambda q: np.r_[res([q[0], 0, 0, q[1], q[2]]), .3 * q[0], .3 * q[1]], [0, 0, -112]); q = [s.x[0], 0, 0, s.x[1], s.x[2]]; print("axe incline libre : dx", np.round(s.x, 2), np.round(res(q), 1), [np.round(v, 2) for v in etat(q)[:2]])
s = least_squares(lambda q: np.r_[res([q[0], 0, 0, 0, q[1]]), .3 * q[0]], [0, -112]); print("lacet seul : dx", np.round(s.x, 2), np.round(res([s.x[0], 0, 0, 0, s.x[1]]), 1))
