# Cote gauche releve en trois dimensions sur neuf images de la video de visite avant vol, cameras calees sur les cotes du capot : positions a 0,3 in pres en general, 0,8 in dans la profondeur.
AXE_ALT = (13.35, 5.0)                             # alternateur de secours
AXE_CLIM = (7.2, 10.15)                            # compresseur de climatisation
S_COURROIES = (61.85, 62.60)                       # plans des courroies : compresseur, alternateur
R_TUBE = .60; R_BRAS = .64                         # tubes du bati : arceau, bras
R_PLENUM = 12.1
C1 = V(15.67, 5.41, 35.31); D1 = norme((.58, -.81, .07)); N1 = norme((.57, .35, -.74))                                    # vanne carree : centre, sens de l'air, normale a la face visible
C2 = V(18.94, 2.46, 49.98); Z2 = norme((.23, .24, -.94)); X2 = norme((-.97, -.03, -.24))                                  # vanne horizontale : croisement avec l'axe vertical, sens de l'air, cote moteur
CLOISON_TUBES = ((15.0, 6.45, 1.05), (15.6, 13.6, .62), (17.6, 12.2, .82), (17.0, 13.6, .42), (9.4, 13.4, .68), (13.3, 12.9, .62), (19.0, 8.0, .42), (17.2, 9.3, .40), (-17.6, 9.2, .40), (-3.9, 12.7, .76), (2.3, 13.3, .76),
                 (-6.2, -8.6, .65), (10.7, -7.6, .40), (-13.5, 6.0, .5), (-9.6, 7.2, .6), (19.3, -11.9, .68), (18.0, -12.4, .62))                      # traversees de la cloison (x, y, rayon)


def _q1():
    """Repere de la vanne carree : x dans le sens de l'air, y le long du boitier vers l'arriere, z vers l'observateur."""
    return repere(C1, N1, D1)


def _q2():
    """Repere de la vanne horizontale : x vers le moteur, y vers le haut, z vers l'arriere."""
    return repere(C2, Z2, X2)


def _l(M, *p):
    return (M @ np.array([*p, 1.0]))[:3]


def _d(M, *v):
    return norme(M[:3, :3] @ np.array(v, float))


# ================================================================== bati moteur
def _struts(c):
    """Axes releves sur la video ; le bras superieur, le bras inferieur et le noeud se rejoignent juste devant la cloison."""
    b = polaire(R_ARCEAU, -36)
    return dict(haut=(V(c * 10.25, 6.68, S_ARCEAU), V(c * 20.95, 10.36, 68.4)), bas=(V(c * 11.52, -4.02, S_ARCEAU), V(c * 20.98, 10.96, 70.9)), sol=(V(c * b[0], b[1], S_ARCEAU), V(c * 9.5, -12.6, 70.2)), noeud=(V(c * 21.05, 10.64, 64.95), V(c * 21.0, 10.86, 70.9)))


def _au(T, s):
    """Point et tangente d'un bras a la station s."""
    a, b = np.array(T[0]), np.array(T[1]); t = ((A_S - s) - a[2]) / (b[2] - a[2]); return a + (b - a) * t, norme(b - a)


def bati_moteur():
    """Berceau en tubes d'acier peints en blanc : arceau, six bras, deux noeuds arriere ouverts vers l'avant, silentblocs."""
    p = tore(A_S - S_ARCEAU, R_ARCEAU, R_TUBE, 72, 12, BLANC); s_ = Piece()
    for c in (1, -1):
        T = _struts(c)
        p = p + balaye(droite(*T["haut"]), R_BRAS, 18, BLANC, bouts=False) + balaye(droite(*T["bas"]), R_BRAS, 18, BLANC, bouts=False) + balaye(droite(*T["sol"]), .55, 14, BLANC, bouts=False)
        a, b = T["noeud"]; L = float(np.linalg.norm(b - a))                                                                   # tube ouvert a l'avant : le crochet du tirant de porte s'y loge
        p = p + revolution([(1.7, 0), (1.7, .54), (.03, .54), (0, .57), (0, .64), (.03, .67), (L, .67)], 28, BLANC, seuil=50).T(repere(a, b - a))
        q, u = _au(T["bas"], 39.7); p = p + revolution([(-.06, .60), (0, .80), (.16, .80), (.22, .74), (1.35, .66), (1.42, .60)], 24, BLANC, seuil=35).T(repere(q, u))      # manchon a collerette du bras inferieur
        for n_, r0 in (("haut", R_BRAS), ("bas", R_BRAS), ("sol", .55)):                                                       # manchons coniques soudes sur l'arceau
            q, u = _au(T[n_], S_ARCEAU); p = p + revolution([(.20, r0 + .20), (.55, r0 + .19), (1.9, r0 + .03), (2.0, r0 - .02)], 18, BLANC, seuil=50).T(repere(q, u))
        for q in (T["haut"][0], T["bas"][0]):
            n_ = norme((q[0], q[1], 0)); p = p + revolution([(-1.05, .59), (-.95, .72), (.95, .72), (1.05, .59)], 16, BLANC).T(repere(q, np.cross(n_, (0, 0, 1))))
        for s in (47.62, 48.18):                                                                                              # double collerette blanche du bras superieur
            q, t = _au(T["haut"], s); p = p + revolution([(-.24, .62), (-.24, .70), (-.17, .78), (.17, .78), (.24, .70), (.24, .62)], 24, BLANC, seuil=40).T(repere(q, t))
        q, t = _au(T["haut"], 47.9); p = p + tube(-.20, .20, .60, .69, 24, BLANC).T(repere(q, t))
        q, t = _au(T["bas"], 58.7); p = p + bombee(.13, "visserie").T(repere(q + norme((c * .75, -.45, -.48)) * .62, (c * .75, -.45, -.48)))
        # ferrures arriere boulonnees sur la cloison
        for q, r in ((T["noeud"][1], .78), (T["sol"][1], .9)):
            M = repere((q[0], q[1], A_S - 70.95), (0, 0, 1)); s_ = s_ + revolution([(0, r * 1.56), (.32, r * 1.56), (.38, r * 1.48), (.38, r * 1.12), (.9, r * 1.04), (1.5, r * .98)], 28, "acier_usine", seuil=30).T(M)
            s_ = s_ + aux(ecrou(.26, tige_=.18), [polaire(r * 1.32, a) for a in (40, 130, 220, 310)], .38).T(M)
    for th in (-2, 178, 58, 122):                                                                                          # silentblocs
        M = radial(S_ARCEAU + .19, th)
        s_ = s_ + bloc(rect(2.35, 2.35, .35), 9.63, 9.76, .03, "acier_usine").T(M) + revolution([(9.74, 1.02), (10.02, 1.02), (10.08, .96), (10.08, .7)], 26, "acier_usine").T(M)
        s_ = s_ + revolution([(10.06, .90), (10.12, 1.20), (10.75, 1.20), (10.81, .90)], 26, "gaine_noire", seuil=70).T(M) + revolution([(10.79, .7), (10.79, 1.0), (11.05, 1.0), (11.12, .9), (11.80, .84)], 26, "acier_usine").T(M)
        s_ = s_ + (ecrou(.38, tige_=.15) + revolution([(-.16, .62), (0, .62)], 16, "acier_usine")).T(radial(S_ARCEAU + .19, th, R_ARCEAU + .62))
    return p, s_


def rubans_bati():
    """Rubans PTFE bruns, colliers bleus et colliers coussines noirs poses sur les bras ; la ligne inox que porte le bras inferieur."""
    p = Piece()
    for c in (1, -1):
        T = _struts(c); H, B = T["haut"], T["bas"]

        def ruban(X, s, l, r=R_BRAS + .012, fin="ruban_brun"):
            q, t = _au(X, s - l / 2); p_, _ = _au(X, s + l / 2); return revolution([(0, r * .95), (0, r - .008), (.01, r), (float(np.linalg.norm(p_ - q)) - .01, r), (float(np.linalg.norm(p_ - q)), r - .008), (float(np.linalg.norm(p_ - q)), r * .95)], 18, fin).T(repere(q, t))

        def lien(X, s, tete, r=R_BRAS + .03):
            q, t = _au(X, s); return ligature(q, t, r, tete)
        for s, l in ((46.45, .75), (49.0, .45), (52.55, .85), (57.05, .95), (61.2, 1.0), (65.15, 1.25)):
            p = p + ruban(H, s, l)
        for s, tete in ((45.7, (0, 1, .2)), (49.25, (-c * .3, .9, 0)), (52.05, (-c * .4, .9, 0)), (56.7, (-c * .3, 1, 0)), (60.75, (-c * .2, 1, 0)), (64.35, (c * .9, .25, .3))):
            p = p + lien(H, s, tete, R_BRAS + .045)
        for s, l in ((51.35, .55), (52.35, .95)):
            p = p + ruban(B, s, l)
        p = p + lien(B, 43.4, (c * .7, .5, 0)) + ruban(B, 43.5, .7)
        q, t = _au(B, 45.9); p = p + collier(q, t, R_BRAS, (-c * .5, .8, 0), "gaine_noire", l=.80, lp=.5, ep=.15)
        for th in ((63.5, 78.8, 38.4) if c > 0 else (116.5, 141.6)):                                                          # liens de l'arceau
            q = np.array([*polaire(R_ARCEAU, th), A_S - S_ARCEAU]); t = np.array([-math.sin(math.radians(th)), math.cos(math.radians(th)), 0]); e = (*polaire(1, th), 0)
            p = p + tube(-.42, .42, R_TUBE * .95, R_TUBE + .012, 16, "ruban_brun", ch=.008).T(repere(q, t)) + ligature(q, t, R_TUBE + .02, e)
        for s in (56.4, 61.2):                                                                                                # colliers noirs, feuillard inox au milieu
            q, t = _au(B, s); M = repere(q, t, (-c * .62, .75, .1)); r = R_BRAS
            p = p + revolution([(-.44, r * .98), (-.44, r + .13), (-.38, r + .19), (-.15, r + .19), (-.13, r + .11), (.13, r + .11), (.15, r + .19), (.38, r + .19), (.44, r + .13), (.44, r * .98)], 26, "gaine_noire", seuil=30).T(M) + tube(-.12, .12, r + .10, r + .15, 26, "inox", ch=.01).T(M)
            p = p + boite((r + .10, r + .62), (-.16, .16), (-.13, .13), "inox", .03).T(M) + (ecrou(.27, .24, tige_=.14) + six_pans(.34, .14, fin="visserie").T(tra(0, 0, -.30))).T(M @ tra(r + .45, .16, 0) @ rot("X", -90))
        L = [(16.2, 2.02, 56.9), (16.2, 3.4, 56.9), (16.42, 4.9, 57.05), (17.0, 6.05, 57.7), (17.75, 7.03, 59.6), (18.2, 7.95, 61.5), (18.65, 8.62, 63.0), (18.20, 9.05, 64.4), (17.2, 9.3, 66.0), (17.2, 9.3, 70.9)] if c > 0 else [(-16.45, 5.2, 55.2), (-16.93, 5.95, 57.0), (-17.75, 7.03, 59.6), (-18.2, 7.95, 61.5), (-18.4, 8.6, 64.0), (-18.3, 9.1, 67.0), (-17.6, 9.2, 70.9)]
        p = p + balaye(allege(souple([V(*q) for q in L], .5), 6), .14, 10, "inox") + (six_pans(.40, .5, fin="nickel", deux_faces=True) + revolution([(.45, .2), (.9, .2), (.95, .14)], 12, "nickel")).T(repere(V(*L[0]), V(*L[1]) - V(*L[0])))
    # goujon vert entre le noeud et le bras inferieur, anneau et cordelette
    a = V(20.96, 10.05, 66.1); q, t = _au(_struts(1)["bas"], 66.45); d = norme(q - a)
    p = p + tige(0, float(np.linalg.norm(q - a)) - .5, .17, 12, "primaire_vert").T(repere(a, d)) + tore(0, .24, .03, 16, 6, "visserie").T(repere(a + d * .95 + np.array([.1, 0, 0]), (0, 1, .3))) + tige(-.35, .85, .035, 6, "visserie").T(repere(a + d * .98, (.55, -.15, -.8))) + tige(-.35, .75, .035, 6, "visserie").T(repere(a + d * .98, (.75, -.35, -.55)))
    return p


# ================================================================== plenum d'entree d'air
def rayon_plenum(s):
    return float(np.interp(s, [37.3, 43.4, 52.9], [10.25, R_PLENUM, R_PLENUM]))


def plenum():
    """Caisson d'air du moteur : cone avant, virole, paroi arriere, raccordement inferieur au conduit d'admission."""
    f = "plenum_beige"; KW = dict(souder=0); R = R_PLENUM
    ext = [(37.3, 10.10), (37.45, 10.29), (43.0, R - .11), (43.5, R), (52.8, R), (53.12, R - .10), (53.30, R - .35), (53.36, R - .65), (53.36, 9.10)]
    inn = [(53.28, 9.10), (53.28, R - .70), (53.22, R - .42), (53.06, R - .19), (52.78, R - .10), (43.52, R - .10), (43.05, R - .20), (37.5, 10.12)]
    o = objet(rev_s(ext + inn, 96, f, ferme=True, seuil=18), "PLENUM", **KW)
    b = objet(extrusion(rect(14.4, 10.6, .8, 0, 47.1), -14.0, -7.4, fin=f).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])), "bas", **KW)
    r = objet(tige(9.0, 13.6, 2.62, 40, f, 0).T(radial(44.5, 180)), "droite", **KW); booleen(o, [b, r]); jette(b, r); nettoie(o, .4)
    # raccord inferieur (tole), jonctions, rivets
    p = Piece(); Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]]); g = rect(14.5, 10.7, .85, 0, 47.1); h = rect(14.32, 10.52, .78, 0, 47.1)
    p = p + extrusion(_en_u(g, h, 42.0), -13.9, -8.2, fin=f).T(Q) + extrusion(_en_u(rect(15.20, 11.40, 1.0, 0, 47.1), rect(14.44, 10.64, .80, 0, 47.1), 42.42), -13.47, -13.34, fin=f).T(Q)
    p = p + somme([rivet(.11).T(repere(ps(x, -13.34, 47.1 + y), (0, 1, 0))) for x, y in [(sx * 7.42, y) for sx in (-1, 1) for y in np.linspace(-4.1, 4.7, 8)] + [(x, 5.52) for x in np.linspace(-6.4, 6.4, 8)]])
    p = p + rev_s([(42.75, R - .20), (42.80, R - .04), (43.35, R + .07), (43.95, R + .07), (43.98, R - .02)], 96, f, seuil=30) + rev_s([(52.15, R - .02), (52.18, R + .06), (52.70, R + .06), (52.73, R - .02)], 96, f)
    p = p + rev_s([(48.98, R - .02), (49.0, R + .055), (49.27, R + .055), (49.29, R + .012), (49.35, R + .012), (49.37, R + .055), (49.64, R + .055), (49.66, R - .02)], 96, f, seuil=20)      # joint entre les deux demi-viroles
    for s, n in ((38.0, 28), (43.65, 30), (52.44, 30)):
        rr = rayon_plenum(s) + (.07 if s > 42 else .01)
        for i in range(n):
            t = 360 * (i + .5) / n
            if not (228 < t < 312) or s < 38.5:
                p = p + rivet(.12).T(radial(s + .19, t, rr))
    for t in (20, 82, 150):                                                                                              # fixations en omega du dessus
        p = p + bloc(rect(1.2, 1.5, .12), R - .05, R + .10, .03, f).T(radial(52.2, t)) + bloc(rect(.22, 1.5, .05, .6, 0), R, R + .9, .03, f).T(radial(52.2, t)) + aux(ecrou(.19), [(-.25, -.45), (-.25, .45)], R + .10).T(radial(52.2, t))
    # sortie de la vanne de decharge du compresseur, cote droit
    M = radial(44.5, 180)
    p = p + revolution([(9.05, 2.40), (12.8, 2.40), (12.8, 2.52), (9.05, 2.52)], 40, f, ferme=True).T(M) + revolution([(11.75, 2.5), (11.78, 3.05), (12.14, 3.05), (12.18, 2.5)], 40, f).T(M) + revolution([(12.6, 2.5), (12.6, 2.66), (12.84, 2.66), (12.84, 2.36)], 40, "gaine_noire").T(M)
    p = p + somme([boite((-2.38, 2.38), (y - .04, y + .04), (12.3, 12.75), f).T(M) for y in (-1.4, -.7, 0, .7, 1.4)])
    # platine a joint rouge du tube de prelevement, posee a plat sur le cone et la virole : le tube y entre tres incline
    M = bride_prelevement(); c = enveloppe([(-1.42, -2.0, .38), (.95, -1.86, .40), (1.45, 1.35, .80), (.55, 1.75, .72), (-.55, .55, .85)], 24)
    p = p + bloc(rentre(c, .30), -1.35, .02, .05, f).T(M) + bloc(rentre(c, -.09), -.04, .10, .04, "silicone_rouge").T(M) + bloc(c, .08, .19, .03, "inox").T(M) + aux(vis12(.17), [(-1.42, -2.0), (.95, -1.86), (1.55, 1.72)], .19).T(M)
    e = np.array([_l(M, .15 + 1.35 * math.cos(t) * .82 - .62 * math.sin(t) * .57, .15 + 1.35 * math.cos(t) * .57 + .62 * math.sin(t) * .82 + .15, .10) for t in np.linspace(0, 2 * math.pi, 29)[:-1]])
    return o, p + balaye(np.vstack([e, e[:2]]), .17, 8, "silicone_rouge", bouts=False)


def bride_prelevement():
    """Platine tangente a la virole : x vers l'arriere, y vers le haut du moteur, z vers l'exterieur."""
    return repere(V(5.87, 11.25, 42.0), (.5902, .8073, 0), (0, 0, -1))


# ================================================================== circuit de prelevement d'air (cote gauche)
def _bas(s):
    """Axe de la ligne basse entre le premier collier et le manchon noir."""
    a, b = V(19.78, -3.45, 37.4), V(20.2, -6.60, 47.2); return a + (b - a) * (s - 37.4) / 9.8


def tubes_prelevement():
    f = "inox"; Q = _q2(); L = lambda *p: _l(Q, *p); S = lambda P, pas=.6: allege(souple(P, pas), 6.0, 5.0)
    # sortie P2.5 du moteur, tube superieur jusqu'a la vanne carree
    p = balaye(S([V(4.75, 11.15, 43.4), V(5.75, 11.45, 41.9), V(6.75, 11.35, 40.4), V(8.95, 10.55, 37.6), V(11.2, 9.75, 35.75), V(12.75, 9.0, 35.35), C1 - D1 * 3.25]), .675, 20, f, lg=10.0)
    p = p + revolution([(-3.15, .675), (-3.12, .74), (-2.55, .74), (-2.35, .80), (-1.95, .80), (-1.86, .92)], 24, f).T(repere(C1, D1))
    # col sous la vanne carree, rotule, coude en U puis montee vers la vanne horizontale
    p = p + revolution([(1.28, .92), (1.34, .80), (1.55, .74), (2.2, .72), (2.45, .80), (2.62, .74)], 24, f).T(repere(C1, D1))
    p = p + balaye(S([C1 + D1 * 3.6, C1 + D1 * 4.6, V(19.05, .75, 34.90), V(19.42, -.30, 34.98), V(19.12, -1.22, 35.45), V(18.35, -1.62, 36.45), V(17.75, -1.25, 38.10), V(17.32, -.45, 40.0), L(0, 0, -9.0), L(0, 0, -8.3)], .45), .69, 20, f, lg=10.0)
    # cylindre d'entree, bulbe, venturi et bride de la vanne horizontale
    p = p + revolution([(-7.55, .72), (-7.45, .84), (-7.28, .84), (-6.62, .84), (-6.50, 1.00), (-6.36, 1.07), (-2.92, 1.07)], 28, f, seuil=40).T(Q)
    p = p + revolution([(.36, 1.12), (.60, 1.21), (1.1, 1.245), (1.7, 1.25), (2.3, 1.19), (3.0, 1.0), (3.7, .78), (4.5, .62), (5.3, .555), (6.0, .555), (6.8, .61), (7.5, .70), (8.1, .77), (8.42, .80), (8.48, .95)], 30, f, seuil=60).T(Q)
    # gros tube jusqu'a la coupelle, puis cloison
    G = S([L(0, 0, 9.18), V(21.12, 4.88, 59.6), V(21.0, 5.22, 60.75), V(20.35, 5.50, 62.35), V(19.0, 5.62, 63.45), V(17.6, 5.62, 63.85), V(16.6, 5.62, 63.95)], .5); r = np.interp(longueur(G), [0, .25, .9], [.95, .90, .775])
    p = p + balaye(G, r, 24, f, bouts=False, lg=10.0)
    p = p + revolution([(-1.15, .77), (-1.05, .84), (-.92, .84), (-.62, 1.16), (-.55, 1.30), (-.48, 1.34), (.06, 1.34), (.16, 1.27), (.22, 1.10), (.42, .84), (.55, .78)], 34, f, seuil=35).T(repere(V(16.75, 5.62, 63.92), (-1, 0, -.09)))
    p = p + balaye(S([V(16.45, 5.62, 63.95), V(15.85, 5.75, 64.35), V(15.25, 6.05, 65.6), V(15.0, 6.35, 67.4), V(15.0, 6.45, 70.9)]), .76, 20, f, lg=10.0)
    # derivation verticale, manchon et ligne basse
    p = p + revolution([(-3.62, .50), (-2.75, .50), (-2.72, .60), (-1.98, .60)], 20, f).T(repere(C2, _d(Q, 0, 1, 0)))
    p = p + balaye(S([L(0, -4.9, 0), V(19.42, -3.0, 51.18), V(19.62, -4.2, 51.25), V(19.82, -5.6, 50.55), V(20.0, -6.62, 49.45), V(20.12, -6.92, 48.3), _bas(47.1)], .45), .50, 18, f, lg=10.0)
    p = p + balaye(droite(_bas(45.9), _bas(44.6)), .52, 18, f, bouts=False)
    p = p + balaye(S([_bas(40.4), _bas(38.6), V(19.6, -3.45, 37.35), V(18.95, -3.4, 36.3), V(17.9, -2.6, 35.55), V(17.2, -1.4, 35.2), V(16.55, -.2, 34.95), V(15.6, .45, 34.4), V(14.2, .1, 33.0), V(12.5, .5, 30.8), V(10.7, 1.7, 29.1), V(9.0, 2.2, 28.6)], .5), .50, 18, f, lg=10.0)
    d = norme((1, -.30, -.28)); return p + revolution([(-.05, 1.0), (.14, 1.0), (.16, .72), (.7, .64), (.7, .45)], 24, f).T(repere(V(9.05, 2.2, 28.6), d)) + aux(ecrou(.15), [polaire(.86, 60 * i) for i in range(6)], .14).T(repere(V(9.05, 2.2, 28.6), d))


def colliers_prelevement():
    """Colliers en V a goupille rouge, joints a rotule, clapet de la ligne basse."""
    Q = _q2(); L = lambda *p: _l(Q, *p); y = _d(Q, 0, 1, 0); z = _d(Q, 0, 0, 1); f = "inox_poli"
    p = collier_v(C1 - D1 * 2.92, D1, .72, .66, tete=(.45, .45, .77)) + collier_v(C1 + D1 * 1.95, D1, .66, .50, tete=(-.35, -.15, .9)) + rotule(C1 + D1 * 3.42, D1, .74, 1.95, "inox")
    p = p + rotule(L(0, 0, -8.4), z, .76, 1.95, "inox") + collier_v(L(0, 0, -6.97), z, .84, .72, tete=_d(Q, -.25, .95, -.15))
    p = p + collier_v(L(0, 0, 8.80), z, .86, .86, tete=_d(Q, -.42, .90, 0)) + revolution([(8.42, .98), (8.50, 1.04), (9.10, 1.04), (9.18, .96)], 30, f).T(Q)
    # derivation verticale : collier en V, bague, manchon noir imprime
    p = p + collier_v(L(0, -2.50, 0), y, .55, .60, tete=_d(Q, -.15, 0, -1)) + revolution([(-3.98, .80), (-3.90, .90), (-3.72, .92), (-3.55, .80), (-3.45, .62), (-3.44, .50)], 24, f).T(repere(C2, y)) + revolution([(-5.06, .54), (-5.05, .74), (-4.95, .82), (-4.30, .90), (-4.02, .92), (-3.95, .88), (-3.94, .60)], 26, "noir_satin", seuil=35).T(repere(C2, y))
    # ligne basse : manchon noir, collier, clapet, collier
    a, b = _bas(44.0), _bas(40.9); d = norme(b - a); p = p + revolution([(0, .52), (.02, .74), (.12, .80), (1.20, .80), (1.32, .72), (1.34, .52)], 24, "noir_satin", seuil=35).T(repere(_bas(47.15), d))
    p = p + collier_v(_bas(44.35), d, .54, .56, tete=(.35, .85, -.2)) + revolution([(-.15, .56), (0, .74), (.25, .80), (.55, .80), (.62, .92), (1.0, .96), (1.75, .96), (1.82, .86), (2.35, .82), (2.45, .70), (2.75, .62), (3.1, .58), (3.2, .52)], 28, "inox", seuil=35).T(repere(a, d)) + collier_v(_bas(40.62), d, .54, .56, tete=(.1, .8, .6))
    return p


def vannes_prelevement():
    """Vanne carree de regulation, vanne horizontale et son actionneur electrique sur sa console."""
    f = "boitier_beige"; g = "alu_coule"; M = _q1(); Q = _q2(); L = lambda *p: _l(Q, *p); H = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])      # H : x vers le moteur, y vers l'avant, z vers le haut
    # vanne carree : bloc brosse, joint rouge, coiffe ronde, quatre vis, connecteur
    p = bloc(rect(3.16, 5.16, .10, -.30, 1.325), -.92, 1.35, .05, "beige_brosse", bas=.05).T(M) + revolution([(1.33, 1.62), (1.42, 1.62), (1.43, 1.50)], 40, "silicone_rouge").T(M @ tra(0, .53, 0))
    p = p + revolution([(1.34, 1.53), (1.47, 1.53), (1.49, 1.30), (1.60, 1.20), (2.45, 1.18), (2.72, 1.08), (2.84, .84), (2.86, 0)], 36, f, seuil=28).T(M @ tra(0, .53, 0)) + aux(chc(.10), [polaire(1.38, a) for a in (38, 142, 218, 322)], 1.47).T(M @ tra(0, .53, 0))
    p = p + bloc(rect(.95, .95, .12, .30, 2.78), 1.33, 1.43, .02, "alu_brut").T(M) + aux(chc(.09), [(.30 + a, 2.78 + b) for a in (-.36, .36) for b in (-.36, .36)], 1.43).T(M) + connecteur(.33, .85, "acier_usine", None, 16).T(M @ tra(.30, 2.78, 1.40))
    p = p + aux(chc(.11), [(-1.62, -.95), (-1.62, 3.6), (1.02, -.95), (1.02, 3.6)], 1.35).T(M)
    for k, x in ((-1, -1.88), (1, 1.28)):                                                                                       # brides rondes et leurs vis, sur les deux chants
        p = p + (revolution([(0, 1.12), (.16, 1.12), (.20, 1.06), (.20, .7)], 26, "alu_brut") + aux(chc(.12), [polaire(.98, a) for a in (45, 135, 225, 315)], .18)).T(repere(_l(M, x, 0, .15), D1 * k))
    # vanne horizontale : corps, brides carrees, axes, freins de vis dores
    p = p + revolution([(-2.70, 1.10), (-2.55, 1.19), (-2.2, 1.225), (.05, 1.225)], 30, g, seuil=40).T(Q) + bloc(rect(2.72, 2.72, .42), -2.92, -2.66, .04, g).T(Q) + aux(chc(.13), [(a, b) for a in (-1.06, 1.06) for b in (-1.06, 1.06)], 0).T(Q @ tra(0, 0, -2.92) @ rot("X", 180))
    p = p + bloc(rect(2.74, 2.74, .34), -.02, .19, .03, g).T(Q) + bloc(rect(2.70, 2.70, .34), .20, .36, .02, "inox").T(Q) + aux(ecrou(.19, tige_=.11), [(a, b) for a in (-1.05, 1.05) for b in (-1.05, 1.05)], .36).T(Q) + aux(chc(.15), [(a, b) for a in (-1.05, 1.05) for b in (-1.05, 1.05)], 0).T(Q @ tra(0, 0, -.02) @ rot("X", 180))
    for a in (-1.05, 1.05):
        for b in (-1.05, 1.05):
            p = p + bloc(rect(.46, .30, .06), 0, .035, .01, "cuivre").T(Q @ tra(a * 1.02, b * 1.02, -.32) @ rot("Z", 35 * a * b))
    Y = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
    p = p + revolution([(.95, .76), (1.25, .70), (2.12, .675), (2.24, .60), (2.24, 0)], 26, g, seuil=30).T(Y) + bloc(enveloppe([(0, 0, .34), (.42, -.10, .20)], 14), 2.24, 2.36, .02, "or_anodise").T(Y) + revolution([(.95, .74), (1.2, .69), (1.92, .67), (2.0, .60)], 26, g).T(Y @ rot("X", 180))
    # console en tole : dessus, caisson ouvert vers l'exterieur, joue
    c = "primaire_vert"; p = p + boite((-.46, 1.92), (.95, 5.74), (2.02, 2.10), c, .02).T(H) + boite((-.46, 1.92), (5.66, 5.74), (1.02, 2.04), c, .02).T(H) + boite((-.46, 1.92), (3.24, 3.32), (.86, 2.04), c, .02).T(H) + boite((1.84, 1.92), (.95, 5.74), (.86, 2.04), c, .02).T(H) + boite((-.46, -.38), (1.32, 3.32), (.74, 2.10), c, .02).T(H)
    p = p + aux(chc(.11), [(-.1, 5.45), (1.6, 5.45), (-.1, 3.0), (1.6, 1.3)], 2.10).T(H) + bombee(.13, "or_anodise").T(repere(L(-.47, 1.55, -2.35), _d(Q, -1, 0, 0)))
    # corps de l'actionneur : boitier long, semelle, joue arriere arrondie, moteur
    p = p + bloc(rect(2.79, 5.70, .26, .515, 4.32), 5.03, 6.65, .13, f, bas=.02).T(H) + bloc(rect(3.02, 5.86, .20, .52, 4.27), 4.94, 5.035, .02, f).T(H)
    u = adouci([(-.70, 5.0), (-.70, 2.40), (1.44, 2.40), (1.44, 5.0)], [.03, 1.04, 1.04, .03]); p = p + bloc(u, -3.55, -1.44, .03, "gris_boitier", bas=.03).T(Q) + bloc(rentre(u, -.03), -1.44, -1.35, .02, f).T(Q)
    B = Q @ tra(.37, 3.45, 0); p = p + revolution([(-1.36, .80), (-1.27, .80), (-1.25, .77), (-1.25, .47)], 32, f, seuil=30).T(B) + revolution([(-1.27, .47), (-1.12, .46), (-1.06, .40), (-1.05, .18), (-.86, .17), (-.84, 0)], 28, "acier_usine", seuil=30).T(B) + aux(bombee(.10, "or_anodise"), [polaire(.64, a) for a in (100, 220, 340)], -1.25).T(B)
    q = L(.62, 3.50, -.80); r = L(.21, 2.38, -.30); p = p + bloc(enveloppe([(0, 0, .20), (.27, .06, .16)], 14), -.98, -.80, .03, "acier_usine").T(B) + revolution([(-.17, 0), (-.17, .12), (-.09, .185), (.09, .185), (.17, .12), (.17, 0)], 14, "acier_usine", seuil=60).T(repere(q, Z2)) + tige(.05, float(np.linalg.norm(r - q)), .10, 12, "acier_usine").T(repere(q, r - q)) + tige(.12, .42, .145, 6, "acier_usine").T(repere(q, r - q)) + bombee(.12, "jaune_vif").T(repere(L(.37, 3.45, -.84), Z2))
    p = p + revolution([(-7.92, 0), (-7.92, .80), (-7.80, .95), (-7.62, 1.0), (-3.95, 1.0)], 34, f, seuil=35).T(Q @ tra(.36, 3.78, 0)) + revolution([(-3.98, 1.0), (-3.98, 1.14), (-3.72, 1.14), (-3.70, 1.0), (-3.5, 1.0)], 34, "or_anodise").T(Q @ tra(.36, 3.78, 0)) + aux(chc(.09), [polaire(1.07, a) for a in (30, 90, 150, 210, 270, 330)], 0).T(Q @ tra(.36, 3.78, -3.98) @ rot("X", 180))
    for x, y in ((-.47, 3.42), (-.24, 1.92), (1.22, 1.92), (1.22, 3.42)):                                                       # pieds
        p = p + tige(2.10, 3.55, .17, 12, "alu_brut").T(H @ tra(x, y, 0)) + tige(2.10, 2.20, .27, 12, "alu_brut").T(H @ tra(x, y, 0))
    for x, y in ((-.02, 1.55), (1.05, 1.55), (1.05, 7.05), (0, 7.05)):
        p = p + ecrou(.13, tige_=.08).T(H @ tra(x, y, 5.03))
    p = p + aux(chc(.14), [(0, 0)], 0).T(repere(L(-.88, 5.44, -6.86), _d(Q, -1, 0, 0))) + aux(chc(.14), [(0, 0)], 0).T(repere(L(-.88, 5.37, -2.75), _d(Q, -1, 0, 0)))
    # connecteur de l'actionneur : embase carree a quatre vis, bague bleue, corps, serre-cable
    N = repere(L(.28, 5.84, -1.48), _d(Q, .27, 0, .96), _d(Q, 0, 1, 0)); p = p + tube(-.02, .14, .30, .50, 22, "nylon_bleu").T(N) + bloc(rect(1.18, 1.18, .12), -.06, .07, .02, f).T(N) + aux(chc(.11), [(a, b) for a in (-.46, .46) for b in (-.46, .46)], .07).T(N) + connecteur(.42, 1.35, "acier_usine", "gaine_noire", 20, .95).T(N @ tra(0, 0, .12))
    # tirant dore entre le bati avant et la derivation verticale
    a, b = V(18.95, -3.80, 37.3), L(-.10, -3.32, -.45); d = norme(b - a); n_ = float(np.linalg.norm(b - a)); p = p + balaye(droite(a, b), .125, 10, "or_anodise") + (six_pans(.42, .42, fin="nickel", deux_faces=True) + tige(-1.7, 0, .15, 10, "visserie") + six_pans(.36, .26, fin="visserie", deux_faces=True).T(tra(0, 0, -.5))).T(repere(a + d * 2.6, d)) + revolution([(0, .22), (1.0, .22), (1.1, .13)], 12, "alu_brut").T(repere(a, d)) + tore(0, .53, .10, 22, 8, "visserie").T(repere(L(0, -3.32, 0), Q[:3, 1]))
    # sonde noire a bague bleue tenue par une pince sur le clapet
    a, b = V(18.05, -4.95, 43.25), V(17.0, -3.95, 45.35); d = norme(b - a); p = p + revolution([(0, 0), (0, .34), (.9, .36), (1.0, .30), (1.55, .28), (1.6, .20), (2.2, .16), (2.25, 0)], 18, "gaine_noire", seuil=40).T(repere(a, d)) + tube(1.05, 1.30, .28, .315, 18, "nylon_bleu").T(repere(a, d)) + revolution([(1.6, .27), (2.1, .25), (2.15, .15), (2.6, .13), (2.65, 0)], 14, "acier_usine").T(repere(a, d))
    for k in (-.14, .14):
        p = p + bloc(enveloppe([(0, 0, .22), (1.75, 0, .30)], 14), -.035, .035, .01, "acier_usine").T(repere(a + np.array([0, k, 0]) + d * .15, (0, 1, 0), _bas(43.6) - a))
    return p


def ferrures_vertes():
    """Ferrures en alliage leger, primaire vert : support de la vanne horizontale, sa jambe, gousset avant et carter creme."""
    f = "primaire_vert"; Q = _q2(); L = lambda *p: _l(Q, *p); G = Q @ np.array([[0, 0, 1, 0], [0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # G : x vers l'arriere, y vers le bas, z vers le moteur
    c = [(-1.70, 2.22), (-.55, 2.20), (.40, 1.52), (1.50, 1.36), (1.92, .62), (3.02, -.84), (3.05, -1.40), (2.10, -1.88), (1.0, -1.97), (-.4, -2.0), (-1.55, -1.80)]; c = adouci([(x, -y) for x, y in c], .22)
    p = bloc(c, 2.12, 2.30, .04, f, bas=.04, trous=[]).T(G) + bloc(adouci([(1.72, .05), (2.95, -.0), (2.95, 1.42), (1.72, 1.62)], .28), 1.62, 2.14, .10, f).T(G) + bloc(adouci([(-1.45, -2.0), (-.75, -2.0), (-.75, 1.7), (-1.45, 1.55)], .15), 1.75, 2.14, .06, f).T(G)
    p = p + bloc(rect(4.2, .16, .04, .7, 1.86), 1.55, 2.14, .04, f).T(G) + aux(ecrou(.17, tige_=.1), [(1.15, 1.10), (.35, .55)], 0).T(G @ tra(0, 0, 2.12) @ rot("X", 180)) + aux(ecrou(.17, tige_=.1), [(2.35, .85)], 0).T(G @ tra(0, 0, 1.62) @ rot("X", 180))
    for z in (-2.35, .05):                                                                                                      # bras qui tiennent les deux brides
        p = p + bloc(adouci([(z - .16, -1.1), (z + .16, -1.1), (z + .16, 1.2), (z - .16, 1.2)], .10), 1.20, 2.14, .04, f).T(G)
    # jambe verte vers le bas, collier noir et tirant dore qui va au caisson
    J = [L(1.95, -1.75, .75), V(18.02, .0, 51.65), V(17.83, -4.6, 50.75), V(17.78, -8.3, 50.05), V(17.84, -10.9, 49.7), V(17.92, -13.6, 49.4)]; J = allege(souple(J, .8), 4, 5); p = p + balaye(J, .29, 14, f) + bloc(enveloppe([(0, 0, .34), (1.2, 0, .30)], 14), -.09, .09, .03, f).T(repere(J[0], _d(Q, 1, 0, 0), J[0] - J[2]))
    p = p + bloc(rect(1.3, 2.0, .2), 0, .10, .03, f).T(repere(J[-1] - np.array([0, .05, 0]), (0, -1, 0), (1, 0, 0))) + aux(rivet(.10), [(a, b) for a in (-.45, .45) for b in (-.75, .75)], 0).T(repere(J[-1] - np.array([0, .05, 0]), (0, 1, 0), (1, 0, 0)))
    k = int(np.argmin(np.abs(J[:, 1] + 4.95))); q = V(17.82, -4.95, 50.68); t = norme(J[min(k + 1, len(J) - 1)] - J[max(k - 1, 0)]); p = p + collier(q, t, .29, (-.35, 0, -1), "gaine_noire", l=.62, lp=.55, ep=.13); a = V(17.55, -4.98, 51.7); b = V(17.45, -5.10, 56.1)
    p = p + balaye(droite(a, b), .10, 8, "or_anodise") + (six_pans(.30, .30, fin="or_anodise", deux_faces=True) + revolution([(-.5, 0), (-.5, .16), (0, .17)], 12, "or_anodise")).T(repere(a, b - a))
    # gousset vertical derriere le coude en U, deux lumieres ovales, etiquette jaune
    X = repere(V(12.72, 0, 38.0), (1, 0, 0), (0, 0, -1)); c = adouci([(-1.55, -5.4), (1.0, -5.4), (1.55, -4.2), (1.55, .9), (.6, 2.55), (-1.55, 2.55)], .25); p = p + bloc(c, 0, .12, .03, f, trous=[adouci([(-.35, -4.4), (.45, -4.4), (.45, -2.7), (-.35, -2.7)], .38)[::-1], cercle(.15, -.75, .42, 18)[::-1]]).T(X) + bloc(rect(.16, 7.6, .04, -1.47, -1.4), 0, .75, .03, f).T(X)
    p = p + bloc(rect(1.05, .45, .04, .1, -5.0), .12, .15, .01, "jaune_vif").T(X) + aux(rivet(.10), [(1.2, y) for y in (-3.6, -2.4, -1.2, 0)] + [(-1.0, y) for y in (-3.6, -2.4, -1.2, 0, 1.2)], .12).T(X)
    # coin avant bas de la baie : gousset, carter creme arrondi, event noir a ailettes
    Y = repere(V(20.15, 0, 34.55), norme((.985, .17, 0)), (0, 0, -1)); c = adouci([(-1.95, -6.35), (.5, -6.35), (1.55, -5.2), (1.55, -1.7), (.75, -.65), (-1.95, -.55)], .28); p = p + bloc(c, -.06, .06, .02, f).T(Y) + aux(vis12(.15), [(-.45, -1.55), (-.45, -4.1), (.95, -2.6), (-1.55, -5.6)], .06).T(Y)
    p = p + bloc(rect(4.1, 3.4, .75, 2.1, -4.75), -1.9, -.25, .45, "mastic_creme", bas=.3).T(Y) + aux(vis12(.15), [(.55, -3.55), (.60, -6.0)], -.25).T(Y)
    E = Y @ tra(-1.55, -2.55, .06); p = p + revolution([(0, .82), (.22, .82), (.28, .74), (.28, .58), (.08, .56), (.08, 0)], 28, "gaine_noire", seuil=35).T(E) + somme([bloc(rect(.50, .13, .03, .33, 0), .06, .20, .02, "noir_satin").T(E @ rot("Z", 45 * i)) for i in range(8)])
    return p
