#AVANT _repere_connecteur vannes_prelevement
def _repere_connecteur():
    """Repere du connecteur de l'actionneur : z le long du connecteur (vers l'arriere), y vers le haut ; direction relevee sur 865, 880, 892 et 906."""
    Q = _q2(); return repere(_l(Q, .28, 5.84, -1.47), _d(Q, .16, -.03, .985), _d(Q, 0, 1, 0))


#AVANT _connecteur_actionneur vannes_prelevement
def _connecteur_actionneur():
    """Connecteur visse directement sur le boitier [V] (892, 880) : bague bleue, corps bronze a pans, bague moletee, anneau poli, serre-cable a deux vis, etiquette, lien bleu, gaine a deux etages ; axe z, face du boitier en z = 0."""
    p = revolution([(-.12, .43), (.05, .43), (.07, .40)], 26, "acier_sombre", seuil=40) + tube(.05, .19, .36, .425, 28, "nylon_bleu"); c = []
    for k in range(6):                                                                                                        # six meplats, six secteurs canneles
        c += [(.415 * math.cos(math.radians(60 * k + a)), .415 * math.sin(math.radians(60 * k + a))) for a in (-15, 15)] + [((.425 if i % 2 else .402) * math.cos(math.radians(60 * k + 18.5 + 3.8 * i)), (.425 if i % 2 else .402) * math.sin(math.radians(60 * k + 18.5 + 3.8 * i))) for i in range(7)]
    p = p + bloc(c, .18, .76, .03, "bronze") + revolution([(.74, .385), (.87, .385), (.87, .44)], 28, "acier_usine", seuil=30)
    c = [((.485 if i % 2 else .462) * math.cos(math.pi * i / 26), (.485 if i % 2 else .462) * math.sin(math.pi * i / 26)) for i in range(52)]; p = p + bloc(c, .86, 1.20, .025, "acier_usine", bas=.025)
    p = p + revolution([(1.19, .455), (1.21, .485), (1.38, .485), (1.42, .455), (1.42, .37), (1.36, .345), (1.24, .30), (1.22, .25), (1.22, 0)], 30, "inox_poli", seuil=35) + tige(1.1, 2.15, .155, 12, "gaine_noire")
    for s_ in (-1, 1):                                                                                                        # deux machoires et leurs deux vis
        p = p + bloc(adouci([(-.40, .13), (-.17, .13), (-.10, .165), (.10, .165), (.17, .13), (.40, .13), (.40, .27), (.20, .36), (-.20, .36), (-.40, .27)], .03), 1.46, 1.74, .03, "acier_usine", bas=.03).T(rot("Z", 0 if s_ > 0 else 180))
        p = p + (tige(-.42, .50, .052, 8, "visserie") + chc(.10).T(tra(0, 0, .28))).T(repere((s_ * .29, 0, 1.60), (0, 1, 0)))
    p = p + tube(1.90, 2.08, .15, .205, 16, "cable_blanc") + ligature((0, 0, 2.11), (0, 0, 1), .185, (0, 1, .1), l=.12)
    return p + revolution([(2.08, .15), (2.10, .225), (2.50, .225), (2.55, .195), (2.58, .178), (3.05, .168), (3.10, .15)], 14, "gaine_noire", seuil=45)
