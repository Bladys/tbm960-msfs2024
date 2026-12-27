# ================================================================== compresseur de climatisation, son support et la bielle
def _conge(a, b, n1, n2, r, fin, k=3):
    """Conge creux de rayon r pose dans l'angle rentrant a-b de deux faces de normales n1 et n2."""
    a, b, n1, n2 = (np.asarray(q, float) for q in (a, b, n1, n2)); H = []
    for i in range(k + 1):
        t = math.pi / 2 * i / k; d = r * (n1 * (1 - math.sin(t)) + n2 * (1 - math.cos(t))); H += [a + d, b + d]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)]; H = np.array(H); l = float(np.linalg.norm(b - a))
    if np.cross(H[1] - H[0], H[3] - H[1]) @ (n1 + n2) < 0: F = [f[::-1] for f in F]
    g = lambda j: (l * (j % 2), .55 * r * (j // 2)); return garde_sens(Piece().ajoute(H, F, [[g(j) for j in f] for f in F], fin))


def _tete_hexa(plat, h, fin, ron=(), fr="acier_usine"):
    """Tete hexagonale chanfreinee sur ses rondelles ; ron : (rayon, epaisseur) de bas en haut, base en z = 0."""
    from pieces_moteur import plein
    p, z = Piece(), 0.0
    for r, e in ron: p = p + plein([(z, r), (z + e, r)], 14, fr); z += e
    return p + six_pans(plat, h, fin=fin, z0=z, deux_faces=True)


def _support_clim():
    """[F] Support du compresseur, usine d'une piece : semelle, mur a trois poches, deux oreilles ; cotes triangulees sur 865, 872 et 880."""
    from pieces_moteur import plein
    g = "or_support"; S1, S2 = 55.58, 56.57; n, u, ar = W_CLIM, U_CLIM, np.array([0, 0, -1.0]); X = repere(_clim(0, 0, 0), n, u); q = float                                   # X : x = u, y = station, z = w
    p = bloc(adouci([(1.27, q(54.10)), (1.92, q(54.10)), (2.54, q(55.45)), (2.54, q(57.52)), (2.54, q(57.96)), (1.62, q(57.96)), (1.27, q(57.45))], [.12, .30, .2, .1, .46, .44, .3], 15), 1.80, 1.96, .025, g, bas=.025).T(X)
    p = p + bloc(adouci([(q(54.97), 1.82), (q(57.36), 1.82), (q(57.36), 2.29), (q(54.97), 2.29)], [.0, .0, .26, .26], 15), 1.27, 1.45, .022, g, bas=.022).T(repere(_clim(0, 0, 0), u, ar))
    o = adouci([(1.30, 1.81), (1.30, 2.29), (1.86, 2.26), (2.34, 2.13), (2.72, 1.94), (3.04, 1.69), (3.25, 1.45), (3.32, 1.16), (3.12, .90), (2.84, .90), (2.66, 1.08), (2.56, 1.36), (2.44, 1.81)], [.0, .0, .5, .6, .7, .6, .35, .28, .22, .20, .2, .35, .0], 20)
    for s in (S1, S2):
        p = p + bloc(o, -.10, .10, .022, g, bas=.022).T(repere(_clim(0, 0, s), (0, 0, 1), u))
    p = p + extrusion(adouci([(1.44, 1.72), (1.44, 1.93), (2.34, 1.955), (2.47, 2.00), (2.555, 1.95), (2.555, 1.34), (2.42, 1.27), (2.10, 1.42), (1.80, 1.72)], [0, 0, .1, .03, .05, .06, .12, .3, .1]), -(S2 - S1 - .2) / 2, (S2 - S1 - .2) / 2, fin=g).T(repere(_clim(0, 0, (S1 + S2) / 2), (0, 0, 1), u))       # face verticale entre les oreilles
    for s0, s1, f0, f1 in ((55.02, S1 - .10, 0, 1), (S1 + .10, S2 - .10, 1, 1), (S2 + .10, 57.32, 1, 0)):                       # conges des trois poches
        p = p + _conge(_clim(1.45, 1.96, s0), _clim(1.45, 1.96, s1), u, n, .15, g)
        for s, d, ok in ((s0, ar, f0), (s1, -ar, f1)):
            if ok: p = p + _conge(_clim(1.45, 1.96, s), _clim(2.44, 1.96, s), d, n, .11, g) + _conge(_clim(1.45, 1.96, s), _clim(1.45, 2.24, s), d, u, .15, g)
    # vis de fixation et leur trait rouge de controle, axe des oreilles et son ecrou crenele
    p = p + _tete_hexa(.53, .21, "acier_usine", ((.32, .05), (.30, .05))).T(repere(_clim(2.09, 1.96, 57.48), n, u)) + _tete_hexa(.53, .20, "acier_usine", ((.31, .05),)).T(repere(_clim(1.53, 2.02, 54.67), n, (.9, 0, -.4)))
    N = repere(_clim(2.09, 1.96, 57.48), n, (-.5, .15, .85)); p = p + boite((.05, .27), (-.035, .035), (.305, .318), "rouge_vif").T(N) + boite((.275, .29), (-.035, .035), (.09, .30), "rouge_vif").T(N) + boite((.29, .50), (-.035, .035), (-.005, .012), "rouge_vif").T(N)
    M = repere(_clim(2.96, 1.27, 0), (0, 0, -1), n); p = p + tige(55.3, 56.95, .185, 14, "acier_usine", 0).T(M) + (_tete_hexa(.50, .20, "cadmium_jaune", ((.31, .05), (.29, .04)))).T(rot("X", 180)).T(tra(0, 0, S1 - .10)).T(M)
    z = S2 + .10; e = plein([(z, .30), (z + .05, .30)], 14, "acier_usine") + six_pans(.50, .24, fin="cadmium_jaune", z0=z + .05) + plein([(z + .28, .235), (z + .30, .235)], 12, "cadmium_jaune")
    for i in range(6): e = e + bloc([(.13, -.072), (.225, -.082), (.225, .082), (.13, .072)], z + .29, z + .43, .02, "cadmium_jaune").T(rot("Z", 60 * i))                            # creneaux
    f = [(z + .29, .125)] + [(z + .30 + .035 * i + d, r) for i in range(7) for d, r in ((0, .125), (.018, .145))] + [(z + .585, .125), (z + .61, .10)]
    return p + (e + plein(f, 9, "bronze", seuil=70) + tige(-.27, .27, .028, 5, "inox", 0).T(tra(0, 0, z + .37) @ rot("Y", 90) @ rot("X", 30))).T(M)


def cables_clim():
    """Prise creme de l'embrayage du compresseur et cables noirs qui passent au-dessus de son etiquette [F] ; chacun entre dans le carter par un passe-fil."""
    import pieces_moteur as PM
    N = repere(V(7.30, 13.10, 56.98), (-.75, .45, .48)); p = PM.plein([(-.40, .09), (-.15, .115), (-.13, .145), (.04, .15), (.20, .10)], 11, "mastic_creme", seuil=40).T(N) + PM.fil_souple([V(7.18, 13.17, 56.90), V(7.05, 13.25, 56.82), V(6.90, 13.30, 56.76), V(6.80, 13.20, 56.78), V(6.77, 13.02, 56.88), V(6.78, 12.60, 57.0)], .06, 7, "gaine_noire", .2)[0]
    q, X = PM.fil_souple([V(7.33, 13.08, 56.96), V(7.55, 13.02, 57.14), V(7.95, 12.94, 57.50), V(8.40, 12.88, 58.12), V(8.60, 12.86, 58.75), V(8.62, 12.80, 59.32), V(8.60, 12.36, 59.76), V(8.40, 11.85, 59.88), V(8.10, 11.45, 59.90)], .075, 8, "gaine_noire", .3)
    d = _depuis(X, V(8.55, 12.87, 58.60)); p = p + q + PM.gaine_sur(X, d - .22, d + .20, .075, "cable_blanc", 10, .02)
    u, n, ar = U_CLIM, W_CLIM, np.array([0, 0, -1.0]); c_ = _clim(1.20, 2.018, 53.27); a = c_ + n * .20; b = a + np.array([.0, .10, 0]) + ar * .98 + u * (-.10); d = norme(b - a - n * .06); k = a + n * .17 + d * .80
    p = p + PM.fil_souple([k, k + d * .35, V(8.75, 12.62, 55.2), V(8.40, 12.94, 55.93), V(7.70, 13.40, 56.52), V(7.12, 13.60, 56.72), V(6.88, 13.55, 56.90), V(6.80, 13.28, 56.98), V(6.78, 12.40, 57.00)], .085, 10, "gaine_noire", .35)[0]
    f = [(-.10, .19), (.06, .19), (.13, .115)]; return p + PM.plein(f, 11, "gaine_noire").T(repere(V(6.78, 12.67, 57.00), (0, 1, 0))) + PM.plein(f, 11, "gaine_noire").T(repere(V(8.42, 11.88, 59.88), (.62, .78, 0)))


def compresseur_clim():
    """Compresseur de climatisation [F] : la courroie large l'entraine par son embrayage. Carter coule clair et lisse, support dore usine d'une piece, languette du connecteur, capuchon rouge couche."""
    import pieces_moteur as PM
    M = _axe(AXE_CLIM, -1.6); f = "alu_coule"; e = S_COURROIES[0] + 1.6; n, u, ar = W_CLIM, U_CLIM, np.array([0, 0, -1.0]); P_ = PM.plein
    # corps : dessus rond de R 2.55, flanc a pans sous le support ; epaule avant arrondie
    c = [(2.55 * math.sin(math.radians(t)), 2.55 * math.cos(math.radians(t))) for t in np.linspace(-100, 28, 19)] + [(1.24, 2.12), (1.24, 1.79), (1.70, 1.70), (1.80, 1.45), (1.78, .74), (2.10, .68), (2.10, .50), (1.76, .40), (1.78, -.8), (1.60, -1.7), (1.05, -2.25), (.2, -2.45), (-1.0, -2.3), (-1.9, -1.7), (-2.4, -1.05)]; c = np.array(c); H = []
    for s, k in ((53.82, .62), (53.84, .74), (53.92, .84), (54.06, .92), (54.24, .97), (54.46, 1.0), (56.4, 1.0), (57.95, 1.0), (58.02, .985), (58.05, .96)): H.append([_clim(x * k, y * k + .10 * (1 - k), s) for x, y in c])
    p = _support_clim() + loft(H, f, bouts=(True, True)) + P_([(59.60, 1.5), (59.73, 2.01), (60.13, 2.02), (60.18, 1.92), (60.60, 1.90), (61.05, 1.96), (61.095, 1.91), (61.15, 2.00), (61.46, 2.00), (61.47, 1.84), (61.72, 1.80)], 42, f, seuil=32).T(M)
    # colonnes des deux vis du support, bout de vis brun ; semelle de la colonne arriere
    for a, s, r, b in ((1.53, 54.67, .34, -2.35), (2.09, 57.48, .44, -2.45)): p = p + P_([(b, r - .06), (b + .06, r), (1.80, r)], 20, f, seuil=40).T(repere(_clim(a, 0, s), n, u))
    p = p + P_([(-.26, .12), (-.14, .16), (-.12, .25), (.02, .27)], 10, "bronze").T(repere(_clim(1.53, -2.36, 54.67), n, u)) + bloc(adouci([(1.0, -2.5), (2.02, -2.5), (2.02, 1.55), (1.0, 1.55)], .12), -.30, .30, .06, f, bas=.06).T(repere(_clim(0, 0, 57.80), (0, 0, 1), u)) + bloc(rect(1.05, .55, .06), 0, .34, .03, "boitier_beige").T(repere(_clim(2.02, -2.82, 57.50), n, ar))
    # trois bossages arriere, chacun coupe par le plan de joint [F] ; vis a six pans creux
    for i, (x, y, s0, s1) in enumerate(((8.98, 12.07, 57.76, 58.72), (9.42, 11.54, 57.98, 58.70), (9.69, 10.96, 57.96, 58.67))):
        d = norme(np.array([x - AXE_CLIM[0], y - AXE_CLIM[1], 0])); N = repere(np.array([x, y, A_S]), (0, 0, -1), d)
        for z0, z1 in ((s0, s1 - .50), (s1 - .47, s1)): p = p + bloc(enveloppe([(0, 0, .225), (-.70, 0, .33)], 14), z0, z1, .04, f).T(N)
        p = p + tige(s1 - .52, s1 - .45, .205, 12, "alu_sable", 0).T(N) + ((_tete_hexa(.36, .17, "visserie", ((.21, .04),)) + tige(.20, .33, .09, 7, "visserie", 0)).T(N @ tra(0, 0, s1)) if i != 1 else (PM.anneau(s1 - .02, s1 + .035, .10, .155, 12, "acier_usine") + tige(s1 - .02, s1 + .005, .11, 8, "interieur_noir", 0)).T(N))
    # raccords du dessus : cone et raccord vers les durites roses
    p = p + bloc(rect(1.5, 1.3, .3, 0, 0), .20, .72, .14, f).T(repere(V(6.85, 11.95, 57.6), (0, 1, 0), (0, 0, -1))) + P_([(.50, .62), (.70, .60), (1.35, .34), (1.42, .24)], 20, f, seuil=40).T(repere(V(6.75, 12.0, 57.62), (-.06, 1, .10)))
    p = p + bloc(rect(1.1, 1.0, .25), .30, .66, .10, f).T(repere(V(7.0, 11.9, 58.75), (0, 1, 0), (0, 0, -1))) + (P_([(0, .36), (.41, .35)], 16, "alu_brut") + six_pans(.62, .26, fin="nickel", z0=.40) + P_([(.66, .27), (.84, .25)], 12, "nickel")).T(repere(V(7.0, 12.62, 58.75), (0, 0, -1)))
    p = p + revolution([(-.35, .74), (-.34, .90), (.10, .90), (.11, .74)], 26, "alu_brut", ferme=True).T(repere(V(7.95, 10.6, 53.80), (0, 0, 1)))        # raccord avant, ou arrive la grande gaine rouge
    # poulie large et son embrayage : bande plate, gorges de bord, plateau noir a six vis dont une au trait rouge [V] (865)
    p = p + P_([(61.75, 2.12), (61.81, 2.20), (62.00, 2.20), (62.035, 2.15), (62.07, 2.20), (62.13, 2.10), (e + .46, 2.10), (e + .49, 2.20), (e + .56, 2.20), (e + .595, 2.15), (e + .63, 2.21), (e + .76, 2.21), (e + .81, 2.13), (e + .81, 1.2), (e + .97, 1.2), (e + .97, 2.10), (e + 1.02, 2.16), (e + 1.08, 2.12)], 46, "noir_brillant", seuil=30).T(M)
    p = p + P_([(e + 1.06, .58), (e + 1.20, .55), (e + 1.29, .30)], 20, "noir_brillant", seuil=40).T(M) + six_pans(.46, .16, fin="inox", z0=e + 1.27).T(M) + boite((-.04, .04), (.02, .235), (e + 1.42, e + 1.445), "rouge_vif").T(M) + aux(PM.tete_vis(.165, 9, "inox"), [polaire(1.95, a) for a in (52, 172, 292)], e + .81).T(M)
    p = p + somme([bloc(adouci([(.52, -.17), (1.36, -.23), (1.36, .23), (.52, .17)], [.05, .20, .20, .05], 30), e + 1.05, e + 1.13, .02, "noir_satin").T(M @ rot("Z", 120 * i)) for i in range(3)])                 # lames de rappel du plateau
    p = p + aux(P_([(-.02, .17), (.03, .17)], 10, "inox") + PM.tete_vis(.135, 8, "inox").T(tra(0, 0, .03)), [polaire(1.05, 120 * i) for i in range(3)], e + 1.13).T(M)
    # languette de tole qui porte le connecteur, serree sous la vis avant ; son bout arriere est releve [F]
    X = repere(_clim(0, 0, 0), n, u); q = float
    p = p + bloc(adouci([(1.02, q(52.66)), (1.70, q(52.66)), (1.96, q(53.50)), (2.18, q(54.50)), (2.30, q(55.10)), (2.24, q(55.45)), (1.50, q(55.46)), (1.50, q(54.95)), (1.10, q(54.3))], [.08, .10, .4, .4, .2, .16, .05, .05, .2], 15), 1.962, 2.018, .012, "or_verin", bas=.0).T(X) + _conge(_clim(1.50, 2.018, 55.44), _clim(2.10, 2.018, 55.44), -ar, n, .09, "or_verin")
    # plaque isolante jaune, borne et capuchon rouge couche vers l'arriere, cable noir
    c_ = _clim(1.20, 2.018, 53.27); x = norme(U_CLIM * .48 + ar * .877); N = repere(c_, n, x); p = p + bloc(rect(.86, .84, .06), 0, .035, .01, "acier_sombre").T(N) + bloc(rect(.84, .82, .06), .035, .115, .015, "jaune_vif").T(N) + aux(PM.tete_vis(.075, 8), [(-.33, .30), (.33, -.30)], .115).T(N)
    a = c_ + n * .20; b = a + np.array([.0, .10, 0]) + ar * .98 + u * (-.10); d = norme(b - a - n * .06); C = a + n * .11
    p = p + P_([(.0, .335), (.07, .335), (.17, .27), (.30, .235), (.40, .16)], 16, "rouge_vif", seuil=50).T(repere(c_ + n * .115, n, x)) + P_([(-.24, .10), (-.10, .20), (.10, .215), (.45, .19), (.74, .155), (.84, .235), (.93, .24), (.97, .12)], 15, "rouge_vif", seuil=50).T(repere(C + n * .06, d))
    # connecteur sous la languette : bague bleue, bague moletee, serre-cable a deux vis, gaine noire et lien bleu ; son cable rejoint la branche de la tresse sous un manchon noir ferme
    N = repere(_clim(1.30, 1.96, 53.24), -n, ar); p = p + P_([(-.02, .30), (.10, .30), (.10, .34), (.26, .34)], 16, "nylon_bleu").T(N) + PM.molette(.25, .66, .385, 14, .07, .02, "nickel").T(N) + P_([(.64, .35), (.86, .35), (.92, .29), (.98, .29), (.99, .37), (1.26, .37), (1.36, .24), (1.60, .20)], 15, "nickel", seuil=30).T(N)
    p = p + aux(tige(-.32, .32, .062, 6, "acier_usine", 0).T(rot("Y", 90)), [(0, .14), (0, -.14)], 1.52).T(N) + aux(PM.tete_vis(.09, 7).T(rot("Y", 90)), [(.32, .14), (.32, -.14)], 1.52).T(N)
    k = (N @ np.array([0, 0, 1.55, 1]))[:3]; b = V(9.70, 9.80, 53.70)
    return p + PM.fil_souple([k, k - n * .42, V(8.62, 9.42, 53.40), V(9.10, 9.16, 53.58), b + np.array([.03, -.42, .02])], .105, 10, "gaine_noire", .25)[0] + PM.attache(k - n * .30, n, .105, u) + P_([(-.06, .11), (.0, .155), (.55, .165), (.62, .14)], 11, "gaine_noire").T(repere(b, (.11, -.99, .04)))


def bras_tendeur():
    """Bielle vert clair en S [F], entre les oreilles du support et celle de l'alternateur : elle regle la tension de la courroie de l'alternateur. Tete fendue serree par une vis, coude a angles vifs, bras a deux evidements a fond gris, bout arrondi."""
    from pieces_moteur import plein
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
    return p + plein([(g1 - .02, .27), (g1 + .12, .27)], 14, "acier_sombre").T(repere(np.array([15.76, 7.24, A_S]), (0, 0, -1)))      # rondelle epaisse entre le pied et l'oreille


# ================================================================== cloison pare-feu
# @avant _cote
# Ce qui traverse la cloison : x, y, rayon, genre (g gaine ou durite, c cable ou tresse, r tuyau rigide). Une arrivee deplacee ailleurs se corrige ici.
PASSAGES = ((7.33, 14.68, .38, "g"), (8.60, 14.10, .345, "g"), (8.30, 13.55, .135, "c"), (11.62, 13.12, .09, "r"), (12.35, 13.05, .12, "c"), (13.66, 13.23, .41, "g"), (14.45, 12.90, .25, "c"), (14.72, 11.95, .33, "g"), (15.55, 12.30, .40, "g"),
            (17.15, 10.38, .40, "g"), (17.95, 11.28, .13, "c"), (18.30, 10.70, .17, "c"), (17.48, 11.08, .15, "c"), (17.20, 9.30, .14, "c"), (-17.60, 9.20, .14, "c"), (15.0, 6.45, .76, "r"), (2.68, 13.60, .20, "c"), (2.68, 13.05, .20, "c"),
            (-2.10, 12.0, .43, "g"), (-3.40, 12.0, .43, "g"), (-13.50, 6.0, .32, "r"), (-9.60, 7.20, .42, "r"), (-6.20, -8.60, .46, "g"), (10.70, -7.60, .19, "c"), (8.55, -8.45, .175, "c"), (-8.70, -8.45, .13, "c"),
            (19.30, -11.90, .43, "g"), (17.98, -12.22, .15, "c"), (17.80, -12.54, .15, "c"), (16.40, -13.50, .50, "r"))


# @avant _cote
def _riv(d=.10, fin="visserie"):
    """Rivet de la cloison : bombe a huit pans, lisse, huit triangles."""
    return revolution([(0, d), (.42 * d, 0)], 8, fin, seuil=70)


# @avant _cote
def _bague_passage(r, genre):
    """Ce qui serre un tube a la cloison, axe z vers l'avant : g manchon de caoutchouc et son collier inox, c presse-etoupe nickele, r ecrou et bague de raccord."""
    import pieces_moteur as PM
    n = 18 if r > .3 else 11
    if genre == "g": return revolution([(.05, r - .012), (.05, r + .27), (.28, r + .10), (.56, r + .07), (.56, r - .012)], n, "gaine_noire", seuil=45, ferme=True) + PM.anneau(.34, .47, r + .06, r + .125, n, "inox") + boite((r + .10, r + .23), (-.13, .13), (.34, .47), "inox")
    if genre == "c": return six_pans(2 * (r + .19), .20, fin="nickel", z0=.06) + PM.plein([(.24, r + .165), (.45, r + .14)], n, "nickel", seuil=40) + PM.plein([(.44, r + .09), (.67, r + .02)], n - 1, "gaine_noire")
    return six_pans(2 * (r + .20), .24, fin="inox", z0=.06) + PM.plein([(.28, r + .135), (.56, r + .11)], n, "inox", seuil=40)


# @avant _cote
def _traversees():
    """Plaques de traversee : une par groupe d'arrivees voisines, joint de mastic, rivets sur le pourtour, une bague par tube."""
    G = [[q] for q in PASSAGES]; i = 0
    while i < len(G):                                                                                                         # deux arrivees dont les bagues se toucheraient partagent la meme plaque
        k = next((k for k in range(i + 1, len(G)) if any(math.dist(a[:2], b[:2]) < a[2] + b[2] + .86 for a in G[i] for b in G[k])), None)
        if k is None: i += 1
        else: G[i] += G.pop(k); i = 0
    p = Piece()
    for g in G:
        k = lambda e: enveloppe([(x, y, r + .44 + e) for x, y, r, _ in g], 18 if g[0][2] > .3 else 14); p = p + extrusion(k(.05), -.01, .035, fin="mastic_gris") + bloc(k(0), .02, .075, 0, "inox") + somme([_bague_passage(r, w).T(tra(x, y)) for x, y, r, w in g])
        c = np.array(k(-.13)); c = np.vstack([c, c[:1]]); L = longueur(np.c_[c, np.zeros(len(c))]); m = max(4, round(L[-1] / 1.25)); p = p + aux(_riv(.09), [tuple(au_long(np.c_[c, np.zeros(len(c))], (j + .5) / m * L[-1])[0][:2]) for j in range(m)], .075)
    return p


# @avant _cote
def _omega(a, b, fin="cloison"):
    """Raidisseur de tole pliee en omega, de a a b dans le plan de la cloison, semelles rivetees."""
    a, b = np.array([*a, 0.0]), np.array([*b, 0.0]); d = norme(b - a); l = float(np.linalg.norm(b - a)); M = np.eye(4); M[:3, 0] = np.cross((0, 0, 1), d); M[:3, 1] = (0, 0, 1); M[:3, 2] = d; M[:3, 3] = a; n = max(2, round(l / 1.35))
    c = [(-.70, -.01), (.70, -.01), (.70, .05), (.42, .05), (.35, .08), (.31, .15), (.25, .46), (.21, .53), (.14, .56), (-.14, .56), (-.21, .53), (-.25, .46), (-.31, .15), (-.35, .08), (-.42, .05), (-.70, .05)]
    return extrusion(c, 0, l, fin=fin).T(M) + somme([_riv(.105).T(tra(*(a + d * (i + .5) / n * l + M[:3, 0] * e)[:2], .05)) for i in range(n) for e in (-.56, .56)])


def _passe_tube(r_, fin="inox"):
    """Collerette de traversee : flasque visse et ecrou, axe z vers l'avant."""
    from pieces_moteur import plein
    return plein([(.012, r_), (.095, r_ - .02)], 18, fin) + aux(_riv(.10), [polaire(r_ - .10, 45 + 90 * i) for i in range(4)], .093)


def _tube_de_liaison(Q):
    """Tuyau rigide qui relie par-dessus l'ouverture les deux tuyaux des angles du puits : raccords passe-cloison, coudes et colliers."""
    import pieces_moteur as PM
    (xg, yg), (xd, yd) = TUYAUX_PUITS; P = np.array(coude([(xg, yg, .55), (xg, yg, 1.02), (xg, -8.1, 1.02), (5.75, -7.62, .86), (-4.55, -7.62, .86), (-5.22, -8.25, 1.02), (-5.22, -10.1, 1.02), (xd, yd, 1.02), (xd, yd, .55)], .42, 30)); p = balaye(P, .16, 12, "inox_tube"); L = longueur(P)
    for x, y in TUYAUX_PUITS: p = p + (_passe_tube(.50) + six_pans(.62, .24, fin="inox", z0=.09) + PM.bouchon_hex(.52, .26, .20, .40, "inox", 10).T(tra(0, 0, .32))).T(tra(x, y))
    for f in (.24, .42, .62): a, t = au_long(P, f * L[-1]); p = p + PM.bride(a, t, .16, (0, 0, -1), "gaine_noire", lp=.60, ep=.07)
    return p.T(Q)


def _coupleur():
    """Coupleur hydraulique auto-obturant et son capuchon, axe z vers l'avant."""
    from pieces_moteur import plein
    p = _passe_tube(.46) + six_pans(.70, .30, fin="inox", deux_faces=True, z0=.09) + plein([(.36, .32)] + [(z + a, b) for z in (.52, .70) for a, b in ((-.05, .34), (-.03, .37), (.03, .37), (.05, .34))] + [(.90, .33)], 18, "acier_usine")
    return p + plein([(.86, .38), (1.24, .39), (1.29, .34)], 16, "rouge_vif", seuil=30) + plein([(1.27, .13), (1.37, .12)], 8, "inox")


def cloison_pare_feu():
    """Tole inox a l'arriere du compartiment, ouverte au passage du train avant : elle separe le feu possible du moteur de la cabine. Raidisseurs rivetes, plaques de traversee des cables et des gaines, raccords des tuyaux du puits."""
    from pieces_capot import section
    C = section(K.S_CLOISON, 96); c = rentre([tuple(q) for q in C], .30); Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, A_S - K.S_CLOISON], [0, 0, 0, 1.0]])
    p = extrusion(_entaille(c), -.06, 0, trous=[cercle(x, y, .49, 24)[::-1] for x, y in TUYAUX_PUITS] + [cercle(x, y, .40, 24)[::-1] for x, y in FLEXIBLES_VERIN], fin="cloison").T(Q); r = rentre(c, .10); s = rentre(c, 1.1)
    R, S = _entaille(r, .45), _entaille(s, .45); a, b = len(R) - 9, len(S) - 9                                               # cadre de rive, interrompu par l'ouverture : on garde l'arc, sans les bords de l'entaille
    p = p + extrusion([R[-1]] + R[:a] + (S[:b][::-1] + [S[-1]]), 0, .10, fin="primaire_vert").T(Q)
    # raidisseurs : entre les arrivees, jamais dessous
    for a_, b_ in (((.9, 9.0), (16.1, 9.0)), ((-.9, 9.0), (-16.1, 9.0)), ((9.7, -9.0), (21.6, -9.0)), ((-9.9, -9.0), (-21.6, -9.0)), ((12.76, -18.0), (12.76, -12.2)), ((-12.76, -18.0), (-12.76, -12.2)), ((0, 12.3), (0, 15.1))): p = p + _omega(a_, b_).T(Q)
    # renfort plie autour de l'ouverture du train avant : trois bandes ; il laisse la place aux ferrures des pattes de la jambe et a la semelle du relais de direction
    O = OUV_CLOISON; bf, hf = -16.74, -13.58                                                                                # bas et haut des ferrures A
    for T in ([(O[0][0], -23.35), O[1], O[2], O[3], O[4], (O[4][0], hf)], [(O[6][0], bf), (O[6][0], -21.38)]):
        p = p + extrusion(_cote(T, .62)[::-1] + _cote(T, .02), -.02, .09, fin="primaire_vert").T(Q); M_ = np.array([(*q, 0) for q in _cote(T, .34)]); L = longueur(M_); n = max(2, int(L[-1] / 1.15))
        for i in range(n):
            q = au_long(M_, (i + .5) / n * L[-1])[0]; p = p + _riv(.115).T(Q @ tra(q[0], q[1], .09))
    # caisson d'appui de la semelle du relais de direction, dont la face est a a -74,10
    x, y = KT.RELAIS_P[:2]; e = .10; p = p + bloc(adouci([(x - 1.85 - e, y - .80 - e), (x - .92, y - .80 - e), (x - .92, y + .40), (x + .90 + e, y + .40), (x + .90 + e, y + 1.62 + e), (x - 1.85 - e, y + 1.62 + e)], [.2, .1, .1, .1, .2, .2]), -.02, .745, .05, "cloison").T(Q)
    p = p + _traversees().T(Q) + _tube_de_liaison(Q) + somme([_coupleur().T(Q @ tra(x, y)) for x, y in FLEXIBLES_VERIN])
    P = np.array(r); L = longueur(np.vstack([P, P[:1]])); n = 66
    for i in range(n):
        q, t = au_long(np.vstack([np.c_[P, np.zeros(len(P))], np.r_[P[0], 0][None]]), (i + .5) / n * L[-1]); m = np.array([-t[1], t[0]])
        if not (O[-1][0] - .75 < q[0] < O[0][0] + .75 and q[1] < 0) and not (-10.2 < q[0] < -7.0 and q[1] < 0):
            p = p + _riv(.135).T(Q @ tra(q[0] + m[0] * .5, q[1] + m[1] * .5, .10))
    return p
