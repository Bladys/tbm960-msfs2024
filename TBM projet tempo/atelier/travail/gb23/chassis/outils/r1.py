def boulon(d=8.0, n=10, fin=VIS, rondelle=True, tete=None):
    """tête six pans et sa rondelle, base en z = 0, ouverte dessous"""
    e = .20 * d if rondelle else 0.0; h = tete or .64 * d; R = .94 * d; p = revolution([((e - .3) * m, R * m), ((e + h * .82) * m, R * m), ((e + h) * m, .84 * R * m), ((e + h) * m, 0)], 6, fin, seuil=15)
    return p + revolution([(-.3 * m, 1.08 * d * m), (e * m, 1.08 * d * m), (e * m, .7 * d * m)], n, fin, seuil=20) if rondelle else p


def ecrou(d=8.0, n=10, sort=2.5, fin=VIS, rondelle=True):
    """écrou six pans, rondelle, bout de tige"""
    p = boulon(d, n, fin, rondelle, .72 * d); h = (.2 * d if rondelle else 0) + .72 * d; return p + revolution([((h - .3) * m, .48 * d * m), ((h + sort) * m, .44 * d * m), ((h + sort) * m, 0)], 7, fin, seuil=30)


def tub(P, r=RT, R=0.0, n=16, fin=JAUNE, pas=22.5, coupes=(None, None), aplat=None, bouts=True):
    """tube cintré d'axe P (mm) ; coupes : (point, normale) du plan où chaque bout est tranché"""
    Q = chemin(P, R, pas); p = balaye(Q * m, r * m, n, fin, bouts, aplat=aplat)
    for i0, t, c in ((0, Q[1] - Q[0], coupes[0]), (n * (len(Q) - 1), Q[-1] - Q[-2], coupes[1])):
        if c is not None: o, N, t = np.asarray(c[0], float) * m, np.asarray(c[1], float), unit(t); v = p.v[i0:i0 + n]; p.v[i0:i0 + n] = v + (((o - v) @ N) / (t @ N))[:, None] * t
    return p


def cadre():
    """un seul tube cintré : nez gauche, longeron, pare-chocs arrière en U, longeron droit, nez droit"""
    g = [FIN_NEZ, (XL, H_N, a_obl(H_N)), (XL, H_L, a_obl(H_L)), (XL, H_L, -222), (XL, H_U, -292), (XL, H_U, G.LONGERON["a_ar"])]; R = [50.0, 31.0, 0, 0, G.LONGERON["r_ar"]]; d = [(-x, h, a) for x, h, a in g[::-1]]
    return tub(g + d, RT, R + R[::-1], 16, pas=20.0, coupes=(((FIN_NEZ[0], 0, 0), (1, 0, 0)), ((-FIN_NEZ[0], 0, 0), (1, 0, 0))))


def traverses():
    """trois traverses en plat de 40 x 6 relevé aux deux bouts, soudées contre les longerons ; elles portent la platine du moteur"""
    x, h = XL - RT + .5, G.PLATINE["h"][0]; C = rond([(-x, 152), (-x, h - 6), (x, h - 6), (x, 152), (x - 6, 152), (x - 6, h), (-x + 6, h), (-x + 6, 152)], [0, 9, 9, 0, 0, 3, 3, 0], 90.0); return somme([bl(C, a - 20, a + 20, 0) for a in (105.0, 220.0, 340.0)])


def equerres():
    """protège-roue : plat de 28 x 6 soudé au pied de l'arceau avant, qui s'écarte jusqu'au droit du pneu puis revient sur le longeron"""
    L = np.array(adouci([(XL + 6, 74.0), (293.0, -104.0), (XL + 8, -104.0)], [0, 12.0, 0], 40.0)); return deux(bl(T.bande(L, 6.0), H_L - 14, H_L + 14, .8, JAUNE, R_H))


def semelles():
    """platines soudées sur le cadre : appui des grenouillères du capot, assise des charnières"""
    a = G.VERROU_CAPOT["a"]; p = deux(bl(rond([(a - 21, 113), (a + 21, 113), (a + 21, 165), (a - 21, 165)], 5.0, 90.0), XL + 8, XL + RT, .8, JAUNE, R_X, bas=0)); return p + deux(bl(carre(97, 127, 72.5, 94.5, 3.0, 90.0), H_AV + 5, H_AV + 15.4, .8, JAUNE, R_H, bas=0))


def arceau(a, r, h, lie, n):
    """montants à x 203, pans à 45 degrés, traverse haute ; les pieds s'écartent pour tomber sur les longerons"""
    k = (r - 15) * math.tan(math.radians(22.3)); g = [(XL, lie, a), (X_M, 186, a), (X_M, h - 80.3 + k, a), (121.8 - 1.7 * (r - 15), h, a)]; d = [(-x, q, a) for x, q, a in g[::-1]]; return tub(g + d, r, [0, 45.0, 45.0, 45.0, 45.0, 0], n)


def supports_bac():
    """deux tubes cintrés sous le grand bac : horizontaux, puis coudés vers le bas jusqu'à leur semelle boulonnée au plateau"""
    p = tub([(X_S, H_S, -629.5), (X_S, H_S, A_S), (X_S, 137.0, A_S)], RT, R_S, 16, pas=18.0); q = tub([(X_S + 8, H_S, -531), (257, H_S, -531), (257, H_S, -405), (X_S + 8, H_S, -405)], 6.5, 24.0, 8, pas=45.0); return deux(p + q)


def brides():
    """liaison boulonnée entre les deux moitiés du chariot : un plat soudé au tube du bac, un autre au montant de l'arceau (le constructeur donne le chariot séparable en deux modules)"""
    C = rond([(163, 408), (229.5, 408), (229.5, 442), (163, 442)], 5.0, 90.0); p = bl(C[::-1], A_S + RT - 1.5, -281.0, 0) + bl(C, -280.6, G.ARCEAU_AR["a"] - RT + 1.5, .6, bas=0); s = rond([(159, -326), (208, -326), (208, -291), (159, -291)], 5.0, 90.0); return deux(p + bl(s, 133.2, 139.0, .7, JAUNE, R_H, bas=0))


def boulons_brides():
    p, q = boulon(6.0, 8, rondelle=False, tete=4.6), ecrou(6.0, 8, 1.8, rondelle=False); return seme(p, [((s * x, 425, A_S + RT - 1.5), (0, 0, -1)) for s in (1, -1) for x in (171.5, 221.5)]) + seme(q, [((s * x, 425, G.ARCEAU_AR["a"] - RT + 1.5), (0, 0, 1)) for s in (1, -1) for x in (171.5, 221.5)]) + seme(p, [((s * 168.5, 139.0, a), (0, 1, 0)) for s in (1, -1) for a in (-317, -300)])


def cordon(P, r=3.2, fin=JAUNE, n=3):
    """cordon de soudure fermé, en écailles : bourrelet de rayon r le long de la boucle P (mm) ; la section enfle et maigrit d'un anneau sur l'autre"""
    P = np.asarray(P, float); k = len(P); c = P.mean(0); t = np.roll(P, -1, 0) - np.roll(P, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); u = P - c; u -= (u * t).sum(1, keepdims=True) * t; u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(t, u); V, F, UV = [], [], []; l = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; c = 2 * math.pi * r / n
    for i in range(k):
        s = r * (1.0 if i % 2 else .74); V += [P[i] + s * (math.cos(g) * u[i] + math.sin(g) * w[i]) for g in (2 * math.pi * (q + .5) / n for q in range(n))]
    for i in range(k):
        j = (i + 1) % k
        for q in range(n): z = (q + 1) % n; F.append((i * n + q, i * n + z, j * n + z, j * n + q)); UV.append([(l[i] * m, q * c * m), (l[i] * m, (q + 1) * c * m), (l[i + 1] * m, (q + 1) * c * m), (l[i + 1] * m, q * c * m)])
    return Piece().ajoute(np.array(V) * m, F, UV, fin)


def soudures():
    """cordons visibles : pieds de l'arceau avant, bouts du protège-roue, nez sur la chape, fourche sur chape"""
    L = [selle((XL, G.ARCEAU_AV["a"]), 15.6, (XL, H_L, RT + .4), 14)]; g = np.linspace(0, 2 * math.pi, 14, endpoint=False); t = unit(V3(FIN_NEZ[0] - XL, 0, FIN_NEZ[2] - a_obl(H_N))); s = RT / abs(t[0]); L.append(np.stack([np.full(14, X_CH[1] + .6), H_N + RT * np.sin(g), FIN_NEZ[2] - (X_CH[1] - FIN_NEZ[0]) * t[2] / abs(t[0]) + s * np.cos(g)], 1))      # ellipse du tube sur le flasque
    p = somme([cordon(q, 3.2) for q in L]); y = np.linspace(H_L - 12.5, H_L + 12.5, 5); e = unit(V3(293 - XL - 6, 0, -178)); n = V3(-e[2], 0, e[0]); o = V3(XL + 6, 0, 74) + e * 15
    for f in (1, -1): p = p + ligne([o + n * f * 3.6 + V3(0, h, 0) for h in y], 2.8)      # plat du protège-roue sur le tube
    return deux(p + ligne([(X_CH[1] - .2, h, 530.6) for h in np.linspace(134, 226, 11)], 2.8))


def ligne(P, r=3.0, fin=JAUNE, n=4):
    """cordon droit ou ouvert, en écailles"""
    P = np.asarray(P, float); q = r * np.where(np.arange(len(P)) % 2, 1.0, .74); q[[0, -1]] *= .6; return balaye(P * m, q * m, n, fin)


def visserie_plateau(): return seme(boulon(8.0, 10), [((s * 150, 133.0, a), (0, 1, 0)) for s in (1, -1) for a in (-585.0, -338.0)]) + seme(boulon(6.0, rondelle=False, tete=4.4), [((x, 136.1, -373.0), (0, 1, 0)) for x in (-120, 0, 120)])


def butees():
    """butée arrière et cornière avant de la batterie, en tôle zinguée"""
    p = bl(rond([(-203, 132.6), (203, 132.6), (203, 186), (-203, 186)], [0, 0, 36.0, 36.0], 22.5), -561.5, -557.5, .7, ZINC, bas=0).T(np.eye(4))
    for s in (1, -1): p = p + bl(carre(*sorted((s * 180.2, s * 183.0)), -558.0, -512.0, 0), 132.6, 170.0, 0, ZINC, R_H)
    U = [(-183, -418), (-183, -380.6), (183, -380.6), (183, -418), (180.2, -418), (180.2, -383.4), (-180.2, -383.4), (-180.2, -418)]; return p + bl(U, 132.6, 166.0, 0, ZINC, R_H) + bl(carre(-150, 150, -381.0, -362.0, 3.0, 90.0), 132.7, 136.1, 0, ZINC, R_H)


def grenouilleres():
    """droite : platine, deux oreilles, levier à bec, étrier de fil, crochet sur le couvercle, rivets ; gauche : platine, levier et crochet"""
    ex = np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])      # contour (v, z) extrudé le long de u
    lev = [(23, 5.0), (21.5, 10.5), (17, 12.2), (-6, 11.4), (-14, 13.4), (-18.5, 17.6), (-20, 16.2), (-15.5, 11.2), (-7, 9.0), (16, 8.6)]; cro = [(47, 4.2), (66, 4.2), (66, 6.0), (56, 6.2), (54, 8.4), (53.6, 13.4), (52, 13.4), (50.5, 6.4)]
    pl = bl(rond([(-19, -20), (19, -20), (19, 30), (-19, 30)], 4.0, 90.0), .2, 2.0, 0, INOX); cr = bl(cro, -10, 10, 0, INOX, ex); L = bl(lev, -13.6, 13.6, 0, POLI, ex); rivet = revolution([(1.7 * m, 3.2 * m), (3.2 * m, 2.2 * m), (3.4 * m, 0)], 6, INOX, seuil=70); axe = revolution([(-17.2 * m, 0), (-17.2 * m, 2.1 * m), (17.2 * m, 2.1 * m), (17.2 * m, 0)], 6, INOX).T(repere((0, 18 * m, 8.0 * m), (1, 0, 0)))
    or_ = somme([bl([(11, 1.6), (25, 1.6), (21.5, 9.5), (15.5, 9.5)], u - .9, u + .9, 0, INOX, ex) for u in (-15.6, 15.6)]); fil = balaye(chemin([(-11.5, 18.5, 9.2), (-11.5, 54.8, 11.6), (11.5, 54.8, 11.6), (11.5, 18.5, 9.2)], 4.0, 45.0) * m, 1.7 * m, 5, POLI); un = pl + cr + L + or_ + fil + axe + somme([rivet.T(repere((u * m, -13 * m, 0), (0, 0, 1))) for u in (-13, 13)])
    return somme([un.T(_face(-1, a, 336)) for a in (-527, -421)] + [(pl + cr + L).T(_face(1, a, 336)) for a in (-527, -421)])


def sangle():
    """sangle jaune de 20 mm tendue par-dessus le couvercle, ancrée au plateau des deux côtés ; brin libre sous la boucle"""
    g = [(-193.0, 139.0), (-187.0, 374.0), (-184.4, 409.0), (-178.5, BT + .3), (178.5, BT + .3), (184.4, 409.0), (187.0, 374.0), (193.0, 139.0)]; return bl([tuple(q) for q in T.bande(np.array(g), 1.7)], -484, -464, 0, "jaune_vif") + bl([(-189.2, 384), (-187.6, 384), (-190.2, 322), (-191.8, 322)], -483, -465, 0, "jaune_vif")


def ferrures_sangle():
    """boucle à barrette, cornière qui protège l'arête du couvercle (barre claire de la photo), deux ancrages boulonnés au plateau"""
    M = repere(V3(-186.6, 396, -474) * m, unit((-1, .10, 0)), (0, 0, 1)); p = bl(carre(-15, 15, -13, 13, 3.0, 90.0), .4, 3.6, 0, INOX, trous=[carre(-11, 11, 1.8, 9.5), carre(-11, 11, -9.5, -1.8)]).T(M)
    p = p + bl([(-186.3, 405), (-184.9, 404.6), (-182.0, 411.4), (-170, 412.9), (-170, 414.3), (-183.4, 413.0)], -511.5, -436.5, 0, INOX)
    for s in (1, -1): p = p + bl([(s * 199, 133.2), (s * 199, 135.6), (s * 195, 136.0), (s * 194.4, 147), (s * 192, 147), (s * 192.4, 135.6), (s * 186, 135.6), (s * 186, 133.2)], -487, -461, 0, INOX)
    return p


def presse_etoupes():
    """deux presse-étoupes en haut de la face avant : les câbles du démarreur (module moteur) en sortent"""
    P = [(-1.0, 11.0), (7.0, 11.0), (13.5, 8.2), (13.5, 5.6), (3.0, 5.6)]; return somme([rv(P, 9, PLAST, (x, 392, BV + 3.4), (0, 0, 1), seuil=40) for x in (-60, 60)]) + rv([(-.4, 8.5), (2.6, 8.5), (4.2, 6.8), (4.2, 0)], 10, PLAST, (-BX + 2.0, 330, -460), (-1, 0, 0))


def essieu():
    """tube traversant soudé aux longerons, une fusée de 20 mm par côté, rondelles"""
    p = rv([(-226.0, 15.0), (226.0, 15.0)], 14, JAUNE, (0, WH, WA), (1, 0, 0)); x0 = WX + Z_MOY[0]; x1 = WX + Z_MOY[1]
    for s in (1, -1): p = p + rv([(x0 - 9.0, 18), (x0 - 1.0, 18), (x0 - 1.0, 10.0), (298 - 1.6, 10.0), (298, 8.4), (298, 0)], 14, "acier_usine", (0, WH, WA), (s, 0, 0), seuil=30) + rv([(x1 + .3, 17.0), (x1 + 3.4, 17.0), (x1 + 3.4, 9.0)], 18, CADM, (0, WH, WA), (s, 0, 0), seuil=20)
    return p


def goupilles():
    """goupille à anneau (épingle bêta) au bout de chaque fusée : jambe droite dans la fusée, boucle au-dessus, seconde jambe qui serre la fusée par-dessous"""
    P = [(0, 17), (-2.0, 30), (3.5, 41), (14.0, 46.5), (25.0, 42.0), (28.5, 31.0), (23.0, 21.0), (15.5, 13.0), (12.4, 3.0), (14.0, -7.0), (21.5, -17.5)]; x = WX + Z_MOY[1] + 3.4 + 4.6; L = lissage([(0, q[1], q[0]) for q in P], 2)
    return somme([balaye(np.array([(s * x, WH - 18.0, WA)] + [(s * (x + 2.8 * float(np.clip((i - 12) / 5, 0, 1))), WH + h, WA + u) for i, (_, h, u) in enumerate(L)]) * m, 1.75 * m, 5, CADM) for s in (1, -1)])


def pneu_ar(s):
    """bandage à épaules rondes : deux gorges circonférentielles, filet en relief sur le flanc (photo : r 110)"""
    R = WH; P = [(22.0, 93.5), (27.0, 98.5), (28.4, 107.4), (30.6, 108.8), (31.0, 123.0), (28.4, 136.0), (21.0, 145.0), (10.6, R), (8.6, R - 3.4), (6.6, R), (-6.6, R), (-8.6, R - 3.4), (-10.6, R), (-21.0, 145.0), (-30.5, 130.0), (-29.5, 104.0), (-22.0, 93.5)]; return lisse(_axe(P, 36, PNEU, _roue(s), seuil=50), 38)


def jante_ar(s):
    """roue moulée : bourrelet, cuvette profonde, voile à huit bras en relief sur ses deux faces, moyeu ; les faces cachées sous le pneu et dans le moyeu n'existent pas"""
    from geo import rot
    M = _roue(s); p = _axe([(23.0, 97.0), (27.6, 94.4), (26.8, 90.2), (8.0, 81.0), (3.0, 75.0), (3.0, 24.0)], 30, JANTE, M, seuil=40) + _axe([(-4.0, 24.0), (-4.0, 74.0), (-8.0, 81.0), (-23.5, 95.0)], 30, JANTE, M, seuil=40)
    p = p + _axe([(2.0, 26.5), (14.8, 24.0), (Z_MOY[1], 22.0), (Z_MOY[1], 20.6), (Z_MOY[1] - .6, 20.6), (Z_MOY[1] - .6, 9.5)], 16, JANTE, M, seuil=30, fins=[JANTE] * 4 + ["acier_poli"]) + _axe([(Z_MOY[0], 9.5), (Z_MOY[0], 20.0), (-3.0, 25.0)], 16, JANTE, M, seuil=30)
    b, d = Piece(), Piece(); Y = [(20.0, 14.5), (60.0, 9.5), (84.0, 8.2)]; w0, w1 = 3.4, 2.2; V = [(r, g * w, z) for g in (1, -1) for r, zt in Y for z, w in ((2.0, w0), (zt, w1))]; q = lambda r, z, o=0: (r * m + o, z * m)      # bras : dessus en pente, dépouille des flancs
    F, U = [], []
    for i in (0, 2): F += [(i, i + 2, i + 3, i + 1)[::-1], (6 + i, 6 + i + 2, 6 + i + 3, 6 + i + 1), (i + 1, i + 3, 6 + i + 3, 6 + i + 1)[::-1]]; r0, r1 = Y[i // 2][0], Y[i // 2 + 1][0]; z0, z1 = Y[i // 2][1], Y[i // 2 + 1][1]; U += [[q(r0, 2), q(r1, 2), q(r1, z1), q(r0, z0)][::-1], [q(r0, 2, 10), q(r1, 2, 10), q(r1, z1, 10), q(r0, z0, 10)], [q(r0, 2, 20), q(r1, 2, 20), q(r1, -2, 20), q(r0, -2, 20)][::-1]]
    b.ajoute(np.array(V) * m, F, U, JANTE); d = b.T(np.diag([1.0, 1, -1, 1])); return p + somme([z.T(M @ rot("Z", 22.5 + 45 * i)) for i in range(8) for z in (b, d)])


def moyeu_ar(s):
    """graisseur du moyeu, valve et son capuchon"""
    M = _roue(s); g = revolution([(0, 3.4 * m), (3.0 * m, 3.4 * m), (3.0 * m, 1.9 * m), (6.6 * m, 2.4 * m), (8.8 * m, 0)], 6, "bronze", seuil=20).T(M @ repere((23.0 * m, 0, 7.5 * m), unit((.8, 0, .6))))
    v = revolution([(0, 4.4 * m), (20 * m, 3.0 * m), (20 * m, 3.9 * m), (29.5 * m, 3.4 * m), (30 * m, 0)], 7, GOMME, fins=[GOMME, PLAST, PLAST, PLAST], seuil=30).T(M @ repere((0, -79 * m, 9.0 * m), unit((0, .42, 1.0)))); return g + v


def pneu_av():
    R = AV_H; P = [(24.0, 62.0), (28.0, 67.0), (29.0, 74.0), (31.6, 75.2), (33.0, 84.0), (29.5, 92.0), (20.0, 96.8), (10.0, R), (8.2, R - 2.8), (6.4, R)]; return lisse(_axe(P + [(-z, r) for z, r in P[::-1]], 32, PNEU, _roue_av(), seuil=50), 38)


def jante_av():
    """voile creux et moyeu ; les faces cachées n'existent pas"""
    M = _roue_av(); P = [(24.0, 65.0), (28.4, 63.0), (27.4, 59.5), (12.0, 52.0), (9.0, 46.0), (9.0, 19.0)]; q = [(8.0, 23.0), (31.0, 18.5), (33.2, 17.0), (33.2, 8.0)]; p = _axe(P, 26, JANTE, M, seuil=40) + _axe(q, 14, JANTE, M, seuil=30); return p + p.T(np.diag([-1.0, 1, 1, 1]))


def valve_av(): return revolution([(0, 4.0 * m), (14 * m, 3.0 * m), (14 * m, 3.8 * m), (22 * m, 3.4 * m), (22 * m, 0)], 7, GOMME, fins=[GOMME, PLAST, PLAST, PLAST], seuil=30).T(_roue_av() @ repere((0, 50 * m, 11 * m), unit((0, -.35, 1.0))))


def chape():
    """boîte de tôle de 5 mm au bout des tubes : deux flasques, dessus, raidisseur arrière"""
    C = rond([(448, 268), (448, 142), (469, 113), (515, 113), (530, 128), (530, 232), (537, 240), (537, 268)], [0, 8, 8, 10, 10, 0, 0, 0], 50.0); p = deux(bl(C, *X_CH, .8, JAUNE, R_X, bas=0)); return p + bl(carre(449.5, 535.5, 263.2, 267.6, 0), -X_CH[0] - .4, X_CH[0] + .4, 0, JAUNE, R_X) + bl(carre(-X_CH[0] - .4, X_CH[0] + .4, 142, 263.6, 0), 452, 457, 0, JAUNE)


def visserie_fourche():
    """axe de roue de 16 mm, entretoises, grandes rondelles, écrous, goupille fendue ; boulon de chape avec son entretoise"""
    o = (0, AV_H, AV_A); p = rv([(-52.8, 9.0), (52.8, 9.0)], 10, ZINC, (0, BOULON[1], BOULON[0]), (1, 0, 0))
    for s in (1, -1):
        M = repere(V3(0, AV_H, AV_A) * m, (s, 0, 0), (0, .3, 1)); p = p + rv([(33.4, 12.0), (52.8, 12.0)], 12, ZINC, o, (s, 0, 0)) + rv([(57.6, 20.4), (60.4, 20.4), (61.0, 19.8), (61.0, 9.0)], 20, VIS, o, (s, 0, 0), seuil=30) + revolution([(60.8 * m, 13.8 * m), (68.6 * m, 13.8 * m), (70.2 * m, 11.8 * m), (70.2 * m, 7.0 * m)], 6, VIS, seuil=15).T(M) + rv([(69.8, 7.4), (72.6, 7.4), (73.8, 6.2), (73.8, 0)], 10, VIS, o, (s, 0, 0), seuil=30) + boulon(12.0, 14).T(repere(V3(s * (X_CH[1] - .1), BOULON[1], BOULON[0]) * m, (s, 0, 0), (0, .2, 1)))
    for z, d in ((-1.0, 0.0), (1.0, 5.0)): p = p + balaye(np.array([(-72.2 + z, AV_H + 11, AV_A - 7), (-72.2 + z, AV_H - 8, AV_A + 10), (-72.2 + z * 2 - d * .3, AV_H - 16 - d, AV_A + 17 + d * 1.6)]) * m, 1.1 * m, 4, CADM)
    return p


def poignee():
    """poignée en D : plat gainé de caoutchouc noir entre deux pattes soudées sur la face avant du timon"""
    a = lambda h: float(t_av(h)); Q = chemin([(a(807.0) - 1.5, 807.0, 0), (404.5, 810.0, 0), (447.5, 715.0, 0), (a(702.0) - 1.5, 702.0, 0)], [14.0, 12.0], 24.0)[:, :2]; K = T.CartePlane((0, 0, 0), (0, 0, 1.0), (0, 1.0, 0)); f = lambda e, w, c: [(e, -w + c), (e, w - c), (e - c, w), (-e + c, w), (-e, w - c), (-e, -w + c), (-e + c, -w), (e - c, -w)]
    p = T.moulure(K, Q * m, [(x * m, y * m) for x, y in f(5.6, 13.0, 3.0)], GOMME, ferme=False); t = lambda h: T.moulure(K, np.array([(a(h) - 1.0, h), (a(h) + 6.0, h + .4)]) * m, [(x * m, y * m) for x, y in f(6.6, 14.2, 2.4)], ZINC, ferme=False); return lisse(p + t(807.0) + t(702.4), 50)


def vis_poignee(): return seme(boulon(6.0, rondelle=False, tete=4.0), [((0, h, float(t_ar(h)) + 3.0), tuple(_NR), (1, 0, 0)) for h in (800.0, 703.0)])


def pivot():
    """broche de 10 mm : tête et rondelle à gauche, rondelle et anneau brisé à droite"""
    A = G.AXE_TIMON[0] * 25.4; o = (0, A[1], A[2]); p = rv([(-71, 0), (-71, 4.0), (-70, 5.0), (59, 5.0), (59, 8.6), (65, 8.6), (66, 7.6), (66, 0)], 12, CADM, o, (1, 0, 0), seuil=30)
    for s in (1, -1): p = p + rv([(57.7, 10.5), (59.1, 10.5), (59.1, 4.5)], 14, VIS, o, (s, 0, 0), seuil=30)
    g = np.linspace(math.radians(100), math.radians(440), 13); R = 11.0; return p + balaye(np.array([(-65.0, A[1] - 9.0 + R * math.sin(t), A[2] + R * math.cos(t)) for t in g]) * m, 1.3 * m, 5, CADM)


def bouchons():
    """bouchons de plastique dans les bouts ouverts des tubes du bac"""
    return deux(rv([(-1.0, 13.6), (2.2, 13.6), (3.6, 11.6), (3.6, 0)], 12, PLAST, (X_S, H_S, -629.6), (0, 0, -1), seuil=50))


def masse():
    """borne de masse sur le longeron droit et tresse de cuivre jusqu'à la platine du moteur"""
    a, x = 150.0, -(XL - RT); p = rv([(-3.0, 6.0), (4.5, 6.0), (4.5, 0)], 8, "bronze", (x + .5, H_L, a), (1, 0, 0)) + ecrou(5.0, 8, 1.5, "bronze", False).T(repere(V3(x + 6.0, H_L, a) * m, (1, 0, 0)))
    P = [(x + 5.6, H_L - 3, a), (x + 6.6, H_L - 13, a + 5), (x + 14, H_L - 12.0, a + 14), (x + 27, H_L - 14.8, a + 23), (x + 40, H_L - 15.4, a + 26)]; return p + balaye(np.array(P) * m, 1.0 * m, 6, "tresse_metal", aplat=(1.2, 4.0, (0, 1.0, 0))) + boulon(6.0, rondelle=False).T(repere(V3(x + 38, G.PLATINE["h"][1] + 2.4, a + 25.6) * m, (0, 1, 0)))


def anneaux():
    """deux anneaux d'arrimage soudés sous le pare-chocs arrière"""
    p = Piece(); C = rond([(-9, 0), (9, 0), (9, 15), (-9, 15)], [8, 8, 0, 0], 90.0)
    for x in (150.0, -150.0): o = V3(x, H_U - RT - 11.5, G.LONGERON["a_ar"]); p = p + bl(C, -3, 3, 0, JAUNE).T(repere(o * m, (1, 0, 0), (0, 0, 1))) + revolution([(3.0 * math.sin(2 * math.pi * i / 5) * m, (17 + 3.0 * math.cos(2 * math.pi * i / 5)) * m) for i in range(5)], 14, ZINC, ferme=True, seuil=80).T(repere((o + V3(0, -9.0, 0)) * m, unit((0, .18, 1.0)), (1, 0, 0)))
    return p
