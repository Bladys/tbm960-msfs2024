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
A_PAN = -75.08                                      # face arriere du panneau avant ; le caisson commence a -75,02 ; la tole de la cloison va de -74,91 a -74,85 et K.DECOUPE_CLOISON l'ouvre jusqu'a y -8,85 : le panneau ferme le haut
A_VIR = K.BANDE_VENTRE["a"][0]                      # fin de la virole arriere du capot, epaisse de 0,19 : devant ce bras le caisson s'arrete a 0,23 de la peau
CADRES = (-77.2, -82.85, -88.6)                     # raidisseurs exterieurs [E]
A_LACE = -86.95                                     # joint lace [V]
SYM = np.diag([-1.0, 1, 1, 1])
(_, YP), (A_CO, _), (A_F, Y_F), (A_BF, Y_BF) = K.CAISSON      # hauteur du plafond ; arete haute du pan coupe ; haut puis bas de la paroi arriere : tout l'arriere du puits se cale dessus
PENTE = (A_BF - A_F) / (Y_F - Y_BF)
# profil du plafond (a, y), de l'avant vers l'arriere : plis transversaux a -76,8 et -79,8 [V], pan coupe arriere de K.CAISSON
PLAFOND = [(-75.02, YP - 1.36), (-76.70, YP - .215), (-76.93, YP - .13), (-79.68, YP - .01), (-79.95, YP), (A_CO + .12, YP), (A_CO - .12, YP - .09), (A_F + .10, Y_F + .09), (A_F - .03, Y_F - .12), (A_F - .025, Y_F - .40)]
MPD = repere((-XI, 0, 0), (1, 0, 0), (0, 0, -1))
MPL = repere((0, YP, 0), (0, -1, 0), (0, 0, -1))
MAR = repere((0, Y_F, A_F), (0, PENTE, 1), (1, 0, 0))
MAV = repere((0, 0, A_PAN), (0, 0, -1), (-1, 0, 0))
v_ = lambda *a: np.array(a, float)


def y_plaf(a): return float(np.interp(a, [p[0] for p in PLAFOND[:8]][::-1], [p[1] for p in PLAFOND[:8]][::-1]))
def var(y): return (y - Y_F) / MAR[1, 1]             # ordonnee locale de la paroi arriere
def fond(y): return A_F + (Y_F - y) * PENTE          # bras de la paroi arriere a la hauteur y
def sol(x, a, d=.05): return y_peau(x, a) + (d if a < A_VIR - .05 else max(d, .23))        # d = .10 : dessus de la tole du ventre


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
def rivet(r=.085, h=.035, fin=KAKI, n=6):
    """Petite tete bombee : pointe en h, dessous cache ferme par une seule face."""
    c = cercle(0, 0, r, n); return Piece().ajoute([(x, y, -.02) for x, y in c] + [(0, 0, h)], [(i, (i + 1) % n, n) for i in range(n)] + [tuple(range(n))[::-1]], [[c[i], c[(i + 1) % n], (0, 0)] for i in range(n)] + [[(x + 3 * r, y) for x, y in c][::-1]], fin)


def vis_croix(r=.17, h=.035, fin="acier_nu", n=10, fond=NOIR):
    """Vis a tete fraisee legerement saillante, empreinte cruciforme marquee en noir dans le meme maillage."""
    w, l = .15 * r, .60 * r; C = [(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)]; R = cercle(0, 0, r * .93, n, 360 / n / 2, 360 + 360 / n / 2)[:n]; B = cercle(0, 0, r, n, 360 / n / 2, 360 + 360 / n / 2)[:n]
    V = [(x, y, h) for x, y in R] + [(x, y, h) for x, y in C] + [(x, y, -.03) for x, y in B]; D = R + C; F, UV, M = [], [], []
    for t in tessellate_polygon([[Vector((*q, 0)) for q in R], [Vector((*q, 0)) for q in C]]): F.append(tuple(t)); UV.append([D[a] for a in t]); M.append(fin)
    F.append(tuple(n + i for i in range(12))); UV.append([(x + 2 * r, y) for x, y in C]); M.append(fond); s = 2 * math.pi * r / n
    for i in range(n): j = (i + 1) % n; F.append((n + 12 + i, n + 12 + j, j, i)); UV.append([(i * s + 3, 0), (i * s + s + 3, 0), (i * s + s + 3, h + .03), (i * s + 3, h + .03)]); M.append(fin)
    F.append(tuple(n + 12 + i for i in range(n))[::-1]); UV.append([(x - 3 * r, y) for x, y in B][::-1]); M.append(fin); return Piece().ajoute(V, F, UV, M)


def boulon(plat, h=None, fin=VISS, rond=0.0, e=.045):
    """Tete six pans, sur rondelle si rond > 0 (diametre de la rondelle / surplat / 1,12)."""
    h = h or plat * .55; p = six_pans(plat, h + .02, fin=fin, z0=(e if rond else 0) - .02); return p + revolution([(-.02, 0), (-.02, plat * rond * .56), (e, plat * rond * .54), (e, 0)], 12, fin) if rond else p


def cordon(P, prof, fin, n=None):
    """Profil [(d, h)] tire le long d'une polyligne (x, y) du plan du panneau avant, coins a onglet : d vers la gauche du sens de parcours, h vers l'arriere."""
    P = np.array(P, float); D = np.diff(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; N = np.stack([-D[:, 1], D[:, 0]], 1); S = []
    for i in range(len(P)):
        a, b = N[max(i - 1, 0)], N[min(i, len(N) - 1)]; m = (a + b) / (1 + a @ b); S.append([(*(P[i] + d * m), A_PAN - h) for d, h in prof])
    return anneaux(S, fin)


def sur_peau(x, a, d=0.0): return repere(point_peau(x, a, d), normale_peau(x, a), (0, 0, 1))


# ================================================================== caisson
A_BAS = np.array([-75.06, -76.3, A_VIR - .02, A_VIR - .08, -79.9, -81.9, -84.0, -86.2, -88.2, A_F + 1.9, A_F - .05])


def fente(): return enveloppe([(78.10, -18.00, .36), (78.10, -21.65, .36)], 12)      # paroi droite, repere MPD, a la place mesuree [V]


def paroi(c):
    """Tole laterale plate et panneau avant (repere MPD), plus les deux matelas ; c = -1 : paroi droite, avec sa fente [V] ; c = 1 : la gauche, meme construction sans fente [E]."""
    haut = [(75.02, y_plaf(-75.02) + .05), (76.8, y_plaf(-76.8) + .05), (79.8, YP + .05), (.04 - A_CO, YP + .05), (.05 - A_F, Y_F + .04)]; bas = [(-a, sol(XI, a)) for a in A_BAS][::-1]; T = [fente()] if c < 0 else []
    p = extrusion(haut + bas, -EP, 0, [rentre(t, -.045) for t in T], KAKI)
    av = [(75.10, y_plaf(-75.1) - .30), (76.8, y_plaf(-76.8) - .32), (79.02, -9.25)] + [(79.02, sol(XI, -79.02, .16)), (77.5, sol(XI, -77.5, .16)), (77.3, sol(XI, -77.3, .26)), (75.10, sol(XI, -75.1, .26))]; p = p + bloc(av, -.03, .08, .025, KAKI, trous=T)
    if c < 0:                                        # la fente ouvre sur une gaine sombre
        t = fente(); p = p + extrusion(rentre(t, -.16), -.62, -.06, [rentre(t, -.03)], NOIR) + extrusion(rentre(t, -.10), -.68, -.56, fin=NOIR)
    for a0, a1, H, nu, nv in ((-79.08, -86.62, .040, 9, 9), (-87.28, A_F + .12, .045, 7, 9)):
        s = BORD if nu == 9 else np.array([0, .05, .2, .5, .8, .95, 1.0]); S, T_ = np.meshgrid(s, BORD, indexing="ij"); U = -a0 + (a0 - a1) * S; h1 = np.array([[y_plaf(-u) - .30 if -u > A_CO + .1 else y_plaf(-u) - .42 for u in r] for r in U]); h0 = np.array([[sol(XI, -u, .16) for u in r] for r in U])
        W = gonfle_((S, T_), H, .040) + .010 * np.sin(2.3 * U + 1.1 * T_ * 9) * np.sin(math.pi * S) * np.sin(math.pi * T_); p = p + coussin(U, h1 + (h0 - h1) * (1 - T_), W)
    p = p.T(MPD); return p if c < 0 else p.T(SYM)


def plafond():
    """Tole pliee du plafond et du pan coupe arriere ; chaque travee, matelassee, descend un peu entre ses plis."""
    A = [(-75.02, 0), (-75.5, .6), (-76.2, .6), (-76.70, 0), (-76.93, 0), (-77.6, .8), (-78.4, 1), (-79.1, .8), (-79.68, 0), (-79.95, 0), (-80.7, .8), (-81.9, 1), (-83.6, 1), (-85.3, 1), (-86.25, .7), (-86.62, 0), (-87.28, 0), (A_CO + 2.7, .7), (A_CO + 1.7, 1), (A_CO + .8, .7), (A_CO + .12, 0), (A_CO - .12, 0), (A_CO - .8, .6), (A_F + .10, 0), (A_F - .03, 0), (A_F - .025, 0)]
    X = np.array([-7.49, -6.95, -4.4, 0, 4.4, 6.95, 7.49]); g = 1 - np.abs(X / 7.49) ** 6; P = np.zeros((len(A), len(X), 3))
    for i, (a, b) in enumerate(A):
        y = PLAFOND[-1][1] if i == len(A) - 1 else PLAFOND[-2][1] if i == len(A) - 2 else y_plaf(a)
        for j, x in enumerate(X): P[i, j] = (x, y - .065 * b * g[j] * (1 + .25 * math.sin(1.7 * x + a)), a)
    return nappe(P, EP, KAKI)


Y_JOINT = lambda x: float(np.interp(x, [-7.5, -5.6, -3.54, -2.6, -1.82, -1.0, .11, 2.2, 7.5], [-19.30, -19.18, -19.14, -19.45, -19.74, -19.52, -19.28, -19.36, -19.30]))      # bord bas ondule du matelas arriere [P]
X_TR, Y_TR = K.RESSORT["trou"][0] - .07, K.RESSORT["trou"][1] - .05
PASSE = [(X_TR, Y_TR, 1.0), (X_TR - .67, Y_TR, 1.0)]  # contour du passe-cloison : au droit de la paroi, l'axe du tube va de x -4,46 a -5,13 et de y -23,90 a -24,19 selon le braquage


def paroi_arriere():
    """Tole inclinee, matelas du haut a bord bas ondule qui bâille en trois endroits [P], tole de renfort en L autour du passe-cloison [P]."""
    X = np.linspace(-XI - .05, XI + .05, 9); trou = [(x, var(y)) for x, y in enveloppe([(a, b, r - .16) for a, b, r in PASSE], 24)]; bas = [(x, var(sol(x, A_F + .12))) for x in X[::-1]]
    p = extrusion([(X[0], 0.0), (X[-1], 0.0)][::-1] + [(x, v) for x, v in bas[::-1]], -EP, 0, [trou], KAKI)
    xs = np.array([-7.40, -7.0, -5.6, -4.5, -3.54, -2.7, -1.82, -.95, .11, 1.3, 3.2, 5.4, 7.0, 7.40]); t = np.array([0, .03, .11, .3, .55, .8, .94, 1.0]); S, T_ = np.meshgrid((xs + 7.4) / 14.8, t, indexing="ij"); U = np.repeat(xs[:, None], len(t), 1); B = np.array([[Y_JOINT(x)] * len(t) for x in xs])
    W = gonfle_((S, T_), .07, .06); leve = np.exp(-((U + 3.54) / .42) ** 2) + .8 * np.exp(-((U + 1.82) / .32) ** 2) + np.exp(-((U - .11) / .42) ** 2); W += .10 * leve * np.exp(-(T_ / .05) ** 2)
    p = p + coussin(U, np.vectorize(var)(B + (Y_F - .02 - B) * T_), W)
    for x, w, h in ((-3.54, .46, .15), (-1.82, .36, .11), (.11, .47, .15)): p = p + bloc([(x + w * math.cos(a) , var(Y_JOINT(x) - .02) + h * math.sin(a) * (1 if math.sin(a) < 0 else .6)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], -.02, .055, .02, NOIR)
    L = [(-6.62, var(-20.15)), (-3.72, var(-20.15)), (-3.52, var(-20.32)), (-2.52, var(-24.42)), (7.30, var(-24.42)), (7.30, var(sol(7.3, A_F + .15, .13))), (3.5, var(sol(3.5, A_F + .15, .13))), (0, var(sol(0, A_F + .15, .13))), (-3.5, var(sol(3.5, A_F + .15, .13))), (-6.62, var(sol(6.62, A_F + .15, .13)))]
    return (p + bloc(adouci(L, [.15, .15, .15, .25, .1, .05, 0, 0, 0, .05]), -.02, .055, .02, KAKI, trous=[trou])).T(MAR)


def cornieres():
    """Cornieres rivees aux angles : plafond et parois, parois et fond ; conge interieur."""
    q = [(-.03, -.03), (.92, -.03), (.92, .045), (.34, .050), (.20, .075), (.115, .125), (.065, .215), (.052, .36), (.047, .92), (-.03, .92)]; A = [a for a, _ in PLAFOND[:8]]; A.insert(5, -85.0); P = []
    for c in (1, -1):
        S = [[(c * (XI - .06 - p), y_plaf(a) - .065 * (0 if p < .5 else .12) - r, a) for p, r in q] for a in A]; P.append(anneaux(S if c < 0 else [s[::-1] for s in S], KAKI))
        S = [[(c * (XI - .055 - p), y, fond(y) + .055 + r) for p, r in q] for y in (Y_F - .22, -17.5, sol(7.0, A_F + .5, .16))]; P.append(anneaux(S if c > 0 else [s[::-1] for s in S], KAKI))
    return somme(P)


def raidisseurs():
    """Trois cadres en omega sur l'exterieur du caisson et une lisse sur chaque flanc [E] : plus bas que y -8,35 pour laisser la place au calculateur."""
    P = []; h = .42; om = [(-.75, -.02), (-.75, .05), (-.40, .05), (-.27, h), (.27, h), (.40, .05), (.75, .05), (.75, -.02)]; xe = XI + EP
    for a in CADRES:
        ye = y_plaf(a) + EP; yb = sol(xe, a, .14 if a < -78 else .26); w = .35
        pts = [((-xe, yb), (-1, 0)), ((-xe, ye - w), (-1, 0)), ((-xe, ye - .02), (-.75, .75)), ((-xe + .02, ye), (-.75, .75)), ((-xe + w, ye), (0, 1)), ((xe - w, ye), (0, 1)), ((xe - .02, ye), (.75, .75)), ((xe, ye - .02), (.75, .75)), ((xe, ye - w), (1, 0)), ((xe, yb), (1, 0))]
        P.append(anneaux([[(x + n[0] * z, y + n[1] * z, a + u) for u, z in om] for (x, y), n in pts], KAKI))
    for c in (1, -1):
        L = [(-.02, -.55), (.055, -.55), (.055, -.06), (.10, 0), (.42, .02), (.42, .075), (-.02, .075)]
        for a0, a1 in ((-78.05, -82.0), (-83.7, -87.75)): P.append(anneaux([[(c * (xe + p), -17.0 + q, a) for p, q in L] for a in (a0, a1)], KAKI))
    return somme(P)


# ================================================================== face avant du puits : panneau, cadre, bourrelet
Y_HAUT = -14.30                                       # la vraie ouverture s'arrete la en haut [V] ; la decoupe commune de la cloison monte plus haut
CRAN = (-6.34, -13.70)                                # coin du cran de droite : le cylindre plat de l'arriere du verin y passe jusqu'a x -5,8 et y -13,9, la durite du verin jusqu'a x -6,57


def _ouverture():
    """Bord de l'ouverture, a gauche (du haut vers le bas) puis a droite (du bas vers le haut) : K.DECOUPE_CLOISON et 0,02 de jeu. En bas il s'elargit de 0,2 pour les poutres et les cornieres de charniere ;
    le cran de droite s'ouvre au moins jusqu'a CRAN. A gauche, tout contour de K convient ; a droite, six points."""
    g, d = ([(x, y) for x, y in K.DECOUPE_CLOISON if c * x > 0] for c in (1, -1)); xb = min(g[-1][0] + .22, 6.90); G = []
    for x, y in g[:-1]:
        q = (x + .02, min(y + .02, Y_HAUT)); G += [] if G and G[-1] == q else [q]
    G[-1] = (xb, G[-1][1]); _, b, c, e, f, h = d; xc, yc = min(c[0] - .02, CRAN[0]), max(e[1] + .02, CRAN[1])
    return G + [(xb, None)], [(-xb, None), (-xb, b[1] + .02), (xc, b[1] + .02), (xc, yc), (f[0] - .02, yc), (h[0] - .02, Y_HAUT)]


OUV_G, OUV_D = _ouverture()


def _sol_av(L): return [(x, sol(x, -75.05) if y is None else y) for x, y in L]


def panneau_avant():
    """Tole kaki derriere la cloison, en U renverse : elle suit la decoupe de la cloison, sauf en haut ou le bord de la vraie ouverture descend a y -14,3 [V]."""
    s = lambda x: sol(x, -75.05); c = [(7.52, -8.80), (-7.52, -8.80), (-7.52, s(7.52))] + _sol_av(OUV_D) + _sol_av(OUV_G[1:]) + [(7.52, s(7.52))]          # OUV_G[0] est aligne avec les points voisins : le garder ouvrirait la coque
    return extrusion(c, A_PAN, A_PAN + .08, fin=KAKI)


def cadre():
    """Encadrement de l'ouverture : corniere rivee, aile tournee vers l'arriere [E], et lisere clair pince sur le bord superieur [V].
    La fiche demandait deux montants blancs a rangee de trous : sur l'image a 410 s cette bande blanche est la corniere de charniere de la trappe gauche (ses cinq trous sont au pas regulier le long de l'avion, 1,2 px d'ecart, contre 9 px pour un montant)."""
    L = [(-.012, -.02), (-.012, .30), (.010, .33), (.045, .33), (.065, .30), (.065, .085), (.095, .055), (.47, .055), (.50, .03), (.50, -.02)]; p = Piece(); r = rivet()
    for T in (_sol_av(OUV_G), _sol_av(OUV_D)):
        p = p + cordon(T, L, KAKI); T = np.array(T); D = np.diff(T, axis=0)
        for k, d in enumerate(D):
            l = np.linalg.norm(d); d = d / l; n = v_(-d[1], d[0]); m = max(1, round(l / 1.45))
            if l < 1.0: continue
            for i in range(m): x, y = T[k] + d * l * (i + .5) / m + n * .285; p = p + r.T(repere((x, y, A_PAN - .052), (0, 0, -1)))
    S = [[(x, y, a) for y, a in [(-14.34, -74.985), (-14.365, -75.01), (-14.365, -75.235), (-14.33, -75.27), (-14.11, -75.27), (-14.08, -75.235), (-14.08, -75.05), (-14.10, -74.985)]] for x in (-4.44, -2.2, 0, 1.9, 3.62)]
    return p + anneaux(S, "mastic_creme")


# centre (y, a) et rayon du bourrelet par x, mesures sur la video [V] ; au-dela de x -4,8 et 7,0 : prolonge [E]
ROULEAU = [(7.41, -13.40, -76.42, 1.16), (7.03, -13.44, -76.34, 1.12), (6.40, -13.52, -76.26, 1.04), (5.18, -13.51, -76.07, .87), (3.95, -13.57, -75.88, .70), (2.72, -13.66, -75.87, .675), (1.47, -13.67, -75.86, .66), (.17, -13.59, -75.80, .615), (-1.16, -13.52, -75.77, .59), (-2.08, -13.43, -75.77, .59), (-3.01, -13.31, -75.81, .62), (-3.98, -13.16, -75.84, .64), (-4.83, -13.02, -75.83, .63), (-5.55, -12.93, -75.80, .60), (-6.02, -12.90, -75.76, .55)]


def bourrelet():
    """Gros rouleau matelasse sous le bord avant du plafond : il s'evase vers la gauche, plis de toile, bout droit rentre ; talon de toile cousu sur le panneau avant."""
    R = np.array(ROULEAU); X = np.array([7.41, 7.36, 7.2, 6.95, 6.72, 6.5, 6.15, 5.9, 5.65, 5.0, 4.25, 3.95, 3.6, 2.7, 2.35, 2.0, 1.1, 0, -.35, -.7, -1.6, -2.3, -2.6, -2.9, -3.8, -4.55, -4.85, -5.15, -5.7, -5.95, -6.08]); f = lambda x, k: float(np.interp(x, R[::-1, 0], R[::-1, k])); n = 17; S = []
    pli = {6.72: .055, 5.9: .045, 3.95: .03, 2.35: .035, -.35: .025, -2.6: .03, -4.85: .035}; bout = {7.41: .90, 7.36: .97, -5.95: .90, -6.08: .55}
    for x in X:
        y, a, r = f(x, 1), f(x, 2), f(x, 3) * bout.get(round(float(x), 2), 1.0); c = []
        for i in range(n):
            t = 2 * math.pi * i / n; e = 1 - pli.get(round(float(x), 2), 0) * (.6 + .4 * math.cos(t - 2.2)) + .012 * math.sin(3 * t + 1.3 * x); ca, sa = math.cos(t), math.sin(t); av = max(0.0, ca)      # t = 0 : vers l'avant, contre le panneau, ou le rouleau est aplati
            c.append((x, y + r * e * sa, min(a + r * e * ca, A_PAN - .012) if ca > 0 else a + r * e * ca))
        S.append(c)
    p = anneaux(S, KAKI, lg=11.0)
    # talon : bande de toile qui sort du rouleau, remonte et se visse sur le panneau
    q = lambda x: [(x, y, A_PAN + d) for yb in (f(x, 1) + .3 * f(x, 3),) for y, d in ((yb, .02), (yb, -.13), (yb + .75, -.075), (-11.05, -.065), (-11.00, -.04), (-11.00, .02))]
    return p + anneaux([q(x) for x in (6.9, 3.5, 0, -3.0, -5.6)], KAKI)


# ================================================================== joint lace, mastic
def feston(r=.062):
    """Une maille du lacage : bande en V arrondi, pointe vers -v ; les bandes s'emboitent comme une tresse. Peinte comme les matelas [V]."""
    return balaye([(-.280, .21, -.03), (0, -.29, .088), (.280, .21, -.03)], r, 4, KAKI, aplat=(.85, 2.2, (0, 0, 1)))


def joint_lace():
    """Lacage du joint transversal entre les deux matelas : mesure sur la paroi droite [V], prolonge au plafond et a gauche [E]."""
    m = feston(); P = []; pas = .60; n = int((25.0 - 10.05) / pas)
    for k in range(n):
        y = -10.15 - pas * k
        if not -18.75 < y < -13.25: P.append(m.T(MPD @ tra(-A_LACE, y, .02)))                                   # interrompu par la platine des raccords du verin [E]
        P.append(m.T(SYM @ MPD @ tra(-A_LACE, y, .02) @ rot("Z", 180)))
    for k in range(int(12.3 / pas)): P.append(m.T(MPL @ tra(-A_LACE, 6.05 - pas * k, .02)))
    h = lambda a, b: boite((-A_LACE - .27, -A_LACE + .27), (a, b), (-.02, .012), KAKI); P += [h(-13.45, -10.0).T(MPD), h(-24.45, -18.65).T(MPD), h(-24.45, -10.0).T(SYM @ MPD), h(-6.25, 6.35).T(MPL)]      # bande de fond
    return somme(P)


def platine():
    """Platine vissee sur la paroi droite, par-dessus le lacage : elle porte les raccords des flexibles du verin [E]."""
    q = vis_croix(.14, .03, VISS); return (bloc(rect(1.80, 5.30, .22, 86.84, -12.45), -.03, .075, .025, KAKI) + somme([q.T(tra(86.84 + u, -12.45 + w, .075) @ rot("Z", 40 * u + 30 * w)) for u in (-.68, .68) for w in (-2.4, 2.4)])).T(MPD)


def mastic():
    """Cordon irregulier de mastic sombre au pied des parois laterales, a l'arriere [V] pour la droite, [E] a gauche."""
    P = []
    for c, a0, g in ((-1, -84.9, 0), (1, -86.2, 1.7)):
        A = np.arange(a0, A_F + .35, -.42); r = .11 + .05 * np.sin(A * 2.9 + g) * np.sin(A * 1.13 + 2 * g) + .07 * np.clip((a0 - A) / 4, 0, 1); r[0] = .04; r[-1] = .10
        P.append(balaye([(c * (XI - .13 - .03 * math.sin(3.1 * a + g)), sol(XI - .1, a, .06 + .95 * e), a) for a, e in zip(A, r)], r, 5, MASTIC, aplat=(.95, 1.2, (0, 1, 0))))
    # joint sombre au pli du haut de la paroi arriere : trait noir de la photo officielle, 13,8 in au-dessus du passe-cloison [P]
    q = somme(P); q.v[:, 0] = np.clip(q.v[:, 0], -XI - .06, XI + .06)
    return q + balaye([(x, YP - .10, A_CO - .07) for x in (-7.36, 0, 7.36)], .085, 5, MASTIC, aplat=(.7, 1.1, (0, .75, -.66)))


# ================================================================== gaine orange
G_X, G_A, G_R, G_C, G_RC, G_ANG, G_BOUT = 4.42, -72.40, 2.40, -13.00, 2.60, 80.0, .20      # x et a de l'axe vertical, rayon, hauteur du debut du coude, rayon du coude, angle, bout droit
G_L = G_RC * math.radians(G_ANG) + G_BOUT


def _axe_gaine(s):
    """Point et tangente de l'axe a la distance s du debut du coude (s < 0 : partie droite verticale)."""
    L = G_L - G_BOUT; f = math.radians(G_ANG) * min(max(s / L, 0), 1); c = v_(G_X, G_C - G_RC * math.sin(f), G_A - G_RC * (1 - math.cos(f))); t = v_(0, -math.cos(f), -math.sin(f))
    return c + t * (s if s < 0 else max(s - L, 0)), t


def gaine_orange():
    """Grosse gaine en silicone, bouche presque verticale ouverte vers l'arriere : on voit d'en bas l'interieur noir et le dessous orange de la levre [V]."""
    n = 24; L = G_L; ri = G_R - .27; S, F = [], []
    for s in (-.60, 0, .74, 1.48, 2.22, 2.96, L - .20, L - .08): c, t = _axe_gaine(s); S.append(rond(c, t, G_R, n)); F.append("gaine_rouge")
    for s, r in ((L - .025, G_R - .035), (L, G_R - .10), (L - .02, ri + .05), (L - .12, ri), (L - .60, ri - .02)): c, t = _axe_gaine(s); S.append(rond(c, t, r, n)); F.append("gaine_rouge")
    for s in (1.95, -.10): c, t = _axe_gaine(s); S.append(rond(c, t, ri - .02, n)); F.append(NOIR)
    p = anneaux(S, F[1:-2] + [NOIR] * 2, lg=11.0); c, t = _axe_gaine(-.32); M = repere(c, t, (0, 0, -1))
    # collier sombre et ses trois fixations
    p = p + revolution([(-.24, G_R - .04), (-.24, G_R + .05), (-.21, G_R + .08), (.21, G_R + .08), (.24, G_R + .05), (.24, G_R - .04)], 20, "composite_noir", ferme=True).T(M)
    for th in (-52, 8, 68): p = p + (tige(-.32, .32, .085, 8, CADM).T(rot("X", 90)) + boite((-.12, .02), (-.16, .16), (-.12, .12), CADM) + six_pans(.25, .13, fin=CADM).T(rot("X", 90) @ tra(0, 0, .28))).T(M @ rot("Z", th) @ tra(G_R + .13, 0, 0))
    # embout metallique conique et depart du tuyau vers le haut : cache par la jambe, le capot et le panneau avant [E]
    S = [rond((G_X, y, G_A), (0, 1, 0), r, 14) for y, r in ((-12.95, G_R - .21), (-12.30, G_R - .21), (-11.95, 1.40), (-11.75, 1.15), (-10.60, 1.15))]; return p + anneaux(S, "alu_brut")


def cable_gaine():
    """Petit cable qui longe le bas de la bouche de la gaine et finit par une bille et un embout [V] (TBM 900) ; derriere la levre et de teinte sombre, car la photo de face du 960 (28kemb) ne montre rien de clair autour de la gaine rouge ; place et attaches [E]."""
    a = -75.22; B = tra(5.55, -17.33, 0) @ rot("Z", 29); p = balaye(souple([(6.95, -15.55, -75.12), (6.92, -16.0, a), (6.70, -16.42, a), (6.42, -16.60, a), (6.12, -16.76, a)], .5), .055, 6, "caoutchouc_noir"); M = B @ repere((.75, .22, a), (-1, 0, 0))          # B : couche contre l'arrondi de la levre, hors du passage de la fourche rentree
    p = p + revolution([(-.17, 0), (-.147, .085), (-.085, .147), (0, .17), (.085, .147), (.147, .085), (.17, 0)], 8, "acier_phosphate", seuil=60).T(M) + revolution([(.10, 0), (.10, .065), (.44, .065), (.44, .17), (1.02, .17), (1.02, 0)], 11, "acier_phosphate", seuil=40).T(M)
    # patte pliee qui tient l'embout, rivee dans la levre de la gaine
    q = [(0, 0, -74.12), (0, .015, -74.70), (0, .03, -75.02), (0, .10, -75.10), (0, .36, -75.11)]; return p + (anneaux([[(x + u, y + w * c, z + w * s) for u, w in ((-.17, -.022), (.17, -.022), (.17, .022), (-.17, .022))] for (x, y, z), c, s in zip(q, (1, 1, .9, .5, 0), (0, 0, .4, .85, 1))], "acier_phosphate") + rivet(.09, .05, VISS).T(repere((0, .025, -74.40), (0, 1, 0)))).T(B)


# ================================================================== paroi arriere : passe-cloison, tuyau d'angle
def _ovale(r, n=18):
    """Contour allonge vers la droite de l'avion : il contient les positions du tube a ressort d'un braquage a l'autre."""
    return [((X_TR if math.cos(t) > 1e-9 else X_TR - .63) + r * math.cos(t), var(Y_TR) + r * math.sin(t)) for t in (2 * math.pi * (i + .5) / n for i in range(n))]


def passe_cloison():
    """Passe-cloison de caoutchouc a deux levres [P] ; allonge et a fond rentre, pour que le tube s'y deplace au braquage sans couper les levres [E]."""
    P = [(-.045, 1.00), (.10, 1.00), (.135, .965), (.15, .915), (.235, .882), (.165, .845), (.22, .800), (.19, .755), (-.02, .750), (-.05, .730)]
    p = anneaux([[(x, y, z) for x, y in _ovale(r)] for z, r in P], CAOUT).T(MAR)
    for x, y in ((-6.35, -24.55), (-3.02, -24.55)): p = p + boulon(.34, .17, rond=1.3).T(MAR @ tra(x, var(y), .055))
    for x, y in ((-6.25, -20.6), (-4.15, -20.55), (-6.25, -25.30), (-2.6, -25.05), (.9, -24.95), (4.4, -24.95), (-3.05, -21.9)): p = p + vis_croix(.15, .03, VISS).T(MAR @ tra(x, var(y), .055) @ rot("Z", 31 * x))
    return p


def _bute(p):
    """Rabat dans l'epaisseur des toles ce qui en depasserait."""
    p.v[:, 0] = np.maximum(p.v[:, 0], -XI - .05); lim = fond(p.v[:, 1]) - .05; p.v[:, 2] = np.maximum(p.v[:, 2], lim); return p


def _bride(c, r, d, s):
    """Collier d'un tuyau sous le plafond : bande caoutchoutee, patte et vis ; c centre, d distance au plafond, s cote du tuyau."""
    p = revolution([(-.19, r - .02), (-.19, r + .07), (.19, r + .07), (.19, r - .02)], 10, CAOUT, ferme=True) + revolution([(-.10, r + .05), (-.10, r + .10), (.10, r + .10), (.10, r + .05)], 10, "inox", ferme=True); p = p.T(repere(c, (0, 0, 1), (-s, 0, 0)))
    return p + boite((-.5 * r - .185, .5 * r + .185), (-.12, .12), (-.03, .03), "inox").T(repere(c + (-s * (.5 * r + .385), d - .115, 0), (0, -1, 0), (1, 0, 0))) + six_pans(.24, .15, fin=VISS).T(repere(c + (-s * (r + .40), d - .14, 0), (0, -1, 0)))


def _passe_fil(x, y, r): return revolution([(-.09, r - .02), (-.09, r + .13), (0, r + .17), (.09, r + .13), (.09, r - .02)], 12, CAOUT, ferme=True).T(repere((x, y, A_PAN - .02), (0, 0, -1)))


def tuyau_droit():
    """Tuyau de droite : tube gris, raccord brillant et flexible noir dans l'angle du plafond [V], qui descend ensuite dans le coin arriere, avec son collier, sa coupelle creme et son manchon [P] [V].
    La video montre le haut, la photo officielle le bas : que ce soit un seul tuyau est une deduction [E]."""
    x, a, xd, d = -6.98, A_F + .54, -6.50, .50; yh = y_plaf(-84) - d; V = lambda pr, n, f, xx=-6.95, aa=A_F + .58: _bute(revolution(pr, n, f, seuil=50).T(repere((xx, 0, aa), (0, 1, 0), (1, 0, 0))))
    p = balaye(coude([(xd, yh, -79.4), (xd, yh - .02, -77.5), (xd, -10.74, -75.9), (xd, -10.74, -74.96)], [1.2, .7], 30), .30, 12, GRIS) + _passe_fil(xd, -10.74, .30)
    p = p + (revolution([(0, 0), (0, .36), (.04, .40), (.30, .40), (.34, .36), (.42, .36), (.42, 0)], 10, "inox") + six_pans(.86, .36, fin="inox", z0=.40) + six_pans(.74, .41, fin="inox", z0=.74).T(rot("Z", 27))).T(repere((xd, yh, -80.25), (0, 0, 1), (1, 0, 0)))
    C = coude([(xd, yh, -80.15), (xd, yh, A_F + .78), (x, -12.9, a), (x, -20.6, a)], [2.0, .9], 20); L = longueur(np.array(C)); p = p + balaye(C, np.interp(L, [8.5, 13.5], [.345, .30]), 13, FLEX, lg=8.0) + _bride(v_(xd, yh, -84.6), .345, d, -1)
    M = repere((x, -14.20, a), (0, -1, 0), (.55, 0, -.6)); p = p + revolution([(-.22, .17), (-.22, .28), (-.18, .35), (.18, .35), (.22, .28), (.22, .17)], 10, CAOUT, ferme=True).T(M) + revolution([(-.11, .32), (-.11, .38), (.11, .38), (.11, .32)], 10, "inox", ferme=True).T(M) + boite((.33, .77), (-.03, .03), (-.11, .11), "inox").T(M)
    p = p + six_pans(.25, .15, fin=VISS).T(repere(tuple((M @ v_(.62, .01, 0, 1))[:3]), tuple(M[:3, 1])))
    p = p + V([(-21.90, 0), (-21.88, .42), (-21.74, .58), (-21.48, .73), (-21.15, .80), (-20.30, .815), (-20.12, .77), (-20.02, .67), (-19.96, .46), (-19.80, .37), (-19.78, 0)], 15, "mastic_creme", aa=A_F + .60)          # coupelle creme : bas arrondi [V], haut cache par le ventre sur l'image [E]
    p = p + V([(-23.02, 0), (-23.02, .40), (-22.96, .45), (-22.66, .45), (-22.60, .41), (-22.46, .41), (-22.40, .45), (-21.95, .45), (-21.80, .40), (-21.80, 0)], 13, CAOUT)
    # bas du tuyau : il se deporte pour passer derriere le bout de la poutre des trappes, et sort par une petite platine
    p = p + balaye(coude([(-6.95, -22.9, A_F + .58), (-6.98, -23.35, A_F + .56), (-7.21, -23.95, A_F + .40), (-7.21, -25.49, A_F + .40)], .8, 30), .23, 10, FLEX)
    return p + bloc(rect(.62, .72, .10, -7.12, A_F + .52), 0, .06, .015, "alu_brut").T(repere((0, sol(7.12, A_F + .52, .095), 0), (0, 1, 0), (1, 0, 0)) @ np.diag([1, -1, 1, 1.0]))


def tuyau_gauche():
    """Tuyau de gauche, dans l'angle du plafond : tube gris et manchon noir [V] ; bouts et colliers [E]. Il entre a l'arriere dans le pan coupe par un passe-fils ovale."""
    x, r, d = 6.62, .43, .58; yh = y_plaf(-84) - d; m = norme((0, -.746, .666)); q = v_(x, PLAFOND[6][1], PLAFOND[6][0]); u = norme((0, -.03, -1)); o = v_(x, yh, -88.0); c = o + u * (((q - o) @ m) / (u @ m)); e = 1 / abs(u @ m)
    p = anneaux([rond((x, yh, a), (0, 0, -1), r, 14) for a in (-77.2, -82.5)] + [rond(o, (0, -.015, -1), r, 14), rond(c - m * .05, -m, (r, r * e), 14)], GRIS, lg=8.0)
    p = p + anneaux([rond(c + m * h, m, (r + g, r * e + g), 14) for h, g in ((-.04, .11), (.03, .11), (.08, .07), (.09, .02))], CAOUT) + _bride(v_(x, yh, -80.9), r, d, 1) + _bride(v_(x, yh, -86.0), r, d, 1)
    p = p + balaye(coude([(x, yh, -77.7), (x, yh, -77.25), (x, -10.84, -75.75), (x, -10.84, -74.96)], [.8, .5], 30), .41, 14, GRIS) + _passe_fil(x, -10.84, .41)
    C = coude([(x, yh, -77.6), (x, yh, -77.25), (x, -10.66, -75.95)], .8, 30); R = np.full(len(C), .52); R[0] = R[-1] = .47; return p + balaye(C, R, 14, CAOUT)


def tige_rotule():
    """Petite tige noire a rotule, tenue par une equerre sur le panneau avant : direction lue sur la photo officielle, profondeur [E]."""
    a, b = v_(-3.94, -10.90, A_PAN + .10), v_(-.59, -14.87, -71.5); d = norme(b - a); f = "acier_phosphate"; B = repere(a - (0, 0, .02), (0, 0, 1))
    p = balaye([a + d * .10, b - d * .30], .155, 8, f) + tige(-1.35, -.55, .235, 8, f, .03).T(repere(b, d)) + six_pans(.46, .24, fin=f).T(repere(b - d * 1.62, d))
    s = [(.41 * math.sin(math.radians(t)), .41 * math.cos(math.radians(t))) for t in np.linspace(-90, 90, 8)]; s[0] = (s[0][0], 0); s[-1] = (s[-1][0], 0); p = p + revolution(s, 13, f, seuil=60).T(repere(b, d))
    q = tige(.05, .42, .30, 8, f).T(repere(B[:3, 3], d)); q.v[:, 2] = np.maximum(q.v[:, 2], A_PAN + .11)
    return p + bloc(rect(1.1, 1.1, .2), -.01, .10, .03, f).T(B) + q + aux(six_pans(.22, .14, fin=VISS), [(.38, .38), (-.38, .38), (.38, -.38), (-.38, -.38)], .09).T(B)


def fil_paroi():
    """Fil brillant qui sort de la fente de la paroi droite et descend vers le bord de l'ouverture [V]."""
    q = lambda a, y, w: (-XI + w, y, a); P = souple([q(-78.10, -21.2, -.25), q(-78.16, -21.75, .10), q(-78.45, -22.6, .20), q(-78.70, -23.3, .16), q(-78.80, -24.0, .15), q(-78.82, -24.75, .20)], .5); a, t = au_long(P, 1.9)
    return balaye(P, .045, 6, VISS) + revolution([(-.10, .035), (-.10, .09), (.10, .09), (.10, .035)], 8, CAOUT, ferme=True).T(repere(a, t)) + rivet(.10, .06, "acier_nu").T(MPD @ tra(83.4, -18.1, .07))


# ================================================================== seuil avant
def seuil():
    """Traverse blanche du bord avant de l'ouverture, juste devant le bord : les trappes fermees arrivent a K.A_AVANT - 0,06.
    Son joint porte sur le bord replie du capot (0,28 au-dessus de la peau) ; l'aile passe au-dessus des ecrous des fixations du capot (0,50)."""
    X = np.array([-5.75, -4.0, -2.0, 0, 2.0, 4.0, 5.75]); a0, am = K.A_AVANT + .05, K.A_AVANT + .25; S = lambda q: [[(x, y_peau(x, am) + h, a0 + d) for d, h in q] for x in X]
    p = anneaux(S([(0, .52), (.52, .52), (.52, .605), (.13, .605), (.09, .64), (.09, 1.32), (.12, 1.355), (.42, 1.355), (.42, 1.42), (.03, 1.42), (0, 1.39)]), BLANC) + anneaux(S([(.02, .292), (.12, .292), (.12, .55), (.02, .55)]), CAOUT)
    # levre souple du joint, couchee vers l'arriere au-dessus du bord des trappes fermees : de dehors, la fente de devant reste sombre [E] ; elle se retire devant les charnieres
    k = np.interp(np.abs(X2 := np.array([-5.75, -5.2, -4.85, -2.6, 0, 2.6, 4.85, 5.2, 5.75])), [4.85, 5.2], [1.0, .30]); p = p + anneaux([[(x, y_peau(x, am) + h, a0 + (d * f if d < -.03 else d)) for d, h in ((.05, .36), (-.025, .36), (-.028, .225), (-.27, .212), (-.285, .19), (-.27, .172), (-.012, .172), (.004, .29), (.05, .30))] for x, f in zip(X2, k)], CAOUT)
    for x in np.linspace(-5.0, 5.0, 6): p = p + vis_croix(.14, .03, VISS).T(repere((x, y_peau(x, am) + .98, a0), (0, 0, -1), (1, 0, 0)) @ rot("Z", 47 * x))
    return p


# ================================================================== ventre
XV, A0V, A1V, RV = K.BANDE_VENTRE["x"], A_VIR - .04, K.BANDE_VENTRE["a"][1], .8
PURGE = (11.0, -89.4)


def _contour_ouverture():
    """Bord de l'ouverture du ventre, de l'avant gauche a l'avant droit, puis le point correspondant du bord exterieur ; nc = points de chaque cote. Echancrure de 0,2 devant la charniere arriere des trappes [P]."""
    a9 = K.A_PUITS_AR; x9 = K.paroi_puits(-90.0); q0, q1 = (K.A_AVANT + f * (K.A_ARRIERE - K.A_AVANT) for f in K.CHARNIERES[2]); L = [(A0V, 0), (-79.3, 0), (q0 + .26, 0), (q0 + .10, .20), ((q0 + q1) / 2, .20), (q1 - .10, .20), (q1 - .26, 0), (-87.6, 0), (-89.3, 0), (a9 + RV, 0)]
    C = [(K.paroi_puits(a) + d, a) for a, d in L]; E = [(XV, a) for a in np.linspace(A0V, a9 - 1.6, len(L))]
    for i, t in enumerate((18, 36, 54, 72)): t = math.radians(t); C.append((x9 - RV + RV * math.cos(t), a9 + RV - RV * math.sin(t))); E.append([(XV, a9 - 3.4), (XV, A1V), (12.9, A1V), (10.6, A1V)][i])
    for x, xe in zip((x9 - RV, 4.4, 2.8, 1.4), (8.4, 6.0, 3.9, 1.9)): C.append((x, a9)); E.append((xe, A1V))
    C.append((0.0, a9)); E.append((0.0, A1V)); C += [(-x, a) for x, a in C[-2::-1]]; E += [(-x, a) for x, a in E[-2::-1]]; return np.array(C), np.array(E), len(L)


def ventre():
    """Peau du ventre en U autour de l'ouverture : noire dehors, kaki dedans, bord de l'ouverture replie vers le haut."""
    C, E, nc = _contour_ouverture(); n = len(C); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; N = np.stack([-d[:, 1], d[:, 0]], 1); N[:nc] = (1, 0); N[-nc:] = (-1, 0); N = np.where(((E - C) * N).sum(1)[:, None] > 0, N, -N)      # normale dans le plan, vers la matiere
    s = np.array([0, .13, .38, .68, 1.0]); B = C + .10 * N; G = B[:, None] + (E - B)[:, None] * s[None, :, None]; m = len(s); face = lambda x, a, q: v_(x, y_peau(x, a) - q, a)      # q < 0 : au-dessus
    V, F, UV, M, I = trouee(G, face, EP, (VENTRE, KAKI), (*PURGE, .93, 24)); V = [np.array(v) for v in V]; o = len(V)
    R = [(.035, .012), (.008, .045), (0, .09), (0, .18), (.02, .20), (.08, .20), (.10, .18)]; k = len(R)                                  # bord replie : (retrait dans le plan, hauteur) ; 0,09 de plus au bord arriere, ou aucune corniere ne passe
    for t in range(n):
        for q, h in R: x, a = C[t] + q * N[t]; a = min(a, A0V) if t in (0, n - 1) else a; V.append(v_(x, y_peau(x, a) + h + (.09 * float(np.interp(-C[t, 1], [-K.A_PUITS_AR - .8, -K.A_PUITS_AR - .2], [0, 1])) if h > .1 else 0), a))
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
    """Panneau visse a contour de mastic noir, perce pour la purge [V]. L'avion complet montre a sa place la peau du fuselage."""
    C = np.array(PANNEAU); n = len(C); lg = longueur(np.c_[C, np.zeros(n)]); E = np.stack([np.full(n, XV - .04), -78.90 + (lg / lg[-1]) * -13.57], 1); s = np.array([0, .22, .5, .78, 1.0]); G = C[:, None] + (E - C)[:, None] * s[None, :, None]; m = len(s)
    V, F, UV, M, I = trouee(G, lambda x, a, q: point_peau(x, a, .022 + q), .045, (VENTRE, VENTRE), (*PURGE, .93, 24), 80.0); B = _perim(n, m); t = 0.0
    for k in range(len(B)): a, b = B[k], B[(k + 1) % len(B)]; l = math.dist(G[a], G[b]); F.append((I(*a), I(*a, 1), I(*b, 1), I(*b))); UV.append([(1300 + t, 0), (1300 + t, .045), (1300 + t + l, .045), (1300 + t + l, 0)]); M.append(VENTRE); t += l + (50 if k % 12 == 11 else 0)
    p = Piece().ajoute(np.array(V), F, UV, M); p = p + balaye([point_peau(x, a, .004) for x, a in C], .055, 5, MASTIC, aplat=(.45, 1.0, (0, 1, 0)))
    return p


def purge():
    """La purge : disque blanc perce dans un logement rond noir [V]. Elle reste sur l'avion complet, dans le trou de la peau du fuselage."""
    Mp = sur_peau(*PURGE, .022); p = revolution([(-.50, 0), (-.50, .92), (-.03, .92), (-.03, 1.00), (.018, 1.01), (.035, .97), (.035, .90), (.0, .865), (-.36, .84), (-.36, 0)], 20, NOIR, seuil=40).T(Mp)
    return p + revolution([(-.40, 0), (-.40, .34), (-.14, .34), (-.14, .70), (-.08, .745), (.02, .745), (.07, .70), (.085, .60), (.085, .27), (.06, .245), (-.02, .235), (-.02, 0)], 20, "peinture_blanche").T(Mp)


def drains():
    """Bouton noir en champignon au centre de la purge, et petit tube derriere le panneau : vus de profil sous un TBM 960 (F-HAHF) [P], et a la meme place d'en dessous [V]. Tailles [E]."""
    p = revolution([(-.05, 0), (-.05, .10), (.09, .10), (.13, .235), (.155, .272), (.20, .28), (.255, .25), (.30, .16), (.31, 0)], 12, "acier_phosphate", seuil=50).T(sur_peau(*PURGE, .022)); M = sur_peau(9.85, -92.57)
    p = p + revolution([(-.045, .085), (-.045, .13), (.155, .13), (.17, .115), (.17, .095), (.155, .085)], 10, "acier_phosphate", ferme=True).T(M @ rot("X", -14)) + revolution([(.03, 0), (.03, .10), (.07, .10), (.07, 0)], 10, NOIR).T(M @ rot("X", -14))
    return p + revolution([(-.05, 0), (-.05, .27), (.015, .27), (.04, .235), (.06, .16), (.06, 0)], 10, CAOUT, seuil=50).T(M)


def vis_ventre():
    """Vis cruciformes de la peau : le long de l'ouverture, du joint avant et du panneau [V]."""
    P = []; pose = lambda x, a, d=0.0, r=.165: P.append(vis_croix(r, .03).T(sur_peau(x, a, d) @ rot("Z", 53 * x + 29 * a)))
    for c in (1, -1):
        for a in (-79.4, -83.3, -86.9, K.A_PUITS_AR + 1.8): pose(c * (K.paroi_puits(a) + (.62 if -85.5 < a < -81.2 else .45)), a)
        for x in (9.0, 12.6): pose(c * x, A0V - .45)
        for x in (3.0, 5.9): pose(c * x, K.A_PUITS_AR - .45)
    pose(0.0, K.A_PUITS_AR - .45)
    for x, a in ((13.59, -79.35), (11.31, -79.93), (10.34, -81.93), (9.92, -84.1), (9.77, -86.43), (9.62, -88.55), (10.6, -91.1), (12.4, -91.9), (14.1, -92.05)): pose(x, a, .022)
    return somme(P)


# ================================================================== visserie du caisson (niveau le plus fin seulement)
def visserie():
    P = []; r = rivet()
    # paroi droite, puis son symetrique
    Q = [(79.35, y, .055) for y in np.arange(-10.6, -24.4, -1.95)] + [(86.32, y, .055) for y in np.arange(-10.6, -24.4, -1.9)] + [(87.55, y, .055) for y in np.arange(-11.3, -24.4, -1.9)] + [(75.42, y, .08) for y in (-11.2, -15.2, -17.2, -19.2, -21.2, -23.4)]
    Q += [(u, y_plaf(-u) - .68, .115) for u in np.arange(76.0, -.5 - A_CO, 1.75)] + [(u, sol(XI, -u, .42), .06 if u < 86.6 else .055) for u in (80.4, 82.2, 84.0, 85.6, 88.4, -2.1 - A_F)]
    for u, v, w in Q:
        if not (75 < u < 77.1 and -16.2 < v < -13.6) and not (86 < u < 88 and -15.2 < v < -9.7): P.append(r.T(MPD @ tra(u, v, w)))                    # place de l'embase de l'oeil arriere du verin et de la platine des raccords
        P.append(r.T(SYM @ MPD @ tra(u, v, w)))
    # plafond : le long des plis et du joint lace ; cinq fixations sombres lues sur la video
    for a, d in ((-77.12, .03), (-80.18, .01), (-86.42, .02), (-87.46, .02), (A_CO + .30, .01)):
        for x in np.arange(-5.4, 5.5, 1.8): P.append(r.T(repere((x, y_plaf(a) - d, a), (0, -1, 0))))
    for x, a in ((5.30, -77.55), (3.68, -76.98), (-.09, -78.98), (5.36, -79.40), (-3.26, -78.64)): P.append(revolution([(-.02, 0), (-.02, .13), (.05, .13), (.085, .08), (.085, 0)], 8, "acier_phosphate").T(repere((x, y_plaf(a) - .055, a), (0, -1, 0))))
    # paroi arriere : joint haut, bords du matelas
    for x in np.arange(-5.4, 6.0, 1.9): P.append(r.T(MAR @ tra(x, var(Y_F - .30), .065)))
    for x in (-5.9, -4.6, 1.9, 3.7, 5.5): P.append(r.T(MAR @ tra(x, var(Y_JOINT(x) + .30), .065)))
    # panneau avant : talon du bourrelet
    for x in np.linspace(-5.3, 5.3, 7): P.append(six_pans(.26, .12, fin=VISS).T(MAV @ tra(-x, -11.40, .06) @ rot("Z", 23 * x)))
    return somme(P)


def pieces():
    d = lambda p, nom, lib, ref, ecl, angle=50.0, **k: dict(p=lisse(propre(p), angle), nom=nom, os_="FIXE", libelle=lib, ref=ref, eclate=ecl, atlas="S", **k)
    return [
        d(somme([plafond(), paroi(-1), paroi(1), paroi_arriere()]), "PUITS_CAISSON", "Caisson du puits du train avant : plafond, parois et fond matelassés, peinture kaki", "[V] [P] ; paroi gauche [E]", (0, 13, -7), densite=.6),
        d(cornieres(), "PUITS_CORNIERES", "Cornières d'angle du caisson, entre plafond, parois et fond", "[E]", (0, 9, -5), densite=.7, niv=3),
        d(raidisseurs(), "PUITS_RAIDISSEURS", "Cadres et lisses qui raidissent le caisson par l'extérieur", "[E]", (0, 18, -7), densite=.5, niv=3),
        d(panneau_avant(), "PUITS_PANNEAU_AV", "Panneau derrière la cloison pare-feu, autour de l'ouverture du puits", "[V] ; contour suivant la cloison", (0, 9, -1), densite=.7),
        d(cadre(), "PUITS_CADRE", "Encadrement de l'ouverture : cornière rivée et liseré clair du bord supérieur", "[V] liseré ; cornière [E]", (0, 4, -3), densite=1.0),
        d(bourrelet(), "PUITS_BOURRELET", "Gros bourrelet matelassé sous le bord avant du plafond", "[V] ; bouts [E]", (0, 7, -5), densite=1.0),
        d(joint_lace(), "PUITS_JOINT_LACE", "Joint transversal lacé entre les deux matelas du caisson", "[V] paroi droite ; plafond et gauche [E]", (0, 10, -9), 75, densite=1.2, niv=2),
        d(platine(), "PUITS_PLATINE", "Platine vissée qui porte les raccords des flexibles du vérin, sur la paroi droite", "[E]", (-4, 5, -9), densite=1.0, niv=3),
        d(mastic(), "PUITS_MASTIC", "Cordons de mastic noir au pied des parois", "[V] à droite ; [E] à gauche", (0, 3, -9), 60, densite=.8, niv=2),
        d(gaine_orange(), "PUITS_GAINE_ORANGE", "Grosse gaine en silicone rouge, bouche ouverte vers l'arrière, avec son collier et son embout métallique", "[V] ; place en largeur [F], embout [E]", (5, 8, 5), densite=1.0),
        d(cable_gaine(), "PUITS_CABLE", "Petit câble sombre derrière la lèvre, au bas de la bouche de la gaine", "[V] TBM 900 ; profondeur et attaches [E]", (6, 3, 6), 62, densite=1.2, niv=2),
        d(passe_cloison(), "PUITS_PASSE_CLOISON", "Passe-cloison en caoutchouc du tube à ressort de la direction, boulons et vis de sa plaque", "[P] ; forme allongée pour le débattement du tube [E]", (-3, 0, -13), densite=1.2),
        d(tuyau_droit(), "PUITS_TUYAU_D", "Tuyau de droite : tube gris, raccord, puis flexible noir qui descend dans le coin arrière avec sa coupelle crème et son manchon", "[V] haut ; [P] bas ; continuité et colliers [E]", (-9, 6, -6), 40, densite=1.0),
        d(tuyau_gauche(), "PUITS_TUYAU_G", "Tuyau de gauche, dans l'angle du plafond : tube gris et manchon noir", "[V] ; bouts et colliers [E]", (9, 8, -3), densite=1.0),
        d(tige_rotule(), "PUITS_TIGE_ROTULE", "Petite tige noire à rotule", "[P] ; profondeur et attache [E]", (-4, 6, 3), 40, densite=1.1, niv=3),
        d(fil_paroi(), "PUITS_FIL", "Fil métallique qui sort de la fente de la paroi droite", "[V]", (-5, 1, -3), 62, densite=1.0, niv=1),
        d(seuil(), "PUITS_SEUIL_AV", "Traverse blanche du bord avant de l'ouverture, sur son joint", "[E]", (0, 3, 8), densite=1.0, niv=3),
        d(visserie(), "PUITS_VISSERIE", "Rivets et fixations du caisson", "[E] ; cinq fixations du plafond [V]", (0, 11, -7), densite=1.0, niv=1),
        d(ventre(), "VENTRE_ARRIERE", "Peau du ventre derrière le capot, autour de l'arrière du puits", "forme commune ; bord replié [V] [E]", (0, -6, -8), densite=.25),      # ces trois pieces ne servent que sans le fuselage : elles ne prennent pas la place des autres dans la planche
        d(panneau_purge(), "VENTRE_PANNEAU_PURGE", "Panneau vissé à contour de mastic, à gauche du puits", "[V]", (4, -8, -8), densite=.35, niv=3),
        d(purge(), "VENTRE_PURGE", "Purge à disque blanc dans son logement noir, à gauche du puits", "[V]", (4, -8.5, -8), densite=.8, niv=3),
        d(drains(), "VENTRE_DRAINS", "Bouton de purge et petit tube sous le ventre", "[P] TBM 960 ; tailles [E]", (3, -9, -8), densite=1.2, niv=3),
        d(vis_ventre(), "VENTRE_VIS", "Vis cruciformes de la peau du ventre", "[V] sur le panneau ; ailleurs [E]", (0, -9, -8), 40, densite=.5, niv=1),
    ]
