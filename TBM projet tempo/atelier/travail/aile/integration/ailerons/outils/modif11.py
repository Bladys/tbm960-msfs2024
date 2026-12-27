import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_saumon.py", [
('q = MEPLAT[1:, 0].copy(); q = lin(240.9, 252.6, 13); pl =', 'q = lin(241.4, 252.0, 12); pl ='),
('    return T.tole("SAUMON_WINGLET", Carte(True), C,', '    # la pliure du pan coupe commence et finit a plus de .15 in du bord de fuite : plus pres, le mailleur la prendrait pour un point du contour et ouvrirait une entaille\n    return T.tole("SAUMON_WINGLET", Carte(True), C,'),
])
