# -*- coding: utf-8 -*-
"""Places (arc, s) de tout ce que porte le panneau superieur, relevees sur les images 2376, 2402 et 2643 de la video de reference ; cameras calees sur les filets."""
import sys, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"); ICI = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures/"
import repere as R
from scipy.optimize import least_squares
B = R.PLANS["superieur"]; DEC = json.load(open(ICI + "decoupes.json")); PP = np.array([573.0, 322.0])
def plein(z, p): _, s, x, y = DEC[z]; return np.array([p[0] * s + x, p[1] * s + y])
def rodr(w):
    t = np.linalg.norm(w) + 1e-12; k = w / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def proj(c, P):
    Q = (np.atleast_2d(P) - c[:3]) @ rodr(c[3:6]).T; z = np.where(np.abs(Q[:, 2]) < 1e-3, 1e-3, Q[:, 2]); return np.stack([PP[0] + c[6] * 1000 * Q[:, 0] / z, PP[1] + c[6] * 1000 * Q[:, 1] / z], 1)
def rayon(c, z): d = np.array([(z[0] - PP[0]) / (c[6] * 1000), (z[1] - PP[1]) / (c[6] * 1000), 1.0]); return c[:3], rodr(c[3:6]).T @ d
E, M, T_, Z = "Z_2376_ext.png", "Z_2376_elec.png", "Z_2402_moteur.png", "Z_2402_elt.png"; C = "Z_2643_barre.png"
LIG = {"2376": [(E, 257.1, None, (104, 60)), (E, 257.1, None, (95, 240)), (E, 257.1, None, (82, 400)), (E, None, 59.4, (500, 13)), (E, None, 59.4, (700, 47)), (E, None, 59.4, (900, 86)), (E, 161.5, None, (927, 200)), (E, 161.5, None, (917, 350)), (E, 161.5, None, (909, 470)), (E, None, 0, (150, 460)), (E, None, 0, (300, 475)), (E, None, 0, (700, 512)), (E, None, 0, (860, 524)),
                (M, 80.8, None, (77, 150)), (M, 80.8, None, (62, 330)), (M, 80.8, None, (52, 460)), (M, -53.0, None, (857, 200)), (M, -53.0, None, (850, 330)), (M, -53.0, None, (841, 480)), (M, None, 59.4, (200, 107)), (M, None, 59.4, (500, 129)), (M, None, 59.4, (800, 152)), (M, None, 59.4, (1000, 160)), (M, None, 0, (120, 496)), (M, None, 0, (300, 504)), (M, None, 0, (650, 511)), (M, None, 0, (1000, 511))],
       "2402": [(T_, -53.0, None, (18, 100)), (T_, -53.0, None, (12, 250)), (T_, -53.0, None, (5, 430)), (T_, None, 59.4, (200, 39)), (T_, None, 59.4, (600, 73)), (T_, None, 59.4, (1000, 110)), (T_, None, 0, (100, 533)), (T_, None, 0, (300, 544)), (T_, None, 0, (800, 571)), (T_, None, 0, (1000, 580)), (Z, -187.7, None, (232, 160)), (Z, -187.7, None, (213, 350)), (Z, -187.7, None, (194, 540)), (Z, -224.4, None, (558, 170)), (Z, -224.4, None, (533, 380)), (Z, -224.4, None, (512, 550)), (Z, -271.9, None, (990, 190)), (Z, -271.9, None, (965, 390)), (Z, -271.9, None, (945, 550)), (Z, None, 59.4, (100, 97)), (Z, None, 59.4, (400, 112)), (Z, None, 59.4, (800, 130)), (Z, None, 0, (100, 604)), (Z, None, 0, (580, 624)), (Z, None, 0, (850, 634))],
       "2643": [(C, -53.0, None, (712, 340)), (C, -53.0, None, (683, 450)), (C, -53.0, None, (640, 620)), (C, None, 59.4, (100, 48)), (C, None, 59.4, (300, 111)), (C, None, 59.4, (600, 205)), (C, None, 0, (345, 604)), (C, None, 0, (470, 629)), (C, None, 0, (10, 541))]}
# (agrandissement, nom, pixel, hauteur n)
PT = {"2376": [(E, "SUP_002", (314, 197), 1.0), (E, "SUP_003", (578, 236), 1.5), (E, "SUP_004", (703, 252), 1.5), (E, "SUP_005", (820, 268), 1.5), (E, "SUP_006", (1085, 303), 1.0), (E, "t LDG", (175, 121), 0), (E, "t TAXI", (171, 187), 0), (E, "t OFF1", (166, 254), 0), (E, "t ON1", (471, 161), 0), (E, "t OFF2", (457, 290), 0), (E, "t PULSE", (560, 356), 0), (E, "t NAV", (687, 371), 0), (E, "t STROBE", (804, 386), 0), (E, "t EXT LIGHTS", (520, 497), 0), (E, "t PANEL", (1060, 419), 0), (E, "croissant haut", (1026, 220), 0), (E, "croissant milieu", (970, 300), 0), (E, "croissant bas", (1010, 390), 0),
               (M, "SUP_009", (138, 169), 1.0), (M, "SUP_010", (231, 177), 1.0), (M, "SUP_016", (1053, 312), 1.0), (M, "SUP_012", (431, 341), 2.0), (M, "SUP_013", (630, 349), 2.0), (M, "fente G haut", (318, 217), .8), (M, "fente G bas", (298, 408), .8), (M, "fente D haut", (797, 240), .8), (M, "fente D bas", (786, 420), .8), (M, "t MAIN", (132, 248), 0), (M, "t STBY", (225, 254), 0), (M, "t GENERATOR", (170, 332), 0), (M, "t RESET", (166, 371), 0), (M, "t SOURCE", (424, 439), 0), (M, "t GENERATOR2", (617, 443), 0), (M, "t OFF3", (364, 389), 0), (M, "t OFF4", (558, 393), 0), (M, "t ELECTRIC POWER", (458, 508), 0), (M, "t ENGINE", (936, 427), 0), (M, "t MODE", (934, 462), 0), (M, "t IGNITION", (1044, 427), 0)],
      "2402": [(T_, "SUP_016", (330, 277), 1.0), (T_, "SUP_018", (687, 306), 1.0), (T_, "SUP_019", (815, 313), 1.0), (T_, "SUP_017", (553, 297), 2.0), (T_, "SUP_020", (1020, 325), 2.0), (T_, "SUP_014", (185, 262), 4.0), (T_, "platine bas", (172, 402), 1.0), (T_, "t RUN", (68, 193), 0), (T_, "t OFF5", (62, 327), 0), (T_, "t ENGINE", (153, 419), 0), (T_, "t MODE", (152, 468), 0), (T_, "t AUTO / ON", (335, 202), 0), (T_, "t IGNITION", (320, 430), 0), (T_, "t AUTO", (447, 232), 0), (T_, "t ON", (455, 297), 0), (T_, "t OFF", (445, 359), 0), (T_, "t AUX", (535, 446), 0), (T_, "t BP", (533, 493), 0), (T_, "t AUTO / MAN", (693, 234), 0), (T_, "t FUEL", (674, 455), 0), (T_, "t SEL", (671, 500), 0), (T_, "t SHIFT", (798, 461), 0), (T_, "t ON /", (921, 252), 0), (T_, "t ABORT", (909, 280), 0), (T_, "t OFF s", (918, 328), 0), (T_, "t STARTER", (1002, 470), 0), (T_, "t ENGINE / FUEL", (577, 560), 0),
               (Z, "SUP_020", (98, 325), 2.0), (Z, "SUP_021", (418, 338), 2.0), (Z, "SUP_023", (810, 280), 2.0), (Z, "SUP_022", (806, 390), 5.0), (Z, "vis ELT hg", (668, 187), 2.0), (Z, "vis ELT hd", (905, 197), 2.0), (Z, "vis ELT bg", (618, 577), 2.0), (Z, "vis ELT bd", (848, 586), 2.0), (Z, "t ON e", (313, 279), 0), (Z, "t AP OFF", (286, 345), 0), (Z, "t OFF e", (293, 411), 0), (Z, "t AP / TRIMS", (343, 614), 0), (Z, "t ELT", (715, 632), 0), (Z, "bord haut", (600, 104), 0), (Z, "bord droit", (1134, 260), 0), (Z, "t STARTER", (70, 487), 0)],
      "2643": [(C, "SUP_012", (203, 341), 2.0), (C, "SUP_013", (438, 397), 2.0), (C, "SUP_016", (909, 473), 1.0), (C, "fente G bas", (18, 410), .8), (C, "fente G haut", (62, 178), .8), (C, "fente D bas", (598, 541), .8), (C, "SUP_014", (822, 462), 4.0), (C, "t SOURCE", (160, 482), 0), (C, "t GENERATOR2", (390, 530), 0), (C, "t GPU", (124, 290), 0), (C, "t BATT", (105, 347), 0), (C, "t OFF3", (95, 405), 0), (C, "t ST-BY", (354, 347), 0), (C, "t MAIN g", (345, 403), 0), (C, "t OFF4", (334, 457), 0), (C, "t ELECTRIC POWER", (185, 575), 0), (C, "t ENGINE", (757, 578), 0), (C, "t IGNITION", (872, 600), 0), (C, "t MODE", (747, 617), 0)]}
NA = [257.1, 161.5, 80.8, -53.0, -187.7, -224.4, -271.9]; AR = np.linspace(-285, 285, 77); NOM = list(LIG)
XG, AG = B._X, B._A
def Hv(arc, s, n=0.0): return B.p(-arc, s, n)
HAUT = np.array([Hv(x, 59.4) for x in AR]); BAS = np.array([Hv(x, 0.0) for x in AR])
def dist(L, z): p, q = L; t = (q - p) / (np.linalg.norm(q - p) + 1e-9); w = z - p; return w[0] * t[1] - w[1] * t[0]
def res(v, detail=False):
    out = []; ar = dict(zip(NA, v[21:]))
    K = {a: np.array([Hv(ar[a], 6.0), Hv(ar[a], 54.0)]) for a in NA}
    for i, k in enumerate(NOM):
        c = v[7 * i:7 * i + 7]; h, b = proj(c, HAUT), proj(c, BAS); kk = {a: proj(c, q) for a, q in K.items()}
        for z, a, s, p in LIG[k]:
            q = plein(z, p)
            if a is not None: r = dist(kk[a], q)
            else: L = h if s else b; j = int(np.argmin(((L - q) ** 2).sum(1))); j = min(max(j, 1), len(L) - 2); r = dist((L[j - 1], L[j + 1]), q)
            out.append(r)
        out.append((c[6] - .859) / .02)
    return np.r_[out, (v[21:] - np.array(NA)) / 1.0]
def depart(k, dx, d, dy):
    P0 = Hv(0, 30.0) + B.n * d + np.array([dx, 0, 0]) - B.v * dy; z = Hv(dx * -25.4 * -1, 30.0) - P0; z = z / np.linalg.norm(z); x = np.array([-1.0, 0, 0]); x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); M = np.stack([x, y, z]); th = np.arccos(np.clip((np.trace(M) - 1) / 2, -1, 1)); ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / (2 * np.sin(th) + 1e-12); return np.r_[P0, ax * th, .859]
def tole(c, z, n=0.0): return least_squares(lambda q: proj(c, Hv(q[0], q[1], n))[0] - z, (0, 30)).x
if __name__ == "__main__":
    import time; t0 = time.time(); best = {}
    for i, k in enumerate(NOM):                          # chaque camera seule d'abord
        L1 = {k: LIG[k]}
        def r1(c): 
            h, b = proj(c, HAUT), proj(c, BAS); o = []
            for z, a, s, p in LIG[k]:
                q = plein(z, p)
                if a is not None: o.append(dist(proj(c, KK[a]), q))
                else: L = h if s else b; j = int(np.argmin(((L - q) ** 2).sum(1))); j = min(max(j, 1), len(L) - 2); o.append(dist((L[j - 1], L[j + 1]), q))
            return np.r_[o, (c[6] - .859) / .02]
        KK = {a: np.array([Hv(a, 6.0), Hv(a, 54.0)]) for a in NA}; bs = None
        for dx in (6, 0, -6):
            for d in (9, 14):
                for dy in (-4, 2): s = least_squares(r1, depart(k, dx, d, dy), loss="soft_l1", f_scale=2.0, x_scale=np.r_[1, 1, 1, .1, .1, .1, .05], max_nfev=120); bs = s if bs is None or s.cost < bs.cost else bs
        best[k] = bs.x; print(k, "cout %.1f" % bs.cost, np.round(bs.x, 3), "%.0f s" % (time.time() - t0), flush=True)
    s = least_squares(res, np.r_[np.concatenate([best[k] for k in NOM]), NA], loss="soft_l1", f_scale=1.5, max_nfev=60); v = s.x; r = res(v); print("ensemble cout %.1f" % s.cost, "ecart moyen %.2f px, pire %.1f" % (np.abs(r[:-7]).mean(), np.abs(r[:-7]).max()), "limites", np.round(v[21:], 1), "%.0f s" % (time.time() - t0)); np.save(ICI + "panneau_cam.npy", v); T = {}
    for i, k in enumerate(NOM):
        c = v[7 * i:7 * i + 7]; print(k, "camera", np.round(c, 2), "vue depuis (u, v, n) mm", np.round(B.uv(c[:3])))
        for z, n, p, h in PT[k]: T.setdefault(n, []).append(np.round(tole(c, plein(z, p), h), 1).tolist())
    for n, q in T.items(): print("  %-18s" % n, q)
