

# ================================================================== 7. verin de train (repere : z le long de l'axe depuis l'oeil fixe, x vers le haut, y vers l'avant ; longueurs mesurees sur la vue de profil AVEX, verin rentre de 19,33 in)
ZV = (G.VERIN_TIGE0 - G.VERIN_FIXE) / np.linalg.norm(G.VERIN_TIGE0 - G.VERIN_FIXE); MV_ = repere(G.VERIN_FIXE, ZV, UY); LV = float(np.linalg.norm(G.VERIN_TIGE0 - G.VERIN_FIXE)); LR = 19.33
PZX = np.array([[0, 1.0, 0, 0], [0, 0, 1.0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])           # contour (z, x) extrude suivant y
PZY = np.array([[0, 0, 1.0, 0], [0, -1.0, 0, 0], [1.0, 0, 0, 0], [0, 0, 0, 1.0]])          # contour (z, -y) extrude suivant x
RI = .56                                                                                  # passage interieur de la tige


def rz(profil, n, fin, **k): return revolution(profil, n, fin, **k).T(MV_)
def coq(profil, n, fin, **k): return rz([(profil[0][0], RI)] + list(profil) + [(profil[-1][0], RI)], n, fin, ferme=True, **k)
def xv(x, y, z, d, h=UX): return MV_ @ repere((x, y, z), d, h)
def tv(L_): return [(MV_ @ np.r_[np.array(p, float), 1])[:3] for p in L_]


def oeil(C, r, demi, zc, fin):
    """plaque d'oeil percee, contour (z, x)"""
    return bloc(C, -demi, demi, .045, fin, bas=.045, trous=[[(zc + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)]]).T(MV_ @ PZX)


def arc(zc, R, a0, a1, n): return [(zc + R * math.cos(math.radians(t)), R * math.sin(math.radians(t))) for t in np.linspace(a0, a1, n)]


def rotule_(zc, R, r, demi):
    """rotule : bague exterieure sertie, noyau spherique perce"""
    M = MV_ @ tra(0, 0, zc) @ repere(O, UY, UX); q = revolution([(-demi - .010, R * .80), (-demi - .010, R - .03), (-demi + .02, R + .02), (demi - .02, R + .02), (demi + .010, R - .03), (demi + .010, R * .80), (demi - .06, R * .77), (-demi + .06, R * .77)], 32, "acier_usine", ferme=True).T(M)
    s = [(z, math.sqrt((R * .80) ** 2 - z * z * .75)) for z in np.linspace(-demi - .02, demi + .02, 7)]; return q + revolution([(-demi - .02, r)] + s + [(demi + .02, r)], 28, "inox_poli", ferme=True, seuil=50).T(M)


def p_verin_corps():
    """corps arriere (oeil fixe) et corps avant, nez de presse-etoupe, plages des boitiers"""
    g = "verin_gris"; t = 37.0 + math.degrees(math.acos(1.315 / math.hypot(1.46, 1.10))); q = oeil([(1.46, -1.10), (1.46, 1.10)] + arc(0, 1.315, t, 360 - t, 34), .80, .50, 0, g)
    q = q + coq([(1.36, 1.05), (1.36, 1.10), (1.40, 1.14), (4.44, 1.14), (4.46, 1.12), (4.50, 1.12), (4.52, 1.135), (5.50, 1.135), (5.53, 1.10)], 44, g) + rz([(1.30, 0), (1.30, .98), (1.44, .98), (1.44, 0)], 16, g)
    q = q + coq([(12.80, 1.08), (12.80, 1.13), (12.86, 1.16), (12.95, 1.185), (15.82, 1.185), (15.90, 1.10)], 44, g) + coq([(15.80, .80), (16.62, .80), (16.76, .70), (16.80, .60)], 36, g)
    for a in (60, 180, 300): q = q + bloc([(15.86, .70), (16.62, .70), (16.62, .84), (16.50, .92), (16.05, 1.12), (15.86, 1.12)], -.12, .12, .03, g, bas=.03).T(MV_ @ rot("Z", a) @ PZX)      # goussets du nez
    for z, l in ((3.18, 1.45), (14.10, 1.35)): q = q + bloc([(z - l / 2 - .14, .70), (z + l / 2 + .14, .70), (z + l / 2, 1.18), (z + l / 2, 1.26), (z - l / 2, 1.26), (z - l / 2, 1.18)], -.52, .52, .05, g, bas=.05).T(MV_ @ PZX)      # plages des boitiers
    return q


def p_verin_tube(): return coq([(5.95, .86), (5.98, .88), (11.42, .88), (11.45, .86)], 44, "verin_bronze")


def p_verin_bagues():
    """bride six pans, bagues claires, fil frein"""
    q = six_pans(2.30, .46, trou=.70, fin="alu_brosse", deux_faces=True, n_trou=24).T(MV_ @ tra(0, 0, 5.56)) + coq([(5.42, 1.09), (5.45, 1.165), (5.55, 1.165), (5.59, 1.10)], 40, "alu_brosse")
    q = q + coq([(11.34, .94), (11.34, 1.06), (11.38, 1.10), (11.62, 1.10), (11.64, 1.06), (11.69, 1.06), (11.71, 1.115), (12.78, 1.115), (12.83, 1.06)], 44, "alu_brosse")
    return q + rz([(11.665 + .03 * math.sin(t), 1.075 + .03 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 6, endpoint=False)], 40, "inox", ferme=True)


def p_verin_contacts():
    """boitiers des contacts : train rentre (arriere, couche) et train verrouille sorti (avant, a tourelle)"""
    b = "gris_boitier"; q = Piece()
    for z, l in ((3.18, 1.45), (14.10, 1.35)):
        q = q + bloc([(a + z, c) for a, c in rect(l + .02, 1.06, .10)], 1.235, 1.37, .025, b).T(MV_ @ PZY)
        for a in (-1, 1):
            for c in (-1, 1): q = q + revolution([(0, 0), (0, .125), (.10, .125), (.125, .10), (.125, .05), (.07, .05), (.07, 0)], 12, "bronze").T(xv(1.35, c * .40, z + a * (l / 2 - .13), UX, UY))
    # boitier arriere : bloc couche, sortie de cable vers l'avant
    q = q + bloc(rect(1.02, .62, .10), 0, .42, .06, b).T(xv(1.34, 0, 3.12, UX, UZ)) + revolution([(-.05, 0), (-.05, .20), (.10, .20), (.10, .235), (.24, .235), (.24, .17), (.52, .17), (.52, 0)], 16, "inox").T(xv(1.56, 0, 3.62, UZ))
    # boitier avant : fonderie, tourelle verticale a vis fendue, connecteur vertical a bague noire [P] photo Daher e
    q = q + bloc(adouci([(-.56, -.34), (.30, -.34), (.52, -.16), (.52, .16), (.30, .34), (-.56, .34)], .10, 30), 0, .56, .07, b).T(xv(1.34, 0, 14.12, UX, UZ))
    q = q + revolution([(.45, 0), (.45, .27), (.86, .25), (.88, .23), (.89, .235), (.905, .255), (1.02, .255), (1.05, .225), (1.05, 0)], 20, b, seuil=25).T(xv(1.36, 0, 14.38, UX, UZ)) + boite((-.20, .20), (-.022, .022), (1.03, 1.062), "acier_sombre").T(xv(1.36, 0, 14.38, UX, UZ) @ rot("Z", 25))
    return q + revolution([(-.05, 0), (-.05, .19), (.14, .19), (.14, .245), (.30, .25), (.30, 0)], 16, "inox").T(xv(1.88, 0, 13.74, UX, UZ)) + revolution([(.27, 0), (.27, .27), (.31, .29), (.56, .29), (.60, .27), (.60, 0)], 16, "noir_satin").T(xv(1.88, 0, 13.74, UX, UZ)) + revolution([(.55, 0), (.55, .165), (.98, .165), (1.02, .13), (1.02, 0)], 14, "bronze").T(xv(1.88, 0, 13.74, UX, UZ))


def p_verin_bouchons():
    q = Piece()
    for z, a in ((2.18, 26), (15.32, 14), (15.05, 188)): q = q + revolution([(1.06, 0), (1.06, .21), (1.215, .21), (1.235, .17), (1.30, .17), (1.33, .13), (1.33, .07), (1.27, .07), (1.27, 0)], 14, "noir_satin").T(MV_ @ tra(0, 0, z) @ rot("Z", a) @ repere(O, UX, UY))
    return q


YH = -.80                                                                                 # les flexibles hydrauliques courent en haut et vers l'arriere du verin
def p_verin_valve():
    """bloc de la valve selectrice, bossage et coude de l'orifice avant, raccords"""
    q = bloc(rect(1.16, 1.02, .09), 0, 1.24, .07, "alu_brosse").T(xv(.92, -.52, 1.98, UX, UZ)) + chc(.30, "visserie", 14).T(xv(1.72, -.52, 1.42, (0, 0, -1)))
    for y, z in ((-.18, 2.42), (-.86, 2.42), (-.18, 1.54), (-.86, 1.54)): q = q + chc(.15, "visserie", 10).T(xv(2.14, y, z, UX))
    q = q + raccord(.16, "inox").T(xv(1.50, YH, 2.52, UZ)) + revolution([(-.4, 0), (-.4, .27), (.02, .27), (.04, .25), (.04, 0)], 18, "verin_gris").T(xv(1.12, YH, 13.32, UX)) + raccord(.16, "inox").T(xv(1.13, YH, 13.32, UX))
    return q + tuyau(tv([(1.60, YH, 13.32), (2.02, YH, 13.32), (2.02, YH, 12.72)]), .13, .30, 10, "inox") + raccord(.16, "inox").T(xv(2.02, YH, 12.86, (0, 0, -1))) + raccord(.16, "inox").T(xv(2.13, -.44, 1.98, UX)) + tuyau(tv([(2.55, -.44, 1.98), (2.96, -.44, 1.98), (2.96, -.44, 1.40)]), .13, .30, 10, "inox") + raccord(.16, "inox").T(xv(2.96, -.44, 1.52, (0, 0, -1)))


def p_verin_flexibles():
    """flexibles hydrauliques : de l'orifice avant au bloc arriere, puis vers la structure au-dessus de l'oeil fixe ; bagues jaune et bleue"""
    A = souple(tv([(2.02, YH, 12.40), (1.98, YH - .02, 11.6), (1.62, YH - .06, 10.2), (1.36, YH - .10, 8.4), (1.36, YH - .10, 6.4), (1.48, YH - .04, 4.6), (1.50, YH, 3.02)]), .6); B = souple(tv([(2.96, -.44, 1.05), (2.96, -.44, .4), (2.86, -.44, -.6), (2.74, -.44, -1.35)]), .5); q = balaye(A, .17, 10, "flexible_noir", bouts=True) + balaye(B, .17, 10, "flexible_noir", bouts=True)
    for Q, s in ((A, 1), (B, 1)): L_ = longueur(Q); p, t = au_long(Q, .62); q = q + bague(p, t, .17, .16, "silicone_bleu", 12, .018, .005); p, t = au_long(Q, .44); q = q + bague(p, t, .17, .16, "jaune_vif", 12, .018, .005)
    return q + raccord(.17, "inox").T(repere(B[-1], B[-1] - B[-2], UY))


def p_verin_faisceau():
    """faisceau des contacts : gaines noires, connecteur multibroche et sa bague rouge, fil gaine en spirale"""
    q = balaye(souple(tv([(2.86, 0, 13.74), (3.08, .02, 13.62), (3.10, .06, 13.20), (2.60, .14, 12.3), (1.95, .20, 11.4), (1.42, .24, 10.4), (1.22, .24, 9.4)]), .45), .125, 9, "gaine_noire") + balaye(souple(tv([(1.56, 0, 4.05), (1.54, .06, 4.7), (1.36, .22, 5.6), (1.20, .30, 6.8), (1.20, .26, 7.6)]), .5), .125, 9, "gaine_noire")
    q = q + balaye(souple(tv([(1.24, .20, 9.6), (1.27, .22, 8.2), (1.22, .24, 7.0), (1.40, .34, 5.8), (1.72, .46, 4.8), (2.06, .52, 4.0), (2.42, .42, 3.0), (2.62, .22, 2.0), (2.78, .10, 1.0), (3.05, .06, .20)]), .55), .22, 10, "gaine_noire")
    q = q + connecteur(.26, .95, "soute_kaki", "gaine_noire", 14, .5).T(xv(1.12, .82, 8.35, UZ)) + revolution([(-.36, 0), (-.36, .20), (-.30, .235), (.02, .235), (.02, 0)], 14, "manchon_rouge").T(xv(1.12, .82, 8.35, UZ))
    q = q + balaye(souple(tv([(1.12, .82, 9.75), (1.16, .74, 10.3), (1.38, .42, 10.9)]), .4), .11, 8, "gaine_noire") + balaye(souple(tv([(1.12, .82, 8.02), (1.16, .70, 7.4), (1.22, .40, 6.8)]), .4), .11, 8, "gaine_noire")
    h = [((.925 if 5.9 < z < 11.3 else 1.19) * math.cos(a), (.925 if 5.9 < z < 11.3 else 1.19) * math.sin(a), z) for z, a in ((4.2 + 8.2 * k / 34, math.radians(200 + 360 * 2.3 * k / 34)) for k in range(35))]
    return q + balaye(np.array(tv(h)), .040, 5, "plastique_blanc")


def p_verin_ligatures():
    """ligatures blanches"""
    q = Piece(); T_ = lambda p: tv([p])[0]
    for z, r, a in ((5.02, 1.135, 200), (6.50, .88, 25), (8.05, .88, 160), (10.55, .88, 30), (12.25, 1.115, 205)): q = q + ligature((0, 0, 0), (0, 0, 1), r, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0), "plastique_blanc", .16, .035).T(MV_ @ tra(0, 0, z))
    for a, b in (((1.24, .235, 7.4), (1.27, .22, 8.2)), ((1.72, .46, 4.8), (1.40, .34, 5.8)), ((2.42, .42, 3.0), (2.06, .52, 4.0)), ((2.62, .22, 2.0), (2.42, .42, 3.0))): q = q + ligature(T_(a), norme(T_(b) - T_(a)), .225, (.2, 1, .3), "plastique_blanc", .15, .03)
    return q


def p_verin_rotule_fixe(): return rotule_(0, .80, D["verin"] / 2 + .012, .50)


ZT = LV - (LR - 17.55)                                                                    # bout visible de la tige, contre l'ecrou dore
def p_verin_tige():
    z0 = 15.35; return rz([(z0, 0), (z0, RI - .04), (z0 + .5, RI - .04), (z0 + .52, .5025), (ZT - .16, .5025), (ZT - .14, .485), (ZT - .11, .485), (ZT - .09, .5025), (ZT - .02, .5025), (ZT, .4825), (ZT, 0)], 36, "chrome")


def p_verin_oeil_tige():
    """oeil de tige dore, filetage, contre-ecrou, rondelle frein a languette rabattue"""
    g = "or_verin"; a, R = 180 - 40, 1.13; p, b = arc(LV, R, a, a, 1)[0], (LV - 1.10, .46); t = lambda s: [((1 - k) ** 2 * p[0] + 2 * k * (1 - k) * (LV - .98) + k * k * b[0], s * ((1 - k) ** 2 * p[1] + 2 * k * (1 - k) * .50 + k * k * b[1])) for k in (.2, .4, .6, .8, 1)]
    q = oeil(arc(LV, R, -a, a, 36) + t(1) + t(-1)[::-1], .79, .50, LV, g) + rz([(ZT - .02, 0), (ZT - .02, .40), (ZT + .60, .40), (ZT + .63, .47), (ZT + .75, .47), (ZT + .75, 0)], 24, g)
    q = q + six_pans(1.20, .30, trou=.38, fin="cadmium_jaune", deux_faces=True, n_trou=12).T(MV_ @ tra(0, 0, ZT + .10) @ rot("Z", 30)) + rz([(ZT + .015, .38), (ZT + .015, .60), (ZT + .075, .60), (ZT + .075, .38)], 24, "inox", ferme=True)
    return q + boite((-.86, -.52), (-.17, .17), (ZT + .02, ZT + .07), "inox", .015).T(MV_) + boite((-.70, -.64), (-.15, .15), (ZT + .05, ZT + .36), "inox", .012).T(MV_)


def p_verin_rotule_tige(): return rotule_(LV, .79, D["verin"] / 2 + .012, .50)


# ================================================================== 8. liste
def pieces():
    L_ = []; I = np.eye(4)

    def a(nom, p, g, lib, ref, ecl, T=None, **k): L_.append(dict(p=p if hasattr(p, "data") else p.T(MJ if T is None else T), nom="JAMBE_" + nom, os_=g, libelle=lib, ref=ref, eclate=ecl, atlas="J", **k))
    a("FUT", p_fut(), "JAMBE", "Fût forgé de la jambe gauche, avec ses deux bras et ses tourillons", "[M] photo Daher b, C-GOWX redressée, AOPA de face ; [P] ouverture arrière du haut : C-GOWX et N101NX (non vérifiée sur un 960)", (0, 0, 0), densite=1.15)
    a("TOURILLONS", p_tourillons(), "JAMBE", "Tourillons avant et arrière : l'axe sur lequel la jambe pivote", "[M] diamètres des cotes ; [E] bouts et écrou", (0, 6, 4))
    a("RACLEUR", p_racleur(), "JAMBE", "Racleur et joint au pied du fût : ils essuient le tube chromé", "[P] photo Daher b", (0, -4, 0))
    a("VIS_FUT", p_vis_fut(), "JAMBE", "Vis laiton de l'âme et graisseur de la patte du compas", "[P] photo Daher b", (-4, 0, 0), niv=1)
    a("BOUCHON_HAUT", p_bouchons(), "JAMBE", "Bouchon de caoutchouc sur la patte du compas supérieur", "[P] photos Daher b et e", (0, 0, 5), niv=1)
    a("AXE_COMPAS_HAUT", p_axe_haut(), "JAMBE", "Axe creux du compas supérieur et ses rondelles", "[M] photo Daher b", (-7, 0, 6))
    a("BLOC_COMPAS_HAUT", p_bloc_haut(), "JAMBE", "Bloc cadmié au bout de l'axe : il porte la bielle de la porte de jambe", "[P] photo Daher e ; [M] position", (9, 0, 6))
    a("CONTACTEUR", p_contacteur(), "JAMBE", "Boîtier du contacteur avion au sol et son embase", "[M] AOPA de face ; [E] profondeur, forme arrière", (8, 0, 0))
    a("CONTACTEUR_POUSSOIR", p_poussoir(), "JAMBE", "Poussoir du contacteur, touché par le levier du compas quand l'amortisseur est détendu", "[P] photo Daher e ; [E] détail", (8, -2, 0), niv=1)
    a("CONDUIT_FREIN", p_conduit(), "JAMBE", "Conduit annelé du frein, fixé devant le fût", "[P] photo Daher b ; [E] trajet au-dessus de la fenêtre", (5, 3, 9))
    a("CONDUIT_CONTACTEUR", p_conduit_elec(), "JAMBE", "Conduit électrique du contacteur, qui passe par l'extérieur du fût", "[M] AOPA de face ; [E] profondeur", (11, 2, 4))
    a("COLLIERS_FUT", p_colliers(), "JAMBE", "Cale bleu clair et colliers des conduits", "[P] photos Daher b et e", (7, 0, 11))
    a("FLEXIBLE_FREIN", p_flexible(), "FLEXIBLE_FREIN", "Flexible de frein : boucle libre qui suit l'enfoncement de l'amortisseur", "[P] photos Daher b et e", (6, 0, 13), densite=1.1)
    a("VALVE_HAUT", p_valve_haut(), "JAMBE", "Valve de gonflage du haut du fût, bouchon jaune", "[P] C-GOWX, N101NX", (0, 2, 9), niv=2)
    a("PLAQUE_BRAS", p_plaque_rivets(), "JAMBE", "Plaque d'identification rivetée au sommet des bras", "[P] C-GOWX", (6, 0, 4), niv=1, densite=1.4)
    a("BOULON_VERIN", p_boulon_verin(), "JAMBE", "Boulon creux de l'œil de tige du vérin, écrou crénelé doré et goupille", "[P] photo AVEX arrière", (0, 0, -9))
    a("CHROME", p_chrome(), "COULISSE", "Tube coulissant chromé de l'amortisseur", "[M] diamètre 2,70 in, photo Daher b", (0, -9, 0))
    a("PISTON", p_piston(), "COULISSE", "Tête du tube coulissant, visible par l'ouverture arrière du fût", "[P] N101NX, C-GOWX ; [E] gorges", (0, 14, 0), densite=.7)
    a("FOURCHE", p_fourche(), "COULISSE", "Collier et demi-fourche extérieure qui portent la roue", "[M] cotes de la fourche, AOPA de face, photo Daher b", (0, -13, 0), densite=1.1)
    a("ESSIEU", p_essieu(), "COULISSE", "Essieu creux et son bout fileté, côté fuselage", "[M] diamètres Parker 40-489 ; [E] bout et alésage", (-12, -13, 0), ME)
    a("JOINT_COLLIER", p_joint_collier(), "COULISSE", "Joint noir entre le tube chromé et le collier", "[P] photo Daher b", (0, -11, 0), ME)
    a("VALVE_BAS", p_valve_bas(), "COULISSE", "Valve de gonflage du collier, bouchon jaune", "[P] photo AVEX arrière", (-6, -13, -5), ME, niv=2)
    a("BOUCHONS_BAS", p_bouchons_bas(), "COULISSE", "Bouchons de caoutchouc du collier", "[P] photos Daher b, AVEX arrière", (0, -15, 5), ME, niv=1)
    a("AXE_COMPAS_BAS", p_axe_bas(), "COULISSE", "Axe creux du compas inférieur et ses rondelles", "[M] photo Daher b", (-7, -13, 6))
    a("BLOC_COMPAS_BAS", p_bloc_bas(), "COULISSE", "Bloc cadmié au bout de l'axe bas : il porte le collier du flexible", "[P] photos Daher b et e", (9, -13, 6))
    a("COLLIER_FLEXIBLE", p_pince(), "COULISSE", "Collier à patte du flexible de frein", "[P] photos Daher b et e", (11, -13, 9))
    a("FLEXIBLE_FOURCHE", p_flexible_bas(), "COULISSE", "Flexible de frein le long de la fourche et son embout serti", "[P] photo Daher b", (8, -14, 9))
    a("BAGUES_FLEXIBLE", p_bagues(), "COULISSE", "Bagues bleue et jaune et bride du flexible", "[P] photo Daher b ; [E] bride", (8, -14, 9), niv=1)
    a("COMPAS_HAUT", p_compas_h(), "COMPAS_H", "Compas supérieur forgé, avec l'anneau guide du flexible et le levier du contacteur", "[M] photo Daher b ; [P] photo Daher e ; [E] levier", (0, 0, 9), densite=1.25)
    a("COMPAS_BAS", p_compas_b(), "COMPAS_B", "Compas inférieur forgé : il empêche la roue de tourner autour du tube", "[M] photo Daher b", (0, -10, 9), densite=1.25)
    a("BAGUES_HAUT", p_bagues_h(), "COMPAS_H", "Bagues des pieds, vis et fil de masse du compas supérieur", "[P] photo Daher b", (0, 0, 9), I, niv=1)
    a("BAGUES_BAS", p_bagues_b(), "COMPAS_B", "Bagues des pieds et vis du compas inférieur", "[P] photo Daher b", (0, -10, 9), I, niv=1)
    a("SOMMET_COMPAS", p_sommet(), "COMPAS_B", "Boulon du sommet des compas : bagues d'acier et chapeau", "[M] photo Daher b", (4, -5, 14), I)
    a("VERIN_CORPS", p_verin_corps(), "VERIN_CORPS", "Corps du vérin de train : il rentre la jambe et la verrouille sortie", "[M] vue de profil AVEX", (0, 0, -12), I)
    a("VERIN_TUBE", p_verin_tube(), "VERIN_CORPS", "Tube bronze du vérin de train", "[M] vue de profil AVEX", (0, 0, -12), I)
    a("VERIN_BAGUES", p_verin_bagues(), "VERIN_CORPS", "Bride à six pans et bagues d'assemblage du vérin", "[M] vue de profil AVEX", (0, 0, -12), I)
    a("VERIN_CONTACTS", p_verin_contacts(), "VERIN_CORPS", "Boîtiers des contacts : train verrouillé sorti, train rentré", "[P] AVEX, photo Daher e", (0, 4, -12), I)
    a("VERIN_BOUCHONS", p_verin_bouchons(), "VERIN_CORPS", "Orifices bouchonnés du vérin", "[P] AVEX", (0, 3, -12), I, niv=1)
    a("VERIN_VALVE", p_verin_valve(), "VERIN_CORPS", "Valve sélectrice et raccords hydrauliques du vérin", "[P] AVEX, N101NX ; [E] coudes", (0, 5, -15), I)
    a("VERIN_FLEXIBLES", p_verin_flexibles(), "VERIN_CORPS", "Flexibles hydrauliques du vérin", "[P] N101NX ; [E] trajet", (0, 7, -15), I)
    a("VERIN_FAISCEAU", p_verin_faisceau(), "VERIN_CORPS", "Faisceau électrique du vérin et son connecteur", "[P] AVEX, photo Daher e ; [E] trajet", (0, 6, -12), I)
    a("VERIN_LIGATURES", p_verin_ligatures(), "VERIN_CORPS", "Ligatures blanches du faisceau", "[P] AVEX", (0, 0, -12), I, niv=1)
    a("VERIN_ROTULE_FIXE", p_verin_rotule_fixe(), "VERIN_CORPS", "Rotule de l'œil fixe du vérin, sur le longeron arrière", "[M] AVEX", (0, 0, -8), I)
    a("VERIN_TIGE", p_verin_tige(), "VERIN_TIGE", "Tige chromée du vérin de train", "[M] AVEX", (0, 0, -12), I)
    a("VERIN_OEIL", p_verin_oeil_tige(), "VERIN_TIGE", "Œil de tige doré, contre-écrou et rondelle frein", "[M] AVEX", (0, 0, -12), I)
    a("VERIN_ROTULE_TIGE", p_verin_rotule_tige(), "VERIN_TIGE", "Rotule de l'œil de tige, sur le bossage du fût", "[M] AVEX", (0, 0, -15), I)
    return L_


# ================================================================== 9. etiquettes
def _d(nom, sur, o, n, x, l, h, libelle, ref, **k): return dict(nom=nom, sur=sur, o=tuple(float(v) for v in o), n=tuple(float(v) for v in n), x=tuple(float(v) for v in x), l=l, h=h, forme="rect", libelle=libelle, ref=ref, **k)


_np, _nc = P(-.9994, 0, .035), _az(257); _nv = lambda v: MV_[:3, :3] @ norme(np.array(v, float))
DECORS = [
    _d("placard_pression", "JAMBE_FUT", BASE + P(0, .98, 0) + _np * 2.22, _np, np.cross(UY, _np), 2.05, .80, "Placard : pression des pneus du train principal", "[P] photo Daher b"),
    _d("plaque_verin", "JAMBE_VERIN_CORPS", tv([(-.40, 1.07, 2.92)])[0], _nv((-.35, .94, 0)), _nv((0, 0, 1)), 2.55, 1.32, "Plaque du vérin de train Hydro Leduc", "[P] AVEX"),
    _d("plaque_collier", "JAMBE_FOURCHE", G.ESSIEU + P(0, 11.78, 0) + _nc * 2.17, _nc, np.cross(UY, _nc), 1.05, .70, "Plaque du tube coulissant, à bord noir", "[P] photo AVEX arrière"),
    _d("plaque_bras", "JAMBE_PLAQUE_BRAS", BASE + P(mil(13.02) + .347, 12.98, 13.02), UX, (0, 0, -1), 1.0, .54, "Plaque d'identification de la jambe", "[P] C-GOWX", plat="mediane"),
]
