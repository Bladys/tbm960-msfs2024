# -*- coding: utf-8 -*-
"""Module « câble » du groupe de parc : câble 2 x 4/0 rangé sur deux crochets, câble déroulé jusqu'à l'avion (partie fixe et partie souple), fiche MS25488 à trois douilles.

Les tracés (équilibre d'un câble lourd) et les mouvements sont dans mouv_gpu_cable.py ; ici on habille les tracés.
Repère d'une paire de brins : T vers la fiche, N vers le brin A (négatif, à droite du chariot), B = T x N. Repère de la fiche : origine au centre de la face avant, X vers la douille négative, Y épaisseur, Z vers le câble."""
import math
import numpy as np
import cotes_gpu as G, mouv_gpu_cable as C, mouvement as K, fonte as c
from geo import *
from formes import repere, rect, rentre, bloc, balaye, coude, adouci, manchon, norme
from famille import BUDGET

RP = .680                                                                        # rayon aux arêtes d'un brin à six pans, normales lissées ; méplats dessous et dessus à .589 : le câble posé touche le sol à .013 in près
GAINE, TRACEUR = "gpu_gaine", "gpu_traceur"
L_TOT = C.L_SOL; S_J = C.PAS * (len(C.FIXE) - 1)                                 # longueur de la bouche à la fiche ; abscisse de la jonction fixe / souple
E_BOUCHE, E_LIE, E_FICHE = 34.0 / G.IN, C.ECART, .80                             # demi-écart des deux brins : à la bouche, liés, à l'entrée de la fiche


L_FRETTE, L_TIRET = .95, .80


def lis(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


# ================================================================== tracés : abscisse s -> centre, tangente, direction du brin A, demi-écart
def ecart(s, L): return E_LIE + (E_BOUCHE - E_LIE) * (1 - lis(s / 11.0)) + (E_FICHE - E_LIE) * lis((s - (L - 9.0)) / 8.0)


def plie(T): T = T / np.linalg.norm(T, axis=1)[:, None]; return np.degrees(np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1)))      # angle entre tangentes successives


class Trace:
    """courbe à tangente continue par des points donnés, prolongée tout droit aux deux bouts"""
    def __init__(o, P, s, a, b, plan):
        o.P, o.s, o.plan = np.asarray(P, float), np.asarray(s, float), plan; o.D = C.pentes(o.P, o.s, a, b)

    def point(o, u):
        u = np.atleast_1d(np.asarray(u, float)); v = np.clip(u, o.s[0], o.s[-1]); X = C.courbe(o.P, o.s, o.D, v); return X + (np.minimum(u - o.s[0], 0)[:, None] * o.D[0] + np.maximum(u - o.s[-1], 0)[:, None] * o.D[-1])

    def rep(o, u):
        """centre, tangente, normale (vers le brin A)"""
        u = np.atleast_1d(np.asarray(u, float)); X = o.point(u); T = o.point(u + .02) - o.point(u - .02); T /= np.linalg.norm(T, axis=1)[:, None]; N = o.plan(T); return X, T, N


a_plat = C.cotes_a_plat                                                          # câble posé : les deux brins côte à côte sur le sol
def en_boucle(T): N = np.cross(T, [0, 0, 1.0]); return N / np.linalg.norm(N, axis=1)[:, None]      # câble rangé : les deux brins l'un au-dessus de l'autre, dans le plan des boucles


_X0 = np.array([m[:3, 3] for m in C.OS_SOL])
SOL = Trace(np.vstack([C.FIXE, _X0[1:]]), np.r_[np.arange(len(C.FIXE)) * C.PAS, S_J + C.S_OS[1:]], C.DIR_SORTIE, C.CAP_SOL, a_plat)      # tout le câble déroulé, fiche au sol
_sr = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C.RANGE, axis=0), axis=1))]; RANGE = Trace(C.RANGE, _sr, C.DIR_SORTIE, np.array([0, -1.0, 0]), en_boucle); L_RANGE = float(_sr[-1])


def anneaux(tr, s0, s1, ang, lmax, forces=(), etats=()):
    """abscisses des anneaux entre s0 et s1 : un pas court là où le câble tourne (ang degrés au plus), long en ligne droite ; forces : abscisses imposées ; etats : états de la chaîne souple dont la pliure compte aussi"""
    F = sorted({s0, s1, *[q for q in forces if s0 < q < s1]}); S = [s0]
    for a, b in zip(F[:-1], F[1:]):
        u = np.linspace(a, b, max(9, int((b - a) * 8))); T = tr.rep(u)[1]; k = np.max([plie(T)] + [plie(np.gradient(K.deforme("CABLE", v, tr.point(u)), axis=0)) for v in etats], 0); w = np.r_[0, np.cumsum(np.maximum(k / ang, np.diff(u) / lmax))]; n = max(1, math.ceil(w[-1] - .15)); S += list(np.interp(np.linspace(0, w[-1], n + 1)[1:], w, u))
    return np.array(S)


# ================================================================== habillage
def brin(tr, S, cote, ec, n=6, fin=GAINE, r=RP, bloc_=10.5):
    """un brin gainé : anneaux à n pans aux abscisses S, un méplat tourné vers B et -B (dessous et dessus) ; rend (Piece, sommets (anneaux, pans, 3))"""
    X, T, N = tr.rep(S); B = np.cross(T, N); Q = X + cote * ec(S)[:, None] * N; d = np.diff(Q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; t = np.vstack([d[0], norme_l(d[1:] + d[:-1]), d[-1]]); x = norme_l(N - (N * t).sum(1)[:, None] * t); y = np.cross(t, x)
    a = 2 * np.pi * np.arange(n) / n; V = Q[:, None] + r * (np.cos(a)[None, :, None] * x[:, None] + np.sin(a)[None, :, None] * y[:, None]); m = len(S); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; F, UV = [], []; per = 2 * np.pi * r; k = 0; deb = 0.0
    for i in range(m - 1):
        if L[i + 1] - deb > bloc_ and i: k += 1; deb = L[i]
        for j in range(n): q = (j + 1) % n; u0, u1 = per * j / n + 60 * k, per * (j + 1) / n + 60 * k; F.append((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j)); UV.append([(u0, L[i] - deb), (u1, L[i] - deb), (u1, L[i + 1] - deb), (u0, L[i + 1] - deb)])
    for i, sg in ((0, -1), (m - 1, 1)): q = [i * n + j for j in range(n)][::sg]; F.append(tuple(q)); UV.append([(9000 + 50 * sg + r * math.cos(a[z % n]), r * math.sin(a[z % n])) for z in q])
    p = Piece().ajoute(V.reshape(-1, 3), F, UV, fin); return p, V


def norme_l(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def tirets(V, S, pans, abs_, haut=.012, larg=.29, biais=.045, etats=()):
    """tirets rouges tissés dans la gaine : petites bandes un peu en biais, posées sur les pans donnés du brin ; pans : liste, ou fonction de l'abscisse.
    Chacune tient dans un seul tronçon du brin. etats : états de la chaîne souple où l'on mesure de combien la bande s'enfoncerait quand le câble se plie ; elle est posée d'autant plus haut."""
    n = V.shape[1]; l_pan = np.linalg.norm(V[0, 1] - V[0, 0]); w, e = larg / l_pan / 2, biais / l_pan; X, UB, UV = [], [], [(0, 0), (larg, 0), (larg, L_TIRET), (0, L_TIRET)]
    for s in abs_:
        i = int(np.clip(np.searchsorted(S, s, side="right") - 1, 0, len(S) - 2)); l = S[i + 1] - S[i]; d = min(L_TIRET, l - .12) / 2; m = min(max(s, S[i] + d + .06), S[i + 1] - d - .06); b0, b1 = ((m - d - S[i]) / l, (m + d - S[i]) / l) if l > L_TIRET + .02 else (0, 1)      # tronçon fait pour lui : il en prend toute la longueur
        for j in (pans(s) if callable(pans) else pans): X.append((V[i, j], V[i, (j + 1) % n], V[i + 1, (j + 1) % n], V[i + 1, j])); UB.append(((.5 - w - e, b0), (.5 + w - e, b0), (.5 + w + e, b1), (.5 - w + e, b1), (.5, (b0 + b1) / 2)))
    X, UB = np.array(X), np.array(UB); u, v = UB[..., :1], UB[..., 1:]
    plan = lambda Q: (Q[:, None, 0] * (1 - u) + Q[:, None, 1] * u) * (1 - v) + (Q[:, None, 3] * (1 - u) + Q[:, None, 2] * u) * v      # points de la bande sur le pan (a, b, c, d)
    normale = lambda Q: norme_l(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); P = plan(X); h = np.full(len(X), haut)
    for et in etats:
        D = K.deforme("CABLE", et, np.concatenate([X, P], 1).reshape(-1, 3)).reshape(len(X), 9, 3); h = np.maximum(h, ((plan(D[:, :4]) - D[:, 4:]) * normale(D[:, :4])[:, None]).sum(2).max(1) + .009)
    W = (P[:, :4] + h[:, None, None] * normale(X)[:, None]).reshape(-1, 3); return Piece().ajoute(W, [tuple(range(4 * z, 4 * z + 4)) for z in range(len(X))], [UV] * len(X), TRACEUR)


def frette(tr, s, ec, sol=False, l=L_FRETTE, r=.735, fin="caoutchouc_noir"):
    """manchette thermorétractable qui lie les deux brins : contour en stade, bords tombants ; sol : dessous écrasé sur le sol"""
    X, T, N = tr.rep([s]); e = float(ec(np.array([s]))[0]); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = N[0], np.cross(T[0], N[0]), T[0], X[0]
    C_ = [(math.cos(a), math.sin(a)) for a in np.radians([-90, -60, 0, 60, 90])]                                      # mêmes arêtes que les brins à six pans : épaisseur constante
    def stade(r_): return [(e + r_ * x, r_ * y) for x, y in C_] + [(-e - r_ * x, -r_ * y) for x, y in C_]
    Z = [(-l / 2, RP + .012), (-l / 2 + .16, r), (l / 2 - .16, r), (l / 2, RP + .012)]; k = 10; V = [(x, y, z) for z, q in Z for x, y in stade(q)]; F, UV = [], []; hz = 0.0
    for i in range(3):
        dz = math.dist((Z[i][0], Z[i][1]), (Z[i + 1][0], Z[i + 1][1])); arc = 0.0
        for j in range(k): q = (j + 1) % k; la = math.dist(V[k + j][:2], V[k + q][:2]); F.append((i * k + j, i * k + q, (i + 1) * k + q, (i + 1) * k + j)); UV.append([(arc, hz), (arc + la, hz), (arc + la, hz + dz), (arc, hz + dz)]); arc += la
        hz += dz
    for i, sg in ((0, -1), (3, 1)): q = [i * k + j for j in range(k)][::sg]; F.append(tuple(q)); UV.append([(30 + 10 * sg + V[z][0], V[z][1]) for z in q])
    p = Piece().ajoute(V, F, UV, fin).T(M)
    if sol: p.v[:, 1] = np.maximum(p.v[:, 1], .003)
    return p


# ================================================================== fiche MS25488 à trois douilles
NEZ_L, NEZ_R = 1.493, .656                                                       # nez ovale : demi-longueur et rayon des bouts (norme : 2,986 x 1,312 in, soit 75,8 x 33,3 mm)
DOUILLES = ((1.0, .250, .310), (0.0, .250, .310), (-1.0, .180, .240))            # abscisse, rayon du trou, rayon du logement : négatif, positif, petite broche de commande
def stade(l, r, k=8): return [(l - r + r * math.cos(a), r * math.sin(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, k + 1)] + [(-l + r - r * math.cos(a), -r * math.sin(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, k + 1)]
def cadre(x0, x1, y, r, pas=15): k = round(90 / pas); return [(cx + r * math.cos(b), cy + r * math.sin(b)) for cx, cy, a in ((x1 - r, r - y, -90), (x1 - r, y - r, 0), (x0 + r, y - r, 90), (x0 + r, r - y, 180)) for b in np.radians(np.linspace(a, a + 90, k + 1))]      # rectangle à coins ronds, 4 (k + 1) points


def champ_fiche(nez=True):
    """corps de caoutchouc moulé : nez, collerette de garde, taille à panneau creux, collerette arrière, bossage de détrompage, oeil de l'anneau"""
    I = np.eye(4); f = c.prisme(stade(NEZ_L, NEZ_R, 12), I, .33 if nez else 2.2, 4.6, r=.03); tail = c.prisme(cadre(-1.50, 1.52, .735, .30), I, 4.4, 7.95, r=.05)
    f = c.union(f, tail, r=.05); g1 = c.prisme(cadre(-1.70, 1.98, .925, .42), I, 4.30, 5.12, r=.11); g2 = c.prisme(cadre(-1.70, 1.98, .925, .46), I, 6.92, 7.62, r=.11); f = c.union(f, g1, g2, r=.09)
    f = c.union(f, c.capsule((-1.42, 0, 5.02), (-1.30, 0, 5.02), .50), r=.06); f = c.union(f, c.cylindre((2.05, -.24, 7.27), (2.05, .24, 7.27), .30, ch=.06), r=.08); f = c.moins(f, c.cylindre((2.10, -1, 7.27), (2.10, 1, 7.27), .135), r=.03)
    for s in (1, -1): f = c.moins(f, c.prisme(rect(2.06, 1.30, .16, 0, 6.02), PANNEAU(s), -.05, .30, r=.012), r=.02)                     # panneau en creux de .05 in sur les deux grandes faces
    if nez: f = c.moins(f, *[c.cylindre((x, 0, -.5), (x, 0, 1.45), r + .045, ch=.01) for x, _, r in DOUILLES])
    return f


def PANNEAU(s):
    """repère d'une grande face de la taille : X le long des douilles, Y vers le câble, Z sortant (du côté s de l'épaisseur)"""
    M = np.eye(4); M[:3, 0] = (-s, 0, 0); M[:3, 1] = (0, 0, 1); M[:3, 2] = (0, s, 0); M[:3, 3] = (0, s * .735, 0); return M


def corps(nom, M, triangles, nez=True):
    o = c.coule(champ_fiche(nez), (-2.0, -1.0, .3 if nez else 2.1), (2.5, 1.0, 8.05), nom, triangles=triangles, fin="caoutchouc_noir", M=M, pas=.036); me = o.data; N = np.zeros(3 * len(me.loops)); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3)
    A = np.array([(a[0], -a[2], a[1]) for a in M[:3, :3].T])                    # axes de la fiche dans le repère de Blender
    for q in me.polygons:                                                       # grandes faces planes : normale de la face, pour que l'arrondi des raccords ne déteigne pas sur elles
        if q.area > .10 * .0254 ** 2 and np.abs(A @ np.array(q.normal)).max() > .9985:
            for i in q.loop_indices:
                if N[i] @ np.array(q.normal) > .80: N[i] = q.normal
    me.normals_split_custom_set(N.tolist()); me.update(); return o


def tete():
    """insert dur rouge de la face avant, percé de trois logements chanfreinés"""
    S = np.diag([-1.0, 1, -1, 1]); return bloc([(-x, y) for x, y in stade(NEZ_L - .006, NEZ_R - .004, 8)][::-1], -.36, 0, .07, "gpu_rouge", trous=[cercle(-x, 0, r, 10) for x, _, r in DOUILLES]).T(S)


def douilles():
    """trois douilles de cuivre argenté, en retrait de .12 in derrière la face avant ; alésage plus profond que la broche (1,41 in)"""
    return somme([revolution([(1.52, 0), (1.52, r), (.12, r), (.12, R - .012), (1.60, R - .012), (1.60, 0)], 10, "inox_poli").T(tra(x, 0, 0)) for x, r, R in DOUILLES])


def serre_cables(n=10):
    """deux manchettes annelées d'où sortent les brins"""
    P = [(7.80, 0), (7.80, .79), (8.12, .79), (8.20, .69), (8.28, .785), (8.62, .785), (8.70, .68), (8.78, .775), (9.14, .775), (LF, .715), (LF, 0)] if n > 8 else [(7.80, 0), (7.80, .79), (8.30, .79), (8.42, .68), (8.54, .785), (9.10, .785), (LF, .72), (LF, 0)]
    p = revolution(P, n, "caoutchouc_noir", seuil=30); return lisse(p.T(tra(E_FICHE, 0, 0)) + p.T(tra(-E_FICHE, 0, 0)), 42 if n > 8 else 50)


LF = C.LF
def mis(p, M): return lisse(p.T(M), getattr(p, "angle", 35.0)) if isinstance(p, Piece) else p      # déplace une pièce en gardant son angle de lissage


def bague(z0=7.13, z1=7.41):
    """bague rouge de repérage sur la collerette arrière"""
    return bloc(cadre(-1.70 - .022, 1.98 + .022, .925 + .022, .46, 45), z0, z1, .02, "gpu_rouge", bas=.02)


def anneau(cx, cz, n=18, chute=0.0):
    """anneau de traction en fil d'acier, passé dans l'oeil de la collerette arrière ; chute : angle dont il retombe sous le plan de la fiche"""
    o = np.array([2.08, 0, 7.27]); u = norme(np.array([cx, 0, cz]) - o); y = np.array([0, 1.0, 0]); b = math.radians(chute); u, y = u * math.cos(b) - y * math.sin(b), y * math.cos(b) + u * math.sin(b)
    return lisse(revolution([(.09 * math.sin(math.pi * i / 2), .80 + .09 * math.cos(math.pi * i / 2)) for i in range(4)], n, "inox", ferme=True, seuil=100).T(repere(o + .80 * u, y, u)), 100)


def habille(sections, fins):
    """peau tendue sur une suite de contours (z, points) de même nombre de points, fermée aux deux bouts ; fins : finition de chaque bande"""
    n = len(sections[0][1]); V = [(x, y, z) for z, P in sections for x, y in P]; p = Piece(); base = 0; hz = 0.0; Q = {}
    for i, fin in enumerate(fins):
        a, b = sections[i][1], sections[i + 1][1]; dz = max(math.dist((0, sections[i][0]), (0, sections[i + 1][0])), .02) + abs(a[0][1] - b[0][1]); arc = 0.0; F, UV = Q.setdefault(fin, ([], []))
        for j in range(n): q = (j + 1) % n; la = max(math.dist(a[j], a[q]), math.dist(b[j], b[q])); F.append((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j)); UV.append([(arc, hz), (arc + la, hz), (arc + la, hz + dz), (arc, hz + dz)]); arc += la
        hz += dz + .1
    F, UV = Q[fins[0]]; m = len(sections) - 1
    for i, sg in ((0, -1), (m, 1)): q = [i * n + j for j in range(n)][::sg]; F.append(tuple(q)); UV.append([(30 + 10 * sg + V[z][0], V[z][1]) for z in q])
    for fin, (F, UV) in Q.items():
        u = sorted({z for f in F for z in f}); k = {z: y for y, z in enumerate(u)}; p.ajoute([V[z] for z in u], [tuple(k[z] for z in f) for f in F], UV, fin)
    return p


def corps_range():
    """la même fiche, plus simple, pour le câble rangé : nez pris dans le capuchon, deux collerettes, bague rouge peinte"""
    k = lambda d, x0=-1.70, x1=1.98, y=.925, r=.44: cadre(x0 + d, x1 - d, y - d, r - d, 30); nez = cadre(-NEZ_L, NEZ_L, NEZ_R, NEZ_R - .02, 30); t = lambda d: cadre(-1.50 + d, 1.52 - d, .735 - d, .30 - d, 30); N, R = "caoutchouc_noir", "gpu_rouge"
    return lisse(habille([(1.95, nez), (4.30, nez), (4.30, k(.10)), (4.40, k(0)), (5.02, k(0)), (5.12, k(.10)), (5.12, t(0)), (6.92, t(0)), (6.92, k(.10)), (7.12, k(0)), (7.42, k(0)), (7.62, k(.10)), (7.62, t(0)), (7.92, t(0))], [N, N, N, N, N, N, N, N, N, R, N, N, N]), 35)


def capuchon():
    """capuchon de protection rouge emboîté sur le nez, avec sa languette"""
    Z = [(-.16, -.12), (.0, .045), (2.10, .062), (2.13, .12), (2.42, .12), (2.46, .08)]; k = 5; n = 2 * (k + 1); P = [[(x, y, z) for x, y in stade(NEZ_L + d + .02, NEZ_R + d + .02, k)] for z, d in Z]; V = [q for r in P for q in r]; F, UV = [], []; hz = 0.0
    for i in range(len(Z) - 1):
        dz = math.dist(Z[i], Z[i + 1]); arc = 0.0
        for j in range(n): q = (j + 1) % n; la = math.dist(P[3][j][:2], P[3][q][:2]); F.append((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j)); UV.append([(arc, hz), (arc + la, hz), (arc + la, hz + dz), (arc, hz + dz)]); arc += la
        hz += dz
    for i, sg in ((0, -1), (len(Z) - 1, 1)): q = [i * n + j for j in range(n)][::sg]; F.append(tuple(q)); UV.append([(30 + 10 * sg + V[z][0], V[z][1]) for z in q])
    return Piece().ajoute(V, F, UV, "gpu_rouge")


# ================================================================== crochets
def crochets():
    """deux crochets en J vissés sur la façade : platine, barre ronde horizontale, bout relevé"""
    q = C.CROCHETS; f = -2.5 / G.IN; r = q["d"] / 2 / G.IN; p, v = Piece(), Piece()
    for lat in q["lat"]:
        x, y, y0, y1, l = lat / G.IN, q["axe"] / G.IN, q["y"][0] / G.IN, q["y"][1] / G.IN, q["l"] / G.IN; b = q["bout"] / G.IN; p = p + bloc(rect(l, y1 - y0, .18, 0, (y0 + y1) / 2, 45), f - .02, f + .20, .035, "gpu_arceau").T(tra(x, 0, 0))
        P = coude([(x, y, f + .15), (x, y, b), (x, y + 1.75, b + .10)], [.75], 22); P = np.vstack([P, P[-1] + .10 * norme(P[-1] - P[-2])]); p = p + balaye(P, [r * 1.04] * (len(P) - 1) + [r * .62], 8, "gpu_arceau")
        for s in (-1, 1): v = v + revolution([(-.03, 0), (-.03, .22), (.15, .22), (.18, .185), (.18, 0)], 6, "visserie", seuil=20).T(repere((x + s * l * .27, y1 - .37, f + .20), (0, 0, 1)))
    return lisse(p, 50), v


# ================================================================== câble habillé
RANGS = ((4, 5), (4, 3))                                                         # pans qui portent les tirets, brin A puis brin B : le dessus (ou le devant) et le flanc extérieur


def cable(tr, S, abs_, ec, rangs=RANGS, **k):
    """les deux brins et leurs tirets"""
    p, q = Piece(), Piece()
    for s, pa in zip((1, -1), rangs): b, V = brin(tr, S, s, ec); p = p + b; q = q + tirets(V, S, pa, abs_, **k)
    return lisse(p, 70), q


PAS_T = 2.90                                                                     # pas des tirets, en pouces
FRETTES = [14.0 + (S_J - 14.0) / 6 * k for k in range(7)] + [S_J + (L_TOT - 12.0 - S_J) / 3 * k for k in (1, 2, 3)]      # première à 12 in de la fiche, jamais plus de 24 in entre deux (MS90347) ; la septième couvre la jonction fixe / souple
def abscisses(s0, s1, frettes): return np.array([s for s in np.arange(s0, s1, PAS_T) if min(abs(s - q) for q in frettes) > .95])      # tirets, sauf ceux qu'une frette cacherait à moitié


FRETTES_RANGE = [14.0 + (L_RANGE - 26.0) / 9 * k for k in range(10)]
DECORS = []


def etiquette(nom, sur, M, x, z, l, h, libelle, ref, s=1, image=None):
    """dessin posé sur une grande face de la fiche ; M : matrice de la fiche ; s : côté de l'épaisseur"""
    Q = M @ PANNEAU(s); o = Q @ np.array([-s * x, z, 0, 1.0]); DECORS.append(dict(nom=nom, sur=sur, o=tuple(o[:3]), n=tuple(Q[:3, 2]), x=tuple(Q[:3, 0]), l=l, h=h, libelle=libelle, ref=ref, **({"image": image} if image else {})))


def pieces():
    L = []; F = C.FICHE_SOL; MR = np.eye(4); X, T, N = RANGE.rep([L_RANGE]); MR[:3, 0], MR[:3, 1], MR[:3, 2] = N[0], np.cross(-T[0], N[0]), -T[0]; MR[:3, 3] = X[0] + LF * T[0]      # fiche au sol ; fiche pendue
    a = lambda nom, p, os_, libelle, ref="[E]", ecl=(0, 0, 0), **k: L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="U", **k)); DECORS.clear()
    # --- crochets
    p, v = crochets(); a("CABLE_CROCHETS", p, "CHARIOT", "Deux crochets en J de la façade, pour ranger le câble", "[E]", (0, 0, 9)); a("CABLE_CROCHETS_VIS", v, "CHARIOT", "Vis des crochets du câble", "[E]", (0, 0, 13), niv=1)
    # --- câble déroulé, partie fixe
    ec = lambda s: ecart(s, L_TOT); S = anneaux(SOL, -1.6, S_J, 8.4, 7.0); ab = abscisses(2.3, S_J - .8, FRETTES); p, q = cable(SOL, S, ab, ec); a("CABLE_DEROULE", p, "CABLE_FIXE", "Câble de 28 V déroulé : deux conducteurs 4/0 sous gaine tressée, de la bouche au sol", "[P] [E]", (0, 0, 14), densite=.6); a("CABLE_DEROULE_TIRETS", q, "CABLE_FIXE", "Tirets rouges tissés dans la gaine du câble", "[P]", (0, 0, 14), densite=.6, ouvert=1, niv=3)
    a("CABLE_DEROULE_FRETTES", lisse(somme([frette(SOL, s, ec, True) for s in FRETTES[:7]]), 50), "CABLE_FIXE", "Frettes qui lient les deux conducteurs, tous les 0,6 m", "[O] MS90347", (0, 0, 14))
    # --- câble déroulé, partie souple
    ab = abscisses(2.3, L_TOT - 1.2, FRETTES); ab = ab[ab > S_J]; S = anneaux(SOL, S_J, L_TOT + 1.0, 17.5, 5.0, etats=(.3, .55, .8, 1.0), forces=[s + k * L_TIRET / 2 for s in ab if s > S_J + 21 for k in (-1, 1)] + FRETTES[8:]);      # un anneau à chaque bout des tirets et des frettes : ils restent plaqués quand le câble se plie
    p, q = cable(SOL, S, ab, ec, etats=(.2, .3, .4, .5, .6, .7, .8, 1.0)); a("CABLE_SOUPLE", p, "CABLE", "Deux derniers mètres du câble, qui se lèvent du sol jusqu'à la prise de l'avion", "[P] [E]", (0, 0, 0), densite=.6); a("CABLE_SOUPLE_TIRETS", q, "CABLE", "Tirets rouges de la partie souple du câble", "[P]", densite=.6, ouvert=1, niv=3)
    a("CABLE_SOUPLE_FRETTES", lisse(somme([frette(SOL, s, ec, True) for s in FRETTES[7:]]), 50), "CABLE", "Frettes de la partie souple du câble", "[O] MS90347")
    # --- fiche
    fic = lambda nom, p, lib, ref, e, **k: a(nom, mis(p, F), "FICHE", lib, ref, tuple(float(q) for q in F[:3, :3] @ np.array(e, float)), **k)
    fic("FICHE_CORPS", corps("FICHE_CORPS", F, 960), "Corps de la fiche MS25488, caoutchouc noir moulé à deux collerettes", "[O] MS25488 [P]", (0, 0, 0), densite=1.3); fic("FICHE_TETE", tete(), "Tête dure rouge de la fiche, percée pour les trois broches", "[O] [P]", (0, 0, -4), densite=1.3); fic("FICHE_DOUILLES", douilles(), "Trois douilles : négatif, positif, petite broche de commande", "[O]", (0, 0, -8), densite=1.2)
    fic("FICHE_SERRE_CABLES", serre_cables(), "Manchettes annelées qui tiennent les deux conducteurs", "[P]", (0, 0, 5)); fic("FICHE_BAGUE", bague(), "Bague rouge de repérage de la fiche 28 V", "[E]", (0, 0, 3)); fic("FICHE_ANNEAU", anneau(2.54, 7.96, chute=29.0), "Anneau de traction pour débrancher sans tirer sur le câble", "[E]", (4, 0, 2))
    for s, c_ in ((1, "a"), (-1, "b")):
        etiquette("gpu_fiche_nom_" + c_, "FICHE_CORPS", F, 0, 6.02, 1.80, 1.08, "Nom moulé dans le corps de la fiche", "[E]", s, "gpu_fiche_nom"); etiquette("gpu_fiche_repere_" + c_, "FICHE_CORPS", F, 0, 2.05, 1.10, .10, "Trait vert : la fiche est enfoncée à fond quand il touche la prise", "[P]", s, "gpu_fiche_repere"); etiquette("gpu_fiche_plus_" + c_, "FICHE_CORPS", F, 0, .85, .26, .26, "Pôle positif", "[P]", s, "gpu_fiche_plus"); etiquette("gpu_fiche_moins_" + c_, "FICHE_CORPS", F, .68, .85, .26, .26, "Pôle négatif", "[P]", s, "gpu_fiche_moins")
    # --- câble rangé
    ec = lambda s: ecart(s, L_RANGE); S = np.r_[anneaux(RANGE, -1.6, 96.0, 12.5, 5.0), anneaux(RANGE, 96.0, L_RANGE + 1.0, 16.0, 5.0)[1:]]; ab = abscisses(1.2, L_RANGE - 1.2, FRETTES_RANGE); p, q = cable(RANGE, S, ab, ec, [lambda s, r=r: r[:1] if 110 < s < 200 else r for r in RANGS]); a("CABLE_ENROULE", p, "CABLE_RANGE", "Câble rangé : trois boucles pendues aux deux crochets", "[E]", (0, 0, 16), densite=.6); a("CABLE_ENROULE_TIRETS", q, "CABLE_RANGE", "Tirets rouges de la gaine du câble rangé", "[P]", (0, 0, 16), densite=.6, ouvert=1, niv=3)
    a("CABLE_ENROULE_FRETTES", lisse(somme([frette(RANGE, s, ec) for s in FRETTES_RANGE]), 50), "CABLE_RANGE", "Frettes du câble rangé", "[O] MS90347", (0, 0, 16))
    ran = lambda nom, p, lib, ref, e, **k: a(nom, mis(p, MR), "CABLE_RANGE", lib, ref, e, **k)
    ran("FICHE_RANGEE_CORPS", corps_range(), "Fiche pendue au bout du câble rangé", "[O] [P]", (2, 0, 18)); ran("FICHE_RANGEE_SERRE_CABLES", serre_cables(8), "Manchettes annelées de la fiche rangée", "[P]", (2, 2, 18)); ran("FICHE_RANGEE_ANNEAU", anneau(2.45, 6.55, 16), "Anneau de traction de la fiche rangée", "[E]", (0, 0, 20)); ran("FICHE_CAPUCHON", lisse(capuchon(), 40), "Capuchon de protection rouge sur les douilles", "[E]", (2, -5, 18))
    etiquette("gpu_fiche_nom_c", "FICHE_RANGEE_CORPS", MR, 0, 6.02, 1.80, 1.08, "Nom moulé dans le corps de la fiche rangée", "[E]", 1, "gpu_fiche_nom")
    n = {d["nom"]: sum(len(f) - 2 for f in d["p"].f) if isinstance(d["p"], Piece) else sum(len(f.vertices) - 2 for f in d["p"].data.polygons) for d in L}; print("   triangles :", n, "total", sum(n.values()), "/", BUDGET["cable"]); return L
