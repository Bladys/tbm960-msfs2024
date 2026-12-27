# @avant durites_avant
def _depuis(P, q):
    """Distance, le long de l'axe P, du point le plus proche de q."""
    return float(longueur(P)[int(np.argmin(np.linalg.norm(np.asarray(P) - np.asarray(q, float), axis=1)))])


# @avant durites_avant
def _raye(P, r, n=12, filets=(1, 4, 7, 10), fin="gaine_noire", clair="cable_blanc"):
    """Cable noir a fins filets clairs [V] (874, 877, 906) : quelques pans retrecis sur n, sans triangle de plus."""
    P = np.asarray(P, float); p = balaye(P, r, n, fin, lg=10.5); m = (len(P) - 1) * n; v = np.asarray(p.v, float); u = {i: P[int(np.argmin(np.linalg.norm(P - v[i], axis=1)))] for i in {a for f in p.f[:m] for a in f}}; w = v.copy()
    for k in range(m):
        if k % n not in filets: continue
        p.m[k] = clair; f = p.f[k]
        for a, b in ((f[0], f[1]), (f[1], f[0]), (f[2], f[3]), (f[3], f[2])): c = u[a]; d = (v[a] - c) * .72 + (v[b] - c) * .28; w[a] = c + d / np.linalg.norm(d) * np.linalg.norm(v[a] - c)
    p.v = w if isinstance(p.v, np.ndarray) else [tuple(q) for q in w]; return p


# @avant durites_avant
SONDE_CLAPET = V(15.08, -4.72, 43.60)              # serre-cable de la sonde du clapet (vannes_prelevement) : le fil noir en part


# @avant durites_avant
def _boitier_jonction():
    """Boitier de jonction, au dos du flanc gauche de l'arceau, derriere la grande gaine rouge [E] (une masse noire s'y voit sur 877 et 906) : repere de sa face arriere (z vers l'arriere, x vers le moteur, y vers le haut le long de l'arceau)."""
    q, t, _ = _arc(-21.0); e = norme(np.cross(t, (0, 0, 1))); e = -e if e @ q > 0 else e; return repere(np.array([q[0], q[1], A_S - 36.98]), (0, 0, -1), e)


# @avant durites_avant
def _grosse_tresse():
    """Axe de la grosse tresse verte, du connecteur tenu a l'arceau (cote droit) a la cloison. Milieu : _tresse_bras (bati). Bout arriere [V] : 865, pointe au pixel pres (1200, 498), (1275, 487), (1259, 425), (1268, 375), (1330, 362) ; derriere la gaine rouge du montant [E]."""
    def ar(th): q, t, _ = _arc(th); e = norme(np.cross(t, (0, 0, 1))); e = e if e @ q > 0 else -e; return q - e * .35 + np.array([0, 0, R_TUBE + R_TRESSE + .115])
    T0 = [np.asarray(q, float) for q in _tresse_bras()]; k = next(i for i, q in enumerate(T0) if q[2] < A_S - 63.3)
    return [ar(186), ar(179)] + T0[:k] + [V(18.05, 10.66, 64.05), V(17.25, 10.76, 64.68), V(16.55, 10.78, 65.0), V(16.18, 10.92, 65.10), V(16.20, 11.20, 65.06), V(16.45, 11.55, 65.0), V(16.52, 11.86, 65.03), V(16.20, 12.06, 65.17), V(15.55, 12.10, 65.34), V(14.95, 12.20, 65.72), V(14.60, 12.40, 66.6), V(14.48, 12.62, 68.2), V(14.45, 12.90, 70.9)]


# @avant durites_avant
def tresses_avant():
    """Faisceaux electriques du flanc gauche, chacun d'un connecteur a l'autre : grosse tresse verte (du connecteur tenu a l'arceau, cote droit, jusqu'a la reserve de cable et au manchon etiquete du coin arriere), ses branches (actionneur, vanne carree, alternateur, compresseur), fil de la sonde du clapet, nappe du bas (conduit creme, cables noirs rayes, conduit vert) et leur boitier de jonction. Rend (cables, petites pieces)."""
    import pieces_moteur as PM
    h, n_, vt, H = Piece(), Piece(), "tresse_verte", _struts(1)["haut"]; S_ = lambda s, phi, d: _sur_bras(H, s, phi, d); F = PM.fil_souple; X4 = lambda M, *p: (M @ np.array([*p, 1.0]))[:3]
    # grosse tresse : [V] couchee contre l'arceau puis le bras superieur, prise dans les memes liens ; apres le montant elle se releve d'equerre, entre dans un manchon gris a bague blanche (865) et finit a la cloison
    q, P = F(_grosse_tresse(), R_TRESSE, 14, vt, rmin=.62); h = h + q; d = _depuis(P, V(16.52, 11.80, 65.02))
    h = h + PM.gaine_sur(P, d, d + 1.72, R_TRESSE, "gaine_noire", 14, .045, [(0, .030), (.22, .062), (.38, .040), (.56, .066), (.76, .042), (1, .036)]) + PM.gaine_sur(P, d + .16, d + .28, R_TRESSE + .044, "cable_blanc", 14, .010)
    # bout avant, cote droit : fiche, plaque tenue a l'arceau par un collier, fiche coudee et cable blanc qui rejoint le grand faisceau du moteur [E]
    d = norme(P[0] - P[1]); r = .40; o = P[0] + d * (PM.L_FICHE * r - .04); q, t, _ = _arc(187.5); w = q - o; w = w - (w @ d) * d; K = repere(o, -d, w); K2 = repere(o + d * .09, d, (0, 0, 1)); h = h + PM.fiche(r, R_TRESSE, 16, lien=True).T(K) + PM.fiche(r, .165, 12, coudee=1.55, fine=False).T(K2); a = float(np.linalg.norm(w))
    n_ = n_ + bloc(enveloppe([(0, 0, .56), (a - R_TUBE + .02, 0, .30)], 14), -.09, 0, 0, "inox").T(K) + PM.anneau(-.30, .30, R_TUBE + .003, R_TUBE + .05, 20, "inox").T(repere(q, t)); f = X4(K2, 1.50, 0, 2.85 * r)
    q, W = F([f, f + np.array([0, 0, .7]), V(-11.55, -3.75, 30.6), V(-10.85, -3.75, 28.0), V(-10.30, -3.45, 25.9), V(-10.16, -2.80, 25.08), V(-9.95, -2.10, 24.72), V(-9.94, -1.10, 24.71)], .165, 12, "cable_blanc", .6); h = h + q + balaye(np.array([V(-9.86, -2.42, 24.62), V(-9.87, -2.27, 24.64), V(-9.91, -1.60, 24.68), V(-9.94, -.98, 24.71), V(-9.94, -.82, 24.71)]), [.40, .49, .47, .43, .35], 14, "gaine_noire", lg=10.5)   # il se fond dans le grand faisceau sous un manchon noir
    # branche de l'actionneur : elle sort par le bout de la gaine noire du connecteur, se couche en travers du bras et rejoint la tresse sous un lien noir [V] (865 (655, 510), 892, 906)
    N = _repere_connecteur(); a0 = _l(N, 0, 0, 3.02); a1 = _l(N, 0, .02, 3.75); nd = au_long(P, _pres(P, S_(53.75, 55, 1.0)))
    q, P1 = F([a0, a1, S_(51.15, -90, .85), S_(52.1, -66, .83), S_(52.95, -34, .83), S_(53.45, 2, .88), nd[0] + np.array([.11, .19, -.10])], .13, 12, vt, .35, 7, 6.0); h = h + q + PM.gaine_sur(P1, .0, .55, .13, "gaine_noire", 10, .035)
    c_ = lambda e: enveloppe([(0, 0, R_TRESSE + e), (.24, 0, .15 + e)], 10); n_ = n_ + garde_sens(extrusion(c_(.03), -.11, .11, [c_(.002)], "gaine_noire").T(repere(nd[0], nd[1], P1[-1] - nd[0]))) + boite((-.02, .12), (-.10, .10), (-.10, .10), "gaine_noire").T(repere(nd[0], nd[1], (0, 1, 0)) @ tra(R_TRESSE, 0, 0))
    # branche de la vanne carree : de la tresse, par-dessus le bras, devant puis derriere et sous le boitier de l'actionneur [V] (872, 880, 906) ; gaine noire pres du connecteur
    M, o, d = _cable_vanne_carree(); q = _l(M, *(o + d * .80)); d = _d(M, *d); T_ = au_long(P, _pres(P, S_(43.0, 42, 1.0)))[0]
    q, X = F([q, q + d * .55, V(15.95, 5.32, 41.35), V(15.6, 5.73, 42.65), V(14.7, 5.86, 43.05), V(14.1, 6.45, 42.7), V(13.98, 7.0, 41.75), S_(41.1, -62, .80), S_(41.6, -24, .79), S_(42.25, 8, .80), T_ + np.array([.05, .36, .20]), T_ + np.array([-.05, .34, -.25]), au_long(P, _pres(P, T_) + .85)[0]], .125, 12, vt, .35, 7, 6.0)
    h = h + q + PM.gaine_sur(X, .0, 1.55, .125, "gaine_noire", 12, .05, [(0, .035), (.03, .05), (.36, .05), (.40, .025), (1, .015)]); a, t = au_long(P, _pres(P, T_)); n_ = n_ + _lien_commun(X, a, t, R_TRESSE + .012, .13, tete=20)
    # branche de l'alternateur : elle quitte la tresse sous un lien, descend derriere le bras (qui a recule de 0,5 in vers le moteur) puis file vers la cloison
    a, t = au_long(P, _pres(P, S_(53.05, 75, .9))); a2, _ = au_long(P, _pres(P, S_(53.75, 60, .9)))
    P2 = _branche_alternateur(P); h = h + balaye(P2, .19, 12, vt, lg=10.5)
    n_ = n_ + _lien_commun(P2, a, t, R_TRESSE + .012, .20, tete=-30)
    for q, z in ((V(10.7, -7.5, 62.0), (1, .2, 0)),): a, t = au_long(P2, _pres(P2, q)); n_ = n_ + PM.attache(a, t, .195, z)
    # branche du compresseur : de sa prise a la tresse
    b = V(9.70, 9.80, 53.70); a, t = au_long(P, _pres(P, S_(53.45, 68, .9))); q, X = F([b, b + np.array([.05, -.45, .02]), V(10.4, 9.0, 53.75), V(11.8, 8.8, 53.6), V(13.4, 8.95, 53.45), V(14.55, 9.2, 53.2), a + np.array([-.26, .30, 0]), au_long(P, _pres(P, a) + .7)[0] + np.array([-.20, .30, 0]), au_long(P, _pres(P, a) + 1.1)[0]], .13, 12, vt, .45, 7, 6.0); h = h + q; n_ = n_ + _lien_commun(X, a, t, R_TRESSE + .012, .14, tete=25)
    # boitier de jonction de l'arceau et ses quatre prises [E]
    J = _boitier_jonction(); g = "noir_satin"; n_ = n_ + bloc(rect(1.30, 2.10, .16, pas=45), -1.00, -.075, 0, g).T(J) + bloc(rect(1.38, 2.18, .18, pas=45), -.09, 0, .02, g).T(J) + aux(PM.tete_vis(.085, 6), [(x, y) for x in (-.59, .59) for y in (-.98, 0, .98)]).T(J)
    for th in (-17.8, -24.2):
        q, t, _ = _arc(th); M = repere(q, t, (0, 0, -1)); n_ = n_ + PM.anneau(-.20, .20, R_TUBE + .003, R_TUBE + .05, 20, "inox").T(M) + boite((R_TUBE + .02, R_TUBE + .09), (-.80, .80), (-.20, .20), "inox").T(M)
    PR = {"A": (-.33, .55, .205), "B": (.30, .55, .205), "C": (-.33, -.10, .205), "V": (-.08, -.70, .24)}; sort = lambda c: (X4(J, *PR[c][:2], PM.L_FICHE * PR[c][2] - .03), X4(J, *PR[c][:2], PM.L_FICHE * PR[c][2] + .35))
    for c, rc in (("A", .15), ("B", .15), ("C", .15), ("V", .19)): h = h + PM.fiche(PR[c][2], rc, 12, fine=False).T(J @ tra(*PR[c][:2]))
    # fil de la sonde du clapet : une boucle jusqu'au lien bleu du bras inferieur [V] (877, 906, triangule), puis au dos du bras jusqu'a la branche de l'alternateur
    B = _struts(1)["bas"]; sb = lambda s, dx, dy: _au(B, s)[0] + np.array([dx, dy, 0]); a = SONDE_CLAPET; j = _depuis(P2, V(14.95, 3.1, 52.5)); a2, t2 = au_long(P2, j)
    q, X = F([a + np.array([.30, -.02, .01]), a, V(14.05, -4.30, 43.72), V(13.50, -3.65, 43.72), V(13.54, -2.19, 43.46), sb(43.30, .02, -.765), sb(43.35, -.42, -.64), sb(43.9, -.72, -.20), sb(44.9, -.80, -.12), sb(45.9, -.90, -.10), sb(47.0, -.76, -.05), sb(49.0, -.74, .05), sb(51.0, -.80, .10), a2 + np.array([.16, -.55, .35]), a2 + np.array([.10, .10, .02]), au_long(P2, j - .7)[0] + np.array([.05, 0, 0])], .075, 8, "gaine_noire", .4, 8, 5.0); h = h + q
    h = h + PM.gaine_sur(P2, j - .95, j + .30, .19, "gaine_noire", 14, .06, [(0, .14), (.40, .17), (.62, .12), (1, .05)]); i = _depuis(P2, V(14.85, 8.45, 52.55)); h = h + PM.gaine_sur(P2, i - .50, i + .45, .19, "gaine_noire", 14, .06, [(0, .04), (.40, .15), (1, .14)]); n_ = n_ + PM.lien_groupe([(X, .075, sb(48.4, -.74, .02)), (np.array([_au(B, 47.0)[0], _au(B, 48.4)[0], _au(B, 50.0)[0]]), R_BRAS, _au(B, 48.4)[0])], (-.3, 1, 0))
    # nappe du bas : gaine creme dont le bout se releve et s'evase en pavillon [V] (877, 906 : levre ajustee a 1,6 pixel, tournee vers le haut et l'arriere) ; elle file sous le caisson jusqu'a la cloison
    c, n = NAPPE_BOUCHE; m = "mastic_creme"; d = norme(NAPPE[1] - NAPPE[0]); w = norme(d + n * (d @ -n)); t9 = math.acos(-n @ d); P = np.array([c - n * .50 + .45 * (w * (1 - math.cos(a)) - n * math.sin(a)) for a in np.linspace(0, t9, 7)]); P = np.vstack([P, PM.chemin([P[-1], P[-1] + d * .5] + NAPPE[2:], .47, .045, 15.0, rmin=1.25)[1:]]); L = longueur(P)
    h = h + balaye(P, np.interp(L, [0, 1.5, 3.0, 8, 9], [.37, .37, .47, .47, .43]), 20, m, lg=10.5) + (revolution([(-.40, .44), (-.12, .655), (.008, .760), (0, .79), (-.05, .795), (-.13, .74), (-.30, .595), (-.60, .40)], 28, m, seuil=60) + PM.plein([(-.47, .45), (-.39, .45)], 14, "interieur_noir")).T(repere(c, n))
    # trois cables noirs a filets blancs. Le premier sort de la gaine par la levre ; il passe avec le deuxieme dans un collier noir au bord du pavillon, puis le deuxieme longe la gaine par l'exterieur ; le troisieme longe le conduit vert : les deux groupes sont triangules sur 877 et 906 (a 0,1 in). Boitier de jonction [E]
    I_ = lambda k, dx, dy: np.array(NAPPE[k]) + np.array([dx, dy, 0]); co = V(13.68, -4.66, 39.52)
    W = [*sort("A"), V(12.10, -3.80, 38.75), V(12.75, -3.50, 38.92), V(13.42, -3.36, 38.97), V(13.87, -3.59, 39.16), V(14.30, -3.66, 39.20), V(14.30, -4.08, 39.50), V(13.86, -4.42, 39.52), co + np.array([-.10, .13, .02]), V(13.42, -4.72, 39.78), V(13.20, -5.05, 40.02), c - n * .86]; q = PM.chemin(W, .15, .05, 21.0); h = h + _raye(q, .15); C1 = q
    f = [V(17.98, -12.10, 68.4), V(17.98, -12.22, 70.9)]; W = [*sort("B"), V(11.64, -3.68, 38.84), V(12.30, -3.46, 39.27), V(13.40, -3.58, 39.50), V(14.05, -3.80, 39.58), V(14.50, -3.98, 39.66), V(14.50, -4.36, 39.78), V(14.02, -4.70, 39.66), co + np.array([.12, -.14, -.04]), V(13.84, -5.02, 40.22), V(14.02, -5.45, 40.9), V(14.08, -5.92, 41.8), I_(2, .60, -.20), I_(3, .52, -.38), I_(4, .30, -.62)] + [I_(k, .06, -.72) for k in (5, 6, 7, 8, 9)] + f; q = PM.chemin(W, .15, .05, 21.0); h = h + _raye(q, .15); C2 = q
    W = [*sort("C"), V(11.93, -4.60, 38.74), V(12.60, -4.70, 38.84), V(13.35, -4.76, 38.56), V(13.90, -4.92, 38.56), V(14.02, -5.24, 38.80), V(13.96, -5.72, 39.22), V(14.12, -6.16, 39.85), V(14.40, -6.42, 40.75), V(14.42, -6.72, 41.45), V(14.30, -6.98, 42.2), V(14.22, -7.25, 43.6), V(14.05, -7.62, 45.4), I_(5, -.55, -.62)] + [I_(k, -.50, -.66) for k in (6, 7)] + [I_(8, -.42, -.70), I_(9, -.40, -.70), V(17.72, -12.42, 68.4), V(17.80, -12.54, 70.9)]; q = PM.chemin(W, .15, .05, 21.0); h = h + _raye(q, .15); C3 = q
    M, k_ = PM.groupe([(C1, .15, co + np.array([-.10, .13, .02])), (C2, .15, co + np.array([.12, -.14, -.04]))], 12); n_ = n_ + bloc(k_(.055), -.21, .21, 0, "gaine_noire").T(M) + PM.anneau(-.05, .05, .29, .335, 12, "gaine_noire").T(M)
    for k in (5, 9):                                                                                                           # colliers communs de la gaine et des deux cables
        a, t = au_long(P, _depuis(P, NAPPE[k])); M = repere(a, t, (0, 1, 0)); I = np.linalg.inv(M); dans = lambda X: (*(I @ np.array([*_coupe_axe(X, a, t), 1]))[:2], .16); g = [(0, 0, .44), dans(C2), dans(C3)]; k_ = lambda e: enveloppe([(x, y, w + e) for x, y, w in g], 12)
        n_ = n_ + garde_sens(extrusion(k_(.11), -.34, .34, [k_(.006)], "gaine_noire").T(M)) + garde_sens(extrusion(k_(.14), -.12, .12, [k_(.10)], "inox").T(M))
    # conduit vert a rubans : ecrou et presse-etoupe au bout avant, d'ou sort la tresse qui va au boitier de jonction [E] ; rubans [V]
    q, X = F([V(13.16, -6.86, 40.42), V(13.30, -6.92, 41.4), V(13.5, -7.28, 43.6), V(13.6, -8.4, 46.0), V(13.7, -9.9, 48.5), V(14.0, -11.3, 51.5), V(14.6, -12.15, 55.0), V(15.6, -13.0, 58.5), V(16.2, -13.4, 62.0), V(16.4, -13.5, 66.0), V(16.4, -13.5, 70.9)], .50, 18, "vert_pale", fleche=.045); h = h + q
    a, t = X[0], norme(X[0] - X[1]); M = repere(a, t); h = h + PM.plein([(-.30, .55), (.04, .55)], 20, "nickel").T(M) + six_pans(1.06, .30, fin="nickel", z0=.03, deux_faces=True).T(M) + PM.plein([(.32, .44), (.62, .40), (.95, .26), (1.15, .21)], 14, "gaine_noire").T(M)
    h = h + F([a + t * .95, a + t * 1.35, V(12.72, -6.35, 38.78), V(11.80, -5.52, 38.86), sort("V")[1], sort("V")[0]], .19, 12, vt)[0]
    for d, l, fin in ((1.25, .85, "ruban_brun"), (3.6, 1.5, "manchon_rouge"), (7.5, .8, "ruban_brun")): h = h + PM.gaine_sur(X, d, d + l, .50, fin, 20, .012)
    return h, n_


# @avant durites_avant
NAPPE = [V(13.30, -5.92, 40.05), V(13.40, -5.92, 41.0), V(13.48, -5.95, 42.3), V(13.66, -6.18, 43.7), V(14.05, -6.62, 45.5), V(14.9, -7.70, 47.9), V(16.1, -9.4, 50.3), V(17.5, -10.6, 53.2), V(18.8, -10.9, 57.5), V(19.1, -10.9, 64.0), V(19.3, -11.35, 68.0), V(19.3, -11.9, 70.9)]      # [V] axe de la gaine creme du bas a gauche


# @avant durites_avant
NAPPE_BOUCHE = (V(13.05, -4.85, 40.25), np.array([-.161, .766, -.625]))      # [V] centre et normale de la levre du pavillon
