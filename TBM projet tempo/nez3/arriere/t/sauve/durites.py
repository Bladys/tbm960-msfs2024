def durites_arriere():
    """Gaines et cables du coin arriere (montant, demarreur, climatisation, carburant, huile). Coin haut : positions triangulees entre les vues 865 et 872 [F], ecart 0 a 2 px ; la suite des trajets, cachee, est estimee."""
    r_ = Piece(); n_ = Piece(); h = Piece(); f = "manchon_rouge"

    def dur(pts, r, fin=f, pas=.7, n=16):
        P = allege(souple(pts, pas), 6.0); return balaye(P, r, n, fin, lg=10.5), P

    def gaine(pts, r, fin=f, pas=.6, n=12):
        """Gaine silicone gonflee par endroits, comme sur les photos."""
        P = allege(souple(pts, pas), 6.5); k = np.arange(len(P)); return balaye(P, r * (1 + .025 * np.sin(2.3 * k) + .018 * np.sin(5.1 * k + 1)), n, fin, lg=10.5), P

    def lien(P, q, r, tete):
        nonlocal n_
        a, t = au_long(P, max(.05, _pres(P, q))); n_ = n_ + ligature(a, t, r, tete)

    def autour(L):
        """Repere et contour commun de plusieurs gaines voisines ; L : (ligne, rayon, point voisin)."""
        u = [au_long(X, _pres(X, q)) for X, _, q in L]; M = repere(sum(a for a, _ in u) / len(u), norme(sum(t for _, t in u)), u[0][0] - u[1][0]); I = np.linalg.inv(M); k = []
        for (a, t), w in zip(u, L):                                                                                          # centre de chaque gaine dans le plan commun
            a, t = I[:3, :3] @ a + I[:3, 3], I[:3, :3] @ t; a = a - t * (a[2] / t[2]); k.append((a[:2], w[1]))
        return M, lambda e: enveloppe([(*q, w + e) for q, w in k], 14)

    def lien_commun(L, tete):
        """Lien bleu passe autour de plusieurs gaines, tete du cote donne."""
        nonlocal n_
        M, c = autour(L); C = c(.03); d = np.linalg.inv(M)[:3, :3] @ norme(tete); q = max(C, key=lambda v: v[0] * d[0] + v[1] * d[1])
        n_ = n_ + extrusion(c(.045), -.075, .075, [c(.005)], "nylon_bleu").T(M) + bloc(rect(.22, .20, .03), -.02, .15, .03, "nylon_bleu").T(M @ repere((q[0], q[1], 0), (d[0], d[1], 0), (0, 0, 1)))

    # deux gaines qui descendent derriere le noeud blanc jusque derriere le volet du caisson ; la premiere sort d'un gros manchon noir [F]
    r = .40; q, A = gaine([V(15.55, 12.30, 70.9), V(15.60, 12.32, 68.85), V(15.77, 12.18, 66.90), V(15.93, 11.98, 66.20), V(16.15, 11.45, 65.72), V(16.60, 10.70, 65.58), V(17.60, 9.70, 65.62), V(18.75, 8.35, 65.92), V(20.6, 5.9, 66.45), V(21.72, 4.0, 66.95), V(22.0, 2.6, 67.10), V(22.0, 1.4, 67.12)], r, n=13); r_ = r_ + q
    q, B = gaine([V(17.15, 10.38, 70.9), V(17.10, 10.42, 69.0), V(16.85, 10.42, 67.75), V(16.45, 10.32, 67.15), V(16.25, 9.92, 66.98), V(16.75, 9.25, 67.05), V(17.75, 8.62, 67.02), V(18.85, 7.70, 67.15), V(20.3, 5.72, 67.48), V(21.15, 3.80, 67.85), V(21.30, 2.4, 67.95), V(21.30, 1.4, 67.95)], r, n=13); r_ = r_ + q
    n_ = n_ + manchon(A, .10, 4.17, .55, "gaine_noire", 24, .04)
    # cable noir couche dans le creux des deux gaines, cote exterieur [F] (vue 877) : diametre .34 en haut, manchons etages jusqu'a .54 au niveau du collier, .38 dessous
    Y_, R_ = (1.4, 2.72, 2.74, 3.10, 3.14, 3.80, 5.38, 5.42, 5.92, 5.96, 6.55, 6.60, 12), (.19, .19, .215, .215, .245, .265, .268, .235, .225, .195, .185, .17, .17); K_ = [V(18.3, 10.7, 70.9), V(18.45, 10.55, 69.6), V(18.5, 10.2, 68.3), V(18.3, 9.7, 67.3)]
    for y in (8.75, 8.3, 7.9, 7.1, 6.3, 5.5, 4.7, 3.9, 3.2, 2.5, 1.9, 1.4):
        a, b = (X[int(np.argmin(np.abs(X[:, 1] - y) + 9 * (X[:, 0] < 17.3)))] for X in (souple(A, .1), souple(B, .1))); t = norme(np.array([.62, -.78, 0]) if y > 3 else np.array([.1, -1.0, 0])); e = b - a; n = norme(np.cross(t, e)); n = n if n @ np.array([1, .5, 0]) > 0 else -n
        w = float(np.interp(y, Y_, R_)); K_.append((a + b) / 2 + n * math.sqrt(max(.03, (r + w + (.05 if y > 7 else .015)) ** 2 - float(e @ e) / 4)))
    C = np.array(souple(K_, .4)); C = np.vstack([C[:1]] + [np.array([p + (q - p) * k for k in sorted({(y - p[1]) / (q[1] - p[1]) for y in Y_[1:-1] if q[1] < y < p[1]} | {1.0})]) for p, q in zip(C[:-1], C[1:])]); h = h + balaye(C, np.interp(C[:, 1], Y_, R_), 12, "gaine_noire", lg=10.5); w = .235
    lien(C, V(19.9, 6.95, 66.9), .185, (1, .3, .2)); a, t = au_long(C, max(.05, _pres(C, V(19.9, 6.95, 66.9)) - .13)); n_ = n_ + revolution([(-.05, .16), (-.05, .195), (.05, .195), (.05, .16)], 14, "cable_blanc").T(repere(a, t))
    lien_commun([(A, r, V(20.80, 5.60, 66.53)), (B, r, V(20.40, 5.55, 67.5)), (C, .235, V(21.05, 5.45, 67.05))], (-.2, .1, -1))
    M, c = autour([(A, r, V(21.75, 3.85, 66.97)), (B, r, V(21.15, 3.75, 67.86)), (C, .27, V(21.95, 3.6, 67.55))]); n_ = n_ + extrusion(c(.10), -.36, .36, [c(.0)], "gaine_noire").T(M) + extrusion(c(.125), -.14, .14, [c(.08)], "inox").T(M)            # collier commun, coussin noir et feuillard inox
    # faisceau du haut [F] : trois gros cables sous gaine rouge, de la cloison vers le demarreur ; embout metallique cote cloison, cable noir au-dela de la gaine [E]
    H1 = [V(7.33, 14.68, 68.75), V(6.90, 14.67, 67.95), V(5.60, 14.62, 66.90), V(4.50, 14.42, 65.95), V(4.10, 13.90, 64.90), V(3.80, 13.30, 64.35), V(3.45, 12.72, 64.06)]
    H2 = [V(8.60, 14.10, 68.95), V(8.55, 14.02, 68.2), V(8.75, 13.95, 67.47), V(9.59, 13.67, 66.65), V(10.70, 13.28, 65.92), V(11.79, 12.78, 65.47), V(12.75, 12.36, 65.18), V(13.35, 11.85, 65.02), V(13.55, 11.10, 64.98)]
    H3 = [V(13.66, 13.23, 69.0), V(13.55, 13.16, 68.3), V(13.40, 13.02, 67.4), V(13.30, 12.78, 66.6), V(13.42, 12.35, 66.05), V(13.62, 11.60, 65.92), V(13.60, 10.70, 66.02)]
    H5 = [V(14.72, 11.95, 70.9), V(14.85, 11.62, 68.5), V(15.0, 11.33, 68.04), V(15.08, 11.08, 67.45), V(15.04, 11.02, 66.95), V(14.92, 11.0, 66.55), V(14.82, 10.60, 66.25), V(14.70, 9.80, 66.25)]
    T_ = []
    for X, w_, z, suite in ((H1, .38, 70.9, [V(3.35, 11.9, 63.95), V(3.6, 10.4, 64.2), V(4.8, 8.3, 65.0), V(6.7, 6.2, 65.8), V(7.7, 5.1, 66.1)]), (H2, .345, 70.9, [V(13.35, 10.0, 65.15), V(12.4, 8.4, 65.7), V(10.9, 6.6, 66.6), V(9.4, 5.2, 67.2), V(8.0, 4.4, 67.4)]),
                            (H3, .41, 70.9, [V(13.35, 9.5, 66.3), V(12.6, 7.9, 66.9), V(11.0, 5.9, 67.6), V(9.4, 4.5, 68.0), V(8.1, 3.75, 68.1)]), (H5, .33, None, [V(14.4, 8.9, 66.6), V(13.4, 7.3, 67.4), V(11.4, 5.4, 68.3), V(9.6, 4.0, 68.7), V(8.2, 3.2, 68.7)])):
        q, P = gaine(X, w_); T_.append(P); r_ = r_ + q; a, b = np.asarray(X[-1], float), np.asarray(X[-2], float); h = h + balaye(allege(souple([a + (b - a) * .15] + suite, .7), 7.0), [w_ - .02] * 2 + [.17] * (len(allege(souple([a + (b - a) * .15] + suite, .7), 7.0)) - 2), 10, "gaine_noire")
        if z:                                                                                                                 # feuillard, embout et tige jusqu'a la cloison
            a, t = P[0], norme(P[0] - P[1]); n_ = n_ + tube(-.42, -.06, w_ - .02, w_ + .022, 18, "inox", .01).T(repere(a, t)); b = np.array([a[0], a[1], A_S - z - .05]); n_ = n_ + balaye(np.array([a - t * .1, a + t * .25, b]), [w_ * .78, w_ * .78, w_ * .72], 14, "mastic_creme" if X is H3 else "acier_usine")
    P1, P2, P3, P5 = T_
    # tresses vertes entre les gaines, manchon gris froisse et sa cosse, deux cables noirs vers le boitier dore
    for pts, w_ in (([V(8.3, 13.55, 70.9), V(7.25, 14.05, 68.2), V(7.20, 14.13, 66.9), V(7.40, 13.99, 65.90), V(7.80, 13.72, 65.45), V(8.60, 13.25, 64.95), V(9.50, 12.75, 64.75), V(9.9, 11.8, 64.7), V(9.6, 10.2, 65.0), V(8.9, 7.6, 65.6), V(7.9, 5.4, 66.4)], .135),
                    ([V(11.90, 13.50, 67.1), V(12.12, 13.42, 66.72), V(12.45, 13.18, 66.22), V(12.72, 12.86, 65.86), V(12.92, 12.35, 65.66), V(12.90, 11.5, 65.55), V(12.4, 10.3, 65.2), V(11.2, 8.2, 65.2), V(9.2, 5.9, 66.0), V(8.3, 5.3, 66.3)], .13),
                    ([V(12.35, 13.05, 70.9), V(12.45, 13.18, 67.6), V(12.62, 13.10, 66.85), V(12.78, 12.94, 66.45), V(12.80, 12.60, 66.05), V(12.72, 11.9, 65.95), V(12.70, 10.9, 65.75), V(12.0, 8.9, 65.45), V(10.2, 6.6, 66.05), V(8.5, 5.6, 66.4)], .12)):
        q, X = dur(pts, w_, "gaine_verte", .5, 8); h = h + q
    q, X = dur([V(12.12, 13.42, 66.72), V(11.98, 13.50, 67.05), V(11.88, 13.55, 67.40), V(11.78, 13.60, 67.72)], [.15, .24, .26, .235, .25, .22][:len(allege(souple([V(12.12, 13.42, 66.72), V(11.98, 13.50, 67.05), V(11.88, 13.55, 67.40), V(11.78, 13.60, 67.72)], .7), 6.0))], "mastic_gris", .7, 12); h = h + q
    N = repere(X[-1], (.35, .92, -.15), X[-1] - X[-2]); n_ = n_ + bloc(enveloppe([(.36, 0, .20), (-.05, 0, .12)], 14), -.03, .03, .01, "nickel").T(N) + ecrou(.17, tige_=.10).T(N @ tra(.36, 0, .03)) + balaye(np.array([(N @ np.array([.36, 0, -.02, 1]))[:3], (N @ np.array([.40, 0, -.35, 1]))[:3], V(11.6, 13.1, 70.95)]), .09, 8, "acier_usine")
    for dz, ds in ((0, 0), (.56, .12)):
        q, X = dur([V(2.68, 13.95 - dz, 70.9), V(2.68, 13.95 - dz, 67.6), V(2.68, 13.75 - dz, 65.0 + ds), V(2.68, 13.22 - dz, 63.75 + ds), V(2.68, 12.30 - dz, 62.1 + ds), V(2.62, 11.75 - dz * .8, 61.0 + ds), V(2.0, 11.55 - dz * .6, 60.4 + ds * .5)], .25, "gaine_noire", .7, 9); h = h + q
    # petit fil noir a bout clair, ses deux fils blancs
    q, X = dur([V(15.50, 10.70, 65.75), V(15.72, 11.0, 66.15), V(16.15, 11.06, 66.62), V(16.55, 11.03, 67.08), V(16.92, 10.99, 67.58), V(17.10, 11.01, 67.97)], .115, "gaine_noire", .4, 8); h = h + q + balaye(np.array([V(17.09, 11.02, 67.94), V(17.2, 11.07, 68.4), V(17.3, 11.09, 68.8), V(17.35, 11.0, 70.95)]), .055, 6, "cable_blanc") + balaye(np.array([V(17.12, 11.0, 67.94), V(17.22, 10.98, 68.4), V(17.42, 11.16, 68.9), V(17.60, 11.2, 70.95)]), .055, 6, "cable_blanc")
    lien(X, V(16.93, 10.99, 67.6), .13, (.6, .8, 0)); lien(A, V(16.32, 11.05, 65.66), r + .02, (.5, .2, 1)); lien(P1, V(4.0, 13.78, 64.72), .40, (.2, .5, -1)); lien(P1, V(7.1, 14.66, 68.35), .40, (.5, 1, 0))
    lien(P2, V(9.62, 13.66, 66.63), .375, (.6, .6, .5)); lien(P2, V(11.79, 12.78, 65.47), .375, (.7, -.3, .6)); lien(P2, V(13.40, 11.7, 65.0), .375, (.8, .2, -.4))
    # durites roses du circuit de climatisation, sur le dessus, sous la poutre : grosse gaine mate, bout coupe orange au raccord
    for pts, dd in (([V(5.05, 13.32, 58.0), V(4.55, 13.42, 57.75), V(3.70, 13.35, 57.48), V(1.5, 13.0, 57.2), V(-.6, 12.55, 57.3), V(-2.2, 12.2, 57.95), V(-3.0, 12.0, 59.5), V(-2.95, 12.0, 61.5), V(-2.35, 12.0, 63.6), V(-2.1, 12.0, 66.5), V(-2.1, 12.0, 70.9)], (.55, 1.75, 5.2, 11.0)),
                    ([V(5.30, 13.10, 56.05), V(4.90, 13.12, 55.55), V(4.30, 13.10, 54.95), V(3.60, 13.05, 54.55), V(2.4, 12.95, 54.45), V(.2, 12.65, 54.95), V(-1.8, 12.36, 56.2), V(-3.6, 12.12, 57.6), V(-4.45, 12.0, 59.6), V(-4.35, 12.0, 62.2), V(-3.6, 12.0, 65.0), V(-3.4, 12.0, 70.9)], (.55, 1.85, 5.8, 12.0))):
        P = allege(souple(pts, .6), 6.0); L_ = longueur(P); q = balaye(P, np.interp(L_, [0, L_[-1] - 5.5, L_[-1] - 3.5], [.60, .60, .44]) * (1 + .02 * np.sin(2.1 * np.arange(len(P)))), 14, "manchon_rose", lg=10.5); r_ = r_ + q + revolution([(.02, .60), (-.02, .585), (-.03, .54), (.0, .47), (.10, .44), (.10, 0)], 18, "silicone_orange", seuil=50).T(repere(P[0], P[1] - P[0]))
        for i, d in enumerate(dd):
            a, t = au_long(P, d); r_ = r_ + revolution([(-.19, .59), (-.19, .63), (.19, .63), (.19, .59)], 16, "inox" if i == 0 else "cable_blanc").T(repere(a, t)) + (somme([revolution([(e - .014, .634), (e + .014, .634)], 16, "interieur_noir").T(repere(a, t)) for e in (-.10, 0, .10)]) if i else Piece()); n_ = n_ + (ligature(*au_long(P, d + .42), .618, (.5, 1, 0)) if i in (1, 2) else Piece())
    n_ = n_ + balaye(souple([V(6.35, 12.35, 57.1), V(6.0, 12.95, 56.65), V(5.20, 13.10, 55.93)], .3), .27, 12, "alu_coule") + balaye(souple([V(6.2, 12.5, 58.3), V(5.75, 13.1, 58.22), V(4.95, 13.34, 57.95)], .3), .27, 12, "alu_coule")          # coudes d'aluminium entre le compresseur et les deux gaines [E]
    # carburant : cloison vers rechauffeur, et huile vers le radiateur
    q, _ = dur([V(-6.2, -8.6, 70.9), V(-6.0, -8.6, 66.5), V(-4.4, -7.9, 63.8), V(-4.0, -7.75, 62.4)], .46); r_ = r_ + q
    (u1, _), (u2, _) = raccords_radiateur()                                                                                  # les deux tuyaux d'huile passent au-dessus des pattes de la jambe de train
    q, P1 = dur([np.array(pe(4.58, -8.8, 64.25)), V(4.45, -10.5, 63.9), V(5.3, -12.2, 62.6), V(7.4, -13.3, 60.6), V(9.7, -14.0, 58.0), V(11.2, -15.3, 55.6), V(12.35, -16.95, 53.7), u1], .52); r_ = r_ + q
    q, P2_ = dur([V(-.6, -8.6, 59.6), V(.6, -10.0, 60.8), V(2.1, -11.4, 60.4), V(3.8, -12.4, 59.6), V(6.6, -13.4, 57.7), V(9.2, -14.1, 55.6), V(11.1, -15.3, 53.5), V(12.35, -16.95, 52.0), u2], .52); r_ = r_ + q
    for X_ in (6.4, 9.6):                                                                                                   # colliers doubles entre les deux tuyaux
        (a, t1), (b, t2) = (au_long(X, float(np.interp(X_, np.maximum.accumulate(X[:, 0]), longueur(X)))) for X in (P1, P2_)); e_ = float(np.linalg.norm(b - a)) / 2 - .58
        n_ = n_ + collier(a, t1, .52, b - a, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + collier(b, t2, .52, a - b, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + ecrou(.19, tige_=.12).T(repere((a + b) / 2, np.cross(t1, b - a)))
    return r_, Piece(), h, n_
