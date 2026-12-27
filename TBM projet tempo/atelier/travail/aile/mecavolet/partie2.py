# ================================================================== verins a vis : dessines une fois (mm) dans leur repere, x le long de la vis depuis le pivot, y vers le haut, z = |t| ; miroir pour le verin externe
NOIR = "verin_volet_noir"; AX = np.array([29.7, 22.9]); ZV = 17.5                     # axe de l'arbre d'entree dans ce repere ; plan de la vis
def _mv(k):
    r = G.RAILS[k]; p, e = r.sht(G.pivot(r)), r.sht(G.ecrou(r, 0.0)); u = (e - p)[:2]; u = u / np.linalg.norm(u); M = I4.copy(); M[:2, 0] = u; M[:2, 1] = (-u[1], u[0]); M[2, 2] = 1 if k == "I" else -1; M[:3, 3] = (p[0] * K, p[1] * K, 0); return MR[k] @ M
MV = {k: _mv(k) for k in "IE"}; L0 = {k: float(np.linalg.norm(np.array(V.ECR[k][:2]) - G.RAILS[k].sht(G.pivot(G.RAILS[k]))[:2])) for k in "IE"}      # longueur pivot -> ecrou, volet rentre
FX = ((1, 0, 0), (0, 1, 0))                                                          # repere tourne : Z le long de la vis, X vers le haut


def fente(r, h, fin="visserie", ang=0.0, lf=1.2, n=6):
    """petite vis a tete fendue : deux demi-lunes separees par la fente, posees sur z = 0"""
    a = math.degrees(math.asin(lf / 2 / r)); p = Piece()
    for s in (0, 180): p = p + blo([polaire(r, s + a + (180 - 2 * a) * k / n) for k in range(n + 1)], -.4, h, min(.45, h * .4), fin)
    return p.T(rot("Z", ang))


def roue(r0, r1, n, z0, z1, fin, a=.30):
    """bague ou arbre cannele : n dents"""
    C = []
    for k in range(n): C += [polaire(r1, 360 * (k + q) / n) for q in (-a / 2 - .02, a / 2 + .02)] + [polaire(r0, 360 * (k + q) / n) for q in (.5 - a / 2, .5 + a / 2)]
    return ext(C, z0, z1, fin=fin)


def filet(r, prof, pas, x0, x1, n, fin, main=-1):
    """filet a helice reelle le long de Z (mm) : deux flancs par spire, bouts fermes ; main -1 : pas a gauche ; UV = cylindre deroule"""
    m = int((x1 - x0 - pas) / pas * n); V_, F, U = [], [], []; c = 2 * math.pi * r / n * K
    for i in range(m + n + 1): f = main * 2 * math.pi * i / n; V_.append(((r - prof) * math.cos(f) * K, (r - prof) * math.sin(f) * K, (x0 + pas * i / n) * K))
    for i in range(m + 1): f = main * 2 * math.pi * i / n; V_.append((r * math.cos(f) * K, r * math.sin(f) * K, (x0 + pas * (i / n + .5)) * K))
    R, C = (lambda i: i), (lambda i: m + n + 1 + i); q = lambda i, j: ((i % n) * c, j)
    for i in range(m):
        a = (i % n) * c; z = [V_[t][2] for t in (R(i), R(i + 1), C(i + 1), C(i), R(i + n), R(i + n + 1))]
        for T_, uv in (((R(i), R(i + 1), C(i + 1), C(i)), ((a, z[0]), (a + c, z[1]), (a + c, z[2]), (a, z[3]))), ((C(i), C(i + 1), R(i + n + 1), R(i + n)), ((a, z[3]), (a + c, z[2]), (a + c, z[5]), (a, z[4])))):
            F.append(T_[::main]); U.append(list(uv)[::main])
    g = len(V_); V_ += [(0, 0, (x0 + pas) * K), (0, 0, (x1 - pas) * K)]
    for bord, som, sens in (([R(i) for i in range(n + 1)] + [C(0)], g, -main), ([R(i) for i in range(m, m + n + 1)] + [C(m)], g + 1, main)):
        for i in range(len(bord)): a, b = bord[i], bord[(i + 1) % len(bord)]; T_ = (a, b, som)[::sens]; F.append(T_); U.append([(V_[j][0] + 30, V_[j][1] + 30 * sens) for j in T_])
    return Piece().ajoute(V_, F, U, fin)


def _corps(k, tri):
    """corps du reducteur : cylindre a meplats autour de l'arbre, carter de la vis, oreille du pivot ; fondus par conges"""
    M = MV[k]; o = [0, 0, 1.0]; c = lambda x, y, r, a, b, ch=.6: FT.cylindre((x * K, y * K, a * K), (x * K, y * K, b * K), r * K, ch * K); oc = [polaire(20.2 / math.cos(math.pi / 8), 22.5 + 45 * i) for i in range(8)]
    corps = FT.inter(c(*AX, 21.0, 9.2, 46.4), FT.prisme(mil([(x + AX[0], y + AX[1]) for x, y in oc]), I4, 8 * K, 48 * K, .8 * K)); carter = FT.prisme(mil(coins([(19, -13.5, 6), (47, -13.5, 6), (47, 22, 4), (19, 22, 4)])), I4, 8.6 * K, 33.5 * K, 3.0 * K)
    ore = FT.prisme(mil(FO.enveloppe([(0, 0, 10.4), (24, 7, 15.0)], 24)), I4, 11.8 * K, 23.2 * K, .8 * K); f = FT.moins(FT.union(corps, carter, ore, r=2.6 * K), c(0, 0, 5.6, 5, 30, 0)); return FT.coule(f, (-12 * K, -16 * K, 7 * K), (53 * K, 46 * K, 48 * K), "MVOLET_CORPS_" + k, tri, NOIR, M=M, pas=.045)


def _habille(k):
    """tube, collier, brides, boite du capteur, connecteur, cable et vis du verin"""
    I = k == "I"; D = V.VERIN[k]; rt, (c0, c1, rc), b = D["r_tube"], D["collier"], D["bout_tube"]; p = Piece(); m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere((x * K, y * K, z * K), Z, X)
    p = p + rev([(51, 0), (51, 10.3), (56.5, 10.3), (60.0, rt + .25), (63, rt), (c0 - 2.2, rt), (c0, rc), (c1 - 4.5, rc), (c1, rt + .15), (c1 + .1, rt - .35), (b - .8, rt - .35), (b, rt - 1.0), (b, 0)], 24, NOIR).T(m(0, 0, ZV, *FX))      # tube a collier et nez
    p = p + blo(coins([(-19, 8.5, 0), (-24, 14, 0), (-24, 33.5, 0), (-18, 39.5, 0), (18, 39.5, 0), (24, 33.5, 0), (24, 14, 0), (19, 8.5, 0)]), 44.6, 53.0, 1.0, NOIR, bas=.6).T(m(0, 0, 0, *FX))      # bride cote tube, coins abattus
    for i, (y, z) in enumerate(((-18.5, 15), (-18.5, 32), (18.5, 15), (18.5, 32))): p = p + fente(3.1, 1.5, "visserie", 35 * i + 20).T(m(53.0, y, z, *FX))
    Q = coins([(6.2, -.6, 4.5), (53.2, -.6, 4.5), (53.2, 46.4, 4.5), (6.2, 46.4, 4.5)], 31); p = p + plaque(Q, 45.6, 50.8, [(rond(x, y, 1.8, 8), "fond_vis") for x in (11, 48.4) for y in (4.2, 41.6)], fin=NOIR, ch=.7).T(MV[k]) + rev([(50.3, 0), (50.3, 13.5), (52.6, 13.5), (53.6, 12.4), (53.6, 0)], 20, NOIR).T(m(*AX, 0))      # bride carree a quatre trous, cote arbre
    x0, x1 = 7.4, 50.8; ya, yb, yh = (6.4, 7.8, 45.6) if I else (24.4, 16.2, 60.5); z0, z1, zp = (-29.0, 4.6, 9.8) if I else (-21.0, 8.9, 13.4); bi = lambda cx, cy, a0: [(cx + 7 * math.cos(q * RAD), cy + 7 * math.sin(q * RAD)) for q in (a0, a0 - 30, a0 - 60, a0 - 90)]
    p = p + blo([(x0, ya)] + bi(x1, yb, 180) + bi(x1, yh, 270) + [(x0 + 4, yh), (x0, yh - 4)], z0, z1 + .6, .9, NOIR, bas=.9).T(MV[k]) + blo(coins([(x0 - 2, ya - .4 if I else 2, 3), (x1 + 2, yb - .4 if I else 2, 3), (x1 + 2, yh + 1, 3), (x0 - 2, yh + 1, 3)], 31), z1, zp, .7, NOIR, bas=.7).T(MV[k])      # boite du capteur a coins creuses, sa platine
    if I:
        for y in (yb + .8, yh - .8): p = p + fente(4.0, 2.2, "visserie", 25).T(m(x1 - .8, y, z1, (0, 0, -1)))
        p = p + rev([(z0 - 1.6, 0), (z0 - 1.6, 10.5), (z0 - .8, 11.3), (z0 + .5, 11.3), (z0 + .5, 0)], 18, NOIR).T(m(*AX, 0))
    p = p + fente(4.2, 1.8, "visserie", 40).T(m(31, -13.2, 27, (0, -1, 0))) + rev([(-.3, 0), (-.3, 5.6), (.45, 5.6), (.45, 0)], 14, "cadmium_jaune").T(m(31, -13.4, 27, (0, -1, 0)))      # vis de graissage
    for z in (11.4, 23.6): s = 1 if z > 20 else -1; p = p + rev([(-1.4, 4.75), (-1.4, 7.0), (.3, 7.0), (.3, 4.75)], 16, "bronze", ferme=True).T(m(0, 0, z, (0, 0, s)))      # bague bronze du pivot
    cx, cy, d = (-3, 53, 0) if I else (-11, 41, 9); q = lambda z: m(cx, cy, z + d)      # connecteur noir crenele, manchon gris, gaine en boucle
    p = p + roue(9.3, 10.6, 9, 33, 45, "anodise_noir").T(q(0)) + rev([(2, 0), (2, 6.6), (6, 9.3), (19, 9.6), (19.5, 8.7), (33.3, 8.7), (33.3, 0)], 14, "gaine_noire").T(q(0)) + rev([(44.8, 0), (44.8, 7.4), (46.6, 7.4), (46.6, 0)], 12, "acier_usine").T(q(0)) + rev([(-14, 0), (-14, 6.2), (2.5, 6.2), (2.5, 0)], 12, "gaine_noire").T(q(0))
    P = [(cx, cy, d - 12), (cx, cy, d - 20), (cx + 2, cy - 3, d - 25), (cx + 7, cy - 6, d - 25), (cx + 11, cy - 8, d - 21), (x0 + 3, cy - 10, d - 15)]; p = p + FO.balaye(FO.souple([tuple(np.array(v) * K) for v in P], 5 * K), 5.0 * K, 8, "gaine_noire", True).T(MV[k])
    p = p + rev([(-5.5, 6.0), (-5.5, 7.3), (-2.5, 7.3), (-2.5, 6.0)], 12, "anodise_noir", ferme=True).T(q(0)); return p


def support(k):
    """attache du pivot : interne, equerre blanche a quatre boulons et fourche orientable (vraie piece) ; externe, etrier boulonne sur les quatre trous du rail"""
    sg = 1 if k == "I" else -1; p = Piece(); S = V.SUPPORT_I if k == "I" else V.SUPPORT_E; cx, cy = S["centre"]; a = S.get("incl", 0.0); Mk = lambda s, h, t, z=(0, 0, 1), x=None: loc(k, s, h, sg * t, (z[0], z[1], sg * z[2]), x)
    W = np.diag([1, 1, sg, 1.0]); R = W @ tra(cx * K, cy * K, 0) @ rot("Z", a); l, h = S["l"] / 2, S["h"] / 2; pl = lambda C, *o, **q: plaque(C, *o, **q)
    p = p + pl(coins([(-l, -h, 8), (l, -h, 8), (l, h, 8), (-l, h, 8)], 30), 7.06, 10.4, fin="train_blanc", ch=.7).T(MR[k] @ R)
    for i, (s, y) in enumerate(S["trous"]): p = p + hexa(8.0, 3.4, 1.6, "cadmium_jaune", 5.6).T(Mk(s, y, 10.3)) + ext([(3.5, 4.4), (5.0, 3.8), (8.0, 7.6), (6.4, 8.2)], .5, 1.0, fin="pion_raye").T(Mk(s, y, 10.3))
    if k == "I":
        p = p + blo([(-9.7, 10.2), (-9.7, 16.0), (-5.2, 25.4), (5.2, 25.4), (9.7, 16.0), (9.7, 10.2)], -8.6, 11.6, .8, "train_blanc", bas=.8).T(MR["I"] @ tra(cx * K, cy * K, 0) @ FO.repere((0, 0, 0), (0, 1, 0), (-1, 0, 0)))      # bossage demi-hexagonal, axe vertical
        F = coins([(-9.2, 386.4), (9.2, 386.4), (9.2, 409)], 15); dos = [(-9.2, 386.4), (9.2, 386.4)] + [(9.2 * math.cos(q * RAD), 409 + 9.2 * math.sin(q * RAD)) for q in range(0, 181, 22)]; dos = [(x + cx, y) for x, y in dos]
        for t0, t1 in ((7.3, 10.9), (24.3, 27.9)): p = p + blo(dos, t0, t1, .5, "cadmium_jaune", bas=.5).T(MR["I"])
        p = p + blo([(x + cx, y) for x, y in ((-9.2, 386.4), (9.2, 386.4), (9.2, 392.5), (-9.2, 392.5))], 10.5, 24.7, .1, "cadmium_jaune").T(MR["I"]) + rev([(-1.6, 0), (-1.6, 9.0), (1.2, 9.0), (1.2, 0)], 18, "cadmium_jaune").T(loc("I", cx, 366.0, 17.5, (0, -1, 0))) + crenele(14.0, 6.6, 4.6, "acier_nu", True, False).T(loc("I", cx, 364.9, 17.5, (0, -1, 0), (1, 0, .3)))
    else:
        m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere((x * K, y * K, z * K), Z, X); p = p + blo([(-19, 10.2), (-12.4, 10.2), (-12.4, 24.2), (11, 24.2), (11, 27.8), (-16, 27.8), (-19, 24.8)], -9.5, 9.5, .6, "train_blanc", bas=.6).T(MV[k] @ FO.repere((0, 0, 0), (0, -1, 0), (1, 0, 0)))      # etrier : ame devant le pivot, joue du dehors
    q = G.RAILS[k].sht(G.pivot(G.RAILS[k])); p = p + rev([(4.6 if k == "I" else 9.9, 0), (4.6 if k == "I" else 9.9, 6.4), (7.4 if k == "I" else 11.2, 6.4), (7.4 if k == "I" else 11.2, 4.6), (28.0, 4.6), (28.0, 0)], 14, "acier_usine").T(Mk(q[0], q[1], 0)) + crenele(13.0, 6.2, 4.4, "acier_usine").T(Mk(q[0], q[1], 27.7, x=(.6, .8, 0)))
    return p


def vis(k):
    """vis a filet reel (pas a gauche dans l'espace : l'ecrou s'eloigne quand l'arbre tourne) et butee de bout, argentee, percee en croix"""
    D = V.VERIN[k]; r = D["r_vis"]; q = G.RAILS[k]; e = V.ECR[k]; s0, h0, t0 = q.sht(G.pivot(q)); M = loc(k, s0, h0, t0, (e[0] - s0, e[1] - h0, 0), (0, 0, 1)); a, b = D["bout"]; x0, x1 = D["fil"]
    p = filet(r, .95 if k == "I" else .72, G.PAS_VIS[k], x0, x1, 12 if k == "I" else 10, "vis_noire").T(M); R = r + (.9 if k == "I" else 1.6); C = [polaire(R, w) for w in (-52, -26, 0, 26, 52)]; C = C + [(-x, y) for x, y in C][::-1]
    p = p + rev([(a, 0), (a, R + .5), (a + 1, R + .9), (a + 4.4, R + .9), (a + 5, R), (a + 6, R), (a + 6, 0)], 18, "acier_usine").T(M) + blo(coins([(*c, 0) for c in C]), a + 5.6, b, .9, "acier_usine").T(M)
    for s in (1, -1): p = p + rev([(R - .6, 0), (R - .6, 1.9), (R + .06, 1.9), (R + .06, 0)], 10, "fond_vis").T(M @ FO.repere((0, 0, (b - 3.6) * K), (s, 0, 0)))
    return p


def ecrou(k):
    """ecrou a tourillons : nez cylindrique, corps noir a coins abattus, deux plaquettes d'acier a quatre vis fendues, bague crenelee"""
    I = k == "I"; c = 13.0 if I else 11.0; n0, rn, x1, r1 = (-25.5, 9.4, 17.0, 9.3) if I else (-16.0, 8.2, 13.6, 8.2); m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere(((x + L0[k]) * K, y * K, z * K), Z, X)
    p = blo(coins([(-c, -c + 3.4), (-c + 3.4, -c), (c - 3.4, -c), (c, -c + 3.4), (c, c - 3.4), (c - 3.4, c), (-c + 3.4, c), (-c, c - 3.4)]), ZV - 9.2, ZV + 9.2, .9, NOIR, bas=.9).T(m(0, 0, 0))
    p = p + rev([(n0, 0), (n0, rn - .7), (n0 + .7, rn), (-c - 2.5, rn), (-c - 1.5, 9.4 if I else rn + .8), (-c + .5, 9.4 if I else rn + .8), (-c + .5, 0)], 20, NOIR).T(m(0, 0, ZV, *FX)) + roue(r1 - 1.0, r1, 10, c - .5, x1, "acier_usine", .55).T(m(0, 0, ZV, *FX))
    for z, Z in ((ZV + 9.0, 1), (ZV - 9.0, -1)): p = p + rev([(-.5, 0), (-.5, 6.4), (.75, 6.4), (.75, 4.55), (4.2 if Z > 0 else 8.6, 4.55), (4.6 if Z > 0 else 9.0, 4.1), (4.6 if Z > 0 else 9.0, 0)], 16, "bronze").T(m(0, 0, z, (0, 0, Z)))      # tourillons, rondelles
    for s in (1, -1):
        F = ((0, s, 0), (1, 0, 0)); b = c - 3.9; p = p + blo(coins([(-b, -7.6, 1.6), (b, -7.6, 1.6), (b, 7.6, 1.6), (-b, 7.6, 1.6)], 46), -.4, 1.3, .35, "acier_usine").T(m(0, s * c, ZV, *F))
        for i, (x, z) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): p = p + fente(2.7, .75, "inox", (20, 95, 60, 140)[i], .9, 5).T(m(x * (b - 3.3), s * (c + 1.3), ZV + z * 4.4, *F))
    return p


def arbre(k):
    """arbre d'entree cannele : traversant sur le verin interne, d'un seul cote sur l'externe"""
    m = lambda z, Z=1: MV[k] @ FO.repere((AX[0] * K, AX[1] * K, z * K), (0, 0, Z)); bout = lambda z, Z: rev([(-.6, 0), (-.6, 5.6), (5.2, 5.6), (5.2, 0)], 12, "acier_usine").T(m(z, Z)) + roue(5.9, 7.0, 10, 4.8, 15.0, "acier_usine", .42).T(m(z, Z)); return bout(53.6, 1) + (bout(-30.6, -1) if k == "I" else Piece())


# ================================================================== transmission
CR = "acier_usine"
def _joint(z, sens, boulon=True, n=14):
    """accouplement : manchon cannele perce en croix avec son boulon, soufflet de caoutchouc du cardan, collier ; z = debut du manchon, sens = vers le tube"""
    S = np.diag([1, 1, sens, 1.0]); S[2, 3] = z * K; p = rev([(0, 6.0), (0, 9.8), (.8, 10.6), (22, 10.6), (22, 0)], n, CR).T(S @ tra(0, 0, 0)) if False else rev([(0, 0), (0, 9.8), (.8, 10.6), (23, 10.6), (23, 0)], n, CR).T(S)
    p = p + rev([(20, 0), (20, 12.6), (24, 16.6), (27.5, 17.4), (30, 15.6), (33, 16.8), (35.5, 15.0), (38.5, 15.6), (41, 13.6), (46, 12.2), (50, 11.6), (50, 0)], n, "joint_caoutchouc").T(S)
    if boulon: p = p + (hexa(8.0, 4.2, 0, "cadmium_jaune", 0).T(FO.repere((0, 10.0 * K, 0), (0, 1, 0))) + hexa(8.0, 3.4, 2.2, "cadmium_jaune", 0).T(FO.repere((0, -10.0 * K, 0), (0, -1, 0)))).T(tra(0, 0, (z + sens * 10) * K))
    return p


B_DEB = [0, 38.8, 24, 24, 24]; B_FIN = [150, 24, 24, 24, 38.8]                       # debut et fin des manchons depuis les points nominaux (mm)
def bielle(i):
    """tube d'aluminium, un joint a soufflet a chaque bout, bouts d'arbre des paliers"""
    a, b = map(np.array, G.BIELLES[i]); l = float(np.linalg.norm(b - a)) * 25.4; M = FO.repere(tuple(a), tuple(b - a), (0, 1, 0)); r = G.R_BIELLE * 25.4; z0, z1 = B_DEB[i], l - B_FIN[i]
    p = _joint(z0, 1) + _joint(z1, -1) + rev([(z0 + 46, 0), (z0 + 46, r), (z1 - 46, r), (z1 - 46, 0)], 18, "bielle_alu")
    for z, s, ok in ((z0, 1, i in (2, 3, 4)), (z1, -1, i in (1, 2, 3))):
        if ok: p = p + rev([(-8.5, 0), (-8.5, 5.6), (1.0, 5.6), (1.0, 0)], 12, CR).T(np.diag([1, 1, s, 1.0]) @ tra(0, 0, 0) if s > 0 and False else _z(z, s))
    return p.T(M)


def _z(z, s): S = np.diag([1, 1, s, 1.0]); S[2, 3] = z * K; return S


def _axe(j):
    """repere d'un palier : Z le long de la bielle, X vers l'arriere, Y vers le haut"""
    a, b = G.BIELLES[j + 1 if j < 3 else 4]; x = G.FERRURES_LOGEMENT[j]; P = G.ligne_bielles(x); return FO.repere(tuple(P), tuple(np.array(b) - a), (0, 0, -1.0))


def palier(j):
    """palier AVIAC : corps noir a deux bossages, bride en deux coquilles a filet clair, chapeaux, deux vis six pans"""
    M = _axe(j); C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 30); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 30)
    p = blo(C, -14, 7.6, 1.0, NOIR, bas=1.0) + blo(B, 7.2, 11.4, .4, NOIR, bas=.7) + ext(FO.rentre(C, -1.8), 11.2, 12.0, fin="caoutchouc_noir") + blo(B, 11.8, 16.0, .7, NOIR, bas=.4) + rev([(-16.6, 0), (-16.6, 13.6), (-15.8, 14.8), (-13.6, 14.8), (-13.6, 0)], 18, NOIR) + rev([(15.6, 0), (15.6, 14.6), (19.6, 14.6), (19.6, 0)], 18, NOIR)
    for s in (-1, 1): p = p + hexa(8.0, 4.0, 0, "cadmium_jaune", 5.4).T(FO.repere((s * 13.5 * K, 15.5 * K, -13.8 * K), (0, 0, -1)))
    return p.T(M)


def ferrure(j):
    """petite nervure blanche visible dans l'encoche du panneau : ame percee, corniere du bord arriere a deux vis six pans, pied sur le longeron, plaque du palier"""
    x = G.FERRURES_LOGEMENT[j]; M = _axe(j); N = np.linalg.inv(M); P = G.ligne_bielles(x); e = float(G.y_haut(x, P[2]) - G.y_bas(x, P[2])); f = e / 6.8; av = -(float(G.LONGERON_AR(x)) - P[2]) * 25.4 + .6; hb = lambda X: (float(G.y_haut(x, P[2] - X * K)) - .22 * e - P[1]) * 25.4 - 4; ar = 34 * f + 2
    C = [(av, -46 * f), (av + 26, -46 * f), (ar - 4, -26 * f), (ar, -20 * f), (ar, hb(ar)), (av, hb(av))]; F = coins([(av + 14, -30 * f, 9), (-26, -30 * f, 9), (-26, hb(-26) - 13, 9), (av + 14, hb(av) - 13, 9)], 30) if j < 3 else coins([(av + 14, -28 * f, 9), (ar - 15, -16 * f, 9), (ar - 15, hb(ar) - 13, 9), (av + 14, hb(av) - 13, 9)], 30)
    p = plaque(coins([(*c, 6) for c in C], 30), 16.3, 18.4, [(F, None)] + ([(rond(0, 0, 16.4, 20), None), (rond(6, 30 * f + 2, 5.0, 12), None)] if j < 3 else []), fin="aile_int_blanc", ch=.4)
    y0, y1 = -19 * f, hb(ar) - 1; p = p + blo(coins([(18.2, y0, 0), (35, y0, 5), (35, y1, 5), (18.2, y1, 0)], 30), ar - 2.0, ar, .4, "aile_int_blanc", bas=.4).T(FO.repere((0, 0, 0), (1, 0, 0), (0, 0, 1)) @ np.diag([1, -1, 1, 1.0]) if False else _yz())
    for y in (y1 - 10, y1 - 10 - 34 * f): p = p + hexa(9.5, 4.6, 0, "visserie", 6.4).T(FO.repere((ar * K, y * K, 27.5 * K), (1, 0, 0)))
    z0, z1 = -44 * f, hb(av) - 2; p = p + blo([(18.2, z0), (36, z0), (36, z1), (18.2, z1)], av - .3, av + 2.0, .4, "aile_int_blanc").T(_yz())
    for y in (z0 + 14, z1 - 14): p = p + hexa(9.5, 4.6, 0, "visserie", 6.4).T(FO.repere(((av + 2) * K, y * K, 27.5 * K), (1, 0, 0)))
    return p.T(M)


def _yz(): return np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # contour (z, y) extrude le long de X (retourne les faces : determinant negatif)


def sortie():
    """boitier rond a bride sur la paroi du fuselage, d'ou sort la commande"""
    a, b = map(np.array, G.BIELLES[0]); M = FO.repere(tuple(G.SORTIE_FUSELAGE), tuple(b - a), (0, 1, 0)); p = rev([(-14, 0), (-14, 17), (-12.5, 19), (4, 19), (4, 24.5), (14.5, 24.5), (17.5, 21.5), (20, 13.6), (26, 12.6), (27, 11.6), (27, 0)], 26, NOIR)
    for q in range(0, 360, 60): p = p + hexa(5.5, 2.4, 0, "visserie", 0).T(FO.repere((21.3 * math.cos(q * RAD) * K, 21.3 * math.sin(q * RAD) * K, 14.0 * K), (0, 0, 1)))
    return p.T(M)


def accouplement():
    """court bout d'arbre cannele entre la sortie du fuselage et le verin interne"""
    a, b = map(np.array, G.BIELLES[0]); M = FO.repere(tuple(b), tuple(b - a), (0, 1, 0)); return (rev([(-59, 0), (-59, 6.6), (-54, 6.6), (-54, 0)], 14, CR) + rev([(-55.5, 0), (-55.5, 9.6), (-54.6, 10.4), (-36, 10.4), (-35.2, 9.6), (-35.2, 0)], 16, CR) + hexa(8.0, 4.0, 0, "cadmium_jaune").T(FO.repere((0, 9.8 * K, -44 * K), (0, 1, 0))) + hexa(8.0, 3.2, 2.0, "cadmium_jaune").T(FO.repere((0, -9.8 * K, -44 * K), (0, -1, 0)))).T(M)


def moteur():
    """moteur AVIAC 6157-1 sous le plancher (figure 7.2.4) : carter, moteur cylindrique, boite des contacts, deux sorties, pattes, connecteur"""
    x, y, a = G.MOTEUR_VOLET; b = lambda X, Y, Z, fin, c=.06: boite((x + X[0], x + X[1]), (y + Y[0], y + Y[1]), (a + Z[0], a + Z[1]), fin, c); p = b((-1.9, 1.9), (-1.7, 1.9), (-1.6, 1.6), "gris_boitier") + b((-1.7, 1.7), (-1.5, 1.2), (-4.4, -1.55), "gris_boitier") + b((-1.2, 1.2), (-1.6, .5), (1.55, 3.2), NOIR) + b((-2.0, 2.0), (1.85, 2.0), (-1.7, 1.7), "gris_boitier", .03)
    p = p + rev([(0, 0), (0, 29), (2, 31), (86, 31), (90, 28), (104, 26), (106, 24), (106, 0)], 24, NOIR).T(FO.repere((x, y + .9, a + 1.5), (0, 0, 1)))
    for s in (-1, 1): p = p + rev([(0, 0), (0, 19), (4, 19), (4, 9), (42, 9), (42, 0)], 18, CR).T(FO.repere((x + s * 1.85, y, a), (s, 0, 0))) + b((s * 1.5 - .5, s * 1.5 + .5), (-1.95, -1.65), (-2.2, -1.2), "gris_boitier", .03) + hexa(11, 6, 0, "visserie", 8).T(FO.repere((x + s * 1.5, y - 1.66, a - 1.4), (0, 1, 0)))
    return p + rev([(0, 0), (0, 10), (14, 10), (14, 12), (26, 12), (26, 0)], 14, "anodise_noir").T(FO.repere((x + 1.15, y - .5, a + 2.4), (1, 0, 0)))
