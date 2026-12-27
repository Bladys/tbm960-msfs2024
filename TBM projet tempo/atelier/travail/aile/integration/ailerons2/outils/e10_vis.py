import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
applique("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_saumon.py", [
 ("if n > 10 else [(.004, .285 * k), (.012, .185 * k)]", "if n > 14 else [(.004, .285 * k), (.012, .185 * k)]"),
 ("T.seme(coupelle(10, 1.0, 8), pose([p for p, i in zip(P, g) if not i])) + T.seme(coupelle(10, 1.2, 8), pose([p for p, i in zip(P, g) if i]))", "T.seme(coupelle(14, 1.0, 10), pose([p for p, i in zip(P, g) if not i])) + T.seme(coupelle(14, 1.2, 10), pose([p for p, i in zip(P, g) if i]))"),
])
