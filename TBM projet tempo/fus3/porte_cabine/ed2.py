import re
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src/"
def ed(f, *ch):
    s = open(D + f, encoding="utf-8", newline="").read(); cr = "\r\n" in s; s = s.replace("\r\n", "\n")
    for a, b in ch:
        assert s.count(a) == 1, (f, s.count(a), a[:110]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n") if cr else s); print(f, len(ch), "modifications")

ed("mouv_fus_porte_cabine.py",
 ("PIV_CR = ((21.82, -16.58, -207.7), (18.48, -16.62, -232.8)); ANG_CR = 22.0      ", "PIV_CR = ((21.80, -16.90, -207.7), (18.45, -17.15, -232.8)); ANG_CR = 18.0      "),
 ("\nGROUPES = {\"PC_LEVIER_EXT\"", """
# tole de seuil : une seule plaque polie, sans contremarche, inclinee vers l'exterieur, du bord du plancher au profil noir. (x, y) de son bord exterieur (a .68 du bord de l'ouverture, 1,5 sous la peau)
# et de son bord interieur (sous la moquette) selon a [P] N2PD et N330KT, hauteurs relevees sur le fuselage nu de l'usine (tole de y -16,1 a -18,2) ; pente de 30 a 45 deg [D]
SEUIL_A = (-239.5, -236.4, -232.8, -227.0, -221.7, -218.6, -215.0, -211.0, -207.7, -205.0, -201.0, -199.0, -196.5)
SEUIL_EXT = ((15.02, 15.80, 16.65, 17.90, 18.88, 19.38, 19.89, 20.39, 20.74, 20.99, 21.31, 21.45, 21.60), (-18.20, -18.30, -18.36, -18.34, -18.24, -18.16, -18.03, -17.88, -17.73, -17.61, -17.41, -17.31, -17.18))
SEUIL_INT = ((14.40, 14.80, 15.26, 15.89, 16.46, 16.80, 17.19, 17.83, 18.37, 18.64, 18.64, 18.64, 18.64), (-17.00, -17.00, -16.95, -16.72, -16.47, -16.30, -16.13, -15.99, -15.88, -15.83, -15.74, -15.71, -15.70))


def seuil(a):
    \"\"\"coupe de la tole de seuil aux stations a : bord exterieur, direction qui monte vers la cabine, normale vers le haut, largeur ; (n, 2) chacun.\"\"\"
    a = np.atleast_1d(np.asarray(a, float)); E, I = (np.stack([np.interp(a, SEUIL_A, v) for v in w], 1) for w in (SEUIL_EXT, SEUIL_INT)); t = I - E; l = np.linalg.norm(t, axis=1); t = t / l[:, None]; return E, t, np.stack([t[:, 1], -t[:, 0]], 1), l


GROUPES = {"PC_LEVIER_EXT\""""))

ed("pieces_fus_porte_cabine.py",
 ('"""hauteur a ne pas depasser, a l\'abscisse x (x < 18,6), pour ce qui passe sous le nez du plancher : en s\'ouvrant la porte decrit un arc autour de sa charniere et ses points du bas montent."""',
  '"""hauteur a ne pas depasser, a l\'abscisse x (x < 18,6) : arc autour de la charniere que suit le pli bas des garnitures [M] deux photos porte ouverte ; le bord du plancher, plus bas et plus en dedans, en reste loin."""'),
 # charniere
 ("EN0, EN1 = -198.05, -238.65                                     # echancrure de la tole, bouts des blocs d'arret\nCH0, CH1, N_NOEUDS, R_NOEUD = -199.90, -237.60, 32, .17         # noeuds de la charniere : pas 1,18 po\n",
  "EN0, EN1 = -199.40, -237.70                                     # echancrure de la tole, bouts de la bande ronde [M] F-HAHF, N330KT\nCH0, CH1, N_NOEUDS, R_NOEUD = -200.70, -236.50, 72, .30         # noeuds de la charniere : bande demi-ronde continue, large de .57 au ras de la peau (l'axe est .05 a .10 dessous) ; pas .497 [M] N330KT\n"),
 # bande basse : la bande mesuree garde sa place, un pan la prolonge jusqu'au nouveau bord bas
 ("_qb = pts(np.linspace(lieu(-198.0, \"ba\"), lieu(A_BAS, \"ba\"), 170), -.20, -.72); _qb = _qb[np.argsort(_qb[:, 2])]\n",
  "_qn = pts(np.linspace(lieu(-198.0, \"ba\"), lieu(A_BAS, \"ba\"), 170), -.20, -.72); _qn = _qn[np.argsort(_qn[:, 2])]      # pied du pan qui prolonge la bande noire jusqu'au rebord clair\n"
  "# bord exterieur de la bande noire (x, y selon a), a la place relevee sur les deux photos porte ouverte, comme les garnitures qui en partent [M]\n"
  "_qb = np.stack([[22.70, 22.65, 22.58, 22.42, 22.17, 21.91, 21.53, 21.20, 20.74, 20.42, 19.96, 19.45, 18.95, 18.53, 18.30, 18.32][::-1], [-16.58, -16.61, -16.65, -16.72, -16.81, -16.88, -16.96, -17.02, -17.08, -17.11, -17.14, -17.16, -17.16, -17.14, -17.05, -16.88][::-1], [-198.5, -199.5, -201.0, -204.0, -207.7, -211.0, -215.0, -218.0, -221.7, -224.0, -227.0, -230.0, -232.8, -235.0, -236.5, -238.2][::-1]], 1)\n"),
 ("    return loft([le_bas(v, [(-.08, 0), (l, 0), (l, -.10), (-.08, -.10)]) for v, l in zip(a, fin)], \"peinture_noire\")\n",
  "    pied = np.stack([np.interp(a, _qn[:, 2], _qn[:, i]) for i in (0, 1)], 1); h = np.array([b0(v)[0] for v in a]); t = h - pied; t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); g = lambda p: [(float(x), float(y)) for x, y in p]      # n : vers la cabine\n"
  "    S_ = [np.array([(x, y, v) for x, y in [tuple(h[i] + l * T_B), tuple(h[i] + .12 * T_B + .02 * N_B), tuple(h[i] - .12 * t[i] + .02 * n[i]), tuple(pied[i]), tuple(pied[i] - .10 * n[i]), tuple(h[i] - .10 * n[i] - .06 * t[i]), tuple(h[i] + l * T_B - .10 * N_B)]]) for i, (v, l) in enumerate(zip(a, fin))]\n"
  "    return lisse(loft(S_, \"peinture_noire\"), 40)\n"),
 ("Y_PLI, Y_BAS = -14.45, -16.60\n", "Y_PLI, Y_BAS = -14.45, -16.95                                    # le bord bas rejoint la limite clair / noir de N960DH, porte ouverte [M]\n"),
 # crochets a la mesure du galet
 ("(2.32, -.16), (2.32, -.045), (1.855, -.045), (1.855, .29), (1.66, .29), (1.44, .09), (.34, .09)", "(2.42, -.16), (2.42, -.045), (1.565, -.045), (1.565, .31), (1.38, .31), (1.18, .09), (.34, .09)"),
 ("bloc(adouci([(1.64, .0), (1.845, .0), (1.845, .33), (1.70, .33)], [0, 0, .06, .06], 45), -.70, .70, .03, \"inox_poli\", bas=.03); nez = bloc(adouci([(2.225, -.17), (2.42, -.17), (2.53, -.05), (2.50, .28), (2.38, .40), (2.225, .36)], [.04, .08, .09, .09, .08, .06], 30), -.715, .715, .035, \"inox_poli\", bas=.035)",
  "bloc(adouci([(1.35, .0), (1.555, .0), (1.555, .36), (1.41, .36)], [0, 0, .06, .06], 45), -.60, .60, .03, \"inox_poli\", bas=.03); nez = bloc(adouci([(2.335, -.17), (2.50, -.17), (2.60, -.05), (2.58, .30), (2.48, .42), (2.335, .39)], [.04, .08, .09, .09, .08, .06], 30), -.60, .60, .035, \"inox_poli\", bas=.035)"),
)
