# -*- coding: utf-8 -*-
"""Passe en noir satine les peintures blanches que Noir_Integral a gardees : extrados, volets, ailerons, tabs, aerofreins (dessus), nacelle radar, antennes de toit et antennes VOR.
Les finitions blanches interieures (dessous des aerofreins, coulisses, interieur des portes de train, emplanture) restent telles quelles."""
import numpy as np
import avion as A, uvmap as U

NOIR = np.array([29, 29, 30], float); G_NOIR = 79                                            # noir satine de Noir_Integral [M]


ANTENNE = ((-21.6, -18.9), (-22.8, -19.9), (-90.4, -74.2))                                   # antenne plate du flanc droit, blanche a l'origine (x, y, a en pouces) [M]
GRILLE = ((-19.2, -12.0), (-10., 0.), (-291.6, -278.8))                                      # grille d'aeration du flanc arriere droit, aluminium nu a l'origine [M]


def dans(P, B):
    """triangles entierement contenus dans la boite B"""
    lo, hi = P.min(1), P.max(1); return np.all([(lo[:, k] > B[k][0]) & (hi[:, k] < B[k][1]) for k in range(3)], 0)


def comble(C):
    """donne a chaque texel vide le numero d'un ilot voisin (pyramide) : pour traiter les marges comme l'ilot qu'elles bordent"""
    pyr = [C]
    while pyr[-1].shape[0] > 1: q = pyr[-1]; pyr.append(np.maximum(np.maximum(q[::2, ::2], q[1::2, ::2]), np.maximum(q[::2, 1::2], q[1::2, 1::2])))
    F = pyr[-1]
    for q in pyr[-2::-1]: H = np.repeat(np.repeat(F, 2, 0), 2, 1); F = np.where(q >= 0, q, H)
    return F


def etend(C, r=16):
    """marges : chaque texel vide a moins de r texels d'un ilot recoit le numero de l'ilot le plus proche (passes a 4 puis 8 voisins)"""
    C = C.copy(); T = slice(None); P4 = [((slice(1, None), T), (slice(None, -1), T)), ((slice(None, -1), T), (slice(1, None), T)), ((T, slice(1, None)), (T, slice(None, -1))), ((T, slice(None, -1)), (T, slice(1, None)))]; a, b = slice(1, None), slice(None, -1); P8 = P4 + [((a, a), (b, b)), ((a, b), (b, a)), ((b, a), (a, b)), ((b, b), (a, a))]
    for k in range(r):
        S = C.copy()
        for d, o in (P8 if k % 2 else P4): v = C[d]; q = S[o]; m = (v < 0) & (q >= 0); v[m] = q[m]
    return C


def dilate(m, r):
    m = m.copy()
    for k in range(r):
        s = m.copy(); s[1:] |= m[:-1]; s[:-1] |= m[1:]; s[:, 1:] |= m[:, :-1]; s[:, :-1] |= m[:, 1:]; m = s
    return m


def peinture(a, c, choix, gmax=60):
    """a : ALBD uint8 (n, n, 3) modifie sur place ; c : COMP uint8 (k, k, 3) modifie sur place ; choix : bool (n, n). Rend le nombre de texels noircis."""
    n, k = a.shape[0], c.shape[0]; f = n // k; h, b = a.max(2).astype(np.int16), a.min(2).astype(np.int16); C2 = c if f == 1 else np.repeat(np.repeat(c, f, 0), f, 1); neutre = (h - b < 18) & (C2[..., 2] < 32) & choix
    W = neutre & (b >= 186) & (C2[..., 1] < gmax); D = dilate(W, 4) & neutre & (h > 40); W |= D; yy, xx = np.nonzero(W); t = np.clip(h[yy, xx] / 229., .93, 1.05); t[h[yy, xx] < 186] = 1.; a[yy, xx] = np.clip(np.round(NOIR * t[:, None]), 0, 255).astype(np.uint8)
    w = W if f == 1 else W.reshape(k, f, k, f).any((1, 3)); ch = choix if f == 1 else choix.reshape(k, f, k, f).any((1, 3)); w = dilate(w, 2) & ch; g = c[..., 1]; z = w & (g < 76) & (c[..., 2] < 32); v = g[z].astype(float); c[..., 1][z] = np.clip(np.round(G_NOIR + np.clip((v - 39) * .4, -3, 3)), 0, 255).astype(np.uint8); return int(W.sum())


def choix(alb, L, n=4096):
    """texels a traiter pour une texture : ids des triangles choisis, marges comprises"""
    G = [i for i, g in enumerate(L.groupes) if g["alb"] == alb]; m = np.isin(L.g, G); P, N, UV, g = L.P[m], L.N[m], L.UV[m], L.g[m]; nn = np.array([L.groupes[i]["noeud"] for i in range(len(L.groupes))]); nom = nn[g]; c = P.mean(1)
    if alb == "TBM960_AILE_ALBD.png": z = np.ones(len(P), bool)
    elif alb == "TBM960_VOILURE_ALBD.png": z = np.isin(nom, [x % s for x in ("AILERON_%s_MESH", "TAB_%s_MESH", "VOLET_%s_MESH", "AILES_%s_MESH", "SPOILER_%s_MESH") for s in "GD"])      # les deux ailes : l'aileron droit a ses propres ilots (tab fixe)
    elif alb == "TBM960_EMPENNAGE_ALBD.png": z = np.isin(nom, A.FIXES) & ((c[:, 1] > 29) | dans(P, ANTENNE))
    C = U.remplit(UV, n); F = comble(C if z.all() else etend(C)); return z[np.maximum(F, 0)] & (F >= 0)


def grille(a, c, L, n=4096):
    """grille d'aeration droite : l'aluminium nu devient noir satine peint (metal 0, rugosite du noir) ; fentes et vis, deja sombres, inchangees"""
    G = [i for i, g in enumerate(L.groupes) if g["alb"] == "TBM960_EMPENNAGE_ALBD.png"]; m = np.isin(L.g, G); P, UV, g = L.P[m], L.UV[m], L.g[m]; z = dans(P, GRILLE) & np.isin(np.array([q["noeud"] for q in L.groupes])[g], A.FIXES); F = comble(etend(U.remplit(UV, n))); ch = z[np.maximum(F, 0)] & (F >= 0)
    k = c.shape[0]; f = n // k; w = ch.reshape(k, f, k, f).any((1, 3)) & (c[..., 2] > 100); W = ch & np.repeat(np.repeat(w, f, 0), f, 1) & (a.min(2) > 120); a[W] = NOIR.astype(np.uint8); c[..., 1][w] = G_NOIR; c[..., 2][w] = 0; return int(W.sum())
