def feuille(nom, point, normale, C, trous=(), ep=3.0, b=0.0, fin=JAUNE, aretes=(), dos=None, creux=None):
    """tôle pliée d'épaisseur ep dessinée à plat (mm) et portée sur sa forme par point(P) et normale(P) ; C : contour ; aretes : lignes de pli à respecter ; b : chanfrein du pourtour (0 : arête vive, l'arrondi vient de la texture).
    trous : (u, v, rayon, segments, profondeur du bord tombé, arrondi) ; le bord tombé vers l'intérieur est d'un seul tenant avec la tôle ; creux(P) : la tôle fait un caisson fermé, l'envers n'est construit que là où creux est vrai. Rend un objet aux normales exactes."""
    C = T.direct(np.asarray(C, float)) * m; lig = [np.asarray(l, float) * m for l in aretes]; C = T._accroche(C, lig, .06); Ci = T.decale(C, -b * m) if b else C; lig = [T._bouts(l, [Ci], (b * 1.6 + .5) * m) for l in lig]; cer = []
    for u, v, r, n, prof, a in trous: g = 2 * math.pi * np.arange(n) / n; cer.append((np.array([u, v]), np.stack([np.cos(g), np.sin(g)], 1), r, prof, a))
    P, tr, bo, _ = T.triangule(Ci, [(c + (r + a) * e) * m for c, e, r, pr, a in cer], (90.0, 90.0), lig); P = P / m; X, N = point(P), normale(P); k = len(P); V = [X, X - ep * N]; te = [t for t in tr if creux is None or creux(P[list(t)].mean(0))]; F = [tuple(t) for t in tr] + [tuple(t[::-1] + k) for t in te]; NN = [N[i] for t in tr for i in t] + [-N[i] for t in te for i in t[::-1]]
    UV = [tuple(P[i] * m) for t in tr for i in t] + [(-P[i][0] * m + 60, P[i][1] * m) for t in te for i in t[::-1]]; M = [fin] * len(tr) + [dos or fin] * len(te); nv = 2 * k; ou = 200.0

    def bande(I0, N0, I1, N1, larg, L, y, fi=fin):
        q = len(I0)
        for i in range(q): j = (i + 1) % q; F.append((I0[i], I1[i], I1[j], I0[j])); NN.extend([N0[i], N1[i], N1[j], N0[j]]); UV.extend([(ou + L[i], -y), (ou + L[i], -y - larg), (ou + L[i + 1], -y - larg), (ou + L[i + 1], -y)]); M.append(fi)
    # chant du pourtour : biseau, champ, biseau
    Cm = C / m; de = T._dehors(C); Xc, Nc = point(Cm), normale(Cm); D = point(Cm + de * .4) - Xc; D -= (D * Nc).sum(1, keepdims=True) * Nc; D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); q = len(C); L = T.longueur(C); av = np.array(bo[0]); y = 0.0
    if b: i0 = np.arange(q) + nv; V.append(Xc - b * Nc); i1 = i0 + q; V.append(Xc - (ep - b) * Nc); nv += 2 * q; S = ((av, Nc, i0, D, b), (i0, D, i1, D, ep - 2 * b), (i1, D, av + k, -Nc, b))
    else: S = ((av, D, av + k, D, ep),)
    for A, NA, B, NB, l in S: bande(A, NA, B, NB, l * m, L, y * m); y += l
    for (c, e, r, prof, a), bi in zip(cer, bo[1:]):
        ou += 40.0; e = e[::-1]; bi = np.array(bi); q = len(e); O = point(np.repeat(c[None], q, 0)); Nf = normale(np.repeat(c[None], q, 0)); E = point(c + e) - O; E /= np.linalg.norm(E, axis=1, keepdims=True); P0 = c + e * r; X0 = point(P0); X1 = point(c + e * (r + ep * .82)); L = np.r_[0, np.cumsum(np.full(q, 2 * r * math.sin(math.pi / q)))] * m
        idx = [np.arange(q) + nv + z * q for z in range(2 if creux else 3)]; V += [X0 - a * .8 * Nf, X0 - prof * Nf] + ([] if creux else [X1 - prof * Nf]); nv += len(idx) * q; y = 0.0; S = [(bi, Nf, idx[0], -E, 1.4 * a), (idx[0], -E, idx[1], -E, prof - .8 * a)] + ([] if creux else [(idx[1], -Nf, idx[2], -Nf, ep), (idx[2], E, bi + k, E, prof - ep)])
        for A, NA, B, NB, l in S: bande(A, NA, B, NB, l * m, L, y * m); y += l
    V = np.concatenate(V); u, inv = np.unique(np.concatenate([np.asarray(f) for f in F]), return_inverse=True); i = np.cumsum([0] + [len(f) for f in F]); F = [tuple(int(z) for z in inv[i[j]:i[j + 1]]) for j in range(len(F))]; return T._objet(nom, V[u] * m, F, np.array(NN), np.array(UV, float), M)      # sommets inutiles retirés


def fourche():
    """une seule tôle de 5 mm pliée : deux joues, âme avant percée ; l'arrière des joues reste hors du cercle balayé par le nez du capot quand il s'ouvre"""
    U = lambda a: F_U1 + F_A - F_R - a; lug = [(AV_A + 20 * math.cos(math.radians(g)), AV_H + 20 * math.sin(math.radians(g))) for g in np.arange(-30, -135, -25.0)]; bo = [(BOULON[0] + 16 * math.cos(math.radians(g)), BOULON[1] + 16 * math.sin(math.radians(g))) for g in np.arange(-132, -276, -36.0)]
    ar = [(500, 172), (533, 214), (540, 232), (540, 268), (546, 277), (555.5, 291), (564.5, 305), (571, 316)]; o = [(590 + 13 * math.cos(math.radians(g)), 306 + 13 * math.sin(math.radians(g))) for g in np.arange(104, -30, -26.0)]
    c = [(589.5, 202.0), (589.5, 168.0), (587.0, 157.5)] + lug + bo + ar + o + [(601.0, 297.6), (588.6, 296.4)]; D = [(U(a), h) for a, h in c] + [(F_U1 - .2, F_H[1])]; G_ = [(-u, h) for u, h in D[::-1]]; plis = [[(s * u, F_H[0]), (s * u, F_H[1])] for s in (1, -1) for u in (F_U0, (F_U0 + F_U1) / 2)]
    return feuille("x", lambda P: _fourche(P)[0], lambda P: _fourche(P)[1], D + G_, [(0, 256.5, 34.0, 28, 10.0, 1.6)], 5.0, 0.0, JAUNE, plis)


def timon():
    """caisson de tôle pliée de 3 mm : face avant à cinq trous, flancs, retours arrière ; les flancs descendent autour du pivot ; l'envers n'existe que sur les flancs, seuls visibles par les trous et sous le caisson"""
    aP, hP = 590.0, 306.0; U = lambda a, h: t_u(h)[1] + t_av(h) - T_R - a; o = [(aP + 10 * math.cos(math.radians(g)), hP + 10 * math.sin(math.radians(g))) for g in np.arange(62, -108, -28.0)]
    D = [(t_u(T_BAS)[1], t_v(T_BAS))] + [(U(a, h), t_v(h)) for a, h in o] + [(t_u(318.6)[2], t_v(318.6)), (t_u(324)[3], t_v(324)), (t_u(331)[4], t_v(331)), (t_u(T_HAUT)[4], t_v(T_HAUT))]; D = [(float(u), float(v)) for u, v in D]; E = D + [(-u, v) for u, v in D[::-1]]
    l = lambda k, h0, z=0.0: [[(s * float(t_u(h)[k] + z), float(t_v(h))) for h in (h0, T_HAUT)] for s in (1, -1)]; plis = l(0, T_BAS) + l(0, T_BAS, T_R * math.pi / 4) + l(1, T_BAS) + l(2, 318.6) + l(2, 321.4, T_R2 * math.pi / 4) + l(3, 324) + [[(s * float(t_u(T_BAS)[1]), float(t_v(T_BAS))), (s * float(t_u(T_BAS)[2]), float(t_v(T_BAS)))] for s in (1, -1)]
    def flanc(c): h = 318.0 + c[1] * T_C; u = t_u(h); return h < T_BAS or u[1] - .1 < abs(c[0]) < u[2] + .1
    return feuille("x", lambda P: _timon(P)[0], lambda P: _timon(P)[1], E, [(0, float(t_v(h)), r, n, 9.0, 2.4) for h, r, n in TROUS_T], T_EP, 0.0, JAUNE, plis, "gb_jaune_int", flanc)


TROUS_T = ((365.0, 35.0, 28), (437.6, 31.0, 26), (500.0, 26.5, 22), (559.5, 21.5, 18), (609.0, 15.0, 16))


def fond_timon():
    """tôle qui ferme le dos du caisson, entre les retours, et cloison du bas (faces intérieures sombres, comme le fond des trous sur la photo) ; bouchon du haut"""
    h0, h1 = 323.0, 812.0; w = lambda h: float(t_w(h)) - 4.2; o = V3(0, h0, t_ar(h0)); v = unit(V3(0, h1 - h0, t_ar(h1) - t_ar(h0))); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (-1, 0, 0), v, np.cross((-1.0, 0, 0), v), o * m; L = (h1 - h0) / v[1]
    p = pr([(-w(h0), 0), (w(h0), 0), (w(h1), L), (-w(h1), L)], -5.6, -3.1, "gb_sombre", M); p.m[-1] = JAUNE; q = pr(carre(-48.8, 48.8, 540.5, 590.2), 325.2, 327.6, "gb_sombre", R_H); q.m[-2] = JAUNE; a0, a1, x = t_ar(T_HAUT) + .6, t_av(T_HAUT) - .6, float(t_w(T_HAUT)) - .6
    return p + q + bl(carre(-x, x, a0, a1, 3.5, 90.0), T_HAUT - 4.0, T_HAUT + .9, .8, JAUNE, R_H, bas=0)


def poignee():
    """poignée en D : plat gainé de caoutchouc noir, le bras du haut au ras du bout du timon"""
    a = lambda h: float(t_av(h)); Q = chemin([(a(808.6) - 1.5, 808.6, 0), (404.5, 811.0, 0), (447.5, 715.0, 0), (a(702.0) - 1.5, 702.0, 0)], [14.0, 12.0], 19.0)[:, :2]; K = T.CartePlane((0, 0, 0), (0, 0, 1.0), (0, 1.0, 0)); e, w, c = 5.6, 13.0, 3.0
    return lisse(T.moulure(K, Q * m, [(x * m, y * m) for x, y in ((e, -w + c), (e, w - c), (e - c, w), (-e + c, w), (-e, w - c), (-e, -w + c), (-e + c, -w), (e - c, -w))], GOMME, ferme=False), 50)


def chape():
    """boîte de tôle de 5 mm au bout des tubes : deux flasques, dessus, raidisseur arrière (la roue passe dessous)"""
    C = rond([(448, 268), (448, 142), (469, 113), (515, 113), (530, 128), (530, 232), (537, 240), (537, 268)], [0, 8, 8, 10, 10, 0, 0, 0], 50.0); p = deux(bl(C, *X_CH, .8, JAUNE, R_X, bas=0)); return p + bl(carre(449.5, 535.5, 263.2, 267.6, 0), -X_CH[0] - .4, X_CH[0] + .4, 0, JAUNE, R_X) + bl(carre(-X_CH[0] - .4, X_CH[0] + .4, 173, 263.6, 0), 452, 457, 0, JAUNE)


def visserie_fourche():
    """axe de roue de 16 mm, entretoises, grandes rondelles, écrous, goupille fendue ; deux boulons de chape courts, écrous à l'intérieur : la roue tourne entre eux"""
    o = (0, AV_H, AV_A); p = Piece()
    for s in (1, -1):
        M = repere(V3(0, AV_H, AV_A) * m, (s, 0, 0), (0, .3, 1)); p = p + rv([(33.4, 12.0), (52.8, 12.0)], 12, ZINC, o, (s, 0, 0)) + rv([(57.6, 20.4), (60.8, 20.4), (60.8, 9.0)], 20, VIS, o, (s, 0, 0), seuil=30) + revolution([(60.6 * m, 13.8 * m), (68.6 * m, 13.8 * m), (70.2 * m, 11.8 * m), (70.2 * m, 7.0 * m)], 6, VIS, seuil=15).T(M) + rv([(69.8, 7.4), (73.4, 7.0), (73.4, 0)], 10, VIS, o, (s, 0, 0), seuil=30)
        p = p + boulon(12.0, 12).T(repere(V3(s * (X_CH[1] - .1), BOULON[1], BOULON[0]) * m, (s, 0, 0), (0, .2, 1))) + boulon(12.0, rondelle=False, tete=9.0).T(repere(V3(s * 52.9, BOULON[1], BOULON[0]) * m, (-s, 0, 0), (0, .5, 1)))
    e, t = np.array([-.38, .925]), np.array([.925, .38]); L = [(31, -3.6, 0), (14, -1.5, 0), (-9, -1.3, 0), (-12, -3.0, 0), (-16, -2.4, 0), (-17.4, 0, 0), (-16, 2.4, 0), (-12, 3.0, 0), (-9, 1.3, 0), (14, 1.5, 0), (27, 5.6, 1.6)]      # goupille fendue : œil, puis deux jambes écartées, vers l'avant et vers le bas (photo)
    return p + balaye(np.array([(-72.0 - x, *(np.array([AV_H, AV_A]) + e * u + t * v)) for u, v, x in L]) * m, 1.15 * m, 4, CADM)


def essieu():
    """tube traversant soudé aux longerons, une fusée de 20 mm par côté, rondelles"""
    p = rv([(-226.0, 15.0), (226.0, 15.0)], 14, JAUNE, (0, WH, WA), (1, 0, 0)); x0 = WX + Z_MOY[0]; x1 = WX + Z_MOY[1]
    for s in (1, -1): p = p + rv([(x0 - 12.0, 14.4), (x0 - 9.0, 18), (x0 - 1.0, 18), (x0 - 1.0, 10.0), (298 - 1.6, 10.0), (298, 8.4), (298, 0)], 14, "acier_usine", (0, WH, WA), (s, 0, 0), seuil=30) + rv([(x1 + .3, 17.0), (x1 + 3.4, 17.0), (x1 + 3.4, 9.0)], 18, CADM, (0, WH, WA), (s, 0, 0), seuil=20)
    return p


def pneu_ar(s):
    """bandage à épaules rondes : deux gorges circonférentielles, filet en relief sur le flanc (photo : r 110)"""
    R = WH; P = [(-24.0, 93.5), (-31.0, 116.0), (-22.0, 144.5), (-10.6, R), (-8.6, R - 3.4), (-6.6, R), (6.6, R), (8.6, R - 3.4), (10.6, R), (21.0, 145.0), (28.4, 136.0), (31.0, 123.0), (30.6, 108.8), (28.2, 107.4), (26.2, 95.0)]; return lisse(_axe(P, 48, PNEU, _roue(s), seuil=50), 38)


def pneu_av():
    R = AV_H; P = [(24.0, 62.0), (31.0, 74.0), (33.0, 84.0), (29.5, 92.0), (20.0, 96.8), (10.0, R), (8.2, R - 2.8), (6.4, R)]; return lisse(_axe([(-z, r) for z, r in P] + P[::-1], 36, PNEU, _roue_av(), seuil=50), 38)
