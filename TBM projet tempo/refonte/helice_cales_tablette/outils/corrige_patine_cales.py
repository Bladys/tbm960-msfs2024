# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/cales/"
remplace(S + "pieces_cales_blocs.py", [("rond = lambda x: (9000.0 + r[x] * math.cos(a[x]), r[x] * math.sin(a[x]))", "rond = lambda x: (9000.0 - r[x] * math.cos(a[x]), r[x] * math.sin(a[x]))")])
t = open(S + "patine_cales.py", encoding="utf-8").read().replace("\r\n", "\n"); a = t.index("def _torons():"); neuf = '''def _torons():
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
    v = w + G.R_HELICE * e; th = np.arctan2((v * np.cross(a, e)).sum(1), (v * e).sum(1)); return m, np.abs(ph - n - .5) * 2, n + 1000 * D["K"][i], th, D["Z"][i]


def RELIEF_P(F):
    """relief de la corde : galbe rond des trois torons (le maillage n'a que neuf ou douze pans) et fils tordus de chaque toron"""
    m, d, _, th, z = _fils(F); h = np.zeros(m.shape, np.float32)
    if d is None: return h
    v = np.zeros(len(d))
    for genre, q in (("fine", z), ("simple", ~z)): X, H = _galbe(genre); v[q] = np.interp(th[q], X, H)
    h[m] = v - .0090 * np.clip((d - .40) / .60, 0, 1) ** 1.5 * np.clip(1.25 - np.abs(th) / math.radians(60), 0, 1); i = ndi_plus_proche(m); return h[i[0], i[1]] * (dilate(m, 3))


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
        F.c[m] = F.c[m] * (clair * (1 - .40 * sil) * (1 - .72 * fond))[:, None]; F.orm[..., 1][m] = np.clip(F.orm[..., 1][m] + .12 * sil + .14 * fond, .2, .95); F.ao[m] = F.ao[m] * (1 - .62 * fond)
    j, nr = F.est("corde_jaune"), F.est("corde_noire"); bas = (j | nr) * marche(y, .45, .02) * np.clip(-F.N[..., 1] * .8 + .35, 0, 1); F.teinte(bas * .14, (.165, .115, .060), .74); F.teinte(j * np.clip(-.25 + .45 * br(F, j, (1.6, 1.6, 1.6), 4, 632), 0, .8) * .08, (.290, .135, .016), .60)
    z = F.est("acier_galva"); creux(F, z, .12, (.090, .070, .048), .60, 642, .4)
'''
remplace(S + "patine_cales.py", [(t[a:], neuf), ('"""Patine des cales : caoutchouc poussiereux, aretes frottees, trace de pneu sur le flanc qui touche la roue, corde salie au contact du sol, fils tordus de chaque toron. F.P : pouces, repere de la famille."""', '"""Patine des cales : caoutchouc uni et mat, aretes frottees, legere trace de pneu sur le flanc qui touche la roue ; corde : galbe des torons, fils tordus et sillons, que le maillage ne porte pas. F.P : pouces, repere de la famille."""')])
