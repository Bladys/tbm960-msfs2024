# -*- coding: utf-8 -*-
"""Intérieur du groupe de parc Raystudio : ce que l'on voit porte gauche ouverte et à travers les grilles.

Aucune planche ne montre l'intérieur. La machine est un transformateur-redresseur 3 x 400 V vers 28 V continu, 400 A : les organes et leur rôle viennent du manuel de l'ITW GSE 1400 (fait F02 :
disjoncteur d'entrée, selfs, transformateur, six redresseurs sur radiateur, carte de commande, alimentation 24 V, deux ventilateurs, sorties M10) ; leur dessin et leur place sont estimés [E].

Repère de travail (S) : s vers l'arrière depuis la face avant, z hauteur VRAIE au-dessus du sol, l = lat vers la gauche, en MILLIMÈTRES ; S = (s, z, l) est direct et l'observateur debout à gauche
du chariot, porte ouverte, voit s vers la droite, z vers le haut et l vers lui. H() ramène dans le repère commun, en pouces.
De l'avant vers l'arrière : compartiment du pupitre fermé par un capot (s 62 à 290, avec la plaque signalétique et le vérin), sortie 28 V (contacteur, fusible, shunt, condensateurs, selfs), transformateur
surmonté du radiateur des redresseurs, coffret de commande, cloison inclinée parallèle à la grande diagonale du flanc ; derrière elle les deux ventilateurs."""
import math
import numpy as np
import cotes_gpu as G

import formes as B
import mouv_gpu_interieur as K
from geo import Piece, somme, revolution, extrusion, garde_sens
from formes import repere, adouci, balaye, souple, coude

m = 1 / 25.4; PI = math.pi; DECORS, LIGNES, FEUX = [], [], []
S2H = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]])
HAUT, BAS, GAUCHE, DROITE, AVANT, ARRIERE = (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (-1, 0, 0), (1, 0, 0)
Z = lambda h: float(G.hauteur(h))                                                 # hauteur de planche -> hauteur vraie, mm
TOLE, INOX, CU, SOMBRE = "gpu_tole_int", "visserie", "gpu_barre", "gris_boitier"

# ================================================================== cotes du caisson, mm vrais
LD, LG = -60.0, 343.0                                                             # cloison longitudinale ; bord des tôles du côté de la porte (la doublure de la porte commence vers 347)
ZP, ZT, ZH = Z(690), 1364.0, 1334.0                                               # dessus du plancher ; haut des cloisons sous le toit (dessous à 1366) ; haut près du flanc, sous les coins de levage
S0, SA = 62.0, 290.0                                                              # bord avant de l'ouverture de porte ; cloison avant, 30 mm derrière les organes du pupitre
_d0, _d1 = G.PORTE[6], G.PORTE[5]; PENTE_D = (Z(_d1[1]) - Z(_d0[1])) / (_d1[0] - _d0[0])      # grande diagonale du bord de la porte
INC = lambda z: _d0[0] + 60 + (z - Z(_d0[1])) / PENTE_D                           # cloison arrière : parallèle à cette diagonale, 60 mm derrière elle (et 70 mm devant l'ouverture de la grille)
_n = np.array([-PENTE_D, 1.0]) / math.hypot(PENTE_D, 1); INC_N, INC_T = _n, np.array([_n[1], -_n[0]])      # normale vers le compartiment, et montée, dans (s, z)
Z_CAB = 796.0                                                                     # passage des deux câbles 28 V dans la cloison avant
CAP_L = 292.0                                                                     # capot du compartiment du pupitre, en retrait de 80 mm pour loger la serrure et le vérin
PENTE_AV = (Z(1569) - Z(1251)) / 225.0; ZC = lambda s: min(ZH, Z(1251) + PENTE_AV * s - 71)      # haut du capot, derrière le montant blanc
LP, ZD, Z_GOUL, S_GOUL = 90.0, 1088.0, (1144.0, 1168.0), (1070.0, 1398.0); GLAND = (INC(1098) + 1.5 * INC_N[0], 1098 + 1.5 * INC_N[1], LP + 19)      # coffret de commande : face, axe du rail, goulotte ; presse-étoupe de l'arrivée 400 V
# transformateur et redresseur
SC = 800.0; LT = 100.0; PAS_C = 150.0; ZN = 716.0                                 # milieu du transformateur (s, lat), entraxe des colonnes, dessous du noyau
Z_YOKE = ZN + 390.0; ZR = 1199.0                                                  # dessus du noyau ; dessus de la semelle du radiateur
DIODES = [SC + 50.8 * (i - 2.5) for i in range(6)]; SECOND = [SC + PAS_C * j + d for j in (-1, 0, 1) for d in (-24, 24)]; PHASES, NEUTRE = [(SC + PAS_C * j + 24, LT + 88) for j in (1, 0, -1)], [(SC + PAS_C * j - 24, LT + 72) for j in (-1, 0, 1)]


# ================================================================== outils : tout en mm dans le repère S
def H(p): return p.T(S2H)
def ax(s, z, l, d=GAUCHE, x=None): return repere((s * m, z * m, l * m), d, ARRIERE if x is None and abs(d[0]) < .9 else x)


def rv(profil, n, fin, M=None, **k):
    """solide de révolution, profil [(z, r)]"""
    p = revolution([(a * m, r * m) for a, r in profil], n, fin, **k); return p if M is None else p.T(M)


def _ex(C, a, b, fin, trous, fc): return extrusion([(x * m, y * m) for x, y in C], a * m, b * m, [[(x * m, y * m) for x, y in t] for t in trous], fin, fc)
def exl(C, l0, l1, fin, trous=(), fc=None): return _ex(C, l0, l1, fin, trous, fc)      # contour (s, z), épaisseur en lat
_MS = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])
def exs(C, s0, s1, fin, trous=(), fc=None): return _ex(C, -s1, -s0, fin, trous, fc).T(_MS)      # contour (lat, z), longueur en s
_MZ = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
def exz(C, z0, z1, fin, trous=(), fc=None): return _ex([(s, -l) for s, l in C], z0, z1, fin, [[(s, -l) for s, l in t] for t in trous], fc).T(_MZ)      # contour (s, lat), hauteur en z


def bo(s0, s1, z0, z1, l0, l1, fin, c=0.0):
    """pavé ; c : chanfrein de toutes les arêtes (44 triangles au lieu de 12)"""
    lo, hi = np.array([min(s0, s1), min(z0, z1), min(l0, l1)]) * m, np.array([max(s0, s1), max(z0, z1), max(l0, l1)]) * m; c = min(c * m, .4 * float((hi - lo).min())); V, F, U = [], [], []; R2 = math.sqrt(2) * c; id_ = {}

    def som(k, sg):                                                               # sommet de la face d'axe k au coin de signes sg
        q = (k, *sg) if c else sg
        if q not in id_:
            id_[q] = len(V); V.append([(hi[i] if sg[i] > 0 else lo[i]) - (sg[i] * c if i != k else 0) for i in range(3)])
        return id_[q]

    def uv(k, sg, k2, d):                                                         # développé autour de la face k : le sommet appartient à la face k2
        i, j = [(1, 2), (2, 0), (0, 1)][k]; q = [(hi[t] if sg[t] > 0 else lo[t]) - sg[t] * c for t in (i, j)]
        if k2 == i: q[0] += sg[i] * R2
        if k2 == j: q[1] += sg[j] * R2
        return ((q[0] if sg[k] > 0 else -q[0]) + d, q[1])

    def face(q, u):
        P = np.array([V[i] for i in q]); n = np.cross(P[1] - P[0], P[2] - P[0])
        if n @ (P.mean(0) - (lo + hi) / 2) < 0: q, u = q[::-1], u[::-1]
        F.append(tuple(q)); U.append(u)
    for k in range(3):
        i, j = [(1, 2), (2, 0), (0, 1)][k]
        for s in (1, -1):
            d = 60.0 * k + 30 * s; S = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): g = [0, 0, 0]; g[k], g[i], g[j] = s, a, b; S.append(tuple(g))
            face([som(k, g) for g in S], [uv(k, g, k, d) for g in S])
            if not c: continue
            for a in range(4):                                                    # biseaux : ceux du dessus et du dessous (k = 2) avec leurs coins ; ceux des côtés avec la face k = 0
                g, h = S[a], S[(a + 1) % 4]; w = j if a in (0, 2) else i
                if k == 2 or (k == 0 and w == 1): face([som(k, g), som(k, h), som(w, h), som(w, g)], [uv(k, g, k, d), uv(k, h, k, d), uv(k, h, w, d), uv(k, g, w, d)])
                if k == 2: face([som(2, g), som(0, g), som(1, g)], [uv(2, g, 2, d), uv(2, g, 0, d), uv(2, g, 1, d)])
    return Piece().ajoute(V, F, U, fin)


def peigne(a, b, bas, zb, zh, dents, l0, l1, fin):
    """barrette à ailettes extrudée en lat : semelle de a à b entre zb et zh, dents [(s0, s1, s2, s3)] pendantes (pied, bout, bout, pied) jusqu'à bas"""
    P = [(a, zb)] + [q for x in dents for q in ((x[0], zb), (x[1], bas), (x[2], bas), (x[3], zb))] + [(b, zb), (b, zh), (a, zh)]; n = len(P); V = [(x * m, y * m, l * m) for l in (l1, l0) for x, y in P]; F, U = [], []; o = 0.0
    B_ = [0] + [1 + 4 * i + j for i in range(len(dents)) for j in (0, 3)] + [n - 3]; k = len(B_) // 2; T = [(n - 1, B_[i], B_[i + 1]) for i in range(k)] + [(n - 1, B_[k], n - 2)] + [(n - 2, B_[i], B_[i + 1]) for i in range(k, len(B_) - 1)]
    T += [t for i in range(len(dents)) for t in ((2 + 4 * i, 3 + 4 * i, 4 + 4 * i), (2 + 4 * i, 4 + 4 * i, 1 + 4 * i))]
    for t in T: F.append(t); U.append([V[i][:2] for i in t]); F.append(tuple(i + n for i in t[::-1])); U.append([(50 - V[i][0], V[i][1]) for i in t[::-1]])
    for i in range(n):
        j = (i + 1) % n; w = math.dist(P[i], P[j]) * m; x = 100 + 20 * (i // 24); o = 0.0 if i % 24 == 0 else o; F.append((i, i + n, j + n, j)); U.append([(x + o, l1 * m), (x + o, l0 * m), (x + o + w, l0 * m), (x + o + w, l1 * m)]); o += w
    return Piece().ajoute(V, F, U, fin)


def anneaux(C, niveaux, fins, M, bouts=(True, True)):
    """volume fait d'un contour convexe C (mm, plan local XY) repris à plusieurs niveaux [(retrait, z)] ; une finition par étage, puis celle du dessus"""
    k = len(C); fins = list(fins) + [fins[-1]] * (len(niveaux) - len(fins)); V = []; F, U, X = [], [], []; Pr = np.r_[0, np.cumsum([math.dist(C[i], C[(i + 1) % k]) for i in range(k)])] * m; h = 0.0
    for d, z in niveaux: V += [(x * m, y * m, z * m) for x, y in (B.rentre(C, d) if d else C)]
    for a in range(len(niveaux) - 1):
        dz = math.hypot(niveaux[a + 1][0] - niveaux[a][0], niveaux[a + 1][1] - niveaux[a][1]) * m; o = 0.0 if a == 0 or fins[a] == fins[a - 1] else 40.0 * a
        for i in range(k): j = (i + 1) % k; F.append((a * k + i, a * k + j, (a + 1) * k + j, (a + 1) * k + i)); U.append([(o + Pr[i], h), (o + Pr[i + 1], h), (o + Pr[i + 1], h + dz), (o + Pr[i], h + dz)]); X.append(fins[a])
        h += dz
    for q, a, f in ((bouts[0], 0, fins[0]), (bouts[1], len(niveaux) - 1, fins[-1])):
        if q: I = [a * k + i for i in range(k)]; I = I if a else I[::-1]; F.append(tuple(I)); U.append([(600 + (V[t][0] if a else -V[t][0]) + (30 if a else 0), V[t][1]) for t in I]); X.append(f)
    return Piece().ajoute(V, F, U, X).T(M)


def ruban(P, e):
    """contour fermé d'une tôle pliée d'épaisseur e, posée à gauche de la ligne P"""
    P = np.asarray(P, float); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); q = np.r_[n[:1], n[1:] + n[:-1], n[-1:]]; ref = np.r_[n[:1], n]
    q /= (q * ref).sum(1)[:, None]; return [tuple(x) for x in P] + [tuple(x) for x in (P + q * e)[::-1]]


def vis(d, fin=INOX, simple=False, tige=0.0, ch=None):
    """vis à tête hexagonale à embase, d = filetage (mm) ; tige : bout de goujon ; ch : chanfrein de la tête (à partir de M8) ; la face posée, cachée, est ouverte. 18 à 58 triangles."""
    R = .95 * d
    if simple: return rv([(0, R), (.7 * d, R), (.7 * d, 0)], 6, fin, seuil=20)
    ch = d >= 8 if ch is None else ch; i = .42 * d if tige else 0
    p = rv([(0, 1.22 * d), (.18 * d, 1.02 * d)], 8, fin) + rv([(.12 * d, R), (.72 * d, R), (.82 * d, .82 * R), (.82 * d, i)] if ch else [(.12 * d, R), (.8 * d, R), (.8 * d, i)], 6, fin, seuil=20)
    return p + (rv([(.8 * d, .5 * d), (.82 * d + tige, .5 * d), (.82 * d + tige, 0)], 6, fin, seuil=20) if tige else Piece())


def seme(p, L): return somme([p.T(ax(*q)) for q in L])                            # L : (s, z, l) ou (s, z, l, direction)
def fil(P, r, n, fin, ang=24.0, bouts=True):
    """câble souple : courbe lisse par les points P (mm), un anneau de n sommets chaque fois qu'elle a tourné de ang degrés"""
    return balaye(B.allege(souple(np.asarray(P, float) * m, .10), ang, 5.0), r * m, n, fin, bouts=bouts)


def tour_complet(r, n, a0=0.0): return [(r * math.cos(a0 + 2 * PI * i / n), r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]
def ligne(P, largeur=.05):
    """trait peint à la cuisson, points à 45 mm au plus les uns des autres"""
    P = [np.asarray(q, float) for q in P]; L = [P[0]]
    for a, b in zip(P, P[1:]): n = math.ceil(np.linalg.norm(b - a) / 45); L += [a + (b - a) * i / n for i in range(1, n + 1)]
    LIGNES.append(dict(genre="joint", largeur=largeur, P=[tuple(S2H[:3, :3] @ (q * m)) for q in L]))


PIECES, BOULONS = [], []


def ajoute(nom, p, libelle, ecl, ref="[E]", os_="CHARIOT", ouvert=False, **k):
    """ouvert : une face cachée n'est pas dessinée (dessous des vis et des embases, bouts de fils noyés dans une borne, pied des pales dans le moyeu, virole vue du dedans) ; les faces gardent alors le sens donné"""
    p = garde_sens(H(p)) if ouvert else H(p)
    PIECES.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas=k.pop("atlas", "U"), densite=k.pop("densite", 1.0), **({"ouvert": 1} if ouvert else {}), **k))


# ================================================================== 1. caisson
def caisson():
    p = exs([(LD - 4, ZP - 2), (LG, ZP - 2), (LG, ZP + 24), (LG - 2, ZP + 24), (LG - 2, ZP), (LD - 4, ZP)], 76, INC(ZP) + 4, TOLE) + exl([(SA - .6, ZP - .8), (INC(ZP - .8) + .6, ZP - .8), (INC(ZT) + .6, ZT), (SA - .6, ZT)], LD - 2, LD, TOLE)
    ajoute("INT_CAISSON", p, "Plancher à bord relevé et cloison longitudinale : elle porte les équipements et sépare le côté droit, fermé", (-2, -4, 0), "[M] hauteur de la fiche (h 690) [E] forme", densite=.45)
    p = exs([(LD, ZP - .8), (LG, ZP - .8), (LG, ZH + 6), (LG - 55, ZT), (LD, ZT)], SA - 2, SA, TOLE) + bo(SA - .5, SA + 22, ZP - .8, ZH + 5, LG - 2, LG + .4, TOLE)
    pe = lambda r: rv([(0, 1.9 * r), (.85 * r, 1.9 * r), (.85 * r, 1.4 * r)], 6, "nickel", seuil=20) + rv([(.8 * r, 1.62 * r), (1.9 * r, 1.62 * r), (2.6 * r, 1.25 * r), (2.6 * r, .97 * r)], 9, "nickel")
    p = p + pe(8.6).T(ax(SA, Z_CAB, L_P + 96, ARRIERE, HAUT)) + pe(8.6).T(ax(SA, Z_CAB, L_N + 60, ARRIERE, HAUT)) + pe(9).T(ax(SA, 1318, -26, ARRIERE, HAUT))
    ajoute("INT_CLOISON_AV", p, "Cloison avant, entre le compartiment du pupitre et la puissance ; presse-étoupes des deux câbles 28 V et du faisceau", (0, 0, 5), densite=.6, ouvert=True)
    a = np.array([INC(ZP - .8), ZP - .8]); h = lambda z: (z - a[1]) / INC_T[1]; W = np.eye(4); W[:3, 0], W[:3, 1], W[:3, 2], W[:3, 3] = (0, 0, 1), (*INC_T, 0), (*INC_N, 0), (a[0] * m, a[1] * m, 0)      # plan de la tôle : X = lat, Y le long de la pente
    p = _ex([(LD, 0), (LG, 0), (LG, h(ZH)), (LG - 70, h(ZT)), (LD, h(ZT))], -2, 0, TOLE, (), None).T(W) + exl([tuple(a + INC_T * y + INC_N * x) for x, y in ((-.5, 26), (-.5, h(ZH - 1.5 + .5 * INC_N[1])), (22, h(ZH - 1.5 - 22 * INC_N[1])), (22, 26))], LG - 2, LG + .4, TOLE)
    p = p + pe(9).T(ax(*GLAND, (*INC_N, 0))) + _ex([(128, h(1000)), (222, h(1000)), (222, h(1000) + 17), (128, h(1000) + 17)], .3, 5.3, CU, (), None).T(W)
    ajoute("INT_CLOISON_AR", p, "Cloison arrière inclinée, parallèle à la grande diagonale du flanc : elle ferme le compartiment des ventilateurs ; presse-étoupe de l'arrivée 400 V, barrette de terre", (0, 3, -5), densite=.55, ouvert=True)
    # capot du compartiment du pupitre : fond en retrait, retours vers l'ouverture de la porte
    q = [(S0, ZP + 1), (SA - 3, ZP + 1), (SA - 3, ZC(SA)), ((ZH - Z(1251) + 71) / PENTE_AV, ZH), (S0, ZC(S0))]
    p = exl(q, CAP_L - 2, CAP_L, TOLE) + exz([(S0, CAP_L - .05), (S0 + 2, CAP_L - .05), (S0 + 2, LG), (S0, LG)], 846, ZC(S0) - 1, TOLE) + exl(ruban([q[4], q[3], q[2]], -2), CAP_L - .05, LG, TOLE)      # 0,05 mm de recouvrement : ni faces confondues, ni sommets soudés à la plaque
    ajoute("INT_CAPOT_AV", p, "Capot vissé du compartiment du pupitre, en retrait pour laisser passer la serrure et le vérin de la porte", (9, 0, 2), densite=.75)
    p = bo(108, 238, 1000, 1086, CAP_L + .3, CAP_L + 1.8, "plaque_alu")
    ajoute("INT_PLAQUE", p, "Plaque signalétique du groupe de parc", (11, 0, 2), densite=1.4)
    p = seme(vis(4, simple=True), [(s, z, CAP_L + 1.7) for s in (113, 233) for z in (1005, 1081)])
    C = [(76, 690), (276, 690), (76, 900), (276, 1090), (276, 1316), (76, 1100), (172, 1216)]; p = p + seme(vis(6), [(s, z, CAP_L - .2) for s, z in C])
    p = p + seme(vis(6, simple=True), [tuple(np.r_[a + INC_T * h(z), LG - 40]) + ((*INC_N, 0),) for z in (1010, 1140, 1270)] + [tuple(np.r_[a + INC_T * (h(1000) + 8.5) + INC_N * 5.1, l]) + ((*INC_N, 0),) for l in (142, 175, 208)])
    ajoute("INT_VIS_CAISSON", p, "Vis M6 à embase du caisson et du capot ; vis de la plaque", (13, 0, 0), ouvert=True, niv=1)
    # traverse haute et réglette d'éclairage
    p = exs([(302, ZH), (302, ZH - 2.5), (LG - 3, ZH - 2.5), (LG - 3, ZH)], SA - .5, INC(ZH) - 3, TOLE); z = ZH - 2; p = p + bo(380, 1420, z - 9, z, 306, 332, "alu_brut") + bo(366, 380.5, z - 10, z, 305, 333, "plastique_noir") + bo(1419.5, 1434, z - 10, z, 305, 333, "plastique_noir")
    ajoute("INT_REGLETTE", p, "Réglette d'éclairage de l'intérieur, profilé d'aluminium, et le plat haut qui la porte d'une cloison à l'autre", (5, 1, 0), densite=.6)
    ajoute("INT_REGLETTE_DIODES", bo(383, 1417, z - 11.5, z - 8.8, 310, 328, "lumiere_blanche"), "Diodes de la réglette, allumées porte ouverte", (5, 0, 0), atlas="L", niv=5)
    FEUX.append(dict(nom="INT_REGLETTE", genre="interieur", p=tuple(K.P(900, z - 16, 319)), dir=(-.45, -.89, 0.0), piece="INT_REGLETTE_DIODES"))


# ================================================================== 2. transformateur triphasé
def transformateur():
    s0, s1 = SC - PAS_C - 40, SC + PAS_C + 40; l0, l1 = LT - 55, LT + 55; w = PAS_C / 2 - 40; zf0, zf1 = ZN + 80, Z_YOKE - 80
    trous = [[(c - w, zf0), (c + w, zf0), (c + w, zf1), (c - w, zf1)] for c in (SC - PAS_C / 2, SC + PAS_C / 2)]
    p = exl([(s0, ZN), (s1, ZN), (s1, Z_YOKE), (s0, Z_YOKE)], l0, l1, "gpu_transfo", trous)
    for l in range(6, 104, 14): ligne([(s0 + 1 + (s1 - s0 - 2) * t / 8, Z_YOKE, l0 + l) for t in range(9)], .03)
    ajoute("INT_TRANSFO_NOYAU", p, "Noyau du transformateur triphasé : tôles magnétiques à trois colonnes", (13, 0, 0), "[R] ITW 1400, T1 [E] dimensions pour 15 kVA", densite=.55)
    # serrage : cornières, pieds
    a, b = s0 - 20, s1 + 20; e = l1 - .5; p = exs([(e, Z_YOKE - 76), (e + 6, Z_YOKE - 76), (e + 6, Z_YOKE - 6), (e + 45, Z_YOKE - 6), (e + 45, Z_YOKE), (e, Z_YOKE)], a, b, SOMBRE)
    p = p + exs([(e, ZN), (e + 45, ZN), (e + 45, ZN + 6), (e + 6, ZN + 6), (e + 6, ZN + 74), (e, ZN + 74)], a, b, SOMBRE) + bo(a, b, Z_YOKE - 76, Z_YOKE, l0 - 6, l0 + .5, SOMBRE) + bo(a, b, ZN, ZN + 74, l0 - 6, l0 + .5, SOMBRE)
    for s in (SC - 150, SC + 150): p = p + exl([(s - 32, ZP), (s + 32, ZP), (s + 32, ZN), (s + 28, ZN), (s + 28, ZP + 4), (s - 28, ZP + 4), (s - 28, ZN), (s - 32, ZN)], l0 - 40, l1 + 58, SOMBRE)
    ajoute("INT_TRANSFO_SERRAGE", p, "Cornières de serrage du noyau et pieds en U", (15, 0, 0), densite=.7)
    BOULONS.append(seme(vis(12, tige=6), [(SC + 75 * i, Z_YOKE - 42, e + 5.8) for i in (-2, -1, 0, 1, 2)]) + seme(vis(12, simple=True), [(SC + 150 * i, ZN + 42, e + 5.8) for i in (-1, 0, 1)]))      # tirants M12 du noyau
    # trois bobines : enroulement primaire dehors, rainure d'air, tube isolant, secondaire dedans ; ruban isolant au milieu
    BO, IS = "gpu_bobinage", "gpu_isolant"; C = adouci([(-72, -100), (72, -100), (72, 100), (-72, 100)], 34, 30); q = Piece(); zt = zf1 - 15
    N = [(0, zf0 + 4), (0, zf0 + 98), (0, zf0 + 118), (0, zt), (11, zt), (11, zt - 15), (15.5, zt - 15), (15.5, zt + 11), (18.5, zt + 11), (18.5, zt + 3)]
    for c in (SC - PAS_C, SC, SC + PAS_C):
        q = q + anneaux(C, N, [BO, IS, BO, BO, IS, IS, IS, IS, IS, BO], ax(c, 0, LT, HAUT), (False, True))
        P = np.r_[C, C[:1]]; P = np.concatenate([np.linspace(P[i], P[i + 1], max(2, int(math.dist(P[i], P[i + 1]) / 40) + 1))[:-1] for i in range(len(P) - 1)]); P = np.r_[P, P[:1]]
        for z0, z1 in ((N[0][1], N[1][1]), (N[2][1], N[3][1])):
            k = round((z1 - z0) / 7.5)
            for i in range(1, k): ligne([(c + x, z0 + (z1 - z0) * i / k, LT - y) for x, y in P], .035)
    ajoute("INT_TRANSFO_BOBINES", q, "Trois bobines : primaire en fil de cuivre émaillé autour du secondaire, isolants et ruban", (16, 0, 0), "[R] fiche [E] proportions", ouvert=True, densite=1.1)
    # bornes du primaire sur la cornière avant, sorties de cuivre du secondaire à l'arrière
    zb = Z_YOKE + 10; p = bo(SC - 194, SC + 194, Z_YOKE - .3, zb, l1 + 7, l1 + 43, "gpu_isolant", 1.2); borne = rv([(2, 7.5), (8.5, 7.5), (8.5, 0)], 6, "bronze", seuil=20) + rv([(8.4, 3.2), (16, 3.2), (16, 0)], 5, "bronze", seuil=20)
    p = p + seme(borne, [(s, zb, l, HAUT) for s, l in PHASES + NEUTRE]) + bo(NEUTRE[0][0] - 7, NEUTRE[2][0] + 7, zb + .2, zb + 2.2, LT + 66.5, LT + 77.5, "cuivre")
    for s, l in PHASES + NEUTRE: p = p + fil([(s, zt - 5, l1 + 39.5), (s, zt + 18, l1 + 42), (s, Z_YOKE - 32, (l + l1 + 41) / 2), (s, Z_YOKE - 4, l)], 3.2, 6, "gpu_isolant", 15, False)
    ajoute("INT_TRANSFO_BORNES", p, "Plaque à bornes en stratifié du primaire 400 V : trois phases, barrette d'étoile, sorties de bobine sous gaine", (19, 2, 0), ouvert=True)


# ================================================================== 3. redresseur
def redresseur():
    l0, l1 = LT - 65, LT + 90; a, b = SC - 200, SC + 200; zb = ZR - 14; bas = Z_YOKE + 34; n = 22; pas = 300 / (n - 1)
    p = peigne(a, b, bas, zb, ZR, [(s - 2.3, s - 1.3, s + 1.3, s + 2.3) for s in (SC - 150 + pas * i for i in range(n))], l0, l1, "alu_brut")
    for s in (a + 25, b - 25):
        p = p + exl([(s - 16, Z_YOKE + .3), (s + 16, Z_YOKE + .3), (s + 16, Z_YOKE + 18), (s - 16, Z_YOKE + 18)], l0 + 6, LT + 56, TOLE)
        for l in (l0 + 28, LT + 40): p = p + rv([(0, 13), (zb - Z_YOKE - 18, 13)], 6, "rouge_brique", ax(s, Z_YOKE + 18, l, HAUT), seuil=20)
    ajoute("INT_REDRESSEUR_RADIATEUR", p, "Radiateur d'aluminium à ailettes des six redresseurs, au potentiel du +28 V, sur ses quatre isolateurs", (17, 9, 0), "[R] ITW 1400, V1 à V6 [E] dimensions", densite=.8, ouvert=True)
    d = rv([(0, 18.5), (9.5, 18.5), (11, 12)], 6, "nickel", seuil=20) + rv([(10, 14.5), (24, 14.5), (25.5, 11.5), (37, 11.5), (39, 5.5)], 10, "nickel", fins=["nickel", "nickel", "plastique_blanc", "nickel"])
    ajoute("INT_REDRESSEUR_DIODES", seme(d, [(s, ZR - .2, LT + 12, HAUT) for s in DIODES]), "Six redresseurs de puissance vissés sur le radiateur", (17, 13, 0), ouvert=True, densite=1.3)
    p = Piece()
    for s, t in zip(DIODES, SECOND):
        l = l0 - 21.0; z = ZR + 40; p = p + fil([(s, ZR + 37, LT + 12), (s, ZR + 52, LT + 12), (s, ZR + 74, LT + 6), ((s + t) / 2, ZR + 97, LT - 34), (t, ZR + 82, l + 9), (t, z + 12, l + 1.5)], 5.2, 6, "tresse_metal", 20, False)
        p = p + bo(t - 9, t + 9, z - 14, z + 16, l - .2, l + 3.4, "cuivre") + bo(t - 14, t + 14, Z_YOKE - 110, ZR + 58, l - 5, l, CU)
    ajoute("INT_REDRESSEUR_LIAISONS", p, "Six sorties de cuivre du secondaire et leurs tresses souples étamées vers les redresseurs", (11, 16, 0), densite=1.1, ouvert=True)


# ================================================================== 4. sortie 28 V : barres, fusible, contacteur, shunt, condensateurs, selfs
S_A, S_B, L_P, L_N = 405.0, 341.0, 112.0, 90.0; Z_N = 1068.0; CONDOS = [(s, l) for s in (352.0, 426.0, 500.0) for l in (46.0, 121.0)]; Z_TAB = 850.0


def sortie():
    p = exl([(SA + 20, 1030), (540, 1030), (540, 1250), (SA + 20, 1250)], 50, 58, "gpu_isolant") + bo(318, 346, 1034, 1246, LD + .5, 50.5, TOLE) + bo(502, 530, 1034, 1246, LD + .5, 50.5, TOLE)
    p = p + exs([(8, Z_TAB - 4), (166, Z_TAB - 4), (166, Z_TAB - 22), (169, Z_TAB - 22), (169, Z_TAB), (8, Z_TAB)], SA + 1, 545, TOLE) + bo(541, 545, ZP + .5, Z_TAB - 3, 124, 164, TOLE)
    ajoute("INT_SORTIE_SUPPORT", p, "Plaque isolante en stratifié sur ses deux supports, et tablette pliée des condensateurs", (5, 3, 3), densite=.6)
    # barres de cuivre : + du radiateur au fusible ; - de la self au shunt
    p = bo(481, SC - 146, ZR, ZR + 6, L_P - 20, L_P + 20, CU, .8) + exl([(494, 800), (500, 800), (500, 816), (556, 816), (556, Z_N + 6), (486, Z_N + 6), (486, Z_N), (550, Z_N), (550, 822), (494, 822)], L_N - 20, L_N + 20, CU)
    ajoute("INT_BARRES", p, "Barres de cuivre du 28 V : positif vers le fusible, négatif de la self au shunt", (12, 12, 4))
    b10 = vis(10, tige=5); p = seme(b10, [(s, ZR + 5.8, L_P, HAUT) for s in (SC - 184, SC - 160)] + [(494, ZR + 10, L_P, HAUT), (S_A, ZR + 10, L_P, HAUT), (S_B, ZR + 4, L_P, HAUT), (501, Z_N + 5.8, L_N, HAUT), (409, Z_N + 4, L_N, HAUT)])
    p = p + seme(vis(8, ch=False), [(t, ZR + 34, LT - 82.8) for t in SECOND]) + seme(vis(6, simple=True), [(s, z, 57.8) for s in (326, 524) for z in (1040, 1238)] + [(439, 1113, 62.8)])      # M8 des tresses ; plaque isolante ; patte du contacteur
    ajoute("INT_BOULONS", somme(BOULONS + [p]), "Boulons : tirants M12 du transformateur, M10 des barres, M8 des tresses, M6 des supports", (18, 6, 2), ouvert=True, niv=1)
    # fusible à lames : corps de céramique
    z = ZR + 8.1; p = bo(S_A - 14, 508, z - 1.8, z + 2.2, L_P - 15, L_P + 15, "cuivre") + bo(426, 474, z - 17, z + 18, L_P - 21, L_P + 21, "plastique_blanc", 3) + bo(422, 428, z - 15, z + 16, L_P - 19, L_P + 19, "alu_brut", 1) + bo(472, 478, z - 15, z + 16, L_P - 19, L_P + 19, "alu_brut", 1)
    ajoute("INT_FUSIBLE", p, "Fusible général 500 A de la sortie, corps de céramique à lames", (16, 14, 4), densite=1.2)
    # contacteur : boîtier noir, chambre, bobine
    p = bo(S_B - 26, S_A + 26, 1128, 1181, 60, 138, "plastique_noir", 3) + bo(S_B - 20, S_A + 20, 1096, 1129, 64, 132, "gris_boitier", 2) + bo((S_A + S_B) / 2 - 2.5, (S_A + S_B) / 2 + 2.5, 1180, 1216, 66, 134, "plastique_noir", 1) + bo(S_B - 30, S_A + 46, 1102, 1124, 57.6, 63, TOLE, 1) + bo(S_A - 14, S_A + 14, 1179, ZR + 6, L_P - 19, L_P + 19, CU, .8) + bo(S_B - 14, S_B + 14, 1179, ZR, L_P - 19, L_P + 19, CU, .8)
    p = p + somme([bo(s - 1.5, s + 1.5, 1132, 1177, 137, 140.5, "plastique_noir") for s in (328, 344, 402, 418)]) + bo(356, 390, 1140, 1168, 137.5, 139, "plaque_alu") + somme([bo(s - 5, s + 5, 1106, 1118, 131, 139, "bronze") for s in (350, 396)])
    ajoute("INT_CONTACTEUR", p, "Contacteur de sortie 28 V : il coupe la ligne tant que la fiche n'est pas verrouillée dans l'avion", (17, 11, 4), "[R] ITW 1400, verrouillage par le troisième contact [E] dessin")
    # shunt de mesure
    p = bo(388, 522, 1038, 1048.5, 57.5, 114, "plastique_noir", 1.5) + bo(392, 426, 1048, Z_N, 68, 112, "bronze", 1) + bo(484, 518, 1048, Z_N, 68, 112, "bronze", 1) + somme([bo(425, 485, 1051, 1065, l, l + 3, "cuivre") for l in (74, 88.5, 103)])
    ajoute("INT_SHUNT", p, "Shunt de mesure du courant, deux blocs de laiton et trois lames", (15, 9, 4))
    # condensateurs bleus sur leur tablette
    pot = lambda n: rv([(0, 34), (109, 34), (111.5, 31.5), (111.5, 0)], n, "silicone_bleu", fins=["silicone_bleu", "silicone_bleu", "plastique_noir"])
    p = seme(pot(22), [(s, Z_TAB - .2, l, HAUT) for s, l in CONDOS if l > 100]) + seme(pot(12), [(s, Z_TAB - .2, l, HAUT) for s, l in CONDOS if l < 100])
    z = Z_TAB + 114; p = p + somme([bo(334, 518, z, z + 3, l + d - 8, l + d + 8, CU) for l in (46, 121) for d in (-13, 13)]) + seme(vis(6, simple=True), [(s, z + 2.8, l + d, HAUT) for s, l in CONDOS for d in (-13, 13)])
    ajoute("INT_CONDENSATEURS", p, "Batterie de six condensateurs de filtrage 28 V, barrettes de cuivre et vis", (14, 6, 4), "[E]", ouvert=True, densite=.8)
    # selfs au plancher
    p = Piece(); C1, C2 = adouci([(-30, -52), (30, -52), (30, 52), (-30, 52)], 14, 45), adouci([(-15.5, -38), (15.5, -38), (15.5, 38), (-15.5, 38)], 9, 60); l = 92
    p = p + exl([(434, ZP + 14), (540, ZP + 14), (540, ZP + 126), (434, ZP + 126)], l - 30, l + 30, "gpu_transfo") + anneaux(C1, [(0, ZP + 36), (0, ZP + 106)], [CU], ax(487, 0, l, HAUT))
    p = p + exl([(318, ZP + 14), (422, ZP + 14), (422, ZP + 122), (318, ZP + 122)], l - 24, l + 24, "gpu_transfo") + somme([anneaux(C2, [(0, ZP + 32), (0, ZP + 104)], ["gpu_bobinage"], ax(s, 0, l, HAUT)) for s in (336, 370, 404)])
    p = p + somme([bo(s - 9, s + 9, ZP + .3, ZP + 14.5, l - 50, l + 62, TOLE) for s in (330, 410, 446, 528)])
    ajoute("INT_SELFS", p, "Selfs : lissage du 28 V (ruban de cuivre) et entrée triphasée", (12, 0, 3), "[R] ITW 1400, L1 et L2 [E] dimensions", densite=.5)


# ================================================================== 5. câbles de puissance vers l'avant
def cables():
    zg = Z_CAB; PLUS = [(S_B, ZR + 8.5, L_P + 30), (S_B - 1, ZR + 7, L_P + 62), (S_B - 5, ZR - 22, L_P + 100), (S_B - 9, 1090, L_P + 116), (S_B - 12, 960, L_P + 116), (S_B - 14, 862, L_P + 108), (S_B - 24, 812, L_P + 100), (S_B - 46, zg + 1, L_P + 97), (SA - 24, zg, L_P + 96)]
    MOINS = [(409, Z_N + 8.5, L_N + 34), (408, Z_N + 6, L_N + 58), (400, Z_N - 22, L_N + 88), (386, 985, L_N + 96), (368, 884, L_N + 92), (346, 822, L_N + 74), (320, zg + 2, L_N + 62), (SA - 24, zg, L_N + 60)]
    p = fil(PLUS, 8.6, 12, "gaine_noire", 20) + fil(MOINS, 8.6, 12, "gaine_noire", 20)
    for l, s in ((L_P + 96, 34.0), (L_N + 60, -34.0)): p = p + balaye(np.array([(SA - 22, zg, l), (200, zg + 6, l * .55 + s * .45), (108, zg + 2, s), (62, 780, s), (20, 736, s)]) * m, 8.6 * m, 6, "gaine_noire")
    for (s, z, l), t in (((S_B, ZR, L_P), 0), ((409, Z_N, L_N), 0)): p = p + bo(s - 11, s + 11, z + .2, z + 4.2, l - 12, l + 15, "tresse_metal") + rv([(0, 9.6), (24, 9.6), (24, 8)], 10, "tresse_metal", ax(s, z + 8.5, l + 12, GAUCHE))
    b, t = B.au_long(souple(np.array(PLUS) * m, .8), 2.6); p = p + rv([(0, 8.7), (0, 9.9), (26, 9.9), (26, 8.7)], 12, "rouge_vif", repere(b, t))      # manchons de repérage : rouge pour le plus, bleu pour le moins
    t0, t1 = B.au_long(souple(np.array(MOINS) * m, .8), 2.3); p = p + rv([(0, 8.7), (0, 9.9), (26, 9.9), (26, 8.7)], 12, "nylon_bleu", repere(t0, t1))
    ajoute("INT_CABLES_PUISSANCE", p, "Deux câbles de sortie 50 mm², des bornes 28 V à la bouche avant, manchons rouge et bleu", (13, 2, 9), "[E] section de la fiche", ouvert=True, densite=.7)


# ================================================================== 6. commande



def commande():
    q = lambda z: INC(z) - 26
    ajoute("INT_COFFRET", exl([(1064, 1000), (q(1000), 1000), (q(1330), 1330), (q(1330), 1350), (1064, 1350)], LD + .5, LP, TOLE), "Coffret de commande : sa face porte la carte, le rail et l'alimentation", (6, 5, -3), densite=.6)
    # carte de commande sur entretoises
    a, z, l = 1080.0, 1180.0, LP + 14; N, Bl = "plastique_noir", "plastique_blanc"; p = bo(a, a + 290, z, z + 150, LP + 12, l, "gpu_carte") + seme(vis(4, simple=True), [(a + x, z + y, l - .1) for x in (8, 282) for y in (8, 142)]) + bo(a + 2, a + 288, z + 2, z + 14, LP - .3, LP + 12.3, N) + bo(a + 2, a + 288, z + 136, z + 148, LP - .3, LP + 12.3, N)
    k = lambda x0, x1, y0, y1, h, f, c=0.0: bo(a + x0, a + x1, z + y0, z + y1, l - .3, l + h, f, c)
    p = p + k(20, 134, 4, 18, 15, "vert_vif") + k(156, 270, 4, 18, 15, "vert_vif") + k(24, 118, 132, 144, 13, N) + somme([k(24 + 24 * i, 43 + 24 * i, 98, 124, 17, Bl if i < 3 else "nylon_bleu") for i in range(5)])
    p = p + k(62, 94, 48, 80, 3, N) + k(104, 124, 56, 68, 3, N) + k(104, 124, 38, 50, 3, N) + k(28, 48, 60, 74, 3, N) + k(28, 48, 40, 52, 3, N) + k(140, 160, 44, 78, 3, N) + k(232, 270, 82, 116, 26, "jaune_vif", 2) + k(66, 90, 26, 32, 9, Bl)
    p = p + seme(rv([(0, 7), (20, 7), (21, 6), (21, 0)], 8, "silicone_bleu", fins=["silicone_bleu", "alu_brut", "alu_brut"]), [(a + x, z + y, l - .1) for x, y in ((186, 112), (204, 112), (186, 92), (204, 92))]) + somme([k(150 + 7 * i, 153 + 7 * i, 100, 112, 3, "gpu_isolant") for i in range(4)])
    C = [(a + 176, z + 40)] + [t for i in range(6) for t in ((a + 176 + 16 * i, z + 66), (a + 180 + 16 * i, z + 66), (a + 180 + 16 * i, z + 46), (a + 192 + 16 * i, z + 46))][:-2] + [(a + 260, z + 40)]; p = p + exl(C, l + 2, l + 27, "anodise_noir")
    for P in ([(34, 18), (34, 30), (52, 48), (62, 48)], [(48, 18), (48, 26), (66, 42), (66, 48)], [(82, 18), (82, 26)], [(96, 18), (96, 30), (104, 42)], [(112, 18), (112, 38)], [(124, 18), (130, 26), (130, 50), (124, 58)], [(34, 98), (34, 82), (62, 74)], [(58, 98), (70, 80)], [(82, 98), (82, 80)], [(106, 98), (90, 80)], [(130, 98), (130, 84), (112, 68)], [(140, 60), (124, 62)],
              [(168, 18), (168, 32), (176, 40)], [(196, 18), (196, 40)], [(224, 18), (224, 40)], [(252, 18), (252, 40)], [(160, 70), (170, 80), (186, 86)], [(204, 100), (222, 100), (232, 96)], [(186, 119), (186, 128), (160, 138), (118, 138)], [(10, 124), (10, 30), (20, 12)]): ligne([(a + x, z + y, l) for x, y in P], .035)
    ajoute("INT_CARTE", p, "Carte de commande : relais, processeur, condensateurs, transistors sur radiateur", (17, 7, -3), "[R] ITW 1400, A1 [E] dessin", ouvert=True, densite=1.3)
    p = somme([bo(a + 34 + 24 * i, a + 38 + 24 * i, z + 88, z + 92, l + .1, l + 3, f) for i, f in enumerate(("lumiere_verte", "lumiere_verte", "lumiere_ambre", "lumiere_verte"))]); ajoute("INT_CARTE_VOYANTS", p, "Petites diodes témoins de la carte", (17.5, 7, -3), atlas="L")
    # rail et appareillage
    r = LP; p = exs([(r + .3, ZD - 12), (r + 7, ZD - 12), (r + 7, ZD - 17.5), (r + 8, ZD - 17.5), (r + 8, ZD - 11), (r + 1.3, ZD - 11), (r + 1.3, ZD + 11), (r + 8, ZD + 11), (r + 8, ZD + 17.5), (r + 7, ZD + 17.5), (r + 7, ZD + 12), (r + .3, ZD + 12)], 1070, 1392, TOLE)
    prof = lambda h, h2, d1, d2: [(r + 2, ZD - h), (r + d1, ZD - h), (r + d1, ZD - h2), (r + d2, ZD - h2), (r + d2, ZD + h2), (r + d1, ZD + h2), (r + d1, ZD + h), (r + 2, ZD + h)]
    s = 1076.0
    for larg, coul in ((71.0, "rouge_vif"), (35.5, N), (35.5, N), (17.8, "nylon_bleu")):      # Q1 tétrapolaire, puis circuits auxiliaires
        p = p + exs(prof(41, 23, 46, 68), s, s + larg, Bl) + bo(s + 4, s + larg - 4, ZD + 2, ZD + 14, r + 67, r + 79, coul, 1.5)
        for i in range(1, round(larg / 17.7)): ligne([(s + larg * i / round(larg / 17.7), ZD + z_, r + 68) for z_ in (-22, 0, 22)], .04)
        s += larg + .6
    s += 6
    for i in range(2): p = p + exs(prof(36, 20, 30, 42), s, s + 27, N) + bo(s + 1.5, s + 25.5, ZD - 15, ZD + 15, r + 41, r + 70, "nylon_bleu" if i else "silicone_orange", 2); s += 28
    s += 8
    for n_, f in ((6, "gris_boitier"), (2, "nylon_bleu"), (2, "vert_vif")):
        w = 6.2 * n_; p = p + exs([(r + 2, ZD - 27), (r + 32, ZD - 27), (r + 46, ZD - 11), (r + 46, ZD + 11), (r + 32, ZD + 27), (r + 2, ZD + 27)], s, s + w - .4, f)
        for i in range(1, n_): ligne([(s + 6.2 * i, ZD + z_, r + 46) for z_ in (-10, 0, 10)], .03)
        s += w
    p = p + bo(s, s + 8, ZD - 22, ZD + 22, r + 2, r + 40, N, 1)
    # goulotte de câblage, alimentation 24 V
    z0 = Z_GOUL[0]; s1 = S_GOUL[1]; p = p + exs([(r + .3, z0), (r + 34, z0), (r + 34, z0 + 24), (r + .3, z0 + 24)], 1070, s1, "cadre_porte_gris") + bo(1069, s1 + 1, z0 - 1.2, z0 + 25.2, r + 33, r + 38, "cadre_porte_gris", 1.2)
    for i in range(1, int((s1 - 1074) / 10)): ligne([(1072 + 10 * i, z0 + 24, r + 3), (1072 + 10 * i, z0 + 24, r + 30)], .14); ligne([(1072 + 10 * i, z0, r + 3), (1072 + 10 * i, z0, r + 30)], .14)
    ajoute("INT_APPAREILLAGE", p, "Rail : disjoncteur général Q1, circuits auxiliaires, relais et borniers ; au-dessus, la goulotte fendue des fils", (18, 3, -3), "[R] ITW 1400, Q1 [E] dessin", densite=1)
    a0 = 1404.0; p = bo(a0, a0 + 108, 1226, 1334, r + .3, r + 44, "alu_brut", 1.5) + bo(a0 + 6, a0 + 102, 1212, 1227, r + .4, r + 30, N, 1) + seme(vis(4, simple=True), [(a0 + 18 + 24 * i, 1220, r + 29.8) for i in range(4)]) + bo(a0 + 82, a0 + 98, 1236, 1246, r + 43, r + 46, "vert_vif")
    for i in range(9): ligne([(a0 + 14 + 9 * i, z_, r + 44) for z_ in (1262, 1290, 1322)], .12)
    ajoute("INT_ALIM_24V", p, "Alimentation 24 V de la commande, capot ajouré", (18, 7, -4), "[R] ITW 1400, G1 [E] dessin", ouvert=True, densite=.8)
    # sous le coffret : filtre d'arrivée et résistance de décharge, vissés sur la cloison longitudinale
    l = LD; p = bo(1030, 1112, 736, 872, l - .3, l + 56, "alu_brut", 1.5) + bo(1036, 1106, 871.5, 884, l + 8, l + 44, N) + bo(1036, 1106, 724, 736.5, l + 8, l + 44, N) + bo(1044, 1098, 770, 830, l + 55.8, l + 56.8, "autocollant_blanc")
    p = p + seme(vis(5, simple=True), [(1048 + 15.3 * i, z_, l + 26, d) for i in range(4) for z_, d in ((883.8, HAUT),)])
    z_, l_ = 936.0, l + 34; p = p + rv([(0, 6), (0, 15), (150, 15), (150, 6)], 12, "anodise_brun", ax(1078, z_, l_, ARRIERE, HAUT)) + rv([(-9, 0), (-9, 5), (159, 5), (159, 0)], 6, INOX, ax(1078, z_, l_, ARRIERE, HAUT), seuil=20)
    p = p + somme([exs([(l + .2, z_ - 22), (l + 3, z_ - 22), (l + 3, z_ - 8), (l_ + 6, z_ - 8), (l_ + 6, z_ + 8), (l_ - 6, z_ + 8), (l_ - 6, z_ - 5), (l + .2, z_ - 5)], s, s + 2.5, INOX) for s in (1072.5, 1231)])
    ajoute("INT_FILTRE_RESISTANCE", p, "Filtre antiparasite de l'arrivée 400 V, et résistance de décharge des condensateurs sur ses deux pattes", (8, -1, -3), "[R] ITW 1400, R1 [E] dessin ; filtre ajouté", ouvert=True, densite=.6)


# ================================================================== 7. fils et faisceaux
def faisceaux():
    zc = 1318.0; r = LP
    p = fil([(1068, zc, 30), (1040, zc, 28), (1010, zc, 2), (980, zc, -24), (900, zc, -26), (800, zc - 5, -26), (720, zc, -26), (640, zc - 5, -26), (560, zc, -26), (430, zc - 5, -26), (SA + 18, zc, -26)], 9, 10, "tuyau_annele", 25)
    p = p + somme([bo(s - 8, s + 8, zc - 11, zc + 12, LD + .3, -15.5, "plastique_noir") for s in (400, 560, 720, 880)])
    ajoute("INT_FAISCEAU_PUPITRE", p, "Faisceau de commande sous gaine annelée, du coffret au pupitre, et ses colliers", (6, 9, 2), densite=.5)
    # arrivée 400 V : du presse-étoupe à la goulotte, quatre fils sur le disjoncteur ; dessous, trois phases peignées le long de la cornière du transformateur
    g = np.array(GLAND); w = np.r_[INC_N, 0]; zg = sum(Z_GOUL) / 2; p = fil([g + w * 22, g + w * 30, (S_GOUL[1] + 14, zg - 8, r + 19), (S_GOUL[1] - 4, zg, r + 19), (S_GOUL[1] - 16, zg, r + 19)], 9, 12, "gaine_noire", 20)
    Q1 = [1076 + 17.75 * (i + .5) for i in range(4)]; C4 = ("ruban_brun", "gaine_noire", "gris_boitier", "nylon_bleu")
    for s, c in zip(Q1, C4): p = p + fil([(s, Z_GOUL[0] + 3, r + 26), (s, Z_GOUL[0] - 7, r + 34), (s, ZD + 38, r + 30)], 2.8, 6, c, 45, False)
    zb = Z_YOKE + 10; lk = PHASES[0][1] + 20.5
    for i, (s, c, (t, l)) in enumerate(zip(Q1, C4, PHASES)):
        o = 7.4 * i; zk = Z_YOKE - 4 - o; L = [(992, zk, lk), (t + 40, zk, lk)] if i else []
        p = p + fil([(s, ZD - 39, r + 34), (s - 1, ZD - 54 - .7 * o, r + 37), (s - 12, ZD - 71 - o, r + 52), (1064 + .2 * o, ZD - 74 - o, 162), (1043, ZD - 58 - o, 180), (1029, ZD - 27 - o, 195), (1013, zk - 9, 205)] + L + [(t + 14, zk + 1, lk), (t + 2, zk + 9 + .6 * o, lk - 1), (t, zb + 5, lk - 5), (t, zb + 5, l + 13)], 3.3, 6, c, 26, False) + bo(t - 5, t + 5, zb + 2.3, zb + 4.2, l - 6, l + 16, "nickel")
    p = p + somme([bo(s, s + 5, Z_YOKE - 23.4, Z_YOKE - 4 - 7.4 * k + 4.6, lk - 4.6, lk + 4.6, "plastique_noir") for s, k in ((936, 1), (860, 1), (760, 2))])
    q = lambda z, n, l: (*(np.array([INC(z), z]) + INC_N * n), l); p = p + fil([(1387, Z_GOUL[0] + 2, r + 26), (1390, 1126, r + 35), (1391, 1092, r + 43), (1385, 1052, r + 49), q(1023, 11, 142), q(1009, 8.5, 142)], 2.6, 4, "vert_vif", 14, False)      # terre
    ajoute("INT_FILS_400V", p, "Arrivée 400 V sur le disjoncteur, terre sur sa barrette, et trois phases vers le primaire du transformateur", (19, 4, -2), "[R] réseau 3 x 400 V + N + T [E] trajets", ouvert=True)
    p = Piece(); C = ("silicone_bleu", "rouge_vif", "gaine_noire", "cable_blanc", "silicone_bleu", "rouge_vif"); z0, z1 = Z_GOUL
    for i in range(5):
        for s, c in ((1108 + 20 * i, C[i]), (1244 + 20 * i, C[(i * 5 + 1) % 6])): p = p + fil([(s, z1 - 2, r + 26), (s + 1, z1 + 8, r + 34), (s + 2, z1 + 19, r + 31)], 1.6, 4, c, 50, False)
    for i, s in enumerate((1156, 1174, 1192, 1210, 1232, 1246, 1262, 1276)): p = p + fil([(s, z0 + 2, r + 24), (s, z0 - 6, r + 32), (s, ZD + (39 if s < 1220 else 34), r + 28)], 1.6, 4, C[(i * 2) % 6], 50, False)
    p = p + fil([(S_GOUL[1] - 12, z1 - 3, r + 22), (S_GOUL[1] - 6, z1 + 14, r + 30), (1424, z1 + 26, r + 32), (1438, 1202, r + 30), (1440, 1216, r + 28)], 2.4, 6, "gaine_noire", 22, False)
    for i, s in enumerate((350, 396)):                                            # bobine du contacteur : sous lui, devant la plaque isolante, puis le long de la cloison avant jusqu'au presse-étoupe
        p = p + fil([(s, 1111, 138), (s - 2, 1106, 148), (s - 6, 1094, 147), (s - 10, 1088 - 3 * i, 130), (s - 13, 1087 - 3 * i, 82), (s - 26, 1087 - 3 * i, 67)] + ([(326, 1084, 66)] if i else []) + [(303 + 4 * i, 1102, 62), (300 + 5 * i, 1180, 42), (299 + 5 * i, 1290, 0), (299 + 5 * i, zc - 6, -20)], 1.6, 4, C[i], 30, False)
    ajoute("INT_FILS_COMMANDE", p, "Fils de commande entre la goulotte, la carte, les relais et le contacteur", (18, 6, -2), ouvert=True, niv=1)


# ================================================================== 8. ventilation
def ventilation():
    V = K.VENT; s, z = V["s"], V["z"]; O = G.GRILLE_OUV; b = 24.0; N, FO = "gpu_fond", "gpu_grille"
    bas, h0 = Z(O[4][1]) - 4, z - 168                                             # platine : rectangle autour du ventilateur, et jambe le long de l'ouverture en L
    pg, pd = (O[0][0] - O[5][0]) / (Z(O[0][1]) - Z(O[5][1])), (O[3][0] - O[4][0]) / (Z(O[3][1]) - Z(O[4][1])); g = lambda t: O[5][0] - b - 8 + pg * (t - Z(O[5][1])); d = lambda t: O[4][0] + b + 8 + pd * (t - Z(O[4][1]))
    C = [(g(bas), bas), (d(bas), bas), (d(h0), h0), (O[1][0] + b, h0), (O[1][0] + b, z + 166), (g(z + 166) - 6, z + 166)]
    for cote, sg in (("G", 1), ("D", -1)):
        l = V["lat"]; M = np.diag([1, 1, sg, 1.0]); mot = "gauche" if sg > 0 else "droit"; e = lambda x, y=0, w=0: (x * sg, y, w)
        q = exl(B.rentre(C, -1), l - 3, l, N, [[(s + x, z + y) for x, y in tour_complet(131, 32)]]) + exl(B.rentre(C, -2), l - 1.5, LG - 1, N, [C])      # platine, et retours vers le flanc
        q = q + rv([(-.5, 138), (4, 135.5), (1, 127.5), (-46, 127.5)], 36, FO, ax(s, z, l))
        ajoute("INT_VENTIL_PLATINE_" + cote, q.T(M), "Platine noire et virole du ventilateur %s : elle ferme toute la vue derrière la grille en L" % mot, e(5, 0, -4), "[M] tracé de la grille [E] forme", densite=.3, ouvert=True)
        # grille de doigt : moyeu porte-moteur, deux anneaux, quatre bras
        q = rv([(16, 0), (16, 41), (20, 39.5), (20, 0)], 18, FO, ax(s, z, l)) + somme([rv([(18.5 + 2.2 * math.sin(2 * PI * i / 3), R + 2.2 * math.cos(2 * PI * i / 3)) for i in range(3)], n_, FO, ax(s, z, l), ferme=True, seuil=70) for R, n_ in ((70, 16), (103, 22))])
        for a in (45, 135, 225, 315):
            u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); X = [np.r_[np.array([s, z]) + u * R, l + h] for R, h in ((36, 18), (112, 16), (139, 9), (151, 2))]; q = q + balaye(np.array(X) * m, 2.6 * m, 4, FO, bouts=False)
        ajoute("INT_VENTIL_GRILLE_" + cote, q.T(M), "Grille de protection et porte-moteur du ventilateur %s" % mot, e(12, 0, -4), ouvert=True, densite=.5)
        # rotor : moteur à rotor extérieur et sept pales ; il tourne vers le haut du côté arrière (mouv_gpu_interieur.py), le bord d'attaque est donc le plus enfoncé : l'air entre par la grille arrière filtrée et sort par les grilles en L
        q = rv([(-44, 0), (-44, 48), (-40, 52), (6, 52), (11, 47), (13, 0)], 20, "anodise_noir", ax(s, z, l)); nb = 7
        for i in range(nb):
            A, N_ = [], []
            for t in (0, .5, 1):
                R = 50 + 72 * t; a0 = 2 * PI * i / nb + .55 * t ** 1.5; w = .62 - .02 * t; hh = 36 - 13 * t; u = []
                for v in (0, .5, 1): u.append((R * math.cos(a0 + w * v), R * math.sin(a0 + w * v), -18 - hh * (v - .5) - 3.0 * math.sin(PI * v)))
                A.append([(s + x, z + y, l + h + 1.0) for x, y, h in u]); N_.append([(s + x, z + y, l + h - 1.0) for x, y, h in u])
            q = q + nappe(np.array(A) * m, np.array(N_) * m, "gris_boitier")
        ajoute("VENTILO_" + cote, q.T(M), "Rotor du ventilateur %s : moteur à rotor extérieur, sept pales" % mot, e(9, 0, -4), "[R] ITW 1400, M1 et M2 [E] Ø 250", os_="VENTILO_" + cote, ouvert=True, densite=.5)
    # plénum commun : gaine noire entre les deux ventilateurs, cloisonnée au milieu
    h = 152.0; l = V["lat"] - 48; q = exl([(s - h - 3, z - h - 3), (s + h + 3, z - h - 3), (s + h + 3, z + h + 3), (s - h - 3, z + h + 3)], -l, l, N, [[(s - h, z - h), (s + h, z - h), (s + h, z + h), (s - h, z + h)]]) + bo(s - h - 1, s + h + 1, z - h - 1, z + h + 1, -1.5, 1.5, N)
    ajoute("INT_PLENUM", q, "Gaine d'air noire entre les deux ventilateurs, cloisonnée au milieu", (0, 6, -6), densite=.2)
    # filtre plissé derrière la grille arrière
    a, c = Z(G.GRILLE_AR["h"][0]) - 14, Z(G.GRILLE_AR["h"][1]) + 2; L_ = G.GRILLE_AR["lat"] + 14; s1 = 1988.0; n_ = 24; q = bo(s1 - 34, s1 - 30, a, c, -L_, L_, N) + somme([bo(s1 - 31, s1, a + .6, c - .6, x, x + 14, N) for x in (-L_ + .6, L_ - 14.6)]) + somme([bo(s1 - 31, s1 - .5, y, y + 14, -L_ + 1.5, L_ - 1.5, N) for y in (a + 1.2, c - 15.2)])
    P = [(-L_ + 8 + (2 * L_ - 16) * i / (2 * n_), s1 - (6 if i % 2 else 26)) for i in range(2 * n_ + 1)]; q = q + exz([(x, y) for y, x in P] + [(s1 - 32, L_ - 8), (s1 - 32, -L_ + 8)], a + 4, c - 4, "garniture_noire")
    ajoute("INT_FILTRE_AR", q, "Filtre plissé noir derrière la grille arrière : on ne voit pas à travers", (0, 0, -8), "[M] ouverture de la grille arrière [E] filtre", densite=.35)


def nappe(A, N, fin):
    """pale : plaque entre deux grilles de points (n, m, 3), ouverte au pied (première ligne), qui est noyé dans le moyeu"""
    n, k = A.shape[:2]; F, U = [], []; o = n * k; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2).mean(0))]
    for i in range(n - 1):
        for j in range(k - 1): q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; F.append(tuple(a * k + b for a, b in q)); U.append([(u[a], v[b]) for a, b in q]); F.append(tuple(o + a * k + b for a, b in q[::-1])); U.append([(-u[a] - 20, v[b]) for a, b in q[::-1]])
    L = [(i, k - 1) for i in range(n)] + [(n - 1, j) for j in range(k - 2, -1, -1)] + [(i, 0) for i in range(n - 2, -1, -1)]; w = 0.0
    for (a, b), (c, d) in zip(L, L[1:]): e = float(np.linalg.norm(A[a, b] - A[c, d])); h = float(np.linalg.norm(A[a, b] - N[a, b])); F.append((c * k + d, o + c * k + d, o + a * k + b, a * k + b)); U.append([(40 + w + e, 0), (40 + w + e, h), (40 + w, h), (40 + w, 0)]); w += e
    return Piece().ajoute(np.concatenate([A.reshape(-1, 3), N.reshape(-1, 3)]), F, U, fin)


# ================================================================== 9. vérin à gaz de la porte
DOUBLURE = 347.0                                                                  # face intérieure de la doublure de la porte (module caisse), au droit de la ferrure


def verin():
    s = K.VERIN["s"]; (z0, l0), (z1, l1) = K.VERIN["fixe"], K.VERIN["porte"]; a, b = np.array([s, z0, l0]), np.array([s, z1, l1]); L = float(np.linalg.norm(b - a)); u = (b - a) / L; M = repere(a * m, u, ARRIERE); W = repere(b * m, -u, ARRIERE)
    boule = lambda M_: rv([(-8, 0), (-8, 6), (-4, 8.5), (5, 8.5), (12, 6.5), (24, 6.0)], 12, "plastique_noir", M_)
    p = boule(M) + rv([(22, 0), (22, 8), (25, 11), (L - 62, 11), (L - 58, 9.5), (L - 58, 0)], 16, "peinture_noire", M, fins=["peinture_noire"] * 4 + ["acier_nu"])
    ajoute("VERIN_CORPS", p, "Vérin à gaz de la porte : corps, rotule sur le caisson", (14, -2, 0), "[E] 340 mm fermé, 532 mm ouvert, course 193 mm", os_="VERIN_CORPS", densite=.9, ouvert=True)
    p = boule(W) + rv([(20, 0), (20, 5), (L - 62 - 30 + 0, 5), (L - 62 - 30, 0)], 12, "chrome", W)
    ajoute("VERIN_TIGE", p, "Tige chromée du vérin : elle sort du corps quand la porte se lève", (14, 4, 0), "[E]", os_="VERIN_TIGE", densite=.9, ouvert=True)
    pion = lambda h: rv([(0, 6.5), (h - 8, 5), (h - 4, 3.4), (h, 5.2), (h + 6, 3), (h + 6, 0)], 8, INOX)
    c = CAP_L; p = bo(s - 17, s + 17, z0 - 26, z0 + 26, c - .3, c + 4, TOLE, 1.5) + bo(s - 11, s + 11, z0 - 12, z0 + 12, c + 3.5, l0 - 9, TOLE, 2) + pion(9).T(ax(s, z0, l0 - 9.2)) + seme(vis(6), [(s, z0 + d, c + 3.8) for d in (-19, 19)])
    ajoute("VERIN_FERRURE_CAISSE", p, "Ferrure basse du vérin, vissée sur le capot", (12, -3, 0), ouvert=True)
    c = DOUBLURE; p = bo(s - 20, s + 20, z1 - 24, z1 + 24, c - 4, c + .4, TOLE, 1.5) + pion(c - 3.8 - l1).T(ax(s, z1, c - 3.8, DROITE, HAUT)) + seme(vis(6), [(s + x, z1 + x * 17 / 13, c - 3.8, DROITE) for x in (-13, 13)])
    ajoute("VERIN_FERRURE_PORTE", p, "Ferrure haute du vérin, vissée sur la doublure de la porte", (16, 5, 0), os_="PORTE", ouvert=True)


def pieces():
    for L in (PIECES, BOULONS, LIGNES, FEUX): L.clear()
    for f in (caisson, transformateur, redresseur, sortie, cables, commande, faisceaux, ventilation, verin): f()
    return PIECES
