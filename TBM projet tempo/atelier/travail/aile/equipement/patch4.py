# -*- coding: utf-8 -*-
import os
f = os.environ["FDW"] + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloc_(debut, fin, neuf):
    global s
    assert s.count(debut) == 1, (s.count(debut), debut[:80]); i = s.index(debut); j = s.index(fin, i + 1); s = s[:i] + neuf + s[j:]
rempl("RC = RR + .05; AX_Y = -4.24;", "RC = RR - .03; AX_Y = -4.26;")
rempl("A_FENTE = -143.7   ", "A_FENTE = -143.95  "); rempl("vis .48 in derrière", "vis .5 in derrière")
rempl("A_QUEUE = -153.6                                                               # bout de queue [M] -152,9 (D-FBNV) à -155,5 (N850BN)", "A_QUEUE = -153.9                                                               # bout de queue [M] -153 (EBACE 554), -154,2 (F-HEGM), -155,5 (N850BN)")
bloc_("# corps du dessous : ellipse de demi-axes B", "# capot du dessus : le cylindre", '''# corps du dessous : sous la ligne h = -E, |s/B|^p + |y/(D-E)|^p = 1 ; rond à l'anneau, en carène arrondie à la queue. D, E, p ajustés sur la silhouette basse d'EBACE 554 et F-HEGM et sur la courbe de la fente [M] +-.05 in
_D = table([(-157, 2.06), (-153.6, 2.08), (-152, 2.51), (-150, 3.26), (-147, 4.10), (-143.7, 4.80), (-140, 5.36), (-136.5, 5.75), (-133, 5.96), (-130.3, RC), (-124, RC)])
_E = table([(-157, 1.67), (-153.6, 1.67), (-148, 1.15), (-143.7, .60), (-139, .31), (-134, 0), (-130, 0), (-124, 0)])
_P = table([(-157, 1.28), (-152, 1.32), (-147, 1.50), (-143.7, 1.67), (-139, 1.78), (-135, 1.86), (-131.5, 2), (-124, 2)])
_B = table([(-157, .05), (-154.02, .05), (-153.9, .62), (-153.6, 1.05), (-153.0, 1.50), (-151.4, 2.20), (-149.2, 2.95), (-146.5, 3.76), (-144, 4.42), (-141.5, 4.85), (-139, 5.18), (-136.5, 5.48), (-134, 5.76), (-131.8, 5.88), (-130.5, RC), (-124, RC)])


def nacelle(P):
    """champ du corps du dessous (sans l'aile)"""
    w = P - OR; z = w @ UR; h = w @ NR; s = P[:, 0] - X0; a = OR[2] + z; B, D, E, p = _B(a), _D(a), _E(a), _P(a); y = h + E; bas = y < 0; r = np.where(bas, D - E, RC + E); p = np.where(bas, p, 2.0); u, v = np.abs(s) / B, np.abs(y) / r
    n = np.maximum((u ** p + v ** p) ** (1 / p), 1e-6); g = n ** (1 - p) * np.hypot(u ** (p - 1) / B, v ** (p - 1) / r); return np.maximum((n - 1) / np.maximum(g, .05), A_QUEUE - a)


''')
bloc_("# capot du dessus : le cylindre", "_couture = lambda z", '''# capot du dessus : le cylindre du radome prolongé tout droit, qui sort de l'extrados en langue ; bout franc de 2 in [M] F-HEGM, N694PB, TBM 980 AOPA ; [O] vue de dessus officielle
_BAISSE = table([(-16.5, .16), (-14.2, .07), (-12, .02), (-10, 0), (9, 0)])      # la crête s'abaisse à peine au bout, en fonction de z
_EP = table([(-146, .040), (-135.9, .040), (-135.5, .0), (-135.2, -.5), (-124, -.5)])                    # semelle au-dessus de la peau : la langue seulement
_CONGE = table([(-146, .22), (-137, .35), (-135.6, .35), (-135.1, .04), (-124, .04)])
EMPREINTE = np.array([(7.0, -126.0), (7.0, -134.6), (4.6, -135.1), (3.66, -135.4), (3.12, -136.3), (2.62, -137.3), (2.15, -138.4), (1.72, -139.7), (1.42, -141.0), (1.22, -142.3), (1.10, -143.1), (.80, -143.42), (0, -143.46),
                      (-.74, -143.42), (-1.0, -143.1), (-1.10, -142.3), (-1.28, -141.0), (-1.60, -139.7), (-2.03, -138.4), (-2.48, -137.3), (-2.97, -136.3), (-3.50, -135.4), (-4.6, -135.1), (-7.0, -134.6), (-7.0, -126.0)])      # (X local, a)


def au_ras(X, a):
    """x (H) du point de l'extrados situé à l'écart local X et à la station a"""
    x = X0 + X * EX[0]
    for _ in range(6): x = X0 + X * EX[0] + local(np.stack([x, G.y_haut(x, a), a], 1))[:, 1] * EY[0]
    return x


''')
rempl("e = c._polygone(EMPREINTE)(np.stack([P[:, 0] - X0, a], 1));", "e = c._polygone(EMPREINTE)(np.stack([L[:, 0], a], 1));")
bloc_("_PLI = np.array([(78, -1.36)", "_LIGNE = np.array(", "_PLI = np.array([(77, -1.42), (71, -1.76), (66, -2.08), (61, -2.44), (56, -2.86), (50, -3.40), (44, -4.03), (38, -4.68), (33.5, -5.22), (29.5, -5.65)])                # pli : angle depuis Y (degrés) et z [M] F-HEGM, N694PB et TBM 980, +-.2 in\n")
rempl("T_ = np.r_[rb * (1 - np.cos(np.linspace(0, PI / 2, 5))) / lb, np.linspace(.11, .90, 8), 1 - ra * (1 - np.cos(np.linspace(PI / 2, 0, 4))) / lb]; m = 3", "T_ = np.r_[rb * (1 - np.cos(np.linspace(0, PI / 2, 4))) / lb, np.linspace(.12, .89, 7), 1 - ra * (1 - np.cos(np.linspace(PI / 2, 0, 3))) / lb]; m = 2")
rempl("t = T_.copy(); t[0], t[-1] = r0 / lb, 1 - r0 / lb; W = wmax(r0);", "t = r0 / lb + T_ * (1 - 2 * r0 / lb); W = wmax(r0);")
rempl("t = np.linspace(0, 1, 15); q = _fin(_LIGNE, t);", "nb = 12; t = np.linspace(0, 1, nb); q = _fin(_LIGNE, t);")
rempl("ha = .024 * np.sqrt(k) - .004 * (k <= 0)", "ha = .034 * np.sqrt(k) - .004 * (k <= 0)")
rempl("prof = [(-.055, -.035 * np.ones(15)), (-.028, ha), (.028, ha), (.055, -.035 * np.ones(15))];", "prof = [(-.066, -.035 * np.ones(nb)), (-.034, ha), (.034, ha), (.066, -.035 * np.ones(nb))];")
bloc_("            for i in range(14): q.append((r * 15 + i,", "        met(P, q, nn, uu)\n    return T._objet", '''            for i in range(nb - 1): q.append((r * nb + i, r * nb + i + 1, r2 * nb + i + 1, r2 * nb + i)); nn.append([nv[r][i], nv[r][i + 1], nv[r2][i + 1], nv[r2][i]] if r < 3 else [-nr[i], -nr[i + 1], -nr[i + 1], -nr[i]]); uu.append([(dec + 28 + lg[i], 5 + .1 * r), (dec + 28 + lg[i + 1], 5 + .1 * r), (dec + 28 + lg[i + 1], 5.1 + .1 * r), (dec + 28 + lg[i], 5.1 + .1 * r)])
        for i, s_ in ((0, -1), (nb - 1, 1)): q.append(tuple(r * nb + i for r in range(4))); nn.append([s_ * norme(tg[i])] * 4); uu.append([(dec + 45, 5), (dec + 45.05, 5), (dec + 45.05, 5.1), (dec + 45, 5.1)])
''')
rempl('''    return T._objet("EQ_RADAR_OREILLES", np.concatenate(V), FA,''', '''    V, inv = np.unique(np.round(np.concatenate(V), 4), axis=0, return_inverse=True); inv = inv.ravel(); FA = [tuple(int(inv[i]) for i in f) for f in FA]      # sommets communs soudés
    return T._objet("EQ_RADAR_OREILLES", V, FA,''')
# --- cordon de mastic
bloc_("def contour_mastic(n=361):", "def sur_corps(y, a, cote):", '''def contour_mastic(h=0.0, n=421):
    """ligne (u, v) où le corps rencontre la peau levée de h : de l'extrados côté emplanture (sous l'oreille), autour de la queue, à l'extrados côté bout d'aile"""
    ce = np.array([-X0, 8.0]); v0, u0 = -4.9, 4.3; A = np.linspace(math.atan2(v0 - 8.0, u0), PI + math.atan2(8.0 - v0, u0), n); d = np.stack([np.cos(A), np.sin(A)], 1); t = np.linspace(.5, 24, 471); L = []; h = np.broadcast_to(h, n)
    for q, h_ in zip(d, h): X = PEAU.point(ce + t[:, None] * q, np.full(len(t), h_)); f = nacelle(X); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; k = f[i] / (f[i] - f[i + 1]); L.append(ce + (t[i] + k * (t[i + 1] - t[i])) * q)
    return np.array(L)


def cordon():
    """congé de mastic : .25 in sur le flanc du corps, .13 in sur la peau, plus fin au bout de la queue [M] EBACE 554, F-HEGM ; rend la nappe et la ligne de contact"""
    C = contour_mastic(); k = np.interp(C[:, 1], [-4, -1, 17, 21], [.6, 1, 1, .55]); H = .25 * k; C1 = contour_mastic(H); s = T.longueur(C, False); g = [0.0]
    while g[-1] < s[-1]: v = np.interp(g[-1], s, C[:, 1]); g.append(g[-1] + (.8 if v < -2 else .40 if v < 1.6 else 1.7 if v < 15 else .95 if v < 20 else .32))
    i = np.unique(np.searchsorted(s, np.array(g) * s[-1] / g[-1]).clip(0, len(s) - 1)); t = np.gradient(C, axis=0); N = np.stack([t[:, 1], -t[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(((C - [-X0, 8.0]) * N).sum(1).mean()); k, H, C, C1, N, m = k[i, None], H[i], C[i], C1[i], N[i], len(i); o = np.ones(m)
    V = np.concatenate([PEAU.point(C + .14 * k * N, -.006 * o), PEAU.point(C + .075 * k * N, .055 * k[:, 0]), PEAU.point(.55 * C + .45 * C1 + .035 * k * N, .50 * H), PEAU.point(C1 - .012 * N, H)]); L = T.longueur(C, False); FA, U = [], []
    for r in range(3):
        for j in range(m - 1): FA.append((r * m + j, r * m + j + 1, (r + 1) * m + j + 1, (r + 1) * m + j)); U.append([(L[j], .1 * r), (L[j + 1], .1 * r), (L[j + 1], .1 * r + .1), (L[j], .1 * r + .1)])
    q = [V[b] for b in FA[m // 2][:3]]; ext = PEAU.normale(C[m // 2][None])[0]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ ext < 0: FA = [f[::-1] for f in FA]; U = [u[::-1] for u in U]
    p = Piece(); p.ajoute(V, FA, U, "mastic_noir"); return garde_sens(lisse(p, 80)), C


''')
bloc_("    C = contour_mastic(); mas = T.moulure(", "    # vis fraisées : deux derrière la fente", '''    mas, C = cordon()
    E = EMPREINTE[3:-3]; X = np.stack([au_ras(E[:, 0], E[:, 1]), E[:, 1]], 1); lis = T.moulure(PEAU, uv(X[:, 0], X[:, 1], "h"), [(-.02, -.02), (.070, -.02), (.060, .010), (-.02, .070)], "mastic_noir", ferme=False)
''')
rempl("av = A_FENTE - .48", "av = A_FENTE - .51"); rempl("x = X0 + .85 * s; y = np.linspace(-6.0, -9.0, 300); P = np.stack([np.full(300, x), y, np.full(300, A_QUEUE + .62)], 1)", "x = X0 + .62 * s; y = np.linspace(-6.0, -9.0, 300); P = np.stack([np.full(300, x), y, np.full(300, A_QUEUE + .80)], 1)")
rempl('[pose(x, float(G.BOUDIN_H(x)) + G.RETRAIT_VIS_BOUDIN, "h") for x in (183.45, 172.55)]', '[pose(x, -134.83, "h") for x in (182.80, 172.10)]')
# --- radome : anneau clair entre radome et capot, facettes
rempl('prof = [(Z_JOINT + .03, 0), (Z_JOINT + .03, 5.86), (Z_JOINT + .05, 5.925), (Z_JOINT + .115, 5.925), (Z_JOINT + .12, RR)]', 'prof = [(Z_JOINT - .02, 0), (Z_JOINT - .02, RR - .07), (Z_JOINT + .006, RR - .050), (Z_JOINT + .125, RR - .050), (Z_JOINT + .125, RR - .020), (Z_JOINT + .150, RR)]')
rempl('fins = ["antenne_noire", "alu_brosse", "alu_brosse"] + ["antenne_noire"] * (len(prof) - 4)', 'fins = ["antenne_noire", "joint_blanc", "joint_blanc", "alu_brosse", "alu_brosse"] + ["antenne_noire"] * (len(prof) - 6)')
rempl('R = revolution(prof, 48, "antenne_noire"', 'R = revolution(prof, 40, "antenne_noire"'); rempl("vis_ronde_croix(.44, 12), L)", "vis_ronde_croix(.44, 10), L)")
rempl("A = 2 * PI * np.arange(6) / 6; B = np.concatenate", "A = 2 * PI * np.arange(5) / 5; B = np.concatenate"); rempl("# pastilles hexagonales, à .013 in du fond", "# pastilles à .013 in du fond"); rempl("q = tuple(6 * i + j for j in range(5, -1, -1));", "q = tuple(5 * i + j for j in range(4, -1, -1));")
rempl('"EQ_RADAR_COLLIER", triangles=1150, fin="fuselage_ext", pas=.05)', '"EQ_RADAR_COLLIER", triangles=900, fin="fuselage_ext", pas=.05)'); rempl('"EQ_RADAR_CORPS", triangles=850,', '"EQ_RADAR_CORPS", triangles=800,'); rempl('(172.6, -9.8, -154.2), (183.6, -5.0, -143.4), "EQ_RADAR_QUEUE", triangles=360', '(172.6, -9.8, -154.4), (183.6, -5.0, -143.6), "EQ_RADAR_QUEUE", triangles=320'); rempl('(171.6, -10.8, -144.0), (184.5, -1.0, -129.3)', '(171.6, -10.8, -144.2), (184.5, -1.0, -129.3)')
rempl('eclate=(0, -3, 2), atlas="X", densite=.7, **k)', 'eclate=(0, -3, 2), atlas="X", densite=.7, ouvert=1, **k)')
# --- sonde, embase
rempl('six_pans(.55, .20, 0, "acier_nu", .045)', 'six_pans(.55, .20, 0, "acier_nu", .045, deux_faces=True)')
rempl('(-1.05, rb - .20)], 28, "alu_noir_fond"', '(-1.05, rb - .20)], 24, "alu_noir_fond"'); rempl('(-.18, rt - .015)], 36, "gris_boitier"', '(-.18, rt - .015)], 28, "gris_boitier"')
open(f, "w", encoding="utf8").write(s)
