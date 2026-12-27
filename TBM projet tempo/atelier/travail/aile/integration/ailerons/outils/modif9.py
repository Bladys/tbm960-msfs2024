import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_gauchissement.py", [
('g = max(math.sin(min(t / 1.0, 1) * math.pi / 2) ** .95, .05)', 'g = max(math.sin(min(t / 1.0, 1) * math.pi / 2) ** .87, .05)'),
])
