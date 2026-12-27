# ================================================================== petites pièces allégées, profils plus justes
def ouies():
    """ouïes d'aération de la porte de visite arrière : six groupes de trois écopes emboîtées, embouties dans la tôle, ouvertes vers l'arrière, peintes aussi à l'intérieur, fond noir [M N2PD]. Dos ouvert, noyé."""
    u = np.array([-1, -.93, -.66, 0, .66, .93, 1]); h = .37 * (1 - np.abs(u) ** 4.2) ** .85; g = np.array([0, .42, .80, 1.0]); A = np.array([.845, .600, .330, 0, .014, .34, .34]); P = []; m = len(u); D = np.stack([-.012 + (h + .012) * q for q in g] + [np.maximum(h - .045, 0) - .012, .55 * h - .012, np.full(m, -.012)], 1)
    for a0 in A_OUIES:
        for k in range(3):
            for x0 in (2.75, -2.75): P.append((x0 + 2.05 * u[:, None] * np.ones(len(A)), a0 + .85 * k + A[None] * np.ones((m, 1)), D))
    X, Aa, Dd = (np.array([p[i] for p in P]) for i in range(3)); G = S.ventre(X, Aa, Dd); q = Piece(); fv = "ventre_ext"
    for p in G: q = q + nappe(p[:, :6], fv) + nappe(p[:, 5:], NOIR)
    return q
def raccord_quille():
    """raccord de pied, dehors : pan oblique du ventre au haut de la partie plane, coupé d'une petite marche ; il porte les vis de la porte de visite, une par rang [M N14NX, F-HAHF, N2PD de derrière] [E largeur sur le ventre]. Dos ouvert, noyé."""
    q = Piece()
    for a0, a1 in ((-273.95, -313.74), (-313.84, -330.9)):
        a = np.r_[a0, a0 - 1.4, np.linspace(a0, a1, 9)[1:-1], a1 + .25, a1] if a0 > -300 else np.r_[a0, a0 - .25, VIS_QUILLE[:, 1], a1 + .7, a1]; k = np.interp(-a, [273.95, 275.35], [.10, 1]); y, _ = pied_quille(a, E_QUI); h = au_dela(np.where(a < -330.8, -331.45, a), .9 * np.interp(-a, [273.95, 275.35, 326, 330.9], [.10, 1, 1, .15])); b = sur_quille(y - k * (y - Y_PLAT(a)), a, E_QUI); C = sur_quille(y, a, E_QUI)
        d = h - b; N = np.cross(np.gradient(b, axis=0), d); N /= np.linalg.norm(N, axis=1)[:, None]; N = np.where(((b + .5 * d - C) * N).sum(1)[:, None] < 0, -N, N); u = (H_TRAIT(a) / (y + .25 - Y_PLAT(a)))[:, None]; m = .045 * k[:, None]
        G = np.stack([h + [0, .06, 0], h + .012 * N, b + u * d + m * N, b + (u - .02) * d + .004 * N, b + .010 * N_QUI, b - .03 * N_QUI], 1); note(G[:, 1:5], np.repeat(N[:, None], 4, 1)); q = q + nappe(G, EXT, ref=2) + somme([bouche(np.vstack([G[i], C[i][None] + [-.05, .07, 0]]), EXT) for i in (0, -1)])
    return q
def quille():
    """quille gauche, en deux parties : l'arrière se démonte avec la porte de visite ; pan de raccord dehors, bourrelet à encoches dedans."""
    f = lambda a, y, w: sur_quille(y, a, w); k0 = np.linspace(0, 1, 8)[1:-1]; k1 = np.linspace(0, 1, 5)[1:-1]; y, a = pied_quille([AV_QUI] + list(-273.4 - 40.4 * k0) + [AJ_QUI] + list(-313.8 - 17.9 * k1) + [AR_QUI]); y = y + .15; j = 7; yb = -11.25; aj = lambda q: AJ_QUI(q)
    C1 = [(float(AV_QUI(y[0])), y[0])] + list(zip(a[1:j], y[1:j])) + [(float(aj(y[j])) + .035, y[j]), (float(aj(yb)) + .035, yb), (-278.2, -22.0)]; C2 = [(float(aj(y[j])) - .035, y[j])] + list(zip(a[j + 1:-1], y[j + 1:-1])) + [(float(AR_QUI(y[-1])), y[-1]), (-326.8, -8.1), (float(aj(yb)) - .035, yb)]
    q = raccord_quille()
    for C, R in ((C1, {len(C1) - 1: .18}), (C2, {len(C2) - 2: .18})): q = q + plaque(T.arrondi(C, [R.get(i, 0) for i in range(len(C))], .08), -E_QUI, E_QUI, f, EXT, r=.045, n=1, appui=.03)
    for a0, a1 in ((-273.95, -313.25), (-314.35, -325.2), (-325.8, -330.9)):
        a = np.linspace(a0, a1, max(4, int(abs(a1 - a0) / 5) + 1)); a = np.r_[a[0], a[0] - .25, a[1:-1], a[-1] + .25, a[-1]]; s = np.interp(-a, [273.95, 274.6, 330.2, 330.9], [.10, 1, 1, .10]) * .24; y, a = pied_quille(a, -E_QUI); L = sur_quille(y, a, -E_QUI); L[:, 2] = a; g = S.ventre(L[:, 0] - .3, a); A = unit(g - np.stack([L[:, 0], y, a], 1)); t = np.gradient(L, axis=0); NB = np.broadcast_to(-N_QUI, L.shape); B = np.cross(NB, unit(t)); B = np.where(B[:, 1:2] > 0, -B, B); NA = np.cross(A, unit(t)); NA = np.where(NA[:, 1:2] > 0, -NA, NA); q = q + cordon(L, A, B, NA, NB, s, EXT, True, .035, .05)
    return q
def cordon(L, A, B, NA, NB, s, fin=EXT, bombe=False, h=.010, noie=.03):
    """congé le long du coin L entre deux faces : A et B, directions unitaires le long des faces en s'éloignant du coin ; NA, NB, leurs normales ; s, largeur (par point) ; h, hauteur de la lèvre sur la face A ; noie, profondeur de la base sous les deux faces ; bouts fermés, dessous ouvert, noyé."""
    L, A, B, NA, NB = (np.broadcast_to(np.asarray(q, float), np.shape(L)) for q in (L, A, B, NA, NB)); k = np.linspace(0, 1, 5)[1:-1, None, None]; s = np.broadcast_to(np.asarray(s, float).reshape(-1, 1), (len(L), 1)); a, b = L + s * A, L + s * B
    m = [L + s * (cs(t) * A + sn(t) * B) for t in (0, 30, 60, 90)] if bombe else [a + h * NA] + [(1 - q) ** 2 * (a + h * NA) + 2 * q * (1 - q) * (L + .04 * s * (A + B)) + q ** 2 * (b + .010 * NB) for q in k] + [b + .010 * NB]
    G = np.stack([a - noie * NA] + m + [b - noie * NB], 1); O = L - (noie + .01) * (NA + NB); return nappe(G, fin, ref=len(m) // 2) + somme([bouche(np.vstack([G[i], O[i][None]]), fin) for i in (0, -1)])
def antenne_nav():
    """demi-antenne NAV gauche : lame en flèche au nez renflé, bride en escalier vissée sur le flanc de la dérive, dessus et dessous. Rend la pièce, puis ses quatre vis."""
    ph = np.array([0, 38, 68, 86.0]); s = np.r_[-.03, .04, .12, .30, .60, 1 - .027 * (1 - sn(ph))][:, None]; e = np.r_[np.ones(5), cs(ph)][:, None]; af, ar = -349.25 - 2.6 * s, -361.9 - 1.4 * s; c = np.abs(ar - af); b = 1 - cs(np.array([0, 34, 64, 90.0])); k = np.r_[b, 1 + 60 * np.array([.18, .40, .65, .85]), 0]      # du nez rond à l'arrière
    e0 = lambda t: .30 + .30 * np.exp(-(np.maximum(s, 0) / .055) ** 2) * np.exp(-(t * c) ** 2); L = []
    for i, w in enumerate(b): L.append(w * .5 * e0(0 * s) / c)
    L += [q + 0 * s for q in (.20, .45, .72)] + [1 - w * .5 * .30 / c for w in b[::-1]]; t = np.concatenate(L, 1); a = af + (ar - af) * t; xr = x_derive(Y_NAV, a); x = xr + (8.14 + .009 * (-351.8 - a) - xr) * s; w = np.minimum(np.minimum(t, 1 - t) * c / (.5 * e0(t)), 1); h = .5 * e0(t) * np.sqrt(np.maximum(1 - (1 - w) ** 2, 0)) * e; h[:, [0, -1]] = 0; H, B = (np.stack([x, Y_NAV + k * h, a], -1) for k in (1, -1)); G = np.concatenate([H, B[:, ::-1][:, 1:]], 1)
    f0 = np.array([0, 34, 64, 90.0]); c0 = np.r_[cs(f0), 0, 0, 0, 0 * f0]; c1 = np.r_[0 * f0, 0, 0, 0, cs(f0[::-1])]; m0 = np.r_[sn(f0), 1, 1, 1, sn(f0[::-1])]; p0 = c0[:, None] * np.array([.306, 0, .952]) + c1[:, None] * np.array([-.17, 0, -.985]); p1 = np.r_[np.zeros(5), sn(ph)][:, None, None] * np.array([1.0, 0, 0])      # nez, arrière et bout ronds : normales
    for k, P in ((1, H), (-1, B)): note(P[1:], unit(e[..., None] * (p0 + m0[:, None] * np.array([0, k, 0.0])) + p1)[1:])
    fin = "antenne_blanche"; q = nappe(G, fin, ref=0, V=s) + echelle(H[-1], B[-1], fin); f = lambda u, v, w: sur_derive(v, u, w)
    for k, C, R in ((-1, [(-349.55, 0), (-349.85, .40), (-351.95, .50), (-352.35, 1.30), (-358.75, 1.38), (-358.95, .62), (-362.95, .55), (-362.95, 0)], [0, .20, .22, .25, .22, .12, .24, 0]), (1, [(-352.1, 0), (-352.45, .86), (-358.95, .86), (-359.15, .42), (-361.6, .40), (-361.6, 0)], [0, .26, .20, .10, .18, 0])): q = q + plaque(T.arrondi([(u, Y_NAV + k * v) for u, v in C], R, .18), -.05, .33 if k < 0 else .26, f, fin, r=.05, n=1, dos=False, appui=.03)
    a = np.linspace(-352.6, -358.6, 4)
    for k, d in ((1, .26), (-1, .33)): L = sur_derive(np.full(4, Y_NAV + k * .148), a, d); q = q + cordon(L, np.array([1.0, 0, 0]), np.array([0, k, 0.0]), np.array([0, k, 0.0]), np.array([1.0, 0, 0]), .17, fin)
    a = np.array([-353.8, -357.0]); y = np.r_[Y_NAV - .78, Y_NAV - .80, Y_NAV + .53, Y_NAV + .53]; a = np.r_[a, a]; return q, tetes(flanc_d(y, a, 1, np.array([.33, .33, .26, .26])), "vis_inox", .32)
def detecteur_givre():
    """détecteur de givre, à droite de la dérive : embase ronde, mât profilé et sonde vibrante, tout noir [M F-HAHF, N961PG]. Rend la pièce, puis ses dix vis."""
    y, a = GIVRE; M = repere(sur_derive(y, a, 0, -1), nor_derive(y, a, -1), (0, 0, 1)); f = lambda u, v, w: np.stack([u, v, w], -1); s = np.r_[.3 * (1 - cs(np.array([0, 24, 47, 69, 90]))), .52, .76, 1]; h = .355 * np.sqrt(np.clip(s / .3, 0, 1) * (2 - np.clip(s / .3, 0, 1))) * np.where(s > .3, 1 - (np.maximum(s - .3, 0) / .7) ** 1.7 * .93, 1); X = 1.05 - 2.5 * s; C = np.r_[np.c_[X, h], np.c_[X, -h][::-1][:-1]]
    C2 = T.decale(T.direct(C), .10); t = 360 * np.arange(32) / 32; D = np.concatenate([np.stack([v * cs(t), v * sn(t), np.full(32, .075)], 1) for v in (1.31, .2)]); note(D @ M[:3, :3].T + M[:3, 3], np.broadcast_to(M[:3, 2], D.shape)); q = revolution([(-.03, 1.38), (.045, 1.38), (.075, 1.31), (.075, .2)], 32, "noir_satin", seuil=30) + plaque(C2, .03, .19, f, "noir_satin", r=.09, n=1, dos=False) + plaque(C, .10, 2.05, f, "noir_satin", r=.03, n=1, dos=False)
    q = q + revolution([(2.03, .18), (2.10, .17), (2.115, .12), (2.87, .12), (2.98, .085), (3.03, 0)], 12, "acier_sombre", seuil=50); t = np.array([*range(15, 375, 60), 45, 135, 225, 315]); r = np.r_[np.full(6, 2.95), np.full(4, 2.05)]; P = np.array([(M @ np.array([u, v, 0, 1.0]))[1:3] for u, v in zip(r * cs(t), r * sn(t))]); g = lambda i: flanc_d(P[i, 0], P[i, 1], -1)
    return q.T(M), decal(tetes(g(slice(0, 6)), "vis_doree", .36), tetes(g(slice(6, 10)), "vis_doree", .27))
def perditance(p, n, d):
    """déperditeur statique de 240 mm : embase de tôle rivée et peinte avec la gouverne (point p sous le bout avant, normale n), corps beige fuselé à patte pointue, courte tresse, manchon, tige de carbone dirigée suivant d, bague et pointe [M N2PD, points triangulés, vu de près ; N14NX]."""
    n, d = (np.asarray(v, float) / np.linalg.norm(v) for v in (n, d)); d = d - (d @ n) * n; d /= np.linalg.norm(d); M = repere(p, n, d); f = lambda u, v, w: np.stack([u, v, w], -1)
    q = plaque(T.arrondi([(-.42, 0), (-.06, -.20), (1.98, -.20), (1.98, .20), (-.06, .20)], [.05, .12, .10, .10, .12], .10), -.04, .055, f, EXT, r=.02, n=1, dos=False) + repete(dome(.17, .045, EXT), (np.array([[.14, 0, .055], [1.80, 0, .055]]), np.array([[0, 0, 1.0]] * 2)))      # embase et ses deux rivets, à la couleur de la livrée
    b = revolution([(.22, 0), (.34, .075), (.72, .135), (1.25, .150), (1.62, .125), (1.86, .080)], 12, "plenum_beige", seuil=50) + revolution([(1.84, .062), (2.30, .062)], 8, "tresse_metal", seuil=60)      # corps collé, tresse
    b = b + revolution([(2.26, .062), (2.30, .098), (2.72, .092), (2.80, .050), (8.55, .046), (8.55, .070), (8.85, .070), (8.85, .046), (9.20, .040), (9.25, 0)], 8, "composite_noir", seuil=40, fins=["caoutchouc_noir"] * 3 + ["composite_noir"] + ["cadmium_jaune"] * 3 + ["composite_noir"] * 2)
    return (q + b.T(repere((0, 0, .165), (cs(4.0), 0, sn(4.0)), (0, 1, 0)))).T(M)
def section_car(t, e=0.0, haut=-.03):
    """section du carénage à t, rentrée de e : 11 points du dehors vers le fuselage ; flanc extérieur presque d'aplomb, flanc intérieur penché, coins arrondis, fond bombé ; le bas de la bouche est un peu plus en arrière que le haut."""
    h, bo, co, m, bi, ci = (float(_CAR[k](t)) for k in ("T", "BO", "CO", "D", "BI", "CI")); r = .32; P2 = np.array([.5 * (bo - bi), m - e]); Q = []
    for s, b, c in ((1, bo, co), (-1, bi, ci)):
        P0, P1 = np.array([s * (h - e - (h - b) * (haut + .03) / (c + .03)), haut]), np.array([s * (b - .9 * e), c - e]); l1, l2 = np.linalg.norm(P0 - P1), np.linalg.norm(P2 - P1); k = min(r, .65 * l1, .75 * l2); f, g = P1 + k * (P0 - P1) / l1, P1 + k * (P2 - P1) / l2; Q.append(np.array([P0, f] + [(1 - u) ** 2 * f + 2 * u * (1 - u) * P1 + u ** 2 * g for u in (.33, .67)] + [g, P2]))
    q = np.vstack([Q[0], Q[1][:-1][::-1]]); w = float(np.interp(t, [0, 2], [1, 0])); return sous(X_CAR + q[:, 0], t + w * (.12 - (.125 + .047 * q[:, 0]) * np.maximum(q[:, 1], 0)), q[:, 1])
def guignol():
    """carénage de biellettes sous la profondeur gauche : écope en goutte ouverte vers l'arrière, noire dedans, sa bride à trois oreilles et trois vis noires [M] et la vis du vérin de tab [E]. Dessus ouvert, noyé dans la tôle."""
    R = [section_car(t) for t in (4.5, 4.44, 4.28, 4.0, 3.55, 2.9, 2.0, .9, 0)]; I = [section_car(t, e, .075) for t, e in ((0, .055), (1.0, .11), (3.1, .16))]; q = nappe(np.array(R), EXT, ref=5) + nappe(np.array([R[-1], I[0]]), EXT) + nappe(np.array(I), NOIR, ref=5) + bouche(R[0], EXT) + bouche(I[-1], NOIR)
    V = [(44.33, 1.32), (40.03, 1.32), (42.17, 5.27)]; t = np.array([2.1, 2.7, 3.3, 3.85, 4.25, 4.6]); b = _CAR["T"](np.minimum(t, 4.45)) + .28; o = lambda c, K: [(c[0] + .40 * sn(k), c[1] + .40 * cs(k)) for k in K]; g = np.vstack([[(X_CAR + 1.80, .13), (X_CAR + 1.95, .55)], o(V[0], (150, 105, 62, 22)), np.stack([X_CAR + b, t], 1)]); C = np.vstack([g, o(V[2], (72, 36, 0, -36, -72)), (g * [-1, 1] + [2 * X_CAR, 0])[::-1]])
    f = lambda x, t, d: sur_plan(x, ligne_tab_prof(x) + t, -1, d); q = q + plaque(C, -.045, .05, f, EXT, r=.02, n=1, dos=False)
    b = revolution([(-.01, .215), (.03, .215), (.04, .18), (.14, .175), (.17, .13), (.11, 0)], 8, "acier_phosphate", seuil=50); x, t = np.array(V).T; P = f(x, t, .05); q = q + repete(b, (P, unit(f(x, t, .3) - P)))
    o, e = sous(42.3, 3.14, .80), sous(42.3, 1.45, .80); l = float(np.linalg.norm(e - o)); return q + revolution([(.14, .26), (.20, .075), (l - .03, .075), (l, 0)], 8, "acier_sombre", seuil=40, fins=["acier_sombre", "visserie", "visserie"]).T(repere(o, e - o, (1, 0, 0)))      # vérin [E] : à peine visible au fond
def biellettes_prof():
    """les deux biellettes d'un tab de profondeur, de la traverse poussée par l'écrou du vérin aux boulons des guignols [E] : on n'en voit que les œils au fond de la bouche [M vue arrière N2PD]."""
    q = Piece()
    for A, B in BIELLES_PROF: A, B = np.array(A), np.array(B); l = float(np.linalg.norm(B - A)); q = q + revolution([(0, .085), (l - .30, .085), (l - .22, .062), (l - .10, .062)], 8, "acier_sombre", seuil=50).T(repere(A, B - A, (1, 0, 0))) + revolution([(-.075, 0), (-.075, .135), (.075, .135), (.075, 0)], 10, "acier_sombre", seuil=50).T(repere(B, (1, 0, 0)))
    a, b = (np.array(k[0]) for k in BIELLES_PROF[::-1]); u = unit(b - a); l = float(np.linalg.norm(b - a)); c = a + u * (42.3 - a[0]) / u[0]; return q + revolution([(-.12, 0), (-.12, .10), (l + .12, .10), (l + .12, 0)], 8, "acier_sombre", seuil=50).T(repere(a, u)) + revolution([(-.22, .078), (-.22, .17), (.22, .17), (.22, .078)], 10, "cuivre", seuil=50).T(repere(c, GLISSE_PROF, (1, 0, 0)))
def guignols_tab():
    """les deux guignols triangulaires sous le tab de profondeur gauche, leurs boulons, et le petit bloc noir qui pend sous celui du dehors [M six photos ; bloc : P N14NX, rôle inconnu]."""
    q = Piece(); C = T.arrondi([(-2.50, -.06), (-2.50, .20), (.02, 1.355), (-.28, -.06)], [0, .12, .16, 0], .11); f = lambda t, d, x: sous(x, t, d, True)
    for x, s in GUIGNOLS:
        q = q + plaque(C, x - .11, x + .11, f, "soute_gris", r=.025, n=1); P = sous(x, *PIVOT_GUIGNOL, True); N = (s, 0, 0)
        q = q + revolution([(.09, .155), (.135, .155), (.14, .112), (.21, .110), (.23, 0)], 8, "soute_gris", seuil=30).T(repere(P, N)) + revolution([(-.42, 0), (-.41, .105), (-.325, .105), (-.325, .055), (-.09, .055)], 8, "acier_phosphate", seuil=30).T(repere(P, N))
    return q + plaque([(-1.05, .78), (-1.05, 1.09), (-.77, 1.09), (-.77, .78)], 43.0, 43.29, f, "noir_satin", r=.02, n=1)
def vis_longeron():
    """âme du longeron arrière du plan : ligne de rivets et deux gros boulons au pied (décalcomanies) ; trous d'allègement et de passage, joint entre ses deux tronçons (solides sombres) [M N2PD]."""
    x = 6.93 + 1.211 * np.arange(27); xb = np.array([4.46, 5.95]); n = unit(np.array([.0395, 0, -1.0])); f = lambda x, h: (np.stack([x, y_plan(x, levre_bas(x), -1) + h, longeron(x)], 1), np.broadcast_to(n, (len(x), 3))); q = Piece()
    for x0, h, r, k in ((51.9, 2.07, .95, 18), (72.05, 1.94, .95, 18), (34.6, 1.36, .28, 10), (8.1, 1.52, .23, 8)): q = q + repete(revolution([(-.03, r), (.012, r - .01), (.012, 0)], k, NOIR), f(np.array([x0]), h), (0, 1, 0))
    for x0, l in ((66.9, .04), (40.4, .05), (3.52, .24)): a = float(longeron(x0)); q = q + boite((x0 - l, x0 + l), tuple(float(y_plan(x0, a, c)) - .10 * c for c in (-1, 1)), (a - .012 - .04 * l, a + .03), "gris_boitier" if x0 == 40.4 else NOIR, 0)
    return filet(f(x[[0, 9, 18, 26]], .40), "rivets_peau_28", 1.1), tetes(f(xb, .63), "vis_inox", .43), q
def ferrures():
    """ferrures fixes : chapes de charnière dans les deux encoches de la direction, bras des charnières des profondeurs, du longeron à l'axe."""
    e1 = np.array([0, .6764, 1.0]) / OBL; n = np.array([0, 1.0, -.6764]) / OBL; q = Piece(); g = Piece(); axe = lambda z, r, fin="visserie", k=8, c=.03: revolution([(-z, 0), (-z, r - c), (c - z, r), (z - c, r), (z, r - c), (z, 0)], k, fin, seuil=50)
    for y, l, b, h, fin in ((52.68, .95, .46, .16, "acier_phosphate"), (93.44, .55, .32, .09, "peinture_blanche")):      # au milieu, et sous la corne, où elle est claire [P N14NX, F-HAHF]
        M = repere((0, y, float(axe_dir(y))), n, e1); u = nez_dir(y)[0] + JEU_NEZ + .15; C = T.arrondi([(u, -l), (u, l), (.75 * u - .5, b), (-.24, .26), (-.24, -.26), (.75 * u - .5, -b)], [0, 0, .5 * b, .24, .24, .5 * b], .20); q = q + plaque(C, -h, h, lambda u, v, w: np.stack([u, v, w], -1), fin, r=.03, n=1).T(M) + (axe(h + .14, .14) + axe(h + .08, .21, "acier_sombre")).T(M)
    for x, t, h, b, k in ((X_CHM, .15, .42, .43, ((4.52, -1.25), (4.52, 2.24), (2.9, 2.06), (.15, .44))), (X_CHE, .085, .36, .12, ((3.62, -1.0), (3.62, 1.93), (2.3, 1.78), (1.85, 1.25), (.12, .38)))): M = rep_axe(x); M = M if x < 80 else repere(np.array([x, float(milieu_plan(x, axe_prof(x))), float(axe_prof(x))]), (1, 0, 0), (0, 0, 1)); g = g + (plaque(T.arrondi([(-h, -h), *k, (-h, h)], [.97 * h, *([0, 0, .3, .5, 0] if len(k) == 5 else [0, 0, .3, 0]), .97 * h], .24), -t, t, lambda u, v, w: np.stack([u, v, w], -1), "peinture_blanche", r=.02, n=1) + axe(b, .16) + (boite((4.38, 4.62), (-2.2, 2.28), (-1.2, .70), "plenum_beige", .04) if x < 80 else Piece())).T(M)      # bras blancs, du longeron à l'axe ; axes ; embase grise de la charnière du milieu [M N2PD]
    P = [(42.2, .10, -.35), (42.2, .32, .90), (41.9, .45, 2.0), (41.5, .48, 2.9), (41.35, .30, 3.35), (41.1, -.15, 3.62), (40.7, -.70, 3.70), (40.1, -1.72, 3.70), (39.7, -1.97, 3.72), (38.5, -2.12, 4.0), (37.4, -2.12, 4.76)]; g = g + tube([(x, float(milieu_plan(x, axe_prof(x))) + y, float(axe_prof(x)) + a) for x, y, a in P], .045, 5, "noir_satin")      # câble du vérin de tab, du pied du longeron à l'axe de la gouverne, avec son mou [M sa partie visible, N2PD de profil] [E le reste]
    y = 52.68; e = np.array([1.0, -.6764]) / OBL; o = np.array([y, float(axe_dir(y))]); p = np.array([.6764, 1.0]) / OBL; u = nez_dir(y)[0] + JEU_NEZ + .15; m = np.array([o + w * e + u_ * p for w, u_ in ((-.40, u), (.40, u), (.40, -.03), (-.40, -.03))])      # écrans noirs dans l'axe des deux encoches de la direction : on n'y voit pas le jour [M N14NX]
    for c in (m, np.array([(93.90, -383.38), (94.60, -383.88), (94.90, -384.92), (94.36, -385.90), (92.90, -386.20), (92.97, -385.05)])): A, B = (np.c_[np.full(len(c), x), c] for x in (.03, -.03)); q = q + bouche(A, NOIR) + bouche(B[::-1], NOIR) + echelle(np.vstack([A, A[:1]]), np.vstack([B, B[:1]]), NOIR)
    return q, g
