def vis_boudins():
    """vis des boudins : 13 le long du bord arrière et une au bout du bas par face de dérive, 26 par face et par demi-plan. Rend celles de la dérive, puis celles du plan gauche."""
    y = np.array([43.65, 47.6, 51.4, 55.35, 59.25, 63.2, 67.1, 71.8, 76.9, 81.7, 86.5, 90.7, 94.2]); a = BOUDIN_AR(y) + np.r_[.30, np.full(12, .52)]; y, a = np.r_[y, 45.96], np.r_[a, -311.73]; D = [tetes(flanc_d(y, a, c, .06), "vis_doree", .37) for c in (1, -1)]
    x = 10.45 + 3.365 * np.arange(26); a, b = (ba_plan(x) - l(x) + .36 for l in (corde_haut, corde_boudin)); k = x < 99; return decal(*D), decal(rondes(face_p(x[k], a[k], 1, .06), .52, .30), rondes(face_p(x[k], b[k], -1, .06), .52, .30))
def vis_ventre(ql):
    """dessous arrière : vis peintes de la porte de visite (colonne du milieu, coutures avant et arrière, raccords des quilles) ; deux vis claires du dessous du cône ; deux trous de purge."""
    x = np.array([0, 0, 0, 0, 2.85, -2.85, 5.5, -5.5, 4.1, -4.1]); a = np.array([-328.9, -322.3, -316.0, -314.75, -314.75, -314.75, -314.75, -314.75, -333.3, -333.3]); v = tetes(Sur(ql).flanc(*VIS_QUILLE.T, 1), "vis_peinte_8"); q = decal(tetes(sur_ventre(x, a), "vis_peinte_8"), v, miroir(v))
    a = np.array([-365.98, A_FIN + .44]); c = rondes(sur_coque(np.full(2, np.pi), a), .44, .26, "vis_inox"); return q, c, repete(revolution([(-.03, 0), (-.03, .19), (.012, .17), (.012, 0)], 12, NOIR), sur_ventre(np.array([.42, -.42]), np.array([-307.7, -307.7])))
def vis_direction():
    """vis de la gouverne de direction : joint oblique du haut et plaque de charnière des deux côtés, avant du tab à droite (rondelle claire) ; trappe ronde à droite (peintes)."""
    y0, a0, _, r = TRAPPE_DIR; t = 10 + 60 * np.arange(6); y = np.array([46.25, 42.5]); return decal(*[rondes(flanc_d(*VIS_DIR.T, c), .60, .35) for c in (1, -1)], rondes(flanc_d(y, ligne_tab_dir(y) + .5, -1), .50, .30)), tetes(flanc_d(y0 + r * sn(t), a0 + r * cs(t), -1), "vis_peinte_8")
def vis_profondeur():
    """vis peintes de la profondeur gauche : devant la fente du tab, joint de la corne, trappes rondes du dessous."""
    x = np.array([2.78, 5.16, 7.53, 9.90, 12.23]); q = [tetes(face_p(np.r_[x, VIS_CORNE[:, 0]], np.r_[ligne_tab_prof(x) + e, VIS_CORNE[:, 1]], c), "vis_peinte_8") for c, e in ((1, .05), (-1, -.57))]
    for x0, a0, _, r, n, d in TRAPPES_PROF: t = 360 * (np.arange(n) + d) / n; q.append(tetes(face_p(x0 + r * cs(t), a0 + r * sn(t), -1), "vis_peinte_8"))
    return decal(*q)
def dome(d=.36, h=.10, fin="vis_peinte"):
    """rivet à tête ronde, peint (base ouverte, noyée)."""
    r = d / 2; return revolution([(h, 0), (.72 * h, .66 * r), (-.03, r)], 9, fin, seuil=80)
def vis_arete(ad, dv):
    """arête dorsale : onze vis à rondelle claire par côté ; pied de dérive : huit rivets à tête ronde par côté, en relief [M N14NX]."""
    A, D = Sur(ad), Sur(dv); y = np.array([45.45, 43.08, 40.3, 37.5, 34.65, 31.72]); a = np.r_[-311.26, -313.74, A_JD(y[2:]) + .66]; b = np.array([-298.8, -286.5, -274.0, -261.2, -255.0]); y, a = np.r_[y, S.toit(_PIED_DOR(b), b)[:, 1] + np.array([.55, .61, .70, .70, .70])], np.r_[a, b]; k = np.linspace(0, 1, 5); yr, ar = np.r_[33.16, 32.26, 31.37, 32.93 - 4.0 * k], np.r_[-305.68, -304.79, -303.90, -338.44 + 3.0 * k]
    return decal(*[rondes(A.flanc(y, a, c), .66, .36) for c in (1, -1)]), somme([repete(dome(), D.flanc(yr, ar, c)) for c in (1, -1)])
def vis_longeron():
    """âme du longeron arrière du plan : ligne de rivets et deux gros boulons au pied (décalcomanies) ; trous d'allègement et de passage, joint entre ses deux tronçons (solides sombres) [M N2PD]."""
    x = 6.93 + 1.211 * np.arange(27); xb = np.array([4.46, 5.95]); n = unit(np.array([.0395, 0, -1.0])); f = lambda x, h: (np.stack([x, y_plan(x, levre_bas(x), -1) + h, longeron(x)], 1), np.broadcast_to(n, (len(x), 3))); q = Piece()
    for x0, h, r, k in ((51.9, 2.07, .95, 18), (72.05, 1.94, .95, 18), (34.6, 1.36, .28, 10), (8.1, 1.52, .23, 8)): q = q + repete(revolution([(-.03, 0), (-.03, r), (.012, r - .01), (.012, 0)], k, NOIR), f(np.array([x0]), h), (0, 1, 0))
    for x0, l in ((66.9, .04), (40.4, .05), (3.52, .24)): a = float(longeron(x0)); q = q + boite((x0 - l, x0 + l), tuple(float(y_plan(x0, a, c)) - .10 * c for c in (-1, 1)), (a - .012 - .04 * l, a + .03), "gris_boitier" if x0 == 40.4 else NOIR, 0)
    return filet(f(x[[0, 9, 18, 26]], .40), "rivets_peau_28", 1.1), tetes(f(xb, .63), "vis_inox", .43), q
def vis_racine(tb, *p):
    """vis claires du congé d'emplanture et du cône, à gauche ; petite vis peinte au flanc du tablier."""
    return rondes(Sur(*p).flanc(*VIS_RACINE.T, 1), .48, .28, "vis_inox"), tetes(Sur(tb).flanc(26.92, -360.6, 1), "vis_peinte_8")      # tablier : tête entière au-dessus du toit (y 26,55) [M F-HAHF]
def antenne_nav():
    """demi-antenne NAV gauche : lame en flèche au nez renflé, bride en escalier vissée sur le flanc de la dérive, dessus et dessous. Rend la pièce, puis ses quatre vis."""
    ph = np.array([0, 30, 60, 84.0]); s = np.r_[-.03, .02, .06, .12, .20, .34, .54, .77, 1 - .027 * (1 - sn(ph))][:, None]; e = np.r_[np.ones(8), cs(ph)][:, None]; t = np.array([0, .008, .025, .055, .095, .15, .26, .5, .75, .92, .965, .988, 1.0])[None]; af, ar = -349.25 - 2.6 * s, -361.9 - 1.4 * s; a = af + (ar - af) * t; c = np.abs(ar - af)
    xr = x_derive(Y_NAV, a); x = xr + (8.14 + .009 * (-351.8 - a) - xr) * s; e0 = .30 + .30 * np.exp(-(np.maximum(s, 0) / .055) ** 2) * np.exp(-(t * c / 1.0) ** 2); w = np.minimum(np.minimum(t, 1 - t) * c / (.5 * e0), 1); h = .5 * e0 * np.sqrt(1 - (1 - w) ** 2) * e; H, B = (np.stack([x, Y_NAV + k * h, a], -1) for k in (1, -1)); G = np.concatenate([H, B[:, ::-1][:, 1:]], 1)
    fin = "antenne_blanche"; q = nappe(G, fin, ref=0, V=s) + echelle(H[0], B[0], fin) + echelle(H[-1], B[-1], fin); f = lambda u, v, w: sur_derive(v, u, w)
    for k, C, R in ((-1, [(-349.55, 0), (-349.85, .40), (-351.95, .50), (-352.35, 1.30), (-358.75, 1.38), (-358.95, .62), (-362.95, .55), (-362.95, 0)], [0, .20, .22, .25, .22, .12, .24, 0]), (1, [(-352.1, 0), (-352.45, .86), (-358.95, .86), (-359.15, .42), (-361.6, .40), (-361.6, 0)], [0, .26, .20, .10, .18, 0])): q = q + plaque(T.arrondi([(u, Y_NAV + k * v) for u, v in C], R, .12), -.05, .33 if k < 0 else .26, f, fin, r=.06, dos=False, appui=.03)
    a = np.linspace(-352.6, -358.6, 5)
    for k, d in ((1, .26), (-1, .33)): y = np.full(5, Y_NAV + k * .148); L = sur_derive(y, a, d); q = q + cordon(L, np.array([1.0, 0, 0]), np.array([0, k, 0.0]), np.array([0, k, 0.0]), np.array([1.0, 0, 0]), .17, fin)
    a = np.array([-353.8, -357.0]); y = np.r_[Y_NAV - .78, Y_NAV - .80, Y_NAV + .53, Y_NAV + .53]; a = np.r_[a, a]; return q, tetes(flanc_d(y, a, 1, np.array([.33, .33, .26, .26])), "vis_inox", .32)
def detecteur_givre():
    """détecteur de givre, à droite de la dérive : embase ronde, mât profilé et sonde vibrante, tout noir [M F-HAHF, N961PG]. Rend la pièce, puis ses dix vis."""
    y, a = GIVRE; M = repere(sur_derive(y, a, 0, -1), nor_derive(y, a, -1), (0, 0, 1)); f = lambda u, v, w: np.stack([u, v, w], -1); k = np.linspace(0, 1, 12); s = k ** 1.7; h = .355 * np.sqrt(np.clip(s / .3, 0, 1) * (2 - np.clip(s / .3, 0, 1))) * np.where(s > .3, 1 - (np.maximum(s - .3, 0) / .7) ** 1.7 * .93, 1); X = 1.05 - 2.5 * s; C = np.r_[np.c_[X, h], np.c_[X, -h][::-1][:-1]]
    C2 = T.decale(T.direct(C), .10); q = revolution([(-.03, 0), (-.03, 1.38), (.05, 1.38), (.085, 1.345), (.07, 1.30), (.07, 0)], 40, "noir_satin") + plaque(C2, .03, .19, f, "noir_satin", r=.09, dos=False) + plaque(C, .10, 2.05, f, "noir_satin", r=.02, dos=False)
    q = q + revolution([(2.03, 0), (2.03, .18), (2.09, .18), (2.115, .155), (2.115, .12), (2.87, .12), (2.96, .10), (3.01, .055), (3.03, 0)], 16, "acier_sombre", seuil=50); t = np.array([*range(15, 375, 60), 45, 135, 225, 315]); r = np.r_[np.full(6, 2.95), np.full(4, 2.05)]; P = np.array([(M @ np.array([u, v, 0, 1.0]))[1:3] for u, v in zip(r * cs(t), r * sn(t))]); g = lambda i: flanc_d(P[i, 0], P[i, 1], -1)
    return q.T(M), decal(tetes(g(slice(0, 6)), "vis_doree", .36), tetes(g(slice(6, 10)), "vis_doree", .27))
# @avant pieces
# ================================================================== joints de tôle, mastic et rivets affleurants : bandes posées sur les vraies faces
def toles():
    """rend {(os, planche): bande} : joints et rangs de rivets de l'empennage, dans l'os de la pièce qui les porte. Les traits peints de la 0.7.0 (LIGNES) sont devenus ces bandes, au même endroit."""
    H, N = "joint_tole", "joint_noir"; R = {}; met = lambda os_, l, *p: R.setdefault((os_, l), []).extend(p)
    # direction : joint oblique du haut, plaque de charnière ; à droite, trappe ronde et rivets de la charnière du tab [M N14NX, N961PG]
    for c in (1, -1): met("QUEUE_DIRECTION", "H", filet(flanc_d(*fil([(92.85, -385.4), (87.42, -392.78)], 1.1), c)), filet(flanc_d(*fil([(51.75, -358.33), (46.25, -354.67), (47.05, -353.42)], 1.1), c)))
    y0, a0, r0, _ = TRAPPE_DIR; y = np.linspace(54.6, 29.4, 13); met("QUEUE_DIRECTION", "H", filet(flanc_d(*(q[:-1] for q in cercle(y0, a0, r0, 36)), -1), ferme=True), filet(flanc_d(y, ligne_tab_dir(y) + .30, -1), "rivets_peau_28")); met("QUEUE_TAB_DIR", "H", filet(flanc_d(y, ligne_tab_dir(y) - .42, -1), "rivets_peau_28"), filet(flanc_d(np.full(4, 55.25), np.linspace(-374.6, -379.2, 4)), "rivets_peau_28"))
    # dérive : joint et pied de l'arête dorsale, bord du détecteur de givre
    y = np.linspace(43.2, 30.7, 11); a = np.linspace(-301.6, -243.9, 40); P, n = sur_toit(_PIED_DOR(a) + .13, a)
    for c in (1, -1): met("FUSELAGE", "H", filet(flanc_d(y, A_JD(y), c)), filet((P * [c, 1, 1], n * [c, 1, 1]), "mastic_peint"))
    met("FUSELAGE", "H", filet(flanc_d(*(q[:-1] for q in cercle(*GIVRE, 3.48, 40)), -1), ferme=True))
    # profondeurs : joint de la corne, trappes rondes du dessous, rivets de la nervure d'emplanture [M N2PD]
    x, a = fil([(89.78, -380.2), (89.97, -389.55)], 1.3); q = [filet(face_p(x, a, s)) for s in (1, -1)] + [filet(face_p(*(q[:-1] for q in cercle(x0, a0, r0, 36)), -1), ferme=True) for x0, a0, r0, *_ in TRAPPES_PROF] + [filet(face_p(np.full(6, x0), np.linspace(-385.6, -392.6, 6), s), "rivets_peau_19") for x0 in (3.95, 4.60) for s in (1, -1)]
    met("QUEUE_PROFONDEUR_G", "H", *q); met("QUEUE_PROFONDEUR_D", "H", *[miroir(k) for k in q])
    # cône : joint avant, noir ; joint du bout, par-dessous d'une emplanture à l'autre ; trappe rectangulaire d'emplanture, à droite [M N14NX, N2PD] [R plan du guide 900]
    f = coin(np.array([-12.6, -12.5, -12.4]), 0, 0, 0, 0, 0)[0]; t0 = float(th_y(17.5, A_JOINT)); t = np.linspace(t0, 2 * np.pi - t0, 40); t = np.where(t > np.pi, t - 2 * np.pi, t); met("FUSELAGE", "N", filet(sur_coque(t, np.full(40, A_JOINT)), N, .55)); t = np.linspace(float(th_x(1.24, A_JOINT)), float(th_y(f(.12, 0)[1, 1], A_JOINT)), 11)
    for c in (1, -1): met("FUSELAGE", "N", filet(sur_coque(c * t, np.full(11, A_JOINT)), N, .55))
    t0 = float(th_y(17.9, A_FIN + .1)); t = np.linspace(t0, 2 * np.pi - t0, 36); t = np.where(t > np.pi, t - 2 * np.pi, t); met("FUSELAGE", "H", filet(sur_coque(t, np.full(36, A_FIN + .1))))
    tb = Sur(tablier()); y = np.linspace(26.45, 26.92, 3); x = np.linspace(.86, -.86, 3); a = np.full(3, A_JOINT); met("FUSELAGE", "N", *[filet(q, N, .55) for q in (tb.flanc(y, a, 1), tb.haut(x, a), tb.flanc(y[::-1], a, -1))])      # il traverse le tablier [M N14NX]
    a = np.linspace(A_JOINT - .12, -375.4, 9); u, v = th_x(np.full(9, 2.45), a), th_y(np.interp(-a, [365, 376], [24.35, 23.3]), a); m = np.linspace(u[-1], v[-1], 5)[1:-1]; met("FUSELAGE", "H", filet(sur_coque(-np.r_[u, m, v[::-1]], np.r_[a, np.full(3, a[-1]), a[::-1]])))
    # emplanture : mastic au bord de la bride, sur le fuselage ; joint noir au bord de la lèvre, sur le plan (devant, dessous, le boudin touche la lèvre) [M N14NX, F-HAHF]
    f, p, *_ = coin(_UC, 0, 0, 0, 0, 0); q = [filet((f(W_BRIDE(_UC) + .05, 0), unit(f(W_BRIDE(_UC) + .05, 1.0) - f(W_BRIDE(_UC) + .05, 0))), "mastic_peint")]; w = []
    for k in (_UC < -.0001, _UC > 3.9): u = _UC[k]; f, p, *_ = coin(u, 0, 0, 0, 0, 0); g = W_LEVRE(u) + .035; w.append(filet((p(g, 0), unit(p(g, 1.0) - p(g, 0))), N, .5))
    met("FUSELAGE", "H", *q, *[miroir(k) for k in q]); met("FUSELAGE", "N", *w, *[miroir(k) for k in w])
    # porte de visite arrière, entre et autour des quilles [M N2PD]
    a = np.linspace(-315.2, -333.1, 12); P = au_dela(a, .92); x = float(P[0, 0]), float(P[-1, 0]); a = np.r_[-315.2, -314.75, -314.42, -314.3]; C = np.stack([x[0] - .9 * (1 - np.sqrt(1 - ((a + 315.2) / .9) ** 2)), a]); D = np.stack([x[1] - .9 * (1 - np.sqrt(1 - np.clip((a + 315.2) / .9, 0, 1) ** 2)), -333.1 - (a + 315.2)])
    m = np.linspace(1, -1, 9)[1:-1]; X = np.r_[C[0, ::-1][:-1], P[:, 0], D[0, 1:]]; Aa = np.r_[C[1, ::-1][:-1], P[:, 2], D[1, 1:]]; X, Aa = np.r_[X, D[0, -1] * m, -X[::-1], -C[0, -1] * m], np.r_[Aa, np.full(7, D[1, -1]), Aa[::-1], np.full(7, C[1, -1])]; met("FUSELAGE", "H", filet(sur_ventre(X, Aa), ferme=True))
    return {k: decal(*v) for k, v in R.items()}
def pieces():
    _DEC[0] = 0; L = []; M = np.diag([-1.0, 1, 1, 1]); d = lambda p, nom, os_, lib, ref, ecl, **k: L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ecl, atlas=k.pop("atlas", "Q"), **k))

    def deux(g, nom, os_, lib, ref, ecl, **k):
        """pièce gauche, puis son miroir : dans nom, os_ et lib, {} devient G ou D, ou gauche ou droit ou droite."""
        for c, s in (("G", 1), ("D", -1)):
            q = g if s > 0 else miroir(g) if getattr(g, "sens", False) else g.T(M); d(q, nom.format(c), os_.format(c), lib.format(*(("gauche", "gauche") if s > 0 else ("droit", "droite"))), ref, (ecl[0] * s, ecl[1], ecl[2]), **k)
    # dérive et direction
    dv, ad = derive(), arete_dorsale(); d(dv, "QUEUE_DERIVE", "FUSELAGE", "Dérive : partie fixe, avec le creux où tourne le nez de la gouverne de direction", "[M] [R]", (0, 12, 0), niv=5)
    d(boudin_derive(), "QUEUE_BOUDIN_DERIVE", "FUSELAGE", "Boudin de dégivrage de la dérive : il gonfle pour casser la glace", "[M] relief .06 [R]", (0, 14, 10), niv=5)
    d(saumon(), "QUEUE_SAUMON", "FUSELAGE", "Saumon de dérive, devant la corne de la direction", "[M] [P]", (0, 20, 4), niv=5)
    d(ad, "QUEUE_ARETE_DORSALE", "FUSELAGE", "Arête dorsale : raccorde le toit au bord d'attaque de la dérive", "[M] [P]", (0, 10, 12), niv=5)
    dr = direction(); d(dr, "QUEUE_DIRECTION_GOUVERNE", "QUEUE_DIRECTION", "Gouverne de direction, avec sa corne d'équilibrage en haut", "[M] [R]", (0, 12, -20), niv=5)
    d(tab_direction(), "QUEUE_TAB_DIRECTION", "QUEUE_TAB_DIR", "Tab de direction : compense l'effort au palonnier", "[M] [P]", (0, 12, -28), niv=5)
    d(perditance(sur_derive(102.8, -396.4, 0, -1), nor_derive(102.8, -396.4, -1), (0, -.087, -1)), "QUEUE_PERDITANCE_DIRECTION", "QUEUE_DIRECTION", "Déperditeur statique de la direction, à droite du sommet : il évacue l'électricité de l'air", "[M] place, longueur [E] embase", (-6, 14, -26), niv=5)
    # plan horizontal, profondeurs, tabs
    deux(plan_fixe(), "QUEUE_PLAN_{}", "FUSELAGE", "Plan horizontal {0}, partie fixe", "[M] [R]", (24, 2, 0), niv=5)
    deux(boudin_plan(), "QUEUE_BOUDIN_PLAN_{}", "FUSELAGE", "Boudin de dégivrage du plan horizontal {0}", "[M] [R]", (24, 2, 10), niv=5)
    pr = profondeur(); d(pr, "QUEUE_PROFONDEUR_GAUCHE", "QUEUE_PROFONDEUR_G", "Gouverne de profondeur gauche, avec sa corne d'équilibrage", "[M] [R]", (24, 2, -16), niv=5); d(pr.T(M), "QUEUE_PROFONDEUR_DROITE", "QUEUE_PROFONDEUR_D", "Gouverne de profondeur droite, avec sa corne d'équilibrage", "[M] [R]", (-24, 2, -16), niv=5)
    deux(boudin_corne(), "QUEUE_BOUDIN_CORNE_{}", "QUEUE_PROFONDEUR_{}", "Petit boudin de dégivrage de la corne de profondeur {1}", "[M]", (28, 2, -10), niv=5)
    g = tab_profondeur() + guignols_tab(); d(g, "QUEUE_TAB_GAUCHE", "QUEUE_TAB_PROF_G", "Tab de profondeur gauche, avec ses deux guignols triangulaires", "[M] [E] charnière", (24, 2, -24), niv=5); d(g.T(M), "QUEUE_TAB_DROITE", "QUEUE_TAB_PROF_D", "Tab de profondeur droit, avec ses deux guignols triangulaires", "[M] [E] charnière", (-24, 2, -24), niv=5)
    deux(guignol(), "QUEUE_GUIGNOL_{}", "QUEUE_PROFONDEUR_{}", "Carénage des biellettes du tab, sous la profondeur {1}, avec le vérin du tab", "[M] six photos [E] vérin", (24, -6, -16), niv=5)
    deux(biellettes_prof(), "QUEUE_BIELLETTES_{}", "QUEUE_BIELLES_PROF_{}", "Biellettes et traverse du tab de profondeur {0}, dans le carénage", "[E] : seuls les œils se voient au fond de la bouche", (24, -8, -20), niv=5)
    deux(perditance(sur_plan(95.1, -386.5, 1), nor_plan(95.1, -386.5, 1), (.054, 0, -1)), "QUEUE_PERDITANCE_{}", "QUEUE_PROFONDEUR_{}", "Déperditeur statique de la corne de profondeur {1}", "[M] place, longueur [E] embase", (28, 8, -20), niv=5)
    # cône, emplantures, feu
    cn = cone(); d(cn, "QUEUE_CONE", "FUSELAGE", "Cône de queue en composite, derrière le dernier cadre du fuselage", "[M]", (0, 0, -26), niv=5)
    cl = collet(); deux(cl, "QUEUE_CONGE_{}", "FUSELAGE", "Congé d'emplanture {0} : carénage vissé entre le fuselage et le plan horizontal", "[M] [P]", (14, 0, 6), niv=5)
    q = joint_cone(1) + joint_cone(-1) + joint_pied() + bouchons_pied(); d(q + q.T(M), "QUEUE_JOINTS", "FUSELAGE", "Joints en caoutchouc noir : pied de dérive, cône contre le plan, obturateurs ronds", "[M] [P]", (0, 4, -6), niv=5)
    tb = tablier(); d(tb, "QUEUE_TABLIER", "FUSELAGE", "Tablier sous la gouverne de direction", "[M] longueur, hauteurs, largeur arrière [E] largeur avant", (0, 8, -8), niv=5)
    q, g, e = feu(); d(q, "QUEUE_FEU", "FUSELAGE", "Feu arrière blanc : grosse bague de métal, deux rangées de diodes et leur réflecteur", "[M] 960 vu de derrière [R] Ø 50 mm [E] profondeurs", (0, 0, -29), niv=5); d(e, "QUEUE_FEU_DIODES", "FUSELAGE", "Diodes du feu arrière : feu de position et éclats blancs", "[M] 960 vu de derrière", (0, 0, -29.5), niv=5, atlas="L"); d(g, "QUEUE_FEU_VERRE", "FUSELAGE", "Glace du feu arrière", "[P] [R] Ø 40 mm", (0, 0, -30), niv=5, atlas="V")
    # dessous, antennes, ferrures
    ql = quille(); deux(ql, "QUEUE_QUILLE_{}", "FUSELAGE", "Quille ventrale {1}, en deux parties : l'arrière se démonte avec la porte de visite", "[M] [R]", (8, -14, 0), niv=5)
    hv, vc, pu = vis_ventre(ql); d(ouies() + pu, "QUEUE_OUIES", "FUSELAGE", "Ouïes d'aération de la porte de visite arrière, entre les quilles, et trous de purge", "[M] vue arrière N2PD, redressée [E] 960", (0, -16, 0), niv=5)
    q, vn = antenne_nav(); d(q + q.T(M), "QUEUE_ANTENNES_NAV", "FUSELAGE", "Antennes NAV : deux lames de part et d'autre de la dérive", "[M] [P] N2PD, N980D", (0, 16, 8), niv=5)
    r, vg = detecteur_givre(); d(r, "QUEUE_DETECTEUR_GIVRE", "FUSELAGE", "Détecteur de givre, à droite de la dérive : sa sonde vibre et sent la glace", "[M] [P] [E] profil du mât", (-14, 12, 0), niv=5)
    hl, vl, gl = vis_longeron(); q, g = ferrures(); g = g + gl; d(q + g + g.T(M), "QUEUE_CHARNIERES", "FUSELAGE", "Charnières des gouvernes, trous du longeron du plan", "[E] formes, [M] places", (0, 5, -12), niv=5)
    # vis et rivets à fleur : décalcomanies ; rivets à tête ronde : en relief
    vd, vp = vis_boudins(); va, rv = vis_arete(ad, dv); vr, ht = vis_racine(tb, cl, cn); vq, hq = vis_direction(); hp = vis_profondeur()
    d(rv, "QUEUE_RIVETS_DERIVE", "FUSELAGE", "Rivets à tête ronde du pied de dérive", "[M] N14NX ; ouvert : base noyée dans la tôle", (0, 15, 9), niv=1, ouvert=1)
    d(decal(vd, va, vn, miroir(vn), vg, vc), "QUEUE_VIS_DERIVE", "FUSELAGE", "Vis de la dérive : boudin, arête dorsale, antennes NAV, détecteur de givre ; vis du dessous du cône", "[M] [P] N14NX", (0, 15, 9), niv=2, atlas="U")
    deux(decal(vp, vl, vr), "QUEUE_VIS_PLAN_{}", "FUSELAGE", "Vis du plan horizontal {0} : boudin, longeron, congé d'emplanture, cône", "[M] [P] N14NX, N2PD", (20, 2, 8), niv=2, atlas="U")
    d(vq, "QUEUE_VIS_DIRECTION", "QUEUE_DIRECTION", "Vis de la gouverne de direction : joint du haut, plaque de charnière, avant du tab", "[M] [P] N14NX, N961PG", (0, 12, -21), niv=2, atlas="U")
    deux(hp, "QUEUE_VIS_PROFONDEUR_{}", "QUEUE_PROFONDEUR_{}", "Vis noyées dans la peinture de la profondeur {1} : fente du tab, corne, trappes rondes du dessous", "[M] [P] N2PD", (24, 2, -17), niv=2, atlas="H")
    d(decal(hv, ht, miroir(ht), hl, miroir(hl)), "QUEUE_VIS_VENTRE", "FUSELAGE", "Vis noyées dans la peinture : porte de visite arrière, tablier, rivets du longeron du plan", "[M] [P]", (0, -17, 0), niv=2, atlas="H")
    # joints de tôle, mastic, rangs de rivets affleurants
    t = toles(); t[("QUEUE_DIRECTION", "H")] = decal(t[("QUEUE_DIRECTION", "H")], hq); de = {"FUSELAGE": "de la partie fixe de l'empennage et de la porte de visite arrière", "QUEUE_DIRECTION": "de la gouverne de direction", "QUEUE_TAB_DIR": "du tab de direction", "QUEUE_PROFONDEUR_G": "de la profondeur gauche", "QUEUE_PROFONDEUR_D": "de la profondeur droite"}
    for (os_, l), q in t.items(): d(q, "QUEUE_TOLE" + ("_NOIRE" if l == "N" else "") + ("" if os_ == "FUSELAGE" else os_[5:]), os_, ("Joints noirs " if l == "N" else "Joints de tôle, mastic et rivets affleurants ") + de[os_], "[M] N14NX, N961PG, N2PD", (0, 0, 0), niv=2, atlas=l)
    return L
def LIGNES():
    """plus rien n'est peint : les joints et les rivets sont des bandes (voir toles), nettes de près et de la couleur de n'importe quelle livrée."""
    return []
# @ote joint_levre semis vis_q
