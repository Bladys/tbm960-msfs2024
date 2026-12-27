OREILLE_ALT = (15.80, 7.22)                        # trou de l'oreille ou s'attache la bielle verte [F] : ajuste sur 877 et 892
S_ALT = -.37                                       # avance du corps de l'alternateur sur les cotes z de sa fonction [F]


def alternateur_secours():
    """Alternateur de secours [F] : carter avant gris a sillon et fil frein, stator noir feuillete, carter arriere a deux oreilles, ventilateur de tole, poulie doree ; bornes coiffees de noir, vernis rouge."""
    M = _axe(AXE_ALT, S_ALT); f = "alu_sable"; l = lambda *q: (M @ np.array([*q, 1.0]))[:3]
    p = revolution([(53.95, .70), (53.95, .81), (54.34, .81), (54.38, 1.35), (54.44, 1.55)], 28, "alu_brut", seuil=30).T(M) + revolution([(54.42, 1.2), (54.42, 2.54), (54.24, 2.555), (54.22, 2.60), (54.25, 2.645), (54.33, 2.66), (56.16, 2.66), (56.20, 2.55)], 48, f, seuil=24).T(M) + balaye(np.array([l(*polaire(2.657, a), 55.11) for a in range(80, -81, -10)]), .013, 5, "acier_sombre").T(np.eye(4))
    p = p + revolution([(56.18, 2.585), (57.32, 2.585)], 48, "noir_satin").T(M) + somme([boite((2.57, 2.592), (-.012, .012), (56.2, 57.30), "acier_usine").T(M @ rot("Z", 30 * i + 20)) for i in range(12)])
    p = p + revolution([(57.27, 2.5), (57.29, 2.70), (57.33, 2.735), (58.05, 2.74), (58.10, 2.90), (58.16, 2.94), (58.34, 2.94), (58.38, 2.88), (58.40, 2.60), (58.42, 1.9), (58.42, 1.0)], 44, f, seuil=26).T(M)
    for i in range(12):                                                                                                       # ouies des deux flasques
        p = p + extrusion(rect(.62, .30, 0, 1.98, 0), 54.38, 54.412, fin="interieur_noir").T(M @ rot("Z", 30 * i + 15))
    for a in (83, 170, 258, 348):                                                                                             # tirants : bossage avant, filetage, tige lisse, goupille au bout
        q = polaire(3.0, a); r = polaire(2.45, a); s_ = -1 if a in (83, 170) else 1
        p = p + bloc(enveloppe([(*q, .34), (*r, .50)], 12), 55.12, 56.22, .06, f, bas=.06).T(M) + bloc(enveloppe([(*q, .33), (*r, .52)], 11), 57.98, 58.34, .05, f, bas=.05).T(M)
        p = p + revolution([(56.2, .15)] + [(56.24 + .035 * i + d, w) for i in range(6 if a == 83 else 0) for d, w in ((0, .135), (.018, .155))] + [(56.46, .15), (57.99, .15)], 12, "alu_brut", seuil=70).T(M @ tra(*q)) + tige(54.66, 55.14, .078, 10, "visserie").T(M @ tra(*q)) + tige(-.13, .13, .022, 5, "inox", 0).T(M @ tra(*q, 54.76) @ rot("Z", a) @ rot("X", 90))
    # oreille de reglage ou s'attache la bielle verte ; pivot du haut : bras, vis a tete freinee, rondelles
    I = np.linalg.inv(M); q = (I @ np.array([OREILLE_ALT[0], OREILLE_ALT[1], 0, 1]))[:2]; a = math.degrees(math.atan2(q[1], q[0])); z0, z1 = 57.67 - S_ALT, 58.12 - S_ALT
    p = p + bloc(enveloppe([(*q, .42), (*polaire(2.30, a), .95)], 22), z0, z1, .05, f, bas=.05).T(M) + revolution([(z1 + .004, .19), (z1 + .012, .165), (z1 - .10, .15), (z1 - .10, 0)], 16, "acier_sombre", seuil=40).T(M @ tra(*q))
    q = polaire(3.05, -3); p = p + bloc(enveloppe([(*q, .46), (*polaire(1.9, -3), 1.15)], 22), 57.62, 58.30, .07, f, bas=.07).T(M) + (_tete_hexa(.52, .24, "cadmium_jaune", ((.36, .06), (.42, .34)), "bronze")).T(rot("X", 180)).T(M @ tra(*q, 57.62)) + (_tete_hexa(.50, .26, "cadmium_jaune", ((.36, .06), (.31, .05))) + tige(.36, .58, .14, 10, "cadmium_jaune")).T(M @ tra(*q, 58.30))
    p = p + balaye(souple([l(q[0] + .26, q[1] + .02, 57.08), l(q[0] + .10, q[1] + .34, 57.0), l(q[0] - .25, q[1] + .52, 56.75), l(q[0] - .62, q[1] + .62, 56.55)], .15), .026, 5, "visserie")
    # ventilateur : disque plein a bord clair, pales triangulaires repliees vers le carter
    for k in range(9):
        N = M @ rot("Z", 40 * k + 14); p = p + extrusion([(2.05, 58.56), (2.84, 58.64), (2.86, 59.02), (1.75, 59.02)], -.022, .022, fin="acier_sombre").T(N @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p + revolution([(59.00, .8), (59.00, 2.84), (59.02, 2.90), (59.06, 2.92)], 48, "acier_sombre", seuil=30).T(M) + revolution([(59.06, 2.92), (59.09, 2.90), (59.10, 2.82)], 48, "alu_brut").T(M) + revolution([(59.10, 2.82), (59.10, .8)], 48, "acier_sombre").T(M) + revolution([(58.4, .82), (59.70, .82)], 24, "acier_sombre").T(M)
    # poulie doree [F] : flasque avant a deux filets, gorge noire de la courroie, flasque arriere de R 1.44 creuse en cone autour de l'ecrou
    M = _axe(AXE_ALT, 0); e = S_COURROIES[1]; g = "or_anodise"
    p = p + revolution([(58.80, .6), (58.80, 1.50), (58.85, 1.60), (59.00, 1.60), (59.02, 1.54), (59.05, 1.54), (59.07, 1.60), (59.20, 1.60), (59.22, 1.54), (59.25, 1.54), (59.27, 1.58), (59.38, 1.52), (e - .22, 1.32)], 38, g, seuil=30).T(M) + revolution([(e - .22, 1.32), (e - .20, 1.16), (e + .20, 1.16), (e + .24, 1.30)], 44, "gaine_noire").T(M)
    p = p + revolution([(e + .24, 1.30), (e + .29, 1.42), (e + .40, 1.44), (e + .41, 1.40), (e + .44, 1.40), (e + .45, 1.44), (e + .60, 1.44), (e + .63, 1.42), (e + .63, 1.24), (e + .42, .62), (e + .42, .40)], 38, g, seuil=30).T(M) + (tige(-.1, .10, .42, 20, "acier_usine") + ecrou(.50, .26, tige_=.10)).T(M @ tra(0, 0, e + .38)) + aux(bombee(.08, "rouge_vif"), [polaire(1.0, 35)], e + .56).T(M)
    # bornes avant [V] (vue 892) : deux coudes de caoutchouc noir sur leurs goujons vernis de rouge
    M = _axe(AXE_ALT, S_ALT); av = np.array([0, 0, 1.0])
    for a, R, v, k, fin_ in ((40, 2.22, (-.62, -.55, .10), .95, None), (57, 2.12, (-.85, -.25, .12), .70, (15.35, 4.55, 53.55))):
        q = polaire(R, a); N = M @ tra(*q, 54.52) @ rot("X", 180); b = l(*q, 54.52); v = norme(v)
        p = p + tige(-.1, .52, .10, 9, "visserie").T(N) + ecrou(.21, .15, tige_=0).T(N) + revolution([(.22, .185), (.22, .205), (.245, .205), (.245, .185)], 14, "rouge_vif").T(N) + ecrou(.20, .13, tige_=0, fin="visserie").T(N @ tra(0, 0, .25)) + revolution([(.405, .10), (.405, .19), (.425, .19), (.43, .10)], 12, "rouge_vif").T(N)
        c = b + av * .72; p = p + revolution([(.38, .22), (.38, .31), (.43, .325), (.55, .325), (.56, .305), (.72, .30)], 24, "gaine_noire", seuil=40).T(N) + balaye(np.array([c - av * .02, c + av * .05, c + av * .14 + v * .05, c + av * .19 + v * .16, c + av * .20 + v * .40, c + av * .20 + v * (.40 + .3 * k)]), [.30, .298, .288, .27, .22, .15], 18, "gaine_noire")
        w = c + av * .20 + v * (.40 + .3 * k); p = p + (balaye(souple([w - v * .1, w + v * .35, V(15.30, 4.55, 53.40), V(15.35, 3.55, 53.25), V(14.85, 2.75, 53.2), V(14.25, 2.05, 53.62), V(13.98, 1.92, 53.98)], .35), .10, 11, "gaine_noire") if fin_ else balaye(souple([w - v * .1, w + v * .42, V(14.02, 5.78, 52.95), V(14.60, 5.05, 52.72), V(14.62, 4.0, 52.60), V(14.36, 3.0, 52.55), V(14.12, 1.9, 52.60), V(14.12, .7, 52.65)], .4), .10, 11, "gaine_noire"))
    # gros goujon : cosse du cable a gaine blanche brunie au bout, cosse du cable noir, ecrous vernis de rouge
    q = polaire(2.24, 80); N = M @ tra(*q, 54.52) @ rot("X", 180); b = l(*q, 54.52); z = np.array([0, 0, 1.0])
    p = p + tige(-.1, .98, .115, 10, "visserie").T(N) + revolution([(0, .28), (.06, .28), (.07, .25), (.07, .1)], 16, "cadmium_jaune").T(N) + ecrou(.225, .19, tige_=0, rondelle=False).T(N @ tra(0, 0, .08)) + ecrou(.225, .17, tige_=0).T(N @ tra(0, 0, .43)) + revolution([(.66, .10), (.66, .17), (.69, .16), (.70, .125), (.86, .125), (.86, .10)], 12, "rouge_vif").T(N)
    h = norme((-.02, 1, 0)); t = norme(np.cross(h, z)); c = b + z * .36
    p = p + bloc(enveloppe([(0, 0, .20), (.42, 0, .11)], 14), -.02, .02, .008, "nickel").T(repere(c - z * .02, z, h)) + bloc(enveloppe([(0, 0, .20), (.40, 0, .11)], 14), -.02, .02, .008, "nickel").T(repere(c + z * .025, z, norme((-.10, -1, 0))))
    w = [c + h * .34, c + h * .46 + z * .08, c + h * .62 + z * .20, c + h * 1.1 + z * .36, c + h * 1.75 + z * .56, c + h * 2.25 + z * .72, V(15.05, 8.65, 52.95)]; p = p + balaye(souple(w[:4], .2), .055, 7, "tresse_metal")
    k = np.array(souple([w[2], w[3], w[4], w[5]], .3)); p = p + balaye(k, [.165 + .035 * min(1, i / 3) - (.012 if i % 4 == 2 else 0) for i in range(len(k))], 14, "cable_blanc") + balaye(souple([w[2] - (w[3] - w[2]) * .02, w[2] + (w[3] - w[2]) * .45], .1), .172, 14, "mastic_creme")
    k = norme((-.10, -1, 0)); r = c + z * .025; w = [r + k * .30, r + k * .52 + z * .06, r + k * .82 + z * .26, r + k * 1.25 + z * .50, r + k * 1.80 + z * .74, V(15.10, 3.2, 52.88), V(14.62, 2.45, 52.88)]; k = np.array(souple(w[:4], .15)); p = p + balaye(k, np.interp(np.linspace(0, 1, len(k)), (0, .15, .25, .62, .70, 1), (.10, .145, .155, .15, .165, .125)), 12, "gaine_noire") + balaye(souple(w[2:], .35), .115, 11, "gaine_noire")
    # couvercle noir lisse sur la face avant du carter, bossage du bas et deux vis zinguees [F] (vue 892)
    sect = lambda a0, a1, r0, r1, n: [polaire(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [polaire(r0, a1 - (a1 - a0) * i / 3) for i in range(4)]
    p = p + bloc(adouci(sect(89, 148, 1.75, 2.52, 9), .05), 53.98, 54.43, .035, "noir_brillant", bas=.035).T(M) + bloc(adouci(sect(112, 143, 1.85, 2.44, 5), .08), 53.78, 54.02, .06, "noir_satin", bas=.06).T(M)
    for a, r_, z_ in ((95, 2.38, 53.98), (138, 2.26, 53.78)): p = p + (six_pans(.24, .13, fin="visserie") + revolution([(0, .17), (.02, .17), (.02, .10)], 12, "visserie")).T(M @ tra(*polaire(r_, a), z_) @ rot("X", 180))
    # deux capuchons rouge sombre couches bout a bout sous le carter avant [F] (vues 877 et 906)
    a, b = V(13.95, 1.90, 54.05), V(12.0, 2.0, 54.25); N = repere(a, b - a); L = float(np.linalg.norm(b - a)); p = p + revolution([(-.05, 0), (-.05, .17), (.03, .19), (.03, .165)], 16, "cable_blanc").T(N)
    for z0, z1 in ((.03, L * .46), (L * .50, L)): p = p + revolution([(z0, .12), (z0, .19), (z0 + .03, .205), (z1 - .05, .205), (z1, .175), (z1, 0)], 18, "gaine_rouge", seuil=40).T(N)
    p = p + tige(L * .40, L * .56, .15, 12, "interieur_noir").T(N) + balaye(souple([b - norme(b - a) * .05, b + norme(b - a) * .5, V(11.62, 1.92, 54.75), V(11.80, 1.80, 56.0), V(11.55, 1.75, 57.5), V(10.7, 1.85, 59.2), V(9.6, 1.95, 61.2), V(8.5, 2.0, 63.2), V(7.3, 2.05, 64.8)], .5), .105, 11, "gaine_noire")
    return p


def courroies():
    """Courroies : large et plate vers le compresseur ; etroite, devant elle, vers l'alternateur."""
    p = Piece()
    for c, r, rd, s, l, e in ((AXE_CLIM, 2.12, 2.57, S_COURROIES[0], .43, .13), (AXE_ALT, 1.18, R_ALT_DEM, S_COURROIES[1], .20, .15)):
        a = [(*AXE_DEM, rd), (*c, r)]; ext = enveloppe([(x, y, q + e) for x, y, q in a], 48); inn = enveloppe(a, 48)
        p = p + extrusion(ext, A_S - s - l, A_S - s + l, [inn], "gaine_noire")
    return p
