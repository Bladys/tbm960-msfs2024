def lettres_pneu(c):
    """GOODYEAR en lettres penchees, places et hauteurs relevees sur le flanc deroule de la photo b [P] ; petit texte : place [P], teneur [O] ; cote exterieur identique [E]"""
    R = Relief(FLANC, "pneu"); H, rc, pente = .60, 6.80, .27
    for ch, d in zip("GOODYEAR", (13.0, 23.0, 32.0, 41.0, 50.5, 59.5, 69.0, 78.0)):
        ext, trous = GRASSES[ch]; w = max(x for x, _ in ext); m = lambda P: [((x - w / 2 + pente * (y - .5)) * H * .92, (y - .5) * H) for x, y in P]; R.plate(m(ext), [m(t) for t in trous], d, rc, .028)
    R.traits("18 X 5.5", .21, 6.86, -48.5, -33.0, .022, .020); R.traits("10 PR", .19, 6.42, -58.0, -48.0, .021, .019); R.traits("TUBELESS", .19, 6.42, -43.5, -27.5, .021, .019)
    return R.p.T(tra(0, 0, ZR) @ FACE[c])


_O = (_ovale(.625, .5, .625, .5, 20), [_ovale(.625, .5, .215, .26, 10)])


def tirants():
    """Six tirants de 3/8 in : tete a six pans cote frein (cachee par le disque), ecrou dore a douze pointes cote fuselage, bout du filet a 1,1 in derriere la levre [O] [P]"""
    w = "cadmium_jaune"; q = revolution([(.655, 0), (.655, .30), (.955, .30), (.955, 0)], 6, "visserie", seuil=20) + revolution([(-1.345, 0), (-1.345, .325), (-1.41, .325), (-1.41, 0)], 14, w) + etoile12(-1.775, -1.39, .262, .222, w) + revolution([(-1.76, 0), (-1.76, .172), (-1.865, .160), (-1.865, 0)], 8, w)
    return somme([q.T(tra(*polaire(RT, t)) @ rot("Z", t + 8)) for t in T_TIRANTS])


def plateau():
    """Plateau de reaction et tube de couple, boulonnes au corps par six vis [O] ; forme du tube simplifiee"""
    p = revolution([(2.11, 2.09), (2.11, 4.45), (2.13, 4.475), (2.24, 4.475), (2.24, 2.74), (2.42, 2.36), (3.038, 2.34), (3.038, 1.75), (2.93, 1.75), (2.93, 2.09)], 28, "acier_phosphate", ferme=True, seuil=40)
    for t in (72, 162, 252, 342): p = p + boite((2.30, 2.67), (-.22, .22), (2.44, 3.02), "acier_nu").T(rot("Z", t))       # cles du tube, qui guident le plateau de pression [O]
    return p


def boulons_frein():
    """six tetes a douze pointes au fond de la cuvette, sur r 1,99 [O]"""
    q = revolution([(-1.056, 0), (-1.056, .25), (-1.012, .25), (-1.012, 0)], 10, "visserie") + etoile12(-1.02, -.875, .205, .172, "visserie"); return somme([q.T(tra(*polaire(1.99, a)) @ rot("Z", a)) for a in A_BOULONS])


def pistons():
    q = revolution([(-1.118, 0), (-1.118, .548), (-1.05, .548), (-1.05, 0)], 16, "inox", seuil=30); return somme([q.T(tra(*polaire(3.52, a))) for a in A_PISTONS])


def bouchons_frein():
    """bouchons des canaux perces : un au pied de chaque lobe bas [E]"""
    b = revolution([(-.05, 0), (-.05, .19), (.055, .19), (.055, 0)], 10, "inox") + revolution([(.045, 0), (.045, .125), (.12, .125), (.12, 0)], 6, "visserie", seuil=20); return (Piece() if HAUT else bouchon_hydr().T(PORT_AV)) + somme([b.T(repere((s * 1.0, -4.15, -.58), (0, -1, 0), (0, 0, 1))) for s in (-1, 1)])


def roulement_int(): return revolution([(-2.275, .772), (-2.275, .94), (-2.25, .95), (-2.25, 1.285), (-2.10, 1.268), (-2.10, .772)], 22, None, ferme=True, fins=["feutre", "acier_sombre", "acier_sombre", "acier_usine", "acier_usine", "acier_poli"], seuil=30)
def roulement_ext(): return revolution([(1.42, .772), (1.42, 1.275), (1.80, 1.31), (1.80, .772)], 16, None, ferme=True, fins=["acier_poli", "acier_usine", "feutre", "acier_poli"], seuil=30)


def arret():
    """anneau d'arret a trois oreilles percees, au bout du moyeu [P] photo b"""
    C = []; O_ = [(1.575, -.24), (1.70, -.145), (1.80, -.11), (1.85, 0), (1.80, .11), (1.70, .145), (1.575, .24)]
    for t in (46, 166, 286): C += [polaire(1.475, t - 60 + d) for d in np.linspace(33, 87, 6) - 60 + 0] + tourne2(O_, t)
    H = [boucle(1.30, 28)] + [boucle(.06, 7, *polaire(1.69, t)) for t in (46, 166, 286)]; f = "inox"; return plan([C] + H, -2.475, f) + plan([C] + H, -2.425, f, 10) + paroi(C, -2.475, C, -2.425, f, 20) + somme([paroi(h, -2.475, h, -2.425, f, 40 + 10 * i) for i, h in enumerate(H)])


def bouchon():
    """bout filete de l'essieu, brun, et son bouchon blanc de 1,5 in au cercle central en creux [P] photo b"""
    b = "plastique_blanc"; return revolution([(-2.836, 0), (-2.836, .725), (-3.12, .725), (-3.12, 0)], 26, "acier_usine", seuil=30) + revolution([(-3.11, 0), (-3.11, .745), (-3.165, .745), (-3.185, .715), (-3.185, .40), (-3.135, .375), (-3.135, 0)], 26, b, seuil=30)


def valve():
    """valve de gonflage au travers du voile, ecrou rond et bouchon jaune [P] photo b"""
    q = revolution([(-.02, 0), (-.02, .28), (.08, .28), (.13, .23), (.13, 0)], 16, "inox", seuil=50) + revolution([(.12, 0), (.12, .135), (.45, .125), (.45, 0)], 8, "bronze")
    return q + revolution([(.40, 0), (.40, .18), (.44, .19), (1.02, .175), (1.10, .11), (1.11, 0)], 12, "jaune_vif", seuil=40)


def repere_jante(): return bande(LEVRE, .86, 1.20, PHI_REPERE, 1.10, "rouge_vif").T(FACE[-1])
def repere_pneu(): return bande([(w_flanc(r) - ZR, r) for r in (4.90, 5.05, 5.4, 5.85, 6.3)], .02, .48, PHI_REPERE, 1.10, "rouge_vif").T(FACE[-1])
