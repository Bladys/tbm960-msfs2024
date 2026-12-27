# -*- coding: utf-8 -*-
"""cale une camera sur la photo du constructeur (photo_gb23.png) a partir des sommets connus, puis relit d'autres points"""
import sys, json, itertools
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
P = {  # (x, h, a) en mm : pixel
 "A_d": ((-128,597,96),(915,431)), "B_d": ((-128,597,386),(1264,461)), "B_g": ((128,597,386),(1337,363)), "C_d": ((-218,508,96),(881,575)), "D_d": ((-218,508,343),(1181,608)),
 "E_d": ((-218,171,96),(897,942)), "F_d": ((-218,171,385),(1224,989)), "H_d": ((-218,275,410),(1266,893)), "I_d": ((-60,275,538),(1456,850)),
 "bac1": ((-296,768,-631),(26,213)), "bac2": ((-296,822,-453),(178,163)), "bac3": ((-296,822,-284),(367,175)), "bac4": ((296,822,-284),(686,32)), "bac5": ((296,822,-453),(500,27)),
 "bac6": ((-296,554,-631),(54,456)), "bac7": ((-296,554,-284),(397,497)), "bac8": ((-213,475,-631),(123,522))}
N = list(P); X = np.array([P[n][0] for n in N], float); U = np.array([P[n][1] for n in N], float); W = np.ones(len(N))
def proj(q, X):
    R = Rot.from_rotvec(q[:3]).as_matrix(); C = (np.asarray(X, float)[..., None, :] * 1.0).reshape(-1, 3) @ R.T + q[3:6]; f, cx, cy = q[6:9]
    return np.stack([cx + f * C[:, 0] / C[:, 2], cy + f * C[:, 1] / C[:, 2]], 1)
def depart(az, el, d, f):
    v = np.array([np.cos(el) * np.sin(az), np.sin(el), np.cos(el) * np.cos(az)]); c = v * d + np.array([0, 400, 0]); z = -v; x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(z, x)
    R = np.stack([x, y, z]); return np.r_[Rot.from_matrix(R).as_rotvec(), -R @ c, f, 824, 572]
best = None
for az, el, d in itertools.product(np.radians([-40, -55, -70]), np.radians([15, 25, 35]), (2500, 4500)):
    q0 = depart(az, el, d, d * 1.15); r = least_squares(lambda q: ((proj(q, X) - U) * W[:, None]).ravel(), q0, x_scale=np.r_[np.full(3, .1), np.full(3, 100), 300, 100, 100], loss="soft_l1", f_scale=4, max_nfev=400)
    if best is None or r.cost < best.cost: best = r
q = best.x; e = proj(q, X) - U; R = Rot.from_rotvec(q[:3]).as_matrix(); c = -R.T @ q[3:6]
print("focale %.0f px, centre %.0f %.0f, position mm" % tuple(q[6:9]), np.round(c), "erreur moyenne %.1f px" % np.sqrt((e ** 2).sum(1).mean()))
for n, k in zip(N, e): print("%-6s %6.1f %6.1f" % (n, *k))
d = c - np.array([0, 400, 0]); print("azimut %.1f elevation %.1f distance %.0f" % (np.degrees(np.arctan2(d[0], d[2])), np.degrees(np.arcsin(d[1] / np.linalg.norm(d))), np.linalg.norm(d)))
json.dump(dict(R=R.tolist(), t=q[3:6].tolist(), f=q[6], cx=q[7], cy=q[8], w=1649, h=1145, pos=c.tolist()), open(sys.argv[1], "w"))
def rayon(u, v):
    r = R.T @ np.array([(u - q[7]) / q[6], (v - q[8]) / q[6], 1.0]); return c, r / np.linalg.norm(r)
def plan(uv, n, p):
    o, r = rayon(*uv); n = np.asarray(n, float); return o + r * (n @ (np.asarray(p, float) - o)) / (n @ r)
haut = lambda uv: plan(uv, (0, 1, 0), (0, 597, 0)); flanc = lambda uv, x=-218: plan(uv, (1, 0, 0), (x, 0, 0)); B, I = np.array([128, 597, 386.]), np.array([60, 275, 538.]); nn = np.cross([1, 0, 0], I - B); nez = lambda uv: plan(uv, nn, B)
print("decoupe du dessus (x, h, a) :"); [print("  ", n, np.round(haut(p))) for n, p in {"ar droit": (1122, 417), "ar gauche": (1150, 380), "av gauche (arete)": (1322, 388), "av droit (arete)": (1278, 430)}.items()]
print("decoupe sur le nez :"); [print("  ", n, np.round(nez(p))) for n, p in {"bas droit": (1310, 482), "bas gauche": (1337, 448), "arete droite": (1278, 430), "arete gauche": (1322, 388)}.items()]
print("grenouillere, plan x -232 :"); [print("  ", n, np.round(flanc(p, -232))) for n, p in {"poignee g haut": (1092, 914), "poignee d bas": (1140, 932), "corps g": (1106, 940), "corps d": (1135, 945), "pt haut g": (1100, 951), "pt haut d": (1125, 953), "pt bas g": (1101, 982), "pt bas d": (1131, 985), "pied": (1115, 997)}.items()]
print("ligne noire (joint), plan x -218 :"); [print("  ", n, np.round(flanc(p, -218))) for n, p in {"haut ar": (900, 945), "bas ar": (900, 953), "haut milieu": (1070, 967), "bas milieu": (1070, 975), "haut av": (1200, 984), "bas av": (1200, 992)}.items()]
print("tube : contour bas (plan x -213, silhouette) :"); [print("  ", n, np.round(flanc(p, -213))) for n, p in {"haut tube ar": (970, 961), "bas tube ar": (970, 978), "haut tube mil": (1070, 977), "bas tube mil": (1070, 998), "haut tube av": (1200, 995), "bas tube av": (1200, 1022)}.items()]
def montre(n, X): print("  ", n, np.round(proj(q, np.array(X, float)[None])[0], 1))
print("ou tombent les points calcules :")
for n, x in {"dessous longeron G (h112) a 200": (-213, 112, 200), "longeron exterieur (x -227 h126)": (-227, 126, 200), "dessus longeron h140": (-213, 140, 200), "bas capot a 200": (-218, 171, 200), "tube h150 r14 bas": (-213, 136, 200), "tube h150 ext": (-227, 150, 200), "bac g int haut av": (182, 649, 92), "bac g ext haut av": (297, 596, 92), "bac g ext bas av": (297, 278, 92)}.items(): montre(n, x)
