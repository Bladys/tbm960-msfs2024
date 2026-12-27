# -*- coding: utf-8 -*-
"""Pale 86DB01B, pied metallique, contrepoids, equerre de tourillon, roulement.
Tout est construit dans le repere pale (x bord d'attaque, y extrados, z envergure)."""
import math
import numpy as np
import cotes as C
from geo import *

STATIONS = [
    [7.42, 7.9, 8.4, 8.9, 9.4, 10.0, 10.6, 11.3, 12.0, 12.8, 13.7, 14.8, 16.0, 17.5, 19.0, 20.5, 22.0, 23.5, 25.0, 26.5,
     28.0, 29.5, 31.0, 32.5, 34.0, 35.5, 37.0, 38.3, 39.5, 40.6, 41.6, 42.5, 43.2, 43.7, 44.1, 44.45, 44.75, 45.0, 45.2,
     45.35, 45.45, 45.5],
    [7.42, 8.4, 9.4, 10.6, 12.0, 13.7, 16.0, 19.0, 22.0, 25.0, 28.0, 31.0, 34.0, 37.0, 39.5, 41.6, 43.2, 44.1, 44.75, 45.2, 45.5],
    [7.42, 9.4, 12.0, 16.0, 22.0, 28.0, 34.0, 39.5, 43.2, 44.75, 45.5],
    [7.42, 12.0, 22.0, 34.0, 43.2, 45.5],
    [7.42, 21.7, 37.9, 45.5]]                         # tout dernier niveau : deux faces, sans tranche ni bouts
_e = (C.R_POINTE - C.R_DEBUT_COMPOSITE) / (45.5 - C.R_DEBUT_COMPOSITE)          # stations ecrites pour une pointe a 45,5
STATIONS = [[C.R_DEBUT_COMPOSITE + (r - C.R_DEBUT_COMPOSITE) * _e for r in L] for L in STATIONS]
CORDE = (16, 10, 6, 3, 1)
PX, U0, V0, TAILLE = C.PX_PALE, C.U0_PALE, C.V0_PALE, float(C.TAILLE_ATLAS)
developpe = C.developpe


def uv_pale(s, r):
    return (U0 + s * PX) / TAILLE, (V0 + (r - C.R_DEBUT_COMPOSITE) * PX) / TAILLE


def coupe(r, n):
    ex, inn = C.section(r, n)
    if r > C.R_POINTE - .35:                        # tranche du saumon arrondie
        k = math.sqrt(max(0.0, 1 - ((r - C.R_POINTE + .35) / 0.35) ** 2 * 0.9)); m = (ex + inn) / 2
        ex, inn = m + (ex - m) * k, m + (inn - m) * k
    return ex, inn


def pale(q=0):
    n = CORDE[q]; R = STATIONS[q]; m = 2 * n + 1      # tour : fuite intrados -> attaque -> fuite extrados
    V, F, UV = [], [], []; us = []
    for r in R:
        ex, inn = coupe(r, n); tour = np.vstack([inn[::-1], ex[1:]])
        V += [(x, y, r) for x, y in tour]
        fx, se, si = developpe(r); phi = np.linspace(0, math.pi, n + 1); x = (1 - np.cos(phi)) / 2
        us.append(np.concatenate([-np.interp(x, fx, si)[::-1], np.interp(x, fx, se)[1:]]))
    for i in range(len(R) - 1):
        for j in range(m - 1):
            a, b = i * m + j, i * m + j + 1
            F.append((a, b, b + m, a + m))
            UV.append([uv_pale(us[i][j], R[i]), uv_pale(us[i][j + 1], R[i]), uv_pale(us[i + 1][j + 1], R[i + 1]), uv_pale(us[i + 1][j], R[i + 1])])
        if n == 1:
            continue
        a, b = i * m + m - 1, i * m                  # tranche du bord de fuite
        F.append((a, b, b + m, a + m)); e0, e1 = us[i][-1], us[i + 1][-1]
        UV.append([uv_pale(e0, R[i]), uv_pale(e0 + .02, R[i]), uv_pale(e1 + .02, R[i + 1]), uv_pale(e1, R[i + 1])])
    if n == 1:
        return Piece().ajoute(V, F, UV, "pale")
    o = (len(R) - 1) * m                             # saumon et pied
    for j in range(n):
        a, b, c, d = o + j, o + j + 1, o + m - 2 - j, o + m - 1 - j
        f = (a, b, c, d) if j < n - 1 else (a, b, d)
        F.append(f); UV.append([uv_pale(us[-1][t - o] * .98, R[-1] + .01) for t in f])
    F.append(tuple(reversed(range(m)))); UV.append([uv_pale(us[0][t], R[0]) for t in reversed(range(m))])
    return Piece().ajoute(V, F, UV, "pale")


def boulon_y(x, z, y, plat=0.42, h=0.26):
    """Tete douze pans dont l'axe est +y du repere pale."""
    return douze_pans(plat, h, "cadmium").T(tra(x, y, z) @ rot("X", -90))


def pied(q=0):
    n = (40, 24, 14, 8)[q]
    p = revolution(C.PIED, n, "acier_usine")
    (x0, x1), (z0, z1) = C.BOSSE_X, C.BOSSE_Z
    c = [(x0 + .12, .45), (x1 - .12, .45), (x1, .9), (x1, 1.80), (x1 - .15, C.BOSSE_Y), (x0 + .15, C.BOSSE_Y), (x0, 1.80), (x0, .9)]
    return p + extrusion(c, z0, z1, fin="acier_usine")


def contrepoids(q=0):
    (x0, x1), (y0, y1), (z0, z1) = C.CP_X, C.CP_Y, C.CP_Z
    c = [(y0, z0 + .14), (y0 + .42, z0 + .14), (y0 + .62, z0), (y1 - .22, z0), (y1, z0 + .22), (y1, z1 - .3), (y1 - .3, z1),
         (y0 + .62, z1), (y0 + .42, z1 - .12), (y0, z1 - .12)]
    M = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])       # (y, z, x) -> (x, y, z)
    e = .10
    p = extrusion(c, x0 + e, x1 - e, fin="contrepoids").T(M)
    ci = [((a - (y0 + y1) / 2) * .93 + (y0 + y1) / 2, (b - (z0 + z1) / 2) * .88 + (z0 + z1) / 2) for a, b in c]
    p = p + extrusion(ci, x0, x1, fin="contrepoids").T(M)                        # joues en retrait : aretes adoucies
    for x in C.BOSSE_VIS_X:
        p = p + boulon_y(x, C.BOSSE_VIS_Z, y1 - .02, .44, .28)
    # masselottes d'equilibrage boulonnees sur la joue
    xm = x1
    for z, r in ((7.02, .30), (6.60, .22)):
        p = p + revolution([(0, 0), (0, r), (.14, r), (.17, r - .03), (.17, 0)], 20, "acier").T(tra(xm, 3.15 if r > .25 else 3.85, z) @ rot("Y", 90))
        p = p + six_pans(.28, .12, fin="cadmium", z0=.17).T(tra(xm, 3.15 if r > .25 else 3.85, z) @ rot("Y", 90))
    return p


def equerre(q=0):
    """Equerre 950, dowel 960, vis 920, galet 970, rondelles 980/990, vis 1000."""
    ph = C.PHI_TOURILLON; cx, cy = polaire(C.R_TOURILLON, ph); z = C.Z_TALON
    arc = cercle(0, 0, 1.98, 16, ph - 50, ph + 50) + cercle(*polaire(1.62, ph + 50), .36, 5, ph + 90, ph + 200)[1:-1] + \
        cercle(0, 0, 1.26, 12, ph + 50, ph - 50) + cercle(*polaire(1.62, ph - 50), .36, 5, ph + 160, ph + 270)[1:-1]
    p = extrusion(arc, z - .32, z, fin="acier")
    a, b = C.Z_TOURILLON
    bras = [(b + .02, 0), (b + .02, .44), (b + .10, .46), (b + .14, .40), (z - .55, .52), (z - .40, .62), (z - .30, .72), (z - .30, 0)]
    p = p + revolution(bras, 24, "acier").T(tra(cx, cy))
    p = p + revolution([(a - .10, 0), (a - .10, C.R_AXE_GALET - .03), (a - .07, C.R_AXE_GALET), (b + .03, C.R_AXE_GALET), (b + .03, 0)], 20, "acier").T(tra(cx, cy))
    for s in (-1, 1):
        x, y = polaire(1.62, ph + s * 40)
        p = p + douze_pans(.30, .20, "cadmium").T(tra(x, y, z - .32) @ rot("X", 180))
    return p


def galet(q=0):
    cx, cy = polaire(C.R_TOURILLON, C.PHI_TOURILLON); a, b = C.Z_TOURILLON
    p = tube(a, b, C.R_AXE_GALET + .005, C.R_GALET, 28, "acier_poli", .05)
    p = p + tube(a - .07, a - .01, .16, C.R_GALET - .1, 20, "bronze", .01) + six_pans(.38, .16, fin="cadmium").T(tra(0, 0, a - .07) @ rot("X", 180))
    return p.T(tra(cx, cy))


def roulement(q=0):
    """Chemins 1070 et 1090, billes 1080, joint 1050."""
    R, z = C.R_BILLES, C.Z_BILLES; r = C.D_BILLE / 2 + .008
    g = lambda a0, a1, m=6: [(z + r * math.sin((a0 + (a1 - a0) * i / m) * RAD), R + r * math.cos((a0 + (a1 - a0) * i / m) * RAD)) for i in range(m + 1)]
    ch_pale = [(4.462, 1.99)] + [(4.462, 2.40), (4.56, 2.40), (4.62, 2.30)] + g(-25, -150)[0:] + [(4.60, 1.90), (4.50, 1.93)]
    ch_moyeu = [(4.97, 2.02), (4.97, 2.47), (4.74, 2.49), (4.70, 2.42)] + g(-5, 118) + [(4.93, 1.93)]
    p1 = revolution(ch_pale, 48, "acier_poli", ferme=True); p2 = revolution(ch_moyeu, 48, "acier_poli", ferme=True)
    b = Piece(); s = 1 / math.sqrt(2)
    for k in range(C.N_BILLES):
        x, y = polaire(R, 360 * k / C.N_BILLES)
        prof = [(-D, r_) for D, r_ in ((C.D_BILLE / 2 * math.cos(t * RAD), C.D_BILLE / 2 * math.sin(t * RAD)) for t in (0, 30, 60, 90, 120, 150, 180))]
        prof[0] = (prof[0][0], 0); prof[-1] = (prof[-1][0], 0)
        b = b + revolution(prof, 10, "acier_poli", seuil=60).T(tra(x, y, z))
    joint = tore(5.46, 1.795, .085, 48, 8)
    return p1, p2, b, joint


def mat_pale(k, beta):
    """Repere pale -> repere helice (x droite vu de face, y haut, z nez)."""
    t = C.THETA_PALES[k] * RAD; b = beta * RAD
    er = np.array([math.cos(t), math.sin(t), 0]); et = np.array([-math.sin(t), math.cos(t), 0]); ea = np.array([0, 0, 1.0])
    M = np.eye(4)
    M[:3, 0] = math.cos(b) * et + math.sin(b) * ea
    M[:3, 1] = -math.sin(b) * et + math.cos(b) * ea
    M[:3, 2] = er
    return M
