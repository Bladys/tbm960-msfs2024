import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_gauchissement.py", [
("d1 = 20.5 * MM\n    for X, D in (([x0 + .02, 153, xf - d1 - .26, xf - d1], [13, 13, 13, 6]), ([xf + d1, xf + d1 + .26, 168, 174, 180, 187, x1 - .02], [6, 13, 13, 13, 13, 13, 13])):",
 "d1 = 20.0 * MM      # le caisson s'arrete franc contre la ferrure\n    for X, D in (([x0 + .02, 153, xf - d1], [13] * 3), ([xf + d1, 168, 174, 180, 187, x1 - .02], [13] * 6)):"),
])
