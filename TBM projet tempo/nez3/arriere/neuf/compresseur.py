AXE_ALT = (12.84, 5.37)                            # alternateur de secours : cercles du carter et du stator ajustes sur les vues 877 et 892 [F], ecart 3 a 7 px (50 px avant)
R_ALT_DEM = 1.44                                   # fond de gorge de la petite poulie rainuree du demarreur-generateur
U_CLIM = np.array([.958, -.285, 0])                                                                                           # [F] le compresseur est tourne de 16,5 degres : U vers l'exterieur
W_CLIM = np.array([.285, .958, 0])                                                                                            # W vers le haut, perpendiculaire a la semelle de son support


def _clim(u, w, s):
    """Point du repere du compresseur : u vers l'exterieur, w vers le haut du support, station s."""
    return np.array([AXE_CLIM[0], AXE_CLIM[1], A_S - s]) + U_CLIM * u + W_CLIM * w


def _conge(a, b, n1, n2, r, fin, k=3):
    """Conge creux de rayon r pose dans l'angle rentrant a-b de deux faces de normales n1 et n2."""
    a, b, n1, n2 = (np.asarray(q, float) for q in (a, b, n1, n2)); H = []
    for i in range(k + 1):
        t = math.pi / 2 * i / k; d = r * (n1 * (1 - math.sin(t)) + n2 * (1 - math.cos(t))); H += [a + d, b + d]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)]; H = np.array(H); l = float(np.linalg.norm(b - a))
    if np.cross(H[1] - H[0], H[3] - H[1]) @ (n1 + n2) < 0: F = [f[::-1] for f in F]
    g = lambda j: (l * (j % 2), .55 * r * (j // 2)); return Piece().ajoute(H, F, [[g(j) for j in f] for f in F], fin)


def _tete_hexa(plat, h, fin, ron=(), fr="acier_usine"):
    """Tete hexagonale chanfreinee sur ses rondelles ; ron : (rayon, epaisseur) de bas en haut, base en z = 0."""
    p, z = Piece(), 0.0
    for r, e in ron:
        p = p + revolution([(z, r - .012), (z + .010, r), (z + e - .010, r), (z + e, r - .012), (z + e, .10)], 20, fr); z += e
    return p + six_pans(plat, h, fin=fin, z0=z)


def _support_clim():
    """[F] Support du compresseur, usine d'une piece : semelle, mur a trois poches, deux oreilles ; cotes triangulees sur 865, 872 et 880."""
    g = "or_support"; S1, S2 = 55.58, 56.57; n, u, ar = W_CLIM, U_CLIM, np.array([0, 0, -1.0]); X = repere(_clim(0, 0, 0), n, u); q = float                                   # X : x = u, y = station, z = w
    p = bloc(adouci([(1.27, q(54.10)), (1.92, q(54.10)), (2.54, q(55.45)), (2.54, q(57.52)), (2.54, q(57.96)), (1.62, q(57.96)), (1.27, q(57.45))], [.12, .30, .2, .1, .46, .44, .3], 15), 1.80, 1.96, .025, g, bas=.025).T(X)
    p = p + bloc(adouci([(q(54.97), 1.82), (q(57.36), 1.82), (q(57.36), 2.29), (q(54.97), 2.29)], [.0, .0, .26, .26], 15), 1.27, 1.45, .022, g, bas=.022).T(repere(_clim(0, 0, 0), u, ar))
    o = adouci([(1.30, 1.81), (1.30, 2.29), (1.86, 2.26), (2.34, 2.13), (2.72, 1.94), (3.04, 1.69), (3.25, 1.45), (3.32, 1.16), (3.12, .90), (2.84, .90), (2.66, 1.08), (2.56, 1.36), (2.44, 1.81)], [.0, .02, .5, .6, .7, .6, .35, .28, .22, .20, .2, .35, .0], 15)
    for s in (S1, S2):
        p = p + bloc(o, -.10, .10, .022, g, bas=.022).T(repere(_clim(0, 0, s), (0, 0, 1), u))
    p = p + extrusion(adouci([(1.44, 1.72), (1.44, 1.93), (2.34, 1.955), (2.47, 2.00), (2.555, 1.95), (2.555, 1.34), (2.42, 1.27), (2.10, 1.42), (1.80, 1.72)], [0, 0, .1, .03, .05, .06, .12, .3, .1]), -(S2 - S1 - .2) / 2, (S2 - S1 - .2) / 2, fin=g).T(repere(_clim(0, 0, (S1 + S2) / 2), (0, 0, 1), u))       # face verticale entre les oreilles
    for s0, s1, f0, f1 in ((55.02, S1 - .10, 0, 1), (S1 + .10, S2 - .10, 1, 1), (S2 + .10, 57.32, 1, 0)):                       # conges des trois poches
        p = p + _conge(_clim(1.45, 1.96, s0), _clim(1.45, 1.96, s1), u, n, .15, g)
        for s, d, ok in ((s0, ar, f0), (s1, -ar, f1)):
            if ok: p = p + _conge(_clim(1.45, 1.96, s), _clim(2.44, 1.96, s), d, n, .11, g) + _conge(_clim(1.45, 1.96, s), _clim(1.45, 2.24, s), d, u, .15, g)
    # vis de fixation, axe des oreilles et son ecrou crenele
    p = p + _tete_hexa(.53, .21, "acier_usine", ((.32, .05), (.30, .05))).T(repere(_clim(2.09, 1.96, 57.48), n, u)) + _tete_hexa(.53, .20, "acier_usine", ((.31, .05),)).T(repere(_clim(1.53, 2.02, 54.67), n, (.9, 0, -.4)))
    M = repere(_clim(2.96, 1.27, 0), (0, 0, -1), n); p = p + tige(55.3, 56.95, .185, 14, "acier_usine", 0).T(M) + (_tete_hexa(.50, .20, "cadmium_jaune", ((.31, .05), (.29, .04)))).T(rot("X", 180)).T(tra(0, 0, S1 - .10)).T(M)
    e = Piece(); z = S2 + .10; e = revolution([(z, .30), (z + .05, .30), (z + .05, .1)], 18, "acier_usine") + six_pans(.50, .24, fin="cadmium_jaune", z0=z + .05) + revolution([(z + .28, .225), (z + .29, .235), (z + .30, .235), (z + .30, .15)], 18, "cadmium_jaune")
    for i in range(6): e = e + bloc(adouci([(.13, -.072), (.225, -.082), (.225, .082), (.13, .072)], .015), z + .29, z + .43, .025, "cadmium_jaune").T(rot("Z", 60 * i))                            # creneaux
    f = [(z + .29, .125)] + [(z + .30 + .035 * i + d, r) for i in range(8) for d, r in ((0, .125), (.018, .145))] + [(z + .585, .125), (z + .61, .10), (z + .61, 0)]
    return p + (e + revolution(f, 14, "bronze", seuil=70) + tige(-.27, .27, .028, 5, "inox", 0).T(tra(0, 0, z + .37) @ rot("Y", 90) @ rot("X", 30))).T(M)


def cables_clim():
    """Prise creme de l'embrayage du compresseur et cables noirs qui passent au-dessus de son etiquette [F]."""
    N = repere(V(6.98, 13.13, 56.68), (-.75, .45, -.48)); p = (revolution([(-.54, .0), (-.52, .13), (-.20, .155), (-.18, .19), (.02, .205), (.05, .19), (.05, .13), (-.10, .12), (-.10, 0)], 18, "mastic_creme", seuil=40)).T(N) + balaye(souple([V(7.05, 13.09, 56.64), V(6.88, 13.17, 56.76), V(6.62, 13.12, 57.02), V(6.30, 12.90, 57.38), V(6.40, 12.98, 57.95), V(6.85, 13.02, 58.45), V(7.25, 12.75, 58.95), V(7.42, 12.42, 59.40), V(7.45, 12.0, 59.75)], .3), .075, 11, "gaine_noire") + manchon(np.array([V(6.55, 13.0, 58.12), V(6.86, 13.02, 58.46)]), 0, .42, .095, "cable_blanc", 10)
    u, n, ar = U_CLIM, W_CLIM, np.array([0, 0, -1.0]); c_ = _clim(1.20, 2.018, 53.27); a = c_ + n * .20; b = a + np.array([.0, .10, 0]) + ar * .98 + u * (-.10); d = norme(b - a - n * .06)
    k = a + n * .17 + d * .80; return p + balaye(souple([k, k + d * .35, V(8.80, 12.62, 55.2), V(8.45, 12.95, 55.92), V(7.60, 13.42, 56.36), V(6.98, 13.66, 56.55), V(6.78, 13.62, 56.66), V(6.72, 13.30, 56.70), V(6.70, 12.40, 56.72)], .35), .085, 11, "gaine_noire")


def compresseur_clim():
    """Compresseur de climatisation [F] : carter coule clair et lisse, support dore usine d'une piece, languette du connecteur, capuchon rouge couche."""
    M = _axe(AXE_CLIM, -1.6); f = "alu_coule"; e = S_COURROIES[0] + 1.6; n, u, ar = W_CLIM, U_CLIM, np.array([0, 0, -1.0])
    # corps : dessus rond de R 2.55, flanc a pans sous le support ; epaule avant arrondie
    c = [(2.55 * math.sin(math.radians(t)), 2.55 * math.cos(math.radians(t))) for t in np.linspace(-100, 28, 15)] + [(1.24, 2.12), (1.24, 1.79), (1.70, 1.70), (1.80, 1.45), (1.78, .74), (2.10, .68), (2.10, .50), (1.76, .40), (1.78, -.8), (1.60, -1.7), (1.05, -2.25), (.2, -2.45), (-1.0, -2.3), (-1.9, -1.7), (-2.4, -1.05)]; c = np.array(c); H = []
    for s, k in ((53.82, .62), (53.84, .74), (53.92, .84), (54.06, .92), (54.24, .97), (54.46, 1.0), (56.4, 1.0), (57.95, 1.0), (58.02, .985), (58.05, .96)): H.append([_clim(x * k, y * k + .10 * (1 - k), s) for x, y in c])
    p = _support_clim() + loft(H, f, bouts=(True, True)) + revolution([(59.60, 1.5), (59.72, 1.98), (59.745, 2.02), (60.12, 2.02), (60.16, 1.99), (60.18, 1.93), (60.30, 1.90), (60.60, 1.90), (60.95, 1.95), (61.05, 1.96), (61.07, 1.92), (61.12, 1.92), (61.14, 1.98), (61.17, 2.01), (61.44, 2.01), (61.47, 1.98), (61.47, 1.84), (61.72, 1.80)], 38, f, seuil=32).T(M)
    # colonnes des deux vis du support, bout de vis brun ; semelle de la colonne arriere
    for a, s, r, b in ((1.53, 54.67, .34, -2.35), (2.09, 57.48, .44, -2.45)):
        p = p + revolution([(b, .0), (b, r - .06), (b + .06, r), (1.74, r), (1.80, r - .04), (1.80, .2)], 22, f, seuil=40).T(repere(_clim(a, 0, s), n, u))
    p = p + revolution([(-.26, 0), (-.25, .13), (-.14, .16), (-.12, .25), (.02, .27)], 12, "bronze").T(repere(_clim(1.53, -2.36, 54.67), n, u)) + bloc(adouci([(1.0, -2.5), (2.02, -2.5), (2.02, 1.55), (1.0, 1.55)], .12), -.30, .30, .06, f, bas=.06).T(repere(_clim(0, 0, 57.80), (0, 0, 1), u)) + bloc(rect(1.05, .55, .06), 0, .34, .03, "boitier_beige").T(repere(_clim(2.02, -2.82, 57.50), n, ar))
    # trois bossages arriere, chacun coupe par le plan de joint [F]
    for i, (x, y, s1) in enumerate(((8.20, 12.15, 58.52), (8.78, 11.60, 58.33), (9.42, 10.97, 58.62))):
        d = norme(np.array([x - AXE_CLIM[0], y - AXE_CLIM[1], 0])); N = repere(np.array([x, y, A_S]), (0, 0, -1), d); s0 = s1 - 1.10
        for z0, z1 in ((s0, s1 - .50), (s1 - .47, s1)): p = p + bloc(enveloppe([(0, 0, .25), (-.55, 0, .34)], 14), z0, z1, .04, f, bas=.02).T(N)
        p = p + tige(s1 - .52, s1 - .45, .235, 16, "alu_sable", 0).T(N) + ((_tete_hexa(.38, .16, "visserie", ((.24, .04),)) + tige(.19, .19 + (.10 if i else .02), .10, 10, "visserie")).T(N @ tra(0, 0, s1)) if i != 1 else (tube(s1 - .02, s1 + .035, .10, .155, 16, "acier_usine") + tige(s1 - .02, s1 + .005, .11, 10, "interieur_noir", 0)).T(N))
    # raccords du dessus : cone et raccord vers les durites roses
    p = p + bloc(rect(1.5, 1.3, .3, 0, 0), .20, .72, .14, f).T(repere(V(6.85, 11.95, 57.6), (0, 1, 0), (0, 0, -1))) + revolution([(.50, .62), (.70, .60), (1.35, .34), (1.42, .24), (1.42, 0)], 24, f, seuil=40).T(repere(V(6.75, 12.0, 57.62), (-.06, 1, .10)))
    p = p + bloc(rect(1.1, 1.0, .25), .30, .66, .10, f).T(repere(V(7.0, 11.9, 58.75), (0, 1, 0), (0, 0, -1))) + (revolution([(0, .36), (.40, .36), (.42, .30)], 18, "alu_brut") + six_pans(.62, .26, fin="nickel", z0=.40, deux_faces=True) + revolution([(.66, .27), (.84, .25), (.86, 0)], 16, "nickel")).T(repere(V(7.0, 12.62, 58.75), (0, 0, -1)))
    # la prise creme de l'embrayage et les deux cables noirs passent au-dessus de l'etiquette : cables_clim()
    p = p + revolution([(-.35, .74), (-.35, .90), (.10, .90), (.12, .74)], 24, "alu_brut").T(repere(V(7.95, 10.6, 53.80), (0, 0, 1)))        # raccord avant, ou arrive la grande gaine rouge
    # embrayage et poulie large
    p = p + revolution([(61.75, .8), (61.75, 2.10), (61.79, 2.18), (61.83, 2.20), (62.00, 2.20), (62.02, 2.16), (62.05, 2.16), (62.07, 2.20), (62.13, 2.20), (62.17, 2.10), (e + .46, 2.10), (e + .49, 2.20), (e + .58, 2.20), (e + .60, 2.16), (e + .63, 2.16), (e + .65, 2.21), (e + .82, 2.21), (e + .87, 2.13), (e + .87, 1.95)], 44, "noir_brillant", seuil=30).T(M)
    p = p + revolution([(e + .84, 2.06), (e + .92, 2.06), (e + .94, 1.98), (e + 1.05, 1.95), (e + 1.08, 1.90), (e + 1.08, .55), (e + 1.24, .5), (e + 1.29, .3), (e + 1.29, 0)], 36, "noir_brillant", seuil=30).T(M) + aux(ecrou(.17, tige_=0), [polaire(1.05, 60 * i) for i in range(6)], e + 1.08).T(M) + aux(revolution([(e + 1.05, .16), (e + 1.12, .15), (e + 1.15, .10), (e + 1.15, 0)], 12, "visserie"), [polaire(1.62, 60 * i + 30) for i in range(6)]).T(M)
    # languette de tole qui porte le connecteur, serree sous la vis avant ; son bout arriere est releve [F]
    X = repere(_clim(0, 0, 0), n, u); q = float
    p = p + bloc(adouci([(1.02, q(52.66)), (1.70, q(52.66)), (1.96, q(53.50)), (2.18, q(54.50)), (2.30, q(55.10)), (2.24, q(55.45)), (1.50, q(55.46)), (1.50, q(54.95)), (1.10, q(54.3))], [.08, .10, .4, .4, .2, .16, .05, .05, .2], 15), 1.962, 2.018, .012, "or_verin", bas=.0).T(X) + _conge(_clim(1.50, 2.018, 55.44), _clim(2.10, 2.018, 55.44), -ar, n, .09, "or_verin")
    # plaque isolante jaune, borne et capuchon rouge couche vers l'arriere, cable noir
    c_ = _clim(1.20, 2.018, 53.27); x = norme(U_CLIM * .48 + ar * .877); N = repere(c_, n, x); p = p + bloc(rect(.86, .84, .06), 0, .035, .01, "acier_sombre").T(N) + bloc(rect(.84, .82, .06), .035, .115, .015, "jaune_vif").T(N) + aux(bombee(.075, "visserie", 9), [(-.33, .30), (.33, -.30)], .115).T(N)
    a = c_ + n * .20; b = a + np.array([.0, .10, 0]) + ar * .98 + u * (-.10); d = norme(b - a - n * .06); C = a + n * .11
    p = p + revolution([(.0, .0), (.0, .33), (.05, .345), (.10, .31), (.17, .27), (.30, .235), (.40, .16), (.42, 0)], 15, "rouge_vif", seuil=50).T(repere(c_ + n * .115, n, x)) + revolution([(-.24, .0), (-.22, .13), (-.10, .20), (.10, .215), (.45, .19), (.72, .155), (.78, .16), (.84, .235), (.92, .245), (.96, .20), (.93, .10), (.80, .09)], 15, "rouge_vif", seuil=50).T(repere(C + n * .06, d))
    # connecteur sous la languette : bague bleue, corps cannele, molette, serre-cable a deux vis, gaine et tresse
    N = repere(_clim(1.30, 1.96, 53.24), -n, ar); p = p + revolution([(-.02, .30), (.10, .30), (.10, .33), (.12, .345), (.24, .345), (.26, .33)], 22, "nylon_bleu").T(N) + revolution([(.24, .36), (.26, .385), (.62, .385), (.64, .36), (.86, .35), (.90, .30), (.98, .29), (.98, .35), (1.0, .37), (1.26, .37), (1.28, .35), (1.36, .24), (1.60, .20), (1.62, .10)], 16, "nickel", seuil=30).T(N)
    p = p + somme([bloc(rect(.05, .055, .0), .30, .60, .01, "nickel").T(tra(*polaire(.392, 30 * i)) @ rot("Z", 30 * i)) for i in range(12)]).T(N) + aux(tige(-.32, .32, .062, 8, "acier_usine").T(rot("Y", 90)), [(0, .14), (0, -.14)], 1.52).T(N) + aux(bombee(.09, "visserie", 8).T(rot("Y", 90)), [(.32, .14), (.32, -.14)], 1.52).T(N)
    k = (N @ np.array([0, 0, 1.55, 1]))[:3]; b = V(9.70, 9.80, 53.70)                                                         # b : depart de la tresse verte qui file vers l'avant ; le cable la rejoint sous un manchon noir ferme
    return p + balaye(souple([k, k - n * .42, V(8.62, 9.42, 53.40), V(9.10, 9.16, 53.58), b + np.array([.03, -.42, .02])], .25), .105, 11, "gaine_noire") + ligature(k - n * .30, n, .135, u) + revolution([(-.06, 0), (-.05, .11), (.0, .155), (.55, .165), (.62, .14)], 12, "caoutchouc_noir").T(repere(b, (.11, -.99, .04)))


# bielle verte, dans le plan perpendiculaire a l'axe de l'avion [F] : bord exterieur puis bord interieur, aretes reprojetees des vues 872, 877 et 892 ; la partie cachee par les gaines (x 13 a 14.6) est estimee
CONTOUR_BIELLE = [(11.52, 9.72), (12.12, 10.12), (12.52, 9.60), (12.98, 9.29), (13.70, 9.04), (14.45, 8.80), (15.15, 8.48), (15.62, 8.14), (15.93, 7.80), (16.09, 7.48), (16.13, 7.18), (16.07, 6.98), (15.94, 6.91), (15.80, 6.98), (15.58, 7.18), (15.30, 7.50), (14.95, 7.90), (14.55, 8.20), (13.60, 8.44), (12.50, 8.64), (11.72, 8.84), (11.38, 9.05), (11.42, 9.40)]
POCHE_BIELLE = [(11.98, 9.58), (12.36, 9.28), (12.96, 9.05), (13.66, 8.86), (14.40, 8.62), (15.06, 8.30), (15.52, 7.96), (15.80, 7.62), (15.88, 7.36), (15.70, 7.33), (15.44, 7.60), (15.06, 8.02), (14.62, 8.33), (13.64, 8.58), (12.54, 8.78), (11.82, 8.98), (11.56, 9.14), (11.66, 9.44)]


def bras_tendeur():
    """Bielle vert clair en S [F], entre les oreilles du support et celle de l'alternateur : tete fendue serree par une vis, coude a angles vifs, bras a deux evidements a fond gris, bout arrondi."""
    f = "vert_pale"; X = repere(_clim(0, 0, 0), (0, 0, 1), U_CLIM); s0, s1, g0, g1 = 55.78, 56.30, 56.94, 57.55
    # tete : elle entoure l'axe ; fente au-dessus de l'axe, vis verticale brune a trait rouge
    p = bloc(adouci([(2.60, 1.04), (2.60, 1.72), (3.66, 1.78), (3.72, 1.10), (3.42, .84), (2.86, .86)], [.22, .03, .04, .10, .10, .25]), -s1, -s0, .025, f, bas=.025).T(X) + bloc([(2.98, 1.535), (3.70, 1.535), (3.70, 1.557), (2.98, 1.557)], -s1 - .006, -s0 + .006, 0, "interieur_noir").T(X)
    N = repere(_clim(3.24, 1.755, 56.03), norme(W_CLIM - .056 * U_CLIM), (.3, 0, -.95)); p = p + _tete_hexa(.50, .22, "bronze", ((.30, .045),), "bronze").T(N)
    p = p + bloc(rect(.40, .075, .02), .264, .272, 0, "rouge_vif").T(repere((N @ np.array([0, 0, 0, 1]))[:3], N[:3, 2], U_CLIM) @ tra(.09, 0, 0)) + bloc(rect(.075, .40, .02), 0, .006, 0, "rouge_vif").T(repere(_clim(3.70, 1.60, 56.03), norme(U_CLIM + .05 * W_CLIM), (0, 0, -1)))
    # bras inferieur : deux ames ajourees de part et d'autre d'un fond gris
    Y = repere(np.array([0, 0, A_S]), (0, 0, -1), (-1, 0, 0)); T_ = lambda c: [(-x, y) for x, y in c]; c, t = T_(CONTOUR_BIELLE), T_(adouci(POCHE_BIELLE, .06)); m = (g0 + g1) / 2
    p = p + bloc(c, m + .10, g1, .025, f, trous=[t]).T(Y) + bloc(T_(CONTOUR_BIELLE)[::-1], -(m - .10), -g0, .025, f, trous=[t]).T(Y @ np.diag([1.0, 1, -1, 1])) + extrusion(t, m - .10, m + .10, fin="gris_boitier").T(Y)
    p = p + extrusion(c, m - .101, m + .101, [t], f).T(Y)
    # bras superieur : de la tete au coude, faces planes
    H = []
    for o_, i_, za, zb in ((_clim(3.60, 1.50, 0), _clim(3.28, .94, 0), s0 + .012, s1 - .012), (_clim(3.71, 1.48, 0), _clim(3.40, .86, 0), s0 + .012, s1 - .012), ((12.12, 10.12, 0), (11.52, 9.72, 0), g0, g1), ((12.20, 9.98, 0), (11.50, 9.55, 0), g0 + .03, g1 - .03)):
        A_, B_, C_, D_ = (np.array([q[0], q[1], A_S - z]) for q, z in ((o_, za), (o_, zb), (i_, zb), (i_, za))); r = []
        for a, b, e in ((D_, A_, B_), (A_, B_, C_), (B_, C_, D_), (C_, D_, A_)): r += [b + norme(a - b) * .03, b + norme(e - b) * .03]
        H.append(r)
    p = p + loft(H, f, bouts=(True, True))
    # rondelle epaisse entre le pied et l'oreille
    return p + revolution([(g1 - .02, .16), (g1 - .02, .27), (g1 + .12, .27), (g1 + .12, .16)], 20, "acier_sombre").T(repere(np.array([15.76, 7.24, A_S]), (0, 0, -1)))
