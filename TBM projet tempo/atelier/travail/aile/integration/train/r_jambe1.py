R = [
# cache des fontes dans le dossier de la zone
('''_CACHE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "aile", "jambe"))''',
 '''_CACHE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "aile", "integration", "train"))'''),
('''PATTE = repere((2.04, 0, -.65)''', '''FIN_ALESAGE = "acier_usine"                       # alesage du haut du fut, vu par l'ouverture : plus clair que l'acier sombre, qui paraissait noir dans l'ombre du puits [E] (jamais vu sur un 960)
PATTE = repere((2.04, 0, -.65)'''),
('''    return f, [(interieur, "acier_sombre")]''', '''    return f, [(interieur, FIN_ALESAGE)]'''),
# chape doree et boulon : l'embout noir de la bielle tourne entre ses joues
('''def p_bloc_haut():
    """la bielle de la porte s'incline jusqu'a 25 degres par rapport a la jambe : patte mince, percee pour une rotule, entre les joues de sa chape [E]"""
    return bloc_dore(P(0, BF[1], BF[2]), 1.90, BF[0] + .40, .355, .25, (BF[0], 0, .25), (2.09, .115), H0)
def p_noyau_bielle():
    """noyau de cette rotule, serre par la vis de la chape : il suit la bielle"""
    return revolution([(-.275, .165), (-.19, .165), (0, .258), (.19, .165), (.275, .165)], 12, "inox_poli", seuil=60).T(repere(BF, UZ, UX))''',
 '''def p_bloc_haut():
    """chape cadmiee au bout de l'axe : fond et deux joues de 1,07 in sur 0,67 entre lesquelles tourne l'embout noir de la bielle de porte [M] photo Daher e, [P] photo Daher b ; la fente laisse la bielle s'incliner de 23 degres pendant le repli [E]"""
    M = repere((0, BF[1], BF[2]), UZ, UX); c = adouci([(1.90, -.335), (BF[0] + .40, -.335), (BF[0] + .40, .335), (1.90, .335)], [.05, .14, .14, .05], 45); q = bloc([(1.90, -.33), (2.09, -.33), (2.09, .33), (1.90, .33)], -.32, .32, .012, "cadmium_jaune").T(M)
    for z0, z1 in ((.31, .43), (-.43, -.31)): q = q + bloc(c, z0, z1, .025, "cadmium_jaune", bas=.025).T(M)
    return q + rx([(1.825, .42), (1.825, .57), (1.89, .57), (1.89, .42)], H0[1], H0[2], 24, "noir_satin", ferme=True)      # bague noire ouverte : on voit le bout de l'axe [M] photo Daher e
def p_noyau_bielle():
    """boulon de la chape, noyau de rotule et ses deux entretoises : tete ronde cuivree dans sa coupelle sombre devant [M] photos Daher b et e, ecrou derriere [E]"""
    M = repere(BF, UZ, UX); q = revolution([(-.312, .14), (-.312, .195), (-.19, .165)] + [(z, math.sqrt(.0625 - z * z)) for z in (-.17, -.085, 0, .085, .17)] + [(.19, .165), (.312, .195), (.312, .14)], 14, "inox_poli", seuil=50).T(M)
    q = q + revolution([(.42, .215), (.455, .215), (.47, .20), (.47, .150), (.565, .145), (.59, .115), (.59, .06), (.53, .05), (.53, 0)], 14, None, fins=["noir_satin"] * 3 + ["bronze"] * 5, seuil=30).T(M); return q + vis6(.25, "cadmium_jaune").T(M @ tra(0, 0, -.42) @ rot("X", 180))'''),
('''q = bloc(rect(.50, .74, .07), -.27, .24, .03, "bord_lavande")''', '''q = bloc(rect(.50, .74, .07), -.27, .24, .03, "plastique_ciel")'''),
# flexibles du verin : le second devient une chaine souple
('''    """flexibles hydrauliques : de l'orifice avant au bloc arriere, puis vers la structure au-dessus de l'oeil fixe ; bagues jaune et bleue"""
    A = _al(tv([(2.02, YH, 12.40), (1.98, YH - .02, 11.6), (1.62, YH - .06, 10.2), (1.36, YH - .10, 8.4), (1.36, YH - .10, 6.4), (1.48, YH - .04, 4.6), (1.50, YH, 3.02)])); B = _al(tv([(2.96, -.44, 1.05), (2.96, -.44, .4), (2.86, -.44, -.6), (2.74, -.44, -1.35)])); q = balaye(A, .17, 9, "flexible_noir") + balaye(B, .17, 9, "flexible_noir")
    for Q, s in ((A, 1), (B, 1)): L_ = longueur(Q); p, t = au_long(Q, .62); q = q + bague(p, t, .17, .16, "silicone_bleu", 12, .018, .005); p, t = au_long(Q, .44); q = q + bague(p, t, .17, .16, "jaune_vif", 12, .018, .005)
    return q + raccord(.17, "inox").T(repere(B[-1], B[-1] - B[-2], UY))''',
 '''    """flexible hydraulique de l'orifice avant au bloc arriere, bagues jaune et bleue"""
    A = _al(tv([(2.02, YH, 12.40), (1.98, YH - .02, 11.6), (1.62, YH - .06, 10.2), (1.36, YH - .10, 8.4), (1.36, YH - .10, 6.4), (1.48, YH - .04, 4.6), (1.50, YH, 3.02)])); return balaye(A, .17, 9, "flexible_noir") + _bagues_v(A)


def _bagues_v(Q): return somme([bague(*au_long(Q, d), .17, .16, f, 12, .018, .005) for d, f in ((.62, "silicone_bleu"), (.44, "jaune_vif"))])


def p_flexible_verin():
    """flexible du coude de la valve selectrice au tuyau fixe, derriere la poche : un bout suit le verin, l'autre ne bouge pas"""
    Q = MV.courbe_v(0.0); L_ = longueur(Q); s = np.linspace(0, L_[-1], 13); R = np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1); return balaye(R, .17, 8, "flexible_noir", lg=8.0) + _bagues_v(Q) + raccord(.17, "inox").T(repere(Q[-1], MV.T_TUYAU_V, UY))'''),
('''    a("BLOC_COMPAS_HAUT", p_bloc_haut(), "JAMBE", "Bloc cadmié au bout de l'axe : il porte la bielle de la porte de jambe", "[P] photo Daher e ; [M] position", (9, 0, 6))
    a("BIELLE_NOYAU", p_noyau_bielle(), "BIELLE_PORTE", "Noyau de rotule de la bielle de porte, dans le bloc cadmié", "[E] la photo Daher b ne montre que la chape", (9, 0, 9), ouvert=1)''',
 '''    a("BLOC_COMPAS_HAUT", p_bloc_haut(), "JAMBE", "Chape cadmiée au bout de l'axe : elle porte la bielle de la porte de jambe", "[M] photo Daher e : 1,07 in sur 0,67 ; [P] photo Daher b ; [E] fente et face arrière", (9, 0, 6))
    a("BIELLE_NOYAU", p_noyau_bielle(), "JAMBE", "Boulon de la chape et noyau de rotule : l'embout de la bielle de porte pivote dessus", "[P] tête : photos Daher b et e ; [E] noyau et écrou", (9, 0, 11), ouvert=1)'''),
('''"Flexibles hydrauliques du vérin", "[P] N101NX ; [E] trajet", (0, 7, -15), I, ouvert=1)''',
 '''"Flexible hydraulique du vérin, de l'orifice avant à la valve", "[P] N101NX ; [E] trajet", (0, 7, -15), I, ouvert=1)
    a("FLEXIBLE_VERIN", p_flexible_verin(), "FLEXIBLE_VERIN", "Flexible hydraulique entre la valve du vérin, qui bascule, et la tuyauterie fixe", "[E] trajet ; [P] bagues : N101NX", (-3, 7, -15), I, ouvert=1)'''),
]
