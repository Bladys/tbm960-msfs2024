#AVANT _helice durites_avant
def _helice(points, r, pas, saillie, n, fin, crete, lp=.36):
    """Gaine souple presque lisse a spire fine : une helice continue de pas constant ; fin : corps, crete : spire (largeur lp du pas)."""
    P = souple(points, .4); L = longueur(P); k = max(4, int(L[-1] / pas) - 1); pas = L[-1] / (k + 1); f_ = (0.0, 1 - lp, 1 - lp / 2); V_, F, UV, m = [], [], [], []
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; x = np.array([0, 1.0, 0]) if abs(T[0][1]) < .9 else np.array([1.0, 0, 0]); X = []
    for t in T:
        x = norme(x - (x @ t) * t); X.append(x)
    X = np.array(X); at = lambda A, d: np.array([np.interp(d, L, A[:, i]) for i in range(3)]); per = 2 * math.pi * r
    for i in range(3 * k + 1):
        for j in range(n):
            d = pas * (i // 3 + f_[i % 3] + j / n); q, t, x = at(P, d), norme(at(T, d)), at(X, d); x = norme(x - (x @ t) * t); y = np.cross(t, x); a = 2 * math.pi * j / n; V_.append(q + (x * math.cos(a) + y * math.sin(a)) * (r + (saillie if i % 3 == 2 else 0)))
    for i in range(3 * k + 1):
        b = i // (3 * max(1, int(9.0 / pas))); w = lambda i_, j_: pas * (i_ // 3 + f_[i_ % 3] + j_ / n) - b * int(9.0 / pas) * pas
        for j in range(n):
            a1, a2 = (i * n + j, i * n + j + 1) if j < n - 1 else (i * n + j, (i + 3) * n); b1, b2 = a1 + n, a2 + n                 # la derniere colonne rejoint la premiere un pas plus loin
            if max(a2, b2, b1) < len(V_):
                F.append((a1, a2, b2, b1)); UV.append([(per * j / n + 100 * b, w(i, j)), (per * (j + 1) / n + 100 * b, w(i, j + 1)), (per * (j + 1) / n + 100 * b, w(i + 1, j + 1)), (per * j / n + 100 * b, w(i + 1, j))]); m.append(fin if i % 3 == 0 else crete)
    p = Piece().ajoute(np.array(V_), F, UV, fin); p.m = m; return p


def durites_avant():
    """Gaines et faisceaux du compartiment devant et le long du moteur (grande gaine rouge, gaines annelees, tresses vertes, nappe du bas), d'apres la video."""
    r_ = Piece(); n_ = Piece(); h = Piece(); f = "manchon_rouge"

    def dur(pts, r, fin=f, pas=.7, n=16):
        P = allege(souple(pts, pas), 6.0); return balaye(P, r, n, fin, lg=10.5), P

    def lien(P, q, r, tete):
        nonlocal n_
        a, t = au_long(P, max(.05, _pres(P, q))); n_ = n_ + ligature(a, t, r, tete)
    # grande gaine rouge : condenseur (droite), dessous du moteur, flanc gauche par l'exterieur du bras inferieur, sous le bras superieur, face avant du compresseur ; [V] a partir de s 44 : axe ajuste sur 865, 877 et 906 (3 pixels)
    R = .62; q, P = dur([V(-13.05, -9.3, 54.4), V(-11.95, -9.4, 53.9), V(-11.5, -9.9, 51.0), V(-11.5, -10.9, 46.0), V(-11.6, -11.7, 41.6), V(-11.2, -12.1, 37.6), V(-9.5, -12.0, 34.9), V(-6.4, -11.66, 33.66), V(0, -11.60, 33.62), V(6.4, -11.66, 33.66), V(9.7, -11.3, 33.9), V(12.0, -9.6, 34.3), V(13.35, -7.6, 34.9), V(13.75, -5.4, 36.0),
                V(14.15, -3.0, 38.7), V(14.75, -.9, 41.9), V(14.95, 2.2, 44.2), V(14.95, 5.0, 46.0), V(14.70, 6.55, 47.8), V(13.75, 7.5, 49.2), V(11.9, 8.25, 49.9), V(9.8, 9.08, 50.6), V(8.3, 9.85, 52.0), V(7.95, 10.6, 53.9)], R); r_ = r_ + q; L = longueur(P)[-1]
    r_ = r_ + manchon(P, L - 1.95, L - .12, R + .03, "jaune_vif", 18, .01); d = _pres(P, V(9.82, 9.10, 50.55)); r_ = r_ + manchon(P, d, d + .72, R + .035, "inox_poli", 18, .01)                                     # [V] bague inox (9,82 ; 9,15 ; s 50,4), une seule bande jaune a partir de (8,18 ; 9,59 ; s 52,1)
    d = _pres(P, V(14.58, -1.55, 40.7)); r_ = r_ + manchon(P, d - .78, d + .78, R + .14, "gaine_noire", 18, .07) + manchon(P, d - .14, d + .14, R + .17, "inox", 18, .01)
    d = _pres(P, V(14.0, 7.35, 48.95)); a, t = au_long(P, d); r_ = r_ + manchon(P, d - .40, d + .40, R + .12, "gaine_noire", 18, .05) + manchon(P, d - .11, d + .11, R + .15, "inox", 18, .01)      # [V] petit collier noir juste derriere la double collerette, patte vissee sous le bras superieur
    H = _struts(1)["haut"]; b, u = _au(H, 50.95); w = a - b; w = norme(w - (w @ u) * u); b = b + w * (R_BRAS + .02); c = b - a; k = float(np.linalg.norm(c)); M = repere(a, np.cross(c, t), c)
    r_ = r_ + bloc(enveloppe([(R + .20, 0, .24), (k, 0, .20)], 14), -.05, .05, .015, "inox").T(M) + (revolution([(-.10, .24), (.06, .24), (.08, .18)], 14, "inox") + ecrou(.20, tige_=.10)).T(repere(b + w * .04, w)); r_ = r_ + _embase(V(-13.15, -9.3, 54.4), (1, 0, 0), R)
    for d in (12.0, 24.0):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, R + .02, (0, 1, 0))
    for x in (-6.2, 6.2):                                                                                                  # colliers coussines : la gaine est tenue a l'arceau du bati
        a, t = au_long(P, _pres(P, V(x, -11.66, 33.66)) + .01); n_ = n_ + collier(a, t, R, (0, .68, -1), "gaine_noire", l=.7, lp=.66, ep=.12)
    # gaine annelee noire : air de refroidissement de l'alternateur, pris au flanc du capot avant ; [V] anthracite mat, presque lisse, spire noire fine au pas de 0,35 in
    g = _helice([V(15.65, -4.6, 26.5), V(15.9, -2.6, 27.35), V(16.5, .2, 28.85), V(16.6, 2.2, 31.0), V(15.4, 2.7, 33.2), V(14.05, 2.1, 35.2), V(13.5, 1.07, 37.6), V(13.35, 3.0, 41.2), V(12.75, 4.25, 46.2), V(13.9, 4.45, 50.4), V(13.55, 4.70, 52.7), V(13.35, 5.0, 54.0)], .855, .355, .045, 16, "gaine_anthracite", "gaine_noire")
    g = g + _embase(V(15.63, -4.85, 26.4), (0, 1, .35), .88, "alu_brut") + feuillard(V(13.35, 5.0, 53.98), (0, 0, 1), .92, .34, "inox", (.8, .5, 0))
    # grosse gaine annelee grise : ventilation du caisson ; elle remonte derriere la jambe verte
    g = g + annelee([V(16.55, -13.05, 27.35), V(15.4, -13.4, 29.3), V(14.4, -13.7, 34.0), V(14.2, -13.7, 40.0), V(14.6, -13.4, 46.0), V(15.7, -13.2, 49.8), V(17.4, -12.6, 51.8), V(19.1, -11.4, 52.5), V(19.85, -9.5, 52.9), V(19.95, -7.6, 53.0), V(19.95, -5.8, 53.35), V(19.95, -4.45, 54.1), V(19.95, -3.95, 55.0)], .785, .34, .085, 18, "tuyau_annele", .5) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .785, "alu_brut")
    # gaine basse : gris mat fonce, fil blanc en helice au pas de 0,29 in ; elle passe cote moteur de la jambe verte [V] (877, 906, 874 ; x 16,5, y -7,0 a s 44,2 et -5,6 a s 50,2)
    g = g + _helice([V(16.55, -7.75, 37.6), V(16.5, -7.6, 39.8), V(16.45, -7.3, 42.2), V(16.45, -7.0, 44.2), V(16.45, -6.6, 45.6), V(16.45, -5.95, 48.2), V(16.45, -5.55, 50.2), V(16.45, -5.15, 52.4), V(16.5, -4.95, 54.0), V(16.5, -4.9, 55.0)], .585, .29, .03, 14, "gaine_anthracite", "cable_blanc", .24)
    g = g + revolution([(-.02, .84), (.10, .84), (.13, .64), (.6, .61), (.6, .50)], 20, "alu_brut").T(repere(V(16.55, -7.80, 37.1), (0, -.06, -.99)))
    # grosse tresse verte : arceau, te, bras superieur gauche, cloison ; [V] couchee contre les tubes et prise dans les memes liens
    vt = "gaine_verte"; Q = _q2(); q, P = dur(_tresse_bras(), R_TRESSE, vt, .6, 14); h = h + q; d = _pres(P, V(16.75, 11.55, 65.25)); h = h + manchon(P, d - .55, d + .45, R_TRESSE + .022, "gaine_noire", 14, .02)
    # branche de l'actionneur : elle sort par le bout de la gaine noire du connecteur, se couche en travers du bras et rejoint la tresse sous un lien noir [V] (865 (655, 510), 892, 906)
    N = _repere_connecteur(); a0 = _l(N, 0, 0, 3.06); a1 = _l(N, 0, .02, 3.75); S_ = lambda s, phi, d: _sur_bras(H, s, phi, d); nd = au_long(P, _pres(P, S_(53.75, 55, 1.0)))
    q, P1 = dur([a0, a1, S_(51.15, -84, .82), S_(52.1, -56, .81), S_(52.95, -22, .82), S_(53.45, 10, .90), nd[0] + np.array([.12, .22, -.10])], .15, vt, .35, 10); h = h + q
    c_ = lambda e: enveloppe([(0, 0, R_TRESSE + e), (.24, 0, .15 + e)], 18); n_ = n_ + extrusion(c_(.03), -.11, .11, [c_(.002)], "gaine_noire").T(repere(nd[0], nd[1], P1[-1] - nd[0])) + boite((-.02, .12), (-.10, .10), (-.10, .10), "gaine_noire", .03).T(repere(nd[0], nd[1], (0, 1, 0)) @ tra(R_TRESSE, 0, 0))
    # branche de la vanne carree : de la tresse, par-dessus le bras, devant puis derriere et sous le boitier de l'actionneur [V] (872, 880, 906) ; gaine noire pres du connecteur
    q = _l(_q1(), .30, 2.78, 2.20); T_ = au_long(P, _pres(P, S_(43.0, 42, 1.0)))[0]; W_ = [q, q + N1 * .55, V(16.05, 5.02, 40.0), V(15.95, 5.0, 41.2), V(15.0, 5.15, 42.2), V(14.42, 5.9, 42.0), V(14.18, 6.75, 41.3), S_(40.95, -72, .79), S_(41.55, -28, .78), S_(42.25, 8, .80), T_ + np.array([.05, .42, .20]), T_ + np.array([-.10, .46, -.50])]
    q, X = dur(W_, .125, vt, .35, 9); h = h + q + manchon(X, 0, .62, .175, "gaine_noire", 10, .02) + manchon(X, .60, 1.55, .15, "gaine_noire", 10, .01); a, t = au_long(P, _pres(P, T_)); n_ = n_ + _lien_commun(X, a, t, R_TRESSE + .012, .13, tete=20)
    q, P2 = dur([V(16.0, 9.45, 53.35), V(15.35, 9.4, 53.0), V(14.92, 8.7, 52.75), V(14.98, 7.7, 52.75), V(15.3, 6.6, 52.85), V(15.35, 5.4, 52.85), V(15.0, 3.9, 52.55), V(14.9, 1.8, 52.45), V(14.2, .2, 53.0), V(12.6, -.9, 53.9), V(11.2, -2.4, 55.2), V(10.75, -5.0, 57.0), V(10.7, -7.2, 60.0), V(10.7, -7.6, 64.0), V(10.7, -7.6, 70.9)], .19, vt, .6, 12); h = h + q
    lien(P2, V(15.3, 6.4, 52.85), .205, (1, 0, .3)); lien(P2, V(10.7, -7.5, 62.0), .205, (1, .2, 0))
    B_ = V(9.70, 9.80, 53.70); h = h + balaye(allege(souple([B_, B_ + np.array([.05, -.45, .02]), V(10.4, 9.0, 53.75), V(11.8, 8.9, 53.6), V(13.6, 9.2, 53.45), V(15.2, 9.6, 53.3), V(16.0, 9.50, 53.4)], .45), 6), .13, 10, vt)
    # cable de la sonde jusqu'au bras inferieur
    h = h + balaye(allege(souple([V(16.98, -3.93, 45.40), V(16.35, -3.25, 46.3), V(15.5, -2.1, 46.6), V(14.80, -1.10, 45.7), V(14.52, -1.12, 44.2), V(14.0, -1.75, 42.4), V(13.3, -2.62, 40.8), V(12.4, -3.28, 39.4), V(11.35, -3.45, 38.0), V(10.6, -3.3, 36.8)], .5), 6), .08, 7, "gaine_noire")
    # nappe du bas : conduit creme a bouche ouverte, trois tresses, gros tube vert a rubans ; elle file sous le caisson jusqu'a la cloison
    N_ = [V(13.45, -4.45, 40.75), V(13.5, -5.05, 42.1), V(13.7, -5.8, 43.7), V(14.1, -6.7, 45.6), V(14.9, -7.75, 47.9), V(16.1, -9.4, 50.3), V(17.5, -10.6, 53.2), V(18.8, -10.9, 57.5), V(19.1, -10.9, 64.0), V(19.3, -11.35, 68.0), V(19.3, -11.9, 70.9)]
    P = allege(souple(N_, .7), 6.0); L = longueur(P); a, t = P[0], norme(P[1] - P[0]); h = h + balaye(P, np.interp(L, [0, .5, 1.0], [.66, .62, .50]), 18, "mastic_creme", lg=10.5, bouts=False) + (revolution([(.10, .58), (-.02, .60), (-.05, .655), (-.02, .70), (.12, .70), (.16, .66)], 28, "mastic_creme", seuil=60) + tige(.55, .57, .60, 20, "interieur_noir", 0)).T(repere(a, t))
    for dx, dy, rr, fin in ((-.10, -.87, .17, "tresse_metal"), (-.47, -.79, .17, "tresse_metal"), (-.78, -.48, .15, "gaine_noire")):
        W_ = [V(12.5 + dx, -6.4 + dy * .5, 36.7), V(12.75 + dx, -5.15 + dy * .6, 37.4), V(13.05 + dx * .6, -4.35 + dy * .6, 38.5), V(13.3 + dx * .8, -4.5 + dy * .95, 39.8)] + [np.array(z) + np.array([dx, dy, 0]) for z in N_[1:-2]] + [V(18.1 + dx * .55, -12.0 + dy * .5, 68.4), V(18.1 + dx * .55, -12.1 + dy * .5, 70.9)]; q, X = dur(W_, rr, fin, .7, 10); h = h + q
    q, X = dur([V(13.0, -6.55, 38.6), V(13.35, -6.75, 41.0), V(13.5, -7.25, 43.6), V(13.6, -8.4, 46.0), V(13.7, -9.9, 48.5), V(14.0, -11.3, 51.5), V(14.6, -12.15, 55.0), V(15.0, -12.4, 58.5), V(15.0, -12.4, 70.9)], .50, "primaire_vert", .8, 16); h = h + q + revolution([(-.12, .30), (-.10, .56), (.35, .56), (.38, .50)], 20, "nickel", seuil=40).T(repere(X[0], X[1] - X[0]))
    for d, l, fin in ((3.35, .85, "ruban_brun"), (5.6, 1.5, "manchon_rouge"), (9.5, .8, "ruban_brun")):
        h = h + manchon(X, d, d + l, .515, fin, 18, .01)
    for q in (N_[4], N_[8]):
        d = _pres(P, q); a, t = au_long(P, d); M = repere(a, t, (0, 1, 0)); I = np.linalg.inv(M); k = [(0, 0, .50)] + [(*(I @ np.array([*(a + np.array([dx, dy, 0])), 1]))[:2], w) for dx, dy, w in ((-.10, -.87, .19), (-.78, -.48, .17))]; c = lambda e: enveloppe([(x, y, w + e) for x, y, w in k], 14)
        n_ = n_ + extrusion(c(.11), -.34, .34, [c(.02)], "gaine_noire").T(M) + extrusion(c(.14), -.12, .12, [c(.10)], "inox").T(M)
    return r_, g, h, n_
