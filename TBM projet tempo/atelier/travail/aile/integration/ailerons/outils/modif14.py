import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_gauchissement.py", [
("def goutte(x0, a0, a1, w, h, ep=.055, n=9):", "def goutte(x0, a0, a1, w, h, ep=.045, n=9):"),
("g = max(math.sin(min(t / 1.0, 1) * math.pi / 2) ** .87, .05)", "g = max(math.sin(min(t / 1.0, 1) * math.pi / 2) ** .78, .05)"),
])
