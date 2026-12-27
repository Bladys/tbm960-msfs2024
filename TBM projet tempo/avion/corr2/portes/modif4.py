D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/portes/src/fuselage/"
f = D + "pieces_fus_coffre.py"; s = open(f, "rb").read().decode("utf-8"); a = "from geo import Piece, somme, revolution, extrusion, boite, cercle, tra, tige, tube, objet"; assert s.count(a) == 1; s = s.replace(a, a + ", garde_sens"); open(f, "wb").write(s.encode("utf-8")); print("ok")
