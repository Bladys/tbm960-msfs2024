p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r('Y0C, Y1C = K.Y_COLLIER; Y0F, Y1F = K.FOURCHE["tete_y"]; RT = K.R_TIGE\nR_COLLIER, R_TETE = 1.46, 1.50                    # [P] collier 1,44 a 1,47 ; tete 1,50',
  'Y0C, Y1C = K.Y_COLLIER; Y0F, Y1F = K.FOURCHE["tete_y"]; Y0F += .085; RT = K.R_TIGE         # dessous de la tete lu a 7,885 sur la photo de face, camera recalee : contours avant et arriere, anneau noir [P]\nR_COLLIER, R_TETE = 1.46, 1.54                    # [P] collier 1,44 a 1,47 ; tete 1,54')
# pieds du compas inferieur aussi larges que le bossage, faces interieures dressees
r('"""Faces exterieures des pieds usinees planes autour des axes."""\n    return lambda P: np.maximum(f(P), np.abs(P[:, 0]) - X_FACE - .07 * np.maximum(P[:, 1] - .52, 0))',
  '"""Faces des pieds usinees planes autour des axes, dehors et dedans."""\n    return lambda P: np.maximum(np.maximum(f(P), np.abs(P[:, 0]) - X_FACE - .07 * np.maximum(P[:, 1] - .52, 0)), X_PIED[0] - .004 - np.abs(P[:, 0]) - 1.5 * np.maximum(P[:, 1] - .50, 0))')
r("a, b = sorted((c * (x0 + .02), c * (x1 - .02))); f = inter(union(f, prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .08), r=.10), flanc, r=.012)",
  "a, b = sorted((c * x0, c * x1)); large = lambda P: flanc(P, 1.0); f = inter(union(f, inter(prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .05), large, r=.06), r=.10), large, r=.012)")
r("a, b = sorted((c * (x0 + .03), c * (x1 + .02)))", "a, b = sorted((c * x0, c * (x1 + .02)))")
# tete de fourche
r('XB = K.FOURCHE["bras_x"] + .19; RB = K.FOURCHE["bras_d"] / 2;', 'XB = K.FOURCHE["bras_x"] + .19; RB = K.FOURCHE["bras_d"] / 2 + .015;')
r("r = [1.06, 1.06, 1.045, 1.0, .985,", "r = [1.0, 1.0, 1.0, 1.0, .985,")
r(".94, .935, .93, .925, .92, RB, RB, RB, RB]", ".945, .94, .94, .935, .935, RB, RB, RB, RB]")
r("tete = inter(cylindre((0, Y0F, 0), (0, Y1F + 1, 0), R_TETE, .05), cylindre((0, Y0F - 1, 0), (0, Y1F, 0), R_TETE + .001, .13)); a = np.radians(np.arange(100, -1, -14)); y0 = 8.216                         # dessous du nez : plan usine puis arrondi du barillet [P]",
  "tete = inter(cylindre((0, Y0F, 0), (0, Y1F + 1, 0), R_TETE, .035), cylindre((0, Y0F - 1, 0), (0, Y1F, 0), R_TETE + .001, .20)); a = np.radians(np.arange(100, -1, -14)); y0 = 8.258                        # dessous du nez : plan usine puis arrondi du barillet [P]")
r("bec = prisme(enveloppe([(0, 0, R_TETE - .01), (1.33, 0, .28)], 44), AXEY, Y0F, Y0F + .40, .05)", "bec = prisme(enveloppe([(0, 0, R_TETE - .01), (1.43, 0, .24)], 44), AXEY, Y0F, Y0F + .40, .035)")
i = s.index("    cone = lambda P: (8.128"); j = s.index("    P, r = ligne_bras(); g, bras = f, boudin(P, r)"); s = s[:i] + s[j:]
r("f = moins(f, cylindre((0, Y1F - .07, 0), (0, 12, 0), 1.335, .02), r=.03);", "f = moins(f, cylindre((0, Y1F - .07, 0), (0, 12, 0), 1.335, .02), r=.05);")
r("def fourche():\n", '''def croissant():
    """Portee plate en croissant sous le nez de la tete, a peine en relief, entre la paroi et l'arrondi du barillet [P] : piece et champ."""
    c = [(1.095 * math.cos(t), 1.28 + 1.095 * math.sin(t)) for t in np.radians(np.linspace(-14, 194, 27))]; M = np.array([[1.0, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]); return colonne(c, [(-8.36, 0), (-8.241, 0), (-8.235, .006)], ["train_blanc"] * 2).T(M), prisme(c, M, -8.36, -8.235, 0)


def fourche():
''')
r("(X1M + .02, Y1F + .05, 3.18), 5740)], \"BAS_FOURCHE\", pas=.05,", "(X1M + .02, Y1F + .05, 3.18), 5560)], \"BAS_FOURCHE\", pas=.05, plaques=[croissant()],")
# ecrou arriere : le creux suit la paroi, la tige depasse un peu [P] F-HAHF
r("creux = inter(prisme(a, repere(O, (0, 0, -1.0), (-1.0, 0, 0)), 1.20, 3, .04), plan((x + .10, y, -1.20)", "creux = inter(prisme(a, repere(O, (0, 0, -1.0), (-1.0, 0, 0)), 1.24, 3, .04), plan((x + .10, y, -1.24)")
r("x, y = BOULON_AR; M = repere((x, y, -1.20), (0, 0, -1.0), UX)", "x, y = BOULON_AR; M = repere((x, y, -1.24), (0, 0, -1.0), UX)")
r("fil = cable([(x + .17, y + .05, -1.36), (x + .30, y + .02, -1.43), (x + .38, y - .03, -1.34)]", "fil = cable([(x + .17, y + .05, -1.40), (x + .30, y + .02, -1.47), (x + .38, y - .03, -1.38)]")
r('tige(.2, .30, .10, 10, "acier_nu").T(M) + fil', 'tige(.2, .345, .10, 10, "acier_nu").T(M) + fil')
# contours plus ronds
r("for u, q in P][::c], y, z, 16, m, ferme=True, fins=[m, m, a, m, m, m])", "for u, q in P][::c], y, z, 20, m, ferme=True, fins=[m, m, a, m, m, m])")
r("(e - .02, .985), (e, .965), (e, ri)], YE, ZE, 26, \"or_verin\", ferme=True)", "(e - .02, .985), (e, .965), (e, ri)], YE, ZE, 20, \"or_verin\", ferme=True)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
