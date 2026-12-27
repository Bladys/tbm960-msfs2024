# -*- coding: utf-8 -*-
# coin bas arriere evase, plaques des penes posees sur le mur, ecrous et vis plus legers


def _fin_ar(y):
    """bout arriere de la garniture basse : le long du releve des photos, puis evase vers l'arriere au-dessus de la jupe, qui va jusqu'au chant."""
    y = np.asarray(y, float); k = rampe(-y, 11.7, 14.6); return _a_ar(np.maximum(y, -13.5)) * (1 - k) + np.interp(y, [-16.95, -14.4], [-238.02, -237.97]) * k


def champ_bosse(P):
    """garniture arriere d'une seule piece : bosse, accoudoir et son bourrelet, jupe du bas pleine jusqu'a la bande noire, pli arrondi, deux encoches nettes, bout arriere ferme."""
    x, y, a = P.T; xs, nx = x_peau(y, a), n_x(y, a); d = (x - xs) * nx; w, u = w_bande(x, y, a), u_bande(x, y, a); yy = np.maximum(y, -14.4); face = (x_bosse(yy, a) - x - .26 * (yy - y)) * .94
    px, py, bx = _JX(a), np.interp(a, _b0a, _JYP), _JB(a); tx, ty = bx - px, Y_BAS - py; l = np.hypot(tx, ty); jupe = ((x - px) * ty - (y - py) * tx) / l; ub = u_bande(bx, np.full(len(a), Y_BAS), a)
    k = rampe(-y, 11.7, 14.6); ar = (_fin_ar(y) - a) * (1 - 1.3 * k * (1 - k)); q = _smax(face, jupe, r=.42); q = _smax(q, _smax(ub - u, np.where(u < 3.2, ar, -9.0), r=1.0), r=.13); q = _smax(q, ar, r=.22)
    q = B._u2(q, _BOUR[0](P), .10); q = _smax(q, d + 1.30, a - (AF_SEP - .04), y - (Y_TAB - EP_TAB - .01), r=.08); q = np.maximum(q, np.minimum(-.25 - w, 2.9 - u))
    for v, g in zip(A_CR[1:], G_ENCOCHE): q = _smax(q, -np.maximum(_smax(np.abs(a - v) - g, u - 2.76, r=.24), -.4 - w), r=.045)
    return np.maximum(np.maximum(q, -_CYL[0](P)), -_CYL[1](P))


def retour_arriere():
    """retour noir du bord arriere : il relie le mur du chant au flanc de la bosse, qui s'en ecarte vers le bas, et se referme dans le coin sur la bande noire [M] TBM 910, F-HAHF."""
    y = np.array([-16.75, -16.2, -15.6, -14.9, -14.1, -13.2, -12.0, -10.0, -7.5, -5.0, -2.5, 0, 2.5, 5.0, 7.0, 8.4]); S_ = []
    for v in y:
        s = lieu(v, "ar"); d = float(_sur(D_MUR, s)); p = pts(s, -1.10, d + .05)[0]; a1 = max(float(_fin_ar(v)) + .10, p[2] + .5); k = float(n_x(v, a1)); q = lambda a, h: np.array([float(x_peau(v, a)) - h / k, v, a]); h0 = -d - .05; h1 = min(h0, 2.0 if v > -14 else h0 + .1) - .18
        S_.append(np.array([p, q((p[2] + a1) / 2, (h0 + h1) / 2 - .05), q(a1, h1), q(a1, h1 - .10), q((p[2] + a1) / 2, (h0 + h1) / 2 - .15), p + .10 * np.array([1.0, 0, 0])]))
    return lisse(loft(S_, "peinture_noire"), 50)


def _vis(d=.11, fin="visserie", n=8):
    """petite tete de vis bombee, creusee au centre, fermee dessous."""
    return revolution([(-.012, 0), (-.012, d), (.028, .96 * d), (.055, .56 * d), (.043, 0)], n, fin, seuil=70)


def _ecrou(r, f, l, rd=1.24, n=10):
    """ecrou a six pans chanfreine sur sa rondelle, bout de vis bombe."""
    h = .74 * r; return revolution([(-.012, r * rd), (.026, r * rd), (.036, r * .85)], n, f, seuil=60) + bloc(cercle(0, 0, r, 6), .030, .030 + h, .032, f) + revolution([(h, .50 * r), (l, .48 * r), (l + .024, 0)], 7, "acier_nu", seuil=60)


def goujon(q):
    """goujon d'un cable : disque brun-rouge de 22 mm, rondelle argentee de 17 mm et sa vis, patte argentee repliee du cote de la peau, cosse du cable, plaque noire a deux vis dorees ; q : bout du cable dans le repere du goujon [M] TBM 910, N960DH."""
    r = .433; a = np.array(q[:2], float); l = np.linalg.norm(a); a /= l; b = math.degrees(math.atan2(a[1], a[0]))
    p = bloc(rect(1.62, .86, .17, 0, .06, 45), -.02, .045, .016, "peinture_noire") + revolution([(.04, .30), (.04, r - .02), (.06, r), (.155, r), (.175, r - .02), (.175, .10)], 22, FIN_POULIE, seuil=60)
    p = p + bloc(adouci([(-.215, -.05), (.215, -.05), (.215, r + .085), (-.215, r + .085)], [0, 0, .05, .05], 90), .175, .215, .010, "nickel") + bloc(rect(.43, .05, .0, 0, r + .062), -.02, .21, .008, "nickel")
    p = p + bloc(G.enveloppe([(0, 0, .17), (l, 0, .085)], 6), q[2] - .035, q[2] + .035, .012, "nickel").T(rot("Z", b)) + revolution([(.21, .30), (.21, .335), (.292, .335), (.318, .312), (.318, .10)], 20, "nickel", seuil=60) + revolution([(.30, .205), (.345, .20), (.392, .135), (.365, .07), (.360, 0)], 12, "visserie", seuil=62)
    for x in (-.65, .65): p = p + _vis(.082, "cadmium_jaune").T(tra(x, -.20, .044))
    return p


def ferrures_porte():
    """ce que porte le chant de la porte : bagues des penes et leurs plaques noires en losange, goujons des cables, barillet et sa gaine, platines des verins, vis."""
    R = Piece()
    for n, (p, d, _) in MV.PENES.items():
        M_ = repere(p, d, (0, 1.0, 0)); g = .45 if n.endswith("AV") else .50; Mp = bord(lieu(p[1], n[-2:].lower()), -1.0, 0)[0]; o = (np.linalg.inv(Mp) @ np.append(p, 1))[:3]; Mp = Mp @ tra(o[0], o[1], 0)
        R = R + revolution([(-.40, R_BAGUE), (.105, R_BAGUE), (.135, R_BAGUE - .022), (.135, R_PENE + .052), (.10, R_PENE + .03), (-.40, R_PENE + .03)], 20, "cadmium_jaune", ferme=True, seuil=60).T(M_) + bloc(G.enveloppe([(0, 0, g), (.76, 0, .19), (-.76, 0, .19)], 9), -.02, .05, .018, "peinture_noire", trous=[cercle(0, 0, R_BAGUE - .012, 20)]).T(Mp)
        for x in (-.74, .74): R = R + _vis(.088, "cadmium_jaune").T(Mp @ tra(x, 0, .049))
    for s, n, d in ((S_GA, "AV", -1.72), (S_GR, "AR", -1.70)): M_, q = _vers(s, -1.0, d, MV.CABLES["CABLE_CAB_" + n][1]); R = R + goujon(q).T(M_)
    # sous le goujon arriere : petite vis a rondelle rouge et son long doigt noir, vis argentee
    M_ = bord(S_GR - .98, -1.0, -1.16)[0]; R = R + (tige(-.02, .055, .165, 14, FIN_POULIE, .015) + _vis(.095).T(tra(0, 0, .054))).T(M_) + bloc(G.enveloppe([(0, 0, .13), (-2.05, -.06, .085)], 7), -.02, .035, .012, "noir_satin").T(M_) + _vis(.105, "nickel", 10).T(bord(S_GR - 1.72, -1.0, -1.98)[0])
    # barillet argente a bout conique, incline de 45 degres, sur sa semelle ; sa gaine noire plonge derriere la garniture
    M_ = bord(S_BAR, -1.0, -1.62)[0] @ rot("Z", 135); R = R + (bloc(rect(.90, .40, .10, -.05, 0, 45), -.02, .10, .025, "peinture_noire") + (revolution([(-.52, 0), (-.52, .17), (-.485, .205), (-.33, .205), (-.31, .185), (-.25, .185), (-.23, .205), (.17, .205), (.42, .10), (.44, .068), (.62, .050), (.64, 0)], 14, "nickel", seuil=50) + tige(.60, .86, .022, 5, "acier_nu", .004)).T(tra(0, 0, .27) @ rot("Y", 90))).T(M_)
    g = (M_ @ np.array([[-.46, 0, .27, 1], [-.80, 0, .26, 1], [-1.15, .03, .16, 1], [-1.50, .10, -.05, 1], [-1.80, .20, -.35, 1]]).T).T[:, :3]; R = R + balaye(G.souple(g, .40), .082, 8, "gaine_noire")
    # platine noire du verin avant : trois vis, et la rotule au quatrieme coin, du cote de la peau et de la charniere [M]
    M_, q = _vers(6.7, -1.0, -1.70, MV.VERINS["VERIN_CAB_AV"][1]); z = q[2]; v = [(np.linalg.inv(M_) @ bord(a, -1.0, b)[0][:, 3])[:2] for a, b in ((8.85, -1.28), (8.95, -2.10), (6.75, -2.10))]; axe = lambda z: revolution([(.05, .20), (.10, .20), (.13, .12), (z - .05, .11), (z, 0)], 10, "acier_nu", seuil=50)
    R = R + (bloc(G.enveloppe([(x, y, .20) for x, y in v] + [(q[0], q[1], .26)], 6), -.02, .08, .025, "peinture_noire") + axe(z).T(tra(q[0], q[1], 0)) + somme([_vis(.125, "cadmium_jaune", 10).T(tra(x, y, .079)) for x, y in v])).T(M_)
    # platine du verin arriere, au fond du renfoncement du chant
    M_, q = _vers(S_VR, float(_sur(E_MUR, S_VR)), -1.75, MV.VERINS["VERIN_CAB_AR"][1]); R = R + (bloc(adouci([(q[0] - .78, q[1] - .44), (q[0] + .78, q[1] - .44), (q[0] + .50, q[1] + .44), (q[0] - .50, q[1] + .44)], .14, 45), -.02, .09, .025, "peinture_noire") + axe(q[2]).T(tra(q[0], q[1], .01)) + somme([_vis(.10, "cadmium_jaune").T(tra(q[0] + x, q[1] - .24, .089)) for x in (-.54, .54)])).T(M_)
    # vis en relief du mur du chant avant, puis de la plaque noire du flanc [M]
    for y in (19.0, 22.95, 26.35): R = R + _vis(.12, "visserie", 10).T(bord(lieu(y + .75, "av"), -1.0, -1.70)[0])
    for y, d in ((-5.7, -1.35), (-12.0, -.98), (-12.9, -.98)): R = R + _vis(.10).T(bord(lieu(y, "av"), E_MUR_AV, d)[0])
    for y, d in ((1.55, 2.45), (-1.8, 2.50)): R = R + _vis(.095).T(_flanc(y, d))
    return lisse(R, 55)
