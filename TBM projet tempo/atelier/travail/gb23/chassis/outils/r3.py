def pr(C, z0, z1, fin=JAUNE, M=R_A, bouts=True):
    """prisme droit à arêtes vives (petites tôles, plats) : bouts d'un seul polygone ; l'arrondi des arêtes vient de la texture"""
    C = [tuple(float(v) for v in q) for q in C]; C = C if T.aire(C) > 0 else C[::-1]; k = len(C); L = np.r_[0, np.cumsum([math.dist(C[i], C[(i + 1) % k]) for i in range(k)])] * m; h = (z1 - z0) * m; V = [(x * m, y * m, z * m) for z in (z0, z1) for x, y in C]; F, U, d, o, y0 = [], [], 0.0, 20.0, 0.0
    for i in range(k):
        j = (i + 1) % k
        if L[i + 1] - y0 > 9.0 and i: y0 = L[i]; o += h + 1.0      # îlots de 9 pouces au plus
        F.append((i, j, k + j, k + i)); U.append([(o, L[i] - y0), (o, L[i + 1] - y0), (o + h, L[i + 1] - y0), (o + h, L[i] - y0)])
    if bouts: F += [tuple(range(k))[::-1], tuple(range(k, 2 * k))]; U += [[(200 - C[i][0] * m, C[i][1] * m) for i in range(k)][::-1], [(300 + C[i][0] * m, C[i][1] * m) for i in range(k)]]
    return Piece().ajoute(V, F, U, fin).T(M)


def bl(C, z0, z1, c=.6, fin=JAUNE, M=R_A, bas=None, trous=(), haut=None):
    """prisme à arêtes chanfreinées ; c = 0 : arêtes vives"""
    if not c and not trous: return pr(C, z0, z1, fin, M)
    return bloc([(x * m, y * m) for x, y in C], z0 * m, z1 * m, c * m, fin, (c if bas is None else bas) * m, [[(x * m, y * m) for x, y in t] for t in trous], haut).T(M)


def cadre():
    """un seul tube cintré : nez gauche, longeron, pare-chocs arrière en U, longeron droit, nez droit"""
    g = [FIN_NEZ, (XL, H_N, a_obl(H_N)), (XL, H_L, a_obl(H_L)), (XL, H_L, -222), (XL, H_U, -292), (XL, H_U, G.LONGERON["a_ar"])]; R = [50.0, 31.0, 0, 0, G.LONGERON["r_ar"]]; d = [(-x, h, a) for x, h, a in g[::-1]]
    return tub(g + d, RT, R + R[::-1], 16, pas=20.3, coupes=(((FIN_NEZ[0], 0, 0), (1, 0, 0)), ((-FIN_NEZ[0], 0, 0), (1, 0, 0))))


def arceau(a, r, h, lie, n):
    """montants à x 203, pans à 45 degrés, traverse haute ; les pieds s'écartent pour tomber sur les longerons"""
    k = (r - 15) * math.tan(math.radians(22.3)); g = [(XL, lie, a), (X_M, 186, a), (X_M, h - 80.3 + k, a), (121.8 - 1.7 * (r - 15), h, a)]; d = [(-x, q, a) for x, q, a in g[::-1]]; return tub(g + d, r, [0, 45.0, 45.0, 45.0, 45.0, 0], n, pas=23.0)


def supports_bac():
    """deux tubes cintrés sous le grand bac : horizontaux, puis coudés vers le bas jusqu'à leur semelle boulonnée au plateau"""
    p = tub([(X_S, H_S, -629.5), (X_S, H_S, A_S), (X_S, 137.0, A_S)], RT, R_S, 16); q = tub([(X_S + 8, H_S, -531), (257, H_S, -531), (257, H_S, -405), (X_S + 8, H_S, -405)], 6.5, 24.0, 8, pas=45.0); return deux(p + q)


def boulons_brides():
    p = boulon(6.0, rondelle=False, tete=4.6); return seme(p, [((s * x, 425, A_S + RT - 1.5), (0, 0, -1)) for s in (1, -1) for x in (171.5, 221.5)] + [((s * x, 425, G.ARCEAU_AR["a"] - RT + 1.5), (0, 0, 1)) for s in (1, -1) for x in (171.5, 221.5)]) + seme(boulon(8.0, 8), [((s * 168.5, 139.0, -308.5), (0, 1, 0)) for s in (1, -1)])


def visserie_plateau(): return seme(boulon(8.0, 9), [((s * 150, 133.0, a), (0, 1, 0)) for s in (1, -1) for a in (-585.0, -338.0)]) + seme(boulon(6.0, rondelle=False, tete=4.4), [((x, 136.1, -373.0), (0, 1, 0)) for x in (-120, 0, 120)])


def batterie():
    """caisse de polyéthylène : nervures verticales douces à l'arrière, à l'avant et à gauche ; la face droite, qui porte l'étiquette, reste plane entre ses deux nervures ; dessus et dessous, cachés, non construits"""
    def cote(p0, p1, U, s=2.2, l=11.0, f=4.0):                                    # de p0 à p1, nervures aux abscisses U, en saillie vers la droite du parcours
        p0, p1 = np.array(p0, float), np.array(p1, float); e = unit(p1 - p0); n = np.array([e[1], -e[0]]); return [tuple(p0 + e * (u + q) + n * d) for u in U for q, d in ((-l / 2 - f, 0), (-l / 2, s), (l / 2, s), (l / 2 + f, 0))]
    r = 9.0; q = lambda cx, cy, a0: [(cx + r * math.cos(math.radians(a0 + i * 30)), cy + r * math.sin(math.radians(a0 + i * 30))) for i in range(4)]; X, A0, A1 = BX - 2.2, BA + 2.2, BV - 2.2; lx, la = 2 * (X - r), A1 - A0 - 2 * r
    C = q(-X + r, A0 + r, 180) + cote((-X + r, A0), (X - r, A0), [lx * k / 5 for k in (.5, 1.5, 2.5, 3.5, 4.5)]) + q(X - r, A0 + r, 270) + cote((X, A0 + r), (X, A1 - r), [la * k / 3 for k in (.5, 1.5, 2.5)]) + q(X - r, A1 - r, 0) + cote((X - r, A1), (-X + r, A1), [lx * k / 5 for k in (.5, 1.5, 2.5, 3.5, 4.5)]) + q(-X + r, A1 - r, 90) + cote((-X, A1 - r), (-X, A0 + r), [9.0, la - 9.0]); return pr(C, BH + .2, BL + 2, BLEU, R_H, bouts=False)


def plateau():
    """tôle de 4 mm bordée par le tube du pare-chocs, bord avant tombé, deux nervures en oméga dessous"""
    x, y0, y1 = 203.5, G.LONGERON["a_ar"] + 9.5, G.PLATEAU["a"][1]; C = rond([(-x, y0), (x, y0), (x, y1), (-x, y1)], [49.0, 49.0, 0, 0], 18.0); p = bl(C, 129.0, 133.0, .6, GRIS, R_H) + pr([(y1 - 3.0, 129.6), (y1 - 3.0, 110), (y1, 110), (y1, 129.6)], -x + 6, x - 6, GRIS, R_X)
    o = [(-18, 129.3), (-18, 126.4), (-10, 126.4), (-6, 113), (6, 113), (10, 126.4), (18, 126.4), (18, 129.3)]; return p + somme([pr([(a + u, h) for u, h in o], -199, 199, GRIS, R_X) for a in (-520.0, -420.0)])


def couvercle():
    """couvercle débordant de 4 mm, rebord en bas, arêtes douces"""
    o = lambda d: rond([(-BX - d, BA - d), (BX + d, BA - d), (BX + d, BV + d), (-BX - d, BV + d)], 11.0 + d, 45.0); N = [(BL - 4, 4.6), (BL - 3, 6.4), (BL + 6, 6.4), (BL + 7.2, 4.0), (BT - 9, 3.2), (BT - 2.5, .8), (BT, -4.5)]; C = [np.array(o(d)) for h, d in N]; k = len(C[0]); V = [(x, h, a) for (h, d), c in zip(N, C) for x, a in c]; F, UV = [], []; L = np.r_[0, np.cumsum([math.dist(C[1][i], C[1][(i + 1) % k]) for i in range(k)])]; y = 0.0
    for z in range(len(N) - 1):
        l = math.hypot(N[z + 1][0] - N[z][0], N[z + 1][1] - N[z][1])
        for i in range(k): j = (i + 1) % k; F.append((z * k + i, z * k + k + i, z * k + k + j, z * k + j)); UV.append([(L[i] * m, y * m), (L[i] * m, (y + l) * m), (L[i + 1] * m, (y + l) * m), (L[i + 1] * m, y * m)])
        y += l
    t = (len(N) - 1) * k; F += [tuple(range(k)), tuple(range(t, t + k))[::-1]]; UV += [[(80 + V[i][0] * m, V[i][2] * m) for i in range(k)], [(120 + V[i][0] * m, V[i][2] * m) for i in range(t, t + k)][::-1]]; return lisse(Piece().ajoute(np.array(V) * m, F, UV, BLEU), 48)


def pneu_ar(s):
    """bandage à épaules rondes : deux gorges circonférentielles, filet en relief sur le flanc (photo : r 110)"""
    R = WH; P = [(-24.0, 93.5), (-31.0, 116.0), (-22.0, 144.5), (-10.6, R), (-8.6, R - 3.4), (-6.6, R), (6.6, R), (8.6, R - 3.4), (10.6, R), (21.0, 145.0), (28.4, 136.0), (31.0, 123.0), (30.6, 108.8), (28.4, 107.4), (27.0, 98.5), (22.0, 93.5)]; return lisse(_axe(P, 40, PNEU, _roue(s), seuil=50), 38)


def jante_ar(s):
    """roue moulée : bourrelet, cuvette profonde, voile à huit bras en relief sur ses deux faces, moyeu ; les faces cachées sous le pneu et dans le moyeu n'existent pas"""
    from geo import rot
    M = _roue(s); p = _axe([(23.0, 97.0), (27.6, 94.4), (26.8, 90.2), (8.0, 81.0), (3.0, 75.0), (3.0, 24.0)], 30, JANTE, M, seuil=40) + _axe([(-4.0, 24.0), (-4.0, 74.0), (-23.5, 95.0)], 30, JANTE, M, seuil=40)
    p = p + _axe([(2.0, 26.5), (14.8, 24.0), (Z_MOY[1], 21.0), (Z_MOY[1], 9.5)], 16, JANTE, M, seuil=30, fins=[JANTE, JANTE, "acier_poli"]) + _axe([(Z_MOY[0], 9.5), (Z_MOY[0], 20.0), (-3.0, 25.0)], 16, JANTE, M, seuil=30)

    def bras(Y, w0=3.4, w1=2.2):                                                  # Y : (r, z) de l'arête ; dessus en pente, dépouille des flancs, dessous ouvert
        V = [(r, g * w, z) for g in (1, -1) for r, zt in Y for z, w in ((2.0, w0), (zt, w1))]; k = 2 * len(Y); q = lambda r, z, o=0: (r * m + o, z * m); F, U = [], []
        for i in range(0, k - 2, 2):
            (r0, z0), (r1, z1) = Y[i // 2:i // 2 + 2]; F += [(i + 1, i + 3, i + 2, i), (k + i, k + i + 2, k + i + 3, k + i + 1), (k + i + 1, k + i + 3, i + 3, i + 1)]; U += [[q(r0, z0), q(r1, z1), q(r1, 2), q(r0, 2)], [q(r0, 2, 10), q(r1, 2, 10), q(r1, z1, 10), q(r0, z0, 10)], [q(r0, -2, 20), q(r1, -2, 20), q(r1, 2, 20), q(r0, 2, 20)]]
        return Piece().ajoute(np.array(V) * m, F, U, JANTE)
    b, d = bras([(20.0, 14.5), (60.0, 9.5), (84.0, 8.2)]), bras([(20.0, 13.0), (78.0, 8.0)]).T(np.diag([1.0, 1, -1, 1])); return p + somme([z.T(M @ rot("Z", 22.5 + 45 * i)) for i in range(8) for z in (b, d)])


def pneu_av():
    R = AV_H; P = [(24.0, 62.0), (28.6, 68.0), (31.0, 74.0), (33.0, 84.0), (29.5, 92.0), (20.0, 96.8), (10.0, R), (8.2, R - 2.8), (6.4, R)]; return lisse(_axe([(-z, r) for z, r in P] + P[::-1], 32, PNEU, _roue_av(), seuil=50), 38)


def jante_av():
    """voile creux et moyeu ; les faces cachées n'existent pas"""
    M = _roue_av(); P = [(24.0, 65.0), (28.4, 63.0), (27.4, 59.5), (11.0, 50.0), (9.0, 19.0)]; q = [(8.0, 23.0), (31.0, 18.5), (33.2, 17.0), (33.2, 8.0)]; p = _axe(P, 26, JANTE, M, seuil=40) + _axe(q, 14, JANTE, M, seuil=30); return p + p.T(np.diag([-1.0, 1, 1, 1]))


def grenouilleres():
    """droite : platine, deux oreilles, levier à bec, étrier de fil, crochet sur le couvercle, rivets ; gauche : platine, levier et crochet"""
    ex = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # contour (v, z) extrudé le long de u
    lev = [(23, 5.0), (21.5, 10.5), (17, 12.2), (-6, 11.4), (-14, 13.4), (-18.5, 17.6), (-20, 16.2), (-15.5, 11.2), (-7, 9.0), (16, 8.6)]; cro = [(47, 4.2), (66, 4.2), (66, 6.0), (56, 6.2), (54, 8.4), (53.6, 13.4), (52, 13.4), (50.5, 6.4)]
    pl = pr(rond([(-19, -20), (19, -20), (19, 30), (-19, 30)], 4.0, 90.0), .2, 2.0, INOX); cr = pr(cro, -10, 10, INOX, ex); L = pr(lev, -13.6, 13.6, POLI, ex); rivet = revolution([(1.7 * m, 3.2 * m), (3.2 * m, 2.2 * m), (3.4 * m, 0)], 6, INOX, seuil=70); axe = revolution([(-17.2 * m, 0), (-17.2 * m, 2.1 * m), (17.2 * m, 2.1 * m), (17.2 * m, 0)], 6, INOX).T(repere((0, 18 * m, 8.0 * m), (1, 0, 0)))
    or_ = somme([pr([(11, 1.6), (25, 1.6), (21.5, 9.5), (15.5, 9.5)], u - .9, u + .9, INOX, ex) for u in (-15.6, 15.6)]); fil = balaye(chemin([(-11.5, 18.5, 9.2), (-11.5, 54.8, 11.6), (11.5, 54.8, 11.6), (11.5, 18.5, 9.2)], 4.0, 90.0) * m, 1.7 * m, 5, POLI); un = pl + cr + L + or_ + fil + axe + somme([rivet.T(repere((u * m, -13 * m, 0), (0, 0, 1))) for u in (-13, 13)])
    return somme([un.T(_face(-1, a, 336)) for a in (-527, -421)] + [(pl + cr + L).T(_face(1, a, 336)) for a in (-527, -421)])


def visserie_fourche():
    """axe de roue de 16 mm, entretoises, grandes rondelles, écrous, goupille fendue ; boulon de chape avec son entretoise"""
    o = (0, AV_H, AV_A); p = rv([(-52.8, 9.0), (52.8, 9.0)], 10, ZINC, (0, BOULON[1], BOULON[0]), (1, 0, 0))
    for s in (1, -1):
        M = repere(V3(0, AV_H, AV_A) * m, (s, 0, 0), (0, .3, 1)); p = p + rv([(33.4, 12.0), (52.8, 12.0)], 12, ZINC, o, (s, 0, 0)) + rv([(57.6, 20.4), (60.8, 20.4), (60.8, 9.0)], 20, VIS, o, (s, 0, 0), seuil=30) + revolution([(60.6 * m, 13.8 * m), (68.6 * m, 13.8 * m), (70.2 * m, 11.8 * m), (70.2 * m, 7.0 * m)], 6, VIS, seuil=15).T(M) + rv([(69.8, 7.4), (73.4, 7.0), (73.4, 0)], 10, VIS, o, (s, 0, 0), seuil=30) + boulon(12.0, 12).T(repere(V3(s * (X_CH[1] - .1), BOULON[1], BOULON[0]) * m, (s, 0, 0), (0, .2, 1)))
    for z, d in ((-1.0, 0.0), (1.0, 5.0)): p = p + balaye(np.array([(-72.0 + z, AV_H + 11, AV_A - 7), (-72.0 + z, AV_H - 8, AV_A + 10), (-72.0 + z * 2 - d * .3, AV_H - 16 - d, AV_A + 17 + d * 1.6)]) * m, 1.1 * m, 4, CADM)
    return p


TROUS_T = ((365.0, 35.0, 24), (437.6, 31.0, 22), (500.0, 26.5, 20), (559.5, 21.5, 16), (609.0, 15.0, 14))
