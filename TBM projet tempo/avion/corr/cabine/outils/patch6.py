exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/cabine/outils/patch3.py", encoding="utf-8").read().split('patch("pieces_fus_vitrage.py"')[0])
patch("pieces_fus_cabine.py", [
("""w = [2 * math.pi * k / 30 for k in range(30)]; tour = lambda""", """w = [2 * math.pi * k / 26 for k in range(26)]; tour = lambda"""),
("""    q = tige(-.06, .7, .95, 26, "noir_satin", .05).T(O)""", """    q = tige(-.06, .7, .95, 22, "noir_satin", .05).T(O)"""),
("""(-.2 - d * .8, .7, 3.80)], 4), .30, 14, "gaine_noire").T(O)""", """(-.2 - d * .8, .7, 3.80)], 3), .30, 10, "gaine_noire").T(O)"""),
("""(16.98, 24.55, -154.6), (16.85, 25.2, -154.45)], 3), .30, 14, "garniture_grise")""", """(16.98, 24.55, -154.6), (16.85, 25.2, -154.45)], 2), .30, 10, "garniture_grise")"""),
("""(16.35, 27.0, -154.6), (16.8, 26.3, -154.3)], 3), .09, 8, "gaine_noire")""", """(16.35, 27.0, -154.6), (16.8, 26.3, -154.3)], 2), .09, 6, "gaine_noire")"""),
("""def bouche_air(M, r, n=26, anneau="alu_brosse"):""", """def bouche_air(M, r, n=22, anneau="alu_brosse"):"""),
("""(.38, r * .33), (.38, r * .27), (.15, r * .25), (.15, 0)], 16, "anodise_gris",""", """(.38, r * .33), (.38, r * .27), (.15, r * .25), (.15, 0)], 12, "anodise_gris","""),
])
