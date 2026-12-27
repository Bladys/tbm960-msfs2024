def plan(boucles, z, fin, dec=0.0):
    """Face plane a trous dans le plan z ; la premiere boucle est le contour. Triangulation de Delaunay contrainte : aucun point du bord n'est saute."""
    plat = [tuple(q) for b in boucles for q in b]; E, k = [], 0
    for b in boucles: E += [(k + i, k + (i + 1) % len(b)) for i in range(len(b))]; k += len(b)
    v, _, F, orig, _, _ = delaunay_2d_cdt([Vector(q) for q in plat], E, [], 0, 1e-7); num = [o[0] if o else None for o in orig]; A = np.array(plat); a, b = A[[e[0] for e in E]], A[[e[1] for e in E]]; T = []
    for f in F:
        f = [num[i] for i in f]
        if None in f or len(set(f)) < 3: raise ValueError("contours croises dans plan() : z = %.3f" % z)
        c = A[f].mean(0); h = (a[:, 1] > c[1]) != (b[:, 1] > c[1]); x = a[h, 0] + (c[1] - a[h, 1]) * (b[h, 0] - a[h, 0]) / (b[h, 1] - a[h, 1])
        if np.count_nonzero(x > c[0]) % 2: T.append(tuple(f))
    return Piece().ajoute([(x, y, z) for x, y in plat], T, [[(plat[i][0] + dec, plat[i][1]) for i in f] for f in T], fin)


NB, NF, NT = 56, 36, 24                                   # segments : bande de roulement, flancs, talons et cavite


def profil_pneu():
    """Demi-section du pneu gonfle, rond : [(demi-largeur, rayon, segments)] du milieu de la bande a la pointe du talon, puis la cavite [E]"""
    P = []
    for m, e in RAINURES: P += [(m - e, r_bande(m - e), NB), (m - e + .035, r_bande(m) - CREUX, NB), (m + e - .035, r_bande(m) - CREUX, NB), (m + e, r_bande(m + e), NB)] + ([(1.08, r_bande(1.08), NB)] if m < 1 else [])
    P += [(w, r_bande(w), NB) for w in (2.05, 2.32)] + [(w_flanc(r), r, n) for r, n in ((8.10, NB), (7.82, NB), (7.60, NF))] + [(w_flanc(7.5) + .032, 7.50, NF)] + [(w_flanc(r), r, NF) for r in (7.40, 6.9, 6.3, 5.85, 5.4, 5.05)]      # cordon du flanc a 7,5 [P]
    return P, [(2.095, 4.72, NF), (2.11, 4.42, NT), (2.08, 4.15, NT), (1.25, 4.045, NT)], [(2.30, 6.4, NT), (1.90, 8.02, NT)]


def jante_int():
    N = 52; n0 = 24; H = 48; p = tournee([(ZS, 3.594), (-JEU / 2, 3.76), (-JEU / 2, 3.862), (-1.20, 3.85), (-1.60, 4.0), (-2.29, 4.025), (-2.39, 4.13), (-2.39, 4.45), (-2.465, 4.70), (-2.61, 4.845), (-2.78, 4.88), (-2.885, 4.88), (-2.93, 4.84), (-2.93, 4.74), (-2.875, 4.63), (-2.54, 4.02), (-2.45, 3.89), (-2.21, 3.83), (-2.17, 3.77), (-1.36, 3.585), (ZF, 3.45)],
                                  [n0] * 7 + [N] * 14, [F] * 9 + [LV] * 5 + [F] * 6, seuil=40)
    p = p + tournee([(ZF, RH), (-1.28, 1.60), (-2.36, 1.50), (-2.41, 1.455), (-2.41, 1.345), (-2.08, 1.283), (-2.08, 1.072), (ZPO, 1.072)], [H] * 4 + [24] * 4, [F] * 4 + ["alu_brut"] * 3, seuil=40, dec0=20000)
    etoile, largeur, haut, fond = [], [], [], []
    for k in range(6):
        c = 45 + 60 * k; T = lambda P: tourne2(P, c); grand = k % 2 == 0; dec = 30000 + 200 * k; haut_, bas_ = (GRANDE, GRANDE_F) if grand else (PETITE, PETITE_F + COTE[-2:-1])
        demi = (bas_ + COTE if grand else bas_ + COTE[-1:]) + PIED; w = [.045] * (len(demi) - 2) + [.035, .018]; w = w[:0:-1] + w; C = T(sym(demi)); m0, m1, m2 = (moyeu_pt(c + a) for a in (-22.5, 22.5, 30))
        etoile += [m0] + C + [m1, m2]; largeur += [0] + w + [0, 0]; ha = T(sym(haut_ + COTE)); haut += ha + [T([BOUT])[0], polaire(POINTE, c + 30), tourne2([(BOUT[0], -BOUT[1])], c + 60)[0]]
        fond += [moyeu_pt(c + a) for a in np.arange(-22.5, 22.6, 7.5)] + T([PIED[1], PIED[0], COTE[-1], BOUT]) + [polaire(POINTE, c + 30)] + tourne2([(BOUT[0], -BOUT[1]), (COTE[-1][0], -COTE[-1][1]), (PIED[0][0], -PIED[0][1]), (PIED[1][0], -PIED[1][1])], c + 60)
        zb = [ZF + v for v in w]; n = len(ha); b = z3(C, zb); h = z3(ha, ZS); q = len(b)                    # parois
        if grand:
            p = p + bande_ouverte(h[1:n - 1], b[3:q - 3], F, dec)
            for h0, h1, b0, b1 in ((h[1], h[0], b[3], b[2]), (h[-2], h[-1], b[-4], b[-3])): p = p + polygone([h0, h1, (*h1[:2], ZPO), b1, b0], F, dec + 60)
        else:
            i0, i1 = 1, n - 1; o = h[i0:i1]; L_ = z3([x[:2] for x in o], ZL); d = b[3:q - 3]; p = p + bande_ouverte(o, L_, F, dec) + bande_ouverte(z3([x[:2] for x in d], ZL), d, F, dec + 30) + plan([[x[:2] for x in L_] + [x[:2] for x in d[::-1]][1:-1]], ZL, F, dec + 90)
            for h0, h1, b0, b1 in ((h[1], h[0], b[3], b[2]), (h[-2], h[-1], b[-4], b[-3])): p = p + polygone([h0, h1, (*h1[:2], ZPO), b1, b0, (*b0[:2], ZL)], F, dec + 60)
        for a in ([m0, *C[:3]], [*C[-3:], m1]):                                                             # pied du bras, sous le fond du moyeu
            zz = [ZF, zb[0], zb[1], zb[2]] if a[0] is m0 else [zb[-3], zb[-2], zb[-1], ZF]; p = p + bande_ouverte(z3(a, ZPO), z3(a, zz), F, dec + 70)
        A = [moyeu_pt(c + a) for a in np.arange(-22.5, 22.6, 7.5)]; p = p + bande_ouverte(z3(A, ZPO), z3(A, ZF), F, dec + 80)
        e = [T(COTE[-1:])[0], T([BOUT])[0], polaire(POINTE, c + 30), *tourne2([(BOUT[0], -BOUT[1]), (COTE[-1][0], -COTE[-1][1])], c + 60)]; p = p + bande_ouverte(z3(e, ZS), z3(e, ZPO), F, dec + 85)
    ch = decale(etoile, largeur); p = p + bande_ouverte(z3(ch, ZF), z3(etoile, [ZF + v for v in largeur]), F, 32000, True)
    bos = [boucle(.41, 14, *polaire(RT, t)) for t in T_TIRANTS]
    p = p + plan([boucle(3.45, N), ch] + bos, ZF, F, 34000) + plan([boucle(3.594, n0), haut], ZS, F, 35000) + plan([fond, boucle(1.072, 24)], ZPO, F, 36000)
    for i, t in enumerate(T_TIRANTS): s = boucle(.375, 14, *polaire(RT, t)); p = p + paroi(bos[i], ZF, s, -1.36, F, 37000 + 20 * i) + plan([s], -1.36, F, 38000 + 5 * i)      # bossages sous les ecrous
    return lisse(p, 40)


FENETRE = [(3.505, 0), (3.45, .62), (3.31, 1.09), (3.10, 1.155), (2.62, .98), (2.24, 1.01), (2.14, .85), (2.07, .40)]      # six fenetres pareilles [O], contour allege : ce cote est cache par le disque


def jante_ext():
    N, nb, n0 = 72, 36, 24; dph = T_CLES[0] % 5; M = rot("Z", dph)
    p = tournee([(ZB, 3.582), (JEU / 2, 3.748), (JEU / 2, 3.874), (.75, 3.93), (1.76, 4.025), (1.86, 4.13), (1.86, 4.45), (1.93, 4.70), (2.04, R_E)], [n0] * 6 + [nb, N, N], F, seuil=40).T(M)
    p = p + tournee([(2.30, R_I), (2.065, 4.39), (2.065, 4.18), (1.66, 3.80), (.74, 3.70), (ZW, 3.56)], [N] + [nb] * 5, F, seuil=40, dec0=10000).T(M)
    p = p + tournee([(ZW, 1.98), (.76, 1.72), (1.80, 1.515), (1.868, 1.45), (1.868, 1.334), (1.40, 1.30), (1.40, 1.073), (ZB, 1.073)], [24] * 8, [F] * 4 + ["alu_brut"] * 3, seuil=40, dec0=20000)
    for k, t0 in enumerate(T_CLES):                                                                         # couronne : deux parois et une tranche par secteur de 40 degres
        B = [(a, 0) for a in range(-20, 21, 5)] + TENONS[::-1]
        for r, z0, dec in ((R_E, 2.04, 30000), (R_I, 2.30, 31000)):
            q = plan([[(a * RAD * r, z or z0) for a, z in B]], 0, F, dec + 40 * k); q.v = np.array([(*polaire(r, t0 + a), z or z0) for a, z in B]); p = p + q
        p = p + bande_ouverte([(*polaire(R_E, t0 + a), z) for a, z in TENONS], [(*polaire(R_I, t0 + a), z) for a, z in TENONS], F, 32000 + 40 * k)
    W = [tourne2(FENETRE + [(x, -y) for x, y in FENETRE[:0:-1]], 45 + 60 * k) for k in range(6)]
    p = p + plan([boucle(3.56, nb, t0=dph), boucle(1.98, 24)] + W, ZW, F, 40000) + plan([boucle(3.582, n0, t0=dph), boucle(1.073, 24)] + W, ZB, F, 41000)
    for k in range(6): p = p + bande_ouverte(z3(W[k], ZW), z3(W[k], ZB), F, 43000 + 40 * k, True)
    return lisse(p, 40)


def tirants():
    """Six tirants de 3/8 in : tete a douze pans cote frein, ecrou dore a douze pointes cote fuselage, bout du filet a 1,1 in derriere la levre [O] [P]"""
    w = "cadmium_jaune"; q = revolution([(.655, 0), (.655, .33), (.70, .33), (.70, .255), (.955, .255), (.955, 0)], 12, "visserie", seuil=20) + revolution([(-1.345, 0), (-1.345, .325), (-1.41, .325), (-1.41, 0)], 14, w) + etoile12(-1.775, -1.39, .262, .222, w) + revolution([(-1.76, 0), (-1.76, .172), (-1.865, .160), (-1.865, 0)], 8, w)
    return somme([q.T(tra(*polaire(RT, t)) @ rot("Z", t + 8)) for t in T_TIRANTS])


def vis_cles():
    """Vis radiales des cles, tete six pans percee, tenues par un fil a freiner qui fait le tour [P] N101NX"""
    s = revolution([(.02, 0), (.02, .142), (.125, .142), (.145, .118), (.145, 0)], 6, "visserie", seuil=20); q = Piece(); A = []
    for t in T_CLES:
        for a in (-T_VIS, T_VIS): q = q + s.T(repere((*polaire(R_E, t + a), 2.60), (*polaire(1, t + a), 0), (0, 0, 1)) @ rot("Z", 17 * a))
        for a, z, r in ((-T_VIS, 2.60, 4.985), (-T_VIS + 2.6, 2.44, 4.88), (T_VIS - 2.6, 2.44, 4.88), (T_VIS, 2.60, 4.985), (T_VIS + 4, 2.44, 4.88), (40 - T_VIS - 4, 2.44, 4.88)): A.append((*polaire(r, t + a), z))
    return q, balaye(np.array(A), .017, 3, "inox", bouts=False, ferme=True)


def disque():
    """Neuf languettes au droit des encoches, neuf fentes en trou de serrure a mi-chemin [O] ; les lamages des trous, caches par les garnitures, ne sont pas faits"""
    r, C = 4.53, []; s, a = "disque_acier", "acier_sombre"
    for t in T_CLES: C += [polaire(r, t - 19.3), polaire(r, t - 11.7)] + tourne2([(4.515, -.325), (4.60, -.255), (4.85, -.255), (4.85, .255), (4.60, .255), (4.515, .325)], t) + [polaire(r, t + 11.7), polaire(r, t + 19.3)] + trou_serrure(r - .004, 3.56, .14, .04, 7, t + 20)
    b = boucle(2.80, 36); z0, z1 = Z_DISQUE; return lisse(plan([C, b], z0, s) + plan([C, b], z1, s, 20) + paroi(C, z0, C, z1, a, 100) + paroi(b, z0, b, z1, a, 40), 40)


BLOCS = [(2.80, -.45), (2.80, .45), (4.29, .745), (4.45, .60), (4.45, -.60), (4.29, -.745)]      # garniture, 16 par face [O], coins allegés


def plateau():
    """Plateau de reaction et tube de couple, boulonnes au corps par six vis [O] ; forme du tube simplifiee"""
    p = revolution([(2.11, 2.09), (2.11, 4.45), (2.13, 4.475), (2.24, 4.475), (2.24, 2.74), (2.42, 2.40), (3.038, 2.34), (3.038, 1.75), (2.93, 1.75), (2.93, 2.09)], 36, "acier_phosphate", ferme=True, seuil=40)
    for t in (72, 162, 252, 342): p = p + boite((2.34, 2.67), (-.22, .22), (2.44, 3.02), "acier_nu").T(rot("Z", t))       # cles du tube, qui guident le plateau de pression [O]
    return p


def pression():
    """Plateau de pression : quatre fentes radiales en trou de serrure ; rivets des garnitures, seulement ceux que le corps ne cache pas [O]"""
    C = []; a, b = Z_PRESSION
    for k in range(4): t = 10.5 + 90 * k; C += [polaire(4.51, t - 90 + d) for d in np.linspace(1.4, 88.6, 10)] + trou_serrure(4.506, 3.65, .155, .045, 7, t)
    i = boucle(2.74, 36); f = "acier_phosphate"; p = plan([C, i], a, f) + plan([C, i], b, f, 20) + paroi(C, a, C, b, f, 40) + paroi(i, a, i, b, f, 80); r = revolution([(b - .01, 0), (b - .01, .165), (b + .012, .15), (b + .012, 0)], 7, "bronze"); return p + somme([r.T(tra(*polaire(4.13, t))) for t in (67.5, 90, 112.5, -22.5, -45, -67.5, -112.5, -135, -157.5)])


def pistons():
    q = revolution([(-1.118, 0), (-1.118, .548), (-1.05, .548), (-1.05, 0)], 18, "inox", seuil=30); return somme([q.T(tra(*polaire(3.52, a))) for a in A_PISTONS])


def boulons_frein():
    """six tetes a douze pointes au fond de la cuvette, sur r 1,99 [O]"""
    q = revolution([(-1.056, 0), (-1.056, .25), (-1.012, .25), (-1.012, 0)], 12, "visserie") + etoile12(-1.02, -.875, .205, .172, "visserie"); return somme([q.T(tra(*polaire(1.99, a)) @ rot("Z", a)) for a in A_BOULONS])


def cales():
    """cales d'acier contre la demi-fourche, chacune tenue par une vis [O] logement ; [E] forme"""
    q = Piece()
    for s in (-1, 1): q = q + boite(sorted((s * 1.685, s * 1.738)), (2.36, 3.42), (-.80, -.18), "acier_usine", .012) + bloc([(s * x, y) for x, y in ((1.70, 2.36), (2.36, 2.36), (2.52, 2.52), (2.52, 3.36), (1.70, 3.36))], -.238, -.178, .012, "acier_usine") + (revolution([(-.19, 0), (-.19, .20), (-.15, .20), (-.15, 0)], 12, "visserie") + six_pans(.28, .13, fin="visserie", z0=-.155, deux_faces=True)).T(tra(s * 2.11, 3.0))
    return q


def temoins():
    """tiges temoins d'usure, au milieu de leurs bossages [O]"""
    q = revolution([(-.32, 0), (-.32, .20), (-.255, .20), (-.255, .10), (-.085, .10), (-.065, .08), (-.065, 0)], 12, "inox", seuil=30); return somme([q.T(tra(s * 4.155, .77)) for s in (-1, 1)])


def purgeur():
    """vis de purge au raccord arriere, capuchon de caoutchouc noir"""
    q = six_pans(.62, .20, fin="inox", z0=.0, deux_faces=True) + revolution([(.18, 0), (.18, .20), (.30, .17), (.36, .125), (.60, .115), (.60, 0)], 10, "inox", seuil=30)
    return (q + revolution([(.44, 0), (.44, .19), (.52, .175), (.86, .165), (.95, .11), (.97, 0)], 12, "caoutchouc_noir", seuil=50)).T(PORT_AR)


def bouchon_hydr(): return revolution([(-.02, 0), (-.02, .30), (.06, .30), (.06, 0)], 14, "inox") + six_pans(.44, .20, fin="inox", z0=.05, deux_faces=True)


def bouchons_frein():
    """bouchons des canaux perces : un au pied de chaque lobe bas [E]"""
    b = revolution([(-.05, 0), (-.05, .19), (.055, .19), (.055, 0)], 12, "inox") + six_pans(.24, .075, fin="visserie", z0=.045, deux_faces=True); return (Piece() if HAUT else bouchon_hydr().T(PORT_AV)) + somme([b.T(repere((s * 1.0, -4.15, -.58), (0, -1, 0), (0, 0, 1))) for s in (-1, 1)])


def roulement_int(): return revolution([(-2.275, .772), (-2.275, .94), (-2.25, .95), (-2.25, 1.285), (-2.10, 1.268), (-2.10, .772)], 24, None, ferme=True, fins=["feutre", "acier_sombre", "acier_sombre", "acier_usine", "acier_usine", "acier_poli"], seuil=30)
def roulement_ext(): return revolution([(1.42, .772), (1.42, 1.275), (1.80, 1.31), (1.80, .772)], 20, None, ferme=True, fins=["acier_poli", "acier_usine", "feutre", "acier_poli"], seuil=30)


def arret():
    """anneau d'arret a trois oreilles percees, dont les flancs rejoignent le cercle en tangente, au bout du moyeu [P] photo b"""
    C = []; R1, r2, d = 1.48, .15, 1.71; b = math.degrees(math.acos((R1 - r2) / d))
    for t in (46, 166, 286): c = polaire(d, t); C += [(c[0] + r2 * math.cos((t + x) * RAD), c[1] + r2 * math.sin((t + x) * RAD)) for x in np.linspace(-b, b, 6)] + [polaire(R1, t + x) for x in np.linspace(b, 120 - b, 5)]
    H = [boucle(1.30, 30)] + [boucle(.06, 7, *polaire(1.70, t)) for t in (46, 166, 286)]; f = "inox"; return plan([C] + H, -2.475, f) + plan([C] + H, -2.425, f, 10) + paroi(C, -2.475, C, -2.425, f, 20) + somme([paroi(h, -2.475, h, -2.425, f, 40 + 10 * i) for i, h in enumerate(H)])


def ecrou_essieu():
    """ecrou d'essieu : bague mince a tranche claire, deux fentes opposees et leur goupille [P] photo b, agrandie ; [E] fond de la bague, forme de la goupille"""
    v = "acier_sombre"; q = revolution([(-2.30, .757), (-2.30, 1.075), (-2.32, 1.095), (-2.62, 1.095), (-2.62, .757)], 32, v, ferme=True, seuil=30); A = 62.0
    for s in (0, 180): E = [polaire(1.095, A + s + x) for x in np.linspace(5.6, 174.4, 16)]; I_ = [polaire(1.0, A + s + x) for x in np.linspace(173.8, 6.2, 16)]; C = E + I_; q = q + plan([C], -2.93, "acier_poli", 3 + s) + plan([C], -2.60, v, 6 + s) + paroi(C, -2.93, C, -2.60, v, 10 + s)
    g = "acier_usine"; g1 = np.array([polaire(r, A) for r in (.70, 1.13)]); q = q + balaye(np.array([(*g1[0], -2.80), (*g1[1], -2.80)]), .075, 8, g) + revolution([(-.05, 0), (-.05, .10), (0, .125), (.05, .10), (.05, 0)], 10, g, seuil=60).T(repere((*polaire(1.20, A), -2.80), (*polaire(1, A + 90), 0), (0, 0, 1)))
    for s in (-1, 1): q = q + balaye(np.array([(*polaire(r, A + 180 + x), z) for r, x, z in ((.70, 0, -2.80 + .035 * s), (1.10, 0, -2.80 + .035 * s), (1.17, s * 4, -2.80 + .10 * s), (1.18, s * 12, -2.80 + .16 * s))]), .036, 5, g)
    return q


def bouchon():
    """bout filete de l'essieu, brun, et son bouchon blanc de 1,5 in au cercle central en creux [P] photo b"""
    b = "plastique_blanc"; return revolution([(-2.70, 0), (-2.70, .425), (-2.836, .425), (-2.836, .725), (-3.12, .725), (-3.12, 0)], 28, "acier_usine", seuil=30) + revolution([(-3.11, 0), (-3.11, .745), (-3.165, .745), (-3.185, .715), (-3.185, .40), (-3.135, .375), (-3.135, 0)], 32, b, seuil=30)


def valve():
    """valve de gonflage au travers du voile, embase a six pans et bouchon jaune [P] photo b"""
    q = revolution([(-.02, 0), (-.02, .25), (.05, .25), (.05, 0)], 14, "caoutchouc_noir") + six_pans(.40, .14, fin="bronze", z0=.045, deux_faces=True) + revolution([(.17, 0), (.17, .125), (.45, .125), (.45, 0)], 8, "bronze")
    return q + revolution([(.40, 0), (.40, .165), (.44, .175), (1.02, .160), (1.10, .10), (1.11, 0)], 12, "jaune_vif", seuil=40)


def securite():
    """bouchon a disque de rupture, cuivre, sur le meme voile [P] photo b"""
    return revolution([(-.02, 0), (-.02, .27), (.03, .27), (.03, 0)], 14, "cuivre") + six_pans(.46, .15, fin="bronze", z0=.02, deux_faces=True) + revolution([(.16, 0), (.16, .15), (.22, .13), (.235, 0)], 12, "cuivre", seuil=50)
