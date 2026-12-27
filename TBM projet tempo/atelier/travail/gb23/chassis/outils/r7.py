def timon():
    """caisson de tôle pliée de 3 mm : face avant à cinq trous, flancs, retours arrière ; les flancs descendent autour du pivot en jupe, et cette jupe reste hors du cercle balayé par le nez du capot quand le timon est baissé ; l'envers n'existe que sur les flancs, seuls visibles par les trous et sous le caisson"""
    aP, hP = 590.0, 306.0; U = lambda a, h: t_u(h)[1] + t_av(h) - T_R - a; o = [(aP + 10 * math.cos(math.radians(g)), hP + 10 * math.sin(math.radians(g))) for g in (62, 34, 6, -22, -50)] + [(588.0, 290.5), (575.0, 293.2), (560.0, 300.0), (546.5, 309.0)]
    D = [(t_u(T_BAS)[1], t_v(T_BAS))] + [(U(a, h), t_v(h)) for a, h in o] + [(t_u(318.6)[2], t_v(318.6)), (t_u(324)[3], t_v(324)), (t_u(331)[4], t_v(331)), (t_u(T_HAUT)[4], t_v(T_HAUT))]; D = [(float(u), float(v)) for u, v in D]; E = D + [(-u, v) for u, v in D[::-1]]
    l = lambda k, h0, z=0.0: [[(s * float(t_u(h)[k] + z), float(t_v(h))) for h in (h0, T_HAUT)] for s in (1, -1)]; plis = l(0, T_BAS) + l(0, T_BAS, T_R * math.pi / 4) + l(1, T_BAS) + l(2, 318.6) + l(2, 321.4, T_R2 * math.pi / 4) + l(3, 324) + [[(s * float(t_u(T_BAS)[1]), float(t_v(T_BAS))), (s * float(t_u(T_BAS)[2]), float(t_v(T_BAS)))] for s in (1, -1)]
    def flanc(c): h = 318.0 + c[1] * T_C; u = t_u(h); return h < T_BAS or u[1] - .1 < abs(c[0]) < u[2] + .1
    return feuille("x", lambda P: _timon(P)[0], lambda P: _timon(P)[1], E, [(0, float(t_v(h)), r, n, 9.0, 2.4) for h, r, n in TROUS_T], T_EP, 0.0, JAUNE, plis, "gb_jaune_int", flanc)


def fourche():
    """une seule tôle de 5 mm pliée : deux joues, âme avant percée ; l'arrière des joues reste hors du cercle balayé par le nez du capot quand il s'ouvre (rayon 556 mm autour de sa charnière), avec un jour devant la chape comme sur la photo"""
    U = lambda a: F_U1 + F_A - F_R - a; lug = [(AV_A + 20 * math.cos(math.radians(g)), AV_H + 20 * math.sin(math.radians(g))) for g in np.arange(-30, -135, -25.0)]; bo = [(BOULON[0] + 16 * math.cos(math.radians(g)), BOULON[1] + 16 * math.sin(math.radians(g))) for g in np.arange(-132, -276, -36.0)]
    ar = [(500, 172), (527, 193), (540, 208), (543, 220), (543, 268), (546.5, 278), (555.5, 291), (564.5, 305), (571, 316)]; o = [(590 + 13 * math.cos(math.radians(g)), 306 + 13 * math.sin(math.radians(g))) for g in np.arange(104, -30, -26.0)]
    c = [(589.5, 202.0), (589.5, 168.0), (587.0, 157.5)] + lug + bo + ar + o + [(601.0, 297.6), (588.6, 296.4)]; D = [(U(a), h) for a, h in c] + [(F_U1 - .2, F_H[1])]; G_ = [(-u, h) for u, h in D[::-1]]; plis = [[(s * u, F_H[0]), (s * u, F_H[1])] for s in (1, -1) for u in (F_U0, (F_U0 + F_U1) / 2)]
    return feuille("x", lambda P: _fourche(P)[0], lambda P: _fourche(P)[1], D + G_, [(0, 256.5, 34.0, 28, 10.0, 1.6)], 5.0, 0.0, JAUNE, plis)


def chape():
    """boîte de tôle de 5 mm au bout des tubes : deux flasques, dessus, raidisseur arrière (la roue passe dessous) ; et la tôle soudée entre les joues de la fourche, qui ferme son dos"""
    C = rond([(448, 268), (448, 142), (469, 113), (515, 113), (530, 128), (530, 232), (534.5, 240), (534.5, 268)], [0, 8, 8, 10, 10, 0, 0, 0], 50.0); p = deux(bl(C, *X_CH, .8, JAUNE, R_X, bas=0)); p = p + bl(carre(449.5, 533.5, 263.2, 267.6, 0), -X_CH[0] - .4, X_CH[0] + .4, 0, JAUNE, R_X) + bl(carre(-X_CH[0] - .4, X_CH[0] + .4, 173, 263.6, 0), 452, 457, 0, JAUNE)
    return p + pr([(545.0, 236.0), (549.0, 236.0), (549.0, 268.0), (571.5, 304.0), (568.0, 306.4), (545.0, 269.2)], -49.0, 49.0, JAUNE, R_X)


def soudures():
    """cordons visibles : pieds de l'arceau avant, bouts du protège-roue, nez sur la chape, fourche sur chape"""
    L = [selle((XL, G.ARCEAU_AV["a"]), 15.6, (XL, H_L, RT + .4), 14)]; g = np.linspace(0, 2 * math.pi, 14, endpoint=False); t = unit(V3(FIN_NEZ[0] - XL, 0, FIN_NEZ[2] - a_obl(H_N))); s = RT / abs(t[0]); L.append(np.stack([np.full(14, X_CH[1] + .6), H_N + np.minimum(RT * np.sin(g), 11.6), FIN_NEZ[2] - (X_CH[1] - FIN_NEZ[0]) * t[2] / abs(t[0]) + s * np.cos(g)], 1))      # ellipse du tube sur le flasque
    p = somme([cordon(q, 3.2) for q in L]); y = np.linspace(H_L - 12.5, H_L + 12.5, 5); e = unit(V3(293 - XL - 6, 0, -178)); n = V3(-e[2], 0, e[0]); o = V3(XL + 6, 0, 74) + e * 15
    for f in (1, -1): p = p + ligne([o + n * f * 3.6 + V3(0, h, 0) for h in y], 2.8)      # plat du protège-roue sur le tube
    return deux(p + ligne([(X_CH[1] - .2, h, 530.6) for h in np.linspace(134, 190, 8)], 2.8))


def poignee():
    """poignée en D : plat gainé de caoutchouc noir, le bras du haut au ras du bout du timon"""
    a = lambda h: float(t_av(h)); Q = chemin([(a(808.6) - 1.5, 808.6, 0), (404.5, 811.0, 0), (447.5, 715.0, 0), (a(702.0) - 1.5, 702.0, 0)], [11.0, 9.0], 24.0)[:, :2]; K = T.CartePlane((0, 0, 0), (0, 0, 1.0), (0, 1.0, 0)); e, w, c = 5.0, 13.0, 3.0
    return lisse(T.moulure(K, Q * m, [(x * m, y * m) for x, y in ((e, -w + c), (e, w - c), (e - c, w), (-e + c, w), (-e, w - c), (-e, -w + c), (-e + c, -w), (e - c, -w))], GOMME, ferme=False), 50)


def grenouilleres():
    """droite : platine, deux oreilles, levier à bec, étrier de fil, crochet sur le couvercle, rivets ; gauche : platine, levier et crochet"""
    ex = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # contour (v, z) extrudé le long de u
    lev = [(23, 5.0), (21.5, 10.5), (17, 12.2), (0, 11.4), (-6, 13.2), (-10.5, 17.4), (-12, 16.0), (-7.5, 11.0), (-1, 9.0), (16, 8.6)]; cro = [(47, 4.2), (66, 4.2), (66, 6.0), (56, 6.2), (54, 8.4), (53.6, 13.4), (52, 13.4), (50.5, 6.4)]
    pl = pr(rond([(-18, -13), (18, -13), (18, 27), (-18, 27)], 4.0, 90.0), .2, 2.0, INOX); cr = pr(cro, -10, 10, INOX, ex); L = pr(lev, -13.6, 13.6, POLI, ex); rivet = revolution([(1.7 * m, 3.2 * m), (3.2 * m, 2.2 * m), (3.4 * m, 0)], 6, INOX, seuil=70); axe = revolution([(-17.2 * m, 0), (-17.2 * m, 2.1 * m), (17.2 * m, 2.1 * m), (17.2 * m, 0)], 6, INOX).T(repere((0, 18 * m, 8.0 * m), (1, 0, 0)))
    or_ = somme([pr([(11, 1.6), (25, 1.6), (21.5, 9.5), (15.5, 9.5)], u - .9, u + .9, INOX, ex) for u in (-15.6, 15.6)]); fil = balaye(chemin([(-11.5, 18.5, 9.2), (-11.5, 54.8, 11.6), (11.5, 54.8, 11.6), (11.5, 18.5, 9.2)], 4.0, 90.0) * m, 1.7 * m, 5, POLI); un = pl + cr + L + or_ + fil + axe + somme([rivet.T(repere((u * m, -8 * m, 0), (0, 0, 1))) for u in (-13, 13)])
    return somme([un.T(_face(-1, a, 336)) for a in A_GREN] + [(pl + cr + L).T(_face(1, a, 336)) for a in A_GREN])


A_GREN = (-531.0, -418.0)


A_SAN = (-482.0, -466.0)


def sangle():
    """sangle jaune de 16 mm tendue par-dessus le couvercle, ancrée au plateau des deux côtés ; brin libre sous la boucle"""
    g = [(-193.0, 139.0), (-187.0, 374.0), (-184.4, 409.0), (-178.5, BT + .3), (178.5, BT + .3), (184.4, 409.0), (187.0, 374.0), (193.0, 139.0)]; return bl([tuple(q) for q in T.bande(np.array(g), 1.7)], *A_SAN, 0, "jaune_vif") + bl([(-189.2, 384), (-187.6, 384), (-190.2, 330), (-191.8, 330)], A_SAN[0] + 1, A_SAN[1] - 1, 0, "jaune_vif")


def ferrures_sangle():
    """boucle à barrette, cornière qui protège l'arête du couvercle (barre claire de la photo), deux ancrages boulonnés au plateau"""
    M = repere(V3(-186.6, 396, -474) * m, unit((-1, .10, 0)), (0, 0, 1)); p = bl(carre(-13, 13, -12, 12, 3.0, 90.0), .4, 3.6, 0, INOX, trous=[carre(-9, 9, 1.7, 8.7), carre(-9, 9, -8.7, -1.7)]).T(M)
    p = p + bl([(-186.3, 405), (-184.9, 404.6), (-182.0, 411.4), (-170, 412.9), (-170, 414.3), (-183.4, 413.0)], -514.0, -438.0, 0, INOX)
    for s in (1, -1): p = p + bl([(s * 199, 133.2), (s * 199, 135.6), (s * 195, 136.0), (s * 194.4, 147), (s * 192, 147), (s * 192.4, 135.6), (s * 186, 135.6), (s * 186, 133.2)], A_SAN[0] - 3, A_SAN[1] + 3, 0, INOX)
    return p
