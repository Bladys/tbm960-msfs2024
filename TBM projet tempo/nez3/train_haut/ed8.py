S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src/"
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a); assert n == 1, (f, n, a[:100]); t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print(f, len(L))
f = "pieces_train_verin.py"; t = open(S + f, encoding="utf-8", newline="").read()
i = t.index("# Trajets des deux durites"); j = t.index("def _embout_durite", i)
t = t[:i] + """# Trajets des deux durites, du premier raccord (paroi droite) au dernier. A descend le long de la paroi, derriere le pied du verin, jusqu'a un raccord cache par le tube a ressort ;
# B contourne le pied, passe sous le verin dans l'angle de la decoupe de la cloison, puis au-dessus de la bielle de direction.
DURITE_A = [(-6.928, -15.15, -85.18), (-6.93, -15.20, -84.3), (-6.94, -15.70, -83.2), (-6.95, -16.60, -82.65), (-6.95, -18.20, -82.5), (-6.95, -20.00, -82.4), (-6.928, -21.78, -82.3)]
DURITE_B = [(-6.928, -14.0, -85.18), (-6.92, -14.02, -84.0), (-6.90, -14.35, -82.9), (-6.84, -15.3, -82.0), (-6.74, -16.7, -81.45), (-6.66, -18.1, -81.2), (-6.62, -19.3, -81.05), (-6.60, -20.6, -80.55), (-6.48, -21.4, -79.0), (-6.20, -21.95, -77.0), (-5.95, -22.14, -75.0), (-6.05, -22.12, -73.0),
            (-6.30, -22.08, -70.2), (-6.46, -22.05, -67.0), (-6.46, -22.10, -63.5), (-6.44, -22.32, -60.29)]


""" + t[j:]; open(S + f, "w", encoding="utf-8", newline="").write(t)
rempl(f, [
 ("        if k == 0:                                                              # A : longe la paroi, puis un raccord coude dans le cadre de la cloison ; bandes de reperage bleue, jaune et blanche pres de ce bout [V]\n            c, b = _coude_tole((-6.93, -21.15, A_CADRE), (0, 0, -1), (0, 1, 0)); p = p + c + _embout_durite(b, (0, 1, 0))\n            for s, fin in ((l - 1.98, \"silicone_bleu\"), (l - 1.67, \"jaune_vif\"), (l - 1.36, \"cable_blanc\"))",
  "        if k == 0:                                                              # A : bandes de reperage bleue, jaune et blanche, juste au-dessus du tube a ressort [V]\n            c, b = _coude((-23.20, -82.3), (0, 1, 0)); p = p + c + _embout_durite(b, (0, 1, 0))\n            for s, fin in ((l - 1.43, \"silicone_bleu\"), (l - 1.12, \"jaune_vif\"), (l - .81, \"cable_blanc\"))"),
 ("a, t = au_long(P, 4.3); x = -K.DEMI_SOUTE", "a, t = au_long(P, 4.0); x = -K.DEMI_SOUTE"),
 ("# B : manchon serti apres le premier coude, ligature", "# B : manchon serti a la hauteur de l'oeil du verin, ligature"),
 ("a, t = au_long(P, 2.7); p = p + revolution([(-.46, 0)", "a, t = au_long(P, 5.6); p = p + revolution([(-.46, 0)")])
rempl("pieces_train_soute.py", [('X_TR, Y_TR = K.RESSORT["trou"][0] + .02,', 'X_TR, Y_TR = K.RESSORT["trou"][0] - .07,'),
 ("# contour du passe-cloison : le tube, de rayon 0,58, va de x -5,63 a -3,80 selon le braquage", "# contour du passe-cloison : au droit de la paroi, l'axe du tube va de x -4,46 a -5,13 et de y -23,90 a -24,19 selon le braquage"),
 ("(.235, .845), (.165, .82), (.215, .775), (.225, .725), (.19, .700), (-.02, .695), (-.05, .668)]", "(.235, .865), (.165, .845), (.215, .815), (.225, .775), (.19, .755), (-.02, .750), (-.05, .730)]"),
 ("il contient les positions du tube a ressort d'un braquage a l'autre (x -4,37 a -5,09).", "il contient les positions du tube a ressort d'un braquage a l'autre.")])
rempl("pieces_train_trappes.py", [("VAGUE, MARGE_G = .046, .19 ", "VAGUE, MARGE_G = .070, .19 ")])
t = open(S + f, encoding="utf-8", newline="").read(); print(t.count("A_CADRE"), t.count("_coude_tole"))
