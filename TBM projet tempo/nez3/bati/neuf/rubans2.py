#AVANT _coupe_axe bati_moteur
def _coupe_axe(P, q, t):
    """Point ou la polyligne P traverse le plan (q, t), au plus pres de q."""
    P = np.asarray(P, float); h = (P - q) @ t; i = [k for k in range(len(P) - 1) if h[k] * h[k + 1] <= 0 and h[k] != h[k + 1]]
    return min((P[k] + (P[k + 1] - P[k]) * h[k] / (h[k] - h[k + 1]) for k in i), key=lambda x: float(np.linalg.norm(x - q)))


#AVANT _lien_commun bati_moteur
def _lien_commun(P, q, t, r1, r2=None, fin="nylon_bleu", l=.17, ep=.045, tete=35, **k_):
    """Collier de serrage qui prend a la fois un tube (point q, axe t, rayon r1) et la tresse d'axe P posee contre lui."""
    r2 = r2 or R_TRESSE; g = _coupe_axe(P, q, t); w = g - q; w = w - (w @ t) * t; k = float(np.linalg.norm(w)); M = repere(q, t, w); c = lambda e: enveloppe([(0, 0, r1 + e), (k, 0, r2 + e)], 24)
    p = extrusion(c(ep), -l / 2, l / 2, [c(.004)], fin).T(M); return p + boite((-.02, .15), (-.13, .13), (-l * .75, l * .75), fin=fin, chanfrein=.03).T(M @ tra(k, 0, 0) @ rot("Z", tete) @ tra(r2, 0, 0))


def rubans_bati():
    """Rubans PTFE bruns, colliers bleus et colliers coussines noirs poses sur les bras ; la ligne inox que porte le bras inferieur."""
    p = Piece(); TV = souple(_tresse_bras(), .5)
    for c in (1, -1):
        T = _struts(c); H, B = T["haut"], T["bas"]

        def ruban(X, s, l, r=R_BRAS + .012, fin="ruban_brun"):
            q, t = _au(X, s - l / 2); p_, _ = _au(X, s + l / 2); return revolution([(0, r * .95), (0, r - .008), (.01, r), (float(np.linalg.norm(p_ - q)) - .01, r), (float(np.linalg.norm(p_ - q)), r - .008), (float(np.linalg.norm(p_ - q)), r * .95)], 18, fin).T(repere(q, t))

        def lien(X, s, tete, r=R_BRAS + .03):
            q, t = _au(X, s); return ligature(q, t, r, tete)
        # [V] stations lues avec des anneaux en trois dimensions sur 865, 872, 877 et 906 (0,2 in) ; la derniere paire est seulement decalee comme sa voisine
        for s, l in ((45.36, .42), (48.70, .72), (50.92, .74), (53.93, .66), (57.62, .72), (61.62, .66), (65.45, 1.1)):
            p = p + ruban(H, s, l)
        for s, tete, b in ((40.7, (0, 1, .2), 20), (45.05, (0, 1, .2), 60), (47.85, (0, 1, .2), 95), (50.95, (-c * .3, .9, 0), 95), (53.35, (-c * .4, .9, 0), 80), (57.5, (-c * .3, 1, 0), 25), (61.15, (-c * .2, 1, 0), 30), (64.7, (c * .9, .25, .3), None)):
            p = p + (_lien_commun(TV, *_au(H, s), R_BRAS + .012, tete=b) if c > 0 and b is not None else lien(H, s, tete, R_BRAS + .045))      # a gauche, le meme lien serre le bras et la grosse tresse [V]
        if c > 0:                                                                                                             # [V] collier a patte et manchon de caoutchouc noir, entre les deux premiers liens (872, 880)
            q, t = _au(H, 43.02); p = p + collier(q, t, R_BRAS, (-.15, -1, .1), "gaine_noire", l=.62, lp=.46, ep=.11)
            q, t = _au(H, 43.76); p = p + revolution([(0, .62), (0, .79), (.05, .84), (.30, .86), (.44, .85), (.48, .80), (.56, .80), (.60, .85), (.80, .86), (1.03, .84), (1.09, .78), (1.09, .62)], 24, "gaine_noire", seuil=40).T(repere(q, t))
        for s, l in ((51.35, .55), (52.35, .95)):
            p = p + ruban(B, s, l)
        p = p + lien(B, 43.4, (c * .7, .5, 0)) + ruban(B, 43.5, .7)
        q, t = _au(B, 45.9); p = p + collier(q, t, R_BRAS, (-c * .5, .8, 0), "gaine_noire", l=.80, lp=.5, ep=.15)
        for th in ((68.0, 88.0, 38.9) if c > 0 else (112.0, 141.1)):                                                          # liens de l'arceau
            q, t, _ = _arc(th); p = p + tube(-.42, .42, R_TUBE * .95, R_TUBE + .012, 16, "ruban_brun", ch=.008).T(repere(q, t)) + _lien_commun(TV, q, t, R_TUBE + .012, tete=10 if th == 38.9 else 60)
        L = [(16.15, 4.75, 55.2), (16.50, 5.42, 56.7), (17.30, 6.42, 58.4), (17.85, 7.10, 59.95), (18.16, 7.90, 61.26), (18.46, 8.42, 62.4), (18.35, 8.62, 63.4), (18.05, 8.68, 64.7), (17.57, 9.0, 66.3), (17.2, 9.3, 68.3), (17.2, 9.3, 70.9)] if c > 0 else [(-16.45, 5.2, 55.2), (-16.93, 5.95, 57.0), (-17.75, 7.03, 59.6), (-18.2, 7.95, 61.5), (-18.4, 8.6, 64.0), (-18.3, 9.1, 67.0), (-17.6, 9.2, 70.9)]
        LI = souple([V(*q) for q in L], .5)                                                                                    # [V] ligne inox : 865, 873, 877 (2 pixels) ; son depart, cache derriere le premier collier, est deduit
        for s, b in ((56.4, (17.01, 5.77, 56.53)), (61.2, (18.56, 7.72, 60.94))):                                              # colliers noirs, feuillard inox au milieu ; [V] boulons de leurs oreilles, qui tiennent la ligne inox
            q, t = _au(B, s); r = R_BRAS; b = V(c * b[0], b[1], b[2]); w = b - q; w = w - (w @ t) * t; k = float(np.linalg.norm(w)); M = repere(q, t, w); f_ = repere(b, M[:3, 1] * c, w)
            p = p + revolution([(-.44, r * .98), (-.44, r + .13), (-.38, r + .19), (-.15, r + .19), (-.13, r + .11), (.13, r + .11), (.15, r + .19), (.38, r + .19), (.44, r + .13), (.44, r * .98)], 26, "gaine_noire", seuil=30).T(M) + tube(-.12, .12, r + .10, r + .15, 26, "inox", ch=.01).T(M)
            p = p + (boite((r + .10, k + .19), (-.10, -.03), (-.17, .17), "inox", .02) + boite((r + .10, k + .19), (.03, .10), (-.17, .17), "inox", .02)).T(M) + (revolution([(.10, .27), (.15, .27), (.16, .24)], 16, "bronze") + ecrou(.25, .22, tige_=.26).T(tra(0, 0, .15)) + six_pans(.36, .15, fin="visserie", z0=-.27, deux_faces=True) + tige(-.2, .2, .11, 8, "visserie")).T(f_)
            g = _coupe_axe(LI, b, norme(LI[int(np.argmin(np.linalg.norm(LI - b, axis=1))) + 1] - LI[int(np.argmin(np.linalg.norm(LI - b, axis=1)))])); u = au_long(LI, max(.05, float(longueur(LI)[int(np.argmin(np.linalg.norm(LI - g, axis=1)))])))[1]
            p = p + tube(-.24, .24, .13, .27, 16, "gaine_noire", ch=.03).T(repere(g, u)) + bloc(enveloppe([(0, 0, .16), (float(np.linalg.norm(g - b)) * .62, 0, .20)], 12), -.215, -.155, .01, "inox").T(repere(b, M[:3, 1] * c, g - b))
        p = p + balaye(allege(LI, 6), .14, 10, "inox") + (six_pans(.40, .5, fin="nickel", deux_faces=True) + revolution([(.45, .2), (.9, .2), (.95, .14)], 12, "nickel")).T(repere(V(*L[0]), V(*L[1]) - V(*L[0])))
    # goujon vert entre le noeud et le bras inferieur, anneau et cordelette
    a = V(20.96, 10.05, 66.1); q, t = _au(_struts(1)["bas"], 66.45); d = norme(q - a)
    p = p + tige(0, float(np.linalg.norm(q - a)) - .5, .17, 12, "primaire_vert").T(repere(a, d)) + tore(0, .24, .03, 16, 6, "visserie").T(repere(a + d * .95 + np.array([.1, 0, 0]), (0, 1, .3))) + tige(-.35, .85, .035, 6, "visserie").T(repere(a + d * .98, (.55, -.15, -.8))) + tige(-.35, .75, .035, 6, "visserie").T(repere(a + d * .98, (.75, -.35, -.55)))
    return p
