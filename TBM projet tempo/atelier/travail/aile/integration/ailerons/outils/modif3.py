import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_saumon.py", [
("""X0, X1, YN = -5.15, -.04, 10.24""", """X0, X1, YN = -5.15, -.04, 10.56"""),
("""haut = [(-8.28, 11.12), (-5.5, 11.12), (-3.2, 10.32), (-.02, 10.32)]""", """haut = [(-8.28, 11.12), (-5.5, 11.12), (-3.2, 10.72), (-.02, 10.72)]"""),
])
