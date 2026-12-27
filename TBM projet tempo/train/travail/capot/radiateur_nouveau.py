# Radiateur d'huile, a gauche hors du puits du train : faisceau parallele au flanc, sous le caisson isole et a l'exterieur de la patte arriere de la jambe.
RAD = dict(c=(16.7, -19.23), s=56.6, incline=22.0, l=10.4, h=4.4, e=2.9)


def _repere_radiateur():
    """x vers l'arriere, y vers le haut du faisceau, z vers l'exterieur ; origine au centre du faisceau."""
    b = math.radians(RAD["incline"]); return repere(V(*RAD["c"], RAD["s"]), (math.cos(b), -math.sin(b), 0), (0, 0, -1))


def raccords_radiateur():
    """Les deux raccords d'huile du bloc thermostatique, du cote interieur : (point, direction)."""
    M = _repere_radiateur(); P = lambda x, z: (M @ np.array([x, .20, z, 1.0]))[:3]; return [(P(x, -3.30), norme(P(x, -3.5) - P(x, -3.3))) for x in (-3.28, -4.72)]


def radiateur_huile():
    """Radiateur d'huile, son bloc thermostatique, sa boite a air alimentee par l'entree NACA gauche et ses deux bras de reprise vers la cloison (emplacement gauche selon le PIM, position estimee)."""
    from pieces_capot import NACA, pt, abscisse
    f = "gris_radiateur"; M = _repere_radiateur(); l, h, e = RAD["l"], RAD["h"], RAD["e"]; W = lambda x, y, z: (M @ np.array([x, y, z, 1.0]))[:3]
    p = bloc(rect(l, h, .10), -e / 2, e / 2, .06, f, bas=.06).T(M)
    for i in range(10):
        y = -1.90 + i * .42; p = p + boite((-l / 2 + 1.1, l / 2 - 1.1), (y - .07, y + .07), (-e / 2 - .13, -e / 2 + .02), f).T(M)
    for i in range(24):                                                                                                     # ailettes entre les tubes, face visible
        x = -l / 2 + 1.25 + i * (l - 2.5) / 23; p = p + boite((x - .015, x + .015), (-1.95, 1.95), (-e / 2 - .07, -e / 2 + .02), f).T(M)
    for x in (-l / 2 + .45, l / 2 - .45):                                                                                   # boites a huile
        p = p + bloc(rect(1.10, h + .40, .28, x, 0), -e / 2 - .16, e / 2 - .02, .14, "alu_brut", bas=.14).T(M)
    for y in (-h / 2 - .08, h / 2 + .08):                                                                                   # joues
        p = p + boite((-l / 2 + .9, l / 2 - .9), (y - .07, y + .07), (-e / 2 - .10, e / 2 - .05), "alu_brut", .02).T(M)
    # bloc thermostatique, bouchons et raccords
    B = repere(W(-4.0, .20, -e / 2 - .10), W(0, 0, -1) - W(0, 0, 0), (0, 0, -1)); p = p + bloc(rect(2.9, 1.55, .28), 0, 1.28, .10, "alu_brut").T(B)
    p = p + (six_pans(1.05, .30, fin="nickel") + revolution([(.30, .36), (.62, .36), (.66, .30), (.66, 0)], 18, "nickel")).T(repere(W(-5.42, .20, -e / 2 - .74), (0, 0, 1)))
    for q, d in raccords_radiateur():
        p = p + (six_pans(1.05, .34, fin="nickel") + tige(-.6, .1, .5, 14, "alu_brut")).T(repere(q - d * .36, d))
    p = p + aux(chc(.15), [(x, y) for x in (-1.22, 1.22) for y in (-.56, .56)], 1.28).T(B)
    # boite a air : de la bouche NACA a toute la face exterieure du faisceau ; elle se resserre vers l'arriere
    s0 = NACA[0] + NACA[2]; l0 = abscisse(s0, y=NACA[1]); G = []

    def anneau(P, r=.22, m=6):
        """Rectangle a coins arrondis passant par quatre points (interieur bas, exterieur bas, exterieur haut, interieur haut)."""
        P = [np.asarray(q, float) for q in P]; R = []
        for i in range(4):
            a, b, c = P[i - 1], P[i], P[(i + 1) % 4]; ra = min(r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); u, v = b + norme(a - b) * ra, b + norme(c - b) * ra
            R += [(1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v for t in np.linspace(0, 1, m)]
        return R

    def bouche(s, k=0.0):
        g = NACA[3] / 2 + k; q = lambda m_, d: np.array(pt(s, l0 + m_, 1, d)); return [q(g, 1.27 + k), q(g, .22), q(-g, .22), q(-g, 1.27 + k)]
    z0 = e / 2 - .06; face = lambda x, dh, db: [W(x, -h / 2 + .04, z0), W(x, -h / 2 + .04, e / 2 + db), W(x, h / 2 - .04, e / 2 + dh), W(x, h / 2 - .04, z0)]
    a = bouche(s0 + .16); b = face(-l / 2 + 1.02, 1.62, .26); m_ = [u + (v - u) * .45 for u, v in zip(a, b)]; G = [anneau(a), anneau(bouche(s0 + .75)), anneau(m_), anneau(b, .16), anneau(face(-1.4, 1.30, .26), .16), anneau(face(1.8, .90, .24), .16), anneau(face(l / 2 - 1.02, .48, .22), .16)]
    p = p + loft(G, "composite_noir", bouts=(True, True)) + loft([anneau(bouche(s0 + s, k)) for s, k in ((.30, .02), (.32, .09), (.42, .12), (.52, .09), (.62, .12), (.70, .09), (.72, .02))], "caoutchouc_noir")
    p = p + aux(rivet(.08), [(x, -h / 2 + .20) for x in np.linspace(-3.6, 3.7, 9)], 0).T(M @ tra(0, 0, e / 2 + .24) @ rot("Y", .4))
    # bras de reprise vers la cloison, embouts boulonnes
    for y, z, xf, yf in ((1.75, -1.15, 14.9, -17.0), (-1.75, -1.15, 14.55, -21.2)):
        a, b = W(l / 2 + .10, y, z), V(xf, yf, 70.92); d = norme(b - a); f_ = "primaire_vert"
        p = p + balaye(droite(a - d * .1, b), .26, 12, f_) + revolution([(-.05, .27), (-.05, .40), (.70, .40), (.78, .27)], 14, f_).T(repere(a, d)) + bloc(rect(1.5, 1.5, .25), 0, .10, .03, f_).T(repere(b + np.array([0, 0, .02]), (0, 0, 1))) + revolution([(.08, .44), (.62, .38), (.70, .27)], 16, f_).T(repere(b, -d))
        p = p + aux(ecrou(.17), [(sx * .53, sy * .53) for sx in (-1, 1) for sy in (-1, 1)], .10).T(repere(b + np.array([0, 0, .02]), (0, 0, 1)))
    return p


def grille_condenseur():
    """Pavillon et grille devant le condenseur : l'air vient du compartiment (aucune entree NACA a droite sur les photos)."""
    c = adouci([(-20.6, -17.6), (-13.2, -17.6), (-13.2, -7.4), (-21.6, -7.4)], .3); f = "composite_noir"; p = Piece()
    p = p + loft([[(x, y, A_S - s) for x, y in rentre(c, -k)] for s, k in ((53.04, .10), (52.70, .12), (52.42, .24), (52.24, .46), (52.18, .50), (52.16, .44), (52.34, .20), (52.62, .03), (52.98, -.04))], f)
    for y in np.arange(-17.2, -7.5, .48):
        x0 = -20.6 - (y + 17.6) / 10.2; p = p + tige(x0 - .02, -13.18, .035, 6, "inox").T(repere(ps(0, y, 52.66), (1, 0, 0)))
    for x in (-19.4, -17.2, -15.0):
        p = p + tige(-17.62, -7.38, .045, 6, "inox").T(repere(ps(x, 0, 52.73), (0, 1, 0)))
    return p + aux(chc(.12), [(x, y) for x, y in ((-20.3, -17.95), (-17.0, -17.95), (-13.6, -17.95), (-12.85, -14.2), (-12.85, -10.8), (-13.6, -7.05), (-17.2, -7.05), (-21.0, -7.05))], 0).T(repere(ps(0, 0, 52.30), (0, 0, 1), (1, 0, 0)))
