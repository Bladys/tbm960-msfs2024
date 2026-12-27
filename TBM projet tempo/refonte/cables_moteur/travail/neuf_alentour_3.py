# @avant alternateur_secours
def _branche_alternateur(P):
    """Axe de la branche de la grosse tresse P qui recoit les cables de l'alternateur de secours : elle quitte la tresse sous un lien, descend derriere le bras du bati (recule de 0,5 in vers le moteur), puis file vers la cloison."""
    S_ = lambda s, phi, d: _sur_bras(_struts(1)["haut"], s, phi, d); a, _ = au_long(P, _pres(P, S_(53.05, 75, .9))); a2, _ = au_long(P, _pres(P, S_(53.75, 60, .9)))
    import pieces_moteur as PM
    return PM.chemin([a2 + np.array([-.10, -.30, 0]), a + np.array([-.14, -.36, 0]), V(14.85, 8.5, 52.55), V(14.88, 7.72, 52.36), V(14.95, 6.34, 52.42), V(14.98, 4.89, 52.58), V(14.95, 3.41, 52.65), V(14.85, 1.8, 52.60), V(14.2, .2, 53.0), V(12.6, -.9, 53.9), V(11.2, -2.4, 55.2), V(10.75, -5.0, 57.0), V(10.7, -7.2, 60.0), V(10.7, -7.6, 64.0), V(10.7, -7.6, 70.9)], .19)


# @avant alternateur_secours
def _prise_dem_alt():
    """Petite prise du flanc du demarreur, au bout du fil de l'alternateur de secours [E] : repere, z vers la gauche, x vers l'avant."""
    return repere(pe(AXE_DEM[0] + 3.0, AXE_DEM[1] - .08, 65.15), (1, 0, 0), (0, 0, 1))


# @avant alternateur_secours
def _teinte(p, test, fin):
    """Donne la finition fin aux faces dont le centre verifie test(centres)."""
    v = np.asarray(p.v, float); ok = test(np.array([v[list(f)].mean(0) for f in p.f])); p.m = [fin if b else m for m, b in zip(p.m, ok)]; return p


def alternateur_secours():
    """Alternateur de secours [F] : il donne le courant de bord si le demarreur-generateur tombe en panne ; la courroie etroite l'entraine. Carter avant gris a huit ouies, sillon et fil frein ; stator noir feuillete ; carter arriere a deux oreilles ; quatre tirants ; ventilateur de tole ; poulie doree ; bornes coiffees de noir, vernis rouge. Ses gros cables entrent dans la branche de la tresse verte, le petit va au demarreur."""
    import pieces_moteur as PM
    M = _axe(AXE_ALT, S_ALT); f = "alu_sable"; l = lambda *q: (M @ np.array([*q, 1.0]))[:3]; P_ = PM.plein
    # carter avant : jante, face percee de huit ouies sur un fond sombre, palier
    W = [[(1.98 * math.cos(a) + u * math.cos(a) - v * math.sin(a), 1.98 * math.sin(a) + u * math.sin(a) + v * math.cos(a)) for u, v in rect(.32, .62, .10, 0, 0, pas=45)][::-1] for a in np.radians([15, 165, 195, 225, 255, 285, 315, 345])]
    p = extrusion(cercle(0, 0, 2.545, 48), 54.42, 54.56, W, f).T(M) + revolution([(54.60, 2.52), (54.25, 2.54), (54.22, 2.60), (54.31, 2.66), (56.16, 2.66), (56.20, 2.55)], 48, f, seuil=30, ferme=True).T(M) + P_([(53.95, .74), (53.99, .81), (54.33, .81), (54.43, 1.55)], 26, "alu_brut", seuil=30).T(M) + P_([(54.62, 2.50), (54.64, 2.50)], 14, "interieur_noir").T(M)
    p = p + balaye(np.array([l(*polaire(2.657, a), 55.11) for a in range(80, -81, -10)]), .013, 5, "acier_sombre")
    # stator : paquet de toles noir, douze cordons de soudure
    p = p + P_([(56.18, 2.585), (57.32, 2.585)], 48, "noir_satin", seuil=30).T(M) + somme([boite((2.55, 2.60), (-.022, .022), (56.2, 57.30), "acier_sombre").T(M @ rot("Z", 30 * i + 20)) for i in range(12) if not 100 < 30 * i + 20 < 180])
    p = p + P_([(57.27, 2.55), (57.31, 2.73), (58.05, 2.74), (58.12, 2.93), (58.36, 2.92), (58.40, 2.60), (58.42, 1.9)], 44, f, seuil=26).T(M)
    # tirants : bossage avant et son ecrou, filetage, tige lisse, bossage arriere et la tete
    for a in (83, 170, 258, 348):
        q = polaire(3.0, a); r = polaire(2.45, a)
        p = p + bloc(enveloppe([(*q, .27), (*r, .44)], 12), 55.50, 56.22, .05, f, bas=.09).T(M) + bloc(enveloppe([(*q, .33), (*r, .52)], 10), 57.98, 58.34, .05, f).T(M)
        p = p + P_([(56.2, .15)] + [(56.24 + .035 * i + d, w) for i in range(6 if a == 83 else 0) for d, w in ((0, .135), (.018, .155))] + [(56.46, .15), (57.99, .15)], 10, "alu_brut", seuil=70).T(M @ tra(*q)) + PM.boulon(.17, .15, .12).T(M @ tra(*q, 55.50) @ rot("X", 180)) + tige(-.13, .13, .022, 5, "inox", 0).T(M @ tra(*q, 55.25) @ rot("Z", a) @ rot("X", 90)) + PM.boulon(.18, .15, 0).T(M @ tra(*q, 58.34))
    # oreille de reglage ou s'attache la bielle verte ; pivot du haut : bras, vis a tete freinee, rondelles
    I = np.linalg.inv(M); q = (I @ np.array([OREILLE_ALT[0], OREILLE_ALT[1], 0, 1]))[:2]; a = math.degrees(math.atan2(q[1], q[0])); z0, z1 = 57.67 - S_ALT, 58.12 - S_ALT
    p = p + bloc(enveloppe([(*q, .42), (*polaire(2.30, a), .95)], 16), z0, z1, .05, f, bas=.05).T(M) + _tete_hexa(.31, .16, "acier_sombre", ((.21, .04),)).T(M @ tra(*q, z1)) + tige(.19, .27, .085, 10, "acier_sombre").T(M @ tra(*q, z1))
    q = polaire(3.05, -3); p = p + bloc(enveloppe([(*q, .46), (*polaire(1.9, -3), 1.15)], 16), 57.62, 58.30, .07, f, bas=.07).T(M) + (_tete_hexa(.52, .24, "cadmium_jaune", ((.36, .06), (.42, .34)), "bronze")).T(rot("X", 180)).T(M @ tra(*q, 57.62)) + (_tete_hexa(.50, .26, "cadmium_jaune", ((.36, .06), (.31, .05))) + tige(.36, .58, .14, 10, "cadmium_jaune")).T(M @ tra(*q, 58.30))
    p = p + balaye(souple([l(q[0] + .26, q[1] + .02, 57.08), l(q[0] + .10, q[1] + .34, 57.0), l(q[0] - .25, q[1] + .52, 56.75), l(q[0] - .62, q[1] + .62, 56.55)], .15), .026, 5, "visserie")
    # fil coude, au ras du ventilateur [V] (865d, 874), de l'oreille au tirant du haut : frein de leurs ecrous [E]
    p = p + PM.fil_souple([V(15.80, 7.10, 58.28), V(15.68, 6.94, 58.50), V(15.65, 6.93, 58.86), V(15.65, 6.86, 58.91), V(15.65, 6.48, 58.88), V(15.66, 5.90, 58.78), V(15.76, 5.78, 58.45), V(15.82, 5.74, 58.16)], .022, 6, "inox", .12)[0]
    # ventilateur : disque plein a bord clair, pales triangulaires repliees vers le carter
    for k in range(9):
        N = M @ rot("Z", 40 * k + 14); p = p + extrusion([(2.05, 58.56), (2.84, 58.64), (2.86, 59.02), (1.75, 59.02)], -.022, .022, fin="acier_sombre").T(N @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p + _teinte(P_([(59.00, 2.86), (59.05, 2.92), (59.10, 2.84)], 48, "acier_sombre", seuil=30), lambda c: (np.hypot(c[:, 0], c[:, 1]) > 2.83) & (c[:, 2] > 59.05), "alu_brut").T(M) + P_([(58.4, .82), (59.70, .82)], 20, "acier_sombre").T(M)
    # poulie doree [F] : flasque avant a deux filets, gorge noire de la courroie, flasque arriere de R 1.44 creuse en cone autour de l'ecrou
    M = _axe(AXE_ALT, 0); e = S_COURROIES[1]; g = "or_anodise"
    p = p + P_([(58.80, 1.50), (58.85, 1.60), (59.00, 1.60), (59.035, 1.53), (59.07, 1.60), (59.20, 1.60), (59.235, 1.53), (59.27, 1.58), (59.38, 1.52), (e - .22, 1.32)], 36, g, seuil=30).T(M) + P_([(e - .24, 1.32), (e - .20, 1.16), (e + .20, 1.16), (e + .26, 1.30)], 32, "gaine_noire", seuil=30).T(M)
    p = p + P_([(e + .24, 1.30), (e + .30, 1.43), (e + .40, 1.44), (e + .425, 1.39), (e + .45, 1.44), (e + .62, 1.43), (e + .63, 1.24), (e + .42, .62)], 36, g, seuil=30).T(M) + (P_([(-.06, .44), (.10, .42)], 18, "acier_usine") + six_pans(.88, .40, fin="visserie", z0=.09, deux_faces=True) + tige(.45, .70, .27, 12, "visserie")).T(M @ tra(0, 0, e + .38)) + aux(PM.tete_vis(.08, 8, "rouge_vif"), [polaire(1.0, 35)], e + .555).T(M)
    # bornes avant [V] (vue 892) : plaque isolante, deux coudes de caoutchouc noir sur leurs goujons vernis de rouge ; leurs cables et celui du gros goujon entrent dans la branche de la tresse sous un manchon
    M = _axe(AXE_ALT, S_ALT); av = np.array([0, 0, 1.0]); X2 = _branche_alternateur(np.array(allege(souple(_grosse_tresse(), .5), 7, 6.0))); jb = _depuis(X2, V(14.98, 3.6, 52.5)); jh = _depuis(X2, V(14.85, 8.45, 52.55))
    sect = lambda a0, a1, r0, r1, n: [polaire(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [polaire(r0, a1 - (a1 - a0) * i / 3) for i in range(4)]
    p = p + bloc(sect(26, 87.5, 1.78, 2.52, 5), 54.32, 54.43, .02, "noir_satin", bas=.02).T(M)
    for a, R, v, k, vers in ((40, 2.22, (-.62, -.55, .10), .95, 1), (57, 2.12, (-.85, -.25, .12), .70, 0)):
        q = polaire(R, a); N = M @ tra(*q, 54.34) @ rot("X", 180); b = l(*q, 54.34); v = norme(v)
        p = p + P_([(-.10, .20), (.06, .19)], 10, "visserie").T(N) + P_([(.05, .20), (.14, .195)], 10, "rouge_vif").T(N) + P_([(.13, .20), (.22, .325), (.37, .325), (.38, .305), (.56, .30)], 16, "gaine_noire", seuil=40).T(N)
        c = b + av * .54; w = c + av * .20 + v * (.40 + .3 * k); p = p + balaye(np.array([c - av * .02, c + av * .12 + v * .03, c + av * .19 + v * .16, c + av * .20 + v * .40, w]), [.30, .29, .27, .22, .15], 14, "gaine_noire")
        if vers: t = au_long(X2, jb)[1]; o = au_long(X2, jb)[0] + np.array([-.13, 0, .10]); p = p + PM.fil_souple([w - v * .1, w + v * .42, V(14.02, 5.78, 52.95), V(14.60, 5.05, 52.62), o - t * .55, o, o + t * .35], .10, 10, "gaine_noire")[0]
        else: p = p + PM.fil_souple([w - v * .1, w + v * .35, V(15.36, 4.55, 53.20), V(15.42, 3.55, 53.15), V(14.95, 2.75, 53.2), V(14.25, 2.05, 53.62), V(13.93, 1.905, 54.06)], .10, 10, "gaine_noire")[0]
    # gros goujon : cosse du cable a gaine blanche brunie au bout, cosse du cable noir, ecrous vernis de rouge
    q = polaire(2.24, 80); N = M @ tra(*q, 54.40) @ rot("X", 180); b = l(*q, 54.40); z = np.array([0, 0, 1.0])
    p = p + tige(-.1, .62, .115, 10, "visserie").T(N) + P_([(0, .28), (.06, .28), (.07, .25)], 16, "cadmium_jaune").T(N) + PM.boulon(.225, .17, 0).T(N @ tra(0, 0, .16)) + P_([(.385, .17), (.41, .16), (.42, .125), (.52, .125)], 10, "rouge_vif").T(N)
    h = norme((-.02, 1, 0)); c = b + z * .10; k = norme((-.10, -1, 0)); r = c + z * .025
    p = p + bloc(enveloppe([(0, 0, .20), (.42, 0, .11)], 12), -.02, .02, 0, "nickel").T(repere(c - z * .02, z, h)) + bloc(enveloppe([(0, 0, .20), (.40, 0, .11)], 12), -.02, .02, 0, "nickel").T(repere(c + z * .025, z, k))
    o, t = au_long(X2, jh); o = o + np.array([.05, 0, -.16]); w = [c + h * .30, c + h * .36 + z * .10, V(15.01, 6.16, 53.60), V(14.95, 7.0, 53.32), V(14.90, 7.81, 53.05), o + t * .10, o - t * .55]; p = p + balaye(souple(w[:3], .12), .055, 7, "tresse_metal")          # droit, sous le bras superieur [V] (865d, 874)
    p = p + PM.fil_souple(w[2:], .155, 14, "cable_blanc")[0] + balaye(np.array([w[2] - (w[3] - w[2]) * .03, w[2] + (w[3] - w[2]) * .55]), .168, 14, "mastic_creme")
    o, t = au_long(X2, jb); o = o + np.array([.15, 0, .13]); w = [r + k * .30, r + k * .52 + z * .06, r + k * .82 + z * .26, r + k * 1.25 + z * .50, r + k * 1.80 + z * .66, o, o + t * .40]; k_ = np.array(souple(w[:4], .15)); p = p + balaye(k_, np.interp(np.linspace(0, 1, len(k_)), (0, .15, .25, .62, .70, 1), (.10, .145, .155, .15, .165, .125)), 12, "gaine_noire") + PM.fil_souple(w[2:], .115, 12, "gaine_noire")[0]
    # couvercle noir lisse sur la face avant du carter, bossage du bas et deux vis zinguees [F] (vue 892)
    p = p + bloc(adouci(sect(89, 148, 1.75, 2.52, 9), .05), 53.98, 54.43, .035, "noir_brillant", bas=.035).T(M) + bloc(adouci(sect(112, 143, 1.85, 2.44, 5), .08), 53.78, 54.02, .06, "noir_satin", bas=.06).T(M)
    for a, r_, z_ in ((95, 2.38, 53.98), (138, 2.26, 53.78)): p = p + (six_pans(.24, .13, fin="visserie", z0=.02) + P_([(-.01, .17), (.02, .17)], 12, "visserie")).T(M @ tra(*polaire(r_, a), z_) @ rot("X", 180))
    # deux capuchons rouge sombre couches bout a bout sous le carter avant [F] (vues 877 et 906) : raccord du fil qui va a la petite prise du demarreur
    a, b = V(13.95, 1.90, 54.05), V(12.0, 2.0, 54.25); N = repere(a, b - a); L = float(np.linalg.norm(b - a)); p = p + P_([(-.05, .17), (.03, .19)], 14, "cable_blanc").T(N)
    for z0, z1 in ((.03, L * .46), (L * .50, L)): p = p + P_([(z0, .20), (z1 - .05, .205), (z1, .175)], 14, "gaine_rouge", seuil=40).T(N)
    K = _prise_dem_alt(); X4 = lambda *q: (K @ np.array([*q, 1.0]))[:3]; u = .20
    return p + tige(L * .40, L * .56, .15, 12, "interieur_noir").T(N) + PM.fil_souple([b - norme(b - a) * .05, b + norme(b - a) * .5, V(11.45, 1.86, 54.75), V(10.2, 1.55, 55.9), V(9.05, 1.30, 57.2), V(8.72, 1.22, 58.4), V(8.45, 1.18, 60.3), V(8.0, 1.22, 62.1), V(7.85, 1.30, 62.7), X4(1.6, 0, 2.85 * u), X4(.95, 0, 2.85 * u)], .10, 10, "gaine_noire")[0] + PM.bride_coussin(V(8.72, 1.22, 58.4), (0, 0, 1), .10, (-1, 0, 0), lp=.62, l=.34, n=10, vis=False) + PM.bride_coussin(V(7.85, 1.30, 62.7), (0, 0, 1), .10, (-1, .1, 0), lp=.72, l=.34, n=10, vis=False)      # deux colliers : bord du boitier d'accessoires, collier du demarreur ; il passe sous le brin de la courroie etroite


def courroies():
    """Courroies : la large, plate, mene le compresseur de climatisation ; l'etroite, devant elle, l'alternateur de secours."""
    p = Piece()
    for c, r, rd, s, l, e in ((AXE_CLIM, 2.12, 2.57, S_COURROIES[0] - .04, .47, .13), (AXE_ALT, 1.18, R_ALT_DEM, S_COURROIES[1], .20, .15)):
        a = [(*AXE_DEM, rd), (*c, r)]; p = p + garde_sens(bloc(enveloppe([(x, y, q + e) for x, y, q in a], 44), A_S - s - l, A_S - s + l, .022, "gaine_noire", bas=.022, trous=[enveloppe(a, 44)[::-1]]))
    return p


def demarreur_generateur():
    """Demarreur-generateur, sur la semelle gauche du boitier d'accessoires : il lance la turbine, puis fournit le courant de bord. Devant lui, sur le meme axe, la poulie cannelee de l'alternateur puis la large poulie du compresseur. Bornier a quatre goujons, cloisons isolantes et deux capuchons rouges ; deux prises sur le dessus pour les petites tresses vertes, une au flanc pour le fil de l'alternateur de secours."""
    import pieces_moteur as PM
    M = repere(pe(*AXE_DEM, 0), (0, 0, -1), (0, 1, 0)); g = [(59.60, 1.42), (59.63, 1.47), (59.68, 1.47)]; P_ = PM.plein; X4 = lambda *q: (M @ np.array([*q, 1.0]))[:3]
    for i in range(7):                                                                                                        # sept gorges argent brillant [F] (vue 877)
        g += [(59.725 + .112 * i, 1.375), (59.780 + .112 * i, 1.49)]
    p = P_(g + [(60.50, 1.40), (60.52, 1.50), (60.60, 1.48)], 34, "alu_brut", seuil=20).T(M) + P_([(60.62, 2.55), (60.63, 2.66), (60.65, 2.70), (60.67, 2.70), (60.69, 2.55), (61.66, 2.55), (61.68, 2.70), (61.74, 2.68), (61.80, 2.1), (63.48, 2.0)], 40, "acier_sombre", seuil=30).T(M)
    # collier en V qui serre le demarreur sur son adaptateur : gorge, bande, deux tourillons, vis en T et ecrou
    N = repere(X4(0, 0, 63.95), (0, 0, -1), (.2, 1, 0)); f = "inox"
    p = p + revolution([(-.25, 2.50), (-.25, 2.66), (-.13, 2.84), (.13, 2.84), (.25, 2.66), (.25, 2.50)], 36, f, seuil=25, ferme=True).T(N) + PM.anneau(-.09, .09, 2.83, 2.89, 36, f).T(N)
    p = p + somme([boite((2.80, 3.10), (c * .25 - .05, c * .25 + .05), (-.12, .12), f).T(N) for c in (1, -1)]) + (tige(-.42, 1.05, .06, 7, "acier_usine", 0) + six_pans(.27, .16, fin="visserie", z0=.32) + P_([(-.40, .12), (-.30, .12)], 8, f)).T(N @ tra(3.0, 0, 0) @ rot("X", -90))
    # corps d'acier peint, huit vis de poles, bague avant
    p = p + P_([(63.6, 2.0), (63.75, 2.62), (64.2, 2.72), (64.25, 2.95), (64.5, 3.02), (68.4, 3.02), (68.5, 2.94)], 44, "peinture_noire", seuil=25).T(M)
    for a in (35, 80, 125, 215):
        for e in (65.75, 67.7): p = p + (P_([(-.03, .17), (.045, .16)], 10, "visserie") + boite((-.10, .10), (-.018, .018), (.03, .048), "interieur_noir")).T(repere(X4(*polaire(3.02, a), e), M[:3, :3] @ np.array([*polaire(1, a), 0]), (0, 0, 1)))
    p = p + aux(PM.boulon(.17, tige_=0, rondelle=False).T(rot("X", 180)), [polaire(2.80, 45 * i + 10) for i in range(8)], 64.24).T(M)
    # flasque arriere : douze ouies vraies entre deux couronnes, fond sombre
    al = "alu_brut"; p = p + P_([(68.45, 2.84), (69.35, 2.84)], 20, "interieur_noir").T(M) + revolution([(68.46, 2.80), (68.46, 3.02), (68.50, 3.05), (68.66, 3.05), (68.66, 2.80)], 44, al, seuil=30, ferme=True).T(M) + P_([(69.22, 2.90), (69.23, 3.04), (69.34, 3.05), (69.42, 2.90), (69.45, 2.5), (69.9, 2.2), (70.45, 1.4)], 44, al, seuil=30).T(M)
    s = [polaire(3.035, a) for a in (-6, 0, 6)] + [polaire(2.78, a) for a in (6, 0, -6)]; p = p + somme([extrusion(s, 68.64, 69.26, fin=al).T(M @ rot("Z", 30 * i)) for i in range(12)]) + aux(PM.tete_vis(.14, 6), [polaire(2.70, 45 * i) for i in range(8)], 69.43).T(M)
    # adaptateur vert de la semelle (couronne pleine et ses vis) et petit carter beige, visibles entre l'alternateur et le caisson
    p = p + P_([(57.75, 3.85), (59.10, 3.74), (59.30, 3.62), (59.38, 3.42)], 44, "vert_fonderie", seuil=30).T(M) + aux(PM.creuse(.17), [polaire(3.0, 45 * i + 20) for i in range(8)], 59.37).T(M)
    p = p + bloc(adouci([(6.2, 3.3), (8.35, 3.3), (8.35, 5.15), (6.2, 5.6)], .30, 30), 58.10, 59.62, .12, "boitier_beige").T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])) + aux(PM.creuse(.13), [(8.05, -3.6), (8.05, -4.85), (6.6, -5.1)], 59.62).T(np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]))
    # bornier lateral : socle isolant, cloisons entre les bornes, goujons ; les deux bornes positives ont un capuchon rouge, les deux autres montrent leur ecrou
    N, G = _bornes_demarreur(); n = "noir_satin"; p = p + bloc(rect(3.1, 2.0, .2, pas=45), 2.6, 3.35, .06, n).T(N) + somme([boite((x - .04, x + .04), (-.55, .92), (3.30, 3.76), n).T(N) for x in (-.735, 0, .735)]) + aux(PM.creuse(.11), [(x, -.78) for x in (-1.3, 1.3)], 3.35).T(N)
    for i, K in enumerate(G):
        if i in (0, 2): p = p + PM.capuchon(.35, .66, "silicone_rouge", 14, .23 if i < 2 else .20, 45).T(K @ rot("Z", 90))
        else: p = p + tige(-.05, .66, .13, 9, "cuivre").T(K) + PM.boulon(.25, .20, 0).T(K @ tra(0, 0, .068)) + P_([(.32, .15), (.38, .14)], 9, "rouge_vif").T(K)
    K = _prise_dem_alt(); p = p + PM.fiche(.20, .10, 11, vis=False, coudee=.95, fine=False).T(K)
    return p + bloc(rect(1.9, 1.2, .1), 2.90, 3.05, .015, "plaque_grise").T(repere(X4(0, 0, 66.4), (.98, -.2, 0), (0, 0, -1)))


def vanne_cloison():
    """Vanne noire verticale fixee a la cloison derriere le montant [V], sa plaque, son raccord a ressort de rappel, sa ferrure verte. Fonction exacte non identifiee ; [E] robinet coupe-feu du carburant."""
    import pieces_moteur as PM
    M = repere(V(17.3, 5.75, 67.95), (0, 1, 0), (0, 0, -1)); f = "noir_brillant"; P_ = PM.plein
    p = P_([(-.35, .34), (-.02, .38), (0, .56), (.06, .62), (1.55, .62), (1.64, .50), (1.66, .40), (1.80, .38)], 26, f, seuil=35).T(M) + six_pans(.62, .28, fin="acier_sombre", z0=1.78).T(M) + six_pans(.42, .20, fin="bronze", z0=2.05).T(M)
    p = p + PM.anneau(.62, .70, .60, .645, 22, "acier_sombre").T(M) + PM.anneau(1.36, 1.44, .60, .645, 22, "acier_sombre").T(M)
    p = p + ressort_simple(M @ tra(0, 0, 2.24), .17, .032, 1.05, 6) + tige(2.22, 3.35, .075, 8, "inox").T(M) + P_([(3.27, .18), (3.44, .20), (3.50, .13)], 14, "inox_poli").T(M)
    p = p + bloc(rect(1.15, .95, .10, 0, -.85), .56, .64, .01, "noir_satin").T(repere(M[:3, 3], (.88, 0, .47), (-.47, 0, .88)))
    # platine creme a l'arriere, ferrure verte vers la cloison
    p = p + boite((16.75, 16.86), (5.6, 8.9), (A_S - 69.2, A_S - 68.0), "boitier_beige", .02) + aux(PM.creuse(.12), [(0, 0), (0, .85)], 0).T(repere(V(16.86, 7.3, 68.35), (1, 0, 0), (0, 0, 1)))
    p = p + PM.bride_coussin(V(17.3, 6.75, 67.95), (0, 1, 0), .62, (-.55, 0, -.83), lp=.10, l=.30, ep=.06, fin="gaine_noire", vis=False, n=20)
    c = adouci([(68.72, 5.6), (70.9, 4.9), (70.9, 9.0), (69.3, 8.2), (68.72, 7.4)], [.30, .05, .05, .5, .3]); p = p + bloc(c, 17.62, 17.72, .02, "primaire_vert").T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_S], [0, 0, 0, 1.0]])) + boite((17.62, 18.5), (5.0, 8.9), (A_S - 70.94, A_S - 70.84), "primaire_vert", .02) + aux(PM.boulon(.17), [(0, -1.2), (0, 0), (0, 1.2)], 0).T(repere(V(18.15, 6.95, 70.84), (0, 0, 1), (1, 0, 0)))
    return p + boite((16.80, 17.68), (6.35, 6.47), (A_S - 69.6, A_S - 68.45), "primaire_vert", .02)


def ressort_simple(M, R, r, h, tours):
    """Ressort helicoidal ferme aux deux bouts, axe z du repere M."""
    t = np.linspace(0, 2 * math.pi * tours, int(tours * 10) + 1); return balaye(np.array([(M @ np.array([R * math.cos(a), R * math.sin(a), r + (h - 2 * r) * a / t[-1], 1]))[:3] for a in t]), r, 6, "acier_usine")


def boitiers_divers():
    """Boitier electronique dore [F], derriere la poulie du compresseur : regulateur de tension de l'alternateur de secours [E], sur deux rails visses a la cloison ; ses deux prises, au flanc gauche, recoivent les gros cables noirs. Petit miroir de lecture du niveau d'huile, tenu a la poutre."""
    import pieces_moteur as PM
    f = "or_verin"; M = repere(ps(.9, 10.95, 60.75), (0, 1, .05), (0, 0, -1)); v = PM.creuse(.12, n=8)                          # x vers l'arriere, y vers la droite, z vers le haut
    p = bloc(rect(3.2, 3.0, .08, pas=45), 0, 2.10, .03, f, bas=.03).T(M) + bloc(rect(3.26, 3.07, .10, pas=45), 1.86, 2.20, .05, f, bas=.012).T(M) + aux(v, [(x, y) for x in (-1.42, 1.38) for y in (-1.30, 1.30)], 2.2).T(M)
    # flasque arriere [F] : tole qui deborde du boitier, coin gauche coupe, quatre vis
    p = p + bloc([(-1.60, .0), (1.60, .0), (1.60, 2.32), (-1.22, 2.32), (-1.60, 1.94)], 1.60, 1.67, .012, f, bas=.012).T(M @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])) + aux(PM.tete_vis(.09, 8), [(y, z) for y in (-1.36, 1.36) for z in (.25, 1.70)], 1.67).T(M @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p + aux(PM.tete_vis(.075, 8), [(x, 2.04) for x in (-1.3, .0, 1.3)], 1.535).T(M @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    E = repere((M @ np.array([-1.05, -1.5, 1.42, 1]))[:3], (1, 0, 0), M[:3, 2]); p = p + bloc(rect(.80, .42, .02), 0, .02, .003, "interieur_noir").T(E) + somme([boite((-.36, .36), (y - .012, y + .012), (.015, .026), "peinture_blanche").T(E) for y in (-.15, -.07, .10, .16)])
    # deux rails en U, de la cloison jusque sous l'avant du boitier, chacun visse a la cloison par sa semelle
    for x in (.1, 1.8):
        p = p + extrusion([(-.24, 0), (.24, 0), (.24, .17), (.18, .17), (.18, .06), (-.18, .06), (-.18, .17), (-.24, .17)], A_S - 70.95, A_S - 59.25, fin="primaire_vert").T(tra(x, 10.775, 0)) + bloc(rect(.85, .95, .10, 0, 0, pas=45), 0, .07, .012, "primaire_vert").T(repere(V(x, 10.62, 70.97), (0, 0, 1), (1, 0, 0))) + aux(PM.boulon(.15, tige_=.05, n=8), [(-.28, -.30), (.28, -.30)], .07).T(repere(V(x, 10.62, 70.97), (0, 0, 1), (1, 0, 0)))
    # miroir [F] (vues 865 et 872) : languette vert pale a bout rond, glace, deux vis en haut, une en bas ; marquage illisible sur la photo, laisse illisible
    # sa place se lit sur les photos ; l'ame de la poutre descendant ici plus bas que sur l'avion, il est tenu devant elle par deux entretoises [E], la pointe devant le boitier
    k = .93; M = repere(np.array([2.66, 13.90, A_S - 61.14]), (1, 0, 0), norme(np.array([0, -.955, -.297]))); c = adouci([(k * a, k * b) for a, b in ((-1.18, -.68), (-1.18, .68), (.62, .68), (1.18, .40), (1.18, -.40), (.62, -.68))], [.22, .22, .55, .46, .46, .55])
    p = p + bloc(c, -.055, .055, .022, "vert_pale").T(M) + bloc(rect(1.25, .86, .04, -.12, 0), .054, .066, .004, "interieur_noir").T(M) + bloc(rect(1.20, .81, .03, -.12, 0), .06, .074, .004, "acier_poli").T(M) + aux(PM.tete_vis(.085, 9), [(-.91, -.41), (-.91, .41), (.82, 0)], .055).T(M)
    p = p + somme([boite((x - .020, x + .020), (y, y + l), (.050, .058), "interieur_noir").T(M) for x, L in ((-.96, ((-.24, .12), (-.08, .15), (.10, .13))), (-.875, ((-.19, .09), (-.06, .08), (.05, .14)))) for y, l in L])
    return p + aux(PM.plein([(-.43, .12), (-.05, .12)], 10, "visserie"), [(-.91, -.41), (-.91, .41)], 0).T(M)


# @avant faisceaux_cloison
PRISES_CLOISON = ((-7.6, -11.2), (-9.8, -10.6))      # x, y des deux grosses prises de la cloison, en bas a droite, en face des connecteurs du moteur


def faisceaux_cloison():
    """Deux gros faisceaux blancs entre le moteur et le calculateur, qui est derriere la cloison : du dos des deux connecteurs du bas aux deux prises de la cloison, tenus ensemble par un collier double [E] ; cables de l'embrayage du compresseur de climatisation."""
    import pieces_moteur as PM
    h, n_, L = Piece(), Piece(), []; z = PM.L_FICHE * PM.R_CONNECTEURS + .05 - .04; r = .50
    for (x0, y0), (x, y) in zip(PM.CONNECTEURS_AR, PRISES_CLOISON):
        a = V(x0, y0, PM.S_CONNECTEURS + z); K = repere(V(x, y, 70.86), (0, 0, 1)); o = V(x, y, 70.86 - PM.L_FICHE * r + .04); q, X = PM.fil_souple([a, a + np.array([0, 0, -.55]), V((x0 + x) / 2, (y0 + y) / 2 - .42, 64.7), o + np.array([0, 0, .6]), o], .33, 16, "cable_blanc", .6, 6.0); h = h + q + PM.fiche(r, .33, 14, fin="acier_usine", fine=False, cannelures=13).T(K); L.append(X)
    (a, t), (b, _) = (au_long(X, _depuis(X, V(-7.6 - 1.1 * i, -11.0, 64.7))) for i, X in enumerate(L)); d = b - a; e = float(np.linalg.norm(d)) / 2
    for p, s_ in ((a, 1), (b, -1)): n_ = n_ + PM.bride(p, t, .33, d * s_, lp=max(.05, e - .42), vis=False)
    return h + n_ + PM.boulon(.15, tige_=.08, rondelle=False).T(repere((a + b) / 2, np.cross(t, d)) @ tra(0, 0, .035)) + cables_clim()
