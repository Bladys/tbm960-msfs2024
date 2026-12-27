import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
a = '"EQ_RADAR_COLLIER", triangles=860, fin="fuselage_ext", pas=.05)'; b = '"EQ_RADAR_COLLIER", triangles=860, fin="fuselage_ext", pas=.054)'      # a .050 la réduction replie deux éclats l'un sur l'autre au bord avant (arête partagée par quatre faces)
assert s.count(a) == 1, s.count(a); s = s.replace(a, b)
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok equipement")
