# -*- coding: utf-8 -*-
"""Allegements du module et levre du cadre plus fine : ne touche qu'aux fonctions des hublots et de l'issue."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# conge : deux bandes au lieu de trois (les normales exactes gardent l'arrondi)
change("CONGE = [(0, 0), (.35, .5185), (.68, .8834), (1, 1)]", "CONGE = [(0, 0), (.45, .6553), (1, 1)]")
# vitres : bords caches sous le joint et dans la rainure
change('leger(k, T.decale(C, -.05), .05, 3.8, plan=.014)', 'leger(k, T.decale(C, -.05), .05, 5.0, plan=.03)')
change('(k, leger(k, T.decale(c, -.11), .028, 3.8), -.33, -.03, (4.0, 5.0), "vitre_cabine")', '(k, leger(k, T.decale(c, -.11), .035, 5.0), -.33, -.03, (5.0, 6.0), "vitre_cabine")')
# issue : peau et garniture sans dos (il est enferme dans le panneau)
change('d0=-.05, d1=0.0, maille=(3.0, 8.0), biseau=.012, bord=(3.4, 4.0)), v', 'd0=-.05, d1=0.0, maille=(4.0, 9.0), biseau=.012, bord=(3.4, 4.0), dos=False), v')
change('d0=D_GARNI, d1=-2.64, maille=(3.6, 9.0), biseau=.04, fin=CREME, fin_dos=CREME, bord=(4.0, 5.0))', 'd0=D_GARNI, d1=-2.64, maille=(3.6, 9.0), biseau=.04, fin=CREME, fin_dos=CREME, bord=(4.0, 5.0))')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok")
