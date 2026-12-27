import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
r("FERRURE = dict(x=171.0, a=-163.6,", "FERRURE = dict(x=170.7, a=-163.4,")
r("[M] place : N850BN, caméra calée sur quatre plaques et deux purges (1,2 px) : x 171,0 a -163,7 ; par rapport au bout de la nacelle du radar : x 170,5 a -163,3 ; F-HEGM, où la ferrure dépasse derrière la queue du radar, confirme à .4 in près.", "[M] place à .5 in près, compromis de deux photos : N850BN, caméra calée sur quatre plaques et deux purges (1,2 px), donne x 170,5 à 171,5 et a -163,3 à -163,8 ; F-HEGM, où la ferrure dépasse derrière la queue du radar, la voudrait encore .5 in plus vers le fuselage.")
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok equipement 12")
