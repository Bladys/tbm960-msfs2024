# -*- coding: utf-8 -*-
"""Bras a galet d'un seul contour (plus de faces presque confondues), grand conge .72, normales ponderees, boulon de 3/16 ; marquage 22553 ;
second bossage de la nervure retire (la photo de face montre un vide entre le support du phare et le collier) ; traces de peinture rouge."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


# nervure : le second bossage de la fiche est en fait la plaque du support du phare
r("    # nervure du phare et second bossage\n", "    # nervure du phare\n")
r("    f = union(f, pave(repere((.66, 17.85, 1.98), UZ, UX), .26, 1.42, 1.04, .05), r=.12)\n", "")
r('"CORPS_FUT", 11000, zones', '"CORPS_FUT", 10950, zones')
# bras : un seul contour de cote, coupe par la forme vue de face
a = s.index("def champ_bras():"); b = s.index("    # fourche avant qui chevauche le patin de la fonderie")
s = s[:a] + '''def champ_bras():
    """Contour de cote sur toute la largeur du retour, coupe par la forme vue de face : flanc gauche, grand conge et retour vers l'oeil du galet."""
    f = prisme(adouci(CONTOUR_BRAS, [.05, .05, .05, .05, .10, .25, .40, .60, .30, .05, .05, .05, .05, .4, .3, .05, .05, .05]), PYZ, -X_BRAS, 1.56, .035)
    c = X_BRAS + R_RETOUR; g = [(3, -2), (3, .44)] + [(c - R_RETOUR * math.sin(math.radians(t)), .44 + R_RETOUR - R_RETOUR * math.cos(math.radians(t))) for t in range(0, 91, 9)] + [(X_BRAS, 7), (-3, 7), (-3, -2)]
    f = inter(f, prisme(g, MOEIL, -4, 4, 0), r=.035)
''' + s[b:]
r("X_BRAS = .66; YG, ZG = K.GALET_T[1:]", "X_BRAS, R_RETOUR = .66, .72; YG, ZG = K.GALET_T[1:]")
r('''    return fonderie(f, (-.72, 13.6, -5.6), (1.65, 18.5, -2.0), "CORPS_BRAS_GALET", 2100, pas=.035, zones=[(dedans, "primaire_vert"), (cylindre((-1, YG, ZG), (2, YG, ZG), .21, 0), "primaire_vert")], vif=.015)''',
  '''    o = fonderie(f, (-.72, 13.6, -5.6), (1.65, 18.5, -2.0), "CORPS_BRAS_GALET", 2100, pas=.035, zones=[(dedans, "primaire_vert"), (cylindre((-1, YG, ZG), (2, YG, ZG), .21, 0), "primaire_vert")], vif=.015)
    o.data.set_sharp_from_angle(angle=math.radians(52)); AT.normales_ponderees(o); return o                                             # faces planes : les normales ponderees les gardent plates''')
r("SU4624 22563-000-00", "SU4624 22553-000-00")
# boulon de l'axe du galet : 3/16, ecrou a creneaux de 3/8, goupille dont une branche passe sur le bout du boulon
a = s.index("    # boulon de l'axe : tete derriere en haut"); b = s.index("def galet():")
s = s[:a] + '''    # boulon de l'axe : tete derriere en haut, ecrou a creneaux et goupille devant en bas [C]
    A = MOEIL @ tra(-.12, .05, .50) @ rot("Z", 10); B = MOEIL @ tra(-.12, .05, -.42) @ rot("X", 180) @ rot("X", -9.6) @ rot("Z", 22); r2 = rond(-.012, .035, .219, 16, n)
    p = p + (r2 + crenele(.375, .27, .095, n).T(tra(0, 0, .035)) + revolution([(-.6, 0), (-.6, .095), (.36, .095), (.385, .07), (.385, 0)], 10, n)).T(A) + (r2 + six_pans(.375, .14, fin=n, z0=.033)).T(B)
    g = balaye([(-.23, 0, .245), (.19, 0, .245), (.235, .0, .28), (.225, .0, .36), (.15, .0, .41), (-.05, .0, .415)], .022, 6, v) + balaye([(.17, .0, .235), (.215, .0, .215), (.235, .0, .16), (.232, .0, .055)], .021, 6, v)
    return p + (g + revolution([(-.022, .018), (-.022, .056), (.022, .056), (.022, .018)], 8, v, ferme=True).T(tra(-.262, 0, .245) @ rot("X", 90))).T(A)


''' + s[b:]
# traces de peinture rouge a cote des grandes rondelles du phare
r('''# ================================================================== 8. joint et bague de la jupe
''', '''def reperes():
    """Traces de peinture rouge sur la face de la nervure, a cote des grandes rondelles des boulons du phare [P] : taches minces, base noyee."""
    N = K.NERVURE_PHARE; x0, z = N["x"][0], N["z"][1]; M = repere((x0, 0, z), UZ, UX); p = Piece()
    for y, L in ((N["trous_y"][0], ((.044, .15, .024, .050, 9), (.090, .175, .012, .015, 4), (.078, .10, .010, .010, 4), (.112, .13, .009, .012, 4), (.070, .225, .010, .008, 4))), (N["trous_y"][1], ((.042, .28, .020, .055, 9), (.085, .33, .012, .010, 4), (.098, .295, .009, .009, 4)))):
        for k, (x, dy, a, b, n) in enumerate(L): p = p + extrusion([(x + a * (1 + .28 * math.sin(2.3 * i + k)) * math.cos(2 * math.pi * i / n + k), y + dy + b * (1 + .28 * math.sin(1.7 * i + 2 * k)) * math.sin(2 * math.pi * i / n + k)) for i in range(n)], -.02, .010, fin="rouge_vif", fin_cote="rouge_vif")
    return p.T(M)


# ================================================================== 8. joint et bague de la jupe
''')
r('''        d(joint_jupe(), "CORPS_JOINT_JUPE"''', '''        d(reperes(), "CORPS_REPERES", "Traces de peinture rouge laissées en marquant les boulons du phare", "[P]", densite=1.3, niv=1),
        d(joint_jupe(), "CORPS_JOINT_JUPE"''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
