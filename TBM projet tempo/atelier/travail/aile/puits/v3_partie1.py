# -*- coding: utf-8 -*-
"""corrections du 2e tour : cols, supports, contacts, bielle, equerre, attaches, ferrure"""
p = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits/essai_puits.py"; s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloc_(debut, fin, neuf):
    global s
    i = s.index(debut); j = s.index(fin, i); assert s.count(debut) == 1, debut; s = s[:i] + neuf + s[j:]

# ---- raidisseurs : au-dessus du caisson de la porte de jambe quand elle est fermee, et derriere le faisceau du verin
rep("(57.8, .25, 7.9, .50), (66.6, .25, 7.7, .50)", "(57.8, .95, 7.9, .50), (66.6, .95, 7.7, .50)")
rep("for x, k in zip(STATIONS, (2.6, 3.4, 4.0)): a = float(ame(x)); q = q + corniere(x, float(yb(x, a)) + .20, float(yh(x, a)) - k, a, 1, h=.5)",
    "for x, k, b, h in zip(STATIONS, (2.6, 3.4, 4.0), (.20, .95, .20), (.5, .35, .5)): a = float(ame(x)); q = q + corniere(x, float(yb(x, a)) + b, float(yh(x, a)) - k, a, 1, h=h)")
rep("(62.2, .8, 5.3), (57.8, .8, 7.4), (66.6, .8, 7.2)", "(62.2, 1.35, 5.3), (57.8, 1.35, 7.4), (66.6, 1.35, 7.2)")
rep("af = float(bord_av(x)) + .26;", "af = float(bord_av(x)) + (.48 if x > 70 else .26);")
# ---- etoile : le deuxieme gradin passe derriere le corps du verin
rep("prisme(oct_(1.72), I4, -.5, H - .42, .10, .10)", "prisme(oct_(1.72), I4, -.5, H - .74, .10, .10)")
# ---- axe de l'oeil : la rondelle laisse la rotule tourner ; fil a freiner devant l'oeil
rep("revolution([(.48, r), (1.02, r), (1.06, r - .04), (1.06, .15), (.86, .15), (.86, 0)], 18, \"acier_usine\") + revolution([(.515, .60), (.575, .60), (.585, .585), (.585, r)], 20, \"noir_satin\")",
    "revolution([(.545, r), (1.02, r), (1.06, r - .04), (1.06, .15), (.86, .15), (.86, 0)], 18, \"acier_usine\") + revolution([(.555, r), (.555, .60), (.60, .60), (.61, .585), (.61, r)], 20, \"noir_satin\")")
rep("revolution([(.585, .566), (.86, .566)", "revolution([(.605, .566), (.86, .566)")
rep("((.42, .10, .97), (.30, .52, .99), (-.35, .60, .84), (-.78, .62, .30), (-.86, .72, -.35), (-.80, .80, -.62))], .34)", "((.42, .10, .97), (.34, .47, .98), (-.02, .66, .90), (-.24, .78, .76), (-.33, .88, .66))], .30)")
# ---- palier avant : son bout ne touche plus la rondelle du tourillon
rep('palier("PUITS_PALIER_AV", AV, -145.57, .572, .98', 'palier("PUITS_PALIER_AV", AV, -145.48, .582, .98'); rep("(Mav, VIS_AV, .574, -145.57, -1)", "(Mav, VIS_AV, .588, -145.48, -1)")
# ---- porte basse : jeu de .13 au bord de l'ouverture ronde
rep("m = (P[:, 0] < 49.0) & (r > 9.79); P[m] = np.array([CX, CA]) + w[m] / r[m, None] * 9.79", "m = (P[:, 0] < 49.0) & (r > 9.5); P[m] = np.array([CX, CA]) + w[m] / r[m, None] * 9.83")

# ---- cols de cygne
bloc_("TRACE = np.array(souple(", "def p_vis_cols():", '''COLS = (dict(a=(-149.15, -149.80), T=[(80.70, -17.47), (79.95, -17.14), (79.15, -17.22), (78.68, -17.75), (78.56, -18.40), (78.55, -18.88)], e=(.34, .26, .17, .15),
             B=[(78.49, -18.80), (78.59, -19.24), (78.92, -19.66), (79.42, -20.12), (79.97, -20.84), (80.50, -21.37), (80.98, -21.78), (81.28, -21.88), (81.62, -21.90)],
             H=[(78.61, -18.80), (78.67, -19.10), (78.82, -19.38), (79.17, -19.62), (79.60, -19.81), (80.14, -20.02), (80.55, -20.10), (81.0, -20.12), (81.62, -20.13)], y=(-21.97, -20.06), v=(-20.42, -21.57)),
        dict(a=(-160.80, -161.58), T=[(80.70, -17.47), (79.95, -17.12), (79.30, -17.24), (78.90, -17.68), (78.745, -18.30), (78.73, -18.80), (78.73, -19.28)], e=(.34, .25, .15, .125),
             B=[(78.69, -19.15), (78.70, -19.50), (78.98, -19.82), (79.46, -20.18), (80.10, -20.77), (80.79, -21.53), (81.02, -21.80), (81.30, -21.95), (81.62, -21.97)],
             H=[(78.77, -19.15), (78.785, -19.48), (78.92, -19.70), (79.27, -19.91), (79.78, -20.11), (80.41, -20.25), (81.0, -20.26), (81.62, -20.26)], y=(-22.04, -20.19), v=(-20.56, -21.66)))
# a : plan de la charniere et plan de la patte ; T : cou, e : ses demi-epaisseurs ; B, H : semelles basse et haute ; y : patte ; v : vis. [M] silhouette de la photo Daher b, camera recalee sur la porte.
# Meme forme pour les deux ; le cou arriere est plus mince et passe a .05 du fut, que la photo montre un peu plus loin vers le fuselage.


def p_col(nom, c, triangles=1000):
    """col de cygne : bossage sur l'axe, cou mince qui contourne le bord de l'ouverture, puis bras en U ouvert vers l'avant (voile derriere, deux semelles) qui s'evase jusqu'a la patte arrondie a deux vis [M] photo Daher b (TBM 960)"""
    (a0, a1), TR_, (y0, y1) = c["a"], np.array(souple([(x, y, 0) for x, y in c["T"]], .28))[:, :2], c["y"]

    def droit(f):
        def g(Q): t = G.lisse((-19.0 - Q[:, 1] + .30 * (Q[:, 0] - 78.6)) / 1.5); return f(np.column_stack([Q[:, 0], Q[:, 1], (Q[:, 2] - a0 - (a1 - a0) * t) * .5 / (.33 + .16 * t)]))      # .66 de large au cou, .98 a la patte
        return g
    A, B = TR_[:-1], TR_[1:]; D = B - A; l2 = (D * D).sum(1); ep = np.interp(lin(0, 1, len(TR_)), lin(0, 1, len(c["e"])), c["e"])

    def cou(Q):
        d = np.full(len(Q), 9.0)
        for i in range(len(A)): w = Q[:, :2] - A[i]; t = np.clip(w @ D[i] / l2[i], 0, 1); d = np.minimum(d, np.linalg.norm(w - t[:, None] * D[i], axis=1) - (ep[i] + (ep[i + 1] - ep[i]) * t))
        e = np.abs(Q[:, 2]) - .50; r = .08; return np.minimum(np.maximum(d + r, e + r), 0) + np.hypot(np.maximum(d + r, 0), np.maximum(e + r, 0)) - r
    ruban = lambda P, e: prisme([tuple(p) for p in T.bande(np.array(P, float), e)], I4, -.50, .50, .03); voile = prisme(c["B"] + c["H"][::-1], I4, -.50, -.33, .02)
    patte = prisme(adouci([(-.5, y0), (.5, y0), (.5, y1), (-.5, y1)], [.36, .36, .26, .26], 30), repere((0, 0, 0), UX, (0, 0, -1)), X_PL, X_PL + .46, .05)
    f = union(cou, union(voile, ruban(c["B"], .15), ruban(c["H"], .14), r=.07), r=.06); f = droit(union(f, patte, r=.04)); f = union(f, cylindre((CH[0], CH[1], a0 - .50), (CH[0], CH[1], a0 + .50), .44, .04), r=.06); f = moins(f, cylindre((CH[0], CH[1], a0 - 1), (CH[0], CH[1], a0 + 1), .165, .01))
    return fonte(f, (77.9, -22.3, min(a0, a1) - .62), (82.0, -16.9, max(a0, a1) + .62), nom, triangles, LAQUE, None, .05)


''')
rep('''    q = Piece(); v = vis(.215, .035, .20, .16)
    for _, a in A_COL:
        for k, y in enumerate(Y_VIS): q = q + v.T(repere((X_PL, y, a + .03), (-1, 0, 0), UY) @ rot("Z", 20 + 25 * k))
        q = q + balaye([(X_PL - .13, Y_VIS[0] - .16, a + .13), (X_PL - .05, Y_VIS[0] - .34, a + .07), (X_PL - .05, Y_VIS[1] + .34, a + .02), (X_PL - .13, Y_VIS[1] + .16, a - .07)], .016, 4, "inox")''',
'''    q = Piece(); v = vis(.20, .035, .185, .16)
    for c in COLS:
        a, (y0, y1) = c["a"][1], c["v"]
        for k, y in enumerate((y0, y1)): q = q + v.T(repere((X_PL, y, a), (-1, 0, 0), UY) @ rot("Z", 20 + 25 * k))
        q = q + balaye([(X_PL - .13, y0 - .15, a + .10), (X_PL - .05, y0 - .34, a + .04), (X_PL - .05, y1 + .34, a - .01), (X_PL - .13, y1 + .15, a - .10)], .016, 4, "inox")''')
rep('p_col("PORTE_COL_AV", *A_COL[0])', 'p_col("PORTE_COL_AV", COLS[0])'); rep('p_col("PORTE_COL_AR", *A_COL[1])', 'p_col("PORTE_COL_AR", COLS[1])')
rep('p_support(A_COL[0][0])', 'p_support(COLS[0]["a"][0])'); rep('p_support(A_COL[1][0])', 'p_support(COLS[1]["a"][0])')
# ---- supports : pied qui suit la peau, axe arrete au bossage
rep("z = a0 + s * .68; y0 = float(yb(81.6, z)) + .10; q = q + extrusion(adouci([(80.18, -17.70), (80.30, -17.02), (81.10, -17.02), (82.45, y0 + .1), (82.45, y0), (80.30, y0)]",
    "z = a0 + s * .68; y0, y1 = (float(yb(x, z)) + .10 for x in (80.30, 82.45)); q = q + extrusion(adouci([(80.18, -17.70), (80.30, -17.02), (81.10, -17.02), (82.45, y1 + .12), (82.45, y1), (80.30, y0)]")
rep('    q = q + revolution([(a0 - .80, .158), (a0 + .80, .158)], 10, "acier_usine").T(tra(CH[0], CH[1], 0))\n', '    for s in (-1, 1): q = q + revolution([(.46, .158), (.80, .158)], 10, "acier_usine").T(repere((CH[0], CH[1], a0), (0, 0, s)))\n')
open(p, "w", encoding="utf-8").write(s); print("ok partie 1")
