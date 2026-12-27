# -*- coding: utf-8 -*-
"""Puits du train avant : caisson matelasse derriere la cloison pare-feu, cadre, bourrelet, gaine orange, passe-cloison, et morceau de ventre autour de l'ouverture.

Tout est FIXE et en repere H (x vers la gauche de l'avion, y vers le haut, a vers le nez), atlas S.
Sources : [P] photo officielle du TBM 960 (paroi arriere, tuyau vertical, passe-cloison) ; [V] video d'un TBM 900 : image a 410 s calee sur la jambe et l'arbre des trappes
(plafond, bourrelet, gaine, tuyaux d'angle), images a 187 et 190 s calees sur le bord arriere des portes (paroi droite, joint lace, mastic, coin arriere), image a 182 s (ventre gauche) ;
[E] estime. Les deux groupes d'images de la video ne tombent pas d'accord entre eux avec les cotes communes : ecart de 3,6 a 4,3 in en a sur la paroi droite.
Les cotes des elements cales sur la video portent sur un TBM 900 ; le puits du 960 est suppose identique la ou la photo officielle ne montre rien.

Reperes locaux (z vers l'interieur du puits, y = v, hauteur w au-dessus de la face interieure de la tole) :
  MPD paroi droite : u = -a, v = y        MPL plafond : u = -a, v = x        MAR paroi arriere : u = x, v = y (a peu pres)        MAV face arriere du panneau avant : u = -x, v = y"""
import math
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from geo import *
from formes import *
import cotes_train as K
from pieces_alentour import loft
from peau_ventre import y_peau, normale_peau, point_peau

KAKI, GRIS, BLANC, NOIR, VENTRE = "soute_kaki", "soute_gris", "soute_blanc", "interieur_noir", "ventre_noir"
CAOUT, MASTIC, FLEX, CADM, VISS = "caoutchouc_noir", "mastic_noir", "flexible_noir", "cadmium_jaune", "visserie"
XI, EP = K.DEMI_SOUTE + .04, .10                    # face interieure des toles laterales, epaisseur ; les matelas ramenent la face vue a |x| 7,40 et moins
A_AV, A_PAN = -75.02, -75.08                        # bord avant du caisson, face arriere du panneau avant (la cloison finit a -74,91)
CADRES = (-77.2, -82.85, -88.6)                     # raidisseurs exterieurs [E]
A_LACE = -86.95                                     # joint lace [V]
SYM = np.diag([-1.0, 1, 1, 1])
# profil du plafond (a, y), de l'avant vers l'arriere : plis transversaux a -76,8 et -79,8 [V], pan coupe arriere de K.CAISSON
PLAFOND = [(-75.02, -10.26), (-76.70, -9.115), (-76.93, -9.03), (-79.68, -8.91), (-79.95, -8.90), (-90.28, -8.90), (-90.52, -8.99), (-92.00, -10.31), (-92.13, -10.52), (-92.125, -10.80)]
_t = norme((0, -15.2, .15))                         # descente de la paroi arriere
MPD = repere((-XI, 0, 0), (1, 0, 0), (0, 0, -1))
MPL = repere((0, -8.9, 0), (0, -1, 0), (0, 0, -1))
MAR = repere((0, -10.4, -92.1), (0, .15 / 15.2, 1), (1, 0, 0))
MAV = repere((0, 0, A_PAN), (0, 0, -1), (-1, 0, 0))
v_ = lambda *a: np.array(a, float)


def y_plaf(a): return float(np.interp(a, [p[0] for p in PLAFOND[:8]][::-1], [p[1] for p in PLAFOND[:8]][::-1]))
def var(y): return (y + 10.4) / MAR[1, 1]            # ordonnee locale de la paroi arriere
def sol(x, a, d=.05): return y_peau(x, a) + d        # d = .10 : dessus de la tole du ventre


# ================================================================== outils de maillage
def _perim(n, m): return [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]


def nappe(P, e, fin, dos=None):
    """Tole galbee : P (n, m, 3), grille de la face vue (normale = dP/di ^ dP/dj), epaisseur e derriere elle, quatre bords fermes."""
    P = np.asarray(P, float); n, m = P.shape[:2]; N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True); V = np.vstack([P.reshape(-1, 3), (P - e * N).reshape(-1, 3)])
    I = lambda i, j, k=0: k * n * m + i * m + j; lu = longueur(P[:, m // 2]); lv = longueur(P[n // 2]); F, UV, M = [], [], []
    for i in range(n - 1):
        for j in range(m - 1):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); F += [tuple(I(a, b) for a, b in q), tuple(I(a, b, 1) for a, b in q[::-1])]; UV += [[(lu[a], lv[b]) for a, b in q], [(-lu[a] - 60, lv[b]) for a, b in q[::-1]]]; M += [fin, dos or fin]
    B = _perim(n, m); s = 0.0
    for k in range(len(B)):
        a, b = B[k], B[(k + 1) % len(B)]; l = float(np.linalg.norm(P[a] - P[b])); s0 = s % 9.0 + 300 * (1 + int(s // 9.0)); F.append((I(*a), I(*a, 1), I(*b, 1), I(*b))); UV.append([(s0, 0), (s0, e), (s0 + l, e), (s0 + l, 0)]); M.append(fin); s += l
    return Piece().ajoute(V, F, UV, M)


def coussin(U, V, haut, fin=KAKI, base=-.03):
    """Matelas pose sur un plan (repere local) : U (n, m) et V (n, m) coordonnees, haut (n, m) hauteur ; dessous plat ferme par une seule face."""
    n, m = U.shape; B = _perim(n, m); W = np.vstack([np.stack([U, V, haut], -1).reshape(-1, 3), [(U[b], V[b], base) for b in B]]); I = lambda i, j: i * m + j; o = n * m; F, UV = [], []; s = 0.0
    for i in range(n - 1):
        for j in range(m - 1): q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); F.append(tuple(I(*a) for a in q)); UV.append([(U[a], V[a]) for a in q])
    for k in range(len(B)):
        k1 = (k + 1) % len(B); a, b = B[k], B[k1]; l = math.dist((U[a], V[a]), (U[b], V[b])); s0 = s % 9.0 + 300 * (1 + int(s // 9.0)); h = haut[a] - base; F.append((I(*a), o + k, o + k1, I(*b))); UV.append([(s0, h), (s0, 0), (s0 + l, 0), (s0 + l, h)]); s += l
    F.append(tuple(o + k for k in range(len(B)))[::-1]); UV.append([(-U[b] - 500, V[b]) for b in B][::-1]); return Piece().ajoute(W, F, UV, fin)


BORD = np.array([0, .035, .13, .32, .5, .68, .87, .965, 1.0])      # rangs serres pres des bords : aretes rondes des matelas


def gonfle_(s, H, e=.045):
    """Hauteur d'un matelas pique sur ses quatre bords ; s = (s, t) dans 0..1"""
    f = lambda x: 1 - np.abs(2 * x - 1) ** 5; return e + H * f(s[0]) * f(s[1])


def anneaux(S, fins, bouts=(True, True), lg=9.5):
    """Suite de contours fermes de meme nombre de points ; fins : une finition, ou une par intervalle."""
    p = loft(S, "x", bouts, lg); n = len(S[0]); f = [fins] * (len(S) - 1) if isinstance(fins, str) else list(fins); p.m = [q for q in f for _ in range(n)] + ([f[0]] if bouts[0] else []) + ([f[-1]] if bouts[1] else []); return p


def rond(c, t, r, n, x=(1, 0, 0)):
    """Cercle (ou ovale si r est un couple) de centre c, normal a t."""
    t = norme(t); x = norme(v_(*x) - (v_(*x) @ t) * t); y = np.cross(t, x); rx, ry = r if hasattr(r, "__len__") else (r, r); return [v_(*c) + rx * math.cos(2 * math.pi * i / n) * x + ry * math.sin(2 * math.pi * i / n) * y for i in range(n)]


def trouee(G, face, e, fins, trou=None, uv=0.0):
    """Peau posee sur le ventre : G (n, m, 2) grille (x, a), face(x, a, d) -> point, epaisseur e vers l'interieur, trou = (x, a, r, k segments) : le bloc de cases touche est remplace par un anneau de triangles.
    Rend V, F, UV, M et les boucles de bord (dehors, dedans) du pourtour ; le pourtour reste ouvert."""
    n, m = G.shape[:2]; I = lambda i, j, k=0: k * n * m + i * m + j; X = [tuple(q) for q in G.reshape(-1, 2)]; V = [face(x, a, 0.0) for x, a in X] + [face(x, a, -e) for x, a in X]; F, UV, M = [], [], []; vide = set()
    if trou:
        cx, ca, r, k = trou; T = [(i, j) for i in range(n - 1) for j in range(m - 1) if _touche([G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]], (cx, ca), r + .06)]
        i0, i1, j0, j1 = min(t[0] for t in T), max(t[0] for t in T) + 1, min(t[1] for t in T), max(t[1] for t in T) + 1; vide = {(i, j) for i in range(i0, i1) for j in range(j0, j1)}
        L = [(i, j0) for i in range(i0, i1)] + [(i1, j) for j in range(j0, j1)] + [(i, j1) for i in range(i1, i0, -1)] + [(i0, j) for j in range(j1, j0, -1)]; C = [(cx + r * math.cos(2 * math.pi * t / k), ca + r * math.sin(2 * math.pi * t / k)) for t in range(k)]
        o = len(V); V += [face(x, a, 0.0) for x, a in C] + [face(x, a, -e) for x, a in C]; D = [tuple(G[q]) for q in L] + C; J0 = [I(*q) for q in L] + [o + t for t in range(k)]; J1 = [I(*q, 1) for q in L] + [o + k + t for t in range(k)]
        for t in tessellate_polygon([[Vector((*q, 0)) for q in D[:len(L)]], [Vector((*q, 0)) for q in D[len(L):]]]):
            F += [tuple(J0[a] for a in t), tuple(J1[a] for a in t)[::-1]]; UV += [[(D[a][0] + uv, D[a][1]) for a in t], [(-D[a][0] - 60 + uv, D[a][1]) for a in t][::-1]]; M += [fins[0], fins[1]]
        for t in range(k): b = (t + 1) % k; F.append((o + t, o + b, o + k + b, o + k + t)); s = 2 * math.pi * r / k; UV.append([(900 + uv + s * t, 0), (900 + uv + s * t + s, 0), (900 + uv + s * t + s, e), (900 + uv + s * t, e)]); M.append(fins[0])
    for i in range(n - 1):
        for j in range(m - 1):
            if (i, j) in vide: continue
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); F += [tuple(I(*a) for a in q), tuple(I(*a, 1) for a in q[::-1])]; UV += [[(G[a][0] + uv, G[a][1]) for a in q], [(-G[a][0] - 60 + uv, G[a][1]) for a in q[::-1]]]; M += [fins[0], fins[1]]
    return V, F, UV, M, I


def _touche(Q, c, r):
    """Le quadrilatere Q (points 2D) touche-t-il le disque de centre c et de rayon r ?"""
    Q = [np.asarray(q, float) for q in Q]; c = np.asarray(c, float); s = 0
    for k in range(4):
        a, b = Q[k], Q[(k + 1) % 4]; d = b - a; t = np.clip((c - a) @ d / max(d @ d, 1e-9), 0, 1)
        if np.linalg.norm(a + t * d - c) < r: return True
        z = d[0] * (c - a)[1] - d[1] * (c - a)[0]; s += 1 if z > 0 else -1
    return abs(s) == 4


# ================================================================== petite visserie, fermee dessous
def rivet(r=.085, h=.035, fin=KAKI, n=8): return revolution([(-.02, 0), (-.02, r), (h, 0)], n, fin, seuil=20)


def vis_croix(r=.17, h=.035, fin="acier_nu", n=10, fond=NOIR):
    """Vis a tete fraisee legerement saillante, empreinte cruciforme marquee en noir dans le meme maillage."""
    w, l = .15 * r, .60 * r; C = [(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)]; R = cercle(0, 0, r * .93, n, 360 / n / 2, 360 + 360 / n / 2)[:n]; B = cercle(0, 0, r, n, 360 / n / 2, 360 + 360 / n / 2)[:n]
    V = [(x, y, h) for x, y in R] + [(x, y, h) for x, y in C] + [(x, y, -.03) for x, y in B]; D = R + C; F, UV, M = [], [], []
    for t in tessellate_polygon([[Vector((*q, 0)) for q in R], [Vector((*q, 0)) for q in C]]): F.append(tuple(t)); UV.append([D[a] for a in t]); M.append(fin)
    F.append(tuple(n + i for i in range(12))); UV.append([(x + 2 * r, y) for x, y in C]); M.append(fond); s = 2 * math.pi * r / n
    for i in range(n): j = (i + 1) % n; F.append((n + 12 + i, n + 12 + j, j, i)); UV.append([(i * s + 3, 0), (i * s + s + 3, 0), (i * s + s + 3, h + .03), (i * s + 3, h + .03)]); M.append(fin)
    F.append(tuple(n + 12 + i for i in range(n))[::-1]); UV.append([(x - 3 * r, y) for x, y in B][::-1]); M.append(fin); return Piece().ajoute(V, F, UV, M)


def boulon(plat, h=None, fin=VISS, rond=1.25, e=.05):
    """Tete six pans sur rondelle."""
    h = h or plat * .55; p = six_pans(plat, h, fin=fin, z0=e - .01); return p + revolution([(-.02, 0), (-.02, plat * rond * .56), (e * .7, plat * rond * .56), (e, plat * rond * .53), (e, 0)], 14, fin) if rond else p


def sur_peau(x, a, d=0.0): return repere(point_peau(x, a, d), normale_peau(x, a), (0, 0, 1))


# ================================================================== caisson
A_BAS = np.array([-75.06, -76.5, -78.2, -79.9, -81.9, -84.0, -86.2, -88.2, -90.2, -92.15])


def fente(): return enveloppe([(77.70 + .40, -18.00, .40), (77.70 + .40, -21.65, .40)], 16)      # paroi droite, repere MPD [V]


def paroi(c):
    """Tole laterale plate et panneau avant (repere MPD), plus les deux matelas ; c = -1 : paroi droite, avec sa fente [V] ; c = 1 : la gauche, meme construction sans fente [E]."""
    haut = [(75.02, y_plaf(-75.02) + .05), (76.8, y_plaf(-76.8) + .05), (79.8, -8.85), (90.44, -8.85), (92.15, -10.36)]; bas = [(-a, sol(XI, a)) for a in A_BAS][::-1]; T = [fente()] if c < 0 else []
    p = extrusion(haut + bas, -EP, 0, [rentre(t, -.045) for t in T], KAKI)
    av = [(75.10, y_plaf(-75.1) - .30), (76.8, y_plaf(-76.8) - .32), (79.02, -9.25)] + [(79.02, sol(XI, -79.02, .16)), (77.3, sol(XI, -77.3, .16)), (75.10, sol(XI, -75.1, .16))]; p = p + bloc(av, -.03, .08, .025, KAKI, trous=T)
    if c < 0:                                        # la fente ouvre sur une gaine sombre
        t = fente(); p = p + extrusion(rentre(t, -.16), -.62, -.06, [rentre(t, -.03)], NOIR) + extrusion(rentre(t, -.10), -.68, -.56, fin=NOIR)
    for a0, a1, H, nu, nv in ((-79.08, -86.62, .075, 9, 9), (-87.28, -91.98, .055, 7, 9)):
        s = BORD if nu == 9 else np.array([0, .05, .2, .5, .8, .95, 1.0]); S, T_ = np.meshgrid(s, BORD, indexing="ij"); U = -a0 + (a0 - a1) * S; h1 = np.array([[y_plaf(-u) - .30 if -u > -90.3 else y_plaf(-u) - .42 for u in r] for r in U]); h0 = np.array([[sol(XI, -u, .16) for u in r] for r in U])
        W = gonfle_((S, T_), H) + .012 * np.sin(2.3 * U + 1.1 * T_ * 9) * np.sin(math.pi * S) * np.sin(math.pi * T_); p = p + coussin(U, h1 + (h0 - h1) * (1 - T_), W)
    p = p.T(MPD); return p if c < 0 else p.T(SYM)


def plafond():
    """Tole pliee du plafond et du pan coupe arriere ; chaque travee, matelassee, descend un peu entre ses plis."""
    A = [(-75.02, 0), (-75.5, .6), (-76.2, .6), (-76.70, 0), (-76.93, 0), (-77.6, .8), (-78.4, 1), (-79.1, .8), (-79.68, 0), (-79.95, 0), (-80.7, .8), (-81.9, 1), (-83.6, 1), (-85.3, 1), (-86.25, .7), (-86.62, 0), (-87.28, 0), (-87.7, .7), (-88.7, 1), (-89.6, .7), (-90.28, 0), (-90.52, 0), (-91.2, .6), (-92.00, 0), (-92.13, 0), (-92.125, 0)]
    X = np.array([-7.49, -7.0, -5.6, -3.2, 0, 3.2, 5.6, 7.0, 7.49]); g = 1 - np.abs(X / 7.49) ** 6; P = np.zeros((len(A), len(X), 3))
    for i, (a, b) in enumerate(A):
        y = PLAFOND[-1][1] if i == len(A) - 1 else PLAFOND[-2][1] if i == len(A) - 2 else y_plaf(a)
        for j, x in enumerate(X): P[i, j] = (x, y - .065 * b * g[j] * (1 + .25 * math.sin(1.7 * x + a)), a)
    return nappe(P, EP, KAKI)


Y_JOINT = lambda x: float(np.interp(x, [-7.5, -5.6, -3.54, -2.6, -1.82, -1.0, .11, 2.2, 7.5], [-19.30, -19.18, -19.14, -19.45, -19.74, -19.52, -19.28, -19.36, -19.30]))      # bord bas ondule du matelas arriere [P]
PASSE = [(-4.40, -23.0, 1.0), (-4.95, -23.0, .90)]  # membrane du passe-cloison : couvre aussi le deplacement lateral du tube au braquage (jusqu'a x -5,09)


def paroi_arriere():
    """Tole inclinee, matelas du haut a bord bas ondule qui bâille en trois endroits [P], tole de renfort en L autour du passe-cloison [P]."""
    X = np.linspace(-XI - .05, XI + .05, 9); trou = [(x, var(y)) for x, y in enveloppe([(a, b, r - .16) for a, b, r in PASSE], 24)]; fond = [(x, var(sol(x, -91.98))) for x in X[::-1]]
    p = extrusion([(X[0], var(-10.40)), (X[-1], var(-10.40))][::-1] + [(x, v) for x, v in fond[::-1]], -EP, 0, [trou], KAKI)
    xs = np.array([-7.40, -7.0, -5.6, -4.5, -3.54, -2.7, -1.82, -.95, .11, 1.3, 3.2, 5.4, 7.0, 7.40]); t = np.array([0, .03, .11, .3, .55, .8, .94, 1.0]); S, T_ = np.meshgrid((xs + 7.4) / 14.8, t, indexing="ij"); U = np.repeat(xs[:, None], len(t), 1); B = np.array([[Y_JOINT(x)] * len(t) for x in xs])
    W = gonfle_((S, T_), .07, .06); leve = np.exp(-((U + 3.54) / .42) ** 2) + .8 * np.exp(-((U + 1.82) / .32) ** 2) + np.exp(-((U - .11) / .42) ** 2); W += .10 * leve * np.exp(-(T_ / .05) ** 2)
    p = p + coussin(U, np.vectorize(var)(B + (-10.42 - B) * T_), W)
    for x, w, h in ((-3.54, .46, .15), (-1.82, .36, .11), (.11, .47, .15)): p = p + bloc([(x + w * math.cos(a) , var(Y_JOINT(x) - .02) + h * math.sin(a) * (1 if math.sin(a) < 0 else .6)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], -.02, .055, .02, NOIR)
    L = [(-6.62, var(-20.15)), (-3.72, var(-20.15)), (-3.52, var(-20.32)), (-2.52, var(-24.42)), (7.30, var(-24.42)), (7.30, var(sol(7.3, -91.95, .13))), (3.5, var(sol(3.5, -91.95, .13))), (0, var(sol(0, -91.95, .13))), (-3.5, var(sol(3.5, -91.95, .13))), (-6.62, var(sol(6.62, -91.95, .13)))]
    return (p + bloc(adouci(L, [.15, .15, .15, .25, .1, .05, 0, 0, 0, .05]), -.02, .055, .02, KAKI, trous=[trou])).T(MAR)


def cornieres():
    """Cornieres rivees aux angles : plafond et parois, parois et fond ; conge interieur."""
    q = [(-.03, -.03), (.92, -.03), (.92, .045), (.34, .050), (.20, .075), (.115, .125), (.065, .215), (.052, .36), (.047, .92), (-.03, .92)]; A = [a for a, _ in PLAFOND[:8]]; A.insert(5, -85.0); P = []
    for c in (1, -1):
        S = [[(c * (XI - .06 - p), y_plaf(a) - .065 * (0 if p < .5 else .12) - r, a) for p, r in q] for a in A]; P.append(anneaux(S if c < 0 else [s[::-1] for s in S], KAKI))
        S = [[(c * (XI - .055 - p), y, -92.1 + (y + 10.4) / -15.2 * .15 + .055 + r) for p, r in q] for y in (-10.62, -17.5, sol(7.0, -91.6, .16))]; P.append(anneaux(S if c > 0 else [s[::-1] for s in S], KAKI))
    return somme(P)


def raidisseurs():
    """Trois cadres en omega sur l'exterieur du caisson et une lisse sur chaque flanc [E] : plus bas que y -8,35 pour laisser la place au calculateur."""
    P = []; h = .42; om = [(-.75, -.02), (-.75, .05), (-.40, .05), (-.29, h - .03), (-.25, h), (.25, h), (.29, h - .03), (.40, .05), (.75, .05), (.75, -.02)]; xe = XI + EP
    for a in CADRES:
        ye = y_plaf(a) + EP / (1 if a < -77 and a > -90 else 1); yb = sol(xe, a, .14); w = .35
        pts = [((-xe, yb), (-1, 0)), ((-xe, ye - w), (-1, 0)), ((-xe, ye - .02), (-.75, .75)), ((-xe + .02, ye), (-.75, .75)), ((-xe + w, ye), (0, 1)), ((xe - w, ye), (0, 1)), ((xe - .02, ye), (.75, .75)), ((xe, ye - .02), (.75, .75)), ((xe, ye - w), (1, 0)), ((xe, yb), (1, 0))]
        P.append(anneaux([[(x + n[0] * z, y + n[1] * z, a + u) for u, z in om] for (x, y), n in pts], KAKI))
    for c in (1, -1):
        L = [(-.02, -.55), (.055, -.55), (.055, -.06), (.10, 0), (.42, .02), (.42, .075), (-.02, .075)]
        for a0, a1 in ((-78.05, -82.0), (-83.7, -87.75)): P.append(anneaux([[(c * (xe + p), -17.0 + q, a) for p, q in L] for a in (a0, a1)], KAKI))
    return somme(P)


# ================================================================== face avant du puits : panneau, cadre, bourrelet
def panneau_avant():
    """Tole kaki derriere la cloison, en U renverse : elle suit la decoupe de la cloison, sauf en haut ou le bord de la vraie ouverture descend a y -14,3 [V]."""
    s = lambda x: sol(x, -75.05); c = [(7.52, -8.80), (-7.52, -8.80), (-7.52, s(7.52)), (-6.64, s(6.64)), (-6.64, -22.58), (-6.12, -22.58), (-6.12, -17.28), (-4.52, -17.28), (-4.52, -14.30), (4.52, -14.30), (4.52, -22.58), (6.64, -22.58), (6.64, s(6.64)), (7.52, s(7.52))]
    p = extrusion(adouci(c, [0, 0, 0, 0, .06, .12, .12, .12, .30, .30, .12, .06, 0, 0]), A_PAN, A_PAN + .08, fin=KAKI)
    # lisere clair pince sur le bord superieur de l'ouverture [V]
    S = [[(x, y, a) for y, a in [(-14.52, -74.99), (-14.54, -75.02), (-14.54, -75.27), (-14.51, -75.31), (-14.12, -75.31), (-14.09, -75.28), (-14.09, -75.06), (-14.12, -74.96), (-14.50, -74.96)]] for x in (-4.42, -2.2, 0, 2.2, 4.42)]
    return p + anneaux(S, "mastic_creme")


def cadre():
    """Deux jambes blanches plates vissees de part et d'autre de l'ouverture [V], [E] pour le trace."""
    b = lambda x: sol(x, -75.15, .16)
    G = [(4.64, -14.62), (5.52, -14.62), (5.52, -21.55), (7.28, -21.55), (7.28, b(7.28)), (6.74, b(6.74)), (6.74, -22.46), (4.64, -22.46)]; D = [(-4.64, -14.62), (-5.55, -14.62), (-5.55, -16.30), (-7.02, -16.30), (-7.02, -21.6), (-7.28, -21.6), (-7.28, b(7.28)), (-6.74, b(6.74)), (-6.74, -22.46), (-6.24, -22.46), (-6.24, -17.16), (-4.64, -17.16)]
    m = lambda C, R: bloc(adouci([(-x, y) for x, y in C], R), -.02, .13, .03, BLANC).T(MAV); p = m(G, [.12, .12, .12, .10, .03, .03, .10, .10]) + m(D, [.12, .12, .12, .15, .05, .05, .03, .03, .06, .06, .12, .10])
    for x, y in [(5.08, y) for y in np.linspace(-15.1, -21.2, 5)] + [(5.6, -22.0), (6.9, -22.0), (7.01, -23.3), (7.01, -24.5), (-5.1, -15.1), (-5.1, -16.6), (-6.63, -17.0), (-6.63, -18.6), (-6.63, -20.2), (-6.63, -21.9), (-7.01, -23.3), (-7.01, -24.5)]: p = p + vis_croix(.16, .03, VISS).T(MAV @ tra(-x, y, .13) @ rot("Z", 37 * x + 21 * y))
    return p


# centre (y, a) et rayon du bourrelet par x, mesures sur la video [V] ; au-dela de x -4,8 et 7,0 : prolonge [E]
ROULEAU = [(7.41, -13.40, -76.42, 1.16), (7.03, -13.44, -76.34, 1.12), (6.40, -13.52, -76.26, 1.04), (5.18, -13.51, -76.07, .87), (3.95, -13.57, -75.88, .70), (2.72, -13.66, -75.87, .675), (1.47, -13.67, -75.86, .66), (.17, -13.59, -75.80, .615), (-1.16, -13.52, -75.77, .59), (-2.08, -13.43, -75.77, .59), (-3.01, -13.31, -75.81, .62), (-3.98, -13.16, -75.84, .64), (-4.83, -13.02, -75.83, .63), (-5.55, -12.93, -75.80, .60), (-6.02, -12.90, -75.76, .55)]


def bourrelet():
    """Gros rouleau matelasse sous le bord avant du plafond : il s'evase vers la gauche, plis de toile, bout droit rentre ; talon de toile cousu sur le panneau avant."""
    R = np.array(ROULEAU); X = np.array([7.41, 7.36, 7.2, 6.95, 6.72, 6.52, 6.2, 5.9, 5.62, 5.2, 4.7, 4.2, 3.95, 3.4, 2.7, 2.35, 2.05, 1.4, .7, 0, -.35, -.7, -1.4, -2.1, -2.6, -2.85, -3.3, -3.9, -4.5, -4.85, -5.3, -5.7, -5.95, -6.08]); f = lambda x, k: float(np.interp(x, R[::-1, 0], R[::-1, k])); n = 20; S = []
    pli = {6.72: .055, 5.9: .045, 3.95: .03, 2.35: .035, -.35: .025, -2.6: .03, -4.85: .035}; bout = {7.41: .90, 7.36: .97, -5.95: .90, -6.08: .55}
    for x in X:
        y, a, r = f(x, 1), f(x, 2), f(x, 3) * bout.get(round(float(x), 2), 1.0); c = []
        for i in range(n):
            t = 2 * math.pi * i / n; e = 1 - pli.get(round(float(x), 2), 0) * (.6 + .4 * math.cos(t - 2.2)) + .012 * math.sin(3 * t + 1.3 * x); ca, sa = math.cos(t), math.sin(t); av = max(0.0, ca)      # t = 0 : vers l'avant, contre le panneau, ou le rouleau est aplati
            c.append((x, y + r * e * sa, min(a + r * e * ca, A_PAN - .012) if ca > 0 else a + r * e * ca))
        S.append(c)
    p = anneaux(S, KAKI, lg=11.0)
    # talon : bande de toile qui remonte du rouleau et se visse sur le panneau
    q = lambda x: [(x, y, A_PAN + d) for y, d in ((-12.55, .02), (-12.55, -.10), (-12.10, -.075), (-11.05, -.065), (-11.00, -.04), (-11.00, .02))]
    return p + anneaux([q(x) for x in (6.9, 3.5, 0, -3.0, -5.6)], KAKI)


# ================================================================== joint lace, mastic
def feston(r=.052):
    """Une maille du lacage : boucle en V arrondi, pointe vers -v, les deux brins passent sous la maille suivante."""
    return balaye([(-.27, .20, -.02), (-.235, -.07, .055), (-.13, -.31, .10), (0, -.43, .115), (.13, -.31, .10), (.235, -.07, .055), (.27, .20, -.02)], r, 5, "joint_brun")


def joint_lace():
    """Lacage du joint transversal entre les deux matelas : mesure sur la paroi droite [V], prolonge au plafond et a gauche [E]."""
    m = feston(); P = []; pas = .62
    for k in range(int((25.0 - 10.05) / pas)): P.append(m.T(MPD @ tra(-A_LACE, -10.15 - pas * k, .045)))
    for k in range(int(12.3 / pas)): P.append(m.T(MPL @ tra(-A_LACE, 6.05 - pas * k, .045)))
    for k in range(int((25.0 - 10.05) / pas)): P.append(m.T(SYM @ MPD @ tra(-A_LACE, -10.15 - pas * k, .045) @ rot("Z", 180)))
    return somme(P)


def mastic():
    """Cordon irregulier de mastic sombre au pied des parois laterales, a l'arriere [V] pour la droite, [E] a gauche."""
    P = []
    for c, a0, g in ((-1, -84.9, 0), (1, -86.2, 1.7)):
        A = np.arange(a0, -91.75, -.42); r = .11 + .05 * np.sin(A * 2.9 + g) * np.sin(A * 1.13 + 2 * g) + .07 * np.clip((a0 - A) / 4, 0, 1); r[0] = .04; r[-1] = .10
        P.append(balaye([(c * (XI - .13 - .03 * math.sin(3.1 * a + g)), sol(XI - .1, a, .13 + .3 * e), a) for a, e in zip(A, r)], r, 7, MASTIC, aplat=(1.25, .85, (0, 1, 0))))
    return somme(P)


# ================================================================== gaine orange
G_X, G_A, G_R, G_C, G_RC, G_ANG = 2.75, -71.88, 1.95, -13.30, 2.15, 55.0      # x, a de l'axe vertical, rayon, hauteur du debut du coude, rayon du coude, angle


def _axe_gaine(s):
    """Point et tangente de l'axe a la distance s du debut du coude (s < 0 : partie droite verticale)."""
    L = G_RC * math.radians(G_ANG); f = math.radians(G_ANG) * min(max(s / L, 0), 1); c = v_(G_X, G_C - G_RC * math.sin(f), G_A - G_RC * (1 - math.cos(f))); t = v_(0, -math.cos(f), -math.sin(f))
    return c + t * (s if s < 0 else max(s - L, 0)), t


def gaine_orange():
    """Grosse gaine en silicone, bouche ouverte vers le bas et l'arriere : bord epais arrondi, interieur orange pres de la levre puis sombre."""
    n = 40; L = G_RC * math.radians(G_ANG) + .25; ri = G_R - .20; ov = lambda r, k: (r * (1 + .015 * k), r * (1 - .015 * k)); S, F = [], []
    for s in (-.93, -.55, 0, .42, .84, 1.26, 1.68, L - .10): c, t = _axe_gaine(s); S.append(rond(c, t, ov(G_R, max(s, 0)), n)); F.append("silicone_orange")
    for s, r in ((L - .02, G_R - .03), (L, G_R - .10), (L - .02, ri + .03), (L - .10, ri), (L - .85, ri - .02)): c, t = _axe_gaine(s); S.append(rond(c, t, ov(r, 1.5), n)); F.append("silicone_orange")
    for s in (1.0, .4, -.25): c, t = _axe_gaine(s); S.append(rond(c, t, ov(ri - .02, 1), n)); F.append(NOIR)
    p = anneaux(S, F[1:-3] + [NOIR] * 3, lg=11.0); c, t = _axe_gaine(-.42); M = repere(c, t, (0, 0, -1))
    # collier sombre et ses trois fixations
    p = p + revolution([(-.24, G_R - .03), (-.24, G_R + .045), (-.20, G_R + .075), (.20, G_R + .075), (.24, G_R + .045), (.24, G_R - .03)], 40, "composite_noir", ferme=True).T(M)
    for th in (-52, 8, 68): q = M @ rot("Z", th) @ tra(G_R + .13, 0, 0); p = p + (tige(-.34, .34, .085, 10, CADM).T(rot("X", 90)) + boite((-.10, .02), (-.17, .17), (-.13, .13), CADM, .03) + six_pans(.26, .12, fin=CADM).T(tra(0, 0, 0) @ rot("X", 90) @ tra(0, 0, .30))).T(q)
    # embout metallique conique, coude et bride sur le panneau avant [E]
    P = [(G_X, y, G_A) for y in (-12.95, -12.30, -12.02, -11.86)]; R = [1.72, 1.72, 1.30, 1.15]; S = [rond(q, (0, 1, 0), r, 28) for q, r in zip(P, R)]; r = 1.45
    for f in (15, 30, 45, 60, 75, 90): f = math.radians(f); S.append(rond((G_X, -11.86 + r * math.sin(f), G_A - r * (1 - math.cos(f))), (0, math.cos(f), -math.sin(f)), 1.15, 28))
    S.append(rond((G_X, -10.41, -75.03), (0, 0, -1), 1.15, 28)); p = p + anneaux(S, "alu_brut")
    p = p + tube(-.02, .09, 1.10, 1.62, 28, "alu_brut", .02).T(repere((G_X, -10.41, A_PAN + .08), (0, 0, 1)))
    for k in range(6): p = p + boulon(.25, .13).T(repere((G_X + 1.40 * math.cos(math.radians(60 * k + 30)), -10.41 + 1.40 * math.sin(math.radians(60 * k + 30)), A_PAN + .165), (0, 0, 1)))
    return p


# ================================================================== paroi arriere : passe-cloison, tuyau d'angle
def passe_cloison():
    """Membrane de caoutchouc pleine (le tube a ressort la traverse et s'y deplace), deux levres rondes concentriques au tube au repos, deux boulons."""
    c = [(x, var(y)) for x, y in enveloppe(PASSE, 32)]; o = MAR @ tra(-4.40, var(-23.0), 0)
    p = bloc(c, -.045, .125, .045, CAOUT).T(MAR); p = p + revolution([(.10, .715), (.20, .725), (.255, .775), (.235, .825), (.165, .855), (.215, .895), (.205, .945), (.10, .985)], 32, CAOUT, ferme=True, seuil=60).T(o)
    for x, y in ((-5.98, -23.65), (-2.98, -23.65)): p = p + boulon(.34, .19).T(MAR @ tra(x, var(y), .055))
    for x, y in ((-6.25, -20.6), (-4.15, -20.55), (-6.25, -25.05), (-2.6, -24.95), (0, -24.95), (2.6, -24.95), (5.2, -24.95), (-3.05, -21.9)): p = p + vis_croix(.15, .03, VISS).T(MAR @ tra(x, var(y), .055) @ rot("Z", 31 * x))
    return p


def _bute(p):
    """Rabat dans l'epaisseur des toles ce qui en depasserait."""
    p.v[:, 0] = np.maximum(p.v[:, 0], -XI - .05); lim = -92.1 + (p.v[:, 1] + 10.4) / -15.2 * .15 - .05; p.v[:, 2] = np.maximum(p.v[:, 2], lim); return p


def coin_arriere():
    """Tuyau noir vertical du coin arriere droit : raccord rond en haut, collier, bossage creme, manchon noir, sortie basse [P] [V]."""
    x, a = -6.98, -91.56; p = revolution([(-.05, 0), (-.05, .60), (.05, .60), (.10, .56), (.10, .47), (.34, .47), (.40, .42), (.40, 0)], 24, "gris_boitier").T(MAR @ tra(-6.72, var(-10.98), .10)) + six_pans(.56, .22, fin="gris_boitier").T(MAR @ tra(-6.72, var(-10.98), .49))
    p = p + tuyau([(-6.72, -10.98, -91.35), (-6.72, -10.98, -91.02), (x, -11.9, -91.30), (x, -12.9, a), (x, -20.6, a)], .20, .30, 12, FLEX)
    p = p + revolution([(-.38, .19), (-.38, .27), (-.34, .29), (.34, .29), (.38, .27), (.38, .19)], 12, "inox", ferme=True).T(repere((-6.72, -10.98, -91.02) , (0, 0, 1))) if False else p
    M = repere((x, -14.80, a), (0, -1, 0), (.55, 0, -.6)); p = p + revolution([(-.22, .185), (-.22, .275), (-.19, .30), (.19, .30), (.22, .275), (.22, .185)], 14, CAOUT, ferme=True).T(M) + revolution([(-.11, .285), (-.11, .33), (.11, .33), (.11, .285)], 14, "inox", ferme=True).T(M) + boite((.28, .82), (-.03, .03), (-.11, .11), "inox", .012).T(M)
    p = p + boulon(.25, .13).T(repere(tuple((M @ v_(.66, .03, 0, 1))[:3]), tuple(M[:3, 1])))
    b = revolution([(-20.34, 0), (-20.34, .30), (-20.40, .44), (-20.58, .63), (-20.86, .76), (-21.18, .80), (-21.50, .74), (-21.74, .58), (-21.88, .42), (-21.90, 0)][::-1], 24, "mastic_creme", seuil=60).T(repere((-6.95, 0, -91.50), (0, 1, 0), (1, 0, 0)))
    p = p + _bute(b) + _bute(revolution([(-23.02, 0), (-23.02, .40), (-22.96, .45), (-22.66, .45), (-22.60, .41), (-22.46, .41), (-22.40, .45), (-21.90, .45), (-21.80, .40), (-21.80, 0)], 18, CAOUT, seuil=50).T(repere((-6.95, 0, -91.52), (0, 1, 0), (1, 0, 0))))
    p = p + tuyau([(-6.95, -22.9, -91.52), (-6.97, -23.6, -91.52), (-6.98, -24.4, -91.50)], .27, 1.0, 12, FLEX) + _bute(revolution([(-24.98, 0), (-24.98, .52), (-24.86, .58), (-24.42, .56), (-24.20, .46), (-24.02, .30), (-24.02, 0)], 18, CAOUT, seuil=50).T(repere((-6.94, 0, -91.46), (0, 1, 0), (1, 0, 0))))
    return p + bloc(rect(1.05, 1.15, .12, -6.86, -91.33), 0, .06, .015, "alu_brut").T(repere((0, sol(6.9, -91.33, .095), 0), (0, 1, 0), (1, 0, 0)) @ np.diag([1, -1, 1, 1.0]))


# ================================================================== tuyaux, tige, fil
def _angle(x, d, A):
    """Points d'un tuyau sous le plafond, a la distance d de lui."""
    return [(x, y_plaf(a) - d, a) for a in A]


def tuyaux():
    """Tuyaux longitudinaux dans les angles du plafond [V] : a droite flexible noir, raccord brillant puis tube gris ; a gauche tube gris et manchon noir. Colliers [E]."""
    P = []; xd, xg = -6.50, 6.62; d0, d1 = .50, .58; loin = -90.35
    Y = lambda a, d: y_plaf(a) - d; p = balaye([(xd, Y(-90.2, d0) + .30, -91.20), (xd, Y(-90.2, d0), -90.0), (xd, Y(-89, d0), -88.8), (xd, Y(-85, d0), -84.5), (xd, Y(-81, d0), -80.15)], .345, 14, FLEX)
    p = p + (revolution([(0, 0), (0, .36), (.04, .40), (.30, .40), (.34, .36), (.42, .36), (.42, 0)], 14, "inox") + six_pans(.86, .34, fin="inox", z0=.40) + tige(.72, .80, .30, 14, "inox") + six_pans(.74, .24, fin="inox", z0=.80) + tige(1.0, 1.16, .33, 14, "inox")).T(repere((xd, Y(-80.25, d0), -80.25), (0, 0, 1), (1, 0, 0)))
    p = p + balaye(coude([(xd, Y(-79.4, d0), -79.4), (xd, Y(-77.6, d0), -77.4), (xd, -10.95, -74.93)], 1.2), .30, 14, GRIS)
    p = p + balaye([(xg, Y(-90.2, d1) + .30, -91.20), (xg, Y(-90.2, d1), -90.0), (xg, Y(-85, d1), -84.5), (xg, Y(-80, d1), -79.0), (xg, Y(-77.3, d1), -77.2)], .43, 16, GRIS)
    q = coude([(xg, Y(-77.7, d1), -77.7), (xg, Y(-77.2, d1), -77.15), (xg, -10.88, -74.93)], .8); L = longueur(q)[-1]; p = p + balaye(q, .41, 16, GRIS)
    for s in (.10,): a, t = au_long(q, s); b, t2 = au_long(q, L - .55); R = [(a, .44), (a + (b - a) * 0 + norme(t) * .04, .52)]
    m = coude([(xg, Y(-77.4, d1), -77.4), (xg, Y(-77.2, d1), -77.15), (xg, -10.56, -75.47)], .8); r = np.full(len(m), .52); r[0] = r[-1] = .47; p = p + balaye(m, r, 16, CAOUT)
    for x, d, r, a in ((xd, d0, .345, -83.3), (xd, d0, .345, -87.9), (xg, d1, .43, -80.9), (xg, d1, .43, -86.0)):
        c = v_(x, Y(a, d), a); s = np.sign(x); M = repere(c, (0, 0, 1), (-s, 0, 0)); p = p + revolution([(-.20, r - .02), (-.20, r + .06), (-.17, r + .085), (.17, r + .085), (.20, r + .06), (.20, r - .02)], 16, CAOUT, ferme=True).T(M) + revolution([(-.10, r + .07), (-.10, r + .115), (.10, r + .115), (.10, r + .07)], 16, "inox", ferme=True).T(M)
        h = d - r * 0 - .13; p = p + boite((r + .05, r + .66), (h - .03, h + .03) if s < 0 else (-h - .03, -h + .03), (-.12, .12), "inox", .012).T(M) if False else p + bloc(rect(.24, .74, .05), -.03, .03, .01, "inox").T(repere(c + (-s * (r + .30), d - .115, 0), (0, -1, 0), (0, 0, 1))) + boulon(.24, .13).T(repere(c + (-s * (r + .42), d - .15, 0), (0, -1, 0)))
    # passe-fils des quatre traversees du panneau avant et du pan coupe
    for x, r in ((xd, .30), (xg, .41)): p = p + revolution([(-.10, r - .02), (-.10, r + .13), (-.05, r + .17), (.05, r + .17), (.10, r + .13), (.10, r - .02)], 16, CAOUT, ferme=True).T(repere((x, -10.62 if x < 0 else -10.66, A_PAN - .02), (0, .30, -1)))
    return p


def tige_rotule():
    """Petite tige noire a rotule, tenue par une equerre sur le panneau avant : direction lue sur la photo officielle, profondeur [E]."""
    a, b = v_(-3.97, -10.90, A_PAN + .10), v_(-.59, -14.87, -71.5); d = norme(b - a); p = tuyau([a - d * .02, b - d * .30], .155, .3, 12, "acier_phosphate") + tige(-1.35, -.55, .235, 12, "acier_phosphate", .03).T(repere(b, d)) + six_pans(.46, .22, fin="acier_phosphate").T(repere(b - d * 1.62, d))
    s = [(.41 * math.sin(math.radians(t)), .41 * math.cos(math.radians(t))) for t in range(-90, 91, 20)]; s[0] = (s[0][0], 0); s[-1] = (s[-1][0], 0); p = p + revolution(s, 20, "acier_phosphate", seuil=60).T(repere(b, d))
    return p + bloc(rect(1.1, 1.1, .2), -.01, .10, .03, "acier_phosphate").T(repere((-3.97, -10.90, A_PAN + .08), (0, 0, 1))) + tige(.05, .42, .30, 12, "acier_phosphate").T(repere((-3.97, -10.90, A_PAN + .08), d)) + aux(boulon(.22, .12), [(.38, .38), (-.38, .38), (.38, -.38), (-.38, -.38)], .10).T(repere((-3.97, -10.90, A_PAN + .08), (0, 0, 1)))


def fil_paroi():
    """Fil brillant qui sort de la fente de la paroi droite et descend vers le bord de l'ouverture [V]."""
    q = lambda a, y, w: (-XI + w, y, a); P = souple([q(-78.05, -21.2, -.25), q(-78.12, -21.75, .10), q(-78.45, -22.6, .20), q(-78.80, -23.3, .16), q(-78.95, -24.0, .15), q(-78.98, -24.75, .20)], .45); a, t = au_long(P, 1.9)
    return balaye(P, .045, 6, VISS) + revolution([(-.10, .04), (-.10, .09), (.10, .09), (.10, .04)], 8, CAOUT, ferme=True).T(repere(a, t)) + rivet(.10, .06, "acier_nu").T(MPD @ tra(83.3, -18.1, .13))


# ================================================================== seuil avant
def seuil():
    """Traverse blanche du bord avant de l'ouverture, posee sur le capot juste devant le bord : les trappes fermees arrivent a a -45,11."""
    X = np.array([-5.75, -4.6, -3.0, -1.5, 0, 1.5, 3.0, 4.6, 5.75]); a0 = -45.00; q = [(0, .30), (.52, .30), (.52, .385), (.13, .385), (.09, .42), (.09, 1.10), (.12, 1.135), (.42, 1.135), (.42, 1.20), (.03, 1.20), (0, 1.17)]; S = [[(x, y_peau(x, -44.8) + h, a0 + d) for d, h in q] for x in X]; p = anneaux(S, BLANC)
    S = [[(x, y_peau(x, -44.8) + h, a0 + d) for d, h in ((.02, .13), (.46, .13), (.46, .33), (.02, .33))] for x in X]; p = p + anneaux(S, CAOUT)
    for x in np.linspace(-5.0, 5.0, 6): p = p + vis_croix(.14, .03, VISS).T(repere((x, y_peau(x, -44.8) + .76, a0), (0, 0, -1), (1, 0, 0)) @ rot("Z", 47 * x))
    return p


# ================================================================== ventre
XV, (A0V, A1V), RV = K.BANDE_VENTRE["x"], K.BANDE_VENTRE["a"], .8
PURGE = (11.0, -89.4)


def _contour_ouverture():
    """Bord de l'ouverture du ventre, de l'avant gauche a l'avant droit, puis le point correspondant du bord exterieur."""
    a9 = K.A_PUITS_AR; x9 = K.paroi_puits(-90.0); C = [(K.paroi_puits(a), a) for a in np.linspace(A0V, a9 + RV, 9)]; E = [(XV, a) for a in np.linspace(A0V, -93.4, 9)]
    for i, t in enumerate((18, 36, 54, 72)): t = math.radians(t); C.append((x9 - RV + RV * math.cos(t), a9 + RV - RV * math.sin(t))); E.append([(XV, -95.2), (XV, A1V), (12.9, A1V), (10.6, A1V)][i])
    for x, xe in zip((x9 - RV, 4.4, 2.8, 1.4), (8.4, 6.0, 3.9, 1.9)): C.append((x, a9)); E.append((xe, A1V))
    C.append((0.0, a9)); E.append((0.0, A1V)); C += [(-x, a) for x, a in C[-2::-1]]; E += [(-x, a) for x, a in E[-2::-1]]; return np.array(C), np.array(E)


def ventre():
    """Peau du ventre en U autour de l'ouverture : noire dehors, kaki dedans, bord de l'ouverture replie vers le haut."""
    C, E = _contour_ouverture(); n = len(C); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; N = np.stack([-d[:, 1], d[:, 0]], 1); N[0] = (1, 0); N[-1] = (-1, 0); N = np.where(((E - C) * N).sum(1)[:, None] > 0, N, -N)      # normale dans le plan, vers la matiere
    s = np.array([0, .10, .30, .52, .76, 1.0]); B = C + .10 * N; G = B[:, None] + (E - B)[:, None] * s[None, :, None]; m = len(s); face = lambda x, a, q: v_(x, y_peau(x, a) - q, a)      # q < 0 : au-dessus
    V, F, UV, M, I = trouee(G, face, EP, (VENTRE, KAKI), (*PURGE, .93, 24)); V = [np.array(v) for v in V]; o = len(V)
    R = [(.035, .012), (.008, .045), (0, .09), (0, .27), (.02, .29), (.08, .29), (.10, .27)]; k = len(R)                                  # bord replie : (retrait dans le plan, hauteur)
    for t in range(n):
        for q, h in R: x, a = C[t] + q * N[t]; a = min(a, A0V) if t in (0, n - 1) else a; V.append(v_(x, y_peau(x, a) + h, a))
    H = lambda t, i: I(t, 0) if i < 0 else I(t, 0, 1) if i >= k else o + t * k + i; lu = longueur(np.c_[C, np.zeros(n)]); lh = [0, .08, .12, .17, .35, .39, .45, .49, .70]
    for t in range(n - 1):
        for i in range(-1, k): F.append((H(t, i), H(t, i + 1), H(t + 1, i + 1), H(t + 1, i))); b = 400 + 60 * int(lu[t] // 9.0); UV.append([(b + lu[t], lh[i + 1]), (b + lu[t], lh[i + 2]), (b + lu[t + 1], lh[i + 2]), (b + lu[t + 1], lh[i + 1])]); M.append(VENTRE if i < k - 1 else KAKI)
    for t in range(n - 1): F.append((I(t, m - 1), I(t + 1, m - 1), I(t + 1, m - 1, 1), I(t, m - 1, 1))); l = math.dist(E[t], E[t + 1]); UV.append([(1500 + 20 * t, 0), (1500 + 20 * t + l, 0), (1500 + 20 * t + l, EP), (1500 + 20 * t, EP)]); M.append(VENTRE)
    for t, sg in ((0, 1), (n - 1, -1)):                                                                                                    # tranches avant, contre la virole du capot
        for j in range(m - 1): F.append((I(t, j), I(t, j + 1), I(t, j + 1, 1), I(t, j, 1))[::sg]); UV.append([(1900 + 9 * sg + G[t, j, 0], 0), (1900 + 9 * sg + G[t, j + 1, 0], 0), (1900 + 9 * sg + G[t, j + 1, 0], EP), (1900 + 9 * sg + G[t, j, 0], EP)][::sg]); M.append(VENTRE)
        F.append(tuple(H(t, i) for i in range(-1, k + 1))[::sg]); UV.append([(1950 + 9 * sg + V[H(t, i)][0], V[H(t, i)][1]) for i in range(-1, k + 1)][::sg]); M.append(VENTRE)
    return Piece().ajoute(np.array(V), F, UV, M)


# contour du panneau de la purge, lu sur l'image a 182 s [V] ; coin avant dessine d'apres ses vis
PANNEAU = [(13.6, -78.93), (12.0, -79.12), (10.85, -79.75), (10.05, -80.85), (9.60, -82.2), (9.32, -83.9), (9.17, -85.6), (9.15, -87.3), (9.17, -88.7), (9.33, -89.84), (9.60, -90.42), (9.87, -90.88), (10.28, -91.38), (10.75, -91.77), (11.45, -92.12), (12.30, -92.34), (13.6, -92.46)]


def panneau_purge():
    """Panneau visse a contour de mastic noir, et la purge : disque blanc perce dans un logement rond noir [V]."""
    C = np.array(PANNEAU); n = len(C); lg = longueur(np.c_[C, np.zeros(n)]); E = np.stack([np.full(n, XV - .04), -78.90 + (lg / lg[-1]) * -13.57], 1); s = np.array([0, .22, .5, .78, 1.0]); G = C[:, None] + (E - C)[:, None] * s[None, :, None]; m = len(s)
    V, F, UV, M, I = trouee(G, lambda x, a, q: point_peau(x, a, .022 + q), .045, (VENTRE, VENTRE), (*PURGE, .93, 24), 80.0); B = _perim(n, m); t = 0.0
    for k in range(len(B)): a, b = B[k], B[(k + 1) % len(B)]; l = math.dist(G[a], G[b]); F.append((I(*a), I(*a, 1), I(*b, 1), I(*b))); UV.append([(1300 + t, 0), (1300 + t, .045), (1300 + t + l, .045), (1300 + t + l, 0)]); M.append(VENTRE); t += l + (50 if k % 12 == 11 else 0)
    p = Piece().ajoute(np.array(V), F, UV, M); T = courbe([tuple(q) for q in C], 2, False); p = p + balaye([point_peau(x, a, .004) for x, a in T], .055, 6, MASTIC, aplat=(.45, 1.0, (0, 1, 0)))
    Mp = sur_peau(*PURGE, .022); p = p + revolution([(-.50, 0), (-.50, .92), (-.03, .92), (-.03, 1.00), (.018, 1.01), (.035, .97), (.035, .90), (.0, .865), (-.36, .84), (-.36, 0)], 28, NOIR, seuil=40).T(Mp)
    return p + revolution([(-.40, 0), (-.40, .34), (-.14, .34), (-.14, .70), (-.08, .745), (.02, .745), (.07, .70), (.085, .60), (.085, .27), (.06, .245), (-.02, .235), (-.02, 0)], 28, "peinture_blanche").T(Mp) + revolution([(-.05, 0), (-.05, .19), (.045, .19), (.065, .165), (.065, 0)], 16, "gris_boitier").T(Mp)


def drains():
    """Trois petits tuyaux de drain sous le coin arriere exterieur de la porte gauche [V], places [E]."""
    P = []
    for x, a, l, r in ((7.55, -89.35, .52, .145), (8.05, -90.35, .60, .145), (8.55, -91.30, .46, .125)):
        M = sur_peau(x, a) @ rot("Y", 0) @ rot("X", 9); P.append(revolution([(-.16, r - .045), (-.16, r), (l - .02, r), (l, r - .015), (l, r - .04), (l - .02, r - .052), (.02, r - .052)][:6] + [(-.10, r - .052)], 14, "acier_phosphate", ferme=True).T(M)); P.append(revolution([(-.06, 0), (-.06, r + .13), (.02, r + .13), (.045, r + .09), (.075, r + .03), (.075, 0)], 14, CAOUT, seuil=50).T(sur_peau(x, a)))
    return somme(P)


def vis_ventre():
    """Vis cruciformes de la peau : le long de l'ouverture, du joint avant et du panneau ; petit trou rond noir [V]."""
    P = []; pose = lambda x, a, d=0.0, r=.165: P.append(vis_croix(r, .03).T(sur_peau(x, a, d) @ rot("Z", 53 * x + 29 * a)))
    for c in (1, -1):
        for a in (-78.2, -80.4, -82.7, -85.0, -87.4, -89.7): pose(c * (K.paroi_puits(a) + .45), a)
        for x in (8.6, 11.0, 13.4): pose(c * x, A0V - .45)
        for x in (3.0, 5.9): pose(c * x, K.A_PUITS_AR - .45)
    pose(0.0, K.A_PUITS_AR - .45)
    for x, a in ((13.59, -79.35), (11.31, -79.93), (10.34, -81.93), (9.92, -84.1), (9.77, -86.43), (9.62, -88.55), (10.6, -91.1), (12.4, -91.9), (14.1, -92.05)): pose(x, a, .022)
    P.append(revolution([(-.03, 0), (-.03, .13), (.012, .13), (.012, 0)], 12, NOIR).T(sur_peau(9.60, -92.62))); return somme(P)


# ================================================================== visserie du caisson (niveau le plus fin seulement)
def visserie():
    P = []; r = rivet()
    # paroi droite, puis son symetrique
    Q = [(79.35, y, .055) for y in np.arange(-10.6, -24.4, -1.9)] + [(86.32, y, .055) for y in np.arange(-10.6, -24.4, -1.9)] + [(87.55, y, .055) for y in np.arange(-11.3, -24.4, -1.9)] + [(78.75, y, .08) for y in np.arange(-10.2, -24.4, -1.9)] + [(75.42, y, .08) for y in (-11.2, -15.2, -17.2, -19.2, -21.2, -23.4)]
    Q += [(u, y_plaf(-u) - .68, .115) for u in np.arange(76.0, 89.9, 1.75)] + [(u, sol(XI, -u, .42), .06 if u < 86.6 else .055) for u in (80.4, 82.2, 84.0, 85.6, 88.4, 90.0)]
    for u, v, w in Q: P += [r.T(MPD @ tra(u, v, w)), r.T(SYM @ MPD @ tra(u, v, w))]
    # plafond : le long des plis et du joint lace ; cinq fixations sombres lues sur la video
    for a, d in ((-77.12, .03), (-79.48, .025), (-80.18, .01), (-86.42, .02), (-87.46, .02), (-90.10, .01)):
        for x in np.arange(-5.4, 5.5, 1.8): P.append(r.T(repere((x, y_plaf(a) - d, a), (0, -1, 0))))
    for x, a in ((5.30, -77.55), (3.68, -76.98), (-.09, -78.98), (5.36, -79.40), (-3.26, -78.64)): P.append(revolution([(-.02, 0), (-.02, .13), (.05, .13), (.085, .08), (.085, 0)], 10, "acier_phosphate").T(repere((x, y_plaf(a) - .055, a), (0, -1, 0))))
    # paroi arriere : joint haut, bords du matelas
    for x in np.arange(-5.4, 6.0, 1.9): P.append(r.T(MAR @ tra(x, var(-10.70), .065)))
    for x in (-5.9, -4.6, 1.9, 3.7, 5.5): P.append(r.T(MAR @ tra(x, var(Y_JOINT(x) + .30), .065)))
    # panneau avant : talon du bourrelet
    for x in np.arange(-5.2, 6.8, 1.7): P.append(revolution([(-.02, 0), (-.02, .15), (.04, .15), (.075, .10), (.075, 0)], 10, VISS).T(MAV @ tra(-x, -11.40, .068)))
    return somme(P)


def pieces():
    d = lambda p, nom, lib, ref, ecl, **k: dict(p=p, nom=nom, os_="FIXE", libelle=lib, ref=ref, eclate=ecl, atlas="S", **k)
    return [
        d(somme([plafond(), paroi(-1), paroi(1), paroi_arriere()]), "PUITS_CAISSON", "Caisson du puits du train avant : plafond, parois et fond matelassés, peinture kaki", "[V] [P] ; paroi gauche [E]", (0, 13, -7), densite=.6),
        d(cornieres(), "PUITS_CORNIERES", "Cornières d'angle du caisson, entre plafond, parois et fond", "[E]", (0, 9, -5), densite=.7, niv=3),
        d(raidisseurs(), "PUITS_RAIDISSEURS", "Cadres et lisses qui raidissent le caisson par l'extérieur", "[E]", (0, 18, -7), densite=.5, niv=3),
        d(panneau_avant(), "PUITS_PANNEAU_AV", "Panneau derrière la cloison pare-feu, autour de l'ouverture du puits, et son liseré clair", "[V] ; bas suivant la cloison", (0, 9, -1), densite=.7),
        d(cadre(), "PUITS_CADRE", "Jambes blanches vissées de l'encadrement de l'ouverture", "[V] ; tracé [E]", (0, 4, -3), densite=1.0),
        d(bourrelet(), "PUITS_BOURRELET", "Gros bourrelet matelassé sous le bord avant du plafond", "[V] ; bouts [E]", (0, 7, -5), densite=1.0),
        d(joint_lace(), "PUITS_JOINT_LACE", "Joint transversal lacé entre les deux matelas du caisson", "[V] paroi droite ; plafond et gauche [E]", (0, 10, -9), densite=1.2, niv=2),
        d(mastic(), "PUITS_MASTIC", "Cordons de mastic noir au pied des parois", "[V] à droite ; [E] à gauche", (0, 3, -9), densite=.8, niv=2),
        d(gaine_orange(), "PUITS_GAINE_ORANGE", "Grosse gaine en silicone orange, bouche ouverte vers le bas, avec son collier et son embout métallique", "[V] ; diamètre et place réduits, embout [E]", (5, 8, 5), densite=1.0),
        d(passe_cloison(), "PUITS_PASSE_CLOISON", "Passe-cloison en caoutchouc du tube à ressort de la direction, boulons et vis de sa plaque", "[P] ; étendue de la membrane [E]", (-3, 0, -13), densite=1.2),
        d(coin_arriere(), "PUITS_TUYAU_COIN", "Tuyau vertical du coin arrière droit, avec son raccord, son bossage crème et ses manchons", "[P] [V]", (-6, 3, -11), densite=1.1),
        d(tuyaux(), "PUITS_TUYAUX", "Tuyaux des angles du plafond : flexible et tube à droite, tube et manchon à gauche", "[V] ; bouts et colliers [E]", (0, 10, 2), densite=1.0),
        d(tige_rotule(), "PUITS_TIGE_ROTULE", "Petite tige noire à rotule", "[P] ; profondeur et attache [E]", (-4, 6, 3), densite=1.1, niv=3),
        d(fil_paroi(), "PUITS_FIL", "Fil métallique qui sort de la fente de la paroi droite", "[V]", (-5, 1, -3), densite=1.0, niv=1),
        d(seuil(), "PUITS_SEUIL_AV", "Traverse blanche du bord avant de l'ouverture, sur son joint", "[E]", (0, 3, 8), densite=1.0, niv=3),
        d(visserie(), "PUITS_VISSERIE", "Rivets et fixations du caisson", "[E] ; cinq fixations du plafond [V]", (0, 11, -7), densite=1.0, niv=1),
        d(ventre(), "VENTRE_ARRIERE", "Peau du ventre derrière le capot, autour de l'arrière du puits", "forme commune ; bord replié [V] [E]", (0, -6, -8), densite=.6),
        d(panneau_purge(), "VENTRE_PANNEAU_PURGE", "Panneau vissé à contour de mastic et purge à disque blanc, à gauche du puits", "[V]", (4, -8, -8), densite=.8, niv=3),
        d(drains(), "VENTRE_DRAINS", "Trois petits tuyaux de drain sous le ventre", "[V] ; places [E]", (3, -9, -8), densite=1.2, niv=3),
        d(vis_ventre(), "VENTRE_VIS", "Vis cruciformes de la peau du ventre", "[V] sur le panneau ; ailleurs [E]", (0, -9, -8), densite=1.2, niv=1),
    ]
