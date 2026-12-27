# -*- coding: utf-8 -*-
"""Cales de roue : blocs de caoutchouc nervures, rubans reflechissants, rondelles et cordes nouees."""
from geo import *
import formes as f, numpy as np, math
import cotes_cales as G

IN = G.IN
NOM = dict(AV="roue avant", PR="roue principale")


def bloc():
    """bloc dans son repere : x le long de la cale, y vers le haut, u (= a) en travers"""
    u, z, r = (v / IN for v in G.TROU); C = [tuple(p) for p in G.profil()]; h = cercle(u, z, r, 22); L = G.LONG / IN; ch = .035; p = f.bloc(C, -L / 2, L / 2, ch, "cale_caoutchouc", bas=ch, trous=[h])
    k = [i for i, q in enumerate(p.f) if max(p.v[j][1] for j in q) > 1e-4]; p.f, p.uv, p.m = [p.f[i] for i in k], [p.uv[i] for i in k], [p.m[i] for i in k]      # la semelle est posee sur le sol : personne ne la voit, et elle prenait un sixieme de la planche
    M = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float); return p.T(M)                                 # (u, z, x) -> (x, z, u) : T retourne les faces si la matrice est un miroir


def ruban(cote):
    """ruban colle au fond du creux d'un flanc, sur les deux tiers de la cale ; cote = +1 ou -1 (signe de u)"""
    e = .012; l, h, xm = (G.RUBAN[1] - G.RUBAN[0]) / IN, 25.0 / IN, sum(G.RUBAN) / 2 / IN; p = f.bloc(f.rect(l, h, .07), 0.0, e, .004, "ruban_reflechissant"); t, n = G._t * [cote, 1], G._n * [cote, 1]; c = np.array([G.CREUX[0] * cote, G.CREUX[1]]) / IN + n * .002; X = np.array([cote, 0, 0.0]); Y = np.array([0, -t[1], -t[0]]); Z = np.array([0, n[1], n[0]])
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, Z, (xm, c[1], c[0]); assert np.linalg.det(M[:3, :3]) > .99, cote; return p.T(M)


def rondelle():
    r = G.D_RONDELLE / 2; e = G.EP_RONDELLE; p = revolution([(.02, .42), (0, .432), (0, r - .02), (.02, r), (e, r)], 24, "acier_galva"); return p.T(f.repere((-G.LONG / IN / 2 - e - .004, G.TROU[1] / IN, 0), (1, 0, 0)))      # la face contre le bloc ne se voit pas


def brin(P, phase=0.0, genre="simple", bout=False, lg=8.0):
    """corde commise a trois torons, d'un seul tube : la section a trois lobes tourne avec le commettage, chaque face appartient a un toron. Un brin compte ainsi trois fois moins de triangles que trois torons balayes, et la moitie de la planche.
    Depliage : le cylindre developpe, tourne pour que les torons y soient droits, coupe au fond d'un sillon. bout : le premier point est le bout libre de la corde, coupe et fondu."""
    P = np.asarray(P, float); T, N, B, l = G.triedre(P); m = max(2, int(round(l[-1] / G.PAS_ANNEAU[genre]))) + 1; s = np.linspace(0, l[-1], m); lit = lambda A: np.stack([np.interp(s, l, A[:, i]) for i in range(3)], 1)
    Q, T, N = lit(P), lit(T), lit(N); T /= np.linalg.norm(T, axis=1, keepdims=True); N -= (N * T).sum(1, keepdims=True) * T; N /= np.linalg.norm(N, axis=1, keepdims=True); B = np.cross(T, N); S = [(120.0 * k + a, r, k) for k in range(3) for a, r in G.SECTION[genre]]; n = len(S); R = G.D_CORDE / 2; w = 2 * np.pi / G.PAS_CORDE
    a = np.radians([x[0] for x in S] + [S[0][0] + 360.0]); r = np.array([x[1] for x in S] + [S[0][1]]) * R; q = phase + w * s[:, None] + a[None]; V = Q[:, None] + r[None, :, None] * (np.cos(q)[..., None] * N[:, None] + np.sin(q)[..., None] * B[:, None]); V = V[:, :n].reshape(-1, 3)
    rm = .86 * R; b = math.atan(rm * w); U = np.stack([np.repeat(rm * a[None] * math.cos(b), m, 0), rm * a[None] * math.sin(b) + s[:, None] / math.cos(b)], -1); F, UV, fin = [], [], []; lot, deb = 0, 0.0      # torons droits dans la planche
    for i in range(m - 1):
        if s[i + 1] - deb > lg * math.cos(b) and s[-1] - s[i] > 1.2: lot += 1; deb = s[i]
        for j in range(n):
            k = (j + 1) % n; c = "corde_noire" if S[j][2] == 2 else "corde_jaune"; o = np.array([100.0 * lot, 0]); A, D, E, H = (i * n + j, U[i, j] + o), (i * n + k, U[i, j + 1] + o), ((i + 1) * n + k, U[i + 1, j + 1] + o), ((i + 1) * n + j, U[i + 1, j] + o)
            for t in ((A, D, H), (D, E, H)): F.append([x[0] for x in t]); UV.append([tuple(x[1]) for x in t]); fin.append(c)      # diagonale courte : elle suit le galbe
    if bout:                                                                         # bout coupe a chaud : bourrelet fondu, rond, un secteur par toron
        E = ((1.0, 0.0), (.90, .042), (.60, .078)); rond = lambda x, e: (9000.0 - e * r[x] * math.cos(a[x]), e * r[x] * math.sin(a[x])); L = [np.arange(n)]
        for e, h in E[1:]: L.append(len(V) + np.arange(n)); V = np.vstack([V, Q[0] + e * (V[:n] - Q[0]) * (1 + .06 * (e > .8)) - T[0] * h])
        c0 = len(V); V = np.vstack([V, Q[0] - T[0] * .090])
        for j in range(n):
            k = (j + 1) % n; c = "corde_noire" if S[j][2] == 2 else "corde_jaune"
            for i in range(len(E) - 1): p, q_ = E[i][0], E[i + 1][0]; F += [[L[i][k], L[i][j], L[i + 1][j]], [L[i][k], L[i + 1][j], L[i + 1][k]]]; UV += [[rond(j + 1, p), rond(j, p), rond(j, q_)], [rond(j + 1, p), rond(j, q_), rond(j + 1, q_)]]; fin += [c, c]
            F.append([c0, L[-1][k], L[-1][j]]); UV.append([(9000.0, 0.0), rond(j + 1, E[-1][0]), rond(j, E[-1][0])]); fin.append(c)
    return lisse(Piece().ajoute(V, F, UV, fin), 75)


def pieces():
    L = []
    for cle in ("PR", "AV"):
        dit = NOM[cle]; s = "_AV" if cle == "AV" else ""; k = "CALE_%s_" % cle
        for b, ou, d in ((1, "AVANT", 1), (-1, "ARRIERE", -1)):
            M = G.place(cle, b); de = "devant" if b > 0 else "derrière"
            L.append(dict(p=bloc().T(M), nom=k + "BLOC_" + ou, os_="SOL", libelle="Cale en caoutchouc posée %s la %s : empêche l'avion de rouler" % (de, dit), ref="[M] [D] Tarmac Equipements 950150, 300 x 130 mm", eclate=(0, 0, 8 * d), atlas="P", densite=.85))
            L.append(dict(p=(ruban(1) + ruban(-1)).T(M), nom=k + "RUBAN_" + ou, os_="SOL", libelle="Rubans réfléchissants : la cale se voit de nuit dans les phares", ref="[M] [P]", eclate=(0, 6, 8 * d), atlas="P", densite=.8, niv=0))
            L.append(dict(p=rondelle().T(M), nom=k + "RONDELLE_" + ou, os_="SOL", libelle="Rondelle : retient le nœud de la corde au bout du trou", ref="[E]", eclate=(-6, 0, 8 * d), atlas="P", densite=.8, niv=2))
        A, C, B = G.corde(cle); lg = float(np.linalg.norm(np.diff(C, axis=0), axis=1).sum())
        L.append(dict(p=lisse(brin(C, .4) + brin(A, 1.3, "fine", True) + brin(B, 2.6, "fine", True), 75), nom=k + "CORDE", os_="SOL", libelle="Corde torsadée à trois torons, nouée aux deux bouts : relie les deux cales et sert à les retirer d'un geste", ref="[M] diamètre 16 mm [P]", eclate=(8, 0, 0), atlas="P", densite=1.55, niv=0)); print("corde %s : %.0f mm entre les deux cales" % (cle, lg * IN))
    return L


def _decors():
    R = []; un = "cale_pr_nid_0"; xm = sum(G.RUBAN) / 2 / IN
    for cle in ("PR", "AV"):
        for b, ou in ((1, "AVANT"), (-1, "ARRIERE")):
            M = G.place(cle, b)
            for c in (1, -1):
                t, n = G._t * [c, 1], G._n * [c, 1]; o = np.array([G.CREUX[0] * c, G.CREUX[1]]) / IN + n * .014; R.append(dict(nom="cale_%s_nid_%d" % (cle.lower(), len(R) % 4), sur="CALE_%s_RUBAN_%s" % (cle, ou), o=tuple(G.applique(M, (xm, o[1], o[0]))), n=tuple(M[:3, :3] @ [0, n[1], n[0]]), x=tuple(M[:3, :3] @ [c, 0, 0]), l=(G.RUBAN[1] - G.RUBAN[0] - 2.4) / IN, h=22.8 / IN, forme="rect", plat="mediane", libelle="Nid d'abeille du ruban réfléchissant", ref="[P]"))
                if len(R) > 1: R[-1]["image"] = un
    return R


DECORS = _decors()
LIGNES = []
FEUX = []
