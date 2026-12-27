import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(A + "pieces_aile_gauchissement.py", [
 ("[[(79.3, .3), (79.75, .3), (79.75, 5.4), (79.3, 5.4)]] * len(X)), NOIR)", "[[(79.10, .3), (79.36, .3), (79.36, 5.4), (79.10, 5.4)]] * len(X)), NOIR)"),
 ("enveloppe([(0, 0, 8.3), (-13, -7.5, 1.5), (-13, 7.5, 1.5)], 14)", "enveloppe([(0, 0, 7.2), (-13, -7.0, 1.5), (-13, 7.0, 1.5)], 14)"),
])
applique(A + "mouv_aile_gauchissement.py", [
 ("quand elle se leve il rentre, des 3 deg, sous le bord du logement", "quand elle se leve il rentre au ras de la peau, dans le logement"),
 ("max(-1.2 * v, -G.SPOILER_REPOS - 1.2)", "max(-1.2 * v, -G.SPOILER_REPOS - .2)"),
])
