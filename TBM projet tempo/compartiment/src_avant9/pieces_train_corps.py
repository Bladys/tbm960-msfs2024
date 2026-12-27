# -*- coding: utf-8 -*-
"""Module corps du train avant : fonderie principale, axe chrome, tourillons, butees, joint de jupe, bras a galet, graisseurs, plaques.
Tout est decrit dans le repere T de la jambe (X gauche de l'avion, Y le long de la jambe vers le haut, Z vers l'avant), en pouces.
Formes relevees sur la fonderie demontee d'un TBM 700 photographiee sous six angles (cameras calees), puis recalees sur les photos du TBM 960."""
import math
import numpy as np
from geo import *
from formes import *
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan, boudin, union, moins, inter, gonfle, place, coule
import cotes_train as K

UX, UY, UZ = (1.0, 0, 0), (0, 1.0, 0), (0, 0, 1.0); O = (0.0, 0, 0)
AXEY = repere(O, UY, UX)                          # revolution autour de la jambe : z local = Y
PYZ = repere(O, UX, UY)                           # contour (Y, Z) extrude suivant X
PXZ = repere(O, UY, UZ)                           # contour (Z, X) extrude suivant Y
Y0, Z0 = K.PIVOT_T[1], K.PIVOT_T[2]               # axe des tourillons
YA, ZA = K.Y_AXE_AVANT, K.Z_AXE_AVANT             # axe chrome


def _aretes(f, V, F, pas, tours=3):
    """Ramene les sommets voisins d'une arete vive sur cette arete : point le plus proche des plans tangents des faces voisines (la grille seule la crenelle)."""
    n = len(V)
    for _ in range(tours):
        C = fd._projette(f, V[F].mean(1), 2, pas); N = fd.gradient(f, C, .003); d = (N * C).sum(1); A = np.zeros((n, 3, 3)); b = np.zeros((n, 3)); k = np.bincount(F.ravel(), minlength=n).astype(float)
        for i in range(3):
            for p in range(3):
                b[:, p] += np.bincount(F[:, i], N[:, p] * d, n)
                for q in range(3): A[:, p, q] += np.bincount(F[:, i], N[:, p] * N[:, q], n)
        l = .02 * np.maximum(k, 1); A[:, [0, 1, 2], [0, 1, 2]] += l[:, None]; W = np.linalg.solve(A, (b + l[:, None] * V)[..., None])[..., 0]; D = W - V; m = np.linalg.norm(D, axis=1, keepdims=True); V = V + D * np.minimum(1, .7 * pas / np.maximum(m, 1e-9))
    return V


def fonderie(f, lo, hi, nom, triangles, fin="train_blanc", pas=.05, zones=(), vif=.035):
    """Comme fonte.coule, avec des aretes usinees nettes."""
    m0 = fd.maille

    def m1(f_, lo_, hi_, pas_=.05):
        V, F = m0(f_, lo_, hi_, pas_); return _aretes(f_, V, F, pas_), F
    fd.maille = m1
    try:
        return coule(f, lo, hi, nom, triangles, fin, K.T2H, pas, zones=zones, vif=vif)
    finally:
        fd.maille = m0


def galbe(z0, r0, z1, r1, n=8):
    """Raccord en S entre deux rayons, pour un profil de revolution."""
    return [(z0 + (z1 - z0) * k / n, r0 + (r1 - r0) * (.5 - .5 * math.cos(math.pi * k / n))) for k in range(n + 1)]


# ================================================================== 1. fonderie
R_OREILLE_D, R_OREILLE_G = 1.25, .95
BANDE = dict(x=1.90, z=(-.24, .40))               # longerons plats le long des deux flancs [C], visibles aussi sur la photo officielle [P]


def _s(t):
    """Transition douce de 0 a 1 et sa derivee."""
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t), 6 * t * (1 - t)


def _fut(P):
    """Fut de revolution : jupe evasee en bas, tete un peu plus large en haut ; profil sans facettes."""
    y = P[:, 1]; u, du = _s((18.15 - y) / 1.40); v, dv = _s((y - 27.0) / 1.15); a, b = K.R_JUPE - K.R_CORPS, .25
    R = K.R_CORPS + a * u + b * v; dR = -a * du / 1.40 + b * dv / 1.15; d = (np.hypot(P[:, 0], P[:, 2]) - R) / np.sqrt(1 + dR * dR)
    return fd._i2(fd._i2(d, K.Y_JUPE - y, .05), y - K.Y_SOMMET, .24)


def _ame(P):
    """Goussets entre les bras et le fut, symetriques : peau avant inclinee, rebord bas en diagonale, rebord haut, poche concave derriere."""
    Q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); x, y, z = Q.T
    haut = y - 28.22; a = math.radians(43.0); bas = math.sin(a) * (x - 1.80) - math.cos(a) * (y - 25.12)
    k = .92; avant = fd._i2((z - .34 - k * (y - 25.0)) / math.hypot(1, k), z - (Z0 + .62), .5)
    m = np.clip(.80 + .30 * (y - 25.0) / 3.2, .78, 1.12); arr = fd._i2((m * (x - 2.2) - .38 - z) / np.hypot(1, m), -1.0 - z, .1)
    n = np.array([.107, .343, -.934]); fond = -((Q - np.array([3.35, 27.85, .58])) @ n)                 # poche creusee contre le fut : fond presque plat, le plus profond pres du fut
    poche = fd._i2(fond, y - 27.90 - .06 * (3.3 - x), .16)
    d = fd._i2(fd._i2(haut, bas, .07), avant, .10); d = fd._i2(d, arr, .10); return fd._i2(d, -poche, .07)


def champ_corps(perce=True):
    """Champ de distance de toute la fonderie ; perce=False : sans les alesages."""
    fut = _fut
    # bras : a droite tube et collet rond, a gauche tube plus petit et bout aplati a deux lobes [C]
    brd = union(capsule((0, Y0, Z0), (-4.9, Y0, Z0), 1.0), tourne([(4.45, 0), (4.45, .98), (4.80, 1.0), (4.96, K.R_TOURILLON), (K.X_TOURILLON - .04, K.R_TOURILLON), (K.X_TOURILLON, K.R_TOURILLON - .04), (K.X_TOURILLON, 0)], repere((0, Y0, Z0), (-1, 0, 0), UY)), r=.05)
    bout = inter(cylindre((5.15, Y0, Z0), (K.X_TOURILLON, Y0, Z0), 1.03, .04), pave(repere((5.4, Y0, Z0), UZ, UX), 3, 3, 1.60, .02), r=.16)
    brg = union(capsule((0, Y0, Z0), (5.0, Y0, Z0), .92, .84), bout, r=.45)
    ame = _ame
    ridge = capsule((0, 25.6, 1.30), (0, 27.1, 2.25), .42)
    f = union(union(brd, brg, r=.10), ame, r=.32); f = union(f, ridge, r=.45); f = union(f, fut, r=.38)
    # longerons des flancs
    for s in (1, -1):
        f = union(f, pave(repere((s * (BANDE["x"] - .30), 19.7, sum(BANDE["z"]) / 2), UZ, UX), .60, 10.6, BANDE["z"][1] - BANDE["z"][0], .05), r=.10)
    # bride triangulaire de l'amortisseur de shimmy
    cb = adouci([(z, x) for x, z in ((1.75, .55), (2.42, .55), (2.74, 1.05), (3.02, 1.27), (3.46, 1.36), (3.38, 1.90), (3.20, 2.22), (3.16, 2.66), (2.86, 2.90), (1.14, 2.50), (.93, 2.06), (1.12, 1.78), (1.6, 1.2))], [.05, .1, .2, .2, .16, .2, .2, .16, .16, .2, .16, .15, .05])
    f = union(f, prisme(cb, PXZ, 28.02, K.Y_SOMMET, .05), r=.22)
    # oreilles de l'axe chrome : grande a droite, petite a gauche
    r = R_OREILLE_D; cd = [(YA + r, ZA), (YA + r, .3), (YA + r + .06, -.02), (YA + r + .55, -.30), (YA + r + .55, -1.2), (18.7, -1.2), (18.9, -.25), (19.45, .30), (20.05, .72), (20.45, 1.25), (YA - r + .02, 1.95), (YA - r, ZA)]
    og = union(prisme(cd, PYZ, -2.90, -1.55, .09), cylindre((-2.90, YA, ZA), (-1.55, YA, ZA), r, .09))
    og = inter(og, plan((-2.90, 0, 1.15), (-1.25, 0, -1.05)), r=.10)
    f = union(f, og, r=.30)
    r = R_OREILLE_G; g0, g1 = K.OREILLE_G; cg = [(YA + r, ZA), (YA + r + .04, 1.6), (YA + r + .22, 1.0), (YA + r + .5, .4), (YA + r + .5, -.5), (YA - r - .7, -.5), (YA - r - .6, .4), (YA - r - .22, 1.0), (YA - r - .04, 1.6), (YA - r, ZA)]
    f = union(f, union(prisme(cg, PYZ, g0, g1, .08), cylindre((g0, YA, ZA), (g1, YA, ZA), r, .08)), r=.42)
    # nervure du phare et second bossage
    N = K.NERVURE_PHARE; f = union(f, pave(repere((0, sum(N["y"]) / 2, (N["z"][0] + N["z"][1]) / 2 - .1), UZ, UX), N["x"][1] - N["x"][0], N["y"][1] - N["y"][0], N["z"][1] - N["z"][0] + .2, .035), r=.09)
    f = union(f, pave(repere((.66, 17.85, 1.98), UZ, UX), .26, 1.42, 1.04, .05), r=.12)
    # jupe : facette en boite a gauche, coins avant qui portent les butees, renfort a droite
    pg = adouci([(2.36, 2.28), (.55, 2.60), (-.72, 2.56), (-.72, 1.2), (.2, .8), (2.13, .8), (2.36, 1.72)], [.07, .3, .08, 0, 0, 0, .3])          # plan (Z, X), vu de dessous
    fg = adouci([(17.10, -.90), (17.10, .55), (16.75, .92), (15.85, 1.22), (15.48, 1.55), (15.45, 3), (13.9, 3), (13.9, -.30), (14.75, -.72), (14.75, -.90)], [0, .2, .25, .3, .25, 0, 0, 0, .1, 0])
    f = union(f, inter(prisme(pg, PXZ, K.Y_JUPE, 17.10, .06), prisme(fg, PYZ, 0, 3, .0), r=.06), r=.14)
    pd = adouci([(2.36, -2.36), (.6, -2.43), (-.24, -2.40), (-.24, -1.2), (.2, -.8), (2.13, -.8), (2.36, -1.72)], [.07, .3, .08, 0, 0, 0, .3])
    f = union(f, inter(prisme(pd, PXZ, K.Y_JUPE, 15.46, .06), plan((-2.36, 15.20, 0), (-1, .8, 0)), r=.12), r=.14)
    # patin arriere du bras a galet
    f = union(f, prisme(rect(1.30, 3.02, .18, 0, 17.25), repere(O, (0, 0, -1), (-1, 0, 0)), 1.3, 2.05, .10, .10), r=.22)
    f = union(f, prisme(adouci([(15.90, -1.2), (18.62, -1.2), (18.62, -2.90), (15.90, -2.90)], .2), PYZ, -.43, .43, .05), r=.07)
    # reliefs de fonderie : pave a numeros sous l'ame, pastille oblongue sur les bras, languette derriere la tete
    f = union(f, inter(prisme(rect(1.50, 1.20, .12, 0, 25.10), I4, 0, 2.4, .04), cylindre((0, 24, 0), (0, 26.5, 0), K.R_CORPS + .09, .02), r=.03), r=.04)
    f = union(f, inter(pave(repere((-1.10, 27.55, 2.6), UZ, UX), 1.62, .42, 1.0, .20), cylindre((-3, Y0, Z0), (1, Y0, Z0), 1.05, .02), r=.02), r=.03)
    f = union(f, inter(prisme(rect(.80, 1.4, .36, 0, 28.9), repere(O, (0, 0, -1), (-1, 0, 0)), 1.5, 3, .02), cylindre((0, 27, 0), (0, 29.10, 0), 2.16, .02), r=.03), r=.05)
    if not perce:
        return f
    return moins(f, *percages(), r=.0)


I4 = np.eye(4)


def percages():
    """Alesages et trous usines."""
    J = K.ALESAGE_JUPE; L = [cylindre((0, 13, 0), (0, 31, 0), 1.36, 0), cylindre((0, 13, 0), (0, J["y"], 0), J["r"], .0), cylindre((-3.5, YA, ZA), (2.0, YA, ZA), K.AXE_CHROME["r"] + .012, 0)]
    for s in (1, -1):
        L.append(cylindre((s * 3.25, Y0, Z0), (s * 7, Y0, Z0), .535, .04)); L.append(cylindre((s * 3.78, 27.62, -1.0), (s * 3.78, 27.62, 4.0), .17, 0))
    N = K.NERVURE_PHARE; L += [cylindre((-1, y, N["trous_z"]), (.4, y, N["trous_z"]), .135, 0) for y in N["trous_y"]]
    L += [cylindre((-1, y, z), (1, y, z), .155, 0) for _, y, z in K.BRAS_GALET_T]
    L += [cylindre((x, 28.2, z), (x, 30, z), .10, 0) for x, z in ((2.38, 1.16), (1.36, 2.16), (2.80, 2.56))] + [cylindre((2.15, K.Y_SOMMET - .10, 1.95), (2.15, 30, 1.95), .50, 0)]
    return L


def fut():
    f = champ_corps(); gris = [(union(cylindre((0, K.Y_SOMMET - .012, 0), (0, 30, 0), 1.90, 0), cylindre((2.15, K.Y_SOMMET - .012, 1.95), (2.15, 30, 1.95), 2.0, 0)), "acier_nu")]
    return fonderie(f, (-6.05, 14.1, -3.0), (6.05, 29.25, 3.7), "CORPS_FUT", 12000, zones=gris)


def pieces():
    L = [dict(p=fut(), nom="CORPS_FUT", os_="JAMBE", libelle="Corps de l'atterrisseur : fonderie en alliage léger qui porte toute la jambe", ref="[P] [C]", eclate=(0, 0, 0), densite=1.0, coupe=1, niv=5)]
    return L
