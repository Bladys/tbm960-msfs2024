FLANC = _surface([(w_flanc(r), r) for r in (5.05, 5.6, 6.3, 6.9, 7.4)])


CUVETTE = [(-2.93, 4.745), (-2.81, 4.705), (-2.71, 4.53), (-2.54, 4.466), (-2.53, 4.04), (-2.43, 3.93), (-2.14, 3.815), (-1.36, 3.585)]      # cote fuselage, de la levre au voile : bourrelet, creux sombre (r 4,466, 0,40 derriere la levre), marche plate, arete claire (r 4,04) [P] photo b deroulee


def tirants():
    """Six tirants de 3/8 in : tete a six pans cote frein (cachee par le disque), ecrou sombre a douze pointes cote fuselage, bout dore du filet a 1,1 in derriere la levre [O] [P]"""
    w = "acier_sombre"; q = revolution([(.655, 0), (.655, .30), (.955, .30), (.955, 0)], 6, "visserie", seuil=20) + revolution([(-1.345, 0), (-1.345, .325), (-1.41, .325), (-1.41, 0)], 14, "acier_usine") + etoile12(-1.70, -1.39, .262, .222, w) + revolution([(-1.68, 0), (-1.68, .186), (-1.85, .186), (-1.88, .155), (-1.88, 0)], 9, "cadmium_jaune", seuil=40)
    return somme([q.T(tra(*polaire(RT, t)) @ rot("Z", t + 8)) for t in T_TIRANTS])


def arret():
    """anneau d'arret a trois oreilles percees, au bout du moyeu [P] photo b"""
    C = []; O_ = [(1.565, -.27), (1.67, -.185), (1.79, -.15), (1.865, -.08), (1.89, 0), (1.865, .08), (1.79, .15), (1.67, .185), (1.565, .27)]
    for t in (46, 166, 286): C += [polaire(1.475, t + d) for d in np.linspace(-93, -27, 6)] + tourne2(O_, t)
    H = [boucle(1.30, 26)] + [boucle(.095, 7, *polaire(1.70, t)) for t in (46, 166, 286)]; f = "jante_argent"; return plan([C] + H, -2.475, f) + plan([C] + H, -2.425, f, 10) + paroi(C, -2.475, C, -2.425, f, 20) + somme([paroi(h, -2.475, h, -2.425, f, 40 + 10 * i) for i, h in enumerate(H)])


def ecrou_essieu():
    """ecrou d'essieu : bague mince a tranche claire, deux fentes opposees et leur goupille [P] photo b, agrandie ; [E] fond de la bague, forme de la goupille"""
    v = "acier_sombre"; q = revolution([(-2.30, .757), (-2.30, 1.075), (-2.32, 1.095), (-2.62, 1.095), (-2.62, .757)], 28, v, ferme=True, seuil=30); A = 62.0
    for s in (0, 180): E = [polaire(1.095, A + s + x) for x in np.linspace(5.6, 174.4, 14)]; I_ = [polaire(1.0, A + s + x) for x in np.linspace(173.8, 6.2, 14)]; C = E + I_; q = q + plan([C], -2.93, "jante_argent", 3 + s) + plan([C], -2.60, v, 6 + s) + paroi(C, -2.93, C, -2.60, v, 10 + s)
    g = "anodise_brun"; g1 = np.array([polaire(r, A) for r in (.70, 1.13)]); q = q + balaye(np.array([(*g1[0], -2.80), (*g1[1], -2.80)]), .075, 8, g) + revolution([(-.05, 0), (-.05, .10), (0, .125), (.05, .10), (.05, 0)], 10, g, seuil=60).T(repere((*polaire(1.20, A), -2.80), (*polaire(1, A + 90), 0), (0, 0, 1)))
    for s in (-1, 1): q = q + balaye(np.array([(*polaire(r, A + 180 + x), z) for r, x, z in ((.70, 0, -2.80 + .035 * s), (1.10, 0, -2.80 + .035 * s), (1.17, s * 4, -2.80 + .10 * s), (1.18, s * 12, -2.80 + .16 * s))]), .036, 5, g)
    return q


def bouchon():
    """bout filete de l'essieu, brun, et son bouchon blanc de 1,5 in au cercle central en creux [P] photo b"""
    b = "plastique_blanc"; return revolution([(-2.836, 0), (-2.836, .725), (-3.12, .725), (-3.12, 0)], 24, "anodise_brun", seuil=30) + revolution([(-3.11, 0), (-3.11, .745), (-3.165, .745), (-3.185, .715), (-3.185, .40), (-3.135, .375), (-3.135, 0)], 24, b, seuil=30)


LEVRE = [(-z, r) for z, r in CUVETTE[2::-1]] + [(2.93, 4.84), (2.885, 4.88), (2.78, 4.88)]


def repere_jante(): return bande(LEVRE, .22, .55, PHI_REPERE, 1.10, "rouge_vif").T(FACE[-1])


def repere_pneu(): return bande([(2.05, 4.90), (w_flanc(5.05) - ZR, 5.05), (w_flanc(5.6) - ZR, 5.6), (w_flanc(6.3) - ZR, 6.3)], .02, .48, PHI_REPERE, 1.10, "rouge_vif", .016).T(FACE[-1])


def p_corps(): return forge(champ_corps, (-4.6, -4.3, -2.0), (4.6, 3.75, .25), "ROUEP_FREIN_CORPS", 3500, "frein_gris", FREIN, vif=.09)
