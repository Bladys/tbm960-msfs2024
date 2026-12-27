# -*- coding: utf-8 -*-
"""Patine des cales : caoutchouc uni et mat, aretes frottees, legere trace de pneu sur le flanc qui touche la roue ; corde : galbe des torons, fils tordus et sillons, que le maillage ne porte pas. F.P : pouces, repere de la famille."""
import numpy as np, math
from scipy.spatial import cKDTree
from patine import *
import cotes_cales as G

POUSSIERE, TERRE = (.300, .270, .225), (.150, .125, .095)
FILS, INCL = 9, math.radians(33)                                                 # fils visibles autour d'un toron ; ils sont tordus a l'inverse des torons et paraissent presque dans l'axe de la corde [P]
_T = {}


def _torons():
    """points de tous les torons : centre, tangente, direction vers l'exterieur de la corde, tangente de la corde, abscisse, numero, corde fine ou simple"""
    if _T: return _T
    C, T, E, A, S, K, Z = [], [], [], [], [], [], []; k = 0
    for cle in ("PR", "AV"):
        for P, ph, z in zip((lambda A_, B, C_: (B, A_, C_))(*G.corde(cle)), (.4, 1.3, 2.6), ("simple", "fine", "fine")):
            P = np.asarray(P, float); L = G.torons(P, ph); TA = G.triedre(P)[0]
            for Q, _ in L:
                m = len(Q) * 4; u = np.linspace(0, len(Q) - 1, m); lit = lambda M: np.stack([np.interp(u, np.arange(len(Q)), M[:, i]) for i in range(3)], 1); q, p, ta = lit(Q), lit(P), lit(TA); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); e = q - p; e = e - (e * ta).sum(1, keepdims=True) * ta; e /= np.linalg.norm(e, axis=1, keepdims=True)
                C.append(q); T.append(t); E.append(e); A.append(ta); S.append(np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); K.append(np.full(m, k)); Z.append(np.full(m, z == "fine")); k += 1
    _T.update(C=np.vstack(C), T=np.vstack(T), E=np.vstack(E), A=np.vstack(A), S=np.concatenate(S), K=np.concatenate(K), Z=np.concatenate(Z)); _T["arbre"] = cKDTree(_T["C"]); return _T


def _galbe(genre):
    """(angle autour de la corde depuis le milieu du toron, en radians) -> hauteur en pouces a ajouter au tube a facettes pour que l'ombrage soit celui d'un toron rond : integrale de l'ecart entre la vraie normale et la normale interpolee du maillage"""
    R = G.D_CORDE / 2; S = [(math.radians(a), r * R) for a, r in G.SECTION[genre]]; S = S + [(-S[0][0], S[0][1])]; P = np.array([(r * math.cos(a), r * math.sin(a)) for a, r in S]); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); nf = np.arctan2(-d[:, 0], d[:, 1])      # normale de chaque facette
    ns = [S[0][0]] + [np.average(nf[i:i + 2], weights=l[i:i + 2]) for i in range(len(nf) - 1)] + [S[-1][0]]; X, H = [], []; h = 0.0      # au fond du sillon la normale est radiale
    for i in range(len(l)):
        u = np.linspace(0, 1, 60); q = P[i] + d[i] * u[:, None]; th = np.arctan2(q[:, 1], q[:, 0]); base = ns[i] + (ns[i + 1] - ns[i]) * u; vraie = th + np.arcsin(np.clip(2 / math.sqrt(3) * np.sin(th), -1, 1)); e = np.clip(vraie - base, -math.radians(48), math.radians(48)); g = -np.tan(e); z = h + np.r_[0, np.cumsum((g[1:] + g[:-1]) / 2)] * l[i] / 59; X.append(th); H.append(z); h = z[-1]
    X, H = np.concatenate(X), np.concatenate(H); return X, H - H.max()


def _fils(F):
    """phase des fils pour chaque pixel de corde : (masque, distance au sillon 0..1, numero du fil, angle autour de la corde depuis le milieu du toron, corde fine)"""
    m = F.est("corde_jaune", "corde_noire")
    if not m.any(): return m, None, None, None, None
    D = _torons(); P = F.P[m].astype(float); i = D["arbre"].query(P, workers=-1)[1]; w = P - D["C"][i]; t, e, a = D["T"][i], D["E"][i], D["A"][i]; s = D["S"][i] + (w * t).sum(1); psi = np.arctan2((w * np.cross(t, e)).sum(1), (w * e).sum(1)); ph = FILS * (psi + s * math.tan(INCL) / G.R_TORON) / (2 * np.pi) + D["K"][i] * .37; n = np.floor(ph)
    v = w + G.R_HELICE * e; th = np.arctan2((v * np.cross(a, e)).sum(1), (v * e).sum(1)); bout = (D["S"][i] < .035) & (np.abs((F.N[m] * a).sum(1)) > .30); _B["bout"] = bout; _B["phase"] = ph; return m, np.where(bout, .2, np.abs(ph - n - .5) * 2), np.where(bout, 0, n + 1000 * D["K"][i]), np.where(bout, 0, th), D["Z"][i]      # bout : section coupee a chaud, fils fondus ensemble


_B = {}


def _blocs(F):
    """caoutchouc dans le repere de son bloc : masque, faces sciees, usure 0..1 (cretes des nervures, tour des bouts, sommet et pied), en images"""
    if _B.get("n") == F.n: return _B["v"]
    c = F.est("cale_caoutchouc"); P, N = F.P[c].astype(float), F.N[c]; X = np.zeros((len(P), 3)); d0 = np.full(len(P), 1e9)
    for cle in ("PR", "AV"):
        for b in (1, -1):
            M = np.linalg.inv(G.place(cle, b)); Q = (P @ M[:3, :3].T + M[:3, 3]) * G.IN; d = np.abs(Q[:, 2]) + 3 * np.maximum(np.abs(Q[:, 0]) - G.LONG / 2, 0); m = d < d0; X[m] = Q[m]; d0[m] = d[m]
    p = np.c_[np.abs(X[:, 2]), X[:, 1]]; b = G.L_CREUX + 5.8; C = [G.flanc(s * (b + k * G.PAS_NERV) + e * 3.6, G.SAILLIE - (G.BAS if s > 0 else 0) - .1) for s in (1, -1) for k in (0, 1, 2) for e in (1, -1)] + [np.array([69.9, 11.5]), np.array([7.0, G.HAUT - 2.8])]      # aretes vives du profil
    dc = cKDTree(np.array(C)).query(p, workers=-1)[0]; D = G._demi(); t = np.linspace(0, len(D) - 1, 4000); tour = np.c_[np.interp(t, np.arange(len(D)), D[:, 0]), np.interp(t, np.arange(len(D)), D[:, 1])]; db = cKDTree(tour).query(p, workers=-1)[0]; scie = np.abs(N[:, 0]) > .9; de = np.where(scie, db, G.LONG / 2 - np.abs(X[:, 0]))      # distance a l'arete sciee, vue du bout ou du flanc
    img = lambda v: (lambda a: (a.__setitem__(c, v), a)[1])(np.zeros(c.shape, np.float32)); n1, n2 = br(F, c, (.55, .14, .14), 4, 660)[c], br(F, c, (.09, .07, .07), 3, 661)[c]
    u = np.where(scie, 0, np.exp(-(dc / 1.25) ** 2)) * np.clip(.42 + .34 * n1 + .22 * n2, 0, 1) + np.exp(-(de / 1.7) ** 2) * np.clip(.62 + .30 * n1 + .26 * n2, 0, 1); _B.update(n=F.n, v=(c, img(scie) > .5, img(np.clip(u, 0, 1)))); return _B["v"]


def RELIEF_P(F):
    """relief de la corde : galbe rond des trois torons (le maillage n'a que neuf ou douze pans) et fils tordus de chaque toron ; relief du caoutchouc : barre extrudee puis sciee, donc filets dans la longueur, grain mat, bulles crevees, traces de scie aux bouts, aretes mangees"""
    m, d, _, th, z = _fils(F); h = np.zeros(m.shape, np.float32); c, scie, use = _blocs(F); fl = c & ~scie
    k = .0013 * br(F, c, (.050, .050, .050), 2, 651) * c + .0010 * br(F, fl, (4.0, .040, .040), 2, 650) * fl + .0017 * br(F, scie, (.05, .70, .034), 3, 600) * scie - .0055 * np.clip((br(F, c, (.050, .050, .050), 1, 652) - 2.1) / .5, 0, 1) * c - .0048 * use * np.clip(.7 + .35 * br(F, c, (.10, .05, .05), 3, 662), 0, 1.6) * c
    i = ndi_plus_proche(c); g = (k[i[0], i[1]] * dilate(c, 3)).astype(np.float32)
    if d is None: return g
    v = np.zeros(len(d))
    for genre, q in (("fine", z), ("simple", ~z)): X, H = _galbe(genre); v[q] = np.interp(th[q], X, H)
    h[m] = v - .0090 * np.clip((d - .40) / .60, 0, 1) ** 1.5 * np.clip(1.25 - np.abs(th) / math.radians(60), 0, 1); i = ndi_plus_proche(m); return np.where(dilate(m, 3), h[i[0], i[1]], g)


def ndi_plus_proche(m):
    from scipy import ndimage as ND
    return ND.distance_transform_edt(~m, return_distances=False, return_indices=True)


def dilate(m, n):
    from scipy import ndimage as ND
    return ND.binary_dilation(m, iterations=n)


def ATLAS_P(F):
    x, y, a = F.P[..., 0], F.P[..., 1], F.P[..., 2]
    # caoutchouc : uni, un peu de poussiere au fond des gorges et au pied, aretes blanchies par le sol ; rien d'autre (cales d'un avion entretenu)
    c = F.est("cale_caoutchouc"); bouts = c & (np.abs(F.N[..., 0]) > .9); s_ = br(F, bouts, (.05, .55, .04), 3, 600); F.teinte(bouts * np.clip(.35 + .05 * s_, 0, 1), (.030, .029, .027), .78)      # bouts scies : un peu plus gris et plus mats, traces de scie
    creux(F, c, .16, (.060, .054, .045), .70, 604, .7); pied = c * marche(y, .9, .05); F.teinte(pied * .16, TERRE, .78)
    eclats(F, c, .05, (.010, .036), .1 + 1.9 * marche(y, 1.0, .1), 605, (((.055, .053, .050), .8), ((.090, .085, .076), .2))); rayures(F, c, 36, (.2, 1.2), (.030, .029, .028), .66, 0, 606, None, .35)
    _, _, use = _blocs(F); F.teinte(use * .58, (.0660, .0630, .0575), .80); g_ = br(F, c, (.050, .050, .050), 2, 651); F.fonce(c * np.clip(.05 - .07 * g_, 0, .30)); F.orm[..., 1][c] = np.clip(F.orm[..., 1][c] + .020 * g_[c], .60, .88)      # aretes et cretes blanchies par le beton ; le grain se voit aussi un peu dans la teinte et le mat
    dessous = c & (F.N[..., 1] < -.8); F.teinte(dessous * .30, TERRE, .82)
    # trace du pneu : bande mate a peine plus claire, large comme la bande de roulement, sur le flanc qui le touche
    for cle in ("PR", "AV"):
        r = G.ROUES[cle]; a0 = G.A_AVANT if cle == "AV" else 0.0; h = r["pose"] - r["r"] * math.cos(math.radians(G.PENTE)); vers = np.sign(a0 - a) * F.N[..., 2]; m = c & (np.abs(a - a0) < 14) & (vers > .55); k = m * np.exp(-((y - h) / .55) ** 2) * marche(np.abs(x), r["l"] / 2 + .1, r["l"] / 2 - .5) * np.clip(.7 + .15 * br(F, m, (.5, .3, .3), 4, 611), 0, 1); F.teinte(k * .22, (.032, .030, .028), .78)
    # trait de moule sur les bouts : un filet courbe du trou vers le pied
    for cle in ("PR", "AV"):
        for b in (1, -1):
            M = np.linalg.inv(G.place(cle, b)); b_ = c & (np.abs(F.N[..., 0]) > .9) & (np.sign(a - (G.A_AVANT if cle == "AV" else 0)) == b) & (np.abs(a - (G.A_AVANT if cle == "AV" else 0)) < 14)
            if not b_.any(): continue
            Q = F.P[b_] @ M[:3, :3].T + M[:3, 3]; z, u = Q[:, 1] * 25.4, Q[:, 2] * 25.4; uc = np.interp(z, [0, 8, 18, 24, 33, 44], [-27, -26.4, -25.6, -23.7, -22.8, -20.9]); w = np.zeros(c.shape, np.float32); w[b_] = np.exp(-((u - uc) / .45) ** 2) * (z < 45); F.teinte(w * .75, (.0045, .0045, .0047), .74)
    # ruban : bords a peine salis
    r = F.est("ruban_reflechissant"); creux(F, r, .10, (.150, .075, .018), .55, 622, .5)
    # corde : fils, sillons sombres entre les torons, un peu de salissure sous la corde
    m, d, n, th, _ = _fils(F)
    if d is not None:
        clair = 1 + .07 * (np.modf(np.abs(np.sin(n * 12.9898) * 43758.5453))[0] * 2 - 1); sil = np.clip((d - .40) / .60, 0, 1) ** 1.4; fond = np.clip((np.abs(np.degrees(th)) - 34) / 26, 0, 1); fond = fond * fond * (3 - 2 * fond)      # fond : creux entre deux torons
        f3 = _B["phase"] * 4; fil = np.abs(f3 - np.floor(f3) - .5) * 2 * ~_B["bout"]      # filaments dans chaque fil, quatre fois plus fins
        F.c[m] = F.c[m] * (clair * (1 - .30 * sil) * (1 - .09 * fil) * (1 - .72 * fond))[:, None]; F.orm[..., 1][m] = np.clip(F.orm[..., 1][m] + .12 * sil + .14 * fond, .2, .95); F.ao[m] = F.ao[m] * (1 - .62 * fond); q = np.zeros(m.shape, np.float32); q[m] = _B["bout"]; F.teinte(q * .55, (.115, .060, .012), .36)
    j, nr = F.est("corde_jaune"), F.est("corde_noire"); bas = (j | nr) * marche(y, .45, .02) * np.clip(-F.N[..., 1] * .8 + .35, 0, 1); F.teinte(bas * .14, (.165, .115, .060), .74); F.teinte(j * np.clip(-.25 + .45 * br(F, j, (1.6, 1.6, 1.6), 4, 632), 0, .8) * .08, (.290, .135, .016), .60)
    z = F.est("acier_galva"); creux(F, z, .12, (.090, .070, .048), .60, 642, .4)
