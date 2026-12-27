def _struts(c):
    """Axes releves sur la video ; le bras superieur, le bras inferieur et le noeud se rejoignent juste devant la cloison."""
    b = polaire(R_ARCEAU, -36)                                                                                              # [V] bras superieur : anneaux poses sur 865, 872, 877 et 906, a 0,1-0,2 in ; bras inferieur inchange, prolonge jusqu'au nouveau plan de l'arceau
    return dict(haut=(V(c * 11.42, 6.86, S_ARCEAU), V(c * 20.95, 10.40, 68.4)), bas=(V(c * 11.41, -4.19, S_ARCEAU), V(c * 20.98, 10.96, 70.9)), sol=(V(c * b[0], b[1], S_ARCEAU), V(c * 9.5, -12.6, 70.2)), noeud=(V(c * 21.05, 10.64, 64.95), V(c * 21.0, 10.86, 70.9)))


def _contour_arceau():
    """Axe de l'arceau (x, y), ferme, de bas en bas par la gauche : dessus plat, coin en pente jusqu'au te, flancs a peine galbes, bas rond. Releve sur trois images de la video."""
    b = np.array(polaire(R_ARCEAU, -36)); P = [np.array([11.42, 6.86]), np.array([11.62, 2.2]), np.array([13.05, -3.1]), b]
    H = [tuple(q[:2]) for q in souple([(11.42, 6.86, 0), (10.43, 8.80, 0), (9.72, 9.92, 0), (8.86, 10.95, 0), (8.0, 11.52, 0), (7.1, 11.95, 0), (6.1, 12.20, 0), (4.7, 12.30, 0)], 1.1)]                    # [V] te et coin : 865 et 872, a 0,15 in l'une de l'autre
    F_ = [tuple((1 - t) ** 3 * P[3] + 3 * t * (1 - t) ** 2 * P[2] + 3 * t * t * (1 - t) * P[1] + t ** 3 * P[0]) for t in np.linspace(0, 1, 12)[:-1]]
    G = [polaire(R_ARCEAU, a) for a in np.linspace(-90, -36, 13)[:-1]] + F_ + H + [(2.75, 12.28), (0.0, 12.28)]; return np.array(G + [(-x, y) for x, y in G[-2::-1]])


def bati_moteur():
    """Berceau en tubes d'acier peints en blanc : arceau, six bras, deux noeuds arriere ouverts vers l'avant, silentblocs."""
    p = balaye(np.array([(x, y, A_S - S_ARCEAU) for x, y in _contour_arceau()]), R_TUBE, 14, BLANC, bouts=False); s_ = Piece()
    for c in (1, -1):
        T = _struts(c)
        p = p + balaye(np.array([T["haut"][0], _au(T["haut"], 67.3)[0], V(c * 21.0, 10.74, 70.9)]), R_BRAS, 18, BLANC, bouts=False) + balaye(droite(*T["bas"]), R_BRAS, 18, BLANC, bouts=False) + balaye(droite(*T["sol"]), .55, 14, BLANC, bouts=False)
        a, b = T["noeud"]; L = float(np.linalg.norm(b - a))                                                                   # tube ouvert a l'avant : le crochet du tirant de porte s'y loge
        p = p + revolution([(1.7, 0), (1.7, .54), (.03, .54), (0, .57), (0, .64), (.03, .67), (L, .67)], 28, BLANC, seuil=50).T(repere(a, b - a))
        q, u = _au(T["bas"], 39.7); p = p + revolution([(-.06, .60), (0, .80), (.16, .80), (.22, .74), (1.35, .66), (1.42, .60)], 24, BLANC, seuil=35).T(repere(q, u))      # manchon a collerette du bras inferieur
        for n_, r0 in (("bas", R_BRAS), ("sol", .55)):                                                                         # manchons coniques soudes sur l'arceau
            q, u = _au(T[n_], S_ARCEAU); p = p + revolution([(.20, r0 + .20), (.55, r0 + .19), (1.9, r0 + .03), (2.0, r0 - .02)], 18, BLANC, seuil=50).T(repere(q, u))
        q, u = _au(T["haut"], S_ARCEAU); p = p + revolution([(.45, .90), (.74, .80), (.96, .71), (1.30, .656), (1.6, .63)], 22, BLANC, seuil=60).T(repere(q, u))           # conge soude du bras superieur sur le te
        q, t, _ = _arc(math.degrees(math.atan2(T["bas"][0][1], T["bas"][0][0]))); p = p + revolution([(-1.05, .67), (-.95, .80), (.95, .80), (1.05, .67)], 18, BLANC).T(repere(q, t))
        C = _contour_arceau(); C = C[(C[:, 0] > 5) & (C[:, 1] > -3)]; C = C[np.argsort(C[:, 1])]; Y = np.array([6.50, 6.56, 7.1, 7.7, 8.17, 8.25])                    # [V] te : fourreau de rayon 0,75, cordon de soudure a y 6,5 sous le bras
        p = p + balaye(np.array([V(c * float(np.interp(y, C[:, 1], C[:, 0])), y, S_ARCEAU) for y in Y]), [.70, .755, .75, .75, .75, .69], 22, BLANC)
        for s in (49.80, 50.33):                                                                                              # double collerette blanche du bras superieur ; [V] fente a s 50,07 (865, 872, 877, 906 : 50,0 a 50,4)
            q, t = _au(T["haut"], s); p = p + revolution([(-.24, .62), (-.24, .70), (-.17, .78), (.17, .78), (.24, .70), (.24, .62)], 24, BLANC, seuil=40).T(repere(q, t))
        q, t = _au(T["haut"], 50.065); p = p + tube(-.20, .20, .60, .69, 24, BLANC).T(repere(q, t))
        q, t = _au(T["bas"], 60.6); p = p + bombee(.13, "visserie").T(repere(q + norme((c * .92, -.38, .085)) * .62, (c * .92, -.38, .085)))      # [V] vis (18,76 ; 6,38 ; s 60,6)
        # ferrures arriere boulonnees sur la cloison
        for q, r in ((T["noeud"][1], .78), (T["sol"][1], .9)):
            M = repere((q[0], q[1], A_S - 70.95), (0, 0, 1)); s_ = s_ + revolution([(0, r * 1.56), (.32, r * 1.56), (.38, r * 1.48), (.38, r * 1.12), (.9, r * 1.04), (1.5, r * .98)], 28, "acier_usine", seuil=30).T(M)
            s_ = s_ + aux(ecrou(.26, tige_=.18), [polaire(r * 1.32, a) for a in (40, 130, 220, 310)], .38).T(M)
    for th in (-2, 182):                                                                                                      # silentblocs : du plat de fixation du moteur a l'arceau, par l'echancrure du cone du plenum ; aucun au-dessus (l'arceau y est lisse sur la video)
        M = radial(E_FIXATION, th); R_ = _arc(th)[2]; k = (R_ - R_TUBE + .16 - 10.08) / 1.72; z = lambda u: 10.08 + (u - 10.08) * k
        s_ = s_ + bloc(rect(2.35, 2.35, .35), 9.63, 9.76, .03, "acier_usine").T(M) + revolution([(9.74, 1.02), (10.02, 1.02), (10.08, .96), (10.08, .7)], 26, "acier_usine").T(M)
        s_ = s_ + revolution([(10.06, .90), (10.06 + .06 * k, 1.20), (z(10.75), 1.20), (z(10.81), .90)], 26, "gaine_noire", seuil=70).T(M) + revolution([(z(10.79), .7), (z(10.79), 1.0), (z(11.05), 1.0), (z(11.12), .9), (z(11.80), .84)], 26, "acier_usine").T(M)
        s_ = s_ + (ecrou(.38, tige_=.15) + revolution([(-.16, .62), (0, .62)], 16, "acier_usine")).T(radial(S_ARCEAU + .19, th, R_ + R_TUBE + .02))
    return p, s_
