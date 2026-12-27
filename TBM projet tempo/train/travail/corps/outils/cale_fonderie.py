# -*- coding: utf-8 -*-
"""Cale ensemble les six photos de la fonderie demontee (TBM 700) : une camera par photo, points 3D libres ou tires vers les cotes communes. Repere T (pouces)."""
import sys, json, math
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
W, H = 1280, 960
# directions camera : x image, z camera (vers la piece), distance de depart
INIT = dict(F=((0, -1, 0), (0, 0, -1), 15, (0, 21.5, 1)), R=((0, -1, 0), (0, 0, 1), 15, (0, 21.5, 0)), A=((0, 1, 0), (1, 0, 0), 13, (0, 21.5, 0)), B=((0, -1, 0), (-1, 0, 0), 13, (0, 21.5, 0)), T=((1, 0, 0), (0, -1, 0), 11, (0, 29.15, 0)), D=((-1, 0, 0), (0, 1, 0), 5.5, (0, 14.2, 0)))
# points : prior (x, y, z) et ecart-type du prior par axe (petit = connu, 9 = libre)
P = {
    "LE": ((5.95, 27.30, 1.75), (.40, .10, .10)), "RE": ((-5.95, 27.30, 1.75), (.40, .10, .10)),
    "OD": ((-3.10, 21.95, 2.55), (.10, .10, .10)), "OG": ((1.45, 21.95, 2.55), (.10, .10, .10)),
    "BLF": ((4.1, 27.3, 2.9), (9, 9, .2)), "BLR": ((4.1, 27.3, .4), (9, 9, .3)), "BRF": ((-4.1, 27.3, 2.9), (9, 9, .2)), "BRR": ((-4.1, 27.3, .4), (9, 9, .3)),
    "RHG": ((.21, 18.7, 2.92), (.05, .2, .1)), "RHD": ((-.21, 18.7, 2.92), (.05, .2, .1)), "RBG": ((.21, 16.3, 2.92), (.05, .2, .1)), "RBD": ((-.21, 16.3, 2.92), (.05, .2, .1)),
    "PHG": ((.40, 18.0, -2.9), (.15, 9, .15)), "PHD": ((-.40, 18.0, -2.9), (.15, 9, .15)), "PBG": ((.40, 16.3, -2.9), (.15, 9, .15)), "PBD": ((-.40, 16.3, -2.9), (.15, 9, .15)),

    "N1D": ((-.21, 16.40, 2.60), (.05, .15, .15)), "N2D": ((-.21, 17.92, 2.60), (.05, .15, .15)), "N1G": ((.21, 16.40, 2.60), (.05, .15, .15)), "N2G": ((.21, 17.92, 2.60), (.05, .15, .15)),
    "P1D": ((-.40, 16.45, -2.55), (.15, .15, .15)), "P2D": ((-.40, 17.95, -2.55), (.15, .15, .15)), "P1G": ((.40, 16.45, -2.55), (.15, .15, .15)), "P2G": ((.40, 17.95, -2.55), (.15, .15, .15)),
    "F1": ((2.1, 29.15, 1.4), (9, .03, 9)), "F2": ((.8, 29.15, 2.4), (9, .03, 9)), "F3": ((2.4, 29.15, 3.0), (9, .03, 9)), "F0": ((1.8, 29.15, 2.4), (9, .03, 9)),
    "CLO": ((2.3, 14.2, 2.8), (9, .3, 9)), "CLI": ((1.7, 14.2, 2.8), (9, .3, 9)), "CRO": ((-2.3, 14.2, 2.8), (9, .3, 9)), "CRI": ((-1.7, 14.2, 2.8), (9, .3, 9)), "CLOt": ((2.3, 15.1, 2.8), (9, .3, 9)), "CROt": ((-2.3, 15.1, 2.8), (9, .3, 9)),
}
OBS = [  # photo, point, u, v, ecart-type en pixels
    ("B", "LE", 153.5, 700.5, 1), ("A", "RE", 1147.5, 649.5, 1), ("A", "OD", 609, 610.5, 1), ("B", "OG", 650, 594, 1),
    ("F", "BLF", 388, 177, 1.5), ("F", "BRF", 246, 665, 1.5), ("R", "BLR", 233, 652, 1.5), ("R", "BRR", 378, 190, 1.5), ("B", "BLR", 197, 540, 2.5), ("A", "BRR", 1095, 503, 2.5), ("T", "BLR", 988, 450, 4), ("T", "BRR", 307, 386, 4),
    ("A", "N1D", 268, 589, 1), ("A", "N2D", 374, 587, 1), ("B", "N1G", 972.5, 578, 1), ("B", "N2G", 876, 578, 1),
    ("A", "P1D", 240, 247, 1), ("A", "P2D", 350.5, 246, 1), ("B", "P1G", 1006.5, 261, 1), ("B", "P2G", 901.5, 260, 1),
    ("T", "F1", 843, 499, 1), ("T", "F2", 723.5, 593, 1), ("T", "F3", 866, 643, 1), ("T", "F0", 808.5, 578, 1.5),
    ("F", "RHG", 908, 549, 4), ("F", "RHD", 904, 563, 4), ("F", "RBG", 1079, 591, 4), ("F", "RBD", 1078, 607, 4),
    ("R", "PHD", 942, 533, 3), ("R", "PBD", 1083, 575, 3), ("R", "PBG", 1072, 640, 3), ("R", "PHG", 942, 605, 3),
    ("F", "CLO", 1204, 498, 2), ("D", "CLO", 340, 811, 3), ("B", "CLO", 1150, 606, 2), ("F", "CLI", 1200, 519, 2), ("D", "CLI", 387, 831, 3),
    ("F", "CRO", 1136, 791, 2), ("D", "CRO", 968, 768, 4), ("A", "CRO", 87, 607, 2), ("F", "CRI", 1144, 769, 2), ("D", "CRI", 922, 787, 3),
    ("F", "CLOt", 1155, 485, 3), ("B", "CLOt", 1100, 606, 2), ("F", "CROt", 1090, 778, 3), ("A", "CROt", 143, 609, 2),
]
CERCLES = [("T", 29.15, "Rs", (465.5, 840, 175, 549), 2), ("D", 14.20, "Rj", (284, 971, 141, 798), 4)]                    # photo, hauteur Y, rayon inconnu, u mini, u maxi, v mini, v maxi
RAY = dict(Rs=(1.85, .10), Rj=(2.05, .10), Rb=(1.10, .06))
CERCLES += [("F", 29.15, "Rs", (240, None, None, None), 2), ("R", 29.15, "Rs", (151, None, None, None), 2)]
DISQUES = [("A", -5.95, 1.10, (1037, 1262, 540, 757), 1.5), ("F", -5.95, 1.10, (151, 311, None, 828), 3), ("R", -5.95, 1.10, (353, 488, 58, None), 3), ("T", -5.95, 1.10, (57, None, None, None), 3), ("T", 5.95, 1.10, (None, 1216, None, None), 4)]          # bouts des bras, dans un plan X constant
PH = list(INIT); PN = list(P); CN = [c for c in RAY]


def depart():
    x = [961.0]
    for k in PH:
        a, z, d, c = INIT[k]; a, z = np.array(a, float), np.array(z, float); y = np.cross(z, a); R = np.stack([a, y, z]); C = np.array(c, float) - z * d; x += list(Rot.from_matrix(R).as_rotvec()) + list(C)
    for n in PN: x += list(P[n][0])
    return np.array(x + [RAY[c][0] for c in CN])


def lit(x):
    f = x[0]; cams = {k: (Rot.from_rotvec(x[1 + 6 * i:4 + 6 * i]).as_matrix(), x[4 + 6 * i:7 + 6 * i]) for i, k in enumerate(PH)}; o = 1 + 6 * len(PH)
    return f, cams, {n: x[o + 3 * i:o + 3 * i + 3] for i, n in enumerate(PN)}, dict(zip(CN, x[o + 3 * len(PN):]))


def proj(f, cam, Q):
    R, C = cam; q = (np.atleast_2d(Q) - C) @ R.T; return np.stack([W / 2 + f * q[:, 0] / q[:, 2], H / 2 + f * q[:, 1] / q[:, 2]], 1)


TH = np.linspace(0, 2 * np.pi, 181)


def res(x, detail=False):
    f, cams, pts, ray = lit(x); r = [(f - 961) / 40]; D = []
    for k, n, u, v, s in OBS:
        p = proj(f, cams[k], pts[n])[0]; r += [(p[0] - u) / s, (p[1] - v) / s]; D.append((k, n, p[0] - u, p[1] - v))
    for k, y, rn, (u0, u1, v0, v1), s in CERCLES:
        p = proj(f, cams[k], np.stack([ray[rn] * np.cos(TH), np.full(181, y), ray[rn] * np.sin(TH)], 1)); e = [q - w for q, w in zip((p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()), (u0, u1, v0, v1)) if w is not None]; r += [q / s for q in e]; D.append((k, "cercle " + rn, *[round(float(q), 1) for q in e]))
    for k, X, ra, w4, s in DISQUES:
        q0 = pts["LE" if X > 0 else "RE"]; p = proj(f, cams[k], np.stack([np.full(181, q0[0]), q0[1] + ray["Rb"] * np.cos(TH), q0[2] + ray["Rb"] * np.sin(TH)], 1)); e = [q - w for q, w in zip((p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max()), w4) if w is not None]; r += [q / s for q in e]; D.append((k, "disque %+.0f" % X, *[round(float(q), 1) for q in e]))
    for n in PN:
        r += list((pts[n] - np.array(P[n][0])) / np.array(P[n][1]))
    for c in CN: r.append((ray[c] - RAY[c][0]) / RAY[c][1])
    r.append((pts["LE"][0] + pts["RE"][0]) / .05); r += [(pts["LE"][i] - pts["RE"][i]) / .05 for i in (1, 2)]
    # axes des boulons paralleles a Z ; blocs de butee
    for a, b in (("BLF", "BLR"), ("BRF", "BRR")): r += [(pts[a][0] - pts[b][0]) / .04, (pts[a][1] - pts[b][1]) / .04]
    for a, b in (("N1D", "N1G"), ("N2D", "N2G"), ("P1D", "P1G"), ("P2D", "P2G"), ("OD", "OG")): r += [(pts[a][1] - pts[b][1]) / .03, (pts[a][2] - pts[b][2]) / .03]          # percages transversaux : memes Y et Z des deux cotes
    return D if detail else np.array(r)


if __name__ == "__main__":
    x = depart(); s = least_squares(res, x, loss="soft_l1", x_scale="jac", max_nfev=400); x = s.x; f, cams, pts, ray = lit(x); print("cout", s.cost, "f", round(f, 1), "rayons", {k: round(float(v), 3) for k, v in ray.items()})
    for d in res(x, True): print("  %s %-10s" % d[:2], " ".join("%6.1f" % v for v in d[2:]))
    for n in PN: print("  %-5s" % n, np.round(pts[n], 3), " ecart au point de depart", np.round(pts[n] - np.array(P[n][0]), 3))
    for k in PH: print(k, "C", np.round(cams[k][1], 2), "dir", np.round(cams[k][0][2], 3))
    json.dump(dict(f=f, cams={k: dict(R=cams[k][0].tolist(), C=cams[k][1].tolist()) for k in PH}, pts={n: pts[n].tolist() for n in PN}, ray={k: float(v) for k, v in ray.items()}), open(sys.argv[1], "w"), indent=1)
