# -*- coding: utf-8 -*-
"""Decor en vectoriel : contours (droites et courbes de Bezier) du logo R, du lettrage RAYSTUDIO et de l'immatriculation N530VX.
Un trace = liste de contours ; un contour = liste de points (n, 2) deja lisses. Axe x vers la droite du lecteur, y vers le haut."""
import numpy as np
from PIL import Image, ImageDraw

PAS = 24                                                                                     # points par courbe


def contour(*s):
    """s : suite de points ; un point seul = droite ; ('C', p1, p2, p3) = Bezier cubique depuis le dernier point ; ('Q', p1, p2) = quadratique"""
    P = []
    for e in s:
        if isinstance(e[0], str):
            a = np.asarray(P[-1], float); t = np.linspace(0, 1, PAS + 1)[1:, None]; q = [np.asarray(v, float) for v in e[1:]]
            c = (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * q[0] + 3 * (1 - t) * t ** 2 * q[1] + t ** 3 * q[2] if e[0] == "C" else (1 - t) ** 2 * a + 2 * (1 - t) * t * q[0] + t ** 2 * q[1]
            P += [tuple(v) for v in c]
        else: P.append(tuple(map(float, e)))
    return np.array(P)


def ovale(cx, cy, rx, ry, k=.5523):
    return contour((cx + rx, cy), ("C", (cx + rx, cy + k * ry), (cx + k * rx, cy + ry), (cx, cy + ry)), ("C", (cx - k * rx, cy + ry), (cx - rx, cy + k * ry), (cx - rx, cy)), ("C", (cx - rx, cy - k * ry), (cx - k * rx, cy - ry), (cx, cy - ry)), ("C", (cx + k * rx, cy - ry), (cx + rx, cy - k * ry), (cx + rx, cy)))


# ---------------------------------------------------------------- RAYSTUDIO : capitales etendues grasses, hauteur 100, droites (penchees ensuite)
def lettres():
    V, B = 27.5, 21.5                                                                        # epaisseur des montants et des traverses
    return {
        "R": (113.5, [contour((0, 0), (0, 100), (63, 100), ("C", (93, 100), (110, 87.5), (110, 67)), ("C", (110, 53), (101.5, 43), (86.5, 38.2)), (113.5, 0), (80.5, 0), (57, 34), (V, 34), (V, 0)),
                      contour((V, 100 - B), (61, 100 - B), ("C", (75, 100 - B), (82, 74.3), (82, 67)), ("C", (82, 59.6), (75, 55.3), (61, 55.3)), (V, 55.3))]),
        "A": (134, [contour((0, 0), (50.5, 100), (83.5, 100), (134, 0), (103.5, 0), (93.6, 20.5), (40.4, 20.5), (30.5, 0)), contour((49.8, 40), (84.2, 40), (67, 75.5))]),
        "Y": (124, [contour((0, 100), (32.5, 100), (62.6, 58.5), (92.5, 100), (124, 100), (76.2, 35.5), (76.2, 0), (48.4, 0), (48.4, 36))]),
        "S": (101.5, [contour((96, 100), (43, 100), ("C", (17, 100), (2, 88.5), (2, 70.5)), ("C", (2, 52.5), (15, 42.5), (39, 40.6)), (59, 39), ("C", (69, 38.2), (73.5, 35.6), (73.5, 30.4)), ("C", (73.5, 24.6), (68, B), (57, B)), (10.5, B), (0, 0), (58, 0), ("C", (85.5, 0), (101.5, 11.5), (101.5, 30.5)), ("C", (101.5, 48), (88.5, 57.8), (64, 59.8)), (45, 61.4), ("C", (34.5, 62.3), (30, 65.2), (30, 70.2)), ("C", (30, 75.6), (34.5, 100 - B), (45, 100 - B)), (85.5, 100 - B))]),
        "T": (106, [contour((0, 100), (106, 100), (106, 100 - B), (53 + V / 2, 100 - B), (53 + V / 2, 0), (53 - V / 2, 0), (53 - V / 2, 100 - B), (0, 100 - B))]),
        "U": (109, [contour((0, 100), (V, 100), (V, 45), ("C", (V, 29.5), (37, 21.5), (54.5, 21.5)), ("C", (72, 21.5), (109 - V, 29.5), (109 - V, 45)), (109 - V, 100), (109, 100), (109, 43.5), ("C", (109, 14.5), (88.5, -1.5), (54.5, -1.5)), ("C", (20.5, -1.5), (0, 14.5), (0, 43.5)))]),
        "D": (108, [contour((0, 0), (0, 100), (51, 100), ("C", (86, 100), (108, 81), (108, 50)), ("C", (108, 19), (86, 0), (51, 0))), contour((V, 100 - B), (49.5, 100 - B), ("C", (68.5, 100 - B), (80, 68), (80, 50)), ("C", (80, 32), (68.5, B), (49.5, B)), (V, B))]),
        "I": (V, [contour((0, 0), (0, 100), (V, 100), (V, 0))]),
        "O": (121, [ovale(60.5, 50, 60.5, 51.5, .565), ovale(60.5, 50, 32.8, 29.2, .575)])}


POSE = dict(zip(range(9), (0, 122.9, 239.3, 378.6, 485.7, 597.9, 731.4, 858.6, 906.4)))      # abscisses relevees sur la planche 01_Fuselage_gauche (hauteur 100)
PENTE = .25                                                                                  # italique : 14 degres


def raystudio():
    """rend (blanc : RAY, rouge : STUDIO), hauteur 100, origine en bas a gauche ; largeur utile LARGEUR_RS"""
    D = lettres(); out = ([], [])
    for i, c in enumerate("RAYSTUDIO"):
        for k in D[c][1]: q = k + [POSE[i], 0]; out[0 if i < 3 else 1].append(np.c_[q[:, 0] + PENTE * q[:, 1], q[:, 1]])
    return out


LARGEUR_RS = 906.4 + 121 + 12.5


# ---------------------------------------------------------------- logo R : contours releves sur la planche 05_Derive_gauche (repere de la decoupe : 1500 x 1042, y vers le bas), redresses
def logo():
    """rend (blanc, rouge) en unites de hauteur 100, x de 0 a LARGEUR_R, y vers le haut"""
    R = contour((456, 95), (1170, 95), ("C", (1300, 95), (1385, 205), (1385, 350)), ("C", (1385, 505), (1285, 622), (1128, 634)), (1352, 900), (1118, 900), (928, 662), (768, 682), (612, 900), (372, 900), (592, 698), ("C", (668, 632), (770, 598), (880, 562)), ("C", (985, 528), (1070, 512), (1122, 490)), ("C", (1180, 465), (1218, 412), (1218, 352)), ("C", (1218, 298), (1186, 262), (1138, 262)), (632, 262))
    aile = contour((116, 440), (790, 456), (392, 521), (236, 534))
    rouge = contour((1152, 432), ("C", (1030, 452), (905, 457), (790, 456)), (392, 521), (640, 550), (274, 570), (434, 716), ("C", (600, 640), (720, 575), (850, 534)), ("C", (985, 492), (1090, 472), (1152, 432)))
    f = lambda q: np.c_[(q[:, 0] - 116) / 8.05, (900 - q[:, 1]) / 8.05]
    return [f(R), f(aile)], [f(rouge)]


LARGEUR_R = (1385 - 116) / 8.05


# ---------------------------------------------------------------- N530VX : capitales etroites grasses dessinees d'apres la planche 06_Derive_droite, hauteur 100
def signes():
    return {
        "N": [contour((0, 0), (0, 100), (20.4, 100), (47.8, 38), (47.8, 100), (65.2, 100), (65.2, 0), (44.8, 0), (17.4, 62), (17.4, 0))],
        "5": [contour((6.2, 100), (51.3, 100), (51.3, 83), (21.3, 83), (19.9, 63.4), ("C", (23.6, 66.6), (27.6, 68), (32, 68)), ("C", (45.6, 68), (55.1, 55), (55.1, 34.5)), ("C", (55.1, 12.5), (44.5, -1.4), (27.5, -1.4)), ("C", (12, -1.4), (1.5, 8), (0, 23.6)), (17, 25.6), ("C", (18, 18), (21.6, 14.2), (27.3, 14.2)), ("C", (34, 14.2), (37.7, 21), (37.7, 33)), ("C", (37.7, 45), (34, 51.2), (27.5, 51.2)), ("C", (22.8, 51.2), (19.5, 49), (17, 44.6)), (2.3, 46.4))],
        "3": [contour((0, 25), (17.2, 27.4), ("C", (18.2, 19), (22, 14.2), (28, 14.2)), ("C", (34.7, 14.2), (38.6, 19.5), (38.6, 28.5)), ("C", (38.6, 38), (34.5, 43.3), (26.5, 43.3)), (21, 43.3), (21, 59.4), (26, 59.4), ("C", (33, 59.4), (36.6, 64), (36.6, 71.3)), ("C", (36.6, 79.7), (33.2, 84.8), (27.8, 84.8)), ("C", (22.5, 84.8), (19.3, 80.5), (18.4, 73)), (1.6, 75.6), ("C", (3.3, 91.5), (13, 101.4), (28, 101.4)), ("C", (44, 101.4), (53.8, 90), (53.8, 73.5)), ("C", (53.8, 62.8), (49, 55.8), (40.8, 52.4)), ("C", (50.6, 49), (56.4, 40.5), (56.4, 28.5)), ("C", (56.4, 10.5), (45, -1.4), (28, -1.4)), ("C", (12, -1.4), (1.5, 8.5), (0, 25)))],
        "0": [ovale(28.8, 50, 28.8, 51.4, .60), ovale(28.8, 50, 11.6, 35.4, .62)],
        "V": [contour((0, 100), (18, 100), (35.6, 33), (51.9, 100), (69.7, 100), (45.2, 0), (25.6, 0))],
        "X": [contour((2, 100), (21.8, 100), (34.4, 69.5), (47, 100), (66.4, 100), (44.4, 51), (68.2, 0), (48.5, 0), (34, 33.2), (19.5, 0), (0, 0), (24, 51))]}


POSE_IM = (0, 78.8, 141.8, 206.1, 269.1, 342.4); LARGEUR_IM = 410.6                           # abscisses relevees sur la planche


def immat():
    S = signes(); return [k + [x, 0] for c, x in zip("N530VX", POSE_IM) for k in S[c]], LARGEUR_IM


# ---------------------------------------------------------------- remplissage
def aire(k): return .5 * np.sum(k[:, 0] * np.roll(k[:, 1], -1) - np.roll(k[:, 0], -1) * k[:, 1])


def masque(traces, W, H, f, sur=4):
    """traces : contours ; f : (n, 2) -> pixels ; regle pair-impair ; lissage par suréchantillonnage sur x sur"""
    im = np.zeros((H * sur, W * sur), bool)
    for k in traces:
        p = f(k) * sur; i = Image.new("1", (W * sur, H * sur)); ImageDraw.Draw(i).polygon([tuple(v) for v in p], fill=1); im ^= np.asarray(i)
    return im.reshape(H, sur, W, sur).mean((1, 3)).astype(np.float32)
