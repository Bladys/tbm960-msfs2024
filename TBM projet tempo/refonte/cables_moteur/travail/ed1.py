from edite import ch
ch("neuf_moteur.py",[("if .35 < a - d0 < l - .35 and min(abs(a - d0 - b) for b in u) > .2}","if .12 < a - d0 < l - .12 and min(abs(a - d0 - b) for b in u) > .07}")])
ch("neuf_alentour_1.py",[('V(-10.20, -3.40, 25.9), V(-10.12, -2.55, 25.0), V(-10.33, -1.55, 24.72)], .165, 12, "cable_blanc", .6); h = h + q',
 'V(-10.30, -3.45, 25.9), V(-10.12, -2.70, 25.05), V(-9.93, -1.35, 24.68)], .165, 12, "cable_blanc", .6); h = h + q + balaye(np.array([V(-9.80, -2.45, 24.52), V(-9.83, -2.28, 24.56), V(-9.90, -1.60, 24.66), V(-9.93, -1.18, 24.70), V(-9.94, -1.02, 24.71)]), [.36, .45, .45, .43, .35], 14, "gaine_noire", lg=10.5)   # il se fond dans le grand faisceau sous un manchon noir')])
ch("neuf_moteur_3.py",[
 ("    fil([P(213, 6.6, 9.5), P(215, 8.0, 10.6), P(222, 9.6, 13.5), P(228, 10.0, 18.5)], .26, n=8)\n","    G0 = fil([P(213, 6.6, 9.5), P(215, 8.0, 10.6), P(222, 9.6, 13.5), P(228, 10.1, 18.5)], .26, n=8)\n"),
 ("    G2 = fil([P(92, 9.6, 57.2), P(103, 10.7, 56.3),","    AG = radial(57.35, 92, 7.05); ag = PRISE_AGB * L_FICHE     # il part d'une prise droite au sommet du boitier d'accessoires [E]\n    G2 = fil([X(AG, 0, 0, ag - .04), X(AG, 0, 0, ag + .55), P(95, 10.0, 57.1), P(104, 10.85, 56.3),"),
 ('    q = q + plein([(-.02, .36), (.12, .47), (1.5, .44), (2.0, .36)], 14, g, seuil=50).T(repere(P(227.2, 9.98, 17.4), np.subtract(P(221, 10.2, 20.8), P(228, 10.05, 17.4))))\n',
  '    a, b = au_long(G0, longueur(G0)[-1] - 1.0)[0], au_long(G0, longueur(G0)[-1] - .85)[0]; q = q + balaye(np.array([a, b, au_long(G0, longueur(G0)[-1] - .3)[0], G1[0], au_long(G1, .45)[0], au_long(G1, 1.05)[0], au_long(G1, 1.2)[0]]), [.30, .42, .44, .44, .43, .42, .35], 14, g)      # manchon de jonction, dans l\'axe des deux cables\n'
  '    q = q + fiche(PRISE_AGB, .33, 14, embase=1.2, fin="nickel").T(AG) + gaine_sur(G2, .12, 1.45, .33, g, 14, .06)      # les deux cables des capteurs de tours le rejoignent sous ce manchon\n'),
 ("P(100, 9.75, 57.5), P(95, 9.62, 57.3)]","P(99, 9.75, 57.7), P(94, 9.25, 57.42)]"),
 ("P(110, 9.7, 58.0), P(92, 9.62, 57.25)]","P(108, 9.6, 58.1), P(93, 8.95, 57.45)]"),
 ("            .33, (.42, .60))","            .33, (.42, .60))") if False else ("(six_pans(3.4 * r, .26, fin=\"inox\", z0=-.62)).T(repere(q[-1], q[-1] - q[-2]))","(six_pans(3.4 * r, .26, fin=\"inox\", z0=-.62)).T(repere(q[-1], q[-1] - q[-2])) + six_pans(3.4 * r, .24, fin=\"inox\").T(radial(25.6, th, 9.03))"),
])
