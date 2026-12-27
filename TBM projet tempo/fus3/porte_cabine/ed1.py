import io, sys
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src/"
def ed(f, *ch):
    s = open(D + f, encoding="utf-8", newline="").read()
    for a, b in ch:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf-8", newline="").write(s); print(f, len(ch), "modifications")
ed("cotes_fuselage.py", ("marches=(.70, .96), rampe=(.62, .98)),", "marches=(.70, .96), rampe=(.56, .80)),"))
ed("dessins_fus_porte_cabine.py", ("# ---- placard 20 : PRESS TO CLOSE / THE DOOR, couronne rouge autour du bouton exterieur", "# ---- placard 20 : PRESS TO CLOSE / THE DOOR, lettres claires a meme la peinture autour du bouton exterieur : ni disque ni couronne [P] F-HAHF, N330KT"),
   ("R = .865; t.secteur(.577 * R, R, 0, 360, rouge, n=180); f = police(A, .142)", "R = .865; f = police(A, .142)"))
ed("pieces_fus_escalier.py", ("o = P1_ - 1.25 * d + n_ * e_\n", "o = P0 + 1.25 * d + n_ * e_      # au bord arriere de la marche basse, qui est en haut quand l'escalier est releve : la tirette tombe sous la main [P] TBM 910\n"),
   ('"""tirette chromee encastree au coin avant du dessous de la marche basse [P] TBM 910 ; son bord brille aussi de face sur N960DH."""', '"""tirette chromee encastree dans le dessous de la marche basse, pres de son bord arriere et du cote avant [P] TBM 910 ; son bord brille aussi de face sur N960DH."""'))
