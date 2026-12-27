# -*- coding: utf-8 -*-
"""Pale 86DB01B, pied metallique, contrepoids, equerre de tourillon, roulement.
Tout est construit dans le repere pale (x bord d'attaque, y extrados, z envergure)."""
import math
import numpy as np
import cotes as C
from geo import *
from formes import adouci, rentre

STATIONS = [
    [7.42, 7.9, 8.4, 8.9, 9.4, 9.85, 10.28, 10.86, 11.39, 11.77, 12.08, 12.31, 12.57, 12.86, 13.16, 13.5, 13.83, 14.18, 14.58, 15.21, 16.36, 17.63, 19.0, 20.5, 22.0, 23.5, 25.0, 26.5,
     28.0, 29.5, 31.0, 32.5, 34.0, 35.5, 37.0, 38.3, 39.5, 40.6, 41.6, 42.5, 43.2, 43.7, 44.1, 44.45, 44.75, 45.0, 45.2,
     45.35, 45.45, 45.5],
    [7.42, 8.4, 9.4, 10.6, 11.7, 12.6, 13.4, 14.2, 15.3, 17.0, 19.0, 22.0, 25.0, 28.0, 31.0, 34.0, 37.0, 39.5, 41.6, 43.2, 44.1, 44.75, 45.2, 45.5],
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


def plaque(boucles, place, fin, dec=0.0):
    """Face plane, contour puis trous en deux dimensions, posee dans l'espace par la fonction place ; UV en pouces."""
    plat = [q for b in boucles for q in b]; tri = tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in boucles])
    return Piece().ajoute([place(*q) for q in plat], tri, [[(plat[i][0] + dec, plat[i][1]) for i in t] for t in tri], fin)


def paroi(A, B, fin, dec=0.0):
    """Paroi entre deux contours fermes de meme nombre de points."""
    n = len(A); s = [0.0]; h = max(math.dist(a, b) for a, b in zip(A, B))
    for i in range(n):
        s.append(s[-1] + math.dist(B[i], B[(i + 1) % n]))
    return Piece().ajoute(list(A) + list(B), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)],
                          [[(dec + s[i], 0), (dec + s[i + 1], 0), (dec + s[i + 1], h), (dec + s[i], h)] for i in range(n)], fin)


def contrepoids(q=0):
    """Bloc d'acier nu incline : deux longs puits, vis douze pans au fond, trou traversant, trous taraudes et goupilles elastiques."""
    fin = "contrepoids"; (x0, x1), c = C.CP_X, .06; P = adouci(C.CP_PROFIL, .07, 45); Q = rentre(P, c); m = len(P); p = Piece()
    L = [math.dist(P[i], P[(i + 1) % m]) for i in range(m)]; long_ = sorted(range(m), key=lambda i: -L[i]); dessus = long_[0]; dessous = next(i for i in long_[1:] if abs(P[(i + 1) % m][0] - P[i][0]) > .5)      # face avant inclinee, face tournee vers l'axe
    y_, s_ = ((lambda i, z, a=a: (lambda t: P[i][0] + t * (P[(i + 1) % m][0] - P[i][0]) if a else t * L[i])((z - P[i][1]) / (P[(i + 1) % m][1] - P[i][1]))) for a in (1, 0))
    rond = lambda x, z, r, n: [(x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    xt, zt, rt = C.CP_TROU; trous = {dessus: [], dessous: []}
    for x, z, r, n, fond in [(x, C.BOSSE_VIS_Z, C.CP_PUITS[0], 28, C.CP_PUITS[1]) for x in C.BOSSE_VIS_X] + [(xt, zt, rt, 14, None)] + [(xt + d, zt, .075, 10, 3.80) for d in (-.60, .60)]:
        o = rond(x, z, r, n); haut = [(a, y_(dessus, b), b) for a, b in o]; trous[dessus].append([(s_(dessus, b), a) for a, b in o])
        if fond is None:                                                                                          # traverse jusqu'a la face tournee vers l'axe
            trous[dessous].append([(s_(dessous, b), a) for a, b in o]); p = p + paroi(haut, [(a, y_(dessous, b), b) for a, b in o], fin, 100)
        else:
            p = p + paroi(haut, [(a, fond, b) for a, b in o], fin, 110 + 10 * n) + plaque([o], lambda a, b, f=fond: (a, f, b), fin, 200 + 10 * n)
    for i in range(m):                                                                                            # flancs du bloc
        a, b = P[i], P[(i + 1) % m]; d = ((b[0] - a[0]) / L[i], (b[1] - a[1]) / L[i])
        p = p + plaque([[(0, x0 + c), (L[i], x0 + c), (L[i], x1 - c), (0, x1 - c)]] + trous.get(i, []), lambda s, x, a=a, d=d: (x, a[0] + s * d[0], a[1] + s * d[1]), fin, 10 + 5 * i)
    d = np.subtract(C.CP_PROFIL[6], C.CP_PROFIL[5]); d = -d / np.linalg.norm(d); n = np.array([d[1], -d[0]]); n = n if n[1] < 0 else -n      # long de la face inclinee, vers l'interieur
    for x, s in ((x0, 1), (x1, -1)):                                                                              # joues, avec trous taraudes et goupilles elastiques
        bords_ = []
        for k, h, prof, g in ((1.13, .76, [(0, .115), (.02, .095), (.10, .095), (.14, 0)], 12), (2.06, .33, [(0, .075), (.02, .075), (.02, .035), (.22, .035), (.22, 0)], 10), (2.18, .64, [(0, .115), (.02, .095), (.28, .095), (.33, 0)], 12)):
            o = np.array(C.CP_PROFIL[6]) + d * k + n * h; bords_.append(cercle(*o, prof[0][1], g))
            p = p + revolution(prof, g, fin).T(np.array([[0, 0, s, x], [1, 0, 0, o[0]], [0, 1, 0, o[1]], [0, 0, 0, 1.0]]))
        p = p + plaque([Q] + bords_, lambda y, z, x=x: (x, y, z), fin, 60 + 5 * s) + paroi([(x, *q_) for q_ in Q], [(x + s * c, *q_) for q_ in P], fin, 80 + 5 * s)
    for x in C.BOSSE_VIS_X:
        p = p + boulon_y(x, C.BOSSE_VIS_Z, C.CP_PUITS[1] - .01, .46, .30)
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
