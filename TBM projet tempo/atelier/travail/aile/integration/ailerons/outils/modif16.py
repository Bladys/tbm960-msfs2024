import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_saumon.py", [
("of = np.minimum(.035, .18 * (yh - yb)); yh, yb = yh - of, yb + of;", "of = np.minimum(.022, .18 * (yh - yb)); yh, yb = yh - of, yb + of;"),
("O = np.asarray(O, float); e = .040\n", "O = np.asarray(O, float); e = .032      # le voile touche presque la tranche de la peau (.03) et monte sous sa face : plus de jour entre eux, meme en vue rasante\n"),
])
