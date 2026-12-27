def hexa(plat, h, tige_=0.0, fin="visserie", rondelle=0.0, d=None):
    """tete ou ecrou six pans ; rondelle : rayon ; tige_ : bout filete qui depasse"""
    p = Piece(); e = 0.0
    if rondelle: p = p + rev([(-.3, 0), (-.3, rondelle), (1.0, rondelle), (1.0, 0)], 11, fin); e = .8
    p = p + six_pans(plat * K, h * K, 0, fin, e * K)
    if tige_: r = d or plat * .29; p = p + rev([(e + h - .5, 0), (e + h - .5, r), (e + h + tige_, r * .82), (e + h + tige_, 0)], 7, fin)
    return p


def _habille(k):
    """tube, collier, brides, vis et pastille du verin ; externe : boite du capteur de position a coins creuses, connecteur attache a son cable en boucle (photos de la vraie piece) ; interne : seconde bride et disque cote rail, sans boite (figure 7.2.5 C)"""
    I = k == "I"; D = V.VERIN[k]; rt, rs, (c0, c1, rc), b = D["r_tube"], D["r_nez"], D["collier"], D["bout_tube"]; p = Piece(); m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere((x * K, y * K, z * K), Z, X)
    p = p + rev([(51, 0), (51, 10.3), (56.5, 10.3), (60.0, rt + .25), (63, rt), (c0 - 2.2, rt), (c0, rc), (c1 - 4.5, rc), (c1, rs + .4), (c1 + .1, rs), (b - .8, rs), (b, rs - 1.0), (b, 0)], 24, NOIR).T(m(0, 0, ZV, *FX))      # tube a collier et nez
    p = p + blo(coins([(-19, 8.5, 0), (-24, 14, 0), (-24, 33.5, 0), (-18, 39.5, 0), (18, 39.5, 0), (24, 33.5, 0), (24, 14, 0), (19, 8.5, 0)]), 44.6, 53.0, 1.0, NOIR, bas=.6).T(m(0, 0, 0, *FX))      # bride cote tube, coins abattus
    for i, (y, z) in enumerate(((-18.5, 15), (-18.5, 32), (18.5, 15), (18.5, 32))): p = p + fente(3.1, 1.5, "visserie", 35 * i + 20).T(m(53.0, y, z, *FX))
    rq = 1.6 if I else 4.5; Q = coins([(6.2, -.6, rq), (53.2, -.6, rq), (53.2, 46.4, rq), (6.2, 46.4, rq)], 31); H4 = [(x, y) for x in (11, 48.4) for y in (4.2, 41.6)]; rd = 19.0 if I else 15.0
    p = p + plaque(Q, 45.6, 50.8, [] if I else [(rond(x, y, 1.8, 8), "fond_vis") for x, y in H4], fin=NOIR, ch=.7).T(MV[k]) + rev([(50.3, 0), (50.3, rd), (52.8, rd), (53.6, rd - .8), (53.6, 0)], 24, NOIR).T(m(*AX, 0))      # bride carree cote arbre et son disque
    if I:      # quatre vis fendues ; seconde bride, coin bas degage pour la joue de la fourche ; disque dans l'ajour du rail
        for i, (x, y) in enumerate(H4): p = p + fendue(3.9, .55, 1.0, "visserie", (20, 75, 130, 50)[i], n=14).T(m(x, y, 50.8))
        p = p + blo(coins([(16, -.6, 1), (53.2, -.6, rq), (53.2, 46.4, rq), (6.2, 46.4, rq), (6.2, 12, 1)], 31), 8.6, 13.6, .7, NOIR, bas=.7).T(MV[k]) + rev([(-1.4, 0), (-1.4, 20.4), (-.4, 21.2), (8.8, 21.2), (8.8, 0)], 28, NOIR).T(m(*AX, 0))
    p = p + rev([(-.6, 0), (-.6, 5.4), (.5, 5.4), (.5, 0)], 14, NOIR).T(m(29.7, 43.1, 30, (0, 1, 0))) + fente(4.1, 2.6, "visserie", 40).T(m(29.7, 43.6, 30, (0, 1, 0))) + rev([(-.3, 0), (-.3, 5.9), (.35, 5.9), (.35, 0)], 14, "cadmium_jaune").T(m(33, -13.5, 26, (0, -1, 0)))      # vis de graissage dessus, pastille d'inspection dessous
    for z in (11.4, 23.6): s = 1 if z > 20 else -1; p = p + rev([(-1.4, 4.75), (-1.4, 7.0), (.3, 7.0), (.3, 4.75)], 16, "bronze", ferme=True).T(m(0, 0, z, (0, 0, s)))      # bague bronze du pivot
    return p if I else p + _capteur(m)


def _capteur(m):
    """verin externe : boite du capteur et sa platine, connecteur a bague crenelee parallele a l'arbre, coude, cable en boucle bride par un collier noir, coude d'entree dans la boite, cable vers le longeron"""
    x0, x1, ya, yh, z0, z1, zp = 1.5, 47.0, 24.4, 60.5, -21.0, 8.9, 13.4; cre = lambda cx, cy, r, a0, a1, n=5: [(cx + r * math.cos((a0 + (a1 - a0) * i / n) * RAD), cy + r * math.sin((a0 + (a1 - a0) * i / n) * RAD)) for i in range(n + 1)]
    flute = lambda a, b, d: [(b - (b - a) * i / 5, yh - d * math.sin(math.pi * i / 5)) for i in range(6)]
    A = [(x0, ya), (x1 - 5.5, ya)] + cre(x1, ya, 5.5, 180, 90, 4)[1:] + [(x1, yh - 17)] + cre(x1 - 2, yh - 4, 13, 270, 180, 6) + flute(14, 24, 2.6) + [(x0 + 3, yh), (x0, yh - 3)]; B = [(x1 - 17, yh - 13.5), (x1, yh - 18), (x1, yh - 1.5), (x1 - 1.5, yh), (x1 - 9, yh)] + flute(26, x1 - 9.6, 3.0)[1:]
    p = blo(A, z0, z1 + .6, .8, NOIR, bas=.8).T(m(0, 0, 0)) + blo(B, z0 + 6.2, z1 + .5, .5, NOIR, bas=.7).T(m(0, 0, 0)) + blo(coins([(2, 14, 3), (57.5, 14, 3), (57.5, yh + 1.2, 4), (2, yh + 1.2, 3)], 31), z1, zp, .7, NOIR, bas=.7).T(m(0, 0, 0))
    p = p + fendue(3.9, .5, 1.0, "visserie", 60, n=14).T(m(x0 + 8, yh - 6.5, z0, (0, 0, -1)))
    for y in (20.0, yh - 5): p = p + fente(3.8, 2.4, "visserie", 25 + y).T(m(52.6, y, z1, (0, 0, -1)))
    cx, cy = -9.0, 41.0; q = lambda z: m(cx, cy, z)      # connecteur : bague a neuf dents, collerette nervuree, manchon, cone, tube mince
    p = p + roue(11.6, 13.5, 9, 69, 85, "anodise_noir", .5).T(q(0)) + rev([(84.6, 0), (84.6, 8.0), (86.4, 8.0), (87.6, 6.4), (87.6, 0)], 14, "gaine_noire").T(q(0)) + rev([(-8, 0), (-8, 7.3), (30, 7.3), (35, 12.6), (53, 12.6), (53.4, 10.6), (65.2, 10.6), (65.4, 12.0), (66.6, 12.0), (66.8, 9.0), (69.4, 9.0), (69.4, 0)], 18, "gaine_noire").T(q(0))
    for i in range(6): p = p + boite((10.2 * K, 12.0 * K), (-.9 * K, .9 * K), (52.6 * K, 66.0 * K), "gaine_noire").T(q(0) @ rot("Z", 60 * i + 12))
    S = lambda P, pas=8: FO.souple([tuple(np.array(v) * K) for v in P], pas * K); bal = lambda P, r, n=7, fin="gaine_noire", pas=8: FO.balaye(S(P, pas), r * K, n, fin, True).T(m(0, 0, 0))
    p = p + bal([(cx, cy, -5), (cx, cy + .6, -10), (cx, cy + 5, -13.2), (cx, cy + 11.5, -13.4)], 7.0, 10, pas=5) + bal([(cx, cy + 9, -13.4), (cx, cy + 16, -11), (cx, cy + 18.5, -3), (cx, cy + 18.5, 25), (cx + 4, cy + 21, 35.5), (cx + 12, cy + 25, 36), (cx + 17, cy + 28, 26), (cx + 17, cy + 28.5, 0), (cx + 17, cy + 28.3, -6)], 4.6)
    p = p + bal([(cx + 17, cy + 28.4, 2), (cx + 17, cy + 28.4, -7), (cx + 17, cy + 25.5, -11.6), (cx + 17, yh - .6, -12)], 6.6, 10, pas=4) + rev([(-.6, 0), (-.6, 8.4), (1.6, 8.4), (2.4, 7.0), (2.4, 0)], 14, "gaine_noire").T(m(cx + 17, yh, -12, (0, 1, 0)))      # coude d'entree et sa collerette contre la boite
    C = FO.enveloppe([(cx, cy, 7.7), (cx, cy + 18.5, 5.0)], 18); p = p + blo(C, 10, 14.2, .3, "anodise_noir", bas=.3).T(m(0, 0, 0)) + boite((cx - 12.2) * K * np.array([1, 0]) + np.array([0, (cx - 6.6) * K]), ((cy + 5) * K, (cy + 12) * K), (8.6 * K, 15.6 * K), "anodise_noir", .02).T(m(0, 0, 0))
    e = _sortie_cable(); return p + bal([(cx, cy, 86), (cx - 1, cy, 93), (cx - 9, cy + 1.5, 100), (cx - 26, cy + 4, 101.5), tuple(e)], 4.6, 7, pas=9)


def _sortie_cable(dehors=5.0):
    """point du verin externe ou son cable traverse le longeron, dans le repere du verin"""
    return (np.linalg.inv(MV["E"]) @ MR["E"] @ np.array([(S_LONG["E"] - dehors) * K, 276.0 * K, -101.5 * K, 1.0]))[:3] / K


def support(k):
    """attache du pivot : interne, equerre blanche a quatre boulons et fourche orientable d'acier (vraie piece et figure 7.2.5 C) ; externe, etrier boulonne sur les quatre trous du rail"""
    sg = 1 if k == "I" else -1; p = Piece(); S = V.SUPPORT_I if k == "I" else V.SUPPORT_E; cx, cy = S["centre"]; a = S.get("incl", 0.0); Mk = lambda s, h, t, z=(0, 0, 1), x=None: loc(k, s, h, sg * t, (z[0], z[1], sg * z[2]), x)
    W = np.diag([1, 1, sg, 1.0]); R = W @ tra(cx * K, cy * K, 0) @ rot("Z", a); l, h = S["l"] / 2, S["h"] / 2; p = p + plaque(coins([(-l, -h, 8), (l, -h, 8), (l, h, 8), (-l, h, 8)], 30), 7.06, 10.4, fin="train_blanc", ch=.7).T(MR[k] @ R)
    for i, (s, y) in enumerate(S["trous"]): p = p + hexa(8.0, 3.8, 1.8, "visserie", 5.6).T(Mk(s, y, 10.3)) + ext([(3.5, 4.4), (5.0, 3.8), (8.0, 7.6), (6.4, 8.2)], .5, 1.0, fin="pion_raye").T(Mk(s, y, 10.3))
    if k == "I":
        p = p + blo([(-9.7, 10.2), (-9.7, 16.0), (-5.2, 25.4), (5.2, 25.4), (9.7, 16.0), (9.7, 10.2)], -8.6, 11.6, .8, "train_blanc", bas=.8).T(MR["I"] @ tra(cx * K, cy * K, 0) @ FO.repere((0, 0, 0), (0, 1, 0), (-1, 0, 0)))      # bossage demi-hexagonal, axe vertical
        dos = [(-9.2, 386.4), (9.2, 386.4)] + [(9.2 * math.cos(q * RAD), 409 + 9.2 * math.sin(q * RAD)) for q in range(0, 181, 15)]; dos = [(x + cx, y) for x, y in dos]
        for t0, t1 in ((7.3, 10.9), (24.3, 27.9)): p = p + blo(dos, t0, t1, .5, "acier_nu", bas=.5).T(MR["I"])
        p = p + blo([(x + cx, y) for x, y in ((-9.2, 386.4), (9.2, 386.4), (9.2, 392.5), (-9.2, 392.5))], 10.5, 24.7, .1, "acier_nu").T(MR["I"]) + rev([(-1.6, 0), (-1.6, 9.0), (1.2, 9.0), (1.2, 0)], 16, "acier_nu").T(loc("I", cx, 366.0, 17.5, (0, -1, 0))) + crenele(14.0, 6.6, 4.6, "acier_nu", True, False).T(loc("I", cx, 364.9, 17.5, (0, -1, 0), (1, 0, .3)))
    else:
        p = p + blo([(-19, 10.2), (-12.4, 10.2), (-12.4, 24.2), (11, 24.2), (11, 27.8), (-16, 27.8), (-19, 24.8)], -9.5, 9.5, .6, "train_blanc", bas=.6).T(MV[k] @ FO.repere((0, 0, 0), (0, -1, 0), (1, 0, 0)))      # etrier : ame devant le pivot, joue du dehors
        e = MV["E"] @ np.array([*(_sortie_cable(0) * K), 1.0]); e = (np.linalg.inv(MR["E"]) @ e)[:3] / K; p = p + rev([(.3, 6.6), (.3, 12.0), (1.6, 12.0), (3.4, 10.0), (4.4, 7.6), (4.0, 6.6)], 16, "caoutchouc_noir", ferme=True).T(loc("E", S_LONG["E"], e[1], e[2], (1, 0, 0)))      # passe-fil du cable dans le longeron
    q = G.RAILS[k].sht(G.pivot(G.RAILS[k])); p = p + rev([(4.6 if k == "I" else 9.9, 0), (4.6 if k == "I" else 9.9, 6.4), (7.4 if k == "I" else 11.2, 6.4), (7.4 if k == "I" else 11.2, 4.6), (28.0, 4.6), (28.0, 0)], 14, "acier_usine").T(Mk(q[0], q[1], 0)) + crenele(13.0, 6.2, 4.4, "acier_usine").T(Mk(q[0], q[1], 27.7, x=(.6, .8, 0)))
    return p


def ecrou(k):
    """ecrou a tourillons : nez cylindrique, corps noir a coins abattus, deux plaquettes d'acier a quatre larges vis fendues, bague crenelee"""
    I = k == "I"; c = 13.0 if I else 11.0; n0, rn, x1, r1 = (-25.5, 9.9, 17.0, 9.8) if I else (-16.0, 8.4, 13.6, 8.6); m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere(((x + L0[k]) * K, y * K, z * K), Z, X)
    p = blo(coins([(-c, -c + 3.4), (-c + 3.4, -c), (c - 3.4, -c), (c, -c + 3.4), (c, c - 3.4), (c - 3.4, c), (-c + 3.4, c), (-c, c - 3.4)]), ZV - 9.2, ZV + 9.2, .9, NOIR, bas=.9).T(m(0, 0, 0))
    p = p + rev([(n0, 0), (n0, rn - .7), (n0 + .7, rn), (-c - 2.5, rn), (-c - 1.5, rn + .8), (-c + .5, rn + .8), (-c + .5, 0)], 20, NOIR).T(m(0, 0, ZV, *FX)) + roue(r1 - 1.0, r1, 10, c - .5, x1, "acier_usine", .55).T(m(0, 0, ZV, *FX))
    for z, Z in ((ZV + 9.0, 1), (ZV - 9.0, -1)): p = p + rev([(-.5, 0), (-.5, 6.4), (.75, 6.4), (.75, 4.55), (4.2 if Z > 0 else 8.6, 4.55), (4.6 if Z > 0 else 9.0, 4.1), (4.6 if Z > 0 else 9.0, 0)], 16, "acier_nu").T(m(0, 0, z, (0, 0, Z)))      # tourillons, rondelles
    b = 9.4 if I else 8.2; w = 8.2
    for s in (1, -1):
        F = ((0, s, 0), (1, 0, 0)); p = p + blo(coins([(-b, -w, 1.6), (b, -w, 1.6), (b, w, 1.6), (-b, w, 1.6)], 46), -.4, 1.3, .35, "acier_usine").T(m(0, s * c, ZV, *F))
        for i, (x, z) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): p = p + fente(3.1, .75, "inox", (20, 95, 60, 140)[i], .9, 5).T(m(x * (b - 3.7), s * (c + 1.3), ZV + z * (w - 3.7), *F))
    return p


def arbre(k):
    """arbre d'entree cannele : traversant sur le verin interne, d'un seul cote sur l'externe"""
    m = lambda z, Z=1: MV[k] @ FO.repere((AX[0] * K, AX[1] * K, z * K), (0, 0, Z)); bout = lambda z, Z, l=15.0: rev([(-.6, 0), (-.6, 5.6), (5.2, 5.6), (5.2, 0)], 12, "acier_usine").T(m(z, Z)) + roue(5.9, 7.0, 10, 4.8, l, "acier_usine", .42).T(m(z, Z)); return bout(53.6, 1) + (bout(-1.4, -1, 19.0) if k == "I" else Piece())


def _joint(z, sens, boulon=True, n=13, r=21.5):
    """accouplement : manchon cannele perce en croix avec son boulon, soufflet de caoutchouc du cardan (cinq gradins, 2,1 fois le diametre du tube sur la figure 7.2.5 B), collet ; z = debut du manchon, sens = vers le tube ; r : rayon du plus gros anneau"""
    S = np.diag([1, 1, sens, 1.0]); S[2, 3] = z * K; g = lambda x: 12.2 + (x - 12.2) * (r - 12.2) / 9.3; p = rev([(0, 0), (0, 9.8), (.8, 10.6), (23, 10.6), (23, 0)], n, CR).T(S)
    p = p + rev([(19, 0), (19, g(12.4)), (22.6, g(20)), (27.5, g(21.5)), (31.5, g(20.2)), (33, g(18.2)), (37.5, g(17.6)), (39, g(15.8)), (43.5, g(15.2)), (45, g(13.6)), (50, g(13.2)), (51.5, 12.2), (58, 12), (58, 0)], n, "joint_caoutchouc").T(S)
    if boulon: p = p + (hexa(8.0, 4.2, 0, "cadmium_jaune", 0).T(FO.repere((0, 10.0 * K, 0), (0, 1, 0))) + hexa(8.0, 3.4, 2.2, "cadmium_jaune", 0).T(FO.repere((0, -10.0 * K, 0), (0, -1, 0)))).T(tra(0, 0, (z + sens * 10) * K))
    return p


def bielle(i):
    """tube d'aluminium, un joint a soufflet a chaque bout, bouts d'arbre des paliers ; soufflet reduit au bout du verin externe, ou l'axe passe a 15 mm de la peau"""
    a, b = map(np.array, G.BIELLES[i]); l = float(np.linalg.norm(b - a)) * 25.4; M = FO.repere(tuple(a), tuple(b - a), (0, 1, 0)); r = G.R_BIELLE * 25.4; z0, z1 = B_DEB[i], l - B_FIN[i]
    p = _joint(z0, 1) + _joint(z1, -1, r=13.4 if i == 4 else 21.5) + rev([(z0 + 54, 0), (z0 + 54, r), (z1 - 54, r), (z1 - 54, 0)], 18, "bielle_alu")
    for z, s, ok in ((z0, 1, i in (2, 3, 4)), (z1, -1, i in (1, 2, 3))):
        if ok: p = p + rev([(-8.5, 0), (-8.5, 5.6), (1.0, 5.6), (1.0, 0)], 12, CR).T(_z(z, s))
    return p.T(M)


def palier(j):
    """palier AVIAC : corps noir a deux bossages, bride en deux coquilles a filet clair, chapeaux, deux vis six pans"""
    M = _axe(j); C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 24); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 24)
    p = blo(C, -14, 7.6, 1.0, NOIR, bas=1.0) + blo(B, 7.2, 11.4, .4, NOIR, bas=.7) + ext(FO.rentre(B, .5), 11.2, 12.0, fin=CREME) + blo(B, 11.8, 16.0, .7, NOIR, bas=.4) + rev([(-16.6, 0), (-16.6, 13.6), (-15.8, 14.8), (-13.6, 14.8), (-13.6, 0)], 18, NOIR) + rev([(15.6, 0), (15.6, 14.6), (19.6, 14.6), (19.6, 0)], 18, NOIR)
    for s in (-1, 1): p = p + hexa(8.0, 4.0, 0, "cadmium_jaune", 5.4).T(FO.repere((s * 13.5 * K, 15.5 * K, -13.8 * K), (0, 0, -1)))
    return p.T(M)


def ferrure(j):
    """petite nervure blanche visible dans l'encoche du panneau : ame aux percages de la figure 7.2.5 D (un grand rond, deux moyens, un petit, deux triangles courbes contre le palier), corniere du bord arriere a deux vis six pans, pied sur le longeron"""
    x = G.FERRURES_LOGEMENT[j]; M = _axe(j); P = G.ligne_bielles(x); e = float(G.y_haut(x, P[2]) - G.y_bas(x, P[2])); f = e / 6.8; av = -(float(G.LONGERON_AR(x)) - P[2]) * 25.4 + .6; hb = lambda X: (float(G.y_haut(x, P[2] - X * K)) - .22 * e - P[1]) * 25.4 - 4; ar = 34 * f + 2
    C = [(av, -46 * f), (av + 26, -46 * f), (ar - 4, -26 * f), (ar, -20 * f), (ar, hb(ar)), (av, hb(av))]; arcb = lambda r, a, b, n: [(r * math.cos((a + (b - a) * i / n) * RAD), r * math.sin((a + (b - a) * i / n) * RAD)) for i in range(n + 1)]
    if j < 3:
        ht = hb(0); T1 = coins([(-54 * f, -36 * f, 5), (-33, 1, 5)] + arcb(28, 186, 252, 5)[1:] + [(-3, -30 * f, 4), (-20, -35 * f, 6)], 30); T2 = coins([(ar - 7, 7, 3), (ar - 7, min(43, hb(ar) - 12), 4), (13, min(43, hb(ar) - 12), 4), (22, 28)], 30)
        F = [(rond(3, ht - 23, 13.0, 18), None), (rond(-46 * f, 26, 11.0, 16), None), (rond(-26, 51, 7.0, 12), None), (rond(-74 * f, -14 * f, 10.0, 14), None), (T1, None), (T2, None), (rond(0, 0, 16.4, 16), None)] + [(rond(u, v, 2.4, 8), "fond_vis") for u, v in ((-45 * f, ht - 7), (ar - 9, hb(ar) - 6), (av + 12, -38 * f))]
    else: F = [(coins([(av + 14, -28 * f, 9), (ar - 15, -16 * f, 9), (ar - 15, hb(ar) - 13, 9), (av + 14, hb(av) - 13, 9)], 30), None)]
    p = plaque(coins([(*c, 6) for c in C], 30), 16.3, 18.4, F, fin="aile_int_blanc", ch=.4)
    y0, y1 = -19 * f, hb(ar) - 1; p = p + blo(coins([(18.2, y0, 0), (35, y0, 5), (35, y1, 5), (18.2, y1, 0)], 30), ar - 2.0, ar, .4, "aile_int_blanc", bas=.4).T(_yz())
    for y in (y1 - 10, y1 - 10 - 34 * f): p = p + hexa(9.5, 4.6, 0, "visserie", 0).T(FO.repere((ar * K, y * K, 27.5 * K), (1, 0, 0)))
    z0, z1 = -44 * f, hb(av) - 2; p = p + blo([(18.2, z0), (36, z0), (36, z1), (18.2, z1)], av - .3, av + 2.0, .4, "aile_int_blanc").T(_yz())
    for y in (z0 + 14, z1 - 14): p = p + hexa(9.5, 4.6, 0, "visserie", 0).T(FO.repere(((av + 2) * K, y * K, 27.5 * K), (1, 0, 0)))
    return p.T(M)


def sortie():
    """coupelle ronde sur la paroi du fuselage, serree par un collier a vis, trois voiles autour du moyeu ; bouchon six pans dessous (figure 7.2.5 C)"""
    a, b = map(np.array, G.BIELLES[0]); M = FO.repere(tuple(G.SORTIE_FUSELAGE), tuple(b - a), (0, 1, 0)); up = lambda q, r, z, Z=None: FO.repere((r * math.cos(q * RAD) * K, r * math.sin(q * RAD) * K, z * K), Z or (math.cos(q * RAD), math.sin(q * RAD), 0), (0, 0, 1))
    p = rev([(-12, 0), (-12, 24), (-9, 27.5), (1, 28.5), (2, 31), (11.4, 31), (12.4, 30), (12.4, 28.4), (3.4, 25.5), (3.4, 14.8), (13, 13.2), (14.6, 11.8), (14.6, 0)], 30, NOIR) + rev([(2.6, 30.4), (2.6, 32.6), (3.4, 33.2), (9.2, 33.2), (10, 32.6), (10, 30.4)], 30, "inox", ferme=True)
    for q in (40, 160, 280): p = p + boite((12.6 * K, 27.4 * K), (-1.8 * K, 1.8 * K), (2.6 * K, 10.4 * K), NOIR, .03).T(rot("Z", q))
    p = p + blo(coins([(-8, 32, 0), (8, 32, 0), (8, 40, 3), (-8, 40, 3)]), 2.6, 10.0, .6, "inox", bas=.6).T(FO.repere((0, 0, 0), (0, 0, 1), (0, 1, 0)) @ rot("Z", -90)) + rev([(-13.5, 0), (-13.5, 3.6), (-8, 3.6), (-8, 2.4), (11, 2.4), (11, 0)], 10, "visserie").T(FO.repere((36.5 * K, 0, 6.3 * K), (0, 1, 0)))
    return (p + rev([(26.5, 0), (26.5, 11.5), (30, 11.5), (31, 10.0), (31, 0)], 16, NOIR).T(up(180, 0, -3)) + hexa(15.0, 6.5, 0, "visserie").T(up(180, 30.8, -3))).T(M)


def accouplement():
    """moyeu a cannelures interieures qui sort de la coupelle du fuselage et recoit l'arbre du verin interne"""
    a, b = map(np.array, G.BIELLES[0]); M = FO.repere(tuple(b), tuple(b - a), (0, 1, 0)); d = [(8.0 if i % 2 else 7.2) for i in range(20)]
    return (rev([(-68.5, 0), (-68.5, 9.6), (-59, 9.6), (-57, 10.4), (-36, 10.4), (-35.2, 9.8), (-35.2, 8.2), (-40, 8.0), (-40, 0)], 20, CR) + ext([polaire(q, 18 * i) for i, q in enumerate(d)], -41, -39.6, fin="fond_vis")).T(M)


def moteur():
    """moto-reducteur AVIAC 6157-1 sous le plancher, d'apres la figure 7.2.5 B : carter a couvercle, capot arriere, boite des contacts a l'avant, moteur cylindrique parallele aux bielles, equerre et platines a pans, sorties a deux cames, patte ; millimetres, X vers la gauche, Y vers le haut, Z vers l'avant, origine sur l'axe des sorties"""
    M = tra(*G.MOTEUR_VOLET); g = "gris_boitier"; p = Piece(); plat = lambda C, a, b, c=.8, fin=g: blo([(x, -z) for x, z in C], a, b, c, fin, bas=c).T(M @ FO.repere((0, 0, 0), (0, 1, 0), (1, 0, 0)))      # contour en plan (x, z), hauteurs a a b
    vert = lambda X, Y, Z, fin=g, c=.02: boite((X[0] * K, X[1] * K), (Y[0] * K, Y[1] * K), (Z[0] * K, Z[1] * K), fin, c).T(M)
    H = [(-49, -122), (40, -122), (40, 26), (32, 30), (26, 38), (18, 42), (18, 61), (-42, 61), (-49, 52)]; p = p + plat(H, -55, 52) + plat([(-47, -76), (47, -76), (47, 27), (36, 31), (28, 40), (20, 44), (20, 59), (-41, 59), (-47, 51)], 51.6, 56, .5) + plat([(-50, -122.4), (51, -122.4), (51, -77), (-50, -77)], -56, 57.5) + vert((-53, 54), (-59, 60), (-127, -122))
    p = p + plaque(coins([(-76, -55, 2), (27, -55, 2), (27, 51.5, 2), (-76, 51.5, 2)]), 39, 48, [(coins([(-60, -30, 9), (20, -30, 9), (20, 34, 9), (-60, 34, 9)], 30), None)], fin=g, ch=.6).T(M @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))      # flanc gauche ajoure autour de la sortie
    for s in (1, -1):      # sorties : disque a deux cames, arbre cannele
        F = M @ FO.repere(((41 if s > 0 else -50) * K, 0, 0), (s, 0, 0), (0, 1, 0)); p = p + rev([(-1, 0), (-1, 21.5), (3, 21.5), (3, 0)], 24, CR).T(F) + rev([(2.6, 0), (2.6, 9), (6, 9), (6, 0)], 14, CR).T(F) + roue(6.2, 7.4, 12, 5.4, 52 if s > 0 else 44, CR, .5).T(F)
        for a in (0, 180): p = p + blo([polaire(21, a + u) for u in (-32, -11, 11, 32)] + [polaire(10.5, a + u) for u in (32, -32)], 2.6, 13, .5, CR).T(F)
    p = p + vert((-40, 12), (-52, 4), (65, 122), g, .04) + vert((-42, 16), (-54, 12), (60.6, 65.4)) + rev([(-1, 0), (-1, 20), (5, 20), (6, 19), (6, 0)], 22, g).T(M @ FO.repere((-39.6 * K, -26 * K, 94 * K), (-1, 0, 0)))
    for x in (-33, 7): p = p + rev([(-.5, 0), (-.5, 4.2), (3.4, 4.2), (3.8, 3.6), (3.8, 0)], 12, "visserie").T(M @ FO.repere((x * K, 8 * K, 65.2 * K), (0, 0, 1)))
    p = p + plat([(38, 4), (62, 4), (66, 12), (66, 26), (60, 34), (38, 34)], -60, -53) + hexa(13, 7, 0, "visserie", 9.5).T(M @ FO.repere((55 * K, -53.2 * K, 19 * K), (0, 1, 0)))
    O = lambda r: [polaire(r / math.cos(math.pi / 8), 22.5 + 45 * i) for i in range(8)]; F = M @ FO.repere((-54 * K, 10 * K, -62 * K), (-1, 0, 0), (0, 1, 0)); p = p + vert((-54.4, -48.6), (-46, 62), (-118, -8)) + blo(O(53), -.4, 4.4, .5, g, bas=.4).T(F) + blo(O(50), 4.2, 9, .5, g, bas=.4).T(F)      # equerre et platines octogonales
    return p + rev([(8.6, 0), (8.6, 46), (13, 46), (14, 39), (66, 39), (68, 36.5), (74, 36.5), (75, 33), (81, 33), (82.5, 30), (82.5, 0)], 26, NOIR).T(F) + rev([(-1, 0), (-1, 5.5), (.6, 5.5), (.6, 0)], 12, "vis_noire").T(M @ FO.repere((-34 * K, 56 * K, 46 * K), (0, 1, 0)))
