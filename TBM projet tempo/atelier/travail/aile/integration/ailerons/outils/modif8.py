import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_gauchissement.py", [
('((*E_, haut(E_[1]) * MM), (*E_, -.03), (*I_, -.03), (*I_, haut(I_[1]) * MM))]])', '((*E_, -.03), (*E_, haut(E_[1]) * MM), (*I_, haut(I_[1]) * MM), (*I_, -.03))]])'),
])
