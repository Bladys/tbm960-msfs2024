# -*- coding: utf-8 -*-
"""Ajustement par faisceaux : camera de t980_pilote_z.jpg (porte ouverte vue de l'arriere interieur) dans le repere FERME de la porte + points 3D des details."""
from triang import *
import math
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as RR
# nom : (ho zoom), (dh zoom), (t980 px)
PTS = {
 "vis_haute": ((214.6, 286.2), (244.7, 277.4), (135.5, 98.6)), "fente_TL": ((225.4, 368), (253, 346.5), (139, 171.4)), "fente_TR": ((263, 375.8), (280.9, 351.5), (170, 177.2)), "fente_BR": ((238.8, 452.7), (261.2, 411.8), (155.2, 254.1)), "fente_BL": ((206, 441), (237.6, 405.9), (125.2, 249.7)),
 "vis_mil": ((135, 729.6), (159.7, 633.8), (87.9, 530)), "fer_TL": ((130, 801), (151.7, 691.7), (92.4, 599.3)), "fer_TR": ((170.7, 800), (183, 690), (122.8, 594.5)), "fer_BR": ((176, 845), (183, 730), (135.9, 640)),
 "lim_bord": ((138, 919), (143.3, 786.7), (117.6, 709)), "lim_int": ((262, 911), (250, 781.7), (217.6, 699.3)), "teton": ((167.2, 978), (166.7, 836.7), (149, 764)), "vis_doree": ((193.2, 1143), (170.7, 968), (201, 905.5)),
 "anneau": ((343.2, 1327), (275.7, 1120), (346.2, 1056.2)), "gache_bas": ((304, 1392), (223.3, 1171.7), (352, 1093.4)), "vis_basse": ((355.2, 1440), (243.3, 1211.7), (410.7, 1113.1)), "pointe_av": (None, (398.3, 1251.7), (605.5, 1112)), "bouche": ((536, 890), (346.7, 773.3), (571, 702)),
}
LIP = np.array([(38,251),(36.5,354.8),(39,458),(46,560),(46,175.5),(61.4,127),(92.4,79),(133.8,44.5),(182,26.5),(47,591.7),(60.7,653.8),(84.8,719.3),(112.4,795.2),(143.4,871),(174.5,936.6),(205.5,1002),(233,1060.7),(260.7,1091.7),(281.4,1102.8),(350.3,1122.8),(419.3,1141.7),(471,1152)], float)
NOMS = list(PTS); PL = k.point(C, -.03)
def cam(p, P):
    X = (np.atleast_2d(P) - p[3:6]) @ RR.from_rotvec(p[:3]).as_matrix().T; return np.stack([p[7] + p[6] * X[:, 0] / X[:, 2], p[8] + p[6] * X[:, 1] / X[:, 2]], 1)
def res(v, det=False):
    p = v[:9]; ah, ad = v[9], v[10]; X = v[11:].reshape(-1, 3); r = []
    Qh = projz("ho", F.applique(F.matrice(A, B, ah), X)); Qd = projz("dh", F.applique(F.matrice(A, B, ad), X)); Qt = cam(p, X); R = {}
    for i, n in enumerate(NOMS):
        h, d, t = PTS[n]
        e = []
        if h: e += list((Qh[i] - h) / 37 / .12)
        if d: e += list((Qd[i] - d) / 30 / .12)
        if t: e += list((Qt[i] - t) / 28 / .12)
        R[n] = np.array(e) * .12; r += e
    r += list(dpoly(LIP, cam(p, PL)) / 28 / .15); r += [(ah + 117.25) / .6, (ad + 119.75) / .6, (p[6] - 3500) / 6000, (p[7] - 432) / 1500, (p[8] - 752) / 1500]
    return R if det else np.array(r)
X0 = []
for n in NOMS:
    h, d, t = PTS[n]
    if h: X0.append(croise(*ligne("ho", h, AH if 'AH' in globals() else -117.25), *ligne("dh", d, -119.75))[0])
    else: X0.append((19.6, -9.5, -130))
X0 = np.array(X0)
# camera de depart : regarde la porte fermee depuis l'interieur arriere ; axe optique dirige vers le centre de la porte
def depart(az, el, dist, f):
    c = np.array([24., 8., -131.]); v = np.array([-math.sin(az) * math.cos(el), math.sin(el), -math.cos(az) * math.cos(el)]); pos = c + dist * v; z = -v; up = np.array([0, 1., 0]); x = np.cross(z, up); x /= np.linalg.norm(x); y = np.cross(z, x); R = np.stack([x, y, z]); return np.r_[RR.from_matrix(R).as_rotvec(), pos, f, 330., 600.]
import math
best = None
for az in (.3, .6, .9):
    for dist in (120, 250):
        v0 = np.r_[depart(az, .05, dist, 28 * dist), -117.25, -119.75, X0.ravel()]
        s = least_squares(res, v0, loss="soft_l1", x_scale=np.r_[np.full(3, .01), np.full(3, 2.), 100, 30, 30, .3, .3, np.full(X0.size, .3)], max_nfev=300)
        print(az, dist, "cout", round(s.cost, 2), s.x[:11].round(3))
        if best is None or s.cost < best.cost: best = s
np.save(T0 + "outils/faisceau.npy", best.x); R = res(best.x, True); X = best.x[11:].reshape(-1, 3); D = prof(X)
kk, CC = F.contour("pilote"); q = kk.de_points(X - D[:, None] * S.normale(np.arctan2(X[:, 0], X[:, 1] - S.YC(X[:, 2])), X[:, 2])); ec = T.distance(q, CC)
for i, n in enumerate(NOMS): print("%-10s x %6.2f y %6.2f a %8.2f  prof %5.2f  retrait %.2f  residus(in) %s" % (n, *X[i], D[i], ec[i], R[n].round(2)))
