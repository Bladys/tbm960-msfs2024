# -*- coding: utf-8 -*-
"""Patine des cales : caoutchouc poussiereux, aretes frottees, trace de pneu sur le flanc qui touche la roue, corde salie au contact du sol, fils tordus de chaque toron. F.P : pouces, repere de la famille."""
import numpy as np, math
from scipy.spatial import cKDTree
from patine import *
import cotes_cales as G

POUSSIERE, TERRE = (.300, .270, .225), (.150, .125, .095)
FILS, INCL = 9, math.radians(33)                                                 # fils visibles autour d'un toron ; ils sont tordus a l'inverse des torons et paraissent presque dans l'axe de la corde [P]
_T = {}


def _torons():
    """points de tous les torons : centre, tangente, direction vers l'exterieur de la corde, abscisse, numero"""
    if _T: return _T
    C, T, E, S, K = [], [], [], [], []; k = 0
    for cle in ("PR", "AV"):
        for P, ph in zip((lambda A, B, C_: (B, A, C_))(*G.corde(cle)), (.4, 1.3, 2.6)):
            P = np.asarray(P, float); L = G.torons(P, ph)
            for Q, _ in L:
                m = len(Q) * 4; u = np.linspace(0, len(Q) - 1, m); q = np.stack([np.interp(u, np.arange(len(Q)), Q[:, i]) for i in range(3)], 1); p = np.stack([np.interp(u, np.arange(len(Q)), P[:, i]) for i in range(3)], 1); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); e = q - p; e = e - (e * t).sum(1, keepdims=True) * t; e /= np.linalg.norm(e, axis=1, keepdims=True)
                C.append(q); T.append(t); E.append(e); S.append(np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); K.append(np.full(m, k)); k += 1
    _T.update(C=np.vstack(C), T=np.vstack(T), E=np.vstack(E), S=np.concatenate(S), K=np.concatenate(K)); _T["arbre"] = cKDTree(_T["C"]); return _T


def _fils(F):
    """phase des fils pour chaque pixel de corde : (masque, distance au sillon 0..1, numero du fil)"""
    m = F.est("corde_jaune", "corde_noire")
    if not m.any(): return m, None, None
    D = _torons(); P = F.P[m].astype(float); i = D["arbre"].query(P, workers=-1)[1]; w = P - D["C"][i]; t, e = D["T"][i], D["E"][i]; s = D["S"][i] + (w * t).sum(1); psi = np.arctan2((w * np.cross(t, e)).sum(1), (w * e).sum(1)); ph = FILS * (psi + s * math.tan(INCL) / G.R_TORON) / (2 * np.pi) + D["K"][i] * .37; n = np.floor(ph); return m, np.abs(ph - n - .5) * 2, n + 1000 * D["K"][i]


def RELIEF_P(F):
    m, d, _ = _fils(F); h = np.zeros(m.shape, np.float32)
    if d is None: return h
    h[m] = -.0085 * np.clip((d - .45) / .55, 0, 1) ** 1.4; from_ = ndi_plus_proche(m); return h[from_[0], from_[1]] * (dilate(m, 3))


def ndi_plus_proche(m):
    from scipy import ndimage as ND
    return ND.distance_transform_edt(~m, return_distances=False, return_indices=True)


def dilate(m, n):
    from scipy import ndimage as ND
    return ND.binary_dilation(m, iterations=n)


def ATLAS_P(F):
    x, y, a = F.P[..., 0], F.P[..., 1], F.P[..., 2]
    # caoutchouc : film gris, poussiere sur les pentes, pied plus sale, aretes blanchies par le sol
    c = F.est("cale_caoutchouc"); bouts = c & (np.abs(F.N[..., 0]) > .9); s_ = br(F, bouts, (.05, .55, .04), 3, 600); F.teinte(bouts * np.clip(.55 + .05 * s_ + .07 * br(F, bouts, (.9, .9, .9), 4, 599), 0, 1), (.050, .048, .044), .74)      # bouts scies : gris mat, traces de scie
    voile(F, c, .055, 1.6, 601); poussiere(F, c, .10, POUSSIERE, 602, 1.7); pied = c * marche(y, 1.5, .05); k = pied * np.clip(.18 + .32 * br(F, c, (1.3, .6, 1.3), 4, 603), 0, 1); F.teinte(k * .24, TERRE, .70); creux(F, c, .30, (.075, .067, .055), .72, 604, .7)
    eclats(F, c, .10, (.012, .050), .3 + 1.6 * marche(y, 1.2, .1), 605, (((.070, .068, .064), .7), ((.120, .112, .098), .3))); rayures(F, c, 150, (.2, 1.6), (.050, .049, .047), .62, 0, 606, None, .5)
    dessous = c & (F.N[..., 1] < -.8); F.teinte(dessous * np.clip(.45 + .25 * br(F, dessous, .5, 4, 607), 0, .9), TERRE, .80)
    # trace du pneu : bande mate, un peu plus claire, large comme la bande de roulement, sur le flanc qui le touche
    for cle in ("PR", "AV"):
        r = G.ROUES[cle]; a0 = G.A_AVANT if cle == "AV" else 0.0; h = r["pose"] - r["r"] * math.cos(math.radians(G.PENTE)); vers = np.sign(a0 - a) * F.N[..., 2]; m = c & (np.abs(a - a0) < 14) & (vers > .55); k = m * np.exp(-((y - h) / .85) ** 2) * marche(np.abs(x), r["l"] / 2 + .1, r["l"] / 2 - .5) * np.clip(.45 + .30 * br(F, m, (.5, .3, .3), 4, 611), 0, 1); F.teinte(k * .45, (.036, .034, .031), .74)
    # trait de moule sur les bouts : un filet courbe du trou vers le pied
    for cle in ("PR", "AV"):
        for b in (1, -1):
            M = np.linalg.inv(G.place(cle, b)); b_ = c & (np.abs(F.N[..., 0]) > .9) & (np.sign(a - (G.A_AVANT if cle == "AV" else 0)) == b) & (np.abs(a - (G.A_AVANT if cle == "AV" else 0)) < 14)
            if not b_.any(): continue
            Q = F.P[b_] @ M[:3, :3].T + M[:3, 3]; z, u = Q[:, 1] * 25.4, Q[:, 2] * 25.4; uc = np.interp(z, [0, 8, 18, 24, 33, 44], [-27, -26.4, -25.6, -23.7, -22.8, -20.9]); w = np.zeros(c.shape, np.float32); w[b_] = np.exp(-((u - uc) / .45) ** 2) * (z < 45); F.teinte(w * .75, (.0045, .0045, .0047), .70)
    # ruban : poussiere, bords salis
    r = F.est("ruban_reflechissant"); voile(F, r, .05, 1.1, 621); creux(F, r, .40, (.150, .085, .018), .55, 622, .5); poussiere(F, r, .030, POUSSIERE, 623, .9)
    # corde : fils, sillons sombres, salissure sous la corde et pres du noeud
    m, d, n = _fils(F)
    if d is not None:
        g = np.random.default_rng(7); clair = 1 + .11 * (np.modf(np.abs(np.sin(n * 12.9898) * 43758.5453))[0] * 2 - 1); sil = np.clip((d - .40) / .60, 0, 1) ** 1.4; F.c[m] = F.c[m] * (clair * (1 - .52 * sil))[:, None]; F.orm[..., 1][m] = np.clip(F.orm[..., 1][m] + .16 * sil + .04 * (clair - 1) / .11, .2, .95)
    j, nr = F.est("corde_jaune"), F.est("corde_noire"); k = j * marche(F.ao, .62, .25); F.teinte(k * .50, (.250, .105, .004), .60); bas = (j | nr) * marche(y, .62, .02) * np.clip(-F.N[..., 1] * .8 + .35, 0, 1); F.teinte(bas * np.clip(.40 + .30 * br(F, j | nr, .6, 4, 631), 0, 1) * .60, (.165, .115, .060), .78)
    taches = j * np.clip(-.25 + .55 * br(F, j, (1.6, 1.6, 1.6), 4, 632), 0, .8); F.teinte(taches * .30, (.290, .135, .016), .62); F.teinte(nr * np.clip(-.05 + .30 * br(F, nr, 1.2, 4, 633), 0, .6) * .5, (.075, .068, .058), .70)
    z = F.est("acier_galva"); voile(F, z, .06, .5, 641); creux(F, z, .50, (.090, .070, .048), .60, 642, .4)
