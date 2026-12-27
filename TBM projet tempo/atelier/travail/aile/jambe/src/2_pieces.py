

# ================================================================== 4. pieces du groupe JAMBE
def p_fut(): return forge(champ_fut, (-2.6, 0, -3.6), (3.7, 18.5, 15.6), "JAMBE_FUT", 9600)


def p_tourillons():
    M1 = repere(paxe(D_TETE[1]), AXE, UY); M2 = repere(paxe(-3.46), -AXE, UY); a = D["rotule_av"] / 2; b = D["rotule_ar"] / 2; e = float((paxe(16.12) - paxe(D_TETE[1])) @ AXE); g = float((paxe(-3.46) - paxe(-4.80)) @ AXE)
    q = revolution([(-1.9, 0), (-1.9, .80 * a), (-.10, .80 * a), (-.10, .98), (.05, .98), (.08, .95), (.08, a + .10), (.14, a + .04), (.18, a), (e - .10, a), (e, a - .10), (e, .22), (e - .30, .22), (e - .30, 0)], 28, "acier_usine").T(M1)
    q = q + revolution([(-.10, 0), (-.10, .74), (.03, .74), (.06, .71), (.46, b + .05), (.52, b), (g - .10, b), (g, b - .10), (g, .26), (g - .35, .26), (g - .35, 0)], 28, "acier_usine").T(M2)
    # derriere la tete : ecrou freine dans son lamage
    M3 = repere(paxe(D_TETE[0] + .24), -AXE, UY); q = q + revolution([(0, .30), (0, .72), (.05, .72), (.07, .70), (.07, .30)], 24, "inox", ferme=True).T(M3) + creneaux(1.02, .42, .32, "cadmium_jaune").T(M3 @ tra(0, 0, .05))
    return q + revolution([(-.05, 0), (-.05, .31), (.50, .31), (.54, .27), (.54, .14), (.36, .14), (.36, 0)], 16, "acier_usine").T(M3) + goup(.52, .16).T(M3 @ tra(0, 0, .41))


def p_racleur():
    return rh([(-.035, RC + .012), (-.035, 1.64), (-.015, 1.69), (.10, 1.69), (.10, RC + .012)], 44, "joint_noir", ferme=True) + rh([(.09, RC + .05), (.09, 1.70), (.36, 1.70), (.36, RC + .05)], 44, "acier_usine", ferme=True)


def p_vis_fut():
    """vis laiton de l'ame et graisseur de la patte du compas"""
    M = repere(P(mil(3.72) - .09, 3.48, 3.72), (-1, 0, 0), UY); q = revolution([(0, 0), (0, .215), (.10, .215), (.13, .19), (.13, .105), (.06, .105), (.06, 0)], 16, "bronze").T(M)
    M = repere(P(0, H0[1], H0[2] + .595), UZ, UY); return q + revolution([(-.06, 0), (-.06, .19), (.012, .19), (.025, .175), (.025, .13), (.005, .12), (.005, .07), (.045, .055), (.06, .03), (.06, 0)], 18, "inox").T(M)


def ovale(a, b, n=18): return [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def p_bouchons():
    """bouchon de caoutchouc noir pose sur la patte du compas superieur"""
    M = repere(P(-.28, H0[1] + .56, H0[2] - .30), norme(P(0, .96, .28)), UX); return bloc(ovale(.45, .27), -.10, .11, .05, "caoutchouc_noir").T(M) + revolution([(.10, 0), (.10, .13), (.17, .12), (.20, .07), (.20, 0)], 12, "caoutchouc_noir").T(M)


def axe_compas(C):
    """axe creux d'un pied de compas, dans la patte, et ses deux rondelles noires"""
    y, z = C[1], C[2]; q = rx([(-2.30, .275), (-2.30, .37), (-2.28, .39), (2.31, .39), (2.31, .20), (-1.55, .20), (-1.55, .275)], y, z, 24, "acier_usine", ferme=True) + rx([(-1.62, 0), (-1.62, .30), (-1.58, .30), (-1.58, 0)], y, z, 12, "acier_sombre")
    for s in (-1, 1): q = q + rx([(s * 1.215, .42), (s * 1.215, .665), (s * 1.24, .665), (s * 1.24, .42)][::s], y, z, 32, "noir_satin", ferme=True)
    return q


def bloc_dore(C, u0, u1, h2, d2, trou=None):
    """bloc usine cadmie au bout exterieur d'un axe de compas ; trou = (u, h, rayon) perce le long de d"""
    y, z = C[1], C[2]; M = repere((0, y, z), UZ, UX); c = adouci([(u0, -h2), (u1, -h2), (u1, h2), (u0, h2)], .07, 45); t = [[(trou[0] + trou[2] * math.cos(a), trou[1] + trou[2] * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]] if trou else ()
    return bloc(c, -d2, d2, .035, "cadmium_jaune", bas=.035, trous=t).T(M) + rx([(2.268, 0), (2.268, .45), (2.285, .47), (u0 + .03, .47), (u0 + .03, 0)], y, z, 24, "inox")


def p_axe_haut(): return axe_compas(H0)
def p_bloc_haut(): return bloc_dore(P(0, BF[1], BF[2]), 2.32, BF[0] + .40, .34, .29, (BF[0], 0, D["bielle"] / 2 + .005))


ZC, YC = H0[2] + math.cos(math.radians(148)) * 1.56, H0[1] + math.sin(math.radians(148)) * 1.56 + .235                    # sommet du doigt du levier du compas, amortisseur detendu


def p_contacteur():
    """boitier trapezoidal, embase a quatre vis noires"""
    c = adouci([(2.40, 4.24), (3.42, 4.18), (3.46, 3.30), (2.98, 2.92), (2.40, 2.78)], [.08, .10, .16, .18, .08], 30); q = bloc(c, ZC - .50, ZC + .50, .06, "gris_boitier", bas=.06).T(PUH) + bloc(rentre(c, .13), ZC + .47, ZC + .545, .025, "gris_boitier").T(PUH)
    for u, h in ((2.60, 4.06), (3.26, 4.01), (3.28, 3.38), (2.60, 2.97)): q = q + chc(.085, "visserie", 10).T(repere((u, h, ZC + .525), UZ, UX))
    q = q + bloc(adouci([(-1.02, 1.98), (.62, 1.98), (.9, 2.75), (ZC + .45, 2.85), (ZC + .45, 4.10), (-1.02, 4.10)], [.16, .2, .3, .05, .05, .16], 30), -.10, .025, .025, "gris_boitier").T(repere((2.325, 0, 0), (-1, 0, 0), UZ))
    q = q + bloc(adouci([(-1.06, 1.94), (.65, 1.94), (.93, 2.71), (1.60, 2.79), (1.60, 4.14), (-1.06, 4.14)], [.18, .2, .3, .05, .05, .18], 30), -.02, .06, .01, "joint_noir").T(repere((2.325, 0, 0), (-1, 0, 0), UZ))
    for d, h in ((-.76, 2.24), (-.76, 3.84), (.34, 2.24), (.34, 3.84)): q = q + vis6(.21, "anodise_noir").T(repere((2.415, h, d), UX, UY))
    return q


def p_poussoir():
    M = repere((3.10, YC + .018, ZC), UY, UX); l = 3.02 - YC - .018
    q = revolution([(0, 0), (0, .10), (.03, .13), (.15, .13), (.15, .09), (l * .5, .09), (l * .5, 0)], 14, "acier_usine").T(M) + revolution([(l * .30, 0), (l * .30, .15), (l * .40, .21), (l * .48, .15), (l * .58, .23), (l * .66, .17), (l * .76, .26), (l, .26), (l, 0)], 16, "caoutchouc_noir").T(M)
    return q + revolution([(0, 0), (0, .27), (.16, .27), (.16, .22), (.24, .22), (.24, .28), (.42, .28), (.46, .24), (.46, 0)], 16, "inox").T(repere((3.10, 4.17, ZC), UY, UX))


C1 = [(-.62, 16.05, 3.25), (-.62, 15.2, 3.30), (-.45, 14.0, 3.28), (.02, 12.4, 3.14), (.16, 10.9, 3.08), (.22, 9.5, 3.22), (.70, 8.78, 3.62), (1.36, 8.05, 3.72), (1.66, 6.9, 3.42), (1.66, 5.6, 3.16), (1.64, 4.3, 3.24), (1.65, 3.35, 3.55), tuple(MV.DEPART + norme(MV.T_DEPART) * .06)]
C2 = [(1.62, 8.05, 3.30), (1.86, 7.45, 3.00), (2.42, 6.88, 2.60), (2.94, 6.20, 2.28), (3.10, 5.40, ZC + .008), (3.10, 4.60, ZC)]


def p_conduit():
    """conduit annele du frein : devant le fut, dans la fenetre des bras, puis par-dessus le bras diagonal vers l'exterieur"""
    q = annelee(C1, .245, .30, .045, 10, "tuyau_annele", .35); A, t = np.array(C1[0]), norme(np.array(C1[0]) - np.array(C1[1]))
    return q + revolution([(-.35, 0), (-.35, .30), (-.02, .30), (.0, .28), (0, .22), (.20, .22), (.20, .30), (.46, .30), (.48, .28), (.48, .15), (.72, .15), (.72, 0)], 12, "inox").T(repere(A, t))


def p_conduit_elec(): return balaye(souple(C2, .45), .175, 10, "gaine_noire")


def p_colliers():
    """cale bleu clair, colliers noirs du conduit"""
    A = MV.DEPART - norme(MV.T_DEPART) * .32; t = norme(MV.T_DEPART); q = bloc(rect(.74, .72, .07), -.24, .24, .03, "nylon_bleu", bas=.03).T(repere(P(.98, 2.95, 3.72), UZ, UX))
    q = q + bague(A, t, .25, .30, "nylon_bleu", 16, .10, .02) + bague(A, t, .335, .13, "noir_satin", 16, .045) + boite((-.13, .13), (-.09, .09), (-.10, .10), "noir_satin", .03).T(repere(A + P(.10, .33, .30), t, UX))
    P1 = souple(C1, .3); i = int(np.argmin(np.abs(P1[:, 1] - 8.55))); a, b = P1[i], norme(P1[i + 1] - P1[i - 1]); q = q + bague(a, b, .245, .24, "noir_satin", 14, .05) + bague(a, b, .28, .10, "inox", 14, .035)
    q = q + boite((-.055, .055), (-.26, .26), (-.10, .10), "inox", .02).T(repere(a + P(.02, -.36, .16), UX, UY)) + vis6(.17, "cadmium_jaune").T(repere(a + P(.065, -.50, .16), UX, UY))
    for h in (5.05, 7.25): i = int(np.argmin(np.abs(P1[:, 1] - h))); q = q + bague(P1[i], norme(P1[i + 1] - P1[i - 1]), .245, .16, "noir_satin", 14, .035)
    return q


def p_flexible():
    Q = MV.courbe(0.0); L_ = longueur(Q); s = np.linspace(0, L_[-1], 2 * MV.N_OS - 1); return balaye(np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1), .245, 12, "flexible_noir", bouts=True, lg=8.0)


def p_valve_haut(): return valve().T(repere(P(mil(1.9) * .5, 17.72, 3.735), UZ, UX))


def p_plaque_rivets():
    M = repere(P(mil(13.02) + .305, 12.98, 13.02), UX, UZ); q = bloc(rect(1.22, .64, .05), 0, .042, .008, "plaque_alu").T(M)
    for a in (-1, 1):
        for b in (-1, 1): q = q + revolution([(.02, 0), (.02, .05), (.055, .042), (.065, .02), (.065, 0)], 8, "alu_brosse", seuil=60).T(M @ tra(a * .54, b * .25, 0))
    return q


def p_boulon_verin():
    """boulon creux de l'oeil de tige : tete devant le bossage, rondelle grise, ecrou crenele dore, goupille ; z local vers l'arriere, origine au centre de l'oeil"""
    M = repere(VT, (0, 0, -1), UY); r = D["verin"] / 2; z0 = VT[2] - .46
    q = revolution([(z0 - .34, 0), (z0 - .34, .20), (z0 - .50, .20), (z0 - .50, .50), (z0 - .47, .53), (z0 - .10, .53), (z0 - .08, .66), (z0 + .03, .66), (z0 + .03, r), (1.03, r), (1.07, r - .04), (1.07, .17), (.60, .17), (.60, 0)], 24, "acier_usine", seuil=25).T(M)
    return q + revolution([(.535, r - .02), (.535, .72), (.55, .735), (.585, .735), (.60, .72), (.60, r - .02)], 28, "inox", ferme=True).T(M) + creneaux(1.06, .40, r - .01, "cadmium_jaune", e=.15).T(M @ tra(0, 0, .59)) + goup(.50, .14).T(M @ tra(0, 0, .90) @ rot("Z", 30))


# ================================================================== 5. pieces du groupe COULISSE
def p_chrome(): return rh([(HE + 12.40, 0), (HE + 12.40, RC - .02), (HE + 12.42, RC), (9.97, RC), (9.97, 0)], 48, "chrome")


def p_piston():
    """tete du tube coulissant, vue par l'ouverture du haut du fut [P] N101NX, C-GOWX : 10 a 11,5 in au-dessus du bas du fut, jambe detendue"""
    return rh([(9.94, 0), (9.94, 1.40), (9.97, 1.43), (9.97, 1.82), (10.02, 1.88), (10.12, 1.88), (10.14, 1.84), (10.19, 1.84), (10.21, 1.88), (11.24, 1.88), (11.26, 1.84), (11.31, 1.84), (11.33, 1.88), (11.42, 1.88), (11.48, 1.82), (11.48, 1.20), (10.60, 1.14), (10.60, 0)], 44, "train_blanc")


def p_fourche(): return forge(champ_fourche, (-2.7, -2.0, -2.6), (5.0, 13.0, 4.0), "JAMBE_FOURCHE", 5400, M=ME)


def p_essieu():
    r, f = G.D_ESSIEU["roulement"] / 2, G.D_ESSIEU["frein"] / 2
    q = rx([(4.60, 0), (4.60, .77), (4.765, .77), (4.785, .75), (4.785, .64), (4.76, .62), (4.76, .16), (4.70, .16), (4.70, 0)], 0, 0, 36, "acier_usine", seuil=25) + rx([(3.36, .40), (3.36, 1.02), (3.45, 1.02), (3.45, .40)], 0, 0, 36, "acier_usine", ferme=True)
    filet = [(x, y) for k in range(6) for x, y in ((-1.86 - .085 * k, r - .01), (-1.90 - .085 * k, r - .055))]
    return q + rx([(3.44, 0), (3.44, f), (2.36, f), (2.30, r + .02), (2.28, r), (-1.72, r), (-1.74, r - .04), (-1.80, r - .04), (-1.82, r - .01)] + filet + [(-2.36, r - .055), (-2.38, r - .08), (-2.38, .44), (-1.30, .42), (-1.30, 0)], 0, 0, 32, "acier_usine", seuil=30)


def p_joint_collier(): return rh([(12.52, RC + .012), (12.52, 1.59), (12.885, 1.59), (12.915, 1.54), (12.915, RC + .06), (12.88, RC + .012)], 44, "joint_noir", ferme=True)


_az = lambda deg: P(math.cos(math.radians(deg)), 0, math.sin(math.radians(deg)))            # direction horizontale : 0 = exterieur, 90 = avant, 180 = fuselage, 270 = arriere
def p_valve_bas(): n = _az(222); return valve().T(repere(P(0, 11.35, 0) + n * 2.36, n, UY))


def p_bouchons_bas():
    M = repere(P(.05, 10.66, 2.72), norme(P(0, -.27, .96)), UX); C = ovale(.36, .30); q = bloc(C, -.06, .10, .05, "caoutchouc_noir").T(M) + bloc([(x * .55 - .14, y * .62) for x, y in C], .08, .24, .06, "caoutchouc_noir").T(M) + bloc([(x * .40 + .20, y * .5) for x, y in C], .08, .19, .05, "caoutchouc_noir").T(M)
    n = _az(238); M = repere(P(0, 10.52, 0) + n * 2.12, n, UY); return q + bloc([(x * 1.2, y * .95) for x, y in C], -.06, .16, .06, "caoutchouc_noir").T(M) + revolution([(.15, 0), (.15, .14), (.21, .12), (.21, 0)], 12, "caoutchouc_noir").T(M)


def p_axe_bas(): return axe_compas(B0)
def p_bloc_bas(): return bloc_dore(B0, 2.32, 3.04, .33, .29) + vis6(.24, "cadmium_jaune").T(repere(B0 + P(2.64, 0, .335), UZ, UX)) + creneaux(.44, .22, .10, "cadmium_jaune").T(repere(B0 + P(2.64, 0, -.27), (0, 0, -1), UX)) + revolution([(-.05, 0), (-.05, .115), (.27, .115), (.30, .08), (.30, 0)], 10, "acier_usine").T(repere(B0 + P(2.64, 0, -.27), (0, 0, -1), UX))


def p_pince():
    """collier P : bande de caoutchouc, feuillard, patte serree par le boulon du bloc dore"""
    A, t = MV.PINCE, norme(MV.T_PINCE); q = bague(A, t, .245, .46, "caoutchouc_noir", 18, .085, .025) + bague(A, t, .30, .24, "inox", 18, .06)
    z = B0[2] + .275; c = adouci([(2.40, B0[1] - .22), (2.86, B0[1] - .22), (3.30, A[1] - .28), (3.30, A[1] + .16), (2.98, A[1] + .16), (2.40, B0[1] + .22)], [.2, .2, .1, .05, .1, .2], 30); q = q + bloc(c, z, z + .075, .015, "inox").T(PUH)
    return q + boite((-.09, .09), (-.12, .12), (-.12, .12), "inox", .02).T(repere(A + P(.34, .06, .06), t, UX)) + vis6(.15, "visserie").T(repere(A + P(.34, .15, .11), norme(P(0, .8, .6)), UX))


def _chemin_fourche():
    e = lambda u, h, d: P(u, h + HE, d); R = loc(G.RACCORD_FREIN); t = norme(MV.T_PINCE); return np.array([MV.PINCE - t * .10, MV.PINCE + t * .35, e(3.62, 10.95, 3.02), e(3.80, 9.9, 2.72), e(3.98, 8.4, 2.60), e(4.06, 6.8, 2.66), e(4.09, 5.3, 3.02), e(4.09, 3.9, 3.62), R + P(0, 1.35, .06), R + P(0, .75, 0), R])


def p_flexible_bas():
    Q = souple(_chemin_fourche(), .42); L_ = longueur(Q); R = loc(G.RACCORD_FREIN); q = balaye(Q[L_ < L_[-1] - .95], .225, 12, "flexible_noir", lg=8.0)
    return q + revolution([(1.10, 0), (1.10, .255), (1.06, .275), (.52, .275), (.49, .24), (.49, .19), (.38, .19), (.38, 0)][::-1], 16, "inox").T(repere(R, UY, UX)) + six_pans(.50, .40, trou=.12, fin="inox", z0=.012, deux_faces=True).T(repere(R, UY, UX))


def p_bagues():
    Q = souple(_chemin_fourche(), .2); q = Piece()
    for h, fin, l in ((5.75, "silicone_bleu", .30), (5.40, "jaune_vif", .26)): i = int(np.argmin(np.abs(Q[:, 1] - (h + HE)))); q = q + bague(Q[i], norme(Q[i + 1] - Q[i - 1]), .225, l, fin, 14, .02, .006)
    i = int(np.argmin(np.abs(Q[:, 1] - (8.9 + HE)))); A, t = Q[i], norme(Q[i + 1] - Q[i - 1]); return q + bague(A, t, .225, .22, "noir_satin", 14, .045) + boite((-.05, .05), (-.24, .24), (-.09, .09), "noir_satin", .02).T(repere(A + P(0, 0, -.40), UX, UZ))


# ================================================================== 6. compas : pieces
def p_compas_h(): return forge(champ_compas_h, (-3.4, -1.7, -.8), (2.3, 5.95, 1.8), "JAMBE_COMPAS_HAUT", 3900, M=MCH, dep=(_compas, _levier))
def p_compas_b(): return forge(champ_compas_b, (-2.3, -.8, -.8), (2.3, 5.95, .8), "JAMBE_COMPAS_BAS", 2700, M=MCB, dep=(_compas,))


def bagues_pied(M):
    """bagues a collerette des deux pieds, repere du compas"""
    q = Piece()
    for s in (-1, 1): q = q + revolution([(1.27, .40), (1.27, .468), (2.17, .468), (2.17, .565), (2.215, .58), (2.245, .58), (2.255, .565), (2.255, .40)], 28, "acier_sombre", ferme=True).T(repere(O, (s, 0, 0), UY))
    return q.T(M)


def vis_toile(M): return revolution([(0, 0), (0, .145), (.10, .145), (.125, .12), (.125, .06), (.07, .06), (.07, 0)], 12, "bronze").T(M @ repere((-.08, 3.72, -.05), UZ, UY))


def p_bagues_h():
    """bagues des pieds, vis laiton de la toile, fil de masse du compas superieur (vers le bout fuselage du sommet)"""
    f = [(1.72, .62, -.30), (1.45, 1.35, -.42), (.95, 2.6, -.62), (.62, 3.75, -.55), (.86, 4.72, -.36), (.88, 5.02, -.42)]; return bagues_pied(MCH) + vis_toile(MCH) + balaye(souple(f, .55), .03, 5, "gaine_noire").T(MCH) + bloc(rect(.24, .20, .06), -.05, .03, .008, "inox").T(MCH @ repere((1.72, .55, -.30), (0, 0, -1), UX))


def p_bagues_b(): return bagues_pied(MCB) + vis_toile(MCB)


def p_sommet():
    """empilage du sommet, le long de u : bague acier percee, bague sombre entre les oreilles, bague acier, chapeau ; boulon"""
    M = MJ @ repere(S0, UX, UY); q = revolution([(-1.00, .16), (-1.00, .42), (-.98, .46), (-.80, .46), (-.80, .52), (-.715, .52), (-.715, .27), (-.90, .27), (-.90, .16)], 28, "acier_usine", ferme=True, seuil=25).T(M) + revolution([(-.94, 0), (-.94, .18), (-.88, .18), (-.88, 0)], 12, "acier_sombre").T(M)
    q = q + revolution([(-.155, .37), (-.155, .62), (-.13, .64), (-.06, .64), (-.05, .605), (.05, .605), (.06, .64), (.13, .64), (.155, .62), (.155, .37)], 32, "acier_sombre", ferme=True, seuil=25).T(M)
    q = q + revolution([(.715, .27), (.715, .52), (.73, .54), (.82, .54), (.84, .50), (.92, .50), (.92, .27)], 28, "inox", ferme=True, seuil=25).T(M) + revolution([(.89, 0), (.89, .47), (1.12, .475), (1.30, .43), (1.46, .33), (1.56, .20), (1.60, .08), (1.60, 0)], 24, "acier_usine", seuil=40).T(M)
    return q + revolution([(-.90, 0), (-.90, .30), (.93, .30), (.93, 0)], 12, "acier_usine").T(M)
