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

RP, RC = .978, .680                                                              # rayon aux arêtes d'un brin à six pans, normales lissées : sous la grosse gaine, puis nu à l'entrée de la fiche (une MS25488 ne prend pas plus gros) ; méplats de la gaine à .847 : le câble posé touche le sol à .013 in près
GAINE, TRACEUR = "gpu_gaine", "gpu_traceur"
L_TOT = C.L_SOL; S_J = C.PAS * (len(C.FIXE) - 1)                                 # longueur de la bouche à la fiche ; abscisse de la jonction fixe / souple
E_BOUCHE, E_LIE, E_FICHE = 34.0 / G.IN, C.ECART, .80                             # demi-écart des deux brins : à la bouche, liés, à l'entrée de la fiche


L_FRETTE, L_TIRET, L_CONE = .95, 1.10, 3.0                                       # frette courante, tiret rouge (28 mm sur la planche A), manchon conique où finit la grosse gaine
D_CONE = 9.0                                                                     # du milieu de ce manchon à la fiche


def lis(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


# ================================================================== tracés : abscisse s -> centre, tangente, direction du brin A, demi-écart
def ecart(s, L): return E_LIE + (E_BOUCHE - E_LIE) * (1 - lis(s / 11.0)) + (E_FICHE - E_LIE) * lis((s - (L - 9.0)) / 8.0)


def CONE(L): return [L - D_CONE - .15, L - D_CONE + L_CONE / 2 - .14]            # abscisses où le brin change de diamètre : celles des arêtes du manchon conique, pour rester dessous quand le câble se plie
def rayon(s, L): return np.interp(s, CONE(L), [RP, RC])      # le changement de diamètre est caché sous le manchon conique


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
def cretes(V, etats=()):
    """pans (anneau, pan) à couper de a vers c plutôt que de b vers d : la diagonale qui ressort, au repos et dans les états donnés ; la découpe est fixée ici, aucun logiciel ne la choisit"""
    n = V.shape[1]; Q = np.stack([V[:-1], np.roll(V, -1, 1)[:-1], np.roll(V, -1, 1)[1:], V[1:]], 2); e = 0
    for et in (None,) + tuple(etats): D = Q if et is None else K.deforme("CABLE", et, Q.reshape(-1, 3)).reshape(Q.shape); w = np.cross(D[:, :, 2] - D[:, :, 0], D[:, :, 3] - D[:, :, 1]); e = e + ((D[:, :, 0] + D[:, :, 2] - D[:, :, 1] - D[:, :, 3]) * norme_l(w)).sum(2)
    return e > 0


def brin(tr, S, cote, ec, ray, n=6, fin=GAINE, bloc_=10.5, etats=()):
    """un brin gainé : anneaux à n pans aux abscisses S, un méplat tourné vers B et -B (dessous et dessus) ; ray : rayon selon l'abscisse ; rend (Piece, sommets (anneaux, pans, 3), découpe des pans)"""
    R_ = ray(S)[:, None, None]; r = RP; X, T, N = tr.rep(S); B = np.cross(T, N); Q = X + cote * ec(S)[:, None] * N; d = np.diff(Q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; t = np.vstack([d[0], norme_l(d[1:] + d[:-1]), d[-1]]); x = norme_l(N - (N * t).sum(1)[:, None] * t); y = np.cross(t, x)
    a = 2 * np.pi * np.arange(n) / n; V = Q[:, None] + R_ * (np.cos(a)[None, :, None] * x[:, None] + np.sin(a)[None, :, None] * y[:, None]); m = len(S); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; F, UV = [], []; per = 2 * np.pi * r; k = 0; deb = 0.0; CR = cretes(V, etats)
    for i in range(m - 1):
        if L[i + 1] - deb > bloc_ and i: k += 1; deb = L[i]
        for j in range(n):
            q = (j + 1) % n; u0, u1 = per * j / n + 60 * k, per * (j + 1) / n + 60 * k; f = (i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j); w = [(u0, L[i] - deb), (u1, L[i] - deb), (u1, L[i + 1] - deb), (u0, L[i + 1] - deb)]
            for z in TRI[bool(CR[i, j])]: F.append(tuple(f[y] for y in z)); UV.append([w[y] for y in z])
    for i, sg in ((0, -1), (m - 1, 1)): q = [i * n + j for j in range(n)][::sg]; F.append(tuple(q)); UV.append([(9000 + 50 * sg + r * math.cos(a[z % n]), r * math.sin(a[z % n])) for z in q])
    p = Piece().ajoute(V.reshape(-1, 3), F, UV, fin); return p, V, CR


TRI = {True: ((0, 1, 2), (0, 2, 3)), False: ((0, 1, 3), (1, 2, 3))}                # deux triangles d'un pan (a, b, c, d) : coupé de a vers c, ou de b vers d
def norme_l(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def _plis(H, u, v):
    """hauteurs d'un pan (a, b, c, d) coupé en deux triangles, selon l'une puis l'autre de ses diagonales, aux points (u, v)"""
    a, b, c, d = (H[:, k, None] for k in range(4)); return np.where(u >= v, a + (b - a) * u + (c - b) * v, a + (d - a) * v + (c - d) * u), np.where(u + v <= 1, a + (b - a) * u + (d - a) * v, c + (d - c) * (1 - u) + (b - c) * (1 - v))


def tirets(V, S, CR, pans, abs_, haut=.012, larg=.29, biais=.045, etats=()):
    """tirets rouges tissés dans la gaine : petites bandes un peu en biais, posées sur les pans donnés du brin ; pans : liste, ou fonction de l'abscisse.
    Chacune tient dans un seul tronçon du brin. etats : états de la chaîne souple où l'on mesure de combien la bande s'enfoncerait quand le câble se plie ; elle est posée d'autant plus haut.
    Un pan plié ou vrillé devient gauche et se casse selon sa diagonale (CR, voir cretes) : la bande est coupée dans le même sens, posée sur les vrais triangles du pan, et la mesure porte sur toute sa surface."""
    n = V.shape[1]; l_pan = np.linalg.norm(V[0, 1] - V[0, 0]); w, e = larg / l_pan / 2, biais / l_pan; X, UB, CO, UV = [], [], [], [(0, 0), (larg, 0), (larg, L_TIRET), (0, L_TIRET)]
    for s in abs_:
        i = int(np.clip(np.searchsorted(S, s, side="right") - 1, 0, len(S) - 2)); l = S[i + 1] - S[i]; d = min(L_TIRET, l - .12) / 2; m = min(max(s, S[i] + d + .06), S[i + 1] - d - .06); b0, b1 = ((m - d - S[i]) / l, (m + d - S[i]) / l) if l > L_TIRET + .02 else (0, 1)      # tronçon fait pour lui : il en prend toute la longueur
        for j in (pans(s) if callable(pans) else pans): CO.append(bool(CR[i, j])); X.append((V[i, j], V[i, (j + 1) % n], V[i + 1, (j + 1) % n], V[i + 1, j])); UB.append(((.5 - w - e, b0), (.5 + w - e, b0), (.5 + w + e, b1), (.5 - w + e, b1), (.5, (b0 + b1) / 2)))
    X, UB, CO = np.array(X), np.array(UB), np.array(CO); u, v = UB[..., :1], UB[..., 1:]; pli = lambda H, a, b: np.where(CO[:, None], *_plis(H, a, b)); relief = lambda D, Q: np.einsum("ikc,ic->ik", D - D[:, :1], normale(Q))
    plan = lambda Q: (Q[:, None, 0] * (1 - u) + Q[:, None, 1] * u) * (1 - v) + (Q[:, None, 3] * (1 - u) + Q[:, None, 2] * u) * v      # points de la bande sur le pan (a, b, c, d)
    normale = lambda Q: norme_l(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); P = plan(X); h = np.full(len(X), haut); H_ = relief(X, X); P[:, :4] += (pli(H_, UB[:, :4, 0], UB[:, :4, 1]) - relief(np.concatenate([X[:, :1], P[:, :4]], 1), X)[:, 1:])[..., None] * normale(X)[:, None]      # coins posés sur les triangles du pan
    g = np.linspace(0, 1, 9); s_, t_ = (q.ravel()[None] for q in np.meshgrid(g, g))
    mel = lambda q: (q[:, 0, None] * (1 - s_) + q[:, 1, None] * s_) * (1 - t_) + (q[:, 3, None] * (1 - s_) + q[:, 2, None] * s_) * t_; pu, pv = mel(UB[:, :4, 0]), mel(UB[:, :4, 1])      # points de la bande, dans le repère du pan
    for et in (None,) + tuple(etats):
        D = np.concatenate([X, P[:, :4]], 1); D = D if et is None else K.deforme("CABLE", et, D.reshape(-1, 3)).reshape(len(X), 8, 3); H_ = relief(D, D[:, :4]); h = np.maximum(h, (pli(H_[:, :4], pu, pv) - pli(H_[:, 4:], s_, t_)).max(1) + .007)
    W = (P[:, :4] + h[:, None, None] * normale(X)[:, None]).reshape(-1, 3); T_ = [(z, q) for z in range(len(X)) for q in TRI[bool(CO[z])]]; return Piece().ajoute(W, [tuple(4 * z + y for y in q) for z, q in T_], [[UV[y] for y in q] for z, q in T_], TRACEUR)


def cale(F, S):
    """frettes glissées au plus court pour tenir chacune dans un seul tronçon des brins, entre deux anneaux : à cheval sur un anneau, elles seraient à moitié avalées par la gaine"""
    j = L_FRETTE / 2 + .05; return [min((min(max(s, a + j), b - j) for a, b in zip(S[:-1], S[1:]) if b - a > 2 * j), key=lambda q: abs(q - s)) for s in F]


def frette(tr, s, ec, sol=False, l=L_FRETTE, cone=False, fin="caoutchouc_noir", S=None):
    """manchette thermorétractable qui lie les deux brins : contour en stade, bords tombants ; sol : dessous écrasé sur le sol ; cone : la même, longue, qui passe de la grosse gaine aux brins nus ; S : anneaux des brins, pour la poser sur leur tronçon droit et non sur la courbe"""
    X, T, N = tr.rep([s]); e = float(ec(np.array([s]))[0]); M = np.eye(4)
    if S is not None:
        i = int(np.clip(np.searchsorted(S, s, side="right") - 1, 0, len(S) - 2)); q = (s - S[i]) / (S[i + 1] - S[i]); X, T, N = tr.rep(S[i:i + 2]); N = ec(S[i:i + 2])[:, None] * N; T = norme_l(X[1:] - X[:1]); X = X[:1] * (1 - q) + X[1:] * q; N = N[:1] * (1 - q) + N[1:] * q; N = N - (N @ T[0])[:, None] * T; e = float(np.linalg.norm(N)); N = N / e
    M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = N[0], np.cross(T[0], N[0]), T[0], X[0]
    C_ = [(math.cos(a), math.sin(a)) for a in np.radians([-90, -60, 0, 60, 90])]                                      # mêmes arêtes que les brins à six pans : épaisseur constante
    def stade(r_): return [(e + r_ * x, r_ * y) for x, y in C_] + [(-e - r_ * x, -r_ * y) for x, y in C_]
    r = RP + (.145 if cone else .075 if S is None else .055); Z = [(-l / 2, RP + .012), (-l / 2 + .16, r)] + ([(-.15, r), (l / 2 - .14, RC + .115), (l / 2, RC + .012)] if cone else [(l / 2 - .16, r), (l / 2, RP + .012)]); k = 10; nz = len(Z) - 1; V = [(x, y, z) for z, q in Z for x, y in stade(q)]; F, UV = [], []; hz = 0.0
    for i in range(nz):
        dz = math.dist((Z[i][0], Z[i][1]), (Z[i + 1][0], Z[i + 1][1])); arc = 0.0
        for j in range(k): q = (j + 1) % k; la = math.dist(V[k + j][:2], V[k + q][:2]); F.append((i * k + j, i * k + q, (i + 1) * k + q, (i + 1) * k + j)); UV.append([(arc, hz), (arc + la, hz), (arc + la, hz + dz), (arc, hz + dz)]); arc += la
        hz += dz
    for i, sg in ((0, -1), (nz, 1)): q = [i * k + j for j in range(k)][::sg]; F.append(tuple(q)); UV.append([(30 + 10 * sg + V[z][0], V[z][1]) for z in q])
    p = Piece().ajoute(V, F, UV, fin).T(M)
    if sol: p.v[:, 1] = np.maximum(p.v[:, 1], .003)
    return p


# ================================================================== fiche MS25488 à trois douilles
NEZ_L, NEZ_R = 1.493, .656                                                       # nez ovale : demi-longueur et rayon des bouts (norme : 2,986 x 1,312 in, soit 75,8 x 33,3 mm)
DOUILLES = ((1.0, .250, .310), (0.0, .250, .310), (-1.0, .180, .240))            # abscisse, rayon du trou, rayon du logement : négatif, positif, petite broche de commande
def stade(l, r, k=8): return [(l - r + r * math.cos(a), r * math.sin(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, k + 1)] + [(-l + r - r * math.cos(a), -r * math.sin(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, k + 1)]
def cadre(x0, x1, y, r, pas=15): k = round(90 / pas); return [(cx + r * math.cos(b), cy + r * math.sin(b)) for cx, cy, a in ((x1 - r, r - y, -90), (x1 - r, y - r, 0), (x0 + r, y - r, 90), (x0 + r, r - y, 180)) for b in np.radians(np.linspace(a, a + 90, k + 1))]      # rectangle à coins ronds, 4 (k + 1) points


def champ_fiche():
    """corps de caoutchouc moulé : nez, collerette de garde, taille à panneau creux, collerette arrière, bossage de détrompage, oeil de l'anneau"""
    I = np.eye(4); f = c.prisme(stade(NEZ_L - .012, NEZ_R - .012, 12), I, .31, 4.4, r=.02); tail = c.prisme(cadre(-1.50, 1.52, .735, .30), I, 4.2, 7.95, r=.05)
    f = c.union(f, tail, r=.05); g1 = c.prisme(cadre(-1.70, 1.98, .925, .42), I, 4.05, 4.90, r=.11); g2 = c.prisme(cadre(-1.70, 1.98, .925, .46), I, 6.92, 7.62, r=.11); f = c.union(f, g1, g2, r=.09)
    f = c.union(f, c.capsule((-1.42, 0, 4.80), (-1.30, 0, 4.80), .50), r=.06); f = c.union(f, c.cylindre((2.05, -.24, 7.27), (2.05, .24, 7.27), .30, ch=.06), r=.08); f = c.moins(f, c.cylindre((2.10, -1, 7.27), (2.10, 1, 7.27), .135), r=.03)
    for s in (1, -1): f = c.moins(f, c.prisme(rect(2.06, 1.46, .16, 0, 5.91), PANNEAU(s), -.05, .30, r=.012), r=.02)                     # panneau en creux de .05 in sur les deux grandes faces
    return c.moins(f, *[c.cylindre((x, 0, -.5), (x, 0, 1.45), r + .045, ch=.01) for x, _, r in DOUILLES])


def PANNEAU(s):
    """repère d'une grande face de la taille : X le long des douilles, Y vers le câble, Z sortant (du côté s de l'épaisseur)"""
    M = np.eye(4); M[:3, 0] = (-s, 0, 0); M[:3, 1] = (0, 0, 1); M[:3, 2] = (0, s, 0); M[:3, 3] = (0, s * .735, 0); return M


def corps(nom, M, triangles):
    o = c.coule(champ_fiche(), (-2.0, -1.0, .3), (2.5, 1.0, 8.05), nom, triangles=triangles, fin="caoutchouc_noir", M=M, pas=.036); me = o.data; N = np.zeros(3 * len(me.loops)); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3)
    A = np.array([(a[0], -a[2], a[1]) for a in M[:3, :3].T])                    # axes de la fiche dans le repère de Blender
    for q in me.polygons:                                                       # grandes faces planes : normale de la face, pour que l'arrondi des raccords ne déteigne pas sur elles
        if q.area > .10 * .0254 ** 2 and np.abs(A @ np.array(q.normal)).max() > .9985:
            for i in q.loop_indices:
                if N[i] @ np.array(q.normal) > .80: N[i] = q.normal
    me.normals_split_custom_set(N.tolist()); me.update(); return o


def tete():
    """insert dur rouge de la face avant, percé de trois logements chanfreinés"""
    S = np.diag([-1.0, 1, -1, 1]); return bloc([(-x, y) for x, y in stade(NEZ_L, NEZ_R, 8)][::-1], -.36, 0, .07, "gpu_rouge", trous=[cercle(-x, 0, r, 10) for x, _, r in DOUILLES]).T(S)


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
    return lisse(habille([(1.95, nez), (4.05, nez), (4.05, k(.10)), (4.15, k(0)), (4.80, k(0)), (4.90, k(.10)), (4.90, t(0)), (6.92, t(0)), (6.92, k(.10)), (7.12, k(0)), (7.42, k(0)), (7.62, k(.10)), (7.62, t(0)), (7.92, t(0))], [N, N, N, N, N, N, N, N, N, R, N, N, N]), 35)


def capuchon():
    """capuchon de protection rouge emboîté sur le nez"""
    Z = [(-.16, -.12), (.0, .045), (2.10, .062), (2.13, .12), (2.42, .12), (2.46, .08)]; k = 5; n = 2 * (k + 1); P = [[(x, y, z) for x, y in stade(NEZ_L + d + .02, NEZ_R + d + .02, k)] for z, d in Z]; V = [q for r in P for q in r]; F, UV = [], []; hz = 0.0
    for i in range(len(Z) - 1):
        dz = math.dist(Z[i], Z[i + 1]); arc = 0.0
        for j in range(n): q = (j + 1) % n; la = math.dist(P[3][j][:2], P[3][q][:2]); F.append((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j)); UV.append([(arc, hz), (arc + la, hz), (arc + la, hz + dz), (arc, hz + dz)]); arc += la
        hz += dz
    for i, sg in ((0, -1), (len(Z) - 1, 1)): q = [i * n + j for j in range(n)][::sg]; F.append(tuple(q)); UV.append([(30 + 10 * sg + V[z][0], V[z][1]) for z in q])
    return Piece().ajoute(V, F, UV, "gpu_rouge")


# ================================================================== crochets
def crochets():
    """deux crochets à col de cygne : platine vissée sur la façade avec son canon ; dans le canon tourne le col, une barre ronde qui descend devant le joint de la platine de sortie puis avance sous le câble, bout relevé.
    Rend (platines et canons, vis, [crochet de droite, crochet de gauche])"""
    q = C.CROCHETS; f = -2.5 / G.IN; r = q["d"] / 2 / G.IN; p, v, m = Piece(), Piece(), []; y0, y1, yb, l, c_, b, k0, k1 = (float(z) / G.IN for z in (*q["y"], q["axe"], q["l"], q["col"], q["bout"], *q["canon"])); ym = (y0 + y1) / 2; h = k1 - k0
    for lat in q["lat"]:
        x = lat / G.IN; p = p + bloc(rect(l, y1 - y0, .16, 0, ym, 90), f - .02, f + .20, .035, "gpu_arceau").T(tra(x, 0, 0)) + bloc(rect(.40, h - .16, .03, x, ym, 90), f + .18, c_ - .30, .0, "gpu_arceau")      # platine, joue
        p = p + revolution([(0, 0), (0, .355), (.045, .40), (h - .045, .40), (h, .355), (h, 0)], 8, "gpu_arceau", seuil=35).T(repere((x, k0, c_), (0, 1, 0)))      # canon
        P = coude([(x, k0 - .012, c_), (x, yb, c_), (x, yb, b), (x, yb + 1.75, b + .10)], [.62, .70], 30); P = np.vstack([P, P[-1] + .10 * norme(P[-1] - P[-2])])
        m.append(lisse(balaye(P, [r * 1.04] * (len(P) - 1) + [r * .62], 8, "gpu_arceau") + revolution([(0, 0), (0, .33), (.09, .33), (.15, .25), (.15, 0)], 6, "gpu_arceau", seuil=35).T(repere((x, k1 + .012, c_), (0, 1, 0))), 50))      # barre, et sa tête au-dessus du canon
        for s in (-1, 1): v = v + revolution([(-.03, 0), (-.03, .20), (.15, .20), (.18, .17), (.18, 0)], 6, "visserie", seuil=20).T(repere((x + s * l * .34, ym, f + .20), (0, 0, 1)))
    return lisse(p, 50), v, m


# ================================================================== câble habillé
RANGS = ((4, 5), (4, 3))                                                         # pans qui portent les tirets, brin A puis brin B : le dessus (ou le devant), puis le flanc extérieur, décalé d'un demi-pas (planche A : un rang au milieu, un autre au bord)


def cable(tr, S, abs_, ec, L, **k):
    """les deux brins et leurs tirets ; abs_ : abscisses du rang du dessus et du rang du flanc ; L : longueur du câble"""
    p, q = Piece(), Piece()
    for s, pa in zip((1, -1), RANGS):
        b, V, CR = brin(tr, S, s, ec, lambda u: rayon(u, L), etats=k.get("etats", ())); p = p + b
        for pan, ab in zip(pa, abs_): q = q + tirets(V, S, CR, [pan], ab, **k)
    q.sens = True; return lisse(p, 70), q                                         # sens : les tirets (deux triangles un peu pliés) gardent le sens des pans, l'outil commun retournerait ceux qui se plient en creux


PAS_T = 2.62                                                                     # pas des tirets, en pouces (65 mm sur la planche A)
def frettes(s0, s1, n, eviter=()):
    """n + 1 abscisses de s0 à s1, sans toucher aux points à éviter (les barres des crochets)"""
    F = [s0 + (s1 - s0) / n * k for k in range(n + 1)]; return [next((c + 1.5 * (1 if s > c else -1) for c in eviter if abs(s - c) < 1.5), s) for s in F]


FRETTES = frettes(14.0, S_J, 6) + frettes(S_J, L_TOT - D_CONE, 3)[1:]            # jamais plus de 24 in entre deux (MS90347) ; la septième couvre la jonction fixe / souple, la dernière est le manchon conique, à 9 in de la fiche
def abscisses(s0, s1, F, dec=0.0): return np.array([s for s in np.arange(s0 + dec * PAS_T, s1, PAS_T) if min(abs(s - q) for q in F) > (L_FRETTE + L_TIRET) / 2 + .04])      # tirets, sauf ceux qu'une frette cacherait à moitié


_u = np.linspace(0, L_RANGE, 6000); _d = np.min([np.hypot(*(RANGE.point(_u)[:, :2] - np.array([lat / G.IN, C.CROCHETS["axe"] / G.IN])).T) for lat in C.CROCHETS["lat"]], 0)
CONTACTS = [float(_u[i]) for i in range(1, len(_u) - 1) if _d[i] < RP + E_LIE + .6 and _d[i] <= _d[i - 1] and _d[i] < _d[i + 1]]      # là où le câble rangé porte sur les barres des crochets
FRETTES_RANGE = frettes(14.0, L_RANGE - D_CONE, 9, CONTACTS)
DECORS = []


def etiquette(nom, sur, M, x, z, l, h, libelle, ref, s=1, image=None, sens=-1):
    """dessin posé sur une grande face de la fiche ; M : matrice de la fiche ; s : côté de l'épaisseur ; sens : -1, haut du dessin vers les douilles (lisible une fois la fiche branchée), 1, haut vers le câble (fiche pendue)"""
    Q = M @ PANNEAU(s); o = Q @ np.array([-s * x, z, 0, 1.0]); DECORS.append(dict(nom=nom, sur=sur, o=tuple(o[:3]), n=tuple(Q[:3, 2]), x=tuple(sens * Q[:3, 0]), l=l, h=h, libelle=libelle, ref=ref, **({"image": image} if image else {})))


def pieces():
    L = []; F = C.FICHE_SOL; MR = np.eye(4); X, T, N = RANGE.rep([L_RANGE]); MR[:3, 0], MR[:3, 1], MR[:3, 2] = N[0], np.cross(-T[0], N[0]), -T[0]; MR[:3, 3] = X[0] + LF * T[0]      # fiche au sol ; fiche pendue
    a = lambda nom, p, os_, libelle, ref="[E]", ecl=(0, 0, 0), **k: L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="U", **k)); DECORS.clear()
    # --- crochets
    p, v, m = crochets(); a("CABLE_CROCHETS", p, "CHARIOT", "Platines et canons des deux crochets de rangement du câble", "[E]", (0, 0, 9)); a("CABLE_CROCHETS_VIS", v, "CHARIOT", "Vis des platines de crochets", "[E]", (0, 0, 13), niv=1)
    for z, n, t in zip(m, "DG", ("droit", "gauche")): a("CABLE_CROCHET_" + n, z, "CROCHET_" + n, "Crochet %s à col de cygne : porte le câble rangé, se rabat contre la façade quand le câble est déroulé" % t, "[E]", (0, 0, 11))
    # --- câble déroulé, partie fixe
    ec = lambda s: ecart(s, L_TOT); S = anneaux(SOL, -1.6, S_J, 9.3, 7.0); FF = cale(FRETTES[:6], S); ab = [abscisses(2.3, S_J - .8, FF + FRETTES[6:], z) for z in (0, .5)]; p, q = cable(SOL, S, ab, ec, L_TOT); a("CABLE_DEROULE", p, "CABLE_FIXE", "Câble de 28 V déroulé : deux conducteurs 4/0 sous gaine tressée, de la bouche au sol", "[P] [E]", densite=.6); a("CABLE_DEROULE_TIRETS", q, "CABLE_FIXE", "Tirets rouges tissés dans la gaine du câble", "[P]", densite=.6, ouvert=1, niv=3)
    a("CABLE_DEROULE_FRETTES", lisse(somme([frette(SOL, s, ec, True, S=S) for s in FF] + [frette(SOL, FRETTES[6], ec, True)]), 50), "CABLE_FIXE", "Frettes qui lient les deux conducteurs, tous les 0,6 m", "[O] MS90347")
    # --- câble déroulé, partie souple
    ab = [abscisses(2.3, L_TOT - D_CONE - 2.2, FRETTES, z) for z in (0, .5)]; ab = [q[q > S_J + .6] for q in ab]; S = anneaux(SOL, S_J, L_TOT + 1.0, 17.5, 5.0, etats=(.3, .55, .8, 1.0), forces=[s + k * L_TIRET / 2 for i, s in enumerate(ab[0]) if i not in (3, 8) for k in (-1, 1)] + FRETTES[7:9] + CONE(L_TOT))      # un anneau à chaque bout des tirets : ils restent plaqués (.05 in au plus) quand le câble se plie ; deux tirets s'en passent faute de triangles, là où il se plie peu (1,8 mm au pire)
    p, q = cable(SOL, S, ab, ec, L_TOT, etats=(.2, .3, .4, .5, .6, .7, .8, 1.0)); a("CABLE_SOUPLE", p, "CABLE", "Deux derniers mètres du câble, qui se lèvent du sol jusqu'à la prise de l'avion", "[P] [E]", (0, 0, 0), densite=.6); a("CABLE_SOUPLE_TIRETS", q, "CABLE", "Tirets rouges de la partie souple du câble", "[P]", densite=.6, ouvert=1, niv=3)
    a("CABLE_SOUPLE_FRETTES", lisse(somme([frette(SOL, s, ec, True) for s in FRETTES[7:-1]] + [frette(SOL, FRETTES[-1], ec, True, L_CONE, True)]), 50), "CABLE", "Frettes de la partie souple du câble, et manchon conique où finit la grosse gaine", "[O] MS90347")
    # --- fiche
    fic = lambda nom, p, lib, ref, e, **k: a(nom, mis(p, F), "FICHE", lib, ref, tuple(float(q) for q in F[:3, :3] @ np.array(e, float)), **k)
    fic("FICHE_CORPS", corps("FICHE_CORPS", F, 960), "Corps de la fiche MS25488, caoutchouc noir moulé à deux collerettes", "[O] MS25488 [P]", (0, 0, 0), densite=1.3); fic("FICHE_TETE", tete(), "Tête dure rouge de la fiche, percée pour les trois broches", "[O] [P]", (0, 0, -4), densite=1.3); fic("FICHE_DOUILLES", douilles(), "Trois douilles : négatif, positif, petite broche de commande", "[O]", (0, 0, -8), densite=1.2)
    fic("FICHE_SERRE_CABLES", serre_cables(), "Manchettes annelées qui tiennent les deux conducteurs", "[P]", (0, 0, 5)); fic("FICHE_BAGUE", bague(), "Bague rouge de repérage de la fiche 28 V", "[E]", (0, 0, 3)); fic("FICHE_ANNEAU", anneau(2.54, 7.96, chute=29.0), "Anneau de traction pour débrancher sans tirer sur le câble", "[E]", (4, 0, 2))
    for s, c_ in ((1, "a"), (-1, "b")):
        etiquette("gpu_fiche_nom_" + c_, "FICHE_CORPS", F, 0, 5.91, 1.86, 1.116, "Nom moulé dans le corps de la fiche", "[E]", s, "gpu_fiche_nom"); etiquette("gpu_fiche_repere_" + c_, "FICHE_CORPS", F, 0, .10 - C.ENFONCEE, 1.10, .10, "Trait vert : la fiche est enfoncée à fond quand il touche la prise", "[P]", s, "gpu_fiche_repere"); etiquette("gpu_fiche_plus_" + c_, "FICHE_CORPS", F, 0, .85, .26, .26, "Pôle positif", "[P]", s, "gpu_fiche_plus"); etiquette("gpu_fiche_moins_" + c_, "FICHE_CORPS", F, .68, .85, .26, .26, "Pôle négatif", "[P]", s, "gpu_fiche_moins")
    # --- câble rangé
    ec = lambda s: ecart(s, L_RANGE); S = anneaux(RANGE, -1.6, L_RANGE + 1.0, 14.0, 5.0, forces=CONTACTS + CONE(L_RANGE)); FF = cale(FRETTES_RANGE[:-1], S); assert min(abs(s - c) for s in FF for c in CONTACTS) > 1.0; ab = [abscisses(2.3, L_RANGE - D_CONE - 2.2, FF + FRETTES_RANGE[-1:], z) for z in (0, .5)]; p, q = cable(RANGE, S, ab, ec, L_RANGE); a("CABLE_ENROULE", p, "CABLE_RANGE", "Câble rangé : deux grandes boucles et trois passages sur les deux crochets", "[E]", (0, 0, 16), densite=.6); a("CABLE_ENROULE_TIRETS", q, "CABLE_RANGE", "Tirets rouges de la gaine du câble rangé", "[P]", (0, 0, 16), densite=.6, ouvert=1, niv=3)
    a("CABLE_ENROULE_FRETTES", lisse(somme([frette(RANGE, s, ec, S=S) for s in FF] + [frette(RANGE, FRETTES_RANGE[-1], ec, False, L_CONE, True)]), 50), "CABLE_RANGE", "Frettes du câble rangé, et manchon conique où finit la grosse gaine", "[O] MS90347", (0, 0, 16))
    ran = lambda nom, p, lib, ref, e, **k: a(nom, mis(p, MR), "CABLE_RANGE", lib, ref, e, **k)
    ran("FICHE_RANGEE_CORPS", corps_range(), "Fiche pendue au bout du câble rangé", "[O] [P]", (2, 0, 18)); ran("FICHE_RANGEE_SERRE_CABLES", serre_cables(8), "Manchettes annelées de la fiche rangée", "[P]", (2, 2, 18)); ran("FICHE_RANGEE_ANNEAU", anneau(2.45, 6.55, 16), "Anneau de traction de la fiche rangée", "[E]", (0, 0, 20)); ran("FICHE_CAPUCHON", lisse(capuchon(), 40), "Capuchon de protection rouge sur les douilles", "[E]", (2, -5, 18))
    etiquette("gpu_fiche_nom_c", "FICHE_RANGEE_CORPS", MR, 0, 5.91, 1.86, 1.116, "Nom moulé dans le corps de la fiche rangée", "[E]", 1, "gpu_fiche_nom", 1)
    n = {d["nom"]: sum(len(f) - 2 for f in d["p"].f) if isinstance(d["p"], Piece) else sum(len(f.vertices) - 2 for f in d["p"].data.polygons) for d in L}; print("   triangles :", n, "total", sum(n.values()), "/", BUDGET["cable"]); return L
