# ================================================================== 7. PHARE D'ATTERRISSAGE ET DE ROULAGE Whelen 71674 (cotes relevees au mm sur la vue de face)
# repere du bloc : X vers le bout d'aile, Y vers le haut, Z vers l'avant, origine au centre de la face avant. Place [M] : six vis dans N2PD (1,5 px) et bords du cadre dans F-HAHF, cameras ajustees ensemble
C_PHARE, LACET, SITE, ROULIS = np.array([238.073, 3.910, -137.254]), 1.92 * RAD, -1.05 * RAD, 7.39 * RAD


def rep_phare():
    n = np.array([-math.sin(LACET) * math.cos(SITE), math.sin(SITE), math.cos(LACET) * math.cos(SITE)]); x = np.cross([0, 1.0, 0], n); x /= np.linalg.norm(x); y = np.cross(n, x); c, s = math.cos(ROULIS), math.sin(ROULIS); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x * c + y * s, y * c - x * s, n, C_PHARE; return M


M_PHARE = rep_phare(); mmf = lambda x, y: ((x - 68.6) * MM, (41.25 - y) * MM)      # mm depuis le coin haut gauche de la face -> repere du bloc
FENETRES, VIS_PH, COL, RANG = [(4.1, 46.2), (49.7, 90.7), (93.6, 134.3)], (24.0, 69.0, 113.0), (13.6, 34.6, 58.9, 79.5, 102.7, 123.0), (19.4, 40.4, 60.8)
FOND_PH = -5.0 * MM


def fenetre_phare(k):
    """contour d'une fenetre : coins arrondis, encoche demi-ronde autour de la vis du haut et de celle du bas"""
    x0, x1 = FENETRES[k]; xv = VIS_PH[k]; P = []; lobe = [(-7.6, .04), (-6.4, .9), (-5.4, 2.9), (-3.0, 4.9), (0, 5.6), (3.0, 4.9), (5.4, 2.9), (6.4, .9), (7.6, .04)]
    for cx, cy, a in ((x0 + 3.5, 10.0, 180), (x1 - 3.5, 10.0, 270), (x1 - 3.5, 72.9, 0), (x0 + 3.5, 72.9, 90)):
        P += [(cx + 3.5 * math.cos((a + t) * RAD), cy + 3.5 * math.sin((a + t) * RAD)) for t in (0, 45, 90)]
        if a == 180: P += [(xv + e, 6.5 + h) for e, h in lobe]
        if a == 0: P += [(xv - e, 76.4 - h) for e, h in lobe]
    return [mmf(*p) for p in P]


def phare_boitier():
    f = "jante_argent"; avant = bloc(rect(137.2 * MM, 82.5 * MM, 8 * MM, pas=30), -9 * MM, 0, .022, "cadre_porte_gris", trous=[fenetre_phare(k) for k in range(3)]); k = [i for i, a in enumerate(avant.f) if not all(avant.v[j, 2] < -8.9 * MM for j in a)]; avant.f, avant.uv, avant.m = [avant.f[i] for i in k], [avant.uv[i] for i in k], [avant.m[i] for i in k]; avant = propre(avant)      # dos du cadre noye dans le boitier : retire
    p = avant + bloc(rect(131 * MM, 76.5 * MM, 7 * MM, pas=45), -33 * MM, -8.2 * MM, 0, f) + bloc(rect(62 * MM, 60 * MM, 5 * MM, pas=90), -55.6 * MM, -32.4 * MM, .03, f)
    return p.T(M_PHARE)


def phare_optique():
    """fonds des trois fenetres, dix-huit lentilles moulees a cylindre central, stries de la fenetre du milieu"""
    p = Piece(); z = FOND_PH
    for k, (x0, x1) in enumerate(FENETRES):
        (a, b), (c, d) = mmf(x0 - 1.5, 78.5), mmf(x1 + 1.5, 4.4); q = Piece().ajoute([(a, b, z), (c, b, z), (c, d, z), (a, d, z)], [(0, 1, 2, 3)], [[(a, b), (c, b), (c, d), (a, d)]], "phare_platine"); p = p + q
    f = ["lentille_phare", "joint_blanc", "gris_boitier", "phare_platine"]; cl = revolution([(-5.4 * MM, 9.9 * MM), (-1.8 * MM, 9.3 * MM), (-.45 * MM, 5.3 * MM), (-2.8 * MM, 3.9 * MM), (-3.0 * MM, 0)], 12, fins=f); mi = revolution([(-5.4 * MM, 9.9 * MM), (-2.8 * MM, 9.3 * MM), (-1.5 * MM, 5.3 * MM), (-3.4 * MM, 3.9 * MM), (-3.6 * MM, 0)], 12, fins=f)
    c = 2.0 * MM; puce = Piece().ajoute([(-c, -c, -3.35 * MM), (c, -c, -3.35 * MM), (c, c, -3.35 * MM), (-c, c, -3.35 * MM)], [(0, 1, 2, 3)], [[(-c, -c), (c, -c), (c, c), (-c, c)]], "led_jaune"); mi = mi + puce
    for l in (cl, mi): l.m = ["lentille_phare" if a == "joint_blanc" and k % 2 else a for k, a in enumerate(l.m)]      # optiques a facettes : une sur deux renvoie la lumiere
    for i, x in enumerate(COL):
        for y in RANG: p = p + (mi if i in (2, 3) else cl).T(tra(*mmf(x, y), 0))
    x0, x1 = FENETRES[1]; n = 20; pas = (x1 - x0) / n; yb, yh = mmf(0, 77.5)[1], mmf(0, 5.4)[1]
    for i in range(n):
        x = mmf(x0 + (i + .5) * pas, 0)[0]; w = .20 * MM; za, zb = -1.05 * MM, -.70 * MM; V = [(x - 2.2 * w, yb, za), (x, yb, zb), (x + 2.2 * w, yb, za), (x - 2.2 * w, yh, za), (x, yh, zb), (x + 2.2 * w, yh, za)]; F = [(0, 1, 4, 3), (1, 2, 5, 4)]; p.ajoute(V, F, [[(V[j][0] + 20 + i, V[j][1]) for j in f] for f in F], "lentille_phare")
    p.sens = True; return p.T(M_PHARE)


def garde(p): p.sens = True; return p


def phare_vis(): return garde(T.seme(tete(.27, "visserie", .012, 10), [M_PHARE @ tra(*mmf(x, y), 0) @ rot("Z", a) for x, y, a in ((24, 5.6, 20), (69, 5.6, 65), (113, 5.6, 40), (24, 77.5, 10), (69, 77.5, 50), (113, 77.5, 80))]))
def pastille(r, n, fin, z=0.0): return disque(r, n, fin, z)


def lumiere_phare(cols, r, fin, z): return garde(somme([pastille(r * MM, 8, fin, z * MM).T(M_PHARE @ tra(*mmf(COL[i], y), 0)) for i in cols for y in RANG]))


# ================================================================== 8. FEU DE POSITION ET A ECLATS Whelen 71170 (plan cote du constructeur)
# repere du bloc : X vers l'arriere depuis le bord avant du socle, Y largeur (vers le haut), Z hauteur (vers le bout d'aile) ; socle pose sur la face exterieure de la cloison
def rep_nav():
    M = np.eye(4); M[:3, :3], M[:3, 3] = R_FEU, O_FEU; return M


M_NAV = rep_nav(); TH = math.atan2(1.85 - .21, .44)      # inclinaison de la carte avant : 75 deg
M_INC = np.eye(4); M_INC[:3, 0], M_INC[:3, 1], M_INC[:3, 2], M_INC[:3, 3] = (0, -1, 0), (math.cos(TH), 0, math.sin(TH)), (-math.sin(TH), 0, math.cos(TH)), (1.0, 0, .21)      # X = largeur, Y = le long de la carte, Z = normale
M_INC[:3, 0] = np.cross(M_INC[:3, 1], M_INC[:3, 2])
POSITION = [(.185, .648), (.185, .324), (.36, 0), (.185, -.324), (.185, -.648)]      # rangs corriges sur les photos (au plus .06 in du plan)
ECLATS_INC = [(.735, z) for z in (-.648, -.324, 0, .324, .648)] + [(1.15, z) for z in (-.486, -.162, .162, .486)] + [(1.54, z) for z in (-.324, 0, .324)]
ECLATS_DESSUS = [(x, z) for x in (1.90, 2.25, 2.60, 2.95) for z in (-.324, 0, .324)]; RECO = [(3.28, (i - 2.5) * .152) for i in range(6)]      # rangee avancee de .16 in par rapport au plan [M] N2PD .22 in, F-HAHF .12 in
PLOTS = [(.10, -.15), (.485, .70), (.485, .485), (.485, .27), (.485, -.30), (.485, -.51), (.485, -.73), (1.445, .58), (1.445, -.57)]; EP_C, H_DES = .05, 1.86      # petits composants ronds de la carte avant [M] N2PD


def reperes_diodes(genre):
    if genre == "position": return [M_NAV @ M_INC @ tra(z * M_INC[1, 0], s, EP_C) for s, z in POSITION] + [M_NAV @ tra(.55, 0, .19)]
    if genre == "eclat": return [M_NAV @ M_INC @ tra(z * M_INC[1, 0], s, EP_C) for s, z in ECLATS_INC] + [M_NAV @ tra(x, z, H_DES + EP_C) for x, z in ECLATS_DESSUS]
    return [M_NAV @ tra(x, z, H_DES + EP_C) for x, z in RECO]


def diode(fin_puce="led_jaune"):
    """support carre (presque jointif avec ses voisins), dome clair a huit pans, puce"""
    a, h = .150, .03; V = [(-a, -a, 0), (a, -a, 0), (a, a, 0), (-a, a, 0), (-a, -a, h), (a, -a, h), (a, a, h), (-a, a, h)]; F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; p = Piece().ajoute(V, F, [[(V[i][0] + (0 if k == 0 else k), V[i][1] if k == 0 else V[i][2]) for i in f] for k, f in enumerate(F)], ["gris_boitier"] + ["noir_brillant"] * 4)
    p = p + revolution([(h, .112), (h + .034, .088), (h + .040, 0)], 8, fins=["lentille_phare", "gris_boitier"]); c = .036; z = h + .044; return p.ajoute([(-c, -c, z), (c, -c, z), (c, c, z), (-c, c, z)], [(0, 1, 2, 3)], [[(-c, -c), (c, -c), (c, c), (-c, c)]], fin_puce)


H_SOC = .215      # face du socle au-dessus du plan de la cloison [M] : triangulee sur les deux vis (x .63, z .22) ; sur le plan du constructeur elle est a .43, le bas du socle est donc encastre dans la cloison
def nav_corps():
    f = "jante_argent"; n = 10; D = [(.885 - .80 * math.cos(t), .87 * math.sin(t)) for t in lin(-math.pi / 2, math.pi / 2, n + 1)] + [(1.30, .87), (1.30, -.87)]
    p = bloc(D, -.02, H_SOC, .02, f, trous=[rect(.74, .47, .03, .49, 0, 90)])
    N = []      # corps moule : pris entre le socle et la carte du dessus, flancs rentrants, dos incline de 20 deg
    for h, x0, x1, w in ((-.02, 1.04, 2.82, .87), (.38, 1.045, 3.24, .87), (1.0, 1.21, 3.45, .80), (1.55, 1.355, 3.62, .64), (1.86, 1.44, 3.66, .55)): r = .30 * w / .87; N.append([(x0, -w, h)] + [(x1 - r + r * math.cos(t * RAD), -w + r + r * math.sin(t * RAD), h) for t in (-90, -45, 0)] + [(x1 - r + r * math.cos(t * RAD), w - r + r * math.sin(t * RAD), h) for t in (0, 45, 90)] + [(x0, w, h)])
    N = np.array(N); k, m = N.shape[:2]; V = N.reshape(-1, 3); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k - 1) for j in range(m)]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([N[1], N[1][:1]]), axis=0), axis=1))]; UV = [[(L[j], N[i, 0, 2]), (L[j + 1], N[i, 0, 2]), (L[j + 1], N[i + 1, 0, 2]), (L[j], N[i + 1, 0, 2])] for i in range(k - 1) for j in range(m)]
    F += [tuple((k - 1) * m + j for j in range(m)), tuple(range(m))[::-1]]; UV += [[(x + 12, y) for x, y, _ in N[-1]], [(-x + 24, y) for x, y, _ in N[0][::-1]]]; p = p + Piece().ajoute(V, F, UV, "jante_argent")
    # patte arriere, inclinee de 20 deg, coins arrondis
    s, c = math.sin(20 * RAD), math.cos(20 * RAD); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 1, 0), (s, 0, c), (c, 0, -s), (3.72, 0, 2.00); M[:3, 0] = np.cross(M[:3, 1], M[:3, 2]); w = .545; q = bloc(adouci([(-w, -.62), (w, -.62), (w, .353), (-w, .353)], [.01, .01, .17, .17], 45), -.07, .07, .012, "jante_argent", bas=.012)
    return (p + q.T(M)).T(M_NAV), M_NAV @ M


def nav_cartes():
    C = [(-.83, -.03), (.83, -.03), (.83, .93), (.79, 1.18), (.69, 1.42), (.52, 1.66), (-.52, 1.66), (-.69, 1.42), (-.79, 1.18), (-.83, .93)]; p = extrusion(C, .0, EP_C, fin="pcb_noir").T(M_INC) + boite((1.44, 3.58), (-.545, .545), (H_DES - .03, H_DES + EP_C), "pcb_noir") + boite((.13, .84), (-.225, .225), (.0, .17), "pcb_noir")
    for y in (-.05, .05): p = p + boite((.80, .96), (y - .038, y + .038), (.16, .235), "composite_blanc")      # petites broches de la carte avant
    for x, y in ((1.57, .43), (1.57, -.43), (3.12, .43), (3.12, -.43)): p = p + revolution([(H_DES + .03, .055), (H_DES + .12, .055), (H_DES + .12, 0)], 6, "visserie").T(tra(x, y, 0))
    for s, z in PLOTS: p = p + disque(.062, 6, "visserie", EP_C + .012).T(M_INC @ tra(z * M_INC[1, 0], s, 0))
    return p.T(M_NAV)


def nav_diodes():
    d = diode(); p = somme([d.T(M) for M in reperes_diodes("position") + reperes_diodes("eclat")]); c = .052
    for M in reperes_diodes("reconnaissance"): p = p + boite((-c, c), (-c, c), (-.01, .035), "cuivre").T(M)
    return garde(p)


def nav_vis(M_PATTE): return garde(T.seme(tete(.279, "visserie", .012, 10), [M_NAV @ tra(.63, s * .485, H_SOC) @ rot("Z", 35 * s) for s in (-1, 1)] + [M_PATTE @ tra(0, .06, -.07) @ rot("Y", 180)]))
def gaine_nav(): return balaye([(M_NAV @ np.array([*q, 1.0]))[:3] for q in ((3.30, 0, 1.10), (3.62, 0, 1.12), (3.76, 0, .92), (3.80, 0, .55), (3.80, 0, -.02))], .12, 7, "gaine_noire", bouts=False)
def lumiere_nav(genre, r, n, fin, z): return garde(somme([pastille(r, n, fin, z).T(M) for M in reperes_diodes(genre)]))


# ================================================================== 9. MECHES, NERVURE DE FERMETURE
L_MECHE = 165 * MM; Q_MECHE = (float(q_sommet(1.0)) - .72, 253.0)      # le long du bord de fuite [M] : meche du haut a .5 in du coin sur N2PD, .64 sur F-HAHF, 1,0 sur F-HEGM ; meche basse levee dans F-HAHF (EB237651, camera calee)


def selle(q0, dq, av, e, fin):
    """socle d'une meche : enveloppe le bord de fuite sur la hauteur dq (liste d'ecarts) et l'avancee av (une par section)"""
    R = []
    for d, w in zip(dq, av):
        q = np.full(1, q0 + d); su, sl = (float(x[0]) for x in S._long(q)); f = lambda v, h: pt(q, np.array([v]), h)[0]; A, B = f(-su, 0.0), f(sl, 0.0); r = A - f(-su + .3, 0.0); r = r / np.linalg.norm(r) * .075
        R.append([f(-su + w, .002), f(-su + w - .03, e), f(-su + .02, e), A + r + (A - B) * .12, B + r + (B - A) * .12, f(sl - .02, e), f(sl - w + .03, e), f(sl - w, .002)])
    R = np.array(R); c = R.mean((0, 1)); m = R.mean(1, keepdims=True); p = nappe(R, fin, (R - m)[:-1, :-1] + (R - m)[1:, 1:])
    for i, s in ((0, -1), (len(R) - 1, 1)):
        P = R[i]; n = (R[-1] - R[0]).mean(0) * s; g = [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)]; g = [t if np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]) @ n > 0 else t[::-1] for t in g]; p = p + Piece().ajoute(P, g, [[(40 * s + P[k][2], P[k][1] + P[k][0]) for k in t] for t in g], fin)
    return garde(p)


def dir_meche(q0): return np.array([.03, -.07, -1.0]) / np.linalg.norm([.03, -.07, -1.0])      # vers l'arriere, a peine tombante [M] 0 a 10 deg selon les avions
def pied_meche(q0): q = np.full(1, q0); su, sl = S._long(q); return (pt(q, -su)[0] + pt(q, sl)[0]) / 2


def meches():
    P = [(0, 0), (0, .115), (.34, .105), (.34, .082), (1.55, .072), (1.62, .040), (L_MECHE - .80, .034), (L_MECHE - .80, .046), (L_MECHE - .30, .046), (L_MECHE - .30, .036), (L_MECHE, .030), (L_MECHE, 0)]; f = ["alu_brut"] * 3 + ["gaine_noire"] * 2 + ["meche_noire"] * 1 + ["jaune_vif"] * 3 + ["meche_noire"] * 2
    return somme([revolution(P, 7, fins=f).T(repere(pied_meche(q) + .05 * dir_meche(q), dir_meche(q))) for q in Q_MECHE])


def vis_meches():
    R = []
    for q0, dq, av in ((Q_MECHE[0], .42, .52), (Q_MECHE[1], .46, .42)):
        for s in (-1, 1):
            q = q0 + s * dq; su, sl = S._long(np.array([q])); R += [T.reperes(BOUT, np.array([[-q, float(sl[0]) - av]]), .040)[0]]
    return garde(T.seme(tete(.17, "vis_peinte", .012, 8), R))


def nervure():
    """nervure blanche au plan du joint, du longeron arriere au bord de fuite ; echancrure bordee par ou passent le guignol de l'aileron et la tresse, et derriere elle un logement ferme qui contient sans les toucher le bras de charniere, le guignol et la bielle poussante du module gauchissement (encombrements mesures, aileron de -20 a +15 deg)"""
    a = np.r_[lin(G.LONGERON_AR(240.0) - .15, -162.8, 4), lin(-162.8, -167.8, 5)[1:], lin(-167.8, -175.6, 6)[1:], -176.6, -177.60]; xh, xb = G.x_bout("saumon", a, "h"), G.x_bout("saumon", a, "b"); yh, yb = G.y_haut(xh, a), G.y_bas(xb, a); of = np.minimum(.035, .18 * (yh - yb)); yh, yb = yh - of, yb + of; O, n = G.plan_bout("saumon"); n = np.asarray(n, float) / np.linalg.norm(n); O = np.asarray(O, float); e = .040
    X = np.cross(n, [0, 1.0, 0]); X /= np.linalg.norm(X); Y = np.cross(n, X); Y = Y if Y[1] > 0 else -Y; X = np.cross(Y, n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, n, O + e * n; I = np.linalg.inv(M); loc = lambda x, y, aa: (np.stack([x, y, aa, np.ones(np.shape(aa))], -1) @ I.T)[..., :2]
    H, B = loc(G.x_plan("saumon", yh, a), yh, a), loc(G.x_plan("saumon", yb, a), yb, a); fb = lambda x: float(np.interp(x, B[:, 0], B[:, 1])); fh = lambda x: float(np.interp(x, H[:, 0], H[:, 1])); X0, X1, YN = -5.15, -.04, 10.24
    def u(g, r):                                       # echancrure elargie de g : du bas arriere au bas avant
        x0, x1, y = X0 - g, X1 + g, YN + g; t = np.radians([0, 30, 60, 90]); return [(x1, fb(x1))] + [(x1 - r + r * math.cos(k), y - r + r * math.sin(k)) for k in t] + [(x0 + r - r * math.sin(k), y - r + r * math.cos(k)) for k in t] + [(x0, fb(x0))]
    xs = -7.40; H = np.concatenate([[(H[0, 0], 11.78), (xs, 11.78), (xs, fh(xs))], H[H[:, 0] > xs + .05]]); C = [tuple(x) for x in np.concatenate([H, B[B[:, 0] > X1 + .05][::-1], u(0, .22), B[B[:, 0] < X0 - .05][::-1]])]      # coin avant haut degage : la semelle du longeron y aboutit
    p = extrusion(C, 0, .05, [], "aile_int_blanc") + extrusion(u(.17, .32) + u(.012, .225)[::-1], -.034, -.002, [], "aile_int_blanc")
    def fond(x, z):                                    # ordonnee locale juste au-dessus de la face interieure de la peau d'intrados
        y = 8.4
        for _ in range(3): P = O + x * X + y * Y + (z + e) * n; y += float(np.ravel(G.y_bas(P[0], np.array([P[2]])))[0]) + .055 - P[1]
        return y
    xl = lin(-.02, -8.28, 7); haut = [(-8.28, 11.12), (-5.5, 11.12), (-3.2, 10.32), (-.02, 10.32)]; V, F, U = [], [], []; k = len(xl) + len(haut)
    for z in (.045, 2.02): V += [(x, fond(x, z), z) for x in xl] + [(x, y, z) for x, y in haut]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.array(V[:k] + V[:1])[:, :2], axis=0), axis=1))]
    for j in range(k):
        i = (j + 1) % k
        if j != len(xl) - 1: F.append((j, i, k + i, k + j)); U.append([(L[j], 0), (L[j + 1], 0), (L[j + 1], 2), (L[j], 2)])      # l'avant reste ouvert : bielle et pied du bras y passent
    F.append(tuple(k + j for j in range(k))); U.append([(30 + V[j][0], V[j][1]) for j in range(k)]); q = Piece().ajoute(np.array(V, float), F, U, "aile_int_blanc"); c = np.array(V).mean(0); q = tourne(q, c)
    r = Piece().ajoute(np.array([(-17.0, 8.75, .3), (-17.0, 8.75, 2.7), (-17.0, 12.9, 2.7), (-17.0, 12.9, .3)]), [(0, 1, 2, 3)], [[(40, 0), (42.4, 0), (42.4, 4), (40, 4)]], NOIR); return garde((p + q + tourne(r, np.array([0, 10.0, 1.5]))).T(M))      # le voile noir, devant le renvoi, bouche la vue vers l'avant


def tourne(p, c):
    """faces tournees vers le point c (interieur d'un logement)"""
    for i, f in enumerate(p.f):
        P = p.v[list(f)]; Q = np.roll(P, -1, 0)
        if np.cross(P, Q).sum(0) @ (np.asarray(c, float) - P.mean(0)) < 0: p.f[i] = f[::-1]; p.uv[i] = p.uv[i][::-1]
    return p


# ================================================================== 10. MARQUAGES, TRAITS PEINTS, FEUX
def pose_logo(q, v, l, h, pente, face):
    """point de la peau, normale sortante et sens de lecture d'un marquage ; pente en degres au-dessus de l'horizontale, vers l'arriere ; face "e" exterieure (v > 0), "i" interieure (v < 0)"""
    P = pt(np.array([q]), np.array([v]))[0]; n = nm(np.array([q]), np.array([v]))[0]; r = np.array([0, 0, -1.0]) if face == "e" else np.array([0, 0, 1.0]); u = np.array([0, 1.0, 0]); s = math.cos(pente * RAD) * r + (math.sin(pente * RAD) if face == "e" else -math.sin(pente * RAD)) * u; s = s - (s @ n) * n; return P, n, s / np.linalg.norm(s)


LOGOS = dict(ext=(261.48, 3.89, 8.55, 40.1, "e"), int=(257.4, -9.2, 9.9, 27.0, "i"))      # centre (q, v) du mot TBM, longueur, pente [M] exterieur : leve sur F-HAHF (EB237651, camera calee) ; interieur : N2PD
def _decors():
    """TBM noir, et 960 rouge dessous, sous la fin du mot. L'etiquette du nombre est centree sur le mot et vide a gauche : sur l'aile droite, ou l'image est retournee pour rester lisible, 960 tombe encore sous la fin du mot, comme sur F-HEGM"""
    D = []
    for cle, (q, v, l, pente, face) in LOGOS.items():
        P, n, s = pose_logo(q, v, l, l * H_TBM, pente, face); h = np.cross(n, s); lib = "extérieure" if face == "e" else "intérieure"; r = "[M] F-HAHF" if face == "e" else "[M] N2PD, F-HAHF"
        D.append(dict(nom="logo_winglet_" + cle, sur="SAUMON_WINGLET", o=tuple(P), n=tuple(n), x=tuple(s), l=l, h=l * H_TBM, image="logo_winglet_tbm", libelle="Marquage TBM de la face %s du winglet" % lib, ref=r))
        D.append(dict(nom="logo_winglet_%s_960" % cle, sur="SAUMON_WINGLET", o=tuple(P + DX_960 * l * s - DY_960 * l * h), n=tuple(n), x=tuple(s), l=l * L_960, h=l * H_960, image="logo_winglet_960", libelle="Marquage 960 de la face %s du winglet" % lib, ref=r))
    return D


H_TBM, L_960, H_960, DX_960, DY_960 = .1182, 1.2205, .1182, 0.0, .1435      # fractions de la longueur du mot TBM, comme les toiles de dessins_aile_saumon.py [M] F-HAHF
DECORS = _decors()


def LIGNES():
    """trait fin de la bande rapportee du bord d'attaque du winglet, 20 mm derriere, sur les deux faces"""
    q = lin(246.5, 264.6, 13); return [dict(genre="joint", largeur=.03, P=[tuple(x) for x in pt(q, np.full(len(q), s * .79))]) for s in (-1, 1)]


def _feux():
    n = M_PHARE[:3, 2]; f = lambda x, y: (M_PHARE @ np.array([*mmf(x, y), .05, 1.0]))[:3]; R = lambda g: np.mean([M[:3, 3] for M in reperes_diodes(g)], 0); N = lambda g: norme(np.mean([M[:3, 2] for M in reperes_diodes(g)], 0))
    return [dict(nom="phare_g", genre="atterrissage", p=tuple(f(68.6, 41.25)), dir=tuple(n), piece="SAUMON_LUMIERE_PHARE"), dict(nom="roulage_g", genre="roulage", p=tuple(f(69.2, 41.25)), dir=tuple(n), piece="SAUMON_LUMIERE_ROULAGE"), dict(nom="nav_g", genre="nav", p=tuple(R("position")), dir=tuple(norme(N("position") + .9 * U_C)), piece="SAUMON_LUMIERE_NAV_ROUGE"),
            dict(nom="eclat_g", genre="eclat", p=tuple(R("eclat")), dir=tuple(N("eclat")), piece="SAUMON_LUMIERE_ECLAT"), dict(nom="reconnaissance_g", genre="reconnaissance", p=tuple(R("reconnaissance")), dir=tuple(U_C), piece="SAUMON_LUMIERE_RECONNAISSANCE")]


FEUX = _feux()
